//! Type-preserving disjoint-lineage empirical Markov kernel estimator (`estimate`)
//! and reread validator (`validate_empirical`), matching `markov/empirical.py`.

use std::collections::{BTreeMap, BTreeSet};

use super::json::{dumps_compact, parse_strict_json_bytes, JsonValue};
use super::rational::{BigInt, BigRational};
use super::sha256::sha256_hex;

pub const EVIDENCE_KIND_EMPIRICAL: &str = "trace_estimated_kernel";
pub const EMPIRICAL_CONTRACT_V1: &str = "aod.markov.empirical.v1";

pub fn contains_bool(val: &JsonValue) -> bool {
    match val {
        JsonValue::Bool(_) => true,
        JsonValue::Array(items) => items.iter().any(contains_bool),
        _ => false,
    }
}

pub fn validate_state_json_value(val: &JsonValue, path: &str, allow_bool: bool) -> Result<(), String> {
    match val {
        JsonValue::Int(_) => Ok(()),
        JsonValue::Bool(b) => {
            if !allow_bool {
                Err(format!(
                    "{path}: boolean state {b} is not permitted unless bool is declared in state_space"
                ))
            } else {
                Ok(())
            }
        }
        JsonValue::Str(s) => {
            if s.is_empty() {
                Err(format!("{path}: state string must be non-empty"))
            } else {
                Ok(())
            }
        }
        JsonValue::Array(items) if !items.is_empty() => {
            for (idx, item) in items.iter().enumerate() {
                validate_state_json_value(item, &format!("{path}[{idx}]"), allow_bool)?;
            }
            Ok(())
        }
        other => Err(format!(
            "{path}: unsupported state representation {}",
            other.type_name()
        )),
    }
}

pub fn canonical_state_key(val: &JsonValue, path: &str, allow_bool: bool) -> Result<String, String> {
    validate_state_json_value(val, path, allow_bool)?;
    Ok(dumps_compact(val, true))
}

pub fn validate_canonical_state_key_str(key: &str, path: &str) -> Result<String, String> {
    if key.is_empty() {
        return Err(format!("{path}: state key string must be non-empty"));
    }
    let parsed = parse_strict_json_bytes(key.as_bytes())
        .map_err(|e| format!("{path}: invalid canonical JSON state key {key:?}: {e}"))?;
    let recanon = canonical_state_key(&parsed, path, true)?;
    if recanon != key {
        return Err(format!(
            "{path}: non-canonical state key {key:?} (expected {recanon:?})"
        ));
    }
    Ok(recanon)
}

#[derive(Clone, Debug)]
struct NormalizedHistory {
    history_id: String,
    lineage_id: String,
    run_id: String,
    states: Vec<String>,
    record_sha256: String,
}

