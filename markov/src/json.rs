//! Strict UTF-8 zero-floating-point JSON parser, canonical pretty/compact serializers,
//! and atomic file output helper.

use std::collections::BTreeSet;
use std::fs::{self, OpenOptions};
use std::io::Write;
use std::path::Path;
use std::sync::atomic::{AtomicU64, Ordering as AtomicOrdering};

use super::rational::BigInt;

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum JsonValue {
    Null,
    Bool(bool),
    Int(BigInt),
    Str(String),
    Array(Vec<JsonValue>),
    Object(Vec<(String, JsonValue)>),
}

impl JsonValue {
    pub fn type_name(&self) -> &'static str {
        match self {
            JsonValue::Null => "null",
            JsonValue::Bool(_) => "bool",
            JsonValue::Int(_) => "int",
            JsonValue::Str(_) => "str",
            JsonValue::Array(_) => "array",
            JsonValue::Object(_) => "object",
        }
    }

    pub fn as_object(&self, path: &str) -> Result<&[(String, JsonValue)], String> {
        match self {
            JsonValue::Object(entries) => Ok(entries.as_slice()),
            other => Err(format!("{path}: expected JSON object, got {}", other.type_name())),
        }
    }

    pub fn as_array(&self, path: &str) -> Result<&[JsonValue], String> {
        match self {
            JsonValue::Array(items) => Ok(items.as_slice()),
            other => Err(format!("{path}: expected JSON array, got {}", other.type_name())),
        }
    }

    pub fn as_str(&self, path: &str) -> Result<&str, String> {
        match self {
            JsonValue::Str(s) => Ok(s.as_str()),
            other => Err(format!("{path}: expected JSON string, got {}", other.type_name())),
        }
    }

    pub fn as_int(&self, path: &str) -> Result<&BigInt, String> {
        match self {
            JsonValue::Int(i) => Ok(i),
            other => Err(format!("{path}: expected strict integer, got {}", other.type_name())),
        }
    }

    pub fn as_i64(&self, path: &str) -> Result<i64, String> {
        let bi = self.as_int(path)?;
        bi.to_i64()
            .ok_or_else(|| format!("{path}: integer {bi} exceeds 64-bit signed range"))
    }

    pub fn obj_get(&self, key: &str) -> Option<&JsonValue> {
        if let JsonValue::Object(entries) = self {
            for (k, v) in entries {
                if k == key {
                    return Some(v);
                }
            }
        }
        None
    }

    pub fn obj_req(&self, path: &str, key: &str) -> Result<&JsonValue, String> {
        let entries = self.as_object(path)?;
        for (k, v) in entries {
            if k == key {
                return Ok(v);
            }
        }
        Err(format!("{path}: missing required field {key:?}"))
    }

    pub fn check_exact_keys(&self, path: &str, expected: &[&str]) -> Result<(), String> {
        let entries = self.as_object(path)?;
        let exp_set: BTreeSet<&str> = expected.iter().copied().collect();
        let act_set: BTreeSet<&str> = entries.iter().map(|(k, _)| k.as_str()).collect();
        let missing: Vec<&str> = exp_set.difference(&act_set).copied().collect();
        let extra: Vec<&str> = act_set.difference(&exp_set).copied().collect();
        if !missing.is_empty() || !extra.is_empty() {
            return Err(format!(
                "{path}: invalid object fields (missing={missing:?}, unexpected={extra:?})"
            ));
        }
        Ok(())
    }
}

struct Parser<'a> {
    bytes: &'a [u8],
    text: &'a str,
    pos: usize,
}

impl<'a> Parser<'a> {
    fn new(text: &'a str) -> Self {
        Self {
            bytes: text.as_bytes(),
            text,
            pos: 0,
        }
    }

    fn skip_ws(&mut self) {
        while self.pos < self.bytes.len() {
            match self.bytes[self.pos] {
                b' ' | b'\t' | b'\n' | b'\r' => self.pos += 1,
                _ => break,
            }
        }
    }

