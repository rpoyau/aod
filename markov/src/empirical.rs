//! Type-preserving disjoint-lineage empirical Markov kernel estimator (`estimate`)
//! and reread validator (`validate_empirical`), matching `markov/empirical.py`.

use std::collections::{BTreeMap, BTreeSet};

use super::json::{dumps_compact, parse_strict_json_bytes, JsonValue};
use super::rational::{BigInt, BigRational, BigUint};
use super::sha256::sha256_hex;

pub const EVIDENCE_KIND_EMPIRICAL: &str = "trace_estimated_kernel";
pub const EMPIRICAL_CONTRACT_V1: &str = "aod.markov.empirical.v1";

pub fn sample_variance_denominator_big(trajectories: &BigUint) -> Result<BigUint, String> {
    if trajectories <= &BigUint::one() {
        return Err("sample variance denominator requires trajectories > 1".to_string());
    }
    let pred = trajectories.sub_exact(&BigUint::one())?;
    Ok(trajectories.mul_ref(&pred))
}

pub fn sample_variance_denominator(trajectories: u64) -> Result<BigUint, String> {
    sample_variance_denominator_big(&BigUint::from_u64(trajectories))
}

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
            let var_b = BigRational::new(BigInt::one(), BigUint::from_u64(n_tr).mul_u32(4))?;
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
            let var_b = BigRational::new(BigInt::one(), BigUint::from_u64(n_tr).mul_u32(4))?
                .add_ref(&BigRational::new(
                    BigInt::one(),
                    BigUint::from_u64(n_ho).mul_u32(4),
                )?);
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
            let denom = sample_variance_denominator(supported_held_transitions)?;
            let var = sq_sum.mul_ref(&BigRational::new(BigInt::one(), denom)?);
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

