//! One model client, stdlib HTTP via ureq — the Rust arm runner's call path.
//!
//! Same shape as `bench/llm.py`: the benchmark pins the model id, sends
//! `reasoning_effort: max` (the wire field pydantic-ai calls `thinking`), and
//! retries with a larger budget when reasoning consumes the completion.

pub const DEFAULT_MODEL: &str = "deepseek-v4-1-flash-1017";

pub fn chat(system: &str, prompt: &str, model: &str) -> Result<(String, u64), String> {
    let key =
        std::env::var("MISTRAL_API_KEY").map_err(|_| "MISTRAL_API_KEY is not set".to_string())?;
    let mut messages = Vec::new();
    if !system.is_empty() {
        messages.push(serde_json::json!({"role": "system", "content": system}));
    }
    messages.push(serde_json::json!({"role": "user", "content": prompt}));

    let mut last = String::new();
    for max_tokens in [6000u64, 12000, 24000, 48000] {
        let body = serde_json::json!({
            "model": model,
            "messages": messages,
            "temperature": 0.0,
            "max_tokens": max_tokens,
            "reasoning_effort": "max",
        });
        let response = ureq::post("https://api.mistral.ai/v1/chat/completions")
            .set("Authorization", &format!("Bearer {key}"))
            .set("Content-Type", "application/json")
            .timeout(std::time::Duration::from_secs(420))
            .send_string(&body.to_string());
        let payload: serde_json::Value = match response {
            Ok(resp) => serde_json::from_str(&resp.into_string().map_err(|e| e.to_string())?)
                .map_err(|e| e.to_string())?,
            Err(ureq::Error::Status(code, resp)) => {
                let text = resp.into_string().unwrap_or_default();
                return Err(format!("HTTP {code}: {}", &text[..text.len().min(300)]));
            }
            Err(e) => return Err(e.to_string()),
        };
        let content = &payload["choices"][0]["message"]["content"];
        let text = match content {
            serde_json::Value::String(s) => s.clone(),
            serde_json::Value::Array(parts) => parts
                .iter()
                .filter_map(|p| p.get("text").and_then(|t| t.as_str()))
                .collect::<Vec<_>>()
                .join(""),
            _ => String::new(),
        };
        let tokens = payload["usage"]["total_tokens"].as_u64().unwrap_or(0);
        if !text.trim().is_empty() {
            return Ok((text, tokens));
        }
        last = "reasoning consumed the completion budget".into();
    }
    Err(last)
}

/// The first JSON object in a model response (models wrap; do not be precious).
pub fn json_of(text: &str) -> Result<serde_json::Value, String> {
    let bytes: Vec<char> = text.chars().collect();
    let mut depth = 0i32;
    let mut start = None;
    for (i, ch) in bytes.iter().enumerate() {
        match ch {
            '{' => {
                if depth == 0 {
                    start = Some(i);
                }
                depth += 1;
            }
            '}' => {
                depth -= 1;
                if depth == 0 {
                    if let Some(s) = start {
                        let candidate: String = bytes[s..=i].iter().collect();
                        if let Ok(value) = serde_json::from_str(&candidate) {
                            return Ok(value);
                        }
                        start = None;
                    }
                }
            }
            _ => {}
        }
    }
    Err("no JSON object in model output".into())
}
