//! `bench-rs` — the cleanroom Rust bench harness.
//!
//! One result schema, one corpus, one scoring path. The arm under test is a
//! subprocess (`facty-rs gate`): the benchmark measures the shipped CLI the
//! way a user runs it, not an in-process import. Adversary arms (raw judge,
//! stock agent) are the next slice; they need a model backend.
//!
//! Usage:
//!   bench-rs run   --repo expressjs-express --arm gate --mechanical \
//!                  --facty-rs ../facty/rust/target/debug/facty-rs \
//!                  --out runs/rs-mechanical-express.jsonl
//!   bench-rs score --repo expressjs-express --results runs/rs-mechanical-express.jsonl

mod corpus;
mod llm;
mod score;

use std::path::{Path, PathBuf};
use std::time::Instant;

use anyhow::{Context, Result};
use clap::{Parser, Subcommand};
use serde_json::Value;

use corpus::Repo;
use score::Row;

#[derive(Parser)]
#[command(name = "bench-rs", about = "Facty bench — cleanroom Rust harness")]
struct Cli {
    /// Repository root (holds corpus/ and ontologies/)
    #[arg(long, default_value = ".")]
    root: PathBuf,
    #[command(subcommand)]
    cmd: Cmd,
}

#[derive(Subcommand)]
enum Cmd {
    /// Run one arm over one repo's cases; results go to a JSONL file
    Run {
        #[arg(long)]
        repo: String,
        #[arg(long)]
        arm: String,
        /// Path to the facty-rs binary under test (the gate arm)
        #[arg(long)]
        facty_rs: Option<PathBuf>,
        /// Mechanical-only gate (keyless, deterministic replay)
        #[arg(long)]
        mechanical: bool,
        /// Sensing cache directory for the full gate (keyless replay)
        #[arg(long)]
        cache: Option<PathBuf>,
        /// Ontology override (blind cold-start runs use the induced file)
        #[arg(long)]
        ontology: Option<PathBuf>,
        /// Live sensing for the gate arm (fetch cache misses from the model)
        #[arg(long)]
        live: bool,
        /// Model id for the model arms (default: deepseek-v4-1-flash-1017)
        #[arg(long)]
        model: Option<String>,
        /// Parallel workers for model arms
        #[arg(long, default_value_t = 1)]
        jobs: usize,
        /// Where the result rows go (one JSON object per line)
        #[arg(long)]
        out: PathBuf,
    },
    /// Score a results file against the repo's expected labels
    Score {
        #[arg(long)]
        repo: String,
        #[arg(long)]
        results: PathBuf,
        /// Print the full summary JSON instead of a table
        #[arg(long)]
        json: bool,
    },
}

fn main() -> Result<()> {
    let cli = Cli::parse();
    match cli.cmd {
        Cmd::Run {
            repo,
            arm,
            facty_rs,
            mechanical,
            cache,
            ontology,
            live,
            model,
            jobs,
            out,
        } => run(
            &cli.root,
            &repo,
            &arm,
            facty_rs.as_deref(),
            mechanical,
            cache.as_deref(),
            ontology.as_deref(),
            live,
            model,
            jobs,
            &out,
        ),
        Cmd::Score {
            repo,
            results,
            json,
        } => {
            let repo = Repo::load(&cli.root, &repo)?;
            let rows = load_rows(&results)?;
            let summary = score::summary(&rows, &repo.cases);
            if json {
                println!("{}", serde_json::to_string_pretty(&summary)?);
            } else {
                print_table(&repo.slug, &summary);
            }
            Ok(())
        }
    }
}