    fn starts_with_kw(&self, kw: &[u8]) -> bool {
        self.bytes[self.pos..].starts_with(kw)
    }

    fn parse_hex4(&mut self) -> Result<u16, String> {
        if self.pos + 4 > self.bytes.len() {
            return Err(format!("truncated \\u escape at byte {}", self.pos));
        }
        let mut val = 0_u16;
        for _ in 0..4 {
            let b = self.bytes[self.pos];
            self.pos += 1;
            let digit = match b {
                b'0'..=b'9' => (b - b'0') as u16,
                b'a'..=b'f' => (b - b'a' + 10) as u16,
                b'A'..=b'F' => (b - b'A' + 10) as u16,
                _ => return Err(format!("invalid hex digit in \\u escape at byte {}", self.pos)),
            };
            val = (val << 4) | digit;
        }
        Ok(val)
    }

    fn parse_string(&mut self) -> Result<String, String> {
        if self.pos >= self.bytes.len() || self.bytes[self.pos] != b'"' {
            return Err(format!("expected '\"' at byte {}", self.pos));
        }
        self.pos += 1;
        let mut out = String::new();
        while self.pos < self.bytes.len() {
            let b = self.bytes[self.pos];
            if b == b'"' {
                self.pos += 1;
                return Ok(out);
            }
            if b == b'\\' {
                self.pos += 1;
                if self.pos >= self.bytes.len() {
                    return Err("unterminated escape sequence in JSON string".to_string());
                }
                let esc = self.bytes[self.pos];
                self.pos += 1;
                match esc {
                    b'"' => out.push('"'),
                    b'\\' => out.push('\\'),
                    b'/' => out.push('/'),
                    b'b' => out.push('\u{0008}'),
                    b'f' => out.push('\u{000c}'),
                    b'n' => out.push('\n'),
                    b'r' => out.push('\r'),
                    b't' => out.push('\t'),
                    b'u' => {
                        let u1 = self.parse_hex4()?;
                        if (0xD800..=0xDBFF).contains(&u1) {
                            if self.pos + 2 > self.bytes.len()
                                || self.bytes[self.pos] != b'\\'
                                || self.bytes[self.pos + 1] != b'u'
                            {
                                return Err("unpaired high UTF-16 surrogate in JSON string".to_string());
                            }
                            self.pos += 2;
                            let u2 = self.parse_hex4()?;
                            if !(0xDC00..=0xDFFF).contains(&u2) {
                                return Err("invalid low UTF-16 surrogate in JSON string".to_string());
                            }
                            let cp = 0x10000 + (((u1 as u32 - 0xD800) << 10) | (u2 as u32 - 0xDC00));
                            let ch = char::from_u32(cp)
                                .ok_or_else(|| "invalid Unicode scalar from surrogate pair".to_string())?;
                            out.push(ch);
                        } else if (0xDC00..=0xDFFF).contains(&u1) {
                            return Err("unpaired low UTF-16 surrogate in JSON string".to_string());
                        } else {
                            let ch = char::from_u32(u1 as u32)
                                .ok_or_else(|| "invalid Unicode scalar in \\u escape".to_string())?;
                            out.push(ch);
                        }
                    }
                    other => {
                        return Err(format!(
                            "invalid escape '\\{}' in JSON string",
                            other as char
                        ))
                    }
                }
            } else if b < 0x20 {
                return Err(format!("unescaped control byte 0x{b:02x} in JSON string"));
            } else {
                let ch = self.text[self.pos..]
                    .chars()
                    .next()
                    .ok_or_else(|| "unexpected end of UTF-8 slice".to_string())?;
                out.push(ch);
                self.pos += ch.len_utf8();
            }
        }
        Err("unterminated JSON string".to_string())
    }

