//! Exact finite-law evaluator (`aod.markov.fixture.v1` and `aod.markov.full_state.v1`)
//! and full-state-aware producer comparator (`compare`).

use std::collections::{BTreeMap, BTreeSet};

use super::json::{parse_strict_json_bytes, JsonValue};
use super::rational::{BigInt, BigRational, BigUint};
use super::sha256::sha256_hex;

pub const CONTRACT_V1: &str = "aod.markov.fixture.v1";
pub const CONTRACT_FULL_STATE_V1: &str = "aod.markov.full_state.v1";
pub const EVIDENCE_KIND_EXACT: &str = "declared_finite_exact";

#[derive(Clone, Debug)]
struct Q4Config {
    origin_vertex: usize,
    axes: Vec<usize>,
    steps: usize,
    shell_order: Vec<usize>,
}

#[derive(Clone, Debug)]
struct CurrentConfig {
    durations: BTreeMap<String, BigInt>,
    sign_neg_mass: BigRational,
    sign_pos_mass: BigRational,
    rings: Vec<(String, Vec<String>)>,
}

fn hamming_weight_q4(vertex: usize) -> Result<usize, String> {
    if vertex > 15 {
        return Err(format!("Q4 vertex out of range 0..15: {vertex}"));
    }
    Ok((vertex & 1) + ((vertex >> 1) & 1) + ((vertex >> 2) & 1) + ((vertex >> 3) & 1))
}

fn admissible_axes(axes: &[usize], prev_axis: Option<usize>, exclude_reversal: bool) -> Vec<usize> {
    if !exclude_reversal {
        return axes.to_vec();
    }
    match prev_axis {
        None => axes.to_vec(),
        Some(prev) => axes.iter().copied().filter(|&ax| ax != prev).collect(),
    }
}

#[derive(Clone, Debug)]
struct Q4CaseEval {
    total_paths: BigUint,
    reachable_states: usize,
    full_counts: Vec<BigUint>,
    full_masses: Vec<BigRational>,
    shell_counts: Vec<(usize, BigUint)>,
    shell_masses: Vec<BigRational>,
}

fn enumerate_q4_paths(
    origin_vertex: usize,
    axes: &[usize],
    steps: usize,
    shell_order: &[usize],
    exclude_reversal: bool,
) -> Result<Q4CaseEval, String> {
    if steps < 1 {
        return Err(format!("Q4 window steps must be >= 1, got {steps}"));
    }
    let _ = hamming_weight_q4(origin_vertex)?;

    // Exact 64-state ((vertex, incoming_axis) in 16 x 4) dynamic programming: O(64 * |axes| * steps).
    let adm0 = admissible_axes(axes, None, exclude_reversal);
    if adm0.is_empty() {
        return Err("empty admissible axis set during Q4 enumeration".to_string());
    }
    let init_prob = BigRational::from_u64_ratio(1, adm0.len() as u64)?;
    let mut full_counts = vec![BigUint::zero(); 64];
    let mut full_masses = vec![BigRational::zero(); 64];
    for ax in adm0 {
        let nxt_v = origin_vertex ^ (1 << ax);
        let dst = 4 * nxt_v + ax;
        full_counts[dst] = full_counts[dst].add_u32(1);
        full_masses[dst] = full_masses[dst].add_ref(&init_prob);
    }

    if steps > 1 {
        let mut transitions: Vec<Option<(Vec<usize>, BigRational)>> = vec![None; 64];
        for vertex in 0..16 {
            for prev_ax in 0..4 {
                if !axes.contains(&prev_ax) {
                    continue;
                }
                let adm = admissible_axes(axes, Some(prev_ax), exclude_reversal);
                if !adm.is_empty() {
                    let bp = BigRational::from_u64_ratio(1, adm.len() as u64)?;
                    let dsts: Vec<usize> = adm
                        .into_iter()
                        .map(|ax| 4 * (vertex ^ (1 << ax)) + ax)
                        .collect();
                    transitions[4 * vertex + prev_ax] = Some((dsts, bp));
                }
            }
        }

        for _ in 1..steps {
            let mut next_counts = vec![BigUint::zero(); 64];
            let mut next_masses = vec![BigRational::zero(); 64];
            for src in 0..64 {
                if full_counts[src].is_zero() {
                    continue;
                }
                let (dsts, bp) = transitions[src]
                    .as_ref()
                    .ok_or_else(|| "empty admissible axis set during Q4 enumeration".to_string())?;
                let step_mass = full_masses[src].mul_ref(bp);
                for &dst in dsts {
                    next_counts[dst] = next_counts[dst].add_ref(&full_counts[src]);
                    next_masses[dst] = next_masses[dst].add_ref(&step_mass);
                }
            }
            full_counts = next_counts;
            full_masses = next_masses;
        }
    }

    let mut total_paths = BigUint::zero();
    let mut counts_by_shell: BTreeMap<usize, BigUint> =
        shell_order.iter().map(|&s| (s, BigUint::zero())).collect();
    let mut masses_by_shell: BTreeMap<usize, BigRational> =
        shell_order.iter().map(|&s| (s, BigRational::zero())).collect();

    for vertex in 0..16 {
        let sh = hamming_weight_q4(vertex)?;
        for ax in 0..4 {
            let state_idx = 4 * vertex + ax;
            if full_counts[state_idx].is_zero() && full_masses[state_idx].is_zero() {
                continue;
            }
            total_paths = total_paths.add_ref(&full_counts[state_idx]);
            let c_entry = counts_by_shell
                .get_mut(&sh)
                .ok_or_else(|| format!("endpoint Hamming weight {sh} missing from shell_order"))?;
            *c_entry = c_entry.add_ref(&full_counts[state_idx]);
            let m_entry = masses_by_shell.get_mut(&sh).unwrap();
            *m_entry = m_entry.add_ref(&full_masses[state_idx]);
        }
    }

    let mut sum_counts = BigUint::zero();
    for c in counts_by_shell.values() {
        sum_counts = sum_counts.add_ref(c);
    }
    if sum_counts != total_paths {
        return Err("Q4 path multiplicity conservation check failed".to_string());
    }
    let mut sum_masses = BigRational::zero();
    for m in masses_by_shell.values() {
        sum_masses = sum_masses.add_ref(m);
    }
    if sum_masses != BigRational::one() {
        return Err("Q4 path probability normalization check failed".to_string());
    }

    let mut reachable_states = 0_usize;
    for idx in 0..64 {
        let expected = BigRational::new(
            BigInt::from_parts(1, full_counts[idx].clone()),
            total_paths.clone(),
        )?;
        if full_masses[idx] != expected {
            return Err(format!("Q4 equiprobable mass mismatch at state index {idx}"));
        }
        if !full_counts[idx].is_zero() {
            reachable_states += 1;
        }
    }

    let mut shell_counts = Vec::with_capacity(shell_order.len());
    let mut shell_masses = Vec::with_capacity(shell_order.len());
    for &sh in shell_order {
        let cnt = counts_by_shell[&sh].clone();
        let mass = masses_by_shell[&sh].clone();
        let expected_shell_mass =
            BigRational::new(BigInt::from_parts(1, cnt.clone()), total_paths.clone())?;
        if mass != expected_shell_mass {
            return Err(format!("Q4 equiprobable mass mismatch in shell {sh}"));
        }
        shell_counts.push((sh, cnt));
        shell_masses.push(mass);
    }

    Ok(Q4CaseEval {
        total_paths,
        reachable_states,
        full_counts,
        full_masses,
        shell_counts,
        shell_masses,
    })
}