fn validate_history_list(
    histories_val: &JsonValue,
    split_name: &str,
    declared_set: Option<&BTreeSet<String>>,
    allow_bool: bool,
) -> Result<Vec<NormalizedHistory>, String> {
    let arr = histories_val.as_array(split_name)?;
    if arr.is_empty() {
        return Err(format!(
            "{split_name}: expected non-empty list of trajectory records"
        ));
    }
    let mut seen_ids = BTreeSet::new();
    let mut out = Vec::with_capacity(arr.len());
    for (idx, raw) in arr.iter().enumerate() {
        let path = format!("{split_name}[{idx}]");
        let _ = raw.as_object(&path)?;
        let hid = raw
            .obj_req(&path, "history_id")?
            .as_str(&format!("{path}.history_id"))?
            .to_string();
        if hid.is_empty() {
            return Err(format!("{path}.history_id: expected non-empty string"));
        }
        if !seen_ids.insert(hid.clone()) {
            return Err(format!("{split_name}: duplicate history_id {hid:?}"));
        }

        let lineage_id = match raw.obj_get("lineage_id") {
            Some(v) => {
                let s = v.as_str(&format!("{path}.lineage_id"))?;
                if s.is_empty() {
                    return Err(format!("{path}.lineage_id: expected non-empty string"));
                }
                s.to_string()
            }
            None => hid.clone(),
        };

        let run_id = match raw.obj_get("run_id") {
            Some(v) => {
                let s = v.as_str(&format!("{path}.run_id"))?;
                if s.is_empty() {
                    return Err(format!("{path}.run_id: expected non-empty string"));
                }
                s.to_string()
            }
            None => lineage_id.clone(),
        };

        let window_json = match raw.obj_get("window") {
            None | Some(JsonValue::Null) => JsonValue::Null,
            Some(w) => {
                let w_arr = w.as_array(&format!("{path}.window"))?;
                if w_arr.len() != 2 {
                    return Err(format!("{path}.window: expected [start_cut, end_cut]"));
                }
                let w0 = w_arr[0].as_int(&format!("{path}.window[0]"))?;
                let w1 = w_arr[1].as_int(&format!("{path}.window[1]"))?;
                if w0 > w1 {
                    return Err(format!("{path}.window: start_cut > end_cut"));
                }
                JsonValue::Array(vec![JsonValue::Int(w0.clone()), JsonValue::Int(w1.clone())])
            }
        };

        let states_arr = raw
            .obj_req(&path, "states")?
            .as_array(&format!("{path}.states"))?;
        if states_arr.len() < 2 {
            return Err(format!(
                "{path}.states: expected ordered state sequence of length >= 2"
            ));
        }
        let mut states = Vec::with_capacity(states_arr.len());
        for (s_idx, st_val) in states_arr.iter().enumerate() {
            let key = canonical_state_key(st_val, &format!("{path}.states[{s_idx}]"), allow_bool)?;
            if let Some(dset) = declared_set {
                if !dset.contains(&key) {
                    return Err(format!(
                        "{path}.states[{s_idx}]: state {key:?} is outside declared state_space"
                    ));
                }
            }
            states.push(key);
        }

        let canon_obj = JsonValue::Object(vec![
            ("history_id".to_string(), JsonValue::Str(hid.clone())),
            ("lineage_id".to_string(), JsonValue::Str(lineage_id.clone())),
            ("run_id".to_string(), JsonValue::Str(run_id.clone())),
            (
                "states".to_string(),
                JsonValue::Array(states.iter().cloned().map(JsonValue::Str).collect()),
            ),
            ("window".to_string(), window_json),
        ]);
        let canon_bytes = dumps_compact(&canon_obj, true);
        let record_sha256 = sha256_hex(canon_bytes.as_bytes());

        out.push(NormalizedHistory {
            history_id: hid,
            lineage_id,
            run_id,
            states,
            record_sha256,
        });
    }
    Ok(out)
}