fn validate_steps_times_trajectories(
    obj: &JsonValue,
    path: &str,
    total_transitions: &BigUint,
    required: bool,
) -> Result<(), String> {
    let steps_opt = obj.obj_get("steps");
    let traj_opt = obj.obj_get("trajectories");
    if !required && steps_opt.is_none() && traj_opt.is_none() {
        return Ok(());
    }
    let steps_bi = obj
        .obj_req(path, "steps")?
        .as_int(&format!("{path}.steps"))?;
    let traj_bi = obj
        .obj_req(path, "trajectories")?
        .as_int(&format!("{path}.trajectories"))?;
    if !steps_bi.is_positive() {
        return Err(format!("{path}.steps: must be positive integer, got {steps_bi}"));
    }
    if !traj_bi.is_positive() {
        return Err(format!(
            "{path}.trajectories: must be positive integer, got {traj_bi}"
        ));
    }
    let expected_total = steps_bi.magnitude().mul_ref(traj_bi.magnitude());
    if total_transitions != &expected_total {
        return Err(format!(
            "{path}: total_transitions ({total_transitions}) != steps * trajectories ({} * {} = {expected_total})",
            steps_bi, traj_bi
        ));
    }
    if let Some(denom_v) = obj.obj_get("sample_variance_denominator") {
        let denom_bi = denom_v.as_int(&format!("{path}.sample_variance_denominator"))?;
        if !denom_bi.is_positive() {
            return Err(format!(
                "{path}.sample_variance_denominator: must be positive integer"
            ));
        }
        let expected_denom = sample_variance_denominator_big(traj_bi.magnitude())?;
        if denom_bi.magnitude() != &expected_denom {
            return Err(format!(
                "{path}.sample_variance_denominator: got {denom_bi}, expected trajectories * (trajectories - 1) = {expected_denom}"
            ));
        }
    }
    Ok(())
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

    if let Some(rid_v) = record.obj_get("run_id") {
        let rid = rid_v.as_str("$.run_id")?;
        if rid.trim().is_empty() {
            return Err("$.run_id: expected non-empty string".to_string());
        }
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

    let rows = record.obj_req("$", "state_rows")?.as_object("$.state_rows")?;
    if rows.is_empty() {
        return Err("state_rows must be a non-empty object".to_string());
    }
    let row_keys: BTreeSet<String> = rows.iter().map(|(k, _)| k.clone()).collect();
    if row_keys != state_space_set {
        return Err("state_rows keys must match declared state_space".to_string());
    }

    let mut total_row_exposure = BigUint::zero();
    let mut row_exposure_by_state: BTreeMap<String, BigInt> = BTreeMap::new();
    let mut train_probs_by_state: BTreeMap<String, BTreeMap<String, BigRational>> = BTreeMap::new();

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
        total_row_exposure = total_row_exposure.add_ref(exp_bi.magnitude());
        row_exposure_by_state.insert(st.clone(), exp_bi.clone());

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
            let mut row_probs: BTreeMap<String, BigRational> = BTreeMap::new();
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
                row_probs.insert(dst.clone(), m_rat);
            }
            if mass_sum != BigRational::one() {
                return Err(format!(
                    "{rpath}: transition_masses sum to {mass_sum} != 1"
                ));
            }
            train_probs_by_state.insert(st.clone(), row_probs);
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

    let has_split_summaries =
        record.obj_get("train_summary").is_some() || record.obj_get("held_out_summary").is_some();

    if has_split_summaries {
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
            let s = v.as_str("train.history_id")?;
            if s.trim().is_empty() {
                return Err("train_summary.history_ids entries must be non-empty".to_string());
            }
            tr_hids.insert(s.to_string());
        }
        let mut ho_hids = BTreeSet::new();
        for v in ho_hids_arr {
            let s = v.as_str("held.history_id")?;
            if s.trim().is_empty() {
                return Err("held_out_summary.history_ids entries must be non-empty".to_string());
            }
            ho_hids.insert(s.to_string());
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
            let s = v.as_str("train.lineage_id")?;
            if s.trim().is_empty() {
                return Err("train_summary.lineage_ids entries must be non-empty".to_string());
            }
            tr_lins.insert(s.to_string());
        }
        let mut ho_lins = BTreeSet::new();
        for v in ho_lins_arr {
            let s = v.as_str("held.lineage_id")?;
            if s.trim().is_empty() {
                return Err("held_out_summary.lineage_ids entries must be non-empty".to_string());
            }
            ho_lins.insert(s.to_string());
        }
        let shared_l: Vec<String> = tr_lins.intersection(&ho_lins).cloned().collect();
        if !shared_l.is_empty() {
            return Err(format!("record contains leaked lineage_ids: {shared_l:?}"));
        }

        let tr_tot_bi = tr_sum
            .obj_req("$.train_summary", "total_transitions")?
            .as_int("$.train_summary.total_transitions")?;
        if tr_tot_bi.is_negative() {
            return Err("$.train_summary.total_transitions must be non-negative".to_string());
        }
        if tr_tot_bi.magnitude() != &total_row_exposure {
            return Err(format!(
                "$.train_summary.total_transitions ({tr_tot_bi}) disagrees with sum(exposure_count) ({total_row_exposure})"
            ));
        }
        validate_steps_times_trajectories(
            tr_sum,
            "$.train_summary",
            tr_tot_bi.magnitude(),
            false,
        )?;
        validate_steps_times_trajectories(record, "$", tr_tot_bi.magnitude(), false)?;

        let ho_tot_bi = ho_sum
            .obj_req("$.held_out_summary", "total_transitions")?
            .as_int("$.held_out_summary.total_transitions")?;
        if ho_tot_bi.is_negative() {
            return Err("$.held_out_summary.total_transitions must be non-negative".to_string());
        }
        validate_steps_times_trajectories(
            ho_sum,
            "$.held_out_summary",
            ho_tot_bi.magnitude(),
            false,
        )?;

        let ho_eval = record.obj_req("$", "held_out_evaluation")?;
        let _ = ho_eval.as_object("$.held_out_evaluation")?;
        let sup_bi = ho_eval
            .obj_req("$.held_out_evaluation", "supported_transitions")?
            .as_int("$.held_out_evaluation.supported_transitions")?;
        let und_bi = ho_eval
            .obj_req("$.held_out_evaluation", "undefined_row_transitions")?
            .as_int("$.held_out_evaluation.undefined_row_transitions")?;
        if sup_bi.is_negative() || und_bi.is_negative() {
            return Err(
                "$.held_out_evaluation transition counts must be non-negative".to_string(),
            );
        }
        if &sup_bi.add_ref(und_bi) != ho_tot_bi {
            return Err(format!(
                "$.held_out_evaluation: supported_transitions ({sup_bi}) + undefined_row_transitions ({und_bi}) != held_out_summary.total_transitions ({ho_tot_bi})"
            ));
        }
        let enc_und_arr = ho_eval
            .obj_req("$.held_out_evaluation", "encountered_undefined_states")?
            .as_array("$.held_out_evaluation.encountered_undefined_states")?;
        let mut enc_und_actual = Vec::with_capacity(enc_und_arr.len());
        for (idx, v) in enc_und_arr.iter().enumerate() {
            let s = v.as_str(&format!(
                "$.held_out_evaluation.encountered_undefined_states[{idx}]"
            ))?;
            enc_und_actual.push(s.to_string());
        }
        let mb_str = ho_eval
            .obj_req("$.held_out_evaluation", "mean_brier_loss_supported")?
            .as_str("$.held_out_evaluation.mean_brier_loss_supported")?;
        let bv_str = ho_eval
            .obj_req("$.held_out_evaluation", "brier_mean_variance_estimate")?
            .as_str("$.held_out_evaluation.brier_mean_variance_estimate")?;

        let per_st = ho_eval
            .obj_req("$.held_out_evaluation", "per_state")?
            .as_object("$.held_out_evaluation.per_state")?;
        let ps_keys: BTreeSet<String> = per_st.iter().map(|(k, _)| k.clone()).collect();
        if ps_keys != state_space_set {
            return Err(
                "$.held_out_evaluation.per_state keys must match declared state_space".to_string(),
            );
        }
        let half = BigRational::from_u64_ratio(1, 2)?;
        let mut ho_exp_sum = BigInt::zero();
        let mut recomputed_sup_tr = BigInt::zero();
        let mut recomputed_und_tr = BigInt::zero();
        let mut recomputed_enc_und = BTreeSet::new();
        let mut brier_weighted_losses: Vec<(BigInt, BigRational)> = Vec::new();

        for (st, ps_row) in per_st {
            let pspath = format!("$.held_out_evaluation.per_state[{st:?}]");
            let _ = ps_row.as_object(&pspath)?;
            let ps_state = ps_row
                .obj_req(&pspath, "state")?
                .as_str(&format!("{pspath}.state"))?;
            if ps_state != st {
                return Err(format!(
                    "{pspath}.state mismatch: got {ps_state:?}, expected {st:?}"
                ));
            }
            let row_status = ps_row
                .obj_req(&pspath, "row_status")?
                .as_str(&format!("{pspath}.row_status"))?;
            let tr_e = ps_row
                .obj_req(&pspath, "train_exposure_count")?
                .as_int(&format!("{pspath}.train_exposure_count"))?;
            if tr_e != &row_exposure_by_state[st] {
                return Err(format!(
                    "{pspath}.train_exposure_count ({tr_e}) != state_rows[{st:?}].exposure_count ({})",
                    row_exposure_by_state[st]
                ));
            }
            let ho_e = ps_row
                .obj_req(&pspath, "held_out_exposure_count")?
                .as_int(&format!("{pspath}.held_out_exposure_count"))?;
            if ho_e.is_negative() {
                return Err(format!("{pspath}.held_out_exposure_count must be non-negative"));
            }
            ho_exp_sum = ho_exp_sum.add_ref(ho_e);

            let ho_tc_entries = ps_row
                .obj_req(&pspath, "held_out_transition_counts")?
                .as_object(&format!("{pspath}.held_out_transition_counts"))?;
            let mut ho_tc_sum = BigInt::zero();
            let mut ho_tc_map: BTreeMap<String, BigInt> = BTreeMap::new();
            for (dst, cnt_v) in ho_tc_entries {
                if !state_space_set.contains(dst) {
                    return Err(format!(
                        "{pspath}.held_out_transition_counts[{dst:?}]: target outside state_space"
                    ));
                }
                let c_bi = cnt_v.as_int(&format!(
                    "{pspath}.held_out_transition_counts[{dst:?}]"
                ))?;
                if c_bi.is_negative() {
                    return Err(format!(
                        "{pspath}.held_out_transition_counts[{dst:?}] must be non-negative"
                    ));
                }
                ho_tc_sum = ho_tc_sum.add_ref(c_bi);
                ho_tc_map.insert(dst.clone(), c_bi.clone());
            }
            if &ho_tc_sum != ho_e {
                return Err(format!(
                    "{pspath}: held_out_exposure_count={ho_e} disagrees with sum(held_out_transition_counts)={ho_tc_sum}"
                ));
            }

            let tv_str = ps_row
                .obj_req(&pspath, "tv_residual")?
                .as_str(&format!("{pspath}.tv_residual"))?;
            let vb_str = ps_row
                .obj_req(&pspath, "max_sampling_variance_bound")?
                .as_str(&format!("{pspath}.max_sampling_variance_bound"))?;

            if tr_e.is_zero() {
                recomputed_und_tr = recomputed_und_tr.add_ref(ho_e);
                if !ho_e.is_zero() {
                    recomputed_enc_und.insert(st.clone());
                }
                if row_status != "undefined" {
                    return Err(format!(
                        "{pspath}: zero-train-exposure row must have row_status='undefined', got {row_status:?}"
                    ));
                }
                if tv_str != "undefined" {
                    return Err(format!(
                        "{pspath}: zero-train-exposure row must have tv_residual='undefined', got {tv_str:?}"
                    ));
                }
                if vb_str != "undefined" {
                    return Err(format!(
                        "{pspath}: zero-train-exposure row must have max_sampling_variance_bound='undefined', got {vb_str:?}"
                    ));
                }
            } else {
                recomputed_sup_tr = recomputed_sup_tr.add_ref(ho_e);
                if row_status != "supported" {
                    return Err(format!(
                        "{pspath}: supported train row must have row_status='supported', got {row_status:?}"
                    ));
                }
                let row_p = &train_probs_by_state[st];
                let expected_tr_vb =
                    BigRational::new(BigInt::one(), tr_e.magnitude().mul_u32(4))?;
                if ho_e.is_zero() {
                    if tv_str != "undefined" {
                        return Err(format!(
                            "{pspath}: zero-held-out-exposure row must have tv_residual='undefined', got {tv_str:?}"
                        ));
                    }
                    let vb_rat = BigRational::parse_canonical_strict(vb_str)
                        .map_err(|e| format!("{pspath}.max_sampling_variance_bound: {e}"))?;
                    if vb_rat != expected_tr_vb {
                        return Err(format!(
                            "{pspath}.max_sampling_variance_bound: got {vb_str:?}, expected {expected_tr_vb}"
                        ));
                    }
                } else {
                    let tv_rat = BigRational::parse_canonical_strict(tv_str)
                        .map_err(|e| format!("{pspath}.tv_residual: {e}"))?;
                    if tv_rat.is_negative() || tv_rat > BigRational::one() {
                        return Err(format!(
                            "{pspath}.tv_residual: {tv_str:?} outside [0, 1]"
                        ));
                    }
                    let ho_uint = ho_e.magnitude().clone();
                    let mut l1 = BigRational::zero();
                    for dst in &state_space {
                        let ho_cnt = ho_tc_map.get(dst).cloned().unwrap_or_else(BigInt::zero);
                        let ho_p = BigRational::new(ho_cnt, ho_uint.clone())?;
                        let tr_p = row_p.get(dst).cloned().unwrap_or_else(BigRational::zero);
                        l1 = l1.add_ref(&ho_p.sub_ref(&tr_p).abs());
                    }
                    let expected_tv = l1.mul_ref(&half);
                    if tv_rat != expected_tv {
                        return Err(format!(
                            "{pspath}.tv_residual: got {tv_str:?}, expected {expected_tv}"
                        ));
                    }

                    let vb_rat = BigRational::parse_canonical_strict(vb_str)
                        .map_err(|e| format!("{pspath}.max_sampling_variance_bound: {e}"))?;
                    let expected_vb = expected_tr_vb.add_ref(&BigRational::new(
                        BigInt::one(),
                        ho_uint.mul_u32(4),
                    )?);
                    if vb_rat != expected_vb {
                        return Err(format!(
                            "{pspath}.max_sampling_variance_bound: got {vb_str:?}, expected {expected_vb}"
                        ));
                    }

                    for dst in &state_space {
                        if let Some(cnt) = ho_tc_map.get(dst) {
                            if !cnt.is_zero() {
                                let mut step_loss = BigRational::zero();
                                for k in &state_space {
                                    let ind = if k == dst {
                                        BigRational::one()
                                    } else {
                                        BigRational::zero()
                                    };
                                    let pk = row_p
                                        .get(k)
                                        .cloned()
                                        .unwrap_or_else(BigRational::zero);
                                    let diff = ind.sub_ref(&pk);
                                    step_loss = step_loss.add_ref(&diff.mul_ref(&diff));
                                }
                                brier_weighted_losses.push((cnt.clone(), step_loss));
                            }
                        }
                    }
                }
            }
        }
        if &ho_exp_sum != ho_tot_bi {
            return Err(format!(
                "$.held_out_evaluation.per_state: sum(held_out_exposure_count) ({ho_exp_sum}) != held_out_summary.total_transitions ({ho_tot_bi})"
            ));
        }
        if sup_bi != &recomputed_sup_tr {
            return Err(format!(
                "$.held_out_evaluation.supported_transitions ({sup_bi}) != sum of supported held_out_exposure_count ({recomputed_sup_tr})"
            ));
        }
        if und_bi != &recomputed_und_tr {
            return Err(format!(
                "$.held_out_evaluation.undefined_row_transitions ({und_bi}) != sum of undefined held_out_exposure_count ({recomputed_und_tr})"
            ));
        }
        let expected_enc_und: Vec<String> = recomputed_enc_und.into_iter().collect();
        if enc_und_actual != expected_enc_und {
            return Err(format!(
                "$.held_out_evaluation.encountered_undefined_states mismatch: got {enc_und_actual:?}, expected {expected_enc_und:?}"
            ));
        }

        if recomputed_sup_tr.is_zero() {
            if mb_str != "undefined" {
                return Err(format!(
                    "$.held_out_evaluation.mean_brier_loss_supported: expected 'undefined' when supported_transitions == 0, got {mb_str:?}"
                ));
            }
            if bv_str != "undefined" {
                return Err(format!(
                    "$.held_out_evaluation.brier_mean_variance_estimate: expected 'undefined' when supported_transitions == 0, got {bv_str:?}"
                ));
            }
        } else {
            let mb_rat = BigRational::parse_canonical_strict(mb_str)
                .map_err(|e| format!("$.held_out_evaluation.mean_brier_loss_supported: {e}"))?;
            if mb_rat.is_negative() {
                return Err(format!(
                    "$.held_out_evaluation.mean_brier_loss_supported must be non-negative, got {mb_str:?}"
                ));
            }
            let mut sum_b = BigRational::zero();
            for (cnt, loss) in &brier_weighted_losses {
                let cnt_rat = BigRational::new(cnt.clone(), BigUint::one())?;
                sum_b = sum_b.add_ref(&cnt_rat.mul_ref(loss));
            }
            let sup_uint = recomputed_sup_tr.magnitude().clone();
            let expected_mb = sum_b.mul_ref(&BigRational::new(BigInt::one(), sup_uint.clone())?);
            if mb_rat != expected_mb {
                return Err(format!(
                    "$.held_out_evaluation.mean_brier_loss_supported: got {mb_str:?}, expected {expected_mb}"
                ));
            }

            if sup_uint.is_one() {
                if bv_str != "undefined" {
                    return Err(format!(
                        "$.held_out_evaluation.brier_mean_variance_estimate: expected 'undefined' when supported_transitions == 1, got {bv_str:?}"
                    ));
                }
            } else {
                let bv_rat = BigRational::parse_canonical_strict(bv_str).map_err(|e| {
                    format!("$.held_out_evaluation.brier_mean_variance_estimate: {e}")
                })?;
                if bv_rat.is_negative() {
                    return Err(format!(
                        "$.held_out_evaluation.brier_mean_variance_estimate must be non-negative, got {bv_str:?}"
                    ));
                }
                let mut sq_sum = BigRational::zero();
                for (cnt, loss) in &brier_weighted_losses {
                    let cnt_rat = BigRational::new(cnt.clone(), BigUint::one())?;
                    let d = loss.sub_ref(&expected_mb);
                    sq_sum = sq_sum.add_ref(&cnt_rat.mul_ref(&d.mul_ref(&d)));
                }
                let denom = sample_variance_denominator_big(&sup_uint)?;
                let expected_bv = sq_sum.mul_ref(&BigRational::new(BigInt::one(), denom)?);
                if bv_rat != expected_bv {
                    return Err(format!(
                        "$.held_out_evaluation.brier_mean_variance_estimate: got {bv_str:?}, expected {expected_bv}"
                    ));
                }
            }
        }
    } else {
        // Single-run fixed-horizon trajectory-ensemble empirical record:
        // Requires non-empty `run_id`, `held_out_evaluation == false`, and `total_transitions == steps * trajectories`.
        let rid = record.obj_req("$", "run_id")?.as_str("$.run_id")?;
        if rid.trim().is_empty() {
            return Err("$.run_id: expected non-empty string".to_string());
        }
        let ho_eval = record.obj_req("$", "held_out_evaluation")?;
        if *ho_eval != JsonValue::Bool(false) {
            return Err(
                "$.held_out_evaluation: single-run empirical record requires held_out_evaluation == false"
                    .to_string(),
            );
        }
        let tot_bi = record
            .obj_req("$", "total_transitions")?
            .as_int("$.total_transitions")?;
        if tot_bi.is_negative() {
            return Err("$.total_transitions: must be non-negative integer".to_string());
        }
        validate_steps_times_trajectories(record, "$", tot_bi.magnitude(), true)?;
        if tot_bi.magnitude() != &total_row_exposure {
            return Err(format!(
                "$.total_transitions ({tot_bi}) disagrees with sum(exposure_count) ({total_row_exposure})"
            ));
        }
    }

    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    fn valid_single_run_json() -> String {
        r#"{
  "contract": "aod.markov.empirical.v1",
  "evidence_kind": "trace_estimated_kernel",
  "smoothing": "none",
  "run_id": "mc_q4_run_01",
  "steps": 4,
  "trajectories": 10,
  "total_transitions": 40,
  "held_out_evaluation": false,
  "state_space": ["0", "1"],
  "state_rows": {
    "0": {
      "state": "0",
      "status": "supported",
      "exposure_count": 25,
      "transition_counts": {"0": 10, "1": 15},
      "transition_masses": {"0": "2/5", "1": "3/5"}
    },
    "1": {
      "state": "1",
      "status": "supported",
      "exposure_count": 15,
      "transition_counts": {"0": 15},
      "transition_masses": {"0": "1"}
    }
  }
}"#
        .to_string()
    }

    #[test]
    fn reread_single_run_valid_and_negative_controls() {
        let base = valid_single_run_json();
        validate_empirical_bytes(base.as_bytes()).expect("valid single-run empirical record must pass");

        // Negative 1a: total_transitions != steps * trajectories
        let bad_prod = base.replace("\"total_transitions\": 40", "\"total_transitions\": 39");
        let err_prod = validate_empirical_bytes(bad_prod.as_bytes()).unwrap_err();
        assert!(err_prod.contains("steps * trajectories"), "unexpected err: {err_prod}");

        // Negative 1b: 64-bit wrapping product spoof (2^33 * 2^32 == 2^65, wraps to 0 in u64, or (2^32 + 1) * 2^32 wraps to 2^32)
        // Here steps = 4294967296 (2^32), trajectories = 4294967297 (2^32 + 1); wrapping u64 product would be 4294967296!
        let wrap_spoof = r#"{
  "contract": "aod.markov.empirical.v1",
  "evidence_kind": "trace_estimated_kernel",
  "smoothing": "none",
  "run_id": "mc_wrap_spoof",
  "steps": 4294967296,
  "trajectories": 4294967297,
  "total_transitions": 4294967296,
  "held_out_evaluation": false,
  "state_space": ["0"],
  "state_rows": {
    "0": {
      "state": "0",
      "status": "supported",
      "exposure_count": 4294967296,
      "transition_counts": {"0": 4294967296},
      "transition_masses": {"0": "1"}
    }
  }
}"#;
        let err_wrap = validate_empirical_bytes(wrap_spoof.as_bytes()).unwrap_err();
        assert!(err_wrap.contains("steps * trajectories"), "unexpected err: {err_wrap}");

        // Negative 2: held_out_evaluation != false
        let bad_ho = base.replace("\"held_out_evaluation\": false", "\"held_out_evaluation\": true");
        let err_ho = validate_empirical_bytes(bad_ho.as_bytes()).unwrap_err();
        assert!(err_ho.contains("held_out_evaluation == false"), "unexpected err: {err_ho}");

        // Negative 3: empty run_id
        let bad_rid = base.replace("\"run_id\": \"mc_q4_run_01\"", "\"run_id\": \"\"");
        let err_rid = validate_empirical_bytes(bad_rid.as_bytes()).unwrap_err();
        assert!(err_rid.contains("run_id"), "unexpected err: {err_rid}");
    }

    #[test]
    fn large_trajectories_sample_variance_denominator_no_u64_overflow() {
        // trajectories = 2^33 + 7 = 8589934599 => n * (n - 1) = 73786976406507356202 > u64::MAX (18446744073709551615)
        let large_n: u64 = (1_u64 << 33) + 7;
        let denom = sample_variance_denominator(large_n).unwrap();
        let exp = BigUint::from_dec_str("73786976406507356202").unwrap();
        assert_eq!(denom, exp);
        assert!(denom.to_u64().is_none(), "denominator must exceed u64::MAX without overflow");

        // Negative: trajectories <= 1 rejected
        assert!(sample_variance_denominator(0).is_err());
        assert!(sample_variance_denominator(1).is_err());

        // Negative: mismatched sample_variance_denominator in reread JSON rejected
        let bad_denom = r#"{
  "contract": "aod.markov.empirical.v1",
  "evidence_kind": "trace_estimated_kernel",
  "smoothing": "none",
  "run_id": "mc_large_var",
  "steps": 1,
  "trajectories": 8589934599,
  "total_transitions": 8589934599,
  "sample_variance_denominator": 12345,
  "held_out_evaluation": false,
  "state_space": ["0"],
  "state_rows": {
    "0": {
      "state": "0",
      "status": "supported",
      "exposure_count": 8589934599,
      "transition_counts": {"0": 8589934599},
      "transition_masses": {"0": "1"}
    }
  }
}"#;
        let err_d = validate_empirical_bytes(bad_denom.as_bytes()).unwrap_err();
        assert!(err_d.contains("sample_variance_denominator"), "unexpected err: {err_d}");
    }

    fn set_obj_field(obj: &mut JsonValue, key: &str, new_val: JsonValue) {
        if let JsonValue::Object(entries) = obj {
            for (k, v) in entries.iter_mut() {
                if k == key {
                    *v = new_val;
                    return;
                }
            }
            entries.push((key.to_string(), new_val));
        } else {
            panic!("expected JsonValue::Object");
        }
    }

    fn get_obj_field_mut<'a>(obj: &'a mut JsonValue, key: &str) -> &'a mut JsonValue {
        if let JsonValue::Object(entries) = obj {
            for (k, v) in entries.iter_mut() {
                if k == key {
                    return v;
                }
            }
        }
        panic!("missing key {key}");
    }

    #[test]
    fn reread_split_held_out_evaluation_valid_and_negative_controls() {
        let setup = r#"{
  "train_histories": [
    {"history_id": "tr_1", "lineage_id": "lin_tr_1", "states": [0, 1, 0, 2, 1, 2, 2, 0]}
  ],
  "held_out_histories": [
    {"history_id": "ho_1", "lineage_id": "lin_ho_1", "states": [0, 1, 2, 3, 2, 0]}
  ],
  "state_space": [0, 1, 2, 3],
  "projection": "identity"
}"#;
        let base_rec = estimate_from_bytes(setup.as_bytes()).expect("estimate must succeed");
        let base_bytes = dumps_compact(&base_rec, false);
        validate_empirical_bytes(base_bytes.as_bytes())
            .expect("valid split record from estimate must pass reread validation");

        // 1a. Corrupted tv_residual = "not_a_rational"
        {
            let mut bad = base_rec.clone();
            let ho = get_obj_field_mut(&mut bad, "held_out_evaluation");
            let ps = get_obj_field_mut(ho, "per_state");
            let r0 = get_obj_field_mut(ps, "0");
            set_obj_field(r0, "tv_residual", JsonValue::Str("not_a_rational".to_string()));
            let err = validate_empirical_value(&bad).unwrap_err();
            assert!(err.contains("tv_residual"), "unexpected err: {err}");
        }

        // 1b. Corrupted tv_residual = wrong rational "1/15"
        {
            let mut bad = base_rec.clone();
            let ho = get_obj_field_mut(&mut bad, "held_out_evaluation");
            let ps = get_obj_field_mut(ho, "per_state");
            let r0 = get_obj_field_mut(ps, "0");
            set_obj_field(r0, "tv_residual", JsonValue::Str("1/15".to_string()));
            let err = validate_empirical_value(&bad).unwrap_err();
            assert!(err.contains("tv_residual"), "unexpected err: {err}");
        }

        // 1c. Corrupted tv_residual on unsupported state "3" (set to "0" or null)
        {
            let mut bad = base_rec.clone();
            {
                let ho = get_obj_field_mut(&mut bad, "held_out_evaluation");
                let ps = get_obj_field_mut(ho, "per_state");
                let r3 = get_obj_field_mut(ps, "3");
                set_obj_field(r3, "tv_residual", JsonValue::Str("0".to_string()));
            }
            let err = validate_empirical_value(&bad).unwrap_err();
            assert!(err.contains("tv_residual"), "unexpected err: {err}");

            {
                let ho = get_obj_field_mut(&mut bad, "held_out_evaluation");
                let ps = get_obj_field_mut(ho, "per_state");
                let r3 = get_obj_field_mut(ps, "3");
                set_obj_field(r3, "tv_residual", JsonValue::Null);
            }
            assert!(validate_empirical_value(&bad).is_err());
        }

        // 2. Corrupted max_sampling_variance_bound
        {
            let mut bad = base_rec.clone();
            let ho = get_obj_field_mut(&mut bad, "held_out_evaluation");
            let ps = get_obj_field_mut(ho, "per_state");
            let r0 = get_obj_field_mut(ps, "0");
            set_obj_field(
                r0,
                "max_sampling_variance_bound",
                JsonValue::Str("1/99".to_string()),
            );
            let err = validate_empirical_value(&bad).unwrap_err();
            assert!(
                err.contains("max_sampling_variance_bound"),
                "unexpected err: {err}"
            );
        }

        // 3. Corrupted row_status (supported -> undefined and undefined -> supported)
        {
            let mut bad = base_rec.clone();
            let ho = get_obj_field_mut(&mut bad, "held_out_evaluation");
            let ps = get_obj_field_mut(ho, "per_state");
            let r0 = get_obj_field_mut(ps, "0");
            set_obj_field(r0, "row_status", JsonValue::Str("undefined".to_string()));
            let err = validate_empirical_value(&bad).unwrap_err();
            assert!(err.contains("row_status"), "unexpected err: {err}");
        }
        {
            let mut bad = base_rec.clone();
            let ho = get_obj_field_mut(&mut bad, "held_out_evaluation");
            let ps = get_obj_field_mut(ho, "per_state");
            let r3 = get_obj_field_mut(ps, "3");
            set_obj_field(r3, "row_status", JsonValue::Str("supported".to_string()));
            let err = validate_empirical_value(&bad).unwrap_err();
            assert!(err.contains("row_status"), "unexpected err: {err}");
        }

        // 4a. Corrupted held_out_transition_counts = {"OUTSIDE_STATE_SPACE": -999}
        {
            let mut bad = base_rec.clone();
            let ho = get_obj_field_mut(&mut bad, "held_out_evaluation");
            let ps = get_obj_field_mut(ho, "per_state");
            let r0 = get_obj_field_mut(ps, "0");
            set_obj_field(
                r0,
                "held_out_transition_counts",
                JsonValue::Object(vec![(
                    "OUTSIDE_STATE_SPACE".to_string(),
                    JsonValue::Int(BigInt::from_i64(-999)),
                )]),
            );
            let err = validate_empirical_value(&bad).unwrap_err();
            assert!(
                err.contains("outside state_space"),
                "unexpected err: {err}"
            );
        }

        // 4b. Negative count inside state_space summing to held_out_exposure_count (1 = 2 + (-1))
        {
            let mut bad = base_rec.clone();
            let ho = get_obj_field_mut(&mut bad, "held_out_evaluation");
            let ps = get_obj_field_mut(ho, "per_state");
            let r0 = get_obj_field_mut(ps, "0");
            set_obj_field(
                r0,
                "held_out_transition_counts",
                JsonValue::Object(vec![
                    ("1".to_string(), JsonValue::Int(BigInt::from_i64(2))),
                    ("2".to_string(), JsonValue::Int(BigInt::from_i64(-1))),
                ]),
            );
            let err = validate_empirical_value(&bad).unwrap_err();
            assert!(err.contains("non-negative"), "unexpected err: {err}");
        }

        // 4c. Count-sum mismatch in held_out_transition_counts
        {
            let mut bad = base_rec.clone();
            let ho = get_obj_field_mut(&mut bad, "held_out_evaluation");
            let ps = get_obj_field_mut(ho, "per_state");
            let r0 = get_obj_field_mut(ps, "0");
            set_obj_field(
                r0,
                "held_out_transition_counts",
                JsonValue::Object(vec![(
                    "1".to_string(),
                    JsonValue::Int(BigInt::from_i64(5)),
                )]),
            );
            let err = validate_empirical_value(&bad).unwrap_err();
            assert!(
                err.contains("sum(held_out_transition_counts)"),
                "unexpected err: {err}"
            );
        }

        // 5a. Invalid mean_brier_loss_supported = "-999/0" and wrong value "1/7"
        {
            let mut bad = base_rec.clone();
            {
                let ho = get_obj_field_mut(&mut bad, "held_out_evaluation");
                set_obj_field(
                    ho,
                    "mean_brier_loss_supported",
                    JsonValue::Str("-999/0".to_string()),
                );
            }
            let err = validate_empirical_value(&bad).unwrap_err();
            assert!(
                err.contains("mean_brier_loss_supported"),
                "unexpected err: {err}"
            );

            {
                let ho = get_obj_field_mut(&mut bad, "held_out_evaluation");
                set_obj_field(
                    ho,
                    "mean_brier_loss_supported",
                    JsonValue::Str("1/7".to_string()),
                );
            }
            let err2 = validate_empirical_value(&bad).unwrap_err();
            assert!(
                err2.contains("mean_brier_loss_supported"),
                "unexpected err: {err2}"
            );
        }

        // 5b. Negative and wrong brier_mean_variance_estimate
        {
            let mut bad = base_rec.clone();
            {
                let ho = get_obj_field_mut(&mut bad, "held_out_evaluation");
                set_obj_field(
                    ho,
                    "brier_mean_variance_estimate",
                    JsonValue::Str("-1/4".to_string()),
                );
            }
            let err = validate_empirical_value(&bad).unwrap_err();
            assert!(
                err.contains("brier_mean_variance_estimate"),
                "unexpected err: {err}"
            );

            {
                let ho = get_obj_field_mut(&mut bad, "held_out_evaluation");
                set_obj_field(
                    ho,
                    "brier_mean_variance_estimate",
                    JsonValue::Str("1/7".to_string()),
                );
            }
            let err2 = validate_empirical_value(&bad).unwrap_err();
            assert!(
                err2.contains("brier_mean_variance_estimate"),
                "unexpected err: {err2}"
            );
        }
    }
}