fn propagate_q4_edge64(
    origin_vertex: usize,
    axes: &[usize],
    max_step: usize,
    shell_order: &[usize],
    exclude_reversal: bool,
) -> Result<(BTreeMap<usize, Vec<BigRational>>, BTreeMap<usize, Vec<BigRational>>), String> {
    if max_step < 1 {
        return Err(format!("max_step must be >= 1, got {max_step}"));
    }

    // Build 64x64 row-stochastic transition matrix on active states (16 vertices x 4 axes).
    let mut mat = vec![vec![BigRational::zero(); 64]; 64];
    for vertex in 0..16 {
        for inc_ax in 0..4 {
            let src = 4 * vertex + inc_ax;
            if !axes.contains(&inc_ax) {
                mat[src][src] = BigRational::one();
                continue;
            }
            let adm = admissible_axes(axes, Some(inc_ax), exclude_reversal);
            if adm.is_empty() {
                return Err("empty admissible axis set in 64-edge matrix".to_string());
            }
            let step_p = BigRational::from_u64_ratio(1, adm.len() as u64)?;
            for nxt_ax in adm {
                let nxt_v = vertex ^ (1 << nxt_ax);
                let dst = 4 * nxt_v + nxt_ax;
                mat[src][dst] = mat[src][dst].add_ref(&step_p);
            }
        }
    }

    let mut vec = vec![BigRational::zero(); 64];
    let init_p = BigRational::from_u64_ratio(1, axes.len() as u64)?;
    for &ax in axes {
        let first_v = origin_vertex ^ (1 << ax);
        vec[4 * first_v + ax] = init_p.clone();
    }

    let mut shell_laws = BTreeMap::new();
    let mut full_laws = BTreeMap::new();

    for step in 1..=max_step {
        if step > 1 {
            let mut next_vec = vec![BigRational::zero(); 64];
            for src in 0..64 {
                if vec[src].is_zero() {
                    continue;
                }
                for dst in 0..64 {
                    if !mat[src][dst].is_zero() {
                        let contrib = vec[src].mul_ref(&mat[src][dst]);
                        next_vec[dst] = next_vec[dst].add_ref(&contrib);
                    }
                }
            }
            vec = next_vec;
        }
        full_laws.insert(step, vec.clone());

        let mut by_shell: BTreeMap<usize, BigRational> =
            shell_order.iter().map(|&s| (s, BigRational::zero())).collect();
        for vertex in 0..16 {
            let sh = hamming_weight_q4(vertex)?;
            let mut v_mass = BigRational::zero();
            for ax in 0..4 {
                v_mass = v_mass.add_ref(&vec[4 * vertex + ax]);
            }
            if let Some(slot) = by_shell.get_mut(&sh) {
                *slot = slot.add_ref(&v_mass);
            }
        }
        let ordered: Vec<BigRational> = shell_order.iter().map(|s| by_shell[s].clone()).collect();
        let mut total = BigRational::zero();
        for m in &ordered {
            total = total.add_ref(m);
        }
        if total != BigRational::one() {
            return Err(format!("64-edge Q4 shell law at step {step} does not sum to 1"));
        }
        shell_laws.insert(step, ordered);
    }

    Ok((shell_laws, full_laws))
}

fn compute_adjacent_step_tv(
    shell_laws: &BTreeMap<usize, Vec<BigRational>>,
    steps_to_check: &[usize],
    shell_order: &[usize],
) -> Result<Vec<JsonValue>, String> {
    let binom = [1_u64, 4, 6, 4, 1];
    let mut stationary = Vec::with_capacity(shell_order.len());
    for &sh in shell_order {
        stationary.push(BigRational::from_u64_ratio(binom[sh], 16)?);
    }
    let half = BigRational::from_u64_ratio(1, 2)?;
    let mut out = Vec::with_capacity(steps_to_check.len());
    for &step in steps_to_check {
        let law_t = shell_laws
            .get(&step)
            .ok_or_else(|| format!("missing shell law at step {step}"))?;
        let law_t1 = shell_laws
            .get(&(step + 1))
            .ok_or_else(|| format!("missing shell law at step {}", step + 1))?;
        let mut l1 = BigRational::zero();
        for idx in 0..shell_order.len() {
            let avg = law_t[idx].add_ref(&law_t1[idx]).mul_ref(&half);
            let diff = avg.sub_ref(&stationary[idx]).abs();
            l1 = l1.add_ref(&diff);
        }
        let tv = l1.mul_ref(&half);
        out.push(JsonValue::Object(vec![
            ("step".to_string(), JsonValue::Int(BigInt::from_u64(step as u64))),
            ("value".to_string(), JsonValue::Str(tv.to_canonical_string())),
        ]));
    }
    Ok(out)
}

fn solve_current_ring(
    isotope: &str,
    carriers: &[String],
    durations_map: &BTreeMap<String, BigInt>,
    sign_neg_mass: &BigRational,
    sign_pos_mass: &BigRational,
) -> Result<JsonValue, String> {
    let n = carriers.len();
    if n < 2 {
        return Err(format!(
            "$.r07_current.rings.{isotope}: ring must contain at least 2 carriers"
        ));
    }
    if n > 20 {
        return Err(format!(
            "$.r07_current.rings.{isotope}: carrier count {n} exceeds bounded exact enumeration limit 20"
        ));
    }
    let mut durations = Vec::with_capacity(n);
    for cname in carriers {
        let dur = durations_map
            .get(cname)
            .ok_or_else(|| format!("$.r07_current.rings.{isotope}: unknown carrier {cname:?}"))?;
        durations.push(dur.clone());
    }
    let mut offsets = Vec::with_capacity(n);
    for i in 0..n {
        let prev = if i == 0 { n - 1 } else { i - 1 };
        let sum = durations[i].add_ref(&durations[prev]);
        offsets.push(durations[i].mul_ref(&sum));
    }
    let mut active = Vec::with_capacity(n);
    for i in 0..n {
        let nxt = (i + 1) % n;
        active.push(offsets[i] < offsets[nxt]);
    }

    let total_paths: u64 = 1_u64 << n;
    let mut counts_by_current: BTreeMap<BigInt, u64> = BTreeMap::new();
    let mut masses_by_current: BTreeMap<BigInt, BigRational> = BTreeMap::new();

    // Match itertools.product((-1, 1), repeat=n) order ( doesn't affect sorted BTreeMap, exact ).
    for mask in 0..total_paths {
        let mut path_mass = BigRational::one();
        let mut endpoint = BigInt::zero();
        for idx in 0..n {
            let bit = (mask >> idx) & 1;
            let (sign_i, sm) = if bit == 1 {
                (1_i64, sign_pos_mass)
            } else {
                (-1_i64, sign_neg_mass)
            };
            path_mass = path_mass.mul_ref(sm);
            if active[idx] {
                let contrib = BigInt::from_i64(-sign_i).mul_ref(&durations[idx]);
                endpoint = endpoint.add_ref(&contrib);
            }
        }
        *counts_by_current.entry(endpoint.clone()).or_insert(0) += 1;
        let m_slot = masses_by_current
            .entry(endpoint)
            .or_insert_with(BigRational::zero);
        *m_slot = m_slot.add_ref(&path_mass);
    }

    let mut bins = Vec::with_capacity(counts_by_current.len());
    let mut mean = BigRational::zero();
    let mut mass_sum = BigRational::zero();
    for (label, cnt) in &counts_by_current {
        let mass = masses_by_current[label].clone();
        mass_sum = mass_sum.add_ref(&mass);
        let label_rat = BigRational::new(label.clone(), BigUint::one())?;
        mean = mean.add_ref(&label_rat.mul_ref(&mass));
        bins.push(JsonValue::Object(vec![
            ("label".to_string(), JsonValue::Int(label.clone())),
            ("count".to_string(), JsonValue::Int(BigInt::from_u64(*cnt))),
            ("mass".to_string(), JsonValue::Str(mass.to_canonical_string())),
        ]));
    }
    if mass_sum != BigRational::one() {
        return Err(format!("current/{isotope}: probability mass does not sum to 1"));
    }

    let mut variance = BigRational::zero();
    for (label, _) in &counts_by_current {
        let mass = &masses_by_current[label];
        let label_rat = BigRational::new(label.clone(), BigUint::one())?;
        let diff = label_rat.sub_ref(&mean);
        let sq = diff.mul_ref(&diff);
        variance = variance.add_ref(&sq.mul_ref(mass));
    }

    Ok(JsonValue::Object(vec![
        ("case".to_string(), JsonValue::Str(format!("current/{isotope}"))),
        ("total_paths".to_string(), JsonValue::Int(BigInt::from_u64(total_paths))),
        ("bins".to_string(), JsonValue::Array(bins)),
        ("mean".to_string(), JsonValue::Str(mean.to_canonical_string())),
        ("variance".to_string(), JsonValue::Str(variance.to_canonical_string())),
    ]))
}

