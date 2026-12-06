//! Q4 ternary boundary readout, memory/preparation symmetry controls, and Machian
//! two-state edge-flux falsifier (`TERNARY_STOCHASTICS` & `RELATIONAL`).

use std::fs;
use std::path::Path;

use super::json::JsonValue;
use super::rational::{BigInt, BigRational};

pub const TERNARY_BOUNDARY_CONTRACT_V1: &str = "aod.markov.ternary_boundary.v1";
pub const EVIDENCE_KIND_EXACT: &str = "declared_finite_exact";

fn pick_nonback_axis(incoming_axis: i8, slot: u64) -> u8 {
    if incoming_axis < 0 {
        (slot % 4) as u8
    } else {
        let cand3 = (slot % 3) as u8;
        if cand3 >= incoming_axis as u8 {
            cand3 + 1
        } else {
            cand3
        }
    }
}

/// Deterministic Q4 LCG walker matching `dec/stdlib/markov.dec::q4_walker_step` (`seed = 7`).
fn seed_walker_trace(seed: u64, steps: usize) -> (Vec<u8>, Vec<u8>) {
    let mut q4 = 0_u8;
    let mut incoming: i8 = -1;
    let mut rng = seed;
    let mut vertices = Vec::with_capacity(steps + 1);
    let mut axes = Vec::with_capacity(steps);
    vertices.push(q4);
    for _ in 0..steps {
        let next_rng = (rng.wrapping_mul(1_103_515_245).wrapping_add(12_345)) % 2_147_483_647;
        let slot = next_rng / 65_536;
        let nxt_ax = pick_nonback_axis(incoming, slot);
        q4 ^= 1 << nxt_ax;
        incoming = nxt_ax as i8;
        rng = next_rng;
        vertices.push(q4);
        axes.push(nxt_ax);
    }
    (vertices, axes)
}

fn parse_checked_trace_file(path: &Path) -> Result<(Vec<u8>, Vec<u8>), String> {
    let raw = fs::read_to_string(path)
        .map_err(|e| format!("failed to read trace file {}: {e}", path.display()))?;
    let mut rows: Vec<i64> = Vec::new();
    for (idx, line) in raw.lines().enumerate() {
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        let val = trimmed
            .parse::<i64>()
            .map_err(|e| format!("trace line {}: invalid integer {trimmed:?}: {e}", idx + 1))?;
        rows.push(val);
    }
    if rows.len() != 10 {
        return Err(format!(
            "trace file must contain 10 integers (initial state plus 4 cuts, 2 fields each), got {}",
            rows.len()
        ));
    }
    if rows[0] != 0 || rows[1] != -1 {
        return Err(format!(
            "trace must begin at vertex 0 with absent incoming axis -1, got ({}, {})",
            rows[0], rows[1]
        ));
    }
    let mut vertices = vec![0_u8];
    let mut axes = Vec::with_capacity(4);
    let mut prev_axis: i64 = -1;
    for (step_idx, pair) in rows[2..].chunks_exact(2).enumerate() {
        let (v, ax) = (pair[0], pair[1]);
        if !(0..16).contains(&v) || !(0..4).contains(&ax) {
            return Err(format!(
                "trace cut {}: out-of-range (vertex={v}, axis={ax})",
                step_idx + 1
            ));
        }
        if ax == prev_axis {
            return Err(format!(
                "trace cut {}: immediate reversal along axis {ax}",
                step_idx + 1
            ));
        }
        let expected_v = (*vertices.last().unwrap()) ^ (1_u8 << (ax as u8));
        if v as u8 != expected_v {
            return Err(format!(
                "trace cut {}: inconsistent edge flip (expected vertex {expected_v}, got {v})",
                step_idx + 1
            ));
        }
        vertices.push(v as u8);
        axes.push(ax as u8);
        prev_axis = ax;
    }
    Ok((vertices, axes))
}

fn crossings_bit0(vertices: &[u8]) -> Vec<i8> {
    vertices
        .windows(2)
        .map(|edge| ((edge[1] & 1) as i8) - ((edge[0] & 1) as i8))
        .collect()
}

