//! Corpus loading: repos, cases, expected labels.
//!
//! Layout (unchanged from the Python bench):
//! `corpus/<repo-slug>/cases/<case>/expected.json` plus
//! `evidence/{diff.patch,title.txt,body.md}`.

use std::path::{Path, PathBuf};

use anyhow::{Context, Result};
use serde::Deserialize;

#[derive(Debug, Clone, Deserialize)]
pub struct Expected {
    pub verdict: String,
    #[serde(default)]
    pub reasons: Vec<String>,
    #[serde(default)]
    #[allow(dead_code)] // kept for parity with the Python corpus schema
    pub number: Option<u64>,
}

#[derive(Debug, Clone)]
pub struct Case {
    pub id: String,
    pub dir: PathBuf,
    pub expected: Expected,
}

#[derive(Debug, Clone)]
pub struct Repo {
    pub slug: String,
    pub root: PathBuf,
    pub cases: Vec<Case>,
}

impl Repo {
    pub fn load(root: &Path, slug: &str) -> Result<Repo> {
        let cases_dir = root.join("corpus").join(slug).join("cases");
        let mut cases = Vec::new();
        for entry in std::fs::read_dir(&cases_dir)
            .with_context(|| format!("read {}", cases_dir.display()))?
        {
            let entry = entry?;
            let dir = entry.path();
            let expected_path = dir.join("expected.json");
            if !dir.is_dir() || !expected_path.exists() || !dir.join("evidence/diff.patch").exists()
            {
                continue;
            }
            let expected: Expected = serde_json::from_str(
                &std::fs::read_to_string(&expected_path)
                    .with_context(|| format!("read {}", expected_path.display()))?,
            )
            .with_context(|| format!("parse {}", expected_path.display()))?;
            cases.push(Case {
                id: dir.file_name().unwrap().to_string_lossy().into_owned(),
                dir,
                expected,
            });
        }
        cases.sort_by(|a, b| a.id.cmp(&b.id));
        Ok(Repo {
            slug: slug.to_string(),
            root: root.to_path_buf(),
            cases,
        })
    }

    /// The repo's ontology file: the exact slug, or the upstream whose
    /// project name matches (a fork serves the same project — the Python
    /// loader's rule, kept).
    pub fn ontology(&self) -> Result<PathBuf> {
        let dir = self.root.join("ontologies");
        let exact = dir.join(format!("{}.json", self.slug));
        if exact.exists() {
            return Ok(exact);
        }
        let name = self
            .slug
            .rsplit_once('-')
            .map(|(_, n)| n)
            .unwrap_or(&self.slug);
        let mut candidates: Vec<PathBuf> = std::fs::read_dir(&dir)?
            .filter_map(|e| e.ok())
            .map(|e| e.path())
            .filter(|p| {
                p.file_name()
                    .and_then(|n| n.to_str())
                    .map(|n| n.ends_with(&format!("-{name}.json")))
                    .unwrap_or(false)
            })
            .collect();
        candidates.sort();
        if let Some(path) = candidates.into_iter().next() {
            return Ok(path);
        }
        anyhow::bail!("no ontology for {} in {}", self.slug, dir.display())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn discovers_cases_and_skips_incomplete_dirs() {
        let root = std::env::temp_dir().join(format!("bench-corpus-{}", std::process::id()));
        let cases = root.join("corpus/demo/cases");
        std::fs::create_dir_all(cases.join("c1/evidence")).unwrap();
        std::fs::create_dir_all(cases.join("incomplete")).unwrap();
        std::fs::write(
            cases.join("c1/expected.json"),
            r#"{"verdict":"blocked","reasons":["R1"],"number":1}"#,
        )
        .unwrap();
        std::fs::write(cases.join("c1/evidence/diff.patch"), "diff\n").unwrap();
        let repo = Repo::load(&root, "demo").unwrap();
        assert_eq!(repo.cases.len(), 1);
        assert_eq!(repo.cases[0].id, "c1");
        assert_eq!(repo.cases[0].expected.reasons, vec!["R1"]);
        std::fs::remove_dir_all(&root).ok();
    }
}