fn validate_setup(doc: &JsonValue, strict_fixture_v1: bool) -> Result<(Q4Config, CurrentConfig), String> {
    doc.check_exact_keys("$", &["r05_q4", "r07_current"])?;

    let q4 = doc.obj_req("$", "r05_q4")?;
    q4.check_exact_keys(
        "$.r05_q4",
        &[
            "model",
            "axes",
            "origin_vertex",
            "initial_incoming_axis",
            "path_law",
            "window_steps",
            "observable",
            "shell_order",
            "cases",
        ],
    )?;

    let q4_model = q4.obj_req("$.r05_q4", "model")?.as_str("$.r05_q4.model")?;
    if q4_model != "four-bit cube with single-axis flips" {
        return Err(format!("$.r05_q4.model: unsupported declaration {q4_model:?}"));
    }

    let axes_arr = q4.obj_req("$.r05_q4", "axes")?.as_array("$.r05_q4.axes")?;
    let mut axes = Vec::with_capacity(axes_arr.len());
    let mut seen_axes = BTreeSet::new();
    for (idx, item) in axes_arr.iter().enumerate() {
        let ax_i = item.as_i64(&format!("$.r05_q4.axes[{idx}]"))?;
        if !(0..=3).contains(&ax_i) {
            return Err(format!("$.r05_q4.axes[{idx}]: bit axis out of range 0..3: {ax_i}"));
        }
        let ax_u = ax_i as usize;
        if !seen_axes.insert(ax_u) {
            return Err(format!("$.r05_q4.axes: duplicate axis {ax_u}"));
        }
        axes.push(ax_u);
    }
    if strict_fixture_v1 && axes != vec![0, 1, 2, 3] {
        return Err(format!("$.r05_q4.axes: expected [0, 1, 2, 3], got {axes:?}"));
    }
    if axes.len() < 2 {
        return Err("$.r05_q4.axes: at least 2 distinct axes are required".to_string());
    }

    let origin_i = q4
        .obj_req("$.r05_q4", "origin_vertex")?
        .as_i64("$.r05_q4.origin_vertex")?;
    if !(0..=15).contains(&origin_i) {
        return Err(format!(
            "$.r05_q4.origin_vertex: must be in 0..15, got {origin_i}"
        ));
    }
    let origin_vertex = origin_i as usize;

    if *q4.obj_req("$.r05_q4", "initial_incoming_axis")? != JsonValue::Null {
        return Err("$.r05_q4.initial_incoming_axis: expected null".to_string());
    }

    let path_law = q4.obj_req("$.r05_q4", "path_law")?.as_str("$.r05_q4.path_law")?;
    if path_law != "uniform over admissible axes at every step" {
        return Err(format!("$.r05_q4.path_law: unsupported declaration {path_law:?}"));
    }

    let win_arr = q4
        .obj_req("$.r05_q4", "window_steps")?
        .as_array("$.r05_q4.window_steps")?;
    if win_arr.len() != 2 {
        return Err("$.r05_q4.window_steps: expected 2-element integer list".to_string());
    }
    let win_start = win_arr[0].as_i64("$.r05_q4.window_steps[0]")?;
    let win_end = win_arr[1].as_i64("$.r05_q4.window_steps[1]")?;
    if win_start != 0 || win_end <= 0 || win_end > 10_000 {
        return Err(format!(
            "$.r05_q4.window_steps: invalid window [{win_start}, {win_end}]"
        ));
    }
    if strict_fixture_v1 && win_end != 4 {
        return Err(format!(
            "$.r05_q4.window_steps: contract {CONTRACT_V1} requires [0, 4], got [{win_start}, {win_end}]"
        ));
    }
    let steps = win_end as usize;

    let q4_obs = q4
        .obj_req("$.r05_q4", "observable")?
        .as_str("$.r05_q4.observable")?;
    if q4_obs != "Hamming weight of the final vertex" {
        return Err(format!("$.r05_q4.observable: unsupported declaration {q4_obs:?}"));
    }

    let sh_arr = q4
        .obj_req("$.r05_q4", "shell_order")?
        .as_array("$.r05_q4.shell_order")?;
    if sh_arr.len() != 5 {
        return Err("$.r05_q4.shell_order: expected 5 shell labels".to_string());
    }
    let mut shell_order = Vec::with_capacity(5);
    let mut seen_shells = BTreeSet::new();
    for (idx, item) in sh_arr.iter().enumerate() {
        let sh_i = item.as_i64(&format!("$.r05_q4.shell_order[{idx}]"))?;
        if !(0..=4).contains(&sh_i) {
            return Err(format!("$.r05_q4.shell_order[{idx}]: invalid shell {sh_i}"));
        }
        let sh_u = sh_i as usize;
        if !seen_shells.insert(sh_u) {
            return Err(format!("$.r05_q4.shell_order: duplicate shell {sh_u}"));
        }
        shell_order.push(sh_u);
    }
    if strict_fixture_v1 && shell_order != vec![0, 1, 2, 3, 4] {
        return Err(format!(
            "$.r05_q4.shell_order: expected [0, 1, 2, 3, 4], got {shell_order:?}"
        ));
    }

    let cases = q4.obj_req("$.r05_q4", "cases")?;
    cases.check_exact_keys(
        "$.r05_q4.cases",
        &["incoming_axis_memory", "immediate_reversal_control"],
    )?;
    if cases
        .obj_req("$.r05_q4.cases", "incoming_axis_memory")?
        .as_str("$.r05_q4.cases.incoming_axis_memory")?
        != "exclude immediate reversal"
    {
        return Err(
            "$.r05_q4.cases.incoming_axis_memory: expected 'exclude immediate reversal'".to_string(),
        );
    }
    if cases
        .obj_req("$.r05_q4.cases", "immediate_reversal_control")?
        .as_str("$.r05_q4.cases.immediate_reversal_control")?
        != "allow immediate reversal"
    {
        return Err(
            "$.r05_q4.cases.immediate_reversal_control: expected 'allow immediate reversal'"
                .to_string(),
        );
    }

    let cur = doc.obj_req("$", "r07_current")?;
    cur.check_exact_keys(
        "$.r07_current",
        &[
            "model",
            "support",
            "initial_orientation_response",
            "initial_reflection_memory",
            "orientation_law",
            "sign_masses",
            "commit_offset",
            "boundary",
            "window",
            "observable",
            "duration_by_carrier",
            "rings",
        ],
    )?;

    if cur.obj_req("$.r07_current", "model")?.as_str("$.r07_current.model")?
        != "conditional coupled-preparation first round"
    {
        return Err("$.r07_current.model: unsupported declaration".to_string());
    }
    if cur
        .obj_req("$.r07_current", "support")?
        .as_str("$.r07_current.support")?
        != "ordered cyclic ring"
    {
        return Err("$.r07_current.support: unsupported declaration".to_string());
    }
    if cur
        .obj_req("$.r07_current", "initial_orientation_response")?
        .as_i64("$.r07_current.initial_orientation_response")?
        != 0
    {
        return Err("$.r07_current.initial_orientation_response: expected 0".to_string());
    }
    if cur
        .obj_req("$.r07_current", "initial_reflection_memory")?
        .as_i64("$.r07_current.initial_reflection_memory")?
        != 0
    {
        return Err("$.r07_current.initial_reflection_memory: expected 0".to_string());
    }
    if cur
        .obj_req("$.r07_current", "orientation_law")?
        .as_str("$.r07_current.orientation_law")?
        != "independent signs on the carriers"
    {
        return Err("$.r07_current.orientation_law: unsupported declaration".to_string());
    }

    let sm = cur.obj_req("$.r07_current", "sign_masses")?;
    sm.check_exact_keys("$.r07_current.sign_masses", &["-1", "+1"])?;
    let s_neg_str = sm
        .obj_req("$.r07_current.sign_masses", "-1")?
        .as_str("$.r07_current.sign_masses['-1']")?;
    let s_pos_str = sm
        .obj_req("$.r07_current.sign_masses", "+1")?
        .as_str("$.r07_current.sign_masses['+1']")?;
    let mass_neg = BigRational::parse_canonical_strict(s_neg_str)
        .map_err(|e| format!("$.r07_current.sign_masses['-1']: {e}"))?;
    let mass_pos = BigRational::parse_canonical_strict(s_pos_str)
        .map_err(|e| format!("$.r07_current.sign_masses['+1']: {e}"))?;
    if mass_neg.is_negative() || mass_pos.is_negative() {
        return Err("$.r07_current.sign_masses: negative sign mass is not permitted".to_string());
    }
    if mass_neg.add_ref(&mass_pos) != BigRational::one() {
        return Err("$.r07_current.sign_masses: sign masses must sum to 1".to_string());
    }
    let half = BigRational::from_u64_ratio(1, 2)?;
    if strict_fixture_v1 && (mass_neg != half || mass_pos != half) {
        return Err(format!(
            "$.r07_current.sign_masses: contract {CONTRACT_V1} requires ('1/2', '1/2')"
        ));
    }

    if cur
        .obj_req("$.r07_current", "commit_offset")?
        .as_str("$.r07_current.commit_offset")?
        != "r[i] * (r[i] + r[previous])"
    {
        return Err("$.r07_current.commit_offset: unsupported declaration".to_string());
    }
    if cur
        .obj_req("$.r07_current", "boundary")?
        .as_str("$.r07_current.boundary")?
        != "post-formation oriented contacts at the prepared outer closure"
    {
        return Err("$.r07_current.boundary: unsupported declaration".to_string());
    }
    if cur
        .obj_req("$.r07_current", "window")?
        .as_str("$.r07_current.window")?
        != "end of formation through the first outer commit"
    {
        return Err("$.r07_current.window: unsupported declaration".to_string());
    }
    if cur
        .obj_req("$.r07_current", "observable")?
        .as_str("$.r07_current.observable")?
        != "sum -sign[i] * r[i] where offset[i] < offset[next]"
    {
        return Err("$.r07_current.observable: unsupported declaration".to_string());
    }

    let dur_obj = cur.obj_req("$.r07_current", "duration_by_carrier")?;
    if strict_fixture_v1 {
        dur_obj.check_exact_keys(
            "$.r07_current.duration_by_carrier",
            &["proton", "neutron", "electron"],
        )?;
    }
    let dur_entries = dur_obj.as_object("$.r07_current.duration_by_carrier")?;
    if dur_entries.is_empty() {
        return Err("$.r07_current.duration_by_carrier: must be non-empty".to_string());
    }
    let mut durations = BTreeMap::new();
    for (cname, dval) in dur_entries {
        let di = dval.as_int(&format!("$.r07_current.duration_by_carrier.{cname}"))?;
        if !di.is_positive() {
            return Err(format!(
                "$.r07_current.duration_by_carrier.{cname}: duration must be positive, got {di}"
            ));
        }
        durations.insert(cname.clone(), di.clone());
    }

    let rings_obj = cur.obj_req("$.r07_current", "rings")?;
    let mut validated_rings: Vec<(String, Vec<String>)> = Vec::new();
    if strict_fixture_v1 {
        rings_obj.check_exact_keys("$.r07_current.rings", &["1H", "2H", "3H"])?;
        let expected_rings: [(&str, &[&str]); 3] = [
            ("1H", &["proton", "electron"]),
            ("2H", &["proton", "neutron", "electron"]),
            ("3H", &["proton", "neutron", "neutron", "electron"]),
        ];
        for (iso, exp_carriers) in expected_rings {
            let r_arr = rings_obj
                .obj_req("$.r07_current.rings", iso)?
                .as_array(&format!("$.r07_current.rings.{iso}"))?;
            let mut clist = Vec::with_capacity(r_arr.len());
            for (idx, item) in r_arr.iter().enumerate() {
                let s = item.as_str(&format!("$.r07_current.rings.{iso}[{idx}]"))?;
                if !durations.contains_key(s) {
                    return Err(format!("$.r07_current.rings.{iso}: unknown carrier {s:?}"));
                }
                clist.push(s.to_string());
            }
            let exp_vec: Vec<String> = exp_carriers.iter().map(|s| (*s).to_string()).collect();
            if clist != exp_vec {
                return Err(format!(
                    "$.r07_current.rings.{iso}: expected neutral carrier order {exp_vec:?}, got {clist:?}"
                ));
            }
            validated_rings.push((iso.to_string(), clist));
        }
    } else {
        let ring_entries = rings_obj.as_object("$.r07_current.rings")?;
        if ring_entries.is_empty() {
            return Err("$.r07_current.rings: must be non-empty".to_string());
        }
        // Emit canonical 1H, 2H, 3H order if those are the keys, else sorted key order.
        let key_set: BTreeSet<&str> = ring_entries.iter().map(|(k, _)| k.as_str()).collect();
        let ordered_keys: Vec<String> = if key_set == BTreeSet::from(["1H", "2H", "3H"]) {
            vec!["1H".to_string(), "2H".to_string(), "3H".to_string()]
        } else {
            key_set.into_iter().map(str::to_string).collect()
        };
        for iso in ordered_keys {
            let r_arr = rings_obj
                .obj_req("$.r07_current.rings", &iso)?
                .as_array(&format!("$.r07_current.rings.{iso}"))?;
            let mut clist = Vec::with_capacity(r_arr.len());
            for (idx, item) in r_arr.iter().enumerate() {
                let s = item.as_str(&format!("$.r07_current.rings.{iso}[{idx}]"))?;
                if !durations.contains_key(s) {
                    return Err(format!("$.r07_current.rings.{iso}: unknown carrier {s:?}"));
                }
                clist.push(s.to_string());
            }
            validated_rings.push((iso, clist));
        }
    }

    Ok((
        Q4Config {
            origin_vertex,
            axes,
            steps,
            shell_order,
        },
        CurrentConfig {
            durations,
            sign_neg_mass: mass_neg,
            sign_pos_mass: mass_pos,
            rings: validated_rings,
        },
    ))
}