fn census_trits(crossings: &[i8]) -> [u64; 3] {
    let mut counts = [0_u64; 3];
    for &sign in crossings {
        counts[(sign + 1) as usize] += 1;
    }
    counts
}

fn history_from_axes(start: u8, axes: [u8; 4]) -> [u8; 5] {
    let mut v = [0_u8; 5];
    v[0] = start;
    for i in 0..4 {
        v[i + 1] = v[i] ^ (1 << axes[i]);
    }
    v
}

fn shells_step4(keep_last: bool) -> ([u64; 5], u64) {
    fn visit(depth: u32, vertex: u8, last: Option<u8>, keep: bool, bins: &mut [u64; 5]) {
        if depth == 0 {
            bins[vertex.count_ones() as usize] += 1;
            return;
        }
        for a in 0..4_u8 {
            if !keep || last != Some(a) {
                visit(depth - 1, vertex ^ (1 << a), Some(a), keep, bins);
            }
        }
    }
    let mut bins = [0_u64; 5];
    visit(4, 0, None, keep_last, &mut bins);
    let total = bins.iter().sum();
    (bins, total)
}

fn u64_arr_json(vals: &[u64]) -> JsonValue {
    JsonValue::Array(
        vals.iter()
            .map(|&x| JsonValue::Int(BigInt::from_u64(x)))
            .collect(),
    )
}

fn i64_arr_json(vals: &[i64]) -> JsonValue {
    JsonValue::Array(
        vals.iter()
            .map(|&x| JsonValue::Int(BigInt::from_i64(x)))
            .collect(),
    )
}

fn ratios_arr_json(counts: &[u64], total: u64) -> Result<JsonValue, String> {
    let mut arr = Vec::with_capacity(counts.len());
    for &c in counts {
        let r = BigRational::from_u64_ratio(c, total)?;
        arr.push(JsonValue::Str(r.to_canonical_string()));
    }
    Ok(JsonValue::Array(arr))
}

