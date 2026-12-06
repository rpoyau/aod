//! Exact finite Markov chain first-passage evaluator over `BigRational`.
//! Solves `(I - Q) h = 1` for expected hitting times and `(I - Q) U = R` for
//! per-target hitting probabilities, rejecting singular or non-absorbing target sets.

use std::collections::{BTreeMap, BTreeSet};

use super::empirical::{canonical_state_key, contains_bool};
use super::json::{escape_json_ascii, parse_strict_json_bytes, JsonValue};
use super::rational::{solve_linear_system, BigRational};

pub const FIRST_PASSAGE_CONTRACT_V1: &str = "aod.markov.first_passage.v1";
pub const EVIDENCE_KIND_EXACT: &str = "declared_finite_exact";

fn resolve_state_lookup_key(
    raw_key: &str,
    state_space_set: &BTreeSet<String>,
    path: &str,
) -> Result<String, String> {
    if state_space_set.contains(raw_key) {
        return Ok(raw_key.to_string());
    }
    let quoted = escape_json_ascii(raw_key);
    if state_space_set.contains(&quoted) {
        return Ok(quoted);
    }
    Err(format!(
        "{path}: state key {raw_key:?} is outside declared state_space"
    ))
}

pub fn solve_first_passage_bytes(input_bytes: &[u8]) -> Result<JsonValue, String> {
    let doc = parse_strict_json_bytes(input_bytes)?;
    let entries = doc.as_object("$")?;
    let allowed: BTreeSet<&str> = BTreeSet::from([
        "state_space",
        "target_states",
        "transitions",
        "matrix",
        "mode",
        "require_absorbing_targets",
    ]);
    let extra: Vec<&str> = entries
        .iter()
        .map(|(k, _)| k.as_str())
        .filter(|k| !allowed.contains(k))
        .collect();
    if !extra.is_empty() {
        return Err(format!("unexpected first-passage input fields: {extra:?}"));
    }

    let require_absorbing_targets = match (doc.obj_get("require_absorbing_targets"), doc.obj_get("mode")) {
        (Some(JsonValue::Bool(b)), _) => *b,
        (Some(other), _) => {
            return Err(format!(
                "$.require_absorbing_targets: expected bool, got {}",
                other.type_name()
            ))
        }
        (None, Some(m)) => match m.as_str("$.mode")? {
            "absorbing" => true,
            "target" | "first_passage" => false,
            other => return Err(format!("$.mode: unsupported mode {other:?}")),
        },
        (None, None) => false,
    };

    let ss_arr = doc
        .obj_req("$", "state_space")?
        .as_array("$.state_space")?;
    if ss_arr.is_empty() {
        return Err("$.state_space: must be a non-empty list".to_string());
    }
    let allow_bool = ss_arr.iter().any(contains_bool);
    let mut state_space: Vec<String> = Vec::with_capacity(ss_arr.len());
    let mut state_space_set: BTreeSet<String> = BTreeSet::new();
    let mut state_idx: BTreeMap<String, usize> = BTreeMap::new();
    for (idx, item) in ss_arr.iter().enumerate() {
        let key = canonical_state_key(item, &format!("$.state_space[{idx}]"), true)?;
        if !state_space_set.insert(key.clone()) {
            return Err(format!("$.state_space: duplicate canonical state key {key:?}"));
        }
        state_idx.insert(key.clone(), idx);
        state_space.push(key);
    }
    let n = state_space.len();

    let tgt_arr = doc
        .obj_req("$", "target_states")?
        .as_array("$.target_states")?;
    if tgt_arr.is_empty() {
        return Err("$.target_states: must be a non-empty subset of state_space".to_string());
    }
    let mut target_states: Vec<String> = Vec::with_capacity(tgt_arr.len());
    let mut target_set: BTreeSet<String> = BTreeSet::new();
    for (idx, item) in tgt_arr.iter().enumerate() {
        let key = canonical_state_key(item, &format!("$.target_states[{idx}]"), allow_bool)?;
        if !state_space_set.contains(&key) {
            return Err(format!(
                "$.target_states[{idx}]: target state {key:?} outside declared state_space"
            ));
        }
        if !target_set.insert(key.clone()) {
            return Err(format!("$.target_states: duplicate target state {key:?}"));
        }
        target_states.push(key);
    }

    let has_transitions = doc.obj_get("transitions").is_some();
    let has_matrix = doc.obj_get("matrix").is_some();
    if has_transitions == has_matrix {
        return Err(
            "first-passage input requires exactly one of 'transitions' or 'matrix'".to_string(),
        );
    }

    let mut p_mat = vec![vec![BigRational::zero(); n]; n];
    if let Some(mat_val) = doc.obj_get("matrix") {
        let rows = mat_val.as_array("$.matrix")?;
        if rows.len() != n {
            return Err(format!(
                "$.matrix: expected {n} rows matching state_space, got {}",
                rows.len()
            ));
        }
        for (i, rval) in rows.iter().enumerate() {
            let cols = rval.as_array(&format!("$.matrix[{i}]"))?;
            if cols.len() != n {
                return Err(format!(
                    "$.matrix[{i}]: expected {n} columns, got {}",
                    cols.len()
                ));
            }
            let mut rsum = BigRational::zero();
            for (j, cval) in cols.iter().enumerate() {
                let s = cval.as_str(&format!("$.matrix[{i}][{j}]"))?;
                let rat = BigRational::parse_canonical_strict(s)
                    .map_err(|e| format!("$.matrix[{i}][{j}]: {e}"))?;
                if rat.is_negative() || rat > BigRational::one() {
                    return Err(format!(
                        "$.matrix[{i}][{j}]: probability {s:?} outside [0, 1]"
                    ));
                }
                rsum = rsum.add_ref(&rat);
                p_mat[i][j] = rat;
            }
            if rsum != BigRational::one() {
                return Err(format!(
                    "$.matrix[{i}]: row probabilities sum to {rsum} != 1"
                ));
            }
        }
    } else if let Some(tr_val) = doc.obj_get("transitions") {
        let tr_entries = tr_val.as_object("$.transitions")?;
        let mut provided_rows: BTreeSet<usize> = BTreeSet::new();
        for (raw_src, row_obj) in tr_entries {
            let src_key =
                resolve_state_lookup_key(raw_src, &state_space_set, "$.transitions")?;
            let si = state_idx[&src_key];
            if !provided_rows.insert(si) {
                return Err(format!(
                    "$.transitions: duplicate source state row {src_key:?}"
                ));
            }
            let dst_entries =
                row_obj.as_object(&format!("$.transitions[{raw_src:?}]"))?;
            let mut rsum = BigRational::zero();
            let mut seen_dst = BTreeSet::new();
            for (raw_dst, m_val) in dst_entries {
                let dst_key = resolve_state_lookup_key(
                    raw_dst,
                    &state_space_set,
                    &format!("$.transitions[{raw_src:?}]"),
                )?;
                let di = state_idx[&dst_key];
                if !seen_dst.insert(di) {
                    return Err(format!(
                        "$.transitions[{raw_src:?}]: duplicate destination {dst_key:?}"
                    ));
                }
                let s = m_val.as_str(&format!("$.transitions[{raw_src:?}][{raw_dst:?}]"))?;
                let rat = BigRational::parse_canonical_strict(s).map_err(|e| {
                    format!("$.transitions[{raw_src:?}][{raw_dst:?}]: {e}")
                })?;
                if rat.is_negative() || rat > BigRational::one() {
                    return Err(format!(
                        "$.transitions[{raw_src:?}][{raw_dst:?}]: probability {s:?} outside [0, 1]"
                    ));
                }
                rsum = rsum.add_ref(&rat);
                p_mat[si][di] = rat;
            }
            if rsum != BigRational::one() {
                return Err(format!(
                    "$.transitions[{raw_src:?}]: row probabilities sum to {rsum} != 1"
                ));
            }
        }
        for (si, st) in state_space.iter().enumerate() {
            if !provided_rows.contains(&si) {
                if target_set.contains(st) && !require_absorbing_targets {
                    p_mat[si][si] = BigRational::one();
                } else {
                    return Err(format!(
                        "$.transitions: missing transition row for state {st:?}"
                    ));
                }
            }
        }
    }

    if require_absorbing_targets {
        for t_key in &target_states {
            let ti = state_idx[t_key];
            for (j, j_key) in state_space.iter().enumerate() {
                if !target_set.contains(j_key) && !p_mat[ti][j].is_zero() {
                    return Err(format!(
                        "target state {t_key:?} is not absorbing: outgoing mass {} to non-target {j_key:?}",
                        p_mat[ti][j]
                    ));
                }
            }
        }
    }

    let transient_states: Vec<String> = state_space
        .iter()
        .filter(|s| !target_set.contains(*s))
        .cloned()
        .collect();
    let n_c = transient_states.len();
    let n_t = target_states.len();

    let mut hitting_times_map: BTreeMap<String, BigRational> = BTreeMap::new();
    let mut hitting_probs_map: BTreeMap<String, Vec<BigRational>> = BTreeMap::new();

    for (t_pos, t_key) in target_states.iter().enumerate() {
        hitting_times_map.insert(t_key.clone(), BigRational::zero());
        let mut unit_vec = vec![BigRational::zero(); n_t];
        unit_vec[t_pos] = BigRational::one();
        hitting_probs_map.insert(t_key.clone(), unit_vec);
    }

    if n_c > 0 {
        let c_indices: Vec<usize> = transient_states.iter().map(|s| state_idx[s]).collect();
        let t_indices: Vec<usize> = target_states.iter().map(|s| state_idx[s]).collect();

        // Build A = (I - Q) of size n_c x n_c and B = [1 | R] of size n_c x (1 + n_t).
        let mut a_mat = vec![vec![BigRational::zero(); n_c]; n_c];
        let mut b_mat = vec![vec![BigRational::zero(); 1 + n_t]; n_c];

        for (r_pos, &si) in c_indices.iter().enumerate() {
            for (c_pos, &sj) in c_indices.iter().enumerate() {
                let ident = if r_pos == c_pos {
                    BigRational::one()
                } else {
                    BigRational::zero()
                };
                a_mat[r_pos][c_pos] = ident.sub_ref(&p_mat[si][sj]);
            }
            b_mat[r_pos][0] = BigRational::one();
            for (t_pos, &ti) in t_indices.iter().enumerate() {
                b_mat[r_pos][1 + t_pos] = p_mat[si][ti].clone();
            }
        }

        let sol = solve_linear_system(&a_mat, &b_mat).map_err(|_| {
            "singular (I - Q): target_states do not absorb all non-target states (closed class outside targets)".to_string()
        })?;

        for (r_pos, c_key) in transient_states.iter().enumerate() {
            let h_i = sol[r_pos][0].clone();
            if h_i < BigRational::one() {
                return Err(format!(
                    "non-absorbing / invalid expected hitting time {h_i} < 1 at transient state {c_key:?}"
                ));
            }
            let mut u_row = Vec::with_capacity(n_t);
            let mut u_sum = BigRational::zero();
            for t_pos in 0..n_t {
                let u_it = sol[r_pos][1 + t_pos].clone();
                if u_it.is_negative() || u_it > BigRational::one() {
                    return Err(format!(
                        "hitting probability {u_it} outside [0, 1] at state {c_key:?}"
                    ));
                }
                u_sum = u_sum.add_ref(&u_it);
                u_row.push(u_it);
            }
            if u_sum != BigRational::one() {
                return Err(format!(
                    "transient state {c_key:?} does not hit target_states with unit probability (sum={u_sum})"
                ));
            }
            hitting_times_map.insert(c_key.clone(), h_i);
            hitting_probs_map.insert(c_key.clone(), u_row);
        }
    }

    let mut ht_entries = Vec::with_capacity(n);
    let mut hp_entries = Vec::with_capacity(n);
    let mut tot_abs_entries = Vec::with_capacity(n);

    for st in &state_space {
        let h_val = &hitting_times_map[st];
        ht_entries.push((st.clone(), JsonValue::Str(h_val.to_canonical_string())));

        let u_vec = &hitting_probs_map[st];
        let mut row_entries = Vec::with_capacity(n_t);
        let mut row_sum = BigRational::zero();
        for (t_pos, t_key) in target_states.iter().enumerate() {
            row_sum = row_sum.add_ref(&u_vec[t_pos]);
            row_entries.push((
                t_key.clone(),
                JsonValue::Str(u_vec[t_pos].to_canonical_string()),
            ));
        }
        hp_entries.push((st.clone(), JsonValue::Object(row_entries)));
        tot_abs_entries.push((st.clone(), JsonValue::Str(row_sum.to_canonical_string())));
    }

    Ok(JsonValue::Object(vec![
        (
            "contract".to_string(),
            JsonValue::Str(FIRST_PASSAGE_CONTRACT_V1.to_string()),
        ),
        (
            "evidence_kind".to_string(),
            JsonValue::Str(EVIDENCE_KIND_EXACT.to_string()),
        ),
        (
            "state_space".to_string(),
            JsonValue::Array(state_space.into_iter().map(JsonValue::Str).collect()),
        ),
        (
            "target_states".to_string(),
            JsonValue::Array(target_states.into_iter().map(JsonValue::Str).collect()),
        ),
        (
            "transient_states".to_string(),
            JsonValue::Array(transient_states.into_iter().map(JsonValue::Str).collect()),
        ),
        (
            "expected_hitting_times".to_string(),
            JsonValue::Object(ht_entries),
        ),
        (
            "hitting_probabilities".to_string(),
            JsonValue::Object(hp_entries),
        ),
        (
            "total_absorption_probabilities".to_string(),
            JsonValue::Object(tot_abs_entries),
        ),
    ]))
}