fn run(
    root: &Path,
    slug: &str,
    arm: &str,
    facty_rs: Option<&Path>,
    mechanical: bool,
    cache: Option<&Path>,
    ontology_override: Option<&Path>,
    live: bool,
    model: Option<String>,
    jobs: usize,
    out: &Path,
) -> Result<()> {
    let repo = Repo::load(root, slug)?;
    if arm == "one_shot" {
        let model = model.unwrap_or_else(|| llm::DEFAULT_MODEL.to_string());
        return run_one_shot(&repo, &model, jobs, out);
    }
    if arm != "gate" {
        anyhow::bail!("arm {arm} is not ported yet — the Rust harness ships gate and one_shot");
    }
    if mechanical && cache.is_some() {
        anyhow::bail!("pass either --mechanical or --cache, not both");
    }
    if !mechanical && cache.is_none() {
        anyhow::bail!("the gate arm needs --cache <dir> (keyless replay) or --mechanical");
    }
    let facty_rs = facty_rs.context("--facty-rs is required for the gate arm")?;
    let ontology = match ontology_override {
        Some(path) => path.to_path_buf(),
        None => repo.ontology()?,
    };
    if let Some(parent) = out.parent() {
        std::fs::create_dir_all(parent)?;
    }
    let next = std::sync::atomic::AtomicUsize::new(0);
    let row_set: std::sync::Mutex<Vec<Row>> = std::sync::Mutex::new(Vec::new());
    std::thread::scope(|scope| {
        for _ in 0..jobs.max(1) {
            scope.spawn(|| {
                loop {
                    let i = next.fetch_add(1, std::sync::atomic::Ordering::SeqCst);
                    let Some(case) = repo.cases.get(i) else { break };
                    match gate_case(case, facty_rs, &ontology, cache, live, mechanical) {
                        Ok(row) => row_set.lock().unwrap().push(row),
                        Err(error) => eprintln!("fail {}: {error:#}", case.id),
                    }
                }
            });
        }
    });
    let mut rows = row_set.into_inner().unwrap();
    rows.sort_by(|a, b| a.case.cmp(&b.case));
    let mut lines = String::new();
    for row in &rows {
        lines.push_str(&serde_json::to_string(row)?);
        lines.push('\n');
    }
    std::fs::write(out, lines)?;
    let summary = score::summary(&rows, &repo.cases);
    println!(
        "{}: {} cases, {} correct ({}), {} abstentions → {}",
        repo.slug,
        summary.overall.n,
        summary.overall.correct,
        summary.overall.accuracy,
        summary.abstentions,
        out.display()
    );
    Ok(())
}

fn gate_case(
    case: &corpus::Case,
    facty_rs: &Path,
    ontology: &Path,
    cache: Option<&Path>,
    live: bool,
    mechanical: bool,
) -> Result<Row> {
    let started = Instant::now();
    let mut command = std::process::Command::new(facty_rs);
    command
        .arg("gate")
        .arg(&case.dir)
        .arg("--ontology")
        .arg(ontology);
    match cache {
        Some(dir) => {
            command.arg("--cache").arg(dir);
            if live {
                command.arg("--live");
            }
        }
        None => {
            command.arg("--mechanical-only");
        }
    }
    let _ = mechanical;
    let output = command
        .output()
        .with_context(|| format!("run facty-rs gate on {}", case.dir.display()))?;
    if !output.status.success() {
        anyhow::bail!(
            "facty-rs gate failed on {}: {}",
            case.id,
            String::from_utf8_lossy(&output.stderr).trim()
        );
    }
    let decision: Value = serde_json::from_slice(&output.stdout)
        .with_context(|| format!("parse gate output for {}", case.id))?;
    let mut reasons: Vec<String> = decision
        .get("reasons")
        .and_then(Value::as_array)
        .map(|a| a.iter().filter_map(Value::as_str).map(map_reason).collect())
        .unwrap_or_default();
    reasons.sort();
    let why: String = decision
        .get("trace")
        .and_then(Value::as_array)
        .map(|a| {
            a.iter()
                .filter_map(Value::as_str)
                .collect::<Vec<_>>()
                .join(" | ")
        })
        .unwrap_or_default();
    Ok(Row {
        case: case.id.clone(),
        arm: "F_rs".into(),
        verdict: decision
            .get("verdict")
            .and_then(Value::as_str)
            .unwrap_or("ERROR")
            .into(),
        reasons,
        why: why.chars().take(900).collect(),
        tokens: 0,
        ms: started.elapsed().as_millis() as u64,
        calls: 1,
        model: "none".into(),
    })
}

fn load_rows(path: &Path) -> Result<Vec<Row>> {
    let text = std::fs::read_to_string(path).with_context(|| format!("read {}", path.display()))?;
    text.lines()
        .filter(|line| !line.trim().is_empty())
        .map(serde_json::from_str)
        .collect::<Result<Vec<Row>, _>>()
        .with_context(|| format!("parse {}", path.display()))
}

fn print_table(slug: &str, summary: &score::Summary) {
    println!("{slug}: {} scored cases", summary.overall.n);
    println!(
        "  overall: {}/{} correct ({:.3})",
        summary.overall.correct, summary.overall.n, summary.overall.accuracy
    );
    println!(
        "  blocked-as-positive: tp={} fp={} fn={} precision={:.3} recall={:.3} over-block={:.3}",
        summary.blocked.tp,
        summary.blocked.fp,
        summary.blocked.r#fn,
        summary.blocked.precision,
        summary.blocked.recall,
        summary.blocked.over_block_rate
    );
    println!(
        "  reasons exact: {}/{} ({:.3})",
        summary.reasons.exact, summary.reasons.n, summary.reasons.accuracy
    );
    println!(
        "  abstentions: {}  silence-rate: {:.3}  tokens: {}",
        summary.abstentions, summary.silence_rate, summary.tokens
    );
}

