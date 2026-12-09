//! Scoring: the metrics that decide the experiment.
//!
//! Port of `bench/score.py`: accuracy and confusion, blocked
//! precision/recall with the over-block rate (a reviewer that blocks wrongly
//! gets uninstalled — precision is the constraint), reason-name accuracy, and
//! the summary envelope.

use std::collections::BTreeMap;

use serde::{Deserialize, Serialize};

use crate::corpus::Case;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Row {
    pub case: String,
    pub arm: String,
    pub verdict: String,
    #[serde(default)]
    pub reasons: Vec<String>,
    #[serde(default)]
    pub why: String,
    #[serde(default)]
    pub tokens: u64,
    #[serde(default)]
    pub ms: u64,
    #[serde(default)]
    pub calls: u64,
    #[serde(default)]
    pub model: String,
}

fn round3(x: f64) -> f64 {
    (x * 1_000.0).round() / 1_000.0
}

fn labelled<'a>(rows: &'a [Row], cases: &'a [Case]) -> Vec<(&'a Row, &'a Case)> {
    rows.iter()
        .filter_map(|row| cases.iter().find(|c| c.id == row.case).map(|c| (row, c)))
        .collect()
}

#[derive(Debug, Clone, Serialize)]
pub struct ThreeWay {
    pub n: usize,
    pub correct: usize,
    pub accuracy: f64,
    pub confusion: BTreeMap<String, BTreeMap<String, usize>>,
}

pub fn three_way(rows: &[Row], cases: &[Case]) -> ThreeWay {
    let scored = labelled(rows, cases);
    let mut confusion: BTreeMap<String, BTreeMap<String, usize>> = BTreeMap::new();
    let mut correct = 0;
    for (row, case) in &scored {
        *confusion
            .entry(case.expected.verdict.clone())
            .or_default()
            .entry(row.verdict.clone())
            .or_insert(0) += 1;
        if row.verdict == case.expected.verdict {
            correct += 1;
        }
    }
    ThreeWay {
        n: scored.len(),
        correct,
        accuracy: round3(correct as f64 / scored.len().max(1) as f64),
        confusion,
    }
}

#[derive(Debug, Clone, Serialize)]
pub struct Blocked {
    pub tp: usize,
    pub fp: usize,
    pub r#fn: usize,
    pub precision: f64,
    pub recall: f64,
    pub over_block_rate: f64,
}

pub fn blocked(rows: &[Row], cases: &[Case]) -> Blocked {
    let scored = labelled(rows, cases);
    let tp = scored
        .iter()
        .filter(|(r, c)| r.verdict == "blocked" && c.expected.verdict == "blocked")
        .count();
    let fp = scored
        .iter()
        .filter(|(r, c)| r.verdict == "blocked" && c.expected.verdict != "blocked")
        .count();
    let r#fn = scored
        .iter()
        .filter(|(r, c)| r.verdict != "blocked" && c.expected.verdict == "blocked")
        .count();
    Blocked {
        tp,
        fp,
        r#fn,
        precision: round3(tp as f64 / (tp + fp).max(1) as f64),
        recall: round3(tp as f64 / (tp + r#fn).max(1) as f64),
        over_block_rate: round3(fp as f64 / (tp + fp).max(1) as f64),
    }
}

#[derive(Debug, Clone, Serialize)]
pub struct ReasonAccuracy {
    pub n: usize,
    pub exact: usize,
    pub accuracy: f64,
}

pub fn reason_accuracy(rows: &[Row], cases: &[Case]) -> ReasonAccuracy {
    let scored: Vec<_> = labelled(rows, cases)
        .into_iter()
        .filter(|(r, c)| r.verdict == "blocked" && c.expected.verdict == "blocked")
        .collect();
    let exact = scored
        .iter()
        .filter(|(r, c)| {
            let mut a = r.reasons.clone();
            let mut b = c.expected.reasons.clone();
            a.sort();
            b.sort();
            a == b
        })
        .count();
    ReasonAccuracy {
        n: scored.len(),
        exact,
        accuracy: round3(exact as f64 / scored.len().max(1) as f64),
    }
}

#[derive(Debug, Clone, Serialize)]
pub struct Summary {
    pub overall: ThreeWay,
    pub blocked: Blocked,
    pub reasons: ReasonAccuracy,
    pub abstentions: usize,
    pub silence_rate: f64,
    pub tokens: u64,
}

pub fn summary(rows: &[Row], cases: &[Case]) -> Summary {
    Summary {
        overall: three_way(rows, cases),
        blocked: blocked(rows, cases),
        reasons: reason_accuracy(rows, cases),
        abstentions: rows.iter().filter(|r| r.verdict == "unproven").count(),
        silence_rate: round3(
            rows.iter().filter(|r| r.verdict == "ready").count() as f64 / rows.len().max(1) as f64,
        ),
        tokens: rows.iter().map(|r| r.tokens).sum(),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::corpus::Expected;

    fn case(id: &str, verdict: &str) -> Case {
        Case {
            id: id.into(),
            dir: Default::default(),
            expected: Expected {
                verdict: verdict.into(),
                reasons: vec![],
                number: None,
            },
        }
    }

    fn row(case: &str, verdict: &str) -> Row {
        Row {
            case: case.into(),
            arm: "test".into(),
            verdict: verdict.into(),
            reasons: vec![],
            why: String::new(),
            tokens: 0,
            ms: 0,
            calls: 0,
            model: String::new(),
        }
    }

    #[test]
    fn accuracy_and_confusion() {
        let cases = vec![case("a", "ready"), case("b", "blocked")];
        let rows = vec![row("a", "ready"), row("b", "ready")];
        let t = three_way(&rows, &cases);
        assert_eq!(t.n, 2);
        assert_eq!(t.correct, 1);
        assert_eq!(t.accuracy, 0.5);
        assert_eq!(t.confusion["blocked"]["ready"], 1);
    }

    #[test]
    fn blocked_metrics_treat_block_as_positive() {
        let cases = vec![
            case("a", "blocked"),
            case("b", "ready"),
            case("c", "blocked"),
        ];
        let rows = vec![row("a", "blocked"), row("b", "blocked"), row("c", "ready")];
        let b = blocked(&rows, &cases);
        assert_eq!((b.tp, b.fp, b.r#fn), (1, 1, 1));
        assert_eq!(b.precision, 0.5);
        assert_eq!(b.recall, 0.5);
        assert_eq!(b.over_block_rate, 0.5);
    }

    #[test]
    fn reason_accuracy_compares_sorted_sets() {
        let mut c = case("a", "blocked");
        c.expected.reasons = vec!["R5".into(), "R1".into()];
        let mut r = row("a", "blocked");
        r.reasons = vec!["R1".into(), "R5".into()];
        let acc = reason_accuracy(&[r], &[c]);
        assert_eq!((acc.n, acc.exact, acc.accuracy), (1, 1, 1.0));
    }
}