    fn parse_number(&mut self) -> Result<JsonValue, String> {
        let start = self.pos;
        let is_neg = if self.pos < self.bytes.len() && self.bytes[self.pos] == b'-' {
            self.pos += 1;
            true
        } else {
            false
        };
        if self.pos >= self.bytes.len() || !self.bytes[self.pos].is_ascii_digit() {
            return Err(format!("invalid JSON token at byte {start}"));
        }
        let d_start = self.pos;
        while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_digit() {
            self.pos += 1;
        }
        if self.pos - d_start > 1 && self.bytes[d_start] == b'0' {
            return Err(format!(
                "leading zero in JSON number {:?}",
                &self.text[start..self.pos]
            ));
        }
        if self.pos < self.bytes.len()
            && matches!(self.bytes[self.pos], b'.' | b'e' | b'E')
        {
            while self.pos < self.bytes.len()
                && matches!(
                    self.bytes[self.pos],
                    b'0'..=b'9' | b'.' | b'e' | b'E' | b'+' | b'-'
                )
            {
                self.pos += 1;
            }
            return Err(format!(
                "floating-point JSON literal is not permitted: {:?}",
                &self.text[start..self.pos]
            ));
        }
        let digits = &self.text[d_start..self.pos];
        if digits == "0" {
            return Ok(JsonValue::Int(BigInt::zero()));
        }
        let token = if is_neg {
            format!("-{digits}")
        } else {
            digits.to_string()
        };
        let val = BigInt::parse_strict(&token)?;
        Ok(JsonValue::Int(val))
    }

    fn parse_array(&mut self) -> Result<JsonValue, String> {
        self.pos += 1; // '['
        self.skip_ws();
        let mut items = Vec::new();
        if self.pos < self.bytes.len() && self.bytes[self.pos] == b']' {
            self.pos += 1;
            return Ok(JsonValue::Array(items));
        }
        loop {
            let val = self.parse_value()?;
            items.push(val);
            self.skip_ws();
            if self.pos >= self.bytes.len() {
                return Err("unterminated JSON array".to_string());
            }
            match self.bytes[self.pos] {
                b']' => {
                    self.pos += 1;
                    return Ok(JsonValue::Array(items));
                }
                b',' => {
                    self.pos += 1;
                    self.skip_ws();
                }
                other => {
                    return Err(format!(
                        "expected ',' or ']' in JSON array, got {:?}",
                        other as char
                    ))
                }
            }
        }
    }

    fn parse_object(&mut self) -> Result<JsonValue, String> {
        self.pos += 1; // '{'
        self.skip_ws();
        let mut entries: Vec<(String, JsonValue)> = Vec::new();
        let mut seen = BTreeSet::new();
        if self.pos < self.bytes.len() && self.bytes[self.pos] == b'}' {
            self.pos += 1;
            return Ok(JsonValue::Object(entries));
        }
        loop {
            self.skip_ws();
            let key = self.parse_string()?;
            if !seen.insert(key.clone()) {
                return Err(format!("duplicate JSON object key: {key:?}"));
            }
            self.skip_ws();
            if self.pos >= self.bytes.len() || self.bytes[self.pos] != b':' {
                return Err(format!("expected ':' after object key {key:?}"));
            }
            self.pos += 1;
            let val = self.parse_value()?;
            entries.push((key, val));
            self.skip_ws();
            if self.pos >= self.bytes.len() {
                return Err("unterminated JSON object".to_string());
            }
            match self.bytes[self.pos] {
                b'}' => {
                    self.pos += 1;
                    return Ok(JsonValue::Object(entries));
                }
                b',' => {
                    self.pos += 1;
                    self.skip_ws();
                }
                other => {
                    return Err(format!(
                        "expected ',' or '}}' in JSON object, got {:?}",
                        other as char
                    ))
                }
            }
        }
    }