fn format_q4_case_json(name: &str, eval: &Q4CaseEval, emit_full_states: bool) -> Result<JsonValue, String> {
    let mut fields = vec![
        ("case".to_string(), JsonValue::Str(name.to_string())),
        (
            "total_paths".to_string(),
            JsonValue::Int(BigInt::from_parts(1, eval.total_paths.clone())),
        ),
    ];

    if emit_full_states {
        let mut full_arr = Vec::with_capacity(64);
        for vertex in 0..16 {
            let sh = hamming_weight_q4(vertex)?;
            for ax in 0..4 {
                let idx = 4 * vertex + ax;
                full_arr.push(JsonValue::Object(vec![
                    ("vertex".to_string(), JsonValue::Int(BigInt::from_u64(vertex as u64))),
                    (
                        "incoming_axis".to_string(),
                        JsonValue::Int(BigInt::from_u64(ax as u64)),
                    ),
                    ("shell".to_string(), JsonValue::Int(BigInt::from_u64(sh as u64))),
                    (
                        "count".to_string(),
                        JsonValue::Int(BigInt::from_parts(1, eval.full_counts[idx].clone())),
                    ),
                    (
                        "mass".to_string(),
                        JsonValue::Str(eval.full_masses[idx].to_canonical_string()),
                    ),
                ]));
            }
        }
        fields.push((
            "reachable_states".to_string(),
            JsonValue::Int(BigInt::from_u64(eval.reachable_states as u64)),
        ));
        fields.push(("full_states".to_string(), JsonValue::Array(full_arr)));
    }

    let mut bins = Vec::with_capacity(eval.shell_counts.len());
    for (idx, (sh, cnt)) in eval.shell_counts.iter().enumerate() {
        bins.push(JsonValue::Object(vec![
            ("label".to_string(), JsonValue::Int(BigInt::from_u64(*sh as u64))),
            ("count".to_string(), JsonValue::Int(BigInt::from_parts(1, cnt.clone()))),
            (
                "mass".to_string(),
                JsonValue::Str(eval.shell_masses[idx].to_canonical_string()),
            ),
        ]));
    }
    fields.push(("bins".to_string(), JsonValue::Array(bins)));
    Ok(JsonValue::Object(fields))
}