pub fn estimate_from_bytes(input_bytes: &[u8]) -> Result<JsonValue, String> {
    let doc = parse_strict_json_bytes(input_bytes)?;
    let entries = doc.as_object("$")?;
    let allowed: BTreeSet<&str> = BTreeSet::from([
        "train_histories",
        "held_out_histories",
        "state_space",
        "projection",
        "smoothing",
        "manufactured_rows",
    ]);
    let extra: Vec<&str> = entries
        .iter()
        .map(|(k, _)| k.as_str())
        .filter(|k| !allowed.contains(k))
        .collect();
    if !extra.is_empty() {
        return Err(format!("unexpected empirical setup fields: {extra:?}"));
    }

    let projection = match doc.obj_get("projection") {
        Some(v) => {
            let s = v.as_str("$.projection")?;
            if s.is_empty() {
                return Err("projection must be a non-empty string".to_string());
            }
            s.to_string()
        }
        None => "identity".to_string(),
    };

    let smoothing = match doc.obj_get("smoothing") {
        Some(v) => v.as_str("$.smoothing")?,
        None => "none",
    };
    if smoothing != "none" {
        return Err(format!(
            "smoothing={smoothing:?} is not permitted: unvisited rows must remain 'undefined'"
        ));
    }

    if let Some(mrows) = doc.obj_get("manufactured_rows") {
        match mrows {
            JsonValue::Null => {}
            JsonValue::Object(m) if m.is_empty() => {}
            _ => {
                return Err(
                    "manufactured_rows is not permitted: cannot manufacture unobserved state rows"
                        .to_string(),
                )
            }
        }
    }

    let mut ordered_states: Vec<String> = Vec::new();
    let mut declared_set: Option<BTreeSet<String>> = None;
    let mut allow_bool = false;

    if let Some(ss_val) = doc.obj_get("state_space") {
        if *ss_val != JsonValue::Null {
            let ss_arr = ss_val.as_array("$.state_space")?;
            if ss_arr.is_empty() {
                return Err("state_space must be a non-empty sequence when provided".to_string());
            }
            allow_bool = ss_arr.iter().any(contains_bool);
            let mut dset = BTreeSet::new();
            for (idx, item) in ss_arr.iter().enumerate() {
                let key = canonical_state_key(item, &format!("state_space[{idx}]"), true)?;
                if !dset.insert(key.clone()) {
                    return Err(format!("state_space: duplicate canonical state key {key:?}"));
                }
                ordered_states.push(key);
            }
            declared_set = Some(dset);
        }
    }

    let train_val = doc.obj_req("$", "train_histories")?;
    let held_val = doc.obj_req("$", "held_out_histories")?;
    let train_norm = validate_history_list(
        train_val,
        "train_histories",
        declared_set.as_ref(),
        allow_bool,
    )?;
    let held_norm = validate_history_list(
        held_val,
        "held_out_histories",
        declared_set.as_ref(),
        allow_bool,
    )?;

    let train_hids: BTreeSet<String> = train_norm.iter().map(|h| h.history_id.clone()).collect();
    let held_hids: BTreeSet<String> = held_norm.iter().map(|h| h.history_id.clone()).collect();
    let shared_hids: Vec<String> = train_hids.intersection(&held_hids).cloned().collect();
    if !shared_hids.is_empty() {
        return Err(format!(
            "train/held-out history_id leakage detected: {shared_hids:?}"
        ));
    }

    let train_lins: BTreeSet<String> = train_norm.iter().map(|h| h.lineage_id.clone()).collect();
    let held_lins: BTreeSet<String> = held_norm.iter().map(|h| h.lineage_id.clone()).collect();
    let shared_lins: Vec<String> = train_lins.intersection(&held_lins).cloned().collect();
    if !shared_lins.is_empty() {
        return Err(format!(
            "train/held-out lineage_id leakage detected: {shared_lins:?}"
        ));
    }

    let train_runs: BTreeSet<String> = train_norm.iter().map(|h| h.run_id.clone()).collect();
    let held_runs: BTreeSet<String> = held_norm.iter().map(|h| h.run_id.clone()).collect();
    let shared_runs: Vec<String> = train_runs.intersection(&held_runs).cloned().collect();
    if !shared_runs.is_empty() {
        return Err(format!(
            "train/held-out run_id leakage detected: {shared_runs:?}"
        ));
    }

    if declared_set.is_none() {
        let mut seen = BTreeSet::new();
        for rec in train_norm.iter().chain(held_norm.iter()) {
            for st in &rec.states {
                if seen.insert(st.clone()) {
                    ordered_states.push(st.clone());
                }
            }
        }
    }

    let n_states = ordered_states.len();
    let state_idx: BTreeMap<String, usize> = ordered_states
        .iter()
        .enumerate()
        .map(|(i, s)| (s.clone(), i))
        .collect();

    let mut train_exp = vec![0_u64; n_states];
    let mut train_trans = vec![vec![0_u64; n_states]; n_states];
    let mut total_train_transitions = 0_u64;

    for rec in &train_norm {
        for pair in rec.states.windows(2) {
            let si = state_idx[&pair[0]];
            let di = state_idx[&pair[1]];
            train_exp[si] += 1;
            train_trans[si][di] += 1;
            total_train_transitions += 1;
        }
    }

    let mut state_rows_entries = Vec::with_capacity(n_states);
    let mut train_probs: Vec<Option<Vec<BigRational>>> = vec![None; n_states];

    for (si, st) in ordered_states.iter().enumerate() {
        let exp_n = train_exp[si];
        let mut unobs = Vec::new();
        for (di, dst) in ordered_states.iter().enumerate() {
            if train_trans[si][di] == 0 {
                unobs.push(JsonValue::Str(dst.clone()));
            }
        }

        if exp_n == 0 {
            state_rows_entries.push((
                st.clone(),
                JsonValue::Object(vec![
                    ("state".to_string(), JsonValue::Str(st.clone())),
                    ("status".to_string(), JsonValue::Str("undefined".to_string())),
                    ("exposure_count".to_string(), JsonValue::Int(BigInt::zero())),
                    ("transition_counts".to_string(), JsonValue::Object(Vec::new())),
                    ("unobserved_transitions".to_string(), JsonValue::Array(unobs)),
                    ("transition_masses".to_string(), JsonValue::Object(Vec::new())),
                ]),
            ));
        } else {
            let mut probs = Vec::with_capacity(n_states);
            let mut tc_entries = Vec::new();
            let mut tm_entries = Vec::new();
            for (di, dst) in ordered_states.iter().enumerate() {
                let cnt = train_trans[si][di];
                let p = BigRational::from_u64_ratio(cnt, exp_n)?;
                if cnt > 0 {
                    tc_entries.push((dst.clone(), JsonValue::Int(BigInt::from_u64(cnt))));
                    tm_entries.push((dst.clone(), JsonValue::Str(p.to_canonical_string())));
                }
                probs.push(p);
            }
            train_probs[si] = Some(probs);
            state_rows_entries.push((
                st.clone(),
                JsonValue::Object(vec![
                    ("state".to_string(), JsonValue::Str(st.clone())),
                    ("status".to_string(), JsonValue::Str("supported".to_string())),
                    (
                        "exposure_count".to_string(),
                        JsonValue::Int(BigInt::from_u64(exp_n)),
                    ),
                    ("transition_counts".to_string(), JsonValue::Object(tc_entries)),
                    ("unobserved_transitions".to_string(), JsonValue::Array(unobs)),
                    ("transition_masses".to_string(), JsonValue::Object(tm_entries)),
                ]),
            ));
        }
    }

    let mut held_exp = vec![0_u64; n_states];
    let mut held_trans = vec![vec![0_u64; n_states]; n_states];
    let mut total_held_transitions = 0_u64;
    let mut supported_held_transitions = 0_u64;
    let mut undefined_held_transitions = 0_u64;
    let mut brier_losses: Vec<BigRational> = Vec::new();
    let mut encountered_undefined: BTreeSet<String> = BTreeSet::new();

    for rec in &held_norm {
        for pair in rec.states.windows(2) {
            let si = state_idx[&pair[0]];
            let di = state_idx[&pair[1]];
            held_exp[si] += 1;
            held_trans[si][di] += 1;
            total_held_transitions += 1;
            match &train_probs[si] {
                None => {
                    undefined_held_transitions += 1;
                    encountered_undefined.insert(pair[0].clone());
                }
                Some(row_p) => {
                    supported_held_transitions += 1;
                    let mut step_loss = BigRational::zero();
                    for k in 0..n_states {
                        let ind = if k == di {
                            BigRational::one()
                        } else {
                            BigRational::zero()
                        };
                        let diff = ind.sub_ref(&row_p[k]);
                        step_loss = step_loss.add_ref(&diff.mul_ref(&diff));
                    }
                    brier_losses.push(step_loss);
                }
            }
        }
    }

    let half = BigRational::from_u64_ratio(1, 2)?;
    let mut per_state_entries = Vec::with_capacity(n_states);
    for (si, st) in ordered_states.iter().enumerate() {
        let n_tr = train_exp[si];
        let n_ho = held_exp[si];
        let mut ho_counts = Vec::new();
        for (di, dst) in ordered_states.iter().enumerate() {
            let cnt = held_trans[si][di];
            if cnt > 0 {
                ho_counts.push((dst.clone(), JsonValue::Int(BigInt::from_u64(cnt))));
            }
        }
        if n_tr == 0 {
            per_state_entries.push((
                st.clone(),
                JsonValue::Object(vec![
                    ("state".to_string(), JsonValue::Str(st.clone())),
                    ("row_status".to_string(), JsonValue::Str("undefined".to_string())),
                    ("train_exposure_count".to_string(), JsonValue::Int(BigInt::zero())),
                    (
                        "held_out_exposure_count".to_string(),
                        JsonValue::Int(BigInt::from_u64(n_ho)),
                    ),
                    (
                        "held_out_transition_counts".to_string(),
                        JsonValue::Object(ho_counts),
                    ),
                    ("tv_residual".to_string(), JsonValue::Str("undefined".to_string())),
                    (
                        "max_sampling_variance_bound".to_string(),
                        JsonValue::Str("undefined".to_string()),
                    ),
                ]),
            ));
        } else if n_ho == 0 {
            let var_b = BigRational::from_u64_ratio(1, 4 * n_tr)?;
            per_state_entries.push((
                st.clone(),
                JsonValue::Object(vec![
                    ("state".to_string(), JsonValue::Str(st.clone())),
                    ("row_status".to_string(), JsonValue::Str("supported".to_string())),
                    (
                        "train_exposure_count".to_string(),
                        JsonValue::Int(BigInt::from_u64(n_tr)),
                    ),
                    ("held_out_exposure_count".to_string(), JsonValue::Int(BigInt::zero())),
                    (
                        "held_out_transition_counts".to_string(),
                        JsonValue::Object(Vec::new()),
                    ),
                    ("tv_residual".to_string(), JsonValue::Str("undefined".to_string())),
                    (
                        "max_sampling_variance_bound".to_string(),
                        JsonValue::Str(var_b.to_canonical_string()),
                    ),
                ]),
            ));
        } else {
            let row_p = train_probs[si].as_ref().unwrap();
            let mut l1 = BigRational::zero();
            for di in 0..n_states {
                let ho_p = BigRational::from_u64_ratio(held_trans[si][di], n_ho)?;
                l1 = l1.add_ref(&ho_p.sub_ref(&row_p[di]).abs());
            }
            let tv_res = l1.mul_ref(&half);
            let var_b = BigRational::from_u64_ratio(1, 4 * n_tr)?
                .add_ref(&BigRational::from_u64_ratio(1, 4 * n_ho)?);
            per_state_entries.push((
                st.clone(),
                JsonValue::Object(vec![
                    ("state".to_string(), JsonValue::Str(st.clone())),
                    ("row_status".to_string(), JsonValue::Str("supported".to_string())),
                    (
                        "train_exposure_count".to_string(),
                        JsonValue::Int(BigInt::from_u64(n_tr)),
                    ),
                    (
                        "held_out_exposure_count".to_string(),
                        JsonValue::Int(BigInt::from_u64(n_ho)),
                    ),
                    (
                        "held_out_transition_counts".to_string(),
                        JsonValue::Object(ho_counts),
                    ),
                    (
                        "tv_residual".to_string(),
                        JsonValue::Str(tv_res.to_canonical_string()),
                    ),
                    (
                        "max_sampling_variance_bound".to_string(),
                        JsonValue::Str(var_b.to_canonical_string()),
                    ),
                ]),
            ));
        }
    }

    let (mean_brier_str, brier_var_str) = if supported_held_transitions > 0 {
        let mut sum_b = BigRational::zero();
        for b in &brier_losses {
            sum_b = sum_b.add_ref(b);
        }
        let inv_n = BigRational::from_u64_ratio(1, supported_held_transitions)?;
        let mean_b = sum_b.mul_ref(&inv_n);
        let var_s = if supported_held_transitions > 1 {
            let mut sq_sum = BigRational::zero();
            for b in &brier_losses {
                let d = b.sub_ref(&mean_b);
                sq_sum = sq_sum.add_ref(&d.mul_ref(&d));
            }
            let denom = supported_held_transitions * (supported_held_transitions - 1);
            let var = sq_sum.mul_ref(&BigRational::from_u64_ratio(1, denom)?);
            var.to_canonical_string()
        } else {
            "undefined".to_string()
        };
        (mean_b.to_canonical_string(), var_s)
    } else {
        ("undefined".to_string(), "undefined".to_string())
    };

    let record = JsonValue::Object(vec![
        (
            "contract".to_string(),
            JsonValue::Str(EMPIRICAL_CONTRACT_V1.to_string()),
        ),
        (
            "evidence_kind".to_string(),
            JsonValue::Str(EVIDENCE_KIND_EMPIRICAL.to_string()),
        ),
        ("projection".to_string(), JsonValue::Str(projection)),
        ("smoothing".to_string(), JsonValue::Str("none".to_string())),
        (
            "uncertainty_assumptions".to_string(),
            JsonValue::Str(
                "Conditional independent multinomial transitions per supported state row; unsmoothed counts preserved; zero-exposure rows remain undefined.".to_string(),
            ),
        ),
        (
            "state_space".to_string(),
            JsonValue::Array(ordered_states.iter().cloned().map(JsonValue::Str).collect()),
        ),
        (
            "train_summary".to_string(),
            JsonValue::Object(vec![
                (
                    "history_ids".to_string(),
                    JsonValue::Array(
                        train_norm
                            .iter()
                            .map(|h| JsonValue::Str(h.history_id.clone()))
                            .collect(),
                    ),
                ),
                (
                    "lineage_ids".to_string(),
                    JsonValue::Array(train_lins.into_iter().map(JsonValue::Str).collect()),
                ),
                (
                    "history_sha256".to_string(),
                    JsonValue::Object(
                        train_norm
                            .iter()
                            .map(|h| {
                                (
                                    h.history_id.clone(),
                                    JsonValue::Str(h.record_sha256.clone()),
                                )
                            })
                            .collect(),
                    ),
                ),
                (
                    "total_transitions".to_string(),
                    JsonValue::Int(BigInt::from_u64(total_train_transitions)),
                ),
            ]),
        ),
        (
            "held_out_summary".to_string(),
            JsonValue::Object(vec![
                (
                    "history_ids".to_string(),
                    JsonValue::Array(
                        held_norm
                            .iter()
                            .map(|h| JsonValue::Str(h.history_id.clone()))
                            .collect(),
                    ),
                ),
                (
                    "lineage_ids".to_string(),
                    JsonValue::Array(held_lins.into_iter().map(JsonValue::Str).collect()),
                ),
                (
                    "history_sha256".to_string(),
                    JsonValue::Object(
                        held_norm
                            .iter()
                            .map(|h| {
                                (
                                    h.history_id.clone(),
                                    JsonValue::Str(h.record_sha256.clone()),
                                )
                            })
                            .collect(),
                    ),
                ),
                (
                    "total_transitions".to_string(),
                    JsonValue::Int(BigInt::from_u64(total_held_transitions)),
                ),
            ]),
        ),
        ("state_rows".to_string(), JsonValue::Object(state_rows_entries)),
        (
            "held_out_evaluation".to_string(),
            JsonValue::Object(vec![
                (
                    "supported_transitions".to_string(),
                    JsonValue::Int(BigInt::from_u64(supported_held_transitions)),
                ),
                (
                    "undefined_row_transitions".to_string(),
                    JsonValue::Int(BigInt::from_u64(undefined_held_transitions)),
                ),
                (
                    "encountered_undefined_states".to_string(),
                    JsonValue::Array(
                        encountered_undefined.into_iter().map(JsonValue::Str).collect(),
                    ),
                ),
                (
                    "mean_brier_loss_supported".to_string(),
                    JsonValue::Str(mean_brier_str),
                ),
                (
                    "brier_mean_variance_estimate".to_string(),
                    JsonValue::Str(brier_var_str),
                ),
                ("per_state".to_string(), JsonValue::Object(per_state_entries)),
            ]),
        ),
    ]);

    validate_empirical_value(&record)?;
    Ok(record)
}