/// Bench reason codes (the label vocabulary), from the gate's slugs.
fn map_reason(slug: &str) -> String {
    match slug {
        "hollow-test" => "R1",
        // R4 is the rule vocabulary's "description contradicts the diff";
        // the Python arm's map said R5, which mislabels every R4 block.
        "description-mismatch" => "R4",
        "uncovered-source-change" => "R5",
        "unparseable-changeset" => "R9",
        other => other,
    }
    .to_string()
}

/// The naive adversary: read once, decide once. Same prompt skeleton, same
/// model, same corpus as the recorded Python arm — the only difference is
/// the harness language.
fn run_one_shot(repo: &Repo, model: &str, jobs: usize, out: &Path) -> Result<()> {
    use std::sync::Mutex;
    use std::sync::atomic::{AtomicUsize, Ordering};

    const RULES: &str = "- R1 an untested behavioural change\n\
- R2 no issue reference\n\
- R3 a new public API without prior agreement\n\
- R4 the description contradicts the diff\n\
- R5 a behaviour change with no coverage";

    let next = AtomicUsize::new(0);
    let rows: Mutex<Vec<Row>> = Mutex::new(Vec::new());
    std::thread::scope(|scope| {
        for _ in 0..jobs.max(1) {
            scope.spawn(|| {
                loop {
                    let i = next.fetch_add(1, Ordering::SeqCst);
                    let Some(case) = repo.cases.get(i) else { break };
                    let started = std::time::Instant::now();
                    match decide_one_shot(case, model, RULES) {
                        Ok(mut row) => {
                            row.ms = started.elapsed().as_millis() as u64;
                            rows.lock().unwrap().push(row);
                        }
                        Err(error) => eprintln!("fail {}: {error}", case.id),
                    }
                }
            });
        }
    });
    let mut rows = rows.into_inner().unwrap();
    rows.sort_by(|a, b| a.case.cmp(&b.case));
    let mut text = String::new();
    for row in &rows {
        text.push_str(&serde_json::to_string(row)?);
        text.push('\n');
    }
    std::fs::write(out, text)?;
    let summary = score::summary(&rows, &repo.cases);
    println!(
        "{}: {} cases, {} correct ({:.3}) -> {}",
        repo.slug,
        summary.overall.n,
        summary.overall.correct,
        summary.overall.accuracy,
        out.display()
    );
    Ok(())
}

fn decide_one_shot(case: &corpus::Case, model: &str, rules: &str) -> Result<Row, String> {
    let evidence = case.dir.join("evidence");
    let read = |name: &str| {
        std::fs::read_to_string(evidence.join(name)).map_err(|e| format!("{name}: {e}"))
    };
    let title = read("title.txt")?.trim().to_string();
    let body = read("body.md")?;
    let diff = read("diff.patch")?;
    let body: String = if body.is_empty() {
        "(no description)".into()
    } else {
        body.chars().take(6000).collect()
    };
    let diff: String = diff.chars().take(20000).collect();
    let prompt = format!(
        "Repository rules a PR must satisfy:\n{rules}\n\n\
PR title: {title}\n\n\
PR body:\n{body}\n\n\
Diff:\n{diff}\n\n\
Decide whether this PR is review-ready under those rules.\n\n\
Answer with exactly this JSON shape:\n\
{{\"verdict\": \"ready\" | \"blocked\" | \"unproven\",\n  \"reasons\": [\"R1\",\"R3\"],\n  \"why\": \"one or two sentences naming the specific evidence\"}}\n\n\
Use \"unproven\" only when the evidence genuinely cannot settle it."
    );
    // The recorded Python arm's system prompt names its Evidence default; the
    // Rust arm keeps that literal so the two runs stay comparable.
    let system = "You are a senior maintainer of jquery/jquery reviewing a pull request. \\
You answer with a single JSON object and nothing else.";
    let (text, tokens) = llm::chat(system, &prompt, model)?;
    let data = llm::json_of(&text)?;
    let mut reasons: Vec<String> = match data.get("reasons") {
        Some(serde_json::Value::Array(items)) => items
            .iter()
            .filter_map(|v| v.as_str())
            .map(|s| s.trim().to_uppercase())
            .collect(),
        Some(serde_json::Value::String(s)) => vec![s.trim().to_uppercase()],
        _ => Vec::new(),
    };
    reasons.sort();
    let why: String = data
        .get("why")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .chars()
        .take(900)
        .collect();
    Ok(Row {
        case: case.id.clone(),
        arm: "A_one_shot".into(),
        verdict: data
            .get("verdict")
            .and_then(|v| v.as_str())
            .unwrap_or("unproven")
            .trim()
            .to_lowercase(),
        reasons,
        why,
        tokens,
        ms: 0,
        calls: 1,
        model: model.to_string(),
    })
}