pub fn evaluate_exact_bytes(
    setup_bytes: &[u8],
    contract: &str,
    include_full_states: bool,
) -> Result<JsonValue, String> {
    if contract != CONTRACT_V1 && contract != CONTRACT_FULL_STATE_V1 {
        return Err(format!(
            "unsupported contract {contract:?} (expected {CONTRACT_V1:?} or {CONTRACT_FULL_STATE_V1:?})"
        ));
    }
    let strict_v1 = contract == CONTRACT_V1;
    let emit_full = include_full_states || contract == CONTRACT_FULL_STATE_V1;

    // Hash raw setup bytes before UTF-8 decoding or JSON normalization.
    let setup_sha256 = sha256_hex(setup_bytes);
    let doc = parse_strict_json_bytes(setup_bytes)?;
    let (q4_cfg, cur_cfg) = validate_setup(&doc, strict_v1)?;

    let mem_eval = enumerate_q4_paths(
        q4_cfg.origin_vertex,
        &q4_cfg.axes,
        q4_cfg.steps,
        &q4_cfg.shell_order,
        true,
    )?;
    let rev_eval = enumerate_q4_paths(
        q4_cfg.origin_vertex,
        &q4_cfg.axes,
        q4_cfg.steps,
        &q4_cfg.shell_order,
        false,
    )?;

    let max_tv_horizon = q4_cfg.steps.max(11);
    let (edge64_mem_shells, edge64_mem_full) = propagate_q4_edge64(
        q4_cfg.origin_vertex,
        &q4_cfg.axes,
        max_tv_horizon,
        &q4_cfg.shell_order,
        true,
    )?;
    let (edge64_rev_shells, edge64_rev_full) = propagate_q4_edge64(
        q4_cfg.origin_vertex,
        &q4_cfg.axes,
        q4_cfg.steps,
        &q4_cfg.shell_order,
        false,
    )?;

    if edge64_mem_shells[&q4_cfg.steps] != mem_eval.shell_masses
        || edge64_mem_full[&q4_cfg.steps] != mem_eval.full_masses
    {
        return Err(
            "Q4 incoming_axis_memory mismatch between path enumeration and 64-edge QQ matrix"
                .to_string(),
        );
    }
    if edge64_rev_shells[&q4_cfg.steps] != rev_eval.shell_masses
        || edge64_rev_full[&q4_cfg.steps] != rev_eval.full_masses
    {
        return Err(
            "Q4 immediate_reversal_control mismatch between path enumeration and 64-edge QQ matrix"
                .to_string(),
        );
    }

    let tv_records = compute_adjacent_step_tv(&edge64_mem_shells, &[4, 10], &q4_cfg.shell_order)?;

    let mut cases_out = vec![
        format_q4_case_json("q4/incoming_axis_memory", &mem_eval, emit_full)?,
        format_q4_case_json("q4/immediate_reversal_control", &rev_eval, emit_full)?,
    ];
    for (iso, carriers) in &cur_cfg.rings {
        cases_out.push(solve_current_ring(
            iso,
            carriers,
            &cur_cfg.durations,
            &cur_cfg.sign_neg_mass,
            &cur_cfg.sign_pos_mass,
        )?);
    }

    Ok(JsonValue::Object(vec![
        ("contract".to_string(), JsonValue::Str(contract.to_string())),
        (
            "evidence_kind".to_string(),
            JsonValue::Str(EVIDENCE_KIND_EXACT.to_string()),
        ),
        ("setup_sha256".to_string(), JsonValue::Str(setup_sha256)),
        ("cases".to_string(), JsonValue::Array(cases_out)),
        (
            "q4_memory_adjacent_step_tv".to_string(),
            JsonValue::Array(tv_records),
        ),
    ]))
}

#[derive(Clone, Debug)]
struct ParsedFullState {
    vertex: usize,
    incoming_axis: usize,
    shell: usize,
    count: BigUint,
    mass_str: String,
    mass: BigRational,
}

#[derive(Clone, Debug)]
struct ParsedBin {
    label: BigInt,
    count: BigUint,
    mass_str: String,
    mass: BigRational,
}

fn parse_and_validate_bins(
    bins_val: &JsonValue,
    total_paths: &BigUint,
    path: &str,
    check_equiprobable: bool,
) -> Result<Vec<ParsedBin>, String> {
    let arr = bins_val.as_array(path)?;
    if arr.is_empty() {
        return Err(format!("{path}: bins must be non-empty"));
    }
    let mut out = Vec::with_capacity(arr.len());
    let mut sum_counts = BigUint::zero();
    let mut sum_masses = BigRational::zero();
    for (idx, item) in arr.iter().enumerate() {
        let bpath = format!("{path}[{idx}]");
        item.check_exact_keys(&bpath, &["label", "count", "mass"])?;
        let label = item.obj_req(&bpath, "label")?.as_int(&format!("{bpath}.label"))?.clone();
        let cnt_bi = item.obj_req(&bpath, "count")?.as_int(&format!("{bpath}.count"))?;
        if cnt_bi.is_negative() {
            return Err(format!("{bpath}.count: negative count {cnt_bi}"));
        }
        let cnt = cnt_bi.magnitude().clone();
        let mass_str = item
            .obj_req(&bpath, "mass")?
            .as_str(&format!("{bpath}.mass"))?
            .to_string();
        let mass = BigRational::parse_canonical_strict(&mass_str)
            .map_err(|e| format!("{bpath}.mass: {e}"))?;
        if mass.is_negative() || mass > BigRational::one() {
            return Err(format!("{bpath}.mass: mass {mass_str:?} outside [0, 1]"));
        }
        if check_equiprobable && !total_paths.is_zero() {
            let exp_m = BigRational::new(BigInt::from_parts(1, cnt.clone()), total_paths.clone())?;
            if mass != exp_m {
                return Err(format!(
                    "{bpath}.mass: mass {mass_str:?} != count/total_paths ({cnt}/{total_paths})"
                ));
            }
        }
        sum_counts = sum_counts.add_ref(&cnt);
        sum_masses = sum_masses.add_ref(&mass);
        out.push(ParsedBin {
            label,
            count: cnt,
            mass_str,
            mass,
        });
    }
    if &sum_counts != total_paths {
        return Err(format!(
            "{path}: sum of bin counts {sum_counts} != total_paths {total_paths}"
        ));
    }
    if sum_masses != BigRational::one() {
        return Err(format!("{path}: bin masses sum to {sum_masses} != 1"));
    }
    Ok(out)
}

