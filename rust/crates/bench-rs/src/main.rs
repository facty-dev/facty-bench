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
            out,
        } => run(
            &cli.root,
            &repo,
            &arm,
            facty_rs.as_deref(),
            mechanical,
            cache.as_deref(),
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
    out: &Path,
) -> Result<()> {
    if arm != "gate" {
        anyhow::bail!("arm {arm} is not ported yet — the Rust harness ships the gate arm first");
    }
    if mechanical && cache.is_some() {
        anyhow::bail!("pass either --mechanical or --cache, not both");
    }
    if !mechanical && cache.is_none() {
        anyhow::bail!("the gate arm needs --cache <dir> (keyless replay) or --mechanical");
    }
    let facty_rs = facty_rs.context("--facty-rs is required for the gate arm")?;
    let repo = Repo::load(root, slug)?;
    let ontology = repo.ontology()?;
    if let Some(parent) = out.parent() {
        std::fs::create_dir_all(parent)?;
    }
    let mut lines = String::new();
    let mut rows = Vec::new();
    for case in &repo.cases {
        let started = Instant::now();
        let mut command = std::process::Command::new(facty_rs);
        command
            .arg("gate")
            .arg(&case.dir)
            .arg("--ontology")
            .arg(&ontology);
        match cache {
            Some(dir) => {
                command.arg("--cache").arg(dir);
            }
            None => {
                command.arg("--mechanical-only");
            }
        }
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
        let row = Row {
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
        };
        lines.push_str(&serde_json::to_string(&row)?);
        lines.push('\n');
        rows.push(row);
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