pub fn validate_empirical_bytes(record_bytes: &[u8]) -> Result<(), String> {
    let record = parse_strict_json_bytes(record_bytes)?;
    validate_empirical_value(&record)
}

pub fn validate_empirical_value(record: &JsonValue) -> Result<(), String> {
    let _ = record.as_object("$")?;
    let contract = record.obj_req("$", "contract")?.as_str("$.contract")?;
    if contract != EMPIRICAL_CONTRACT_V1 {
        return Err(format!(
            "invalid contract {contract:?} (expected {EMPIRICAL_CONTRACT_V1:?})"
        ));
    }
    let ev = record
        .obj_req("$", "evidence_kind")?
        .as_str("$.evidence_kind")?;
    if ev != EVIDENCE_KIND_EMPIRICAL {
        return Err(format!(
            "invalid evidence_kind {ev:?} (expected {EVIDENCE_KIND_EMPIRICAL:?})"
        ));
    }
    let sm = record.obj_req("$", "smoothing")?.as_str("$.smoothing")?;
    if sm != "none" {
        return Err(format!("unsupported smoothing {sm:?}"));
    }

    let ss_arr = record
        .obj_req("$", "state_space")?
        .as_array("$.state_space")?;
    if ss_arr.is_empty() {
        return Err("state_space must be a non-empty list of canonical state keys".to_string());
    }
    let mut state_space = Vec::with_capacity(ss_arr.len());
    let mut state_space_set = BTreeSet::new();
    for (idx, item) in ss_arr.iter().enumerate() {
        let raw_k = item.as_str(&format!("state_space[{idx}]"))?;
        let key = validate_canonical_state_key_str(raw_k, &format!("state_space[{idx}]"))?;
        if !state_space_set.insert(key.clone()) {
            return Err(format!("state_space: duplicate canonical state key {key:?}"));
        }
        state_space.push(key);
    }

    let tr_sum = record.obj_req("$", "train_summary")?;
    let ho_sum = record.obj_req("$", "held_out_summary")?;
    let tr_hids_arr = tr_sum
        .obj_req("$.train_summary", "history_ids")?
        .as_array("$.train_summary.history_ids")?;
    let ho_hids_arr = ho_sum
        .obj_req("$.held_out_summary", "history_ids")?
        .as_array("$.held_out_summary.history_ids")?;
    if tr_hids_arr.is_empty() || ho_hids_arr.is_empty() {
        return Err("history_ids must be non-empty".to_string());
    }
    let mut tr_hids = BTreeSet::new();
    for v in tr_hids_arr {
        tr_hids.insert(v.as_str("train.history_id")?.to_string());
    }
    let mut ho_hids = BTreeSet::new();
    for v in ho_hids_arr {
        ho_hids.insert(v.as_str("held.history_id")?.to_string());
    }
    let shared_h: Vec<String> = tr_hids.intersection(&ho_hids).cloned().collect();
    if !shared_h.is_empty() {
        return Err(format!("record contains leaked history_ids: {shared_h:?}"));
    }

    let tr_lins_arr = tr_sum
        .obj_req("$.train_summary", "lineage_ids")?
        .as_array("$.train_summary.lineage_ids")?;
    let ho_lins_arr = ho_sum
        .obj_req("$.held_out_summary", "lineage_ids")?
        .as_array("$.held_out_summary.lineage_ids")?;
    if tr_lins_arr.is_empty() || ho_lins_arr.is_empty() {
        return Err("lineage_ids must be non-empty".to_string());
    }
    let mut tr_lins = BTreeSet::new();
    for v in tr_lins_arr {
        tr_lins.insert(v.as_str("train.lineage_id")?.to_string());
    }
    let mut ho_lins = BTreeSet::new();
    for v in ho_lins_arr {
        ho_lins.insert(v.as_str("held.lineage_id")?.to_string());
    }
    let shared_l: Vec<String> = tr_lins.intersection(&ho_lins).cloned().collect();
    if !shared_l.is_empty() {
        return Err(format!("record contains leaked lineage_ids: {shared_l:?}"));
    }

    let rows = record.obj_req("$", "state_rows")?.as_object("$.state_rows")?;
    if rows.is_empty() {
        return Err("state_rows must be a non-empty object".to_string());
    }
    let row_keys: BTreeSet<String> = rows.iter().map(|(k, _)| k.clone()).collect();
    if row_keys != state_space_set {
        return Err("state_rows keys must match declared state_space".to_string());
    }

    for (st, row) in rows {
        let rpath = format!("state_rows[{st:?}]");
        let _ = row.as_object(&rpath)?;
        let row_st = row.obj_req(&rpath, "state")?.as_str(&format!("{rpath}.state"))?;
        if row_st != st {
            return Err(format!("{rpath}.state mismatch: got {row_st:?}, expected {st:?}"));
        }
        let exp_bi = row
            .obj_req(&rpath, "exposure_count")?
            .as_int(&format!("{rpath}.exposure_count"))?;
        if exp_bi.is_negative() {
            return Err(format!("{rpath}.exposure_count must be non-negative"));
        }

        let tc_entries = row
            .obj_req(&rpath, "transition_counts")?
            .as_object(&format!("{rpath}.transition_counts"))?;
        let mut count_sum = BigInt::zero();
        let mut tc_map: BTreeMap<String, BigInt> = BTreeMap::new();
        for (dst, cnt_v) in tc_entries {
            if !state_space_set.contains(dst) {
                return Err(format!(
                    "{rpath}.transition_counts[{dst:?}]: target outside state_space"
                ));
            }
            let c_bi = cnt_v.as_int(&format!("{rpath}.transition_counts[{dst:?}]"))?;
            if c_bi.is_negative() {
                return Err(format!(
                    "{rpath}.transition_counts[{dst:?}] must be non-negative"
                ));
            }
            count_sum = count_sum.add_ref(c_bi);
            tc_map.insert(dst.clone(), c_bi.clone());
        }
        if &count_sum != exp_bi {
            return Err(format!(
                "{rpath}: exposure_count={exp_bi} disagrees with sum(transition_counts)={count_sum}"
            ));
        }

        let status = row.obj_req(&rpath, "status")?.as_str(&format!("{rpath}.status"))?;
        let tm_val = row.obj_req(&rpath, "transition_masses")?;

        if exp_bi.is_zero() {
            if status != "undefined" {
                return Err(format!("{rpath}: zero-exposure row must have status='undefined'"));
            }
            if !tc_entries.is_empty() {
                return Err(format!("{rpath}: zero-exposure row must have empty transition_counts"));
            }
            let tm_entries = tm_val.as_object(&format!("{rpath}.transition_masses"))?;
            if !tm_entries.is_empty() {
                return Err(format!(
                    "{rpath}: zero-exposure row must have empty transition_masses {{}}"
                ));
            }
            if let Some(unobs_v) = row.obj_get("unobserved_transitions") {
                let u_arr = unobs_v.as_array(&format!("{rpath}.unobserved_transitions"))?;
                let u_keys: Result<Vec<String>, String> = u_arr
                    .iter()
                    .map(|v| Ok(v.as_str("unobs")?.to_string()))
                    .collect();
                if u_keys? != state_space {
                    return Err(format!(
                        "{rpath}: zero-exposure unobserved_transitions must equal state_space"
                    ));
                }
            }
        } else {
            if status != "supported" {
                return Err(format!("{rpath}: supported row must have status='supported'"));
            }
            let tm_entries = tm_val.as_object(&format!("{rpath}.transition_masses"))?;
            if tm_entries.is_empty() {
                return Err(format!("{rpath}: visited row must have non-empty transition_masses"));
            }
            let tm_keys: BTreeSet<String> = tm_entries.iter().map(|(k, _)| k.clone()).collect();
            for dst in &tm_keys {
                if !state_space_set.contains(dst) {
                    return Err(format!(
                        "{rpath}.transition_masses[{dst:?}]: target outside state_space"
                    ));
                }
            }
            let tc_keys: BTreeSet<String> = tc_map.keys().cloned().collect();
            if tm_keys != tc_keys {
                return Err(format!(
                    "{rpath}: transition_masses keys disagree with transition_counts keys"
                ));
            }
            let exp_uint = exp_bi.magnitude().clone();
            let mut mass_sum = BigRational::zero();
            for (dst, m_val_json) in tm_entries {
                let m_str = m_val_json.as_str(&format!("{rpath}.transition_masses[{dst:?}]"))?;
                let m_rat = BigRational::parse_canonical_strict(m_str)
                    .map_err(|e| format!("{rpath}.transition_masses[{dst:?}]: {e}"))?;
                if m_rat.is_negative() || m_rat > BigRational::one() {
                    return Err(format!(
                        "{rpath}.transition_masses[{dst:?}]: probability mass {m_str:?} outside [0, 1]"
                    ));
                }
                let expected = BigRational::new(tc_map[dst].clone(), exp_uint.clone())?;
                if m_rat != expected {
                    return Err(format!(
                        "{rpath}.transition_masses[{dst:?}]: mass {m_str:?} != count/exposure ({expected})"
                    ));
                }
                mass_sum = mass_sum.add_ref(&m_rat);
            }
            if mass_sum != BigRational::one() {
                return Err(format!(
                    "{rpath}: transition_masses sum to {mass_sum} != 1"
                ));
            }
            if let Some(unobs_v) = row.obj_get("unobserved_transitions") {
                let u_arr = unobs_v.as_array(&format!("{rpath}.unobserved_transitions"))?;
                let u_keys: Result<Vec<String>, String> = u_arr
                    .iter()
                    .map(|v| Ok(v.as_str("unobs")?.to_string()))
                    .collect();
                let exp_unobs: Vec<String> = state_space
                    .iter()
                    .filter(|s| tc_map.get(*s).map_or(true, BigInt::is_zero))
                    .cloned()
                    .collect();
                if u_keys? != exp_unobs {
                    return Err(format!(
                        "{rpath}: unobserved_transitions disagrees with zero-count targets"
                    ));
                }
            }
        }
    }

    Ok(())
}