fn parse_and_validate_full_states(
    fs_val: &JsonValue,
    total_paths: &BigUint,
    bins: &[ParsedBin],
    path: &str,
) -> Result<Vec<ParsedFullState>, String> {
    let arr = fs_val.as_array(path)?;
    if arr.len() != 64 {
        return Err(format!("{path}: expected 64 (vertex, incoming_axis) states, got {}", arr.len()));
    }
    let mut out = Vec::with_capacity(64);
    let mut sum_counts = BigUint::zero();
    let mut sum_masses = BigRational::zero();
    let mut shell_counts = vec![BigUint::zero(); 5];
    for (idx, item) in arr.iter().enumerate() {
        let spath = format!("{path}[{idx}]");
        item.check_exact_keys(&spath, &["vertex", "incoming_axis", "shell", "count", "mass"])?;
        let exp_v = idx / 4;
        let exp_ax = idx % 4;
        let exp_sh = hamming_weight_q4(exp_v)?;
        let v = item.obj_req(&spath, "vertex")?.as_i64(&format!("{spath}.vertex"))?;
        let ax = item
            .obj_req(&spath, "incoming_axis")?
            .as_i64(&format!("{spath}.incoming_axis"))?;
        let sh = item.obj_req(&spath, "shell")?.as_i64(&format!("{spath}.shell"))?;
        if v != exp_v as i64 || ax != exp_ax as i64 || sh != exp_sh as i64 {
            return Err(format!(
                "{spath}: expected canonical state (vertex={exp_v}, incoming_axis={exp_ax}, shell={exp_sh}), got ({v}, {ax}, {sh})"
            ));
        }
        let cnt_bi = item.obj_req(&spath, "count")?.as_int(&format!("{spath}.count"))?;
        if cnt_bi.is_negative() {
            return Err(format!("{spath}.count: negative count {cnt_bi}"));
        }
        let cnt = cnt_bi.magnitude().clone();
        let mass_str = item
            .obj_req(&spath, "mass")?
            .as_str(&format!("{spath}.mass"))?
            .to_string();
        let mass = BigRational::parse_canonical_strict(&mass_str)
            .map_err(|e| format!("{spath}.mass: {e}"))?;
        let exp_mass = BigRational::new(BigInt::from_parts(1, cnt.clone()), total_paths.clone())?;
        if mass != exp_mass {
            return Err(format!(
                "{spath}.mass: mass {mass_str:?} != count/total_paths ({cnt}/{total_paths})"
            ));
        }
        sum_counts = sum_counts.add_ref(&cnt);
        sum_masses = sum_masses.add_ref(&mass);
        shell_counts[exp_sh] = shell_counts[exp_sh].add_ref(&cnt);
        out.push(ParsedFullState {
            vertex: exp_v,
            incoming_axis: exp_ax,
            shell: exp_sh,
            count: cnt,
            mass_str,
            mass,
        });
    }
    if &sum_counts != total_paths {
        return Err(format!(
            "{path}: sum of full_states counts {sum_counts} != total_paths {total_paths}"
        ));
    }
    if sum_masses != BigRational::one() {
        return Err(format!("{path}: full_states masses sum to {sum_masses} != 1"));
    }
    for bin in bins {
        if let Some(sh) = bin.label.to_usize() {
            if sh <= 4 && shell_counts[sh] != bin.count {
                return Err(format!(
                    "{path}: projected shell {sh} count {} disagrees with bin count {}",
                    shell_counts[sh], bin.count
                ));
            }
        }
    }
    Ok(out)
}

fn fail_report(
    setup_sha: &str,
    full_states_compared: bool,
    cases_compared: usize,
    diff_fields: Vec<(String, JsonValue)>,
) -> (bool, JsonValue) {
    (
        false,
        JsonValue::Object(vec![
            ("status".to_string(), JsonValue::Str("FAIL".to_string())),
            ("setup_sha256".to_string(), JsonValue::Str(setup_sha.to_string())),
            (
                "full_states_compared".to_string(),
                JsonValue::Bool(full_states_compared),
            ),
            (
                "cases_compared".to_string(),
                JsonValue::Int(BigInt::from_u64(cases_compared as u64)),
            ),
            ("first_difference".to_string(), JsonValue::Object(diff_fields)),
        ]),
    )
}