    fn parse_value(&mut self) -> Result<JsonValue, String> {
        self.skip_ws();
        if self.pos >= self.bytes.len() {
            return Err("unexpected end of JSON input".to_string());
        }
        match self.bytes[self.pos] {
            b'"' => Ok(JsonValue::Str(self.parse_string()?)),
            b'[' => self.parse_array(),
            b'{' => self.parse_object(),
            b'n' if self.starts_with_kw(b"null") => {
                self.pos += 4;
                Ok(JsonValue::Null)
            }
            b't' if self.starts_with_kw(b"true") => {
                self.pos += 4;
                Ok(JsonValue::Bool(true))
            }
            b'f' if self.starts_with_kw(b"false") => {
                self.pos += 5;
                Ok(JsonValue::Bool(false))
            }
            b'N' if self.starts_with_kw(b"NaN") => {
                Err("non-finite JSON constant is not permitted: \"NaN\"".to_string())
            }
            b'I' if self.starts_with_kw(b"Infinity") => {
                Err("non-finite JSON constant is not permitted: \"Infinity\"".to_string())
            }
            b'-' if self.starts_with_kw(b"-Infinity") => {
                Err("non-finite JSON constant is not permitted: \"-Infinity\"".to_string())
            }
            _ => self.parse_number(),
        }
    }
}

pub fn parse_strict_json_bytes(raw_bytes: &[u8]) -> Result<JsonValue, String> {
    let text = std::str::from_utf8(raw_bytes)
        .map_err(|exc| format!("input is not valid UTF-8: {exc}"))?;
    if text.starts_with('\u{feff}') {
        return Err("UTF-8 BOM is not permitted in JSON input".to_string());
    }
    let mut parser = Parser::new(text);
    let val = parser.parse_value()?;
    parser.skip_ws();
    if parser.pos != parser.bytes.len() {
        return Err(format!(
            "trailing characters after JSON root at byte {}",
            parser.pos
        ));
    }
    Ok(val)
}

pub fn escape_json_ascii(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 2);
    out.push('"');
    for ch in s.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\u{0008}' => out.push_str("\\b"),
            '\u{000c}' => out.push_str("\\f"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => {
                out.push_str(&format!("\\u{:04x}", c as u32));
            }
            c if (c as u32) <= 0x7e => {
                out.push(c);
            }
            c if (c as u32) <= 0xffff => {
                out.push_str(&format!("\\u{:04x}", c as u32));
            }
            c => {
                let v = (c as u32) - 0x10000;
                let hi = 0xd800 | ((v >> 10) & 0x3ff);
                let lo = 0xdc00 | (v & 0x3ff);
                out.push_str(&format!("\\u{hi:04x}\\u{lo:04x}"));
            }
        }
    }
    out.push('"');
    out
}

fn fmt_pretty_into(val: &JsonValue, lvl: usize, out: &mut String) {
    match val {
        JsonValue::Null => out.push_str("null"),
        JsonValue::Bool(true) => out.push_str("true"),
        JsonValue::Bool(false) => out.push_str("false"),
        JsonValue::Int(i) => out.push_str(&i.to_string()),
        JsonValue::Str(s) => out.push_str(&escape_json_ascii(s)),
        JsonValue::Array(items) => {
            if items.is_empty() {
                out.push_str("[]");
            } else {
                out.push_str("[\n");
                let child_pad = "  ".repeat(lvl + 1);
                for (idx, item) in items.iter().enumerate() {
                    out.push_str(&child_pad);
                    fmt_pretty_into(item, lvl + 1, out);
                    if idx + 1 < items.len() {
                        out.push_str(",\n");
                    } else {
                        out.push('\n');
                    }
                }
                out.push_str(&"  ".repeat(lvl));
                out.push(']');
            }
        }
        JsonValue::Object(entries) => {
            if entries.is_empty() {
                out.push_str("{}");
            } else {
                out.push_str("{\n");
                let child_pad = "  ".repeat(lvl + 1);
                for (idx, (k, v)) in entries.iter().enumerate() {
                    out.push_str(&child_pad);
                    out.push_str(&escape_json_ascii(k));
                    out.push_str(": ");
                    fmt_pretty_into(v, lvl + 1, out);
                    if idx + 1 < entries.len() {
                        out.push_str(",\n");
                    } else {
                        out.push('\n');
                    }
                }
                out.push_str(&"  ".repeat(lvl));
                out.push('}');
            }
        }
    }
}