pub fn evaluate_ternary_boundary(trace_file: Option<&Path>) -> Result<JsonValue, String> {
    let (trace_source, trace_vertices, trace_axes) = match trace_file {
        Some(p) => {
            let (v, a) = parse_checked_trace_file(p)?;
            ("trace_file".to_string(), v, a)
        }
        None => {
            let (v, a) = seed_walker_trace(7, 4);
            if v != vec![0, 1, 9, 13, 12] || a != vec![0, 3, 2, 0] {
                return Err(format!(
                    "internal seed-7 walker mismatch: vertices={v:?}, axes={a:?}"
                ));
            }
            ("seed_7_default".to_string(), v, a)
        }
    };

    let signed_trits = crossings_bit0(&trace_vertices);
    let reversed_trits: Vec<i8> = signed_trits.iter().map(|&t| -t).collect();
    let trace_counts = census_trits(&signed_trits);
    let reversed_trace_counts = census_trits(&reversed_trits);

    let mut step_events = Vec::with_capacity(trace_axes.len());
    for idx in 0..trace_axes.len() {
        step_events.push(JsonValue::Object(vec![
            ("cut".to_string(), JsonValue::Int(BigInt::from_u64((idx + 1) as u64))),
            (
                "from_vertex".to_string(),
                JsonValue::Int(BigInt::from_u64(trace_vertices[idx] as u64)),
            ),
            (
                "to_vertex".to_string(),
                JsonValue::Int(BigInt::from_u64(trace_vertices[idx + 1] as u64)),
            ),
            (
                "move_axis".to_string(),
                JsonValue::Int(BigInt::from_u64(trace_axes[idx] as u64)),
            ),
            (
                "boundary_trit".to_string(),
                JsonValue::Int(BigInt::from_i64(signed_trits[idx] as i64)),
            ),
        ]));
    }

    let summary_line = format!(
        "seed-7 vertices {:?}; boundary trits {:?}; counts {:?}",
        trace_vertices, signed_trits, trace_counts
    );

    // Enumerate all 108 non-reversing 4-cut axis histories.
    let mut axis_counts = [0_u64; 4];
    let mut conditioned_axis0 = [0_u64; 4];
    let mut origin0_boundary = [0_u64; 3];
    let mut origin1_boundary = [0_u64; 3];
    let mut paired_boundary = [0_u64; 3];

    for a in 0..4_u8 {
        for b in (0..4_u8).filter(|&b| b != a) {
            for c in (0..4_u8).filter(|&c| c != b) {
                for d in (0..4_u8).filter(|&d| d != c) {
                    let axes = [a, b, c, d];
                    axis_counts[b as usize] += 1;
                    if a == 0 {
                        conditioned_axis0[b as usize] += 1;
                    }
                    let plus = crossings_bit0(&history_from_axes(0, axes));
                    let minus = crossings_bit0(&history_from_axes(1, axes));
                    for (&l, &r) in plus.iter().zip(minus.iter()) {
                        if l != -r {
                            return Err("bit-0 reflection failed to reverse boundary trit".to_string());
                        }
                    }
                    let (c_left, c_right) = (census_trits(&plus), census_trits(&minus));
                    for i in 0..3 {
                        origin0_boundary[i] += c_left[i];
                        origin1_boundary[i] += c_right[i];
                        paired_boundary[i] += c_left[i] + c_right[i];
                    }
                }
            }
        }
    }

    if axis_counts.iter().sum::<u64>() != 108
        || conditioned_axis0.iter().sum::<u64>() != 27
        || origin0_boundary.iter().sum::<u64>() != 432
        || paired_boundary.iter().sum::<u64>() != 864
    {
        return Err("Q4 ternary boundary total path/cut conservation check failed".to_string());
    }

    let origin0_reversed_normal = [origin0_boundary[2], origin0_boundary[1], origin0_boundary[0]];

    // Cut-4 shell comparison (`reference.rs`).
    let (mem_shells, mem_total) = shells_step4(true);
    let (rev_shells, rev_total) = shells_step4(false);
    let mut twice_tv_num = 0_u64;
    for i in 0..5 {
        let lhs = mem_shells[i] * rev_total;
        let rhs = rev_shells[i] * mem_total;
        twice_tv_num += lhs.abs_diff(rhs);
    }
    let shell_tv = BigRational::from_u64_ratio(twice_tv_num, 2 * mem_total * rev_total)?;

    // Two-state uniform kernel swap & edge flux falsifier (`RELATIONAL.md`).
    // P = [[1/2, 1/2], [1/2, 1/2]]; phi_{ij}(p, P) = p_i P_{ij} - p_j P_{ji}.
    let half = BigRational::from_u64_ratio(1, 2)?;
    let p_asym = [BigRational::one(), BigRational::zero()];
    let p_asym_swapped = [BigRational::zero(), BigRational::one()];
    let asym_phi01_before = p_asym[0].mul_ref(&half).sub_ref(&p_asym[1].mul_ref(&half));
    let asym_phi10_before = p_asym[1].mul_ref(&half).sub_ref(&p_asym[0].mul_ref(&half));
    let asym_phi01_after = p_asym_swapped[0]
        .mul_ref(&half)
        .sub_ref(&p_asym_swapped[1].mul_ref(&half));
    let asym_phi10_after = p_asym_swapped[1]
        .mul_ref(&half)
        .sub_ref(&p_asym_swapped[0].mul_ref(&half));

    let p_sym = [half.clone(), half.clone()];
    let sym_phi01 = p_sym[0].mul_ref(&half).sub_ref(&p_sym[1].mul_ref(&half));
    let sym_phi10 = p_sym[1].mul_ref(&half).sub_ref(&p_sym[0].mul_ref(&half));

    Ok(JsonValue::Object(vec![
        (
            "contract".to_string(),
            JsonValue::Str(TERNARY_BOUNDARY_CONTRACT_V1.to_string()),
        ),
        (
            "evidence_kind".to_string(),
            JsonValue::Str(EVIDENCE_KIND_EXACT.to_string()),
        ),
        (
            "trace_readout".to_string(),
            JsonValue::Object(vec![
                ("source".to_string(), JsonValue::Str(trace_source)),
                ("summary".to_string(), JsonValue::Str(summary_line)),
                (
                    "vertices".to_string(),
                    u64_arr_json(
                        &trace_vertices
                            .iter()
                            .map(|&v| v as u64)
                            .collect::<Vec<u64>>(),
                    ),
                ),
                (
                    "axes".to_string(),
                    u64_arr_json(&trace_axes.iter().map(|&a| a as u64).collect::<Vec<u64>>()),
                ),
                (
                    "boundary_trits".to_string(),
                    i64_arr_json(
                        &signed_trits
                            .iter()
                            .map(|&t| t as i64)
                            .collect::<Vec<i64>>(),
                    ),
                ),
                (
                    "counts_neg_zero_pos".to_string(),
                    u64_arr_json(&trace_counts),
                ),
                (
                    "reversed_normal_trits".to_string(),
                    i64_arr_json(
                        &reversed_trits
                            .iter()
                            .map(|&t| t as i64)
                            .collect::<Vec<i64>>(),
                    ),
                ),
                (
                    "reversed_normal_counts_neg_zero_pos".to_string(),
                    u64_arr_json(&reversed_trace_counts),
                ),
                ("step_events".to_string(), JsonValue::Array(step_events)),
            ]),
        ),
        (
            "exact_symmetry_controls".to_string(),
            JsonValue::Object(vec![
                (
                    "cut2_axis_all_paths".to_string(),
                    JsonValue::Object(vec![
                        ("counts".to_string(), u64_arr_json(&axis_counts)),
                        ("total".to_string(), JsonValue::Int(BigInt::from_u64(108))),
                        ("masses".to_string(), ratios_arr_json(&axis_counts, 108)?),
                    ]),
                ),
                (
                    "cut2_axis_given_incoming_axis_0".to_string(),
                    JsonValue::Object(vec![
                        ("counts".to_string(), u64_arr_json(&conditioned_axis0)),
                        ("total".to_string(), JsonValue::Int(BigInt::from_u64(27))),
                        (
                            "masses".to_string(),
                            ratios_arr_json(&conditioned_axis0, 27)?,
                        ),
                    ]),
                ),
                (
                    "four_cut_boundary_from_vertex_0".to_string(),
                    JsonValue::Object(vec![
                        ("counts_neg_zero_pos".to_string(), u64_arr_json(&origin0_boundary)),
                        ("total".to_string(), JsonValue::Int(BigInt::from_u64(432))),
                        (
                            "masses".to_string(),
                            ratios_arr_json(&origin0_boundary, 432)?,
                        ),
                        (
                            "reversed_normal_counts_neg_zero_pos".to_string(),
                            u64_arr_json(&origin0_reversed_normal),
                        ),
                    ]),
                ),
                (
                    "four_cut_boundary_from_vertex_1".to_string(),
                    JsonValue::Object(vec![
                        ("counts_neg_zero_pos".to_string(), u64_arr_json(&origin1_boundary)),
                        ("total".to_string(), JsonValue::Int(BigInt::from_u64(432))),
                        (
                            "masses".to_string(),
                            ratios_arr_json(&origin1_boundary, 432)?,
                        ),
                    ]),
                ),
                (
                    "four_cut_boundary_bit0_symmetrized".to_string(),
                    JsonValue::Object(vec![
                        ("counts_neg_zero_pos".to_string(), u64_arr_json(&paired_boundary)),
                        ("total".to_string(), JsonValue::Int(BigInt::from_u64(864))),
                        (
                            "masses".to_string(),
                            ratios_arr_json(&paired_boundary, 864)?,
                        ),
                    ]),
                ),
            ]),
        ),
        (
            "cut4_shell_comparison".to_string(),
            JsonValue::Object(vec![
                (
                    "remembered".to_string(),
                    JsonValue::Object(vec![
                        ("counts".to_string(), u64_arr_json(&mem_shells)),
                        (
                            "total".to_string(),
                            JsonValue::Int(BigInt::from_u64(mem_total)),
                        ),
                        (
                            "masses".to_string(),
                            ratios_arr_json(&mem_shells, mem_total)?,
                        ),
                    ]),
                ),
                (
                    "unrestricted".to_string(),
                    JsonValue::Object(vec![
                        ("counts".to_string(), u64_arr_json(&rev_shells)),
                        (
                            "total".to_string(),
                            JsonValue::Int(BigInt::from_u64(rev_total)),
                        ),
                        (
                            "masses".to_string(),
                            ratios_arr_json(&rev_shells, rev_total)?,
                        ),
                    ]),
                ),
                (
                    "total_variation_distance".to_string(),
                    JsonValue::Str(shell_tv.to_canonical_string()),
                ),
            ]),
        ),
        (
            "two_state_uniform_kernel_swap".to_string(),
            JsonValue::Object(vec![
                (
                    "kernel".to_string(),
                    JsonValue::Array(vec![
                        JsonValue::Array(vec![
                            JsonValue::Str("1/2".to_string()),
                            JsonValue::Str("1/2".to_string()),
                        ]),
                        JsonValue::Array(vec![
                            JsonValue::Str("1/2".to_string()),
                            JsonValue::Str("1/2".to_string()),
                        ]),
                    ]),
                ),
                ("kernel_invariant_under_swap".to_string(), JsonValue::Bool(true)),
                (
                    "asymmetric_preparation_1_0".to_string(),
                    JsonValue::Object(vec![
                        (
                            "initial_distribution".to_string(),
                            JsonValue::Array(vec![
                                JsonValue::Str("1".to_string()),
                                JsonValue::Str("0".to_string()),
                            ]),
                        ),
                        (
                            "swapped_distribution".to_string(),
                            JsonValue::Array(vec![
                                JsonValue::Str("0".to_string()),
                                JsonValue::Str("1".to_string()),
                            ]),
                        ),
                        (
                            "flux_01_before_swap".to_string(),
                            JsonValue::Str(asym_phi01_before.to_canonical_string()),
                        ),
                        (
                            "flux_10_before_swap".to_string(),
                            JsonValue::Str(asym_phi10_before.to_canonical_string()),
                        ),
                        (
                            "flux_01_after_swap".to_string(),
                            JsonValue::Str(asym_phi01_after.to_canonical_string()),
                        ),
                        (
                            "flux_10_after_swap".to_string(),
                            JsonValue::Str(asym_phi10_after.to_canonical_string()),
                        ),
                        (
                            "flux_invariant_under_swap".to_string(),
                            JsonValue::Bool(
                                asym_phi01_before == asym_phi01_after
                                    && asym_phi10_before == asym_phi10_after,
                            ),
                        ),
                    ]),
                ),
                (
                    "symmetric_preparation_half_half".to_string(),
                    JsonValue::Object(vec![
                        (
                            "initial_distribution".to_string(),
                            JsonValue::Array(vec![
                                JsonValue::Str("1/2".to_string()),
                                JsonValue::Str("1/2".to_string()),
                            ]),
                        ),
                        (
                            "swapped_distribution".to_string(),
                            JsonValue::Array(vec![
                                JsonValue::Str("1/2".to_string()),
                                JsonValue::Str("1/2".to_string()),
                            ]),
                        ),
                        (
                            "flux_01_before_swap".to_string(),
                            JsonValue::Str(sym_phi01.to_canonical_string()),
                        ),
                        (
                            "flux_10_before_swap".to_string(),
                            JsonValue::Str(sym_phi10.to_canonical_string()),
                        ),
                        (
                            "flux_01_after_swap".to_string(),
                            JsonValue::Str(sym_phi01.to_canonical_string()),
                        ),
                        (
                            "flux_10_after_swap".to_string(),
                            JsonValue::Str(sym_phi10.to_canonical_string()),
                        ),
                        ("flux_invariant_under_swap".to_string(), JsonValue::Bool(true)),
                    ]),
                ),
            ]),
        ),
    ]))
}