/// Compare two exact producer records, comparing complete labelled `(vertex, incoming_axis)`
/// distributions FIRST when present (or failing if `require_full_states` is set and either
/// side lacks `full_states`).
pub fn compare_exact_records(
    left_bytes: &[u8],
    right_bytes: &[u8],
    require_full_states: bool,
) -> Result<(bool, JsonValue), String> {
    let left = parse_strict_json_bytes(left_bytes).map_err(|e| format!("left: {e}"))?;
    let right = parse_strict_json_bytes(right_bytes).map_err(|e| format!("right: {e}"))?;

    let req_top = &[
        "contract",
        "evidence_kind",
        "setup_sha256",
        "cases",
        "q4_memory_adjacent_step_tv",
    ];
    left.check_exact_keys("left.$", req_top)?;
    right.check_exact_keys("right.$", req_top)?;

    let l_ev = left.obj_req("left.$", "evidence_kind")?.as_str("left.$.evidence_kind")?;
    let r_ev = right
        .obj_req("right.$", "evidence_kind")?
        .as_str("right.$.evidence_kind")?;
    if l_ev != EVIDENCE_KIND_EXACT || r_ev != EVIDENCE_KIND_EXACT {
        return Err(format!(
            "compare requires evidence_kind={EVIDENCE_KIND_EXACT:?}, got left={l_ev:?}, right={r_ev:?}"
        ));
    }

    let l_sha = left.obj_req("left.$", "setup_sha256")?.as_str("left.$.setup_sha256")?;
    let r_sha = right
        .obj_req("right.$", "setup_sha256")?
        .as_str("right.$.setup_sha256")?;
    if l_sha != r_sha {
        return Ok(fail_report(
            l_sha,
            false,
            0,
            vec![
                ("scope".to_string(), JsonValue::Str("setup_sha256".to_string())),
                ("label".to_string(), JsonValue::Str("$.setup_sha256".to_string())),
                ("left".to_string(), JsonValue::Str(l_sha.to_string())),
                ("right".to_string(), JsonValue::Str(r_sha.to_string())),
            ],
        ));
    }

    let l_contract = left.obj_req("left.$", "contract")?.as_str("left.$.contract")?;
    let r_contract = right.obj_req("right.$", "contract")?.as_str("right.$.contract")?;
    if l_contract != r_contract {
        return Ok(fail_report(
            l_sha,
            false,
            0,
            vec![
                ("scope".to_string(), JsonValue::Str("contract".to_string())),
                ("label".to_string(), JsonValue::Str("$.contract".to_string())),
                ("left".to_string(), JsonValue::Str(l_contract.to_string())),
                ("right".to_string(), JsonValue::Str(r_contract.to_string())),
            ],
        ));
    }

    let l_cases = left.obj_req("left.$", "cases")?.as_array("left.$.cases")?;
    let r_cases = right.obj_req("right.$", "cases")?.as_array("right.$.cases")?;
    if l_cases.len() != r_cases.len() {
        return Ok(fail_report(
            l_sha,
            false,
            0,
            vec![
                ("scope".to_string(), JsonValue::Str("cases_len".to_string())),
                ("label".to_string(), JsonValue::Str("$.cases".to_string())),
                (
                    "left".to_string(),
                    JsonValue::Int(BigInt::from_u64(l_cases.len() as u64)),
                ),
                (
                    "right".to_string(),
                    JsonValue::Int(BigInt::from_u64(r_cases.len() as u64)),
                ),
            ],
        ));
    }

    let mut full_states_compared = false;

    for (c_idx, (lc, rc)) in l_cases.iter().zip(r_cases.iter()).enumerate() {
        let l_path = format!("left.$.cases[{c_idx}]");
        let r_path = format!("right.$.cases[{c_idx}]");
        let l_name = lc.obj_req(&l_path, "case")?.as_str(&format!("{l_path}.case"))?;
        let r_name = rc.obj_req(&r_path, "case")?.as_str(&format!("{r_path}.case"))?;
        if l_name != r_name {
            return Ok(fail_report(
                l_sha,
                full_states_compared,
                c_idx,
                vec![
                    ("scope".to_string(), JsonValue::Str("case_name".to_string())),
                    (
                        "label".to_string(),
                        JsonValue::Str(format!("$.cases[{c_idx}].case")),
                    ),
                    ("left".to_string(), JsonValue::Str(l_name.to_string())),
                    ("right".to_string(), JsonValue::Str(r_name.to_string())),
                ],
            ));
        }

        let l_tot_bi = lc
            .obj_req(&l_path, "total_paths")?
            .as_int(&format!("{l_path}.total_paths"))?;
        let r_tot_bi = rc
            .obj_req(&r_path, "total_paths")?
            .as_int(&format!("{r_path}.total_paths"))?;
        if !l_tot_bi.is_positive() || !r_tot_bi.is_positive() {
            return Err(format!("case {l_name}: total_paths must be positive"));
        }
        let l_tot = l_tot_bi.magnitude().clone();
        let r_tot = r_tot_bi.magnitude().clone();

        let is_q4 = l_name.starts_with("q4/");
        let l_bins = parse_and_validate_bins(
            lc.obj_req(&l_path, "bins")?,
            &l_tot,
            &format!("{l_path}.bins"),
            is_q4,
        )?;
        let r_bins = parse_and_validate_bins(
            rc.obj_req(&r_path, "bins")?,
            &r_tot,
            &format!("{r_path}.bins"),
            is_q4,
        )?;

        if is_q4 {
            let l_fs_opt = lc.obj_get("full_states");
            let r_fs_opt = rc.obj_get("full_states");
            if require_full_states && (l_fs_opt.is_none() || r_fs_opt.is_none()) {
                return Err(format!(
                    "compare --require-full-states failed: case {l_name:?} lacks full_states (left_present={}, right_present={})",
                    l_fs_opt.is_some(),
                    r_fs_opt.is_some()
                ));
            }
            if let (Some(lfs_val), Some(rfs_val)) = (l_fs_opt, r_fs_opt) {
                let l_fs = parse_and_validate_full_states(
                    lfs_val,
                    &l_tot,
                    &l_bins,
                    &format!("{l_path}.full_states"),
                )?;
                let r_fs = parse_and_validate_full_states(
                    rfs_val,
                    &r_tot,
                    &r_bins,
                    &format!("{r_path}.full_states"),
                )?;
                full_states_compared = true;

                let shells_identical = l_tot == r_tot
                    && l_bins.len() == r_bins.len()
                    && l_bins
                        .iter()
                        .zip(r_bins.iter())
                        .all(|(a, b)| a.label == b.label && a.count == b.count && a.mass == b.mass);

                // Compare complete labelled (vertex, incoming_axis) state distribution FIRST!
                for (ls, rs) in l_fs.iter().zip(r_fs.iter()) {
                    if ls.count != rs.count || ls.mass != rs.mass || ls.mass_str != rs.mass_str {
                        let state_label = format!(
                            "(vertex={}, incoming_axis={})",
                            ls.vertex, ls.incoming_axis
                        );
                        return Ok(fail_report(
                            l_sha,
                            full_states_compared,
                            c_idx,
                            vec![
                                ("case".to_string(), JsonValue::Str(l_name.to_string())),
                                ("scope".to_string(), JsonValue::Str("full_state".to_string())),
                                ("label".to_string(), JsonValue::Str(state_label)),
                                (
                                    "vertex".to_string(),
                                    JsonValue::Int(BigInt::from_u64(ls.vertex as u64)),
                                ),
                                (
                                    "incoming_axis".to_string(),
                                    JsonValue::Int(BigInt::from_u64(ls.incoming_axis as u64)),
                                ),
                                (
                                    "shell".to_string(),
                                    JsonValue::Int(BigInt::from_u64(ls.shell as u64)),
                                ),
                                (
                                    "left_count".to_string(),
                                    JsonValue::Int(BigInt::from_parts(1, ls.count.clone())),
                                ),
                                (
                                    "right_count".to_string(),
                                    JsonValue::Int(BigInt::from_parts(1, rs.count.clone())),
                                ),
                                ("left_mass".to_string(), JsonValue::Str(ls.mass_str.clone())),
                                ("right_mass".to_string(), JsonValue::Str(rs.mass_str.clone())),
                                (
                                    "shells_identical".to_string(),
                                    JsonValue::Bool(shells_identical),
                                ),
                            ],
                        ));
                    }
                }
            }
        }

        if l_tot != r_tot {
            return Ok(fail_report(
                l_sha,
                full_states_compared,
                c_idx,
                vec![
                    ("case".to_string(), JsonValue::Str(l_name.to_string())),
                    ("scope".to_string(), JsonValue::Str("total_paths".to_string())),
                    ("label".to_string(), JsonValue::Str("total_paths".to_string())),
                    ("left".to_string(), JsonValue::Int(BigInt::from_parts(1, l_tot))),
                    ("right".to_string(), JsonValue::Int(BigInt::from_parts(1, r_tot))),
                ],
            ));
        }

        if l_bins.len() != r_bins.len() {
            return Ok(fail_report(
                l_sha,
                full_states_compared,
                c_idx,
                vec![
                    ("case".to_string(), JsonValue::Str(l_name.to_string())),
                    ("scope".to_string(), JsonValue::Str("bins_len".to_string())),
                    ("label".to_string(), JsonValue::Str("bins".to_string())),
                    (
                        "left".to_string(),
                        JsonValue::Int(BigInt::from_u64(l_bins.len() as u64)),
                    ),
                    (
                        "right".to_string(),
                        JsonValue::Int(BigInt::from_u64(r_bins.len() as u64)),
                    ),
                ],
            ));
        }

        for (b_idx, (lb, rb)) in l_bins.iter().zip(r_bins.iter()).enumerate() {
            if lb.label != rb.label || lb.count != rb.count || lb.mass != rb.mass || lb.mass_str != rb.mass_str {
                return Ok(fail_report(
                    l_sha,
                    full_states_compared,
                    c_idx,
                    vec![
                        ("case".to_string(), JsonValue::Str(l_name.to_string())),
                        ("scope".to_string(), JsonValue::Str("bin".to_string())),
                        (
                            "bin_index".to_string(),
                            JsonValue::Int(BigInt::from_u64(b_idx as u64)),
                        ),
                        ("left_label".to_string(), JsonValue::Int(lb.label.clone())),
                        ("right_label".to_string(), JsonValue::Int(rb.label.clone())),
                        (
                            "left_count".to_string(),
                            JsonValue::Int(BigInt::from_parts(1, lb.count.clone())),
                        ),
                        (
                            "right_count".to_string(),
                            JsonValue::Int(BigInt::from_parts(1, rb.count.clone())),
                        ),
                        ("left_mass".to_string(), JsonValue::Str(lb.mass_str.clone())),
                        ("right_mass".to_string(), JsonValue::Str(rb.mass_str.clone())),
                    ],
                ));
            }
        }

        if !is_q4 {
            for stat_field in ["mean", "variance"] {
                let ls = lc
                    .obj_req(&l_path, stat_field)?
                    .as_str(&format!("{l_path}.{stat_field}"))?;
                let rs = rc
                    .obj_req(&r_path, stat_field)?
                    .as_str(&format!("{r_path}.{stat_field}"))?;
                let lv = BigRational::parse_canonical_strict(ls)
                    .map_err(|e| format!("{l_path}.{stat_field}: {e}"))?;
                let rv = BigRational::parse_canonical_strict(rs)
                    .map_err(|e| format!("{r_path}.{stat_field}: {e}"))?;
                if lv != rv || ls != rs {
                    return Ok(fail_report(
                        l_sha,
                        full_states_compared,
                        c_idx,
                        vec![
                            ("case".to_string(), JsonValue::Str(l_name.to_string())),
                            ("scope".to_string(), JsonValue::Str(stat_field.to_string())),
                            ("label".to_string(), JsonValue::Str(stat_field.to_string())),
                            ("left".to_string(), JsonValue::Str(ls.to_string())),
                            ("right".to_string(), JsonValue::Str(rs.to_string())),
                        ],
                    ));
                }
            }
        }
    }

    let l_tv = left
        .obj_req("left.$", "q4_memory_adjacent_step_tv")?
        .as_array("left.$.q4_memory_adjacent_step_tv")?;
    let r_tv = right
        .obj_req("right.$", "q4_memory_adjacent_step_tv")?
        .as_array("right.$.q4_memory_adjacent_step_tv")?;
    if l_tv.len() != r_tv.len() {
        return Ok(fail_report(
            l_sha,
            full_states_compared,
            l_cases.len(),
            vec![
                (
                    "scope".to_string(),
                    JsonValue::Str("q4_memory_adjacent_step_tv_len".to_string()),
                ),
                (
                    "label".to_string(),
                    JsonValue::Str("$.q4_memory_adjacent_step_tv".to_string()),
                ),
                (
                    "left".to_string(),
                    JsonValue::Int(BigInt::from_u64(l_tv.len() as u64)),
                ),
                (
                    "right".to_string(),
                    JsonValue::Int(BigInt::from_u64(r_tv.len() as u64)),
                ),
            ],
        ));
    }
    for (idx, (lt, rt)) in l_tv.iter().zip(r_tv.iter()).enumerate() {
        let lstep = lt
            .obj_req("left.tv", "step")?
            .as_i64("left.tv.step")?;
        let rstep = rt
            .obj_req("right.tv", "step")?
            .as_i64("right.tv.step")?;
        let lval_s = lt.obj_req("left.tv", "value")?.as_str("left.tv.value")?;
        let rval_s = rt.obj_req("right.tv", "value")?.as_str("right.tv.value")?;
        let lval = BigRational::parse_canonical_strict(lval_s)?;
        let rval = BigRational::parse_canonical_strict(rval_s)?;
        if lstep != rstep || lval != rval || lval_s != rval_s {
            return Ok(fail_report(
                l_sha,
                full_states_compared,
                l_cases.len(),
                vec![
                    (
                        "scope".to_string(),
                        JsonValue::Str("q4_memory_adjacent_step_tv".to_string()),
                    ),
                    (
                        "label".to_string(),
                        JsonValue::Str(format!("$.q4_memory_adjacent_step_tv[{idx}]")),
                    ),
                    ("left_step".to_string(), JsonValue::Int(BigInt::from_i64(lstep))),
                    ("right_step".to_string(), JsonValue::Int(BigInt::from_i64(rstep))),
                    ("left_value".to_string(), JsonValue::Str(lval_s.to_string())),
                    ("right_value".to_string(), JsonValue::Str(rval_s.to_string())),
                ],
            ));
        }
    }

    Ok((
        true,
        JsonValue::Object(vec![
            ("status".to_string(), JsonValue::Str("PASS".to_string())),
            ("setup_sha256".to_string(), JsonValue::Str(l_sha.to_string())),
            (
                "full_states_compared".to_string(),
                JsonValue::Bool(full_states_compared),
            ),
            (
                "cases_compared".to_string(),
                JsonValue::Int(BigInt::from_u64(l_cases.len() as u64)),
            ),
            ("first_difference".to_string(), JsonValue::Null),
        ]),
    ))
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::Instant;

    fn brute_force_q4(origin: usize, axes: &[usize], steps: usize, exclude_rev: bool) -> ([u64; 64], u64) {
        let mut frontier: Vec<(usize, Option<usize>)> = vec![(origin, None)];
        for _ in 0..steps {
            let mut next_f = Vec::new();
            for (v, prev) in frontier {
                for ax in admissible_axes(axes, prev, exclude_rev) {
                    next_f.push((v ^ (1 << ax), Some(ax)));
                }
            }
            frontier = next_f;
        }
        let tot = frontier.len() as u64;
        let mut counts = [0_u64; 64];
        for (v, ax_opt) in frontier {
            counts[4 * v + ax_opt.unwrap()] += 1;
        }
        (counts, tot)
    }

    #[test]
    fn dp64_matches_bruteforce_bit_for_bit() {
        let axes = [0_usize, 1, 2, 3];
        let shells = [0_usize, 1, 2, 3, 4];
        for origin in [0_usize, 5, 15] {
            for steps in 1..=7 {
                for exclude_rev in [true, false] {
                    let (bf_counts, bf_tot) = brute_force_q4(origin, &axes, steps, exclude_rev);
                    let dp = enumerate_q4_paths(origin, &axes, steps, &shells, exclude_rev).unwrap();
                    assert_eq!(dp.total_paths, BigUint::from_u64(bf_tot));
                    for idx in 0..64 {
                        assert_eq!(dp.full_counts[idx], BigUint::from_u64(bf_counts[idx]));
                        let exp_mass = BigRational::from_u64_ratio(bf_counts[idx], bf_tot).unwrap();
                        assert_eq!(dp.full_masses[idx], exp_mass);
                    }
                }
            }
        }
    }

    #[test]
    fn dp64_window_0_42_under_100ms_and_sums_to_one() {
        let axes = [0_usize, 1, 2, 3];
        let shells = [0_usize, 1, 2, 3, 4];
        let start = Instant::now();
        let dp = enumerate_q4_paths(0, &axes, 42, &shells, true).unwrap();
        let elapsed = start.elapsed();
        assert!(
            elapsed.as_millis() < 100,
            "64-state Q4 DP for window [0, 42] took {} ms (>= 100 ms)",
            elapsed.as_millis()
        );
        let mut sum_full = BigRational::zero();
        for m in &dp.full_masses {
            sum_full = sum_full.add_ref(m);
        }
        assert_eq!(sum_full, BigRational::one());
        let mut sum_shells = BigRational::zero();
        for m in &dp.shell_masses {
            sum_shells = sum_shells.add_ref(m);
        }
        assert_eq!(sum_shells, BigRational::one());
        // 4 * 3^41 = 145891985508683145612
        let mut exp_paths = BigUint::from_u64(4);
        for _ in 0..41 {
            exp_paths = exp_paths.mul_u32(3);
        }
        assert_eq!(dp.total_paths, exp_paths);
    }
}