pub fn dumps_pretty(val: &JsonValue) -> String {
    let mut out = String::new();
    fmt_pretty_into(val, 0, &mut out);
    out.push('\n');
    out
}

fn fmt_compact_into(val: &JsonValue, sort_keys: bool, out: &mut String) {
    match val {
        JsonValue::Null => out.push_str("null"),
        JsonValue::Bool(true) => out.push_str("true"),
        JsonValue::Bool(false) => out.push_str("false"),
        JsonValue::Int(i) => out.push_str(&i.to_string()),
        JsonValue::Str(s) => out.push_str(&escape_json_ascii(s)),
        JsonValue::Array(items) => {
            out.push('[');
            for (idx, item) in items.iter().enumerate() {
                if idx > 0 {
                    out.push(',');
                }
                fmt_compact_into(item, sort_keys, out);
            }
            out.push(']');
        }
        JsonValue::Object(entries) => {
            out.push('{');
            if sort_keys {
                let mut indices: Vec<usize> = (0..entries.len()).collect();
                indices.sort_by(|&a, &b| entries[a].0.cmp(&entries[b].0));
                for (pos, idx) in indices.iter().enumerate() {
                    if pos > 0 {
                        out.push(',');
                    }
                    out.push_str(&escape_json_ascii(&entries[*idx].0));
                    out.push(':');
                    fmt_compact_into(&entries[*idx].1, sort_keys, out);
                }
            } else {
                for (idx, (k, v)) in entries.iter().enumerate() {
                    if idx > 0 {
                        out.push(',');
                    }
                    out.push_str(&escape_json_ascii(k));
                    out.push(':');
                    fmt_compact_into(v, sort_keys, out);
                }
            }
            out.push('}');
        }
    }
}

pub fn dumps_compact(val: &JsonValue, sort_keys: bool) -> String {
    let mut out = String::new();
    fmt_compact_into(val, sort_keys, &mut out);
    out
}

static TMP_COUNTER: AtomicU64 = AtomicU64::new(0);

pub fn write_atomic(output_path: &Path, payload: &[u8]) -> Result<(), String> {
    let parent = match output_path.parent() {
        Some(p) if !p.as_os_str().is_empty() => p,
        _ => Path::new("."),
    };
    if !parent.is_dir() {
        return Err(format!("output directory does not exist: {}", parent.display()));
    }
    let fname = output_path
        .file_name()
        .and_then(|s| s.to_str())
        .unwrap_or("output.json");
    let pid = std::process::id();
    let seq = TMP_COUNTER.fetch_add(1, AtomicOrdering::Relaxed);
    let tmp_path = parent.join(format!(".{fname}.tmp.{pid}.{seq}"));

    let write_res = (|| -> Result<(), String> {
        let mut file = OpenOptions::new()
            .write(true)
            .create_new(true)
            .open(&tmp_path)
            .map_err(|e| format!("failed to create temporary file {}: {e}", tmp_path.display()))?;
        file.write_all(payload)
            .map_err(|e| format!("failed to write temporary file {}: {e}", tmp_path.display()))?;
        file.sync_all()
            .map_err(|e| format!("failed to sync temporary file {}: {e}", tmp_path.display()))?;
        Ok(())
    })();

    if let Err(err) = write_res {
        let _ = fs::remove_file(&tmp_path);
        return Err(err);
    }

    if let Err(err) = fs::rename(&tmp_path, output_path) {
        let _ = fs::remove_file(&tmp_path);
        return Err(format!(
            "failed to atomically replace {}: {err}",
            output_path.display()
        ));
    }
    Ok(())
}
