//! Uniform Manual 1 D.E.C. & boundary-stack evaluators (`RC-033`..`RC-044`).
//!
//! Pure `std`-only, zero-`unsafe` exact `BigInt` / `BigRat` implementations
//! matching `manual/engine/sectors/manual_dec_examples.py`.

use std::collections::{BTreeMap, BTreeSet};

use crate::bigint::BigInt;
use crate::bigrat::BigRat;
use crate::json::JsonValue;
use crate::numeric::{
    format_fixed, parse_canonical_rational_pair, parse_exact_int_str, parse_printed_rational,
};
use crate::ops::require_json_int;
use crate::sadar_sim::run_q4_mu_impedance_rotor;
use crate::ternary::{ChiralPair4, TritRatio, TritWord, TRIT_ALPHA, TRIT_DWELL, TRIT_HINGE};
use crate::CoreError;

const POPCOUNT_4BIT: [i64; 16] = [0, 1, 1, 2, 1, 2, 2, 3, 1, 2, 2, 3, 2, 3, 3, 4];

/// Upper bound on 4D tesseract refinement level `n` in `RC-035` to prevent `i64` overflow and `O(n^4)` DoS.
pub const RC035_MAX_TESSERACT_N: i64 = 64;

fn checked_add_i64(a: i64, b: i64, ctx: &str) -> Result<i64, CoreError> {
    a.checked_add(b)
        .ok_or_else(|| CoreError::ValueError(format!("i64 addition overflow in {}", ctx)))
}

fn checked_sub_i64(a: i64, b: i64, ctx: &str) -> Result<i64, CoreError> {
    a.checked_sub(b)
        .ok_or_else(|| CoreError::ValueError(format!("i64 subtraction overflow in {}", ctx)))
}

fn checked_mul_i64(a: i64, b: i64, ctx: &str) -> Result<i64, CoreError> {
    a.checked_mul(b)
        .ok_or_else(|| CoreError::ValueError(format!("i64 multiplication overflow in {}", ctx)))
}

fn checked_abs_i64(a: i64, ctx: &str) -> Result<i64, CoreError> {
    a.checked_abs()
        .ok_or_else(|| CoreError::ValueError(format!("i64 abs overflow in {}", ctx)))
}

fn pair_json(q: &BigRat) -> JsonValue {
    let [n, d] = q.canonical_pair();
    JsonValue::Array(vec![JsonValue::Str(n), JsonValue::Str(d)])
}

fn trit_pair_json(q: &TritRatio) -> JsonValue {
    let [n, d] = q.canonical_pair();
    JsonValue::Array(vec![JsonValue::Str(n), JsonValue::Str(d)])
}

fn tw_i64(v: i64) -> TritWord {
    TritWord::from_bigint(&BigInt::from_i64(v))
}

fn int_json(v: i64) -> JsonValue {
    JsonValue::Int(BigInt::from_i64(v))
}

fn str_json(s: &str) -> JsonValue {
    JsonValue::Str(s.to_string())
}

fn bits4(v: usize) -> String {
    format!(
        "{}{}{}{}",
        (v >> 3) & 1,
        (v >> 2) & 1,
        (v >> 1) & 1,
        v & 1
    )
}

fn get_field<'a>(
    obj: &'a BTreeMap<String, JsonValue>,
    key: &str,
) -> Result<&'a JsonValue, CoreError> {
    obj.get(key)
        .ok_or_else(|| CoreError::ValueError(format!("missing required input field {:?}", key)))
}

fn require_i64(obj: &BTreeMap<String, JsonValue>, key: &str) -> Result<i64, CoreError> {
    let bi = require_json_int(get_field(obj, key)?, key)?;
    bi.to_i64()
        .ok_or_else(|| CoreError::ValueError(format!("{} exceeds i64 bounds", key)))
}

fn require_str<'a>(obj: &'a BTreeMap<String, JsonValue>, key: &str) -> Result<&'a str, CoreError> {
    match get_field(obj, key)? {
        JsonValue::Str(s) => Ok(s.as_str()),
        other => Err(CoreError::TypeError(format!(
            "{} must be a string, got {}",
            key,
            other.type_name()
        ))),
    }
}

fn require_array<'a>(
    obj: &'a BTreeMap<String, JsonValue>,
    key: &str,
) -> Result<&'a [JsonValue], CoreError> {
    match get_field(obj, key)? {
        JsonValue::Array(v) => Ok(v.as_slice()),
        other => Err(CoreError::TypeError(format!(
            "{} must be a JSON array, got {}",
            key,
            other.type_name()
        ))),
    }
}

fn require_obj<'a>(
    val: &'a JsonValue,
    name: &str,
) -> Result<&'a BTreeMap<String, JsonValue>, CoreError> {
    match val {
        JsonValue::Object(m) => Ok(m),
        other => Err(CoreError::TypeError(format!(
            "{} must be a JSON object, got {}",
            name,
            other.type_name()
        ))),
    }
}

fn parse_i64_elem(val: &JsonValue, name: &str) -> Result<i64, CoreError> {
    let bi = require_json_int(val, name)?;
    bi.to_i64()
        .ok_or_else(|| CoreError::ValueError(format!("{} exceeds i64 bounds", name)))
}

fn parse_rat_pair_field(
    obj: &BTreeMap<String, JsonValue>,
    key: &str,
) -> Result<BigRat, CoreError> {
    let arr = require_array(obj, key)?;
    if arr.len() != 2 {
        return Err(CoreError::ValueError(format!(
            "{} must be a 2-element rational pair",
            key
        )));
    }
    let n_s = match &arr[0] {
        JsonValue::Str(s) => s.as_str(),
        other => {
            return Err(CoreError::TypeError(format!(
                "{}[0] must be str, got {}",
                key,
                other.type_name()
            )))
        }
    };
    let d_s = match &arr[1] {
        JsonValue::Str(s) => s.as_str(),
        other => {
            return Err(CoreError::TypeError(format!(
                "{}[1] must be str, got {}",
                key,
                other.type_name()
            )))
        }
    };
    parse_canonical_rational_pair(n_s, d_s)
}

fn isqrt_floor(n: i64) -> Result<i64, CoreError> {
    if n < 0 {
        return Err(CoreError::ValueError(format!(
            "negative integer in isqrt_floor: {}",
            n
        )));
    }
    if n < 2 {
        return Ok(n);
    }
    let mut lo: i64 = 1;
    let mut hi: i64 = n;
    while lo <= hi {
        let mid = lo + (hi - lo) / 2;
        let sq = mid.saturating_mul(mid);
        if sq == n {
            return Ok(mid);
        }
        if sq < n {
            lo = mid + 1;
        } else {
            hi = mid - 1;
        }
    }
    Ok(hi)
}

fn isqrt_ceil(n: i64) -> Result<i64, CoreError> {
    let fl = isqrt_floor(n)?;
    if checked_mul_i64(fl, fl, "isqrt_ceil fl*fl")? == n {
        Ok(fl)
    } else {
        checked_add_i64(fl, 1, "isqrt_ceil fl+1")
    }
}

/// Arbitrary-precision exact integer square-root floor `floor(sqrt(n))` for `n >= 0`.
pub fn isqrt_floor_bigint(n: &BigInt) -> Result<BigInt, CoreError> {
    if n.is_negative() {
        return Err(CoreError::ValueError(format!(
            "negative integer in isqrt_floor_bigint: {}",
            n
        )));
    }
    if n.is_zero() || n.is_one() {
        return Ok(n.clone());
    }
    let shift = (n.bit_len() + 1) / 2;
    let mut x = BigInt::one().shl_usize(shift);
    let two = BigInt::from_u32(2);
    loop {
        let (q, _) = n.div_rem_trunc(&x)?;
        let (next, _) = (&x + &q).div_rem_trunc(&two)?;
        if next >= x {
            break;
        }
        x = next;
    }
    let sq = &x * &x;
    let next_x = &x + &BigInt::one();
    let next_sq = &next_x * &next_x;
    if sq > *n || next_sq <= *n {
        return Err(CoreError::ValueError(
            "internal isqrt_floor_bigint invariant violated".to_string(),
        ));
    }
    Ok(x)
}

/// Arbitrary-precision exact integer square-root ceiling `ceil(sqrt(n))` for `n >= 0`.
pub fn isqrt_ceil_bigint(n: &BigInt) -> Result<BigInt, CoreError> {
    let fl = isqrt_floor_bigint(n)?;
    if &fl * &fl == *n {
        Ok(fl)
    } else {
        Ok(&fl + &BigInt::one())
    }
}

fn arctan_unit_enclosure(inv_x: i64, terms: usize) -> Result<(BigRat, BigRat), CoreError> {
    if inv_x < 2 || terms < 1 {
        return Err(CoreError::ValueError(
            "invalid arctan enclosure parameters".to_string(),
        ));
    }
    let mut acc = BigRat::zero();
    let x_bi = BigInt::from_i64(inv_x);
    let x_sq = &x_bi * &x_bi;
    let mut p = x_bi;
    for k in 0..terms {
        let coeff = BigInt::from_usize(2 * k + 1);
        let den = &coeff * &p;
        let term = BigRat::new(BigInt::one(), den)?;
        if k % 2 == 0 {
            acc = &acc + &term;
        } else {
            acc = &acc - &term;
        }
        p = &p * &x_sq;
    }
    let next_den = &BigInt::from_usize(2 * terms + 1) * &p;
    let next_term = BigRat::new(BigInt::one(), next_den)?;
    if terms % 2 == 0 {
        Ok((acc.clone(), &acc + &next_term))
    } else {
        Ok((&acc - &next_term, acc))
    }
}

fn octant_3d(x: i64, y: i64, z: i64) -> usize {
    let b0 = if x < 0 { 1usize } else { 0usize };
    let b1 = if y < 0 { 2usize } else { 0usize };
    let b2 = if z < 0 { 4usize } else { 0usize };
    b0 | b1 | b2
}

// ---------------------------------------------------------------------------
// RC-033: dec_native_closure_wave_fold
// ---------------------------------------------------------------------------

pub fn op_dec_native_closure_wave_fold(
    inputs: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, CoreError> {
    let dwell_m = require_i64(inputs, "dwell_m")?;
    if !(0..=16).contains(&dwell_m) {
        return Err(CoreError::ValueError("dwell_m out of range".to_string()));
    }
    let seps_arr = require_array(inputs, "beat_separations")?;
    if seps_arr.is_empty() {
        return Err(CoreError::ValueError(
            "beat_separations must be non-empty".to_string(),
        ));
    }
    let mut seps = Vec::with_capacity(seps_arr.len());
    for v in seps_arr {
        let s = parse_i64_elem(v, "beat_separation")?;
        if s < 2 {
            return Err(CoreError::ValueError(
                "beat separation must be >= 2".to_string(),
            ));
        }
        seps.push(s);
    }
    let sig_arr = require_array(inputs, "harmonic_signal")?;
    if sig_arr.len() != 4 {
        return Err(CoreError::ValueError(
            "harmonic_signal must have length 4".to_string(),
        ));
    }
    let mut sig = [0i64; 4];
    for (idx, v) in sig_arr.iter().enumerate() {
        sig[idx] = parse_i64_elem(v, "harmonic_signal[i]")?;
    }

    let v0: usize = 0;
    let v1: usize = v0 ^ 1;
    if POPCOUNT_4BIT[(v0 ^ v1) & 15] != 1 {
        return Err(CoreError::ValueError("non-H1 symmetric step".to_string()));
    }
    let v_end = v1 ^ 1;
    if v_end != v0 {
        return Err(CoreError::ValueError(
            "symmetric Monon failed retained-start return".to_string(),
        ));
    }

    let asym_v: [usize; 5] = [0, 1, 3, 1, 0];
    let mut asym_edges: i64 = 0;
    for i in 0..(asym_v.len() - 1) {
        if POPCOUNT_4BIT[(asym_v[i] ^ asym_v[i + 1]) & 15] != 1 {
            return Err(CoreError::ValueError("non-H1 asymmetric step".to_string()));
        }
        asym_edges += 1;
    }
    let leg_out: i64 = 1;
    let leg_back: i64 = 3;
    let equal_leg = if 2 * leg_out == asym_edges && 2 * leg_back == asym_edges {
        1
    } else {
        0
    };

    let seps_len_i64 = i64::try_from(seps.len())
        .map_err(|_| CoreError::ValueError("beat_separations length exceeds i64".to_string()))?;
    let closures = checked_add_i64(seps_len_i64, 1, "RC-033 closures")?;
    let beats = seps_len_i64;
    let mut cadence_span: i64 = 0;
    for &s in &seps {
        cadence_span = checked_add_i64(cadence_span, s, "RC-033 cadence_span")?;
    }

    let mem_hi = BigRat::from_i64_pair(3, 4)?;
    let mem_lo = BigRat::from_i64_pair(1, 4)?;
    let afc_fwd = &mem_hi - &mem_lo;
    let afc_rev = &mem_lo - &mem_hi;
    let afc_eq = BigRat::zero();

    let mut re_hat = [0i64; 4];
    let mut im_hat = [0i64; 4];
    for k in 0..4usize {
        let mut r_acc = 0i64;
        let mut i_acc = 0i64;
        for (n, &x_n) in sig.iter().enumerate() {
            match (k * n) % 4 {
                0 => r_acc = checked_add_i64(r_acc, x_n, "RC-033 z4_dft re")?,
                1 => i_acc = checked_sub_i64(i_acc, x_n, "RC-033 z4_dft im")?,
                2 => r_acc = checked_sub_i64(r_acc, x_n, "RC-033 z4_dft re")?,
                _ => i_acc = checked_add_i64(i_acc, x_n, "RC-033 z4_dft im")?,
            }
        }
        re_hat[k] = r_acc;
        im_hat[k] = i_acc;
    }

    let mut resid_l1 = BigRat::zero();
    for n in 0..4usize {
        let mut r_sum = 0i64;
        let mut i_sum = 0i64;
        for k in 0..4usize {
            let rk = re_hat[k];
            let ik = im_hat[k];
            match (k * n) % 4 {
                0 => {
                    r_sum = checked_add_i64(r_sum, rk, "RC-033 z4_idft re")?;
                    i_sum = checked_add_i64(i_sum, ik, "RC-033 z4_idft im")?;
                }
                1 => {
                    r_sum = checked_sub_i64(r_sum, ik, "RC-033 z4_idft re")?;
                    i_sum = checked_add_i64(i_sum, rk, "RC-033 z4_idft im")?;
                }
                2 => {
                    r_sum = checked_sub_i64(r_sum, rk, "RC-033 z4_idft re")?;
                    i_sum = checked_sub_i64(i_sum, ik, "RC-033 z4_idft im")?;
                }
                _ => {
                    r_sum = checked_add_i64(r_sum, ik, "RC-033 z4_idft re")?;
                    i_sum = checked_sub_i64(i_sum, rk, "RC-033 z4_idft im")?;
                }
            }
        }
        if i_sum != 0 {
            return Err(CoreError::ValueError(
                "nonzero imaginary residue in Z4 inverse DFT".to_string(),
            ));
        }
        let rec_n = BigRat::from_i64_pair(r_sum, 4)?;
        let diff = (&rec_n - &BigRat::from_i64(sig[n])).abs();
        resid_l1 = &resid_l1 + &diff;
    }

    let mut out = BTreeMap::new();
    out.insert("sym_edges".to_string(), int_json(2));
    out.insert("sym_phases".to_string(), int_json(1));
    out.insert("dwell_burned_to".to_string(), int_json(0));
    out.insert("asym_edges".to_string(), int_json(asym_edges));
    out.insert("asym_phases".to_string(), int_json(1));
    out.insert("equal_leg_factorizable".to_string(), int_json(equal_leg));
    out.insert("closures".to_string(), int_json(closures));
    out.insert("beats".to_string(), int_json(beats));
    out.insert("cadence_span".to_string(), int_json(cadence_span));
    out.insert("single_field_nF".to_string(), int_json(1));
    out.insert("disoma_nF".to_string(), int_json(2));
    out.insert("fold_inner_cycles_preserved".to_string(), int_json(1));
    out.insert("afc_flux_fwd".to_string(), pair_json(&afc_fwd));
    out.insert("afc_flux_rev".to_string(), pair_json(&afc_rev));
    out.insert("afc_flux_eq".to_string(), pair_json(&afc_eq));
    out.insert(
        "z4_dft_re".to_string(),
        JsonValue::Array(re_hat.iter().map(|&v| int_json(v)).collect()),
    );
    out.insert(
        "z4_dft_im".to_string(),
        JsonValue::Array(im_hat.iter().map(|&v| int_json(v)).collect()),
    );
    out.insert("z4_recon_residual".to_string(), pair_json(&resid_l1));
    Ok(JsonValue::Object(out))
}

// ---------------------------------------------------------------------------
// RC-034: dec_awareness_matched_operativity
// ---------------------------------------------------------------------------

pub fn op_dec_awareness_matched_operativity(
    inputs: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, CoreError> {
    let t_arr = require_array(inputs, "target_seps")?;
    let p_arr = require_array(inputs, "peer_seps")?;
    if t_arr.len() != 3 || p_arr.len() != 3 {
        return Err(CoreError::ValueError(
            "target_seps and peer_seps must have 3 elements".to_string(),
        ));
    }
    let mut t_sum = 0i64;
    for v in t_arr {
        t_sum = checked_add_i64(t_sum, parse_i64_elem(v, "target_sep")?, "RC-034 target_seps")?;
    }
    let mut p_sum = 0i64;
    for v in p_arr {
        p_sum = checked_add_i64(p_sum, parse_i64_elem(v, "peer_sep")?, "RC-034 peer_seps")?;
    }

    let phi_rec = require_i64(inputs, "recurrent_flux")?;
    let phi_ind = require_i64(inputs, "independent_flux")?;
    let gain = require_i64(inputs, "gain")?;
    let q_act = require_i64(inputs, "active_query")?;
    let ps_arr = require_array(inputs, "pressures")?;
    if ps_arr.is_empty() {
        return Err(CoreError::ValueError(
            "pressures must be non-empty".to_string(),
        ));
    }
    let mut pressures = Vec::with_capacity(ps_arr.len());
    for v in ps_arr {
        let p = parse_i64_elem(v, "pressure")?;
        if p <= 0 {
            return Err(CoreError::ValueError(
                "pressure must be positive".to_string(),
            ));
        }
        pressures.push(p);
    }

    let cut_contact = checked_add_i64(p_sum, 2, "RC-034 cut_contact")?;
    let cut_retain = checked_add_i64(cut_contact, 1, "RC-034 cut_retain")?;
    let cut_boundary = checked_add_i64(t_sum, 3, "RC-034 cut_boundary")?;
    let cut_response = checked_add_i64(cut_boundary, 1, "RC-034 cut_response")?;
    let r_e = checked_sub_i64(phi_rec, phi_ind, "RC-034 retained_rebalancing_r")?;
    let gain_r_e = checked_mul_i64(gain, r_e, "RC-034 gain*r_e")?;

    let mut families = Vec::with_capacity(pressures.len());
    for &p in &pressures {
        let j_ret = BigRat::from_i64_pair(gain_r_e, p)?;
        let j_rem = BigRat::zero();
        let diff = &j_ret - &j_rem;
        let v_ret = if j_ret.is_positive() {
            bits4(1)
        } else {
            bits4(2)
        };
        let v_rem = if j_rem.is_positive() {
            bits4(1)
        } else {
            bits4(2)
        };
        let op_w = if cut_response > cut_retain && v_ret != v_rem {
            1
        } else {
            0
        };
        let mut fm = BTreeMap::new();
        fm.insert("pressure".to_string(), int_json(p));
        fm.insert("J_retained".to_string(), pair_json(&j_ret));
        fm.insert("J_removed".to_string(), pair_json(&j_rem));
        fm.insert("delta_J".to_string(), pair_json(&diff));
        fm.insert("next_vertex_retained".to_string(), str_json(&v_ret));
        fm.insert("next_vertex_removed".to_string(), str_json(&v_rem));
        fm.insert("operativity_Op".to_string(), int_json(op_w));
        families.push(JsonValue::Object(fm));
    }

    let passive_delta = BigRat::zero();
    let q_plus_gain_r_e = checked_add_i64(q_act, gain_r_e, "RC-034 active_query+gain*r_e")?;
    let j_active_p0 = BigRat::from_i64_pair(q_plus_gain_r_e, pressures[0])?;

    let mut out = BTreeMap::new();
    out.insert("cut_contact".to_string(), int_json(cut_contact));
    out.insert("cut_retain".to_string(), int_json(cut_retain));
    out.insert("cut_boundary".to_string(), int_json(cut_boundary));
    out.insert("cut_response".to_string(), int_json(cut_response));
    out.insert("retained_rebalancing_r".to_string(), int_json(r_e));
    out.insert("pressure_families".to_string(), JsonValue::Array(families));
    out.insert("passive_readonly_delta".to_string(), pair_json(&passive_delta));
    out.insert("active_query_J_first_p".to_string(), pair_json(&j_active_p0));
    Ok(JsonValue::Object(out))
}

// ---------------------------------------------------------------------------
// RC-035: dec_cell_measures_staircase_fold (2D Disk + 4D Tesseract-to-Pi + Fold)
// ---------------------------------------------------------------------------

type CubicalCell = Vec<(i64, i64)>;

fn cubical_boundary(cell: &CubicalCell) -> BTreeMap<CubicalCell, i64> {
    let mut result: BTreeMap<CubicalCell, i64> = BTreeMap::new();
    let mut active: usize = 0;
    for (axis, &(a, b)) in cell.iter().enumerate() {
        if a == b {
            continue;
        }
        let sign_base: i64 = if active % 2 == 0 { 1 } else { -1 };
        for (endpoint, side) in [(a, -1i64), (b, 1i64)] {
            let mut spans = cell.clone();
            spans[axis] = (endpoint, endpoint);
            result.insert(spans, side * sign_base);
        }
        active += 1;
    }
    result
}

/// Enumerate all 81 elementary cells of Q_4 = [0,1]^4, verify counts, Euler char=1, and d^2=0.
pub fn verify_q4_unit_cube() -> Result<(Vec<i64>, i64), CoreError> {
    let span_opts: [(i64, i64); 3] = [(0, 0), (0, 1), (1, 1)];
    let mut cells: Vec<CubicalCell> = Vec::with_capacity(81);
    for &s0 in &span_opts {
        for &s1 in &span_opts {
            for &s2 in &span_opts {
                for &s3 in &span_opts {
                    cells.push(vec![s0, s1, s2, s3]);
                }
            }
        }
    }
    if cells.len() != 81 {
        return Err(CoreError::ValueError(
            "Q_4 must contain 81 elementary cells".to_string(),
        ));
    }

    let mut counts: Vec<i64> = vec![0; 5];
    for cell in &cells {
        let dim = cell.iter().filter(|&&(a, b)| a != b).count();
        counts[dim] += 1;
        let b1 = cubical_boundary(cell);
        let mut b2: BTreeMap<CubicalCell, i64> = BTreeMap::new();
        for (face, s1_coeff) in &b1 {
            for (subface, s2_coeff) in cubical_boundary(face) {
                *b2.entry(subface).or_insert(0) += s1_coeff * s2_coeff;
            }
        }
        if b2.values().any(|&v| v != 0) {
            return Err(CoreError::ValueError(
                "cubical boundary squared nonzero on Q_4 cell".to_string(),
            ));
        }
    }

    let mut euler_char: i64 = 0;
    for (d, &c) in counts.iter().enumerate() {
        if d % 2 == 0 {
            euler_char += c;
        } else {
            euler_char -= c;
        }
    }
    if euler_char != 1 {
        return Err(CoreError::ValueError(format!(
            "4-cube Euler characteristic must equal 1, got {}",
            euler_char
        )));
    }
    Ok((counts, 1))
}

fn mat_mul(a: &[Vec<i64>], b: &[Vec<i64>]) -> Result<Vec<Vec<i64>>, CoreError> {
    let rows = a.len();
    let inner = if rows > 0 { a[0].len() } else { 0 };
    if b.len() != inner {
        return Err(CoreError::ValueError(
            "matrix multiplication inner dimension mismatch".to_string(),
        ));
    }
    let cols = if inner > 0 { b[0].len() } else { 0 };
    let mut out = vec![vec![0i64; cols]; rows];
    for i in 0..rows {
        for j in 0..cols {
            let mut acc = 0i64;
            for k in 0..inner {
                acc += a[i][k] * b[k][j];
            }
            out[i][j] = acc;
        }
    }
    Ok(out)
}

fn mat_vec(a: &[Vec<i64>], v: &[i64]) -> Result<Vec<i64>, CoreError> {
    let rows = a.len();
    let inner = if rows > 0 { a[0].len() } else { 0 };
    if v.len() != inner {
        return Err(CoreError::ValueError(
            "matrix-vector inner dimension mismatch".to_string(),
        ));
    }
    let mut out = Vec::with_capacity(rows);
    for row in a {
        let mut acc = 0i64;
        for k in 0..inner {
            acc += row[k] * v[k];
        }
        out.push(acc);
    }
    Ok(out)
}

fn mat_is_zero(a: &[Vec<i64>]) -> bool {
    a.iter().all(|row| row.iter().all(|&v| v == 0))
}

fn complex_cells_by_dim(
    tops: &[CubicalCell],
) -> Result<(Vec<CubicalCell>, Vec<CubicalCell>, Vec<CubicalCell>), CoreError> {
    let mut all_cells: BTreeSet<CubicalCell> = BTreeSet::new();
    for top in tops {
        if top.len() != 2 {
            return Err(CoreError::ValueError(
                "2D cubical complex required".to_string(),
            ));
        }
        let (ax, bx) = top[0];
        let (ay, by) = top[1];
        let x_opts: Vec<(i64, i64)> = if ax == bx {
            vec![(ax, ax)]
        } else {
            vec![(ax, ax), (ax, bx), (bx, bx)]
        };
        let y_opts: Vec<(i64, i64)> = if ay == by {
            vec![(ay, ay)]
        } else {
            vec![(ay, ay), (ay, by), (by, by)]
        };
        for &xs in &x_opts {
            for &ys in &y_opts {
                all_cells.insert(vec![xs, ys]);
            }
        }
    }
    let mut c0 = Vec::new();
    let mut c1 = Vec::new();
    let mut c2 = Vec::new();
    for cell in all_cells {
        match cell.iter().filter(|&&(a, b)| a != b).count() {
            0 => c0.push(cell),
            1 => c1.push(cell),
            2 => c2.push(cell),
            _ => {
                return Err(CoreError::ValueError(
                    "unexpected cell dimension in 2D complex".to_string(),
                ))
            }
        }
    }
    Ok((c0, c1, c2))
}

fn boundary_matrix(
    src_cells: &[CubicalCell],
    tgt_cells: &[CubicalCell],
) -> Result<Vec<Vec<i64>>, CoreError> {
    let mut tgt_idx: BTreeMap<&CubicalCell, usize> = BTreeMap::new();
    for (i, c) in tgt_cells.iter().enumerate() {
        tgt_idx.insert(c, i);
    }
    let mut mat = vec![vec![0i64; src_cells.len()]; tgt_cells.len()];
    for (j, cell) in src_cells.iter().enumerate() {
        for (face, sign) in cubical_boundary(cell) {
            let &row = tgt_idx.get(&face).ok_or_else(|| {
                CoreError::ValueError("boundary face missing from complex".to_string())
            })?;
            mat[row][j] += sign;
        }
    }
    Ok(mat)
}

fn fold_cell_image(cell: &CubicalCell) -> (CubicalCell, i64) {
    let (a, b) = cell[0];
    let y_span = cell[1];
    let x0 = a.min(2 - a);
    let x1 = b.min(2 - b);
    if x0 <= x1 {
        (vec![(x0, x1), y_span], 1)
    } else {
        (vec![(x1, x0), y_span], -1)
    }
}

fn fold_matrix(
    src_cells: &[CubicalCell],
    tgt_cells: &[CubicalCell],
    flip_right_face_sign: bool,
) -> Result<Vec<Vec<i64>>, CoreError> {
    let mut tgt_idx: BTreeMap<&CubicalCell, usize> = BTreeMap::new();
    for (i, c) in tgt_cells.iter().enumerate() {
        tgt_idx.insert(c, i);
    }
    let mut mat = vec![vec![0i64; src_cells.len()]; tgt_cells.len()];
    let right_face: CubicalCell = vec![(1, 2), (0, 1)];
    for (j, cell) in src_cells.iter().enumerate() {
        let (img, mut sign) = fold_cell_image(cell);
        if flip_right_face_sign && *cell == right_face {
            sign = -sign;
        }
        let &row = tgt_idx.get(&img).ok_or_else(|| {
            CoreError::ValueError("fold image missing from target complex".to_string())
        })?;
        mat[row][j] += sign;
    }
    Ok(mat)
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct CellularFoldMetrics {
    pub fold_occupied_area: i64,
    pub fold_image_area: i64,
    pub fold_retained_multiplicity: i64,
    pub fold_oriented_top_sum: i64,
    pub fold_seam_cancelled: i64,
    pub fold_surviving_boundary_edges: i64,
    pub chain_map_commutes: i64,
}

/// Evaluate K_2 = Q_L U Q_R -> L_2 = Q_* strictly via integer boundary & chain-map matrices.
pub fn eval_cellular_fold_chain_map(
    flip_right_face_sign: bool,
    enforce_commutation: bool,
) -> Result<CellularFoldMetrics, CoreError> {
    let k_tops = vec![vec![(0, 1), (0, 1)], vec![(1, 2), (0, 1)]];
    let l_tops = vec![vec![(0, 1), (0, 1)]];
    let (k0, k1, k2) = complex_cells_by_dim(&k_tops)?;
    let (l0, l1, l2) = complex_cells_by_dim(&l_tops)?;
    if k0.len() != 6 || k1.len() != 7 || k2.len() != 2 {
        return Err(CoreError::ValueError("K_2 cell count mismatch".to_string()));
    }
    if l0.len() != 4 || l1.len() != 4 || l2.len() != 1 {
        return Err(CoreError::ValueError("L_2 cell count mismatch".to_string()));
    }

    let b2_k = boundary_matrix(&k2, &k1)?;
    let b1_k = boundary_matrix(&k1, &k0)?;
    let b2_l = boundary_matrix(&l2, &l1)?;
    let b1_l = boundary_matrix(&l1, &l0)?;
    if !mat_is_zero(&mat_mul(&b1_k, &b2_k)?) || !mat_is_zero(&mat_mul(&b1_l, &b2_l)?) {
        return Err(CoreError::ValueError(
            "fold complex boundary squared B1 * B2 != 0".to_string(),
        ));
    }

    let f0 = fold_matrix(&k0, &l0, false)?;
    let f1 = fold_matrix(&k1, &l1, false)?;
    let f2 = fold_matrix(&k2, &l2, flip_right_face_sign)?;

    let comm_2 = mat_mul(&b2_l, &f2)? == mat_mul(&f1, &b2_k)?;
    let comm_1 = mat_mul(&b1_l, &f1)? == mat_mul(&f0, &b1_k)?;
    let commutes = comm_2 && comm_1;
    if enforce_commutation {
        if !comm_2 {
            return Err(CoreError::ValueError(
                "fold chain-map commutation failed: B2_L * F2 != F1 * B2_K".to_string(),
            ));
        }
        if !comm_1 {
            return Err(CoreError::ValueError(
                "fold chain-map commutation failed: B1_L * F1 != F0 * B1_K".to_string(),
            ));
        }
    }

    let c_top: Vec<i64> = vec![1; k2.len()];
    let b_k = mat_vec(&b2_k, &c_top)?;
    let f2_top = mat_vec(&f2, &c_top)?;
    let f1_bk = mat_vec(&f1, &b_k)?;
    if enforce_commutation && f1_bk.iter().any(|&v| v != 0) {
        return Err(CoreError::ValueError(
            "fold chain-map pushed exposed boundary F1(B2_K c_top) must vanish".to_string(),
        ));
    }

    let fold_occupied_area: i64 = c_top.iter().map(|v| v.abs()).sum();
    let fold_image_area: i64 = f2
        .iter()
        .filter(|row| row.iter().zip(c_top.iter()).any(|(&m, &c)| m * c != 0))
        .count() as i64;
    let fold_retained_multiplicity: i64 = f2
        .iter()
        .flat_map(|row| row.iter().zip(c_top.iter()).map(|(&m, &c)| (m * c).abs()))
        .sum();
    let fold_oriented_top_sum: i64 = f2_top.iter().sum();
    let fold_seam_cancelled: i64 = (0..k1.len())
        .filter(|&r| {
            let deg: i64 = b2_k[r]
                .iter()
                .zip(c_top.iter())
                .map(|(&m, &c)| (m * c).abs())
                .sum();
            deg > 1 && b_k[r] == 0
        })
        .count() as i64;
    let fold_surviving_boundary_edges: i64 = (0..l1.len())
        .filter(|&i| {
            let mult: i64 = f1[i]
                .iter()
                .zip(b_k.iter())
                .map(|(&m, &b)| (m * b).abs())
                .sum();
            mult > 0
        })
        .count() as i64;
    let chain_map_commutes: i64 = if commutes { 1 } else { 0 };

    Ok(CellularFoldMetrics {
        fold_occupied_area,
        fold_image_area,
        fold_retained_multiplicity,
        fold_oriented_top_sum,
        fold_seam_cancelled,
        fold_surviving_boundary_edges,
        chain_map_commutes,
    })
}

fn tesseract_4d_counts_route_a(n: i64) -> Result<(i64, i64, i64), CoreError> {
    if !(1..=RC035_MAX_TESSERACT_N).contains(&n) {
        return Err(CoreError::ValueError(format!(
            "level must be in 1..={}, got {}",
            RC035_MAX_TESSERACT_N, n
        )));
    }
    let n_sq = checked_mul_i64(n, n, "RC-035 route_a n*n")?;
    let mut n_in: i64 = 0;
    let mut n_out: i64 = 0;
    for a in 0..n {
        let a2 = checked_mul_i64(a, a, "RC-035 route_a a*a")?;
        let ap1 = checked_add_i64(a, 1, "RC-035 route_a a+1")?;
        let ap2 = checked_mul_i64(ap1, ap1, "RC-035 route_a (a+1)^2")?;
        for b in a..n {
            let ab2 = checked_add_i64(a2, checked_mul_i64(b, b, "RC-035 route_a b*b")?, "RC-035 route_a ab2")?;
            if ab2 >= n_sq {
                break;
            }
            let bp1 = checked_add_i64(b, 1, "RC-035 route_a b+1")?;
            let abp2 = checked_add_i64(ap2, checked_mul_i64(bp1, bp1, "RC-035 route_a (b+1)^2")?, "RC-035 route_a abp2")?;
            for c in b..n {
                let abc2 = checked_add_i64(ab2, checked_mul_i64(c, c, "RC-035 route_a c*c")?, "RC-035 route_a abc2")?;
                if abc2 >= n_sq {
                    break;
                }
                let cp1 = checked_add_i64(c, 1, "RC-035 route_a c+1")?;
                let abcp2 = checked_add_i64(abp2, checked_mul_i64(cp1, cp1, "RC-035 route_a (c+1)^2")?, "RC-035 route_a abcp2")?;
                for d in c..n {
                    let s_min = checked_add_i64(abc2, checked_mul_i64(d, d, "RC-035 route_a d*d")?, "RC-035 route_a s_min")?;
                    if s_min >= n_sq {
                        break;
                    }
                    let mult: i64 = if a == d {
                        1
                    } else if a == c || b == d {
                        4
                    } else if a == b && c == d {
                        6
                    } else if a == b || b == c || c == d {
                        12
                    } else {
                        24
                    };
                    n_out = checked_add_i64(n_out, mult, "RC-035 route_a n_out")?;
                    let dp1 = checked_add_i64(d, 1, "RC-035 route_a d+1")?;
                    let s_max = checked_add_i64(abcp2, checked_mul_i64(dp1, dp1, "RC-035 route_a (d+1)^2")?, "RC-035 route_a s_max")?;
                    if s_max <= n_sq {
                        n_in = checked_add_i64(n_in, mult, "RC-035 route_a n_in")?;
                    }
                }
            }
        }
    }

    let mut n3_out: i64 = 0;
    for a in 0..n {
        let a2 = checked_mul_i64(a, a, "RC-035 route_a3 a*a")?;
        for b in a..n {
            let ab2 = checked_add_i64(a2, checked_mul_i64(b, b, "RC-035 route_a3 b*b")?, "RC-035 route_a3 ab2")?;
            if ab2 >= n_sq {
                break;
            }
            for c in b..n {
                if checked_add_i64(ab2, checked_mul_i64(c, c, "RC-035 route_a3 c*c")?, "RC-035 route_a3 abc2")? >= n_sq {
                    break;
                }
                let m3: i64 = if a == c {
                    1
                } else if a == b || b == c {
                    3
                } else {
                    6
                };
                n3_out = checked_add_i64(n3_out, m3, "RC-035 route_a3 n3_out")?;
            }
        }
    }
    Ok((n_in, n_out, n3_out))
}

fn tesseract_4d_counts_route_b(n: i64) -> Result<(i64, i64, i64), CoreError> {
    if !(1..=RC035_MAX_TESSERACT_N).contains(&n) {
        return Err(CoreError::ValueError(format!(
            "level must be in 1..={}, got {}",
            RC035_MAX_TESSERACT_N, n
        )));
    }
    let n_sq = checked_mul_i64(n, n, "RC-035 route_b n*n")?;
    let mut n_in: i64 = 0;
    let mut n_out: i64 = 0;
    let mut n3_out: i64 = 0;
    for a in 0..n {
        let a2 = checked_mul_i64(a, a, "RC-035 route_b a*a")?;
        let ap1 = checked_add_i64(a, 1, "RC-035 route_b a+1")?;
        let ap2 = checked_mul_i64(ap1, ap1, "RC-035 route_b (a+1)^2")?;
        for b in 0..n {
            let ab2 = checked_add_i64(a2, checked_mul_i64(b, b, "RC-035 route_b b*b")?, "RC-035 route_b ab2")?;
            if ab2 >= n_sq {
                continue;
            }
            let bp1 = checked_add_i64(b, 1, "RC-035 route_b b+1")?;
            let abp2 = checked_add_i64(ap2, checked_mul_i64(bp1, bp1, "RC-035 route_b (b+1)^2")?, "RC-035 route_b abp2")?;
            for c in 0..n {
                let c2 = checked_mul_i64(c, c, "RC-035 route_b c*c")?;
                let r_out = checked_sub_i64(checked_sub_i64(n_sq, ab2, "RC-035 route_b r_out1")?, c2, "RC-035 route_b r_out")?;
                if r_out > 0 {
                    n3_out = checked_add_i64(n3_out, 1, "RC-035 route_b n3_out")?;
                    n_out = checked_add_i64(n_out, isqrt_ceil(r_out)?, "RC-035 route_b n_out")?;
                }
                let cp1 = checked_add_i64(c, 1, "RC-035 route_b c+1")?;
                let cp2 = checked_mul_i64(cp1, cp1, "RC-035 route_b (c+1)^2")?;
                let r_in = checked_sub_i64(checked_sub_i64(n_sq, abp2, "RC-035 route_b r_in1")?, cp2, "RC-035 route_b r_in")?;
                if r_in > 0 {
                    n_in = checked_add_i64(n_in, isqrt_floor(r_in)?, "RC-035 route_b n_in")?;
                }
            }
        }
    }
    Ok((n_in, n_out, n3_out))
}

/// Cross-checked single-orthant `(N_in, N_out, N3_out)` verifying Route A == Route B.
pub fn tesseract_4d_orthant_counts(n: i64) -> Result<(i64, i64, i64), CoreError> {
    let route_a = tesseract_4d_counts_route_a(n)?;
    let route_b = tesseract_4d_counts_route_b(n)?;
    if route_a != route_b {
        return Err(CoreError::ValueError(format!(
            "4D orthant count route disagreement at n={}: {:?} vs {:?}",
            n, route_a, route_b
        )));
    }
    Ok(route_a)
}

struct Tesseract4DRowRatios {
    n: i64,
    v4_minus: TritRatio,
    v4_plus: TritRatio,
    v4_width: TritRatio,
    b3_staircase: TritRatio,
    pi_4d_lower: TritRatio,
    pi_4d_upper: TritRatio,
    pi_cross_lower: Option<TritRatio>,
    pi_cross_upper: Option<TritRatio>,
}

pub fn op_dec_cell_measures_staircase_fold(
    inputs: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, CoreError> {
    let e_num = require_i64(inputs, "edge_num")?;
    let e_den = require_i64(inputs, "edge_den")?;
    let m_terms_i64 = require_i64(inputs, "machin_terms")?;
    if e_num <= 0 || e_den <= 0 || !(1..=64).contains(&m_terms_i64) {
        return Err(CoreError::ValueError(
            "invalid cell_measures parameters".to_string(),
        ));
    }
    let lvls_arr = require_array(inputs, "levels")?;
    if lvls_arr.is_empty() {
        return Err(CoreError::ValueError("levels must be non-empty".to_string()));
    }
    let mut levels: Vec<i64> = Vec::with_capacity(lvls_arr.len());
    for v in lvls_arr {
        let n = parse_i64_elem(v, "level")?;
        if !(1..=RC035_MAX_TESSERACT_N).contains(&n) {
            return Err(CoreError::ValueError(format!(
                "level must be in 1..={}, got {}",
                RC035_MAX_TESSERACT_N, n
            )));
        }
        levels.push(n);
    }

    // 1. Pure B_core Q4 unit cube enumeration and d^2 = 0 verification
    let (q4_counts_vec, boundary_sq_zero) = verify_q4_unit_cube()?;
    let a_tr = TritRatio::from_i64_pair(e_num, e_den)?;
    let a2_tr = a_tr.mul(&a_tr);
    let a3_tr = a2_tr.mul(&a_tr);
    let v4_tr = a2_tr.mul(&a2_tr);
    let tr_8 = TritRatio::from_i64_pair(8, 1)?;
    let tr_2 = TritRatio::from_i64_pair(2, 1)?;
    let tr_4 = TritRatio::from_i64_pair(4, 1)?;
    let tr_64 = TritRatio::from_i64_pair(64, 1)?;
    let b3_tr = tr_8.mul(&a3_tr);

    // 2. Pure B_core 2D unit-disk integer staircase enclosure
    let mut st_rows = Vec::with_capacity(levels.len());
    let mut disk_bounds_by_n: BTreeMap<i64, (TritRatio, TritRatio)> = BTreeMap::new();
    for &n in &levels {
        let n_sq = checked_mul_i64(n, n, "RC-035 disk n*n")?;
        let mut u_sum = 0i64;
        let mut l_sum = 0i64;
        for i in 0..n {
            let i_sq = checked_mul_i64(i, i, "RC-035 disk i*i")?;
            u_sum = checked_add_i64(
                u_sum,
                isqrt_ceil(checked_sub_i64(n_sq, i_sq, "RC-035 disk rem_u")?)?,
                "RC-035 disk u_sum",
            )?;
            let ip1 = checked_add_i64(i, 1, "RC-035 disk i+1")?;
            let rem = checked_sub_i64(
                n_sq,
                checked_mul_i64(ip1, ip1, "RC-035 disk (i+1)^2")?,
                "RC-035 disk rem_l",
            )?;
            if rem > 0 {
                l_sum = checked_add_i64(l_sum, isqrt_floor(rem)?, "RC-035 disk l_sum")?;
            }
        }
        let a_minus = TritRatio::from_i64_pair(checked_mul_i64(4, l_sum, "RC-035 4*l_sum")?, n_sq)?;
        let a_plus = TritRatio::from_i64_pair(checked_mul_i64(4, u_sum, "RC-035 4*u_sum")?, n_sq)?;
        let disc = tr_8.sub(&tr_2.mul(&a_plus));
        disk_bounds_by_n.insert(n, (a_minus.clone(), a_plus.clone()));
        let mut rm = BTreeMap::new();
        rm.insert("n".to_string(), int_json(n));
        rm.insert("A_minus".to_string(), trit_pair_json(&a_minus));
        rm.insert("A_plus".to_string(), trit_pair_json(&a_plus));
        rm.insert("C_axial".to_string(), int_json(8));
        rm.insert("Cr_minus_2Aplus".to_string(), trit_pair_json(&disc));
        st_rows.push(JsonValue::Object(rm));
    }

    // 3. Pure B_core 4D tesseract microcell enclosure in TritWord/TritRatio (zero Machin arctan)
    let tw_8 = tw_i64(8);
    let tw_16 = tw_i64(16);
    let tw_32 = tw_i64(32);
    let tw_64 = tw_i64(64);
    let mut t4_json_rows: Vec<JsonValue> = Vec::with_capacity(levels.len());
    let mut t4_ratios: Vec<Tesseract4DRowRatios> = Vec::with_capacity(levels.len());

    for &n in &levels {
        let (n_in, n_out, n3_out) = tesseract_4d_orthant_counts(n)?;
        let tw_n = tw_i64(n);
        let tw_n2 = tw_n.mul(&tw_n);
        let tw_n3 = tw_n2.mul(&tw_n);
        let tw_n4 = tw_n2.mul(&tw_n2);
        let tw_in = tw_i64(n_in);
        let tw_out = tw_i64(n_out);
        let tw_n3_out = tw_i64(n3_out);

        let v4_minus = TritRatio::new(tw_16.mul(&tw_in), tw_n4.clone())?;
        let v4_plus = TritRatio::new(tw_16.mul(&tw_out), tw_n4)?;
        let v4_width = v4_plus.sub(&v4_minus);
        let cert_width_bound = TritRatio::new(tw_64.clone(), tw_n)?;
        if v4_width > cert_width_bound {
            return Err(CoreError::ValueError(format!(
                "4D volume enclosure width exceeds certified 64/n bound at n={}",
                n
            )));
        }

        let v3_plus = TritRatio::new(tw_8.mul(&tw_n3_out), tw_n3)?;
        let b3_staircase = tr_8.mul(&v3_plus);
        let four_v4_plus = tr_4.mul(&v4_plus);
        let b3_stair_minus_4v4plus = b3_staircase.sub(&four_v4_plus);
        let b3_box_minus_4v4plus = tr_64.sub(&four_v4_plus);
        if n == 1 {
            if b3_stair_minus_4v4plus != TritRatio::zero()
                || b3_box_minus_4v4plus != TritRatio::zero()
            {
                return Err(CoreError::ValueError(
                    "at n=1, B3_staircase and B3_tesseract_box must equal 4*V4_plus = 64"
                        .to_string(),
                ));
            }
        } else {
            if b3_stair_minus_4v4plus.sign() <= 0 {
                return Err(CoreError::ValueError(format!(
                    "4D staircase falsifier B3_stair - 4*V4_plus must be > 0 at n={}",
                    n
                )));
            }
            if b3_box_minus_4v4plus.sign() <= 0 {
                return Err(CoreError::ValueError(format!(
                    "4D box falsifier 64 - 4*V4_plus must be > 0 at n={}",
                    n
                )));
            }
        }

        let pi_sq_lower = tr_2.mul(&v4_minus);
        let pi_sq_upper = tr_2.mul(&v4_plus);
        let pi_4d_num_lo = isqrt_floor_bigint(&tw_32.mul(&tw_in).to_bigint())?;
        let pi_4d_num_hi = isqrt_ceil_bigint(&tw_32.mul(&tw_out).to_bigint())?;
        let pi_4d_lower = TritRatio::new(TritWord::from_bigint(&pi_4d_num_lo), tw_n2.clone())?;
        let pi_4d_upper = TritRatio::new(TritWord::from_bigint(&pi_4d_num_hi), tw_n2)?;
        if pi_4d_lower.mul(&pi_4d_lower) > pi_sq_lower {
            return Err(CoreError::ValueError(format!(
                "pi_4d_lower^2 exceeds pi_sq_lower at n={}",
                n
            )));
        }
        if pi_sq_upper > pi_4d_upper.mul(&pi_4d_upper) {
            return Err(CoreError::ValueError(format!(
                "pi_4d_upper^2 below pi_sq_upper at n={}",
                n
            )));
        }

        let (a2_minus, a2_plus) = disk_bounds_by_n.get(&n).ok_or_else(|| {
            CoreError::ValueError("missing 2D disk enclosure for 4D cross ratio".to_string())
        })?;
        let (pi_cross_lower, pi_cross_upper) = if a2_minus.sign() == 0 {
            (None, None)
        } else {
            let lo_c = pi_sq_lower.checked_div(a2_plus)?;
            let hi_c = pi_sq_upper.checked_div(a2_minus)?;
            if lo_c > hi_c {
                return Err(CoreError::ValueError(format!(
                    "cross-dimensional pi bounds inverted at n={}",
                    n
                )));
            }
            (Some(lo_c), Some(hi_c))
        };

        if let Some(prev) = t4_ratios.last() {
            if prev.n.checked_mul(2) == Some(n) {
                if prev.v4_minus > v4_minus
                    || v4_plus > prev.v4_plus
                    || v4_width >= prev.v4_width
                    || b3_staircase > prev.b3_staircase
                    || prev.pi_4d_lower > pi_4d_lower
                    || pi_4d_upper > prev.pi_4d_upper
                {
                    return Err(CoreError::ValueError(format!(
                        "dyadic 4D monotonicity failed at {}->{}",
                        prev.n, n
                    )));
                }
                if let (Some(p_lo), Some(p_hi), Some(c_lo), Some(c_hi)) = (
                    &prev.pi_cross_lower,
                    &prev.pi_cross_upper,
                    &pi_cross_lower,
                    &pi_cross_upper,
                ) {
                    if p_lo > c_lo || c_hi > p_hi {
                        return Err(CoreError::ValueError(format!(
                            "dyadic 4D cross-ratio monotonicity failed at {}->{}",
                            prev.n, n
                        )));
                    }
                }
            }
        }

        let mut tm = BTreeMap::new();
        tm.insert("n".to_string(), int_json(n));
        tm.insert("N_in_orthant".to_string(), int_json(n_in));
        tm.insert("N_out_orthant".to_string(), int_json(n_out));
        tm.insert("N3_out_orthant".to_string(), int_json(n3_out));
        tm.insert("V4_minus".to_string(), trit_pair_json(&v4_minus));
        tm.insert("V4_plus".to_string(), trit_pair_json(&v4_plus));
        tm.insert("V4_width".to_string(), trit_pair_json(&v4_width));
        tm.insert("V3_plus".to_string(), trit_pair_json(&v3_plus));
        tm.insert("B3_staircase".to_string(), trit_pair_json(&b3_staircase));
        tm.insert(
            "B3_stair_minus_4V4plus".to_string(),
            trit_pair_json(&b3_stair_minus_4v4plus),
        );
        tm.insert("B3_tesseract_box".to_string(), int_json(64));
        tm.insert(
            "B3_box_minus_4V4plus".to_string(),
            trit_pair_json(&b3_box_minus_4v4plus),
        );
        tm.insert("pi_sq_lower".to_string(), trit_pair_json(&pi_sq_lower));
        tm.insert("pi_sq_upper".to_string(), trit_pair_json(&pi_sq_upper));
        tm.insert("pi_4d_lower".to_string(), trit_pair_json(&pi_4d_lower));
        tm.insert("pi_4d_upper".to_string(), trit_pair_json(&pi_4d_upper));
        tm.insert(
            "pi_cross_lower".to_string(),
            match &pi_cross_lower {
                Some(q) => trit_pair_json(q),
                None => JsonValue::Null,
            },
        );
        tm.insert(
            "pi_cross_upper".to_string(),
            match &pi_cross_upper {
                Some(q) => trit_pair_json(q),
                None => JsonValue::Null,
            },
        );
        t4_json_rows.push(JsonValue::Object(tm));

        t4_ratios.push(Tesseract4DRowRatios {
            n,
            v4_minus,
            v4_plus,
            v4_width,
            b3_staircase,
            pi_4d_lower,
            pi_4d_upper,
            pi_cross_lower,
            pi_cross_upper,
        });
    }

    // 4. Genuine cellular fold chain-map evaluation via explicit boundary & fold matrices
    let fold = eval_cellular_fold_chain_map(false, true)?;

    // 5. Quarantined B_ext Machin reference verification strictly after frozen B_core geometry
    let (lo5, hi5) = arctan_unit_enclosure(5, m_terms_i64 as usize)?;
    let (lo239, hi239) = arctan_unit_enclosure(239, m_terms_i64 as usize)?;
    let c16 = BigRat::from_i64(16);
    let c4 = BigRat::from_i64(4);
    let c2 = BigRat::from_i64(2);
    let half = BigRat::from_i64_pair(1, 2)?;
    let pi_lo = &(&c16 * &lo5) - &(&c4 * &hi239);
    let pi_hi = &(&c16 * &hi5) - &(&c4 * &lo239);
    if pi_lo >= pi_hi {
        return Err(CoreError::ValueError(
            "Machin pi enclosure must satisfy pi_lo < pi_hi".to_string(),
        ));
    }
    let axial_gap_lb = &BigRat::from_i64(8) - &(&c2 * &pi_hi);
    if !axial_gap_lb.is_positive() {
        return Err(CoreError::ValueError(
            "axial perimeter gap lower bound not positive".to_string(),
        ));
    }

    let pi_sq_ref_lo = &pi_lo * &pi_lo;
    let pi_sq_ref_hi = &pi_hi * &pi_hi;
    let v4_ref_lo = &pi_sq_ref_lo * &half;
    let v4_ref_hi = &pi_sq_ref_hi * &half;
    let two_pi_sq_hi = &c2 * &pi_sq_ref_hi;

    for row in &t4_ratios {
        let v4m = row.v4_minus.to_bigrat();
        let v4p = row.v4_plus.to_bigrat();
        if !(v4m <= v4_ref_lo && v4_ref_lo < v4_ref_hi && v4_ref_hi <= v4p) {
            return Err(CoreError::ValueError(format!(
                "4D volume enclosure failed B_ext pi^2/2 check at n={}",
                row.n
            )));
        }
        let p4l = row.pi_4d_lower.to_bigrat();
        let p4u = row.pi_4d_upper.to_bigrat();
        if !(p4l <= pi_lo && pi_lo < pi_hi && pi_hi <= p4u) {
            return Err(CoreError::ValueError(format!(
                "4D integer-root pi enclosure failed B_ext pi check at n={}",
                row.n
            )));
        }
        if let (Some(cl), Some(cu)) = (&row.pi_cross_lower, &row.pi_cross_upper) {
            let cl_q = cl.to_bigrat();
            let cu_q = cu.to_bigrat();
            if !(cl_q <= pi_lo && pi_lo < pi_hi && pi_hi <= cu_q) {
                return Err(CoreError::ValueError(format!(
                    "4D cross-dimensional pi enclosure failed B_ext pi check at n={}",
                    row.n
                )));
            }
        }
        if row.b3_staircase.to_bigrat() <= two_pi_sq_hi {
            return Err(CoreError::ValueError(format!(
                "4D staircase boundary B3_staircase must exceed 2*pi^2 at n={}",
                row.n
            )));
        }
    }

    let axial_4d_gap_lb = &(&BigRat::from_i64_pair(32, 3)? * &pi_lo) - &two_pi_sq_hi;
    if !axial_4d_gap_lb.is_positive() {
        return Err(CoreError::ValueError(
            "4D axial staircase gap lower bound 32*pi/3 - 2*pi^2 must be positive".to_string(),
        ));
    }

    let q4_counts: Vec<JsonValue> = q4_counts_vec.into_iter().map(int_json).collect();
    let mut out = BTreeMap::new();
    out.insert("q4_cell_counts".to_string(), JsonValue::Array(q4_counts));
    out.insert("V4_exact".to_string(), trit_pair_json(&v4_tr));
    out.insert("B3_exact".to_string(), trit_pair_json(&b3_tr));
    out.insert("boundary_sq_zero".to_string(), int_json(boundary_sq_zero));
    out.insert("staircase".to_string(), JsonValue::Array(st_rows));
    out.insert("tesseract_4d".to_string(), JsonValue::Array(t4_json_rows));
    out.insert("pi_lower".to_string(), pair_json(&pi_lo));
    out.insert("pi_upper".to_string(), pair_json(&pi_hi));
    out.insert("axial_gap_positive".to_string(), int_json(1));
    out.insert("axial_4d_gap_positive".to_string(), int_json(1));
    out.insert(
        "fold_occupied_area".to_string(),
        int_json(fold.fold_occupied_area),
    );
    out.insert(
        "fold_image_area".to_string(),
        int_json(fold.fold_image_area),
    );
    out.insert(
        "fold_retained_multiplicity".to_string(),
        int_json(fold.fold_retained_multiplicity),
    );
    out.insert(
        "fold_oriented_top_sum".to_string(),
        int_json(fold.fold_oriented_top_sum),
    );
    out.insert(
        "fold_seam_cancelled".to_string(),
        int_json(fold.fold_seam_cancelled),
    );
    out.insert(
        "fold_surviving_boundary_edges".to_string(),
        int_json(fold.fold_surviving_boundary_edges),
    );
    out.insert(
        "chain_map_commutes".to_string(),
        int_json(fold.chain_map_commutes),
    );
    Ok(JsonValue::Object(out))
}

// ---------------------------------------------------------------------------
// RC-036: dec_typed_maps_exact_laws
// ---------------------------------------------------------------------------

fn three_point_moments(v0: &BigRat, v1: &BigRat, v2: &BigRat) -> Result<(BigRat, BigRat), CoreError> {
    let q14 = BigRat::from_i64_pair(1, 4)?;
    let q12 = BigRat::from_i64_pair(1, 2)?;
    let mean = &(&(&q14 * v0) + &(&q12 * v1)) + &(&q14 * v2);
    let d0 = v0 - &mean;
    let d1 = v1 - &mean;
    let d2 = v2 - &mean;
    let var = &(&(&q14 * &(&d0 * &d0)) + &(&q12 * &(&d1 * &d1))) + &(&q14 * &(&d2 * &d2));
    Ok((mean, var))
}

pub fn op_dec_typed_maps_exact_laws(
    inputs: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, CoreError> {
    let x_in = require_i64(inputs, "x_in")?;
    let d_small_den = require_i64(inputs, "delta_small_den")?;
    let a_orig_den = require_i64(inputs, "a_orig_den")?;
    let eps_den = require_i64(inputs, "eps_den")?;
    let del_orig_den = require_i64(inputs, "del_orig_den")?;
    if d_small_den <= 1 || a_orig_den <= 1 || eps_den <= 1 || del_orig_den <= 1 {
        return Err(CoreError::ValueError(
            "denominators must exceed 1".to_string(),
        ));
    }

    let one = BigRat::one();
    let two = BigRat::from_i64(2);
    let composed_fg = checked_mul_i64(4, x_in, "RC-036 composed_fg")?;

    let d = BigRat::from_i64_pair(1, d_small_den)?;
    let t_end = one.checked_div(&(&(&one - &d) * &(&one + &d)))?;
    let (t_mean, t_var) = three_point_moments(&t_end, &one, &t_end)?;
    let t_lin_var = BigRat::zero();

    let k_near = BigRat::from_i64_pair(999, 1000)?;
    let f0 = &(&one - &d) * &(&one + &(&k_near * &d));
    let f2 = &(&one + &d) * &(&one - &(&k_near * &d));
    let (f_mean, f_var) = three_point_moments(&f0, &one, &f2)?;
    let var_delta = (&d * &d).checked_div(&two)?;
    let f_deriv0 = &one - &k_near;
    let f_lin_var = &(&f_deriv0 * &f_deriv0) * &var_delta;
    let f_ratio = f_var.checked_div(&f_lin_var)?;

    let a = BigRat::from_i64_pair(1, a_orig_den)?;
    let u_neg = &one.checked_div(&(&one - &a))? - &a;
    let u_pos = &one.checked_div(&(&one + &a))? + &a;
    let u_mean = (&u_neg + &u_pos).checked_div(&two)?;
    let du_n = &u_neg - &u_mean;
    let du_p = &u_pos - &u_mean;
    let u_var = (&(&du_n * &du_n) + &(&du_p * &du_p)).checked_div(&two)?;
    let u_lin_var = BigRat::zero();

    let eps = BigRat::from_i64_pair(1, eps_den)?;
    let del_o = BigRat::from_i64_pair(1, del_orig_den)?;
    let b = &one - &del_o;
    let v0 = &(&one - &eps) * &(&one + &(&b * &eps));
    let v2 = &(&one + &eps) * &(&one - &(&b * &eps));
    let (v_mean, v_var) = three_point_moments(&v0, &one, &v2)?;
    let v_lin_var = (&(&del_o * &del_o) * &(&eps * &eps)).checked_div(&two)?;
    let v_ratio = v_var.checked_div(&v_lin_var)?;

    let lip_bound = &(&BigRat::from_i64(4) * &BigRat::from_i64_pair(1, 100)?)
        + &BigRat::from_i64_pair(1, 1000)?;

    let mut out = BTreeMap::new();
    out.insert("composed_fg_output".to_string(), int_json(composed_fg));
    out.insert("dedup_source_count".to_string(), int_json(1));
    out.insert("eval_role_rejected".to_string(), int_json(1));
    out.insert("T_mean".to_string(), pair_json(&t_mean));
    out.insert("T_var".to_string(), pair_json(&t_var));
    out.insert("T_lin_var".to_string(), pair_json(&t_lin_var));
    out.insert("F_mean".to_string(), pair_json(&f_mean));
    out.insert("F_var".to_string(), pair_json(&f_var));
    out.insert("F_lin_var".to_string(), pair_json(&f_lin_var));
    out.insert("F_var_over_lin".to_string(), pair_json(&f_ratio));
    out.insert("U_mean".to_string(), pair_json(&u_mean));
    out.insert("U_var".to_string(), pair_json(&u_var));
    out.insert("U_lin_var".to_string(), pair_json(&u_lin_var));
    out.insert("V_mean".to_string(), pair_json(&v_mean));
    out.insert("V_var".to_string(), pair_json(&v_var));
    out.insert("V_lin_var".to_string(), pair_json(&v_lin_var));
    out.insert("V_var_over_lin".to_string(), pair_json(&v_ratio));
    out.insert("lipschitz_composed_bound".to_string(), pair_json(&lip_bound));
    Ok(JsonValue::Object(out))
}

// ---------------------------------------------------------------------------
// RC-037: dec_temporal_si_bridge_bounds (pure TritWord / TritRatio)
// ---------------------------------------------------------------------------

const RC037_MAX_CAUSAL_SPAN: i64 = 100_000;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct CutRecord {
    pub cut: i64,
    pub effective_capacity: i64,
    pub outer_plus_retained: bool,
    pub retention_status: String,
    pub count_plus: i64,
    pub count_minus: i64,
    pub intervention_queued: bool,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct CausalCapacityTrace {
    pub window: (i64, i64),
    pub intervention_cut: i64,
    pub apply_intervention: bool,
    pub disconnect_feedback: bool,
    pub records: Vec<CutRecord>,
    pub counts: (i64, i64),
    pub ratio: TritRatio,
}

/// Strictly parse `[num, den]` of two canonical decimal strings or two exact integers into `TritRatio`.
pub fn parse_trit_pair(val: &JsonValue, name: &str) -> Result<TritRatio, CoreError> {
    let arr = match val {
        JsonValue::Array(v) => v,
        other => {
            return Err(CoreError::TypeError(format!(
                "{} must be a 2-element JSON array, got {}",
                name,
                other.type_name()
            )));
        }
    };
    if arr.len() != 2 {
        return Err(CoreError::ValueError(format!(
            "{} must have length 2, got {}",
            name,
            arr.len()
        )));
    }
    let (num_bi, den_bi) = match (&arr[0], &arr[1]) {
        (JsonValue::Str(n_s), JsonValue::Str(d_s)) => (
            parse_exact_int_str(n_s, false)?,
            parse_exact_int_str(d_s, false)?,
        ),
        (JsonValue::Int(n_i), JsonValue::Int(d_i)) => (n_i.clone(), d_i.clone()),
        (a, b) => {
            return Err(CoreError::TypeError(format!(
                "{} entries must be both canonical decimal strings or both exact ints (excluding bool), got ({}, {})",
                name,
                a.type_name(),
                b.type_name()
            )));
        }
    };
    let tw_num = TritWord::from_bigint(&num_bi);
    let tw_den = TritWord::from_bigint(&den_bi);
    if tw_den.sign() <= 0 {
        return Err(CoreError::ValueError(format!(
            "{} denominator must be positive, got {}",
            name, den_bi
        )));
    }
    TritRatio::new(tw_num, tw_den)
}

fn parse_strict_int_cuts(
    val: &JsonValue,
    name: &str,
    min_len: usize,
) -> Result<Vec<i64>, CoreError> {
    let arr = match val {
        JsonValue::Array(v) => v,
        other => {
            return Err(CoreError::TypeError(format!(
                "{} must be a JSON array of exact ints, got {}",
                name,
                other.type_name()
            )));
        }
    };
    if arr.len() < min_len {
        return Err(CoreError::ValueError(format!(
            "{} requires >= {} cuts, got {}",
            name,
            min_len,
            arr.len()
        )));
    }
    let mut cuts = Vec::with_capacity(arr.len());
    for (idx, item) in arr.iter().enumerate() {
        let elem_name = format!("{}[{}]", name, idx);
        cuts.push(parse_i64_elem(item, &elem_name)?);
    }
    for (idx, pair) in cuts.windows(2).enumerate() {
        if pair[0] >= pair[1] {
            return Err(CoreError::ValueError(format!(
                "{} must be strictly increasing at index {}: {} >= {}",
                name, idx, pair[0], pair[1]
            )));
        }
    }
    Ok(cuts)
}

fn parse_int_window(val: &JsonValue, name: &str) -> Result<(i64, i64), CoreError> {
    let arr = match val {
        JsonValue::Array(v) => v,
        other => {
            return Err(CoreError::TypeError(format!(
                "{} must be a 2-element JSON array of exact ints, got {}",
                name,
                other.type_name()
            )));
        }
    };
    if arr.len() != 2 {
        return Err(CoreError::ValueError(format!(
            "{} must have length 2, got {}",
            name,
            arr.len()
        )));
    }
    let lo = parse_i64_elem(&arr[0], &format!("{}[0]", name))?;
    let hi = parse_i64_elem(&arr[1], &format!("{}[1]", name))?;
    if lo >= hi {
        return Err(CoreError::ValueError(format!(
            "{} must satisfy lo < hi, got [{}, {}]",
            name, lo, hi
        )));
    }
    Ok((lo, hi))
}

fn count_post_anchor_in_half_open_window(
    cuts: &[i64],
    window_start: i64,
    window_end: i64,
    name: &str,
) -> Result<TritWord, CoreError> {
    if window_start >= window_end {
        return Err(CoreError::ValueError(format!(
            "window must satisfy window_start < window_end, got [{}, {}]",
            window_start, window_end
        )));
    }
    let in_window_count = cuts
        .iter()
        .filter(|&&k| window_start < k && k <= window_end)
        .count();
    if in_window_count < 2 {
        return Err(CoreError::ValueError(format!(
            "{} requires >= 2 closures in half-open window ({}, {}], got {}",
            name, window_start, window_end, in_window_count
        )));
    }
    let mut tw_count = TritWord::zero();
    let tw_one = TritWord::one();
    for &k in cuts.iter().skip(1) {
        if window_start < k && k <= window_end {
            tw_count = tw_count.add(&tw_one);
        }
    }
    if tw_count.sign() <= 0 {
        return Err(CoreError::ValueError(format!(
            "{} requires >= 1 post-anchor closure in ({}, {}]",
            name, window_start, window_end
        )));
    }
    Ok(tw_count)
}

fn parse_nonneg_bigint_list(val: &JsonValue, name: &str) -> Result<Vec<BigInt>, CoreError> {
    let arr = match val {
        JsonValue::Array(v) => v,
        other => {
            return Err(CoreError::TypeError(format!(
                "{} must be a JSON array of exact ints, got {}",
                name,
                other.type_name()
            )));
        }
    };
    let mut out = Vec::with_capacity(arr.len());
    for (idx, item) in arr.iter().enumerate() {
        let elem_name = format!("{}[{}]", name, idx);
        let bi = require_json_int(item, &elem_name)?;
        if bi.is_negative() {
            return Err(CoreError::ValueError(format!(
                "{} must be nonnegative, got {}",
                elem_name, bi
            )));
        }
        out.push(bi.clone());
    }
    Ok(out)
}

/// Step cut-by-cut causal capacity-drop dynamics over integer cuts `k = c_lo..=c_hi`.
pub fn step_cut40_causal_intervention(
    causal_window: (i64, i64),
    outer_plus_cuts: &[i64],
    outer_minus_cuts: &[i64],
    intervention_cut: i64,
    apply_intervention: bool,
    disconnect_feedback: bool,
) -> Result<CausalCapacityTrace, CoreError> {
    let (c_lo, c_hi) = causal_window;
    if c_lo >= c_hi {
        return Err(CoreError::ValueError(format!(
            "causal_window must satisfy lo < hi, got [{}, {}]",
            c_lo, c_hi
        )));
    }
    let span = c_hi.checked_sub(c_lo).ok_or_else(|| {
        CoreError::ValueError("causal_window span overflows i64".to_string())
    })?;
    if span > RC037_MAX_CAUSAL_SPAN {
        return Err(CoreError::ValueError(format!(
            "causal_window span exceeds limit {}: {}",
            RC037_MAX_CAUSAL_SPAN, span
        )));
    }
    if !(c_lo < intervention_cut && intervention_cut < c_hi) {
        return Err(CoreError::ValueError(format!(
            "intervention_cut must satisfy {} < intervention_cut < {}, got {}",
            c_lo, c_hi, intervention_cut
        )));
    }
    if !outer_minus_cuts.iter().any(|&k| c_lo < k && k <= c_hi) {
        return Err(CoreError::ValueError(format!(
            "causal_outer_minus requires >= 1 cut in ({}, {}]",
            c_lo, c_hi
        )));
    }

    let outer_plus_set: BTreeSet<i64> = outer_plus_cuts.iter().copied().collect();
    let outer_minus_set: BTreeSet<i64> = outer_minus_cuts.iter().copied().collect();
    let capacity_threshold: i64 = 2;
    let mut effective_capacity: i64 = 2;
    let mut outer_plus_retained = true;
    let mut retention_status = "retained".to_string();
    let mut queued_capacity_drop = false;
    let mut tw_plus = TritWord::zero();
    let mut tw_minus = TritWord::zero();
    let tw_one = TritWord::one();
    let mut records = Vec::with_capacity((span as usize) + 1);

    for k in c_lo..=c_hi {
        if queued_capacity_drop {
            effective_capacity = 1;
            queued_capacity_drop = false;
            if effective_capacity < capacity_threshold {
                if disconnect_feedback {
                    outer_plus_retained = true;
                    retention_status = "retained_feedback_disconnected_mutation".to_string();
                } else {
                    outer_plus_retained = false;
                    retention_status = "lost_by_declared_capacity_rule".to_string();
                }
            }
        }

        if k > c_lo {
            if outer_plus_set.contains(&k) && outer_plus_retained {
                tw_plus = tw_plus.add(&tw_one);
            }
            if outer_minus_set.contains(&k) {
                tw_minus = tw_minus.add(&tw_one);
            }
        }

        let intervention_queued_here = apply_intervention && k == intervention_cut;
        if intervention_queued_here {
            queued_capacity_drop = true;
        }

        let cp = tw_plus.to_bigint().to_i64().ok_or_else(|| {
            CoreError::ValueError("count_plus exceeds i64 bounds".to_string())
        })?;
        let cm = tw_minus.to_bigint().to_i64().ok_or_else(|| {
            CoreError::ValueError("count_minus exceeds i64 bounds".to_string())
        })?;
        records.push(CutRecord {
            cut: k,
            effective_capacity,
            outer_plus_retained,
            retention_status: retention_status.clone(),
            count_plus: cp,
            count_minus: cm,
            intervention_queued: intervention_queued_here,
        });
    }

    if tw_minus.sign() <= 0 {
        return Err(CoreError::ValueError(
            "causal simulation produced zero reference outer_minus count".to_string(),
        ));
    }
    let final_plus = tw_plus.to_bigint().to_i64().ok_or_else(|| {
        CoreError::ValueError("final count_plus exceeds i64 bounds".to_string())
    })?;
    let final_minus = tw_minus.to_bigint().to_i64().ok_or_else(|| {
        CoreError::ValueError("final count_minus exceeds i64 bounds".to_string())
    })?;
    let ratio = TritRatio::new(tw_plus, tw_minus)?;
    Ok(CausalCapacityTrace {
        window: (c_lo, c_hi),
        intervention_cut,
        apply_intervention,
        disconnect_feedback,
        records,
        counts: (final_plus, final_minus),
        ratio,
    })
}

/// Replay-validate a causal capacity trace against honest (connected-feedback) stepping.
pub fn validate_causal_capacity_trace(
    trace: &CausalCapacityTrace,
    causal_window: (i64, i64),
    outer_plus_cuts: &[i64],
    outer_minus_cuts: &[i64],
    intervention_cut: i64,
    apply_intervention: bool,
) -> Result<(), CoreError> {
    let capacity_threshold: i64 = 2;
    for rec in &trace.records {
        if rec.effective_capacity < capacity_threshold
            && (rec.outer_plus_retained
                || rec.retention_status != "lost_by_declared_capacity_rule")
        {
            return Err(CoreError::ValueError(format!(
                "capacity-loss invariant violated at cut {}: effective_capacity={}, outer_plus_retained={}, retention_status={:?}",
                rec.cut, rec.effective_capacity, rec.outer_plus_retained, rec.retention_status
            )));
        }
    }
    let honest = step_cut40_causal_intervention(
        causal_window,
        outer_plus_cuts,
        outer_minus_cuts,
        intervention_cut,
        apply_intervention,
        false,
    )?;
    if trace.records != honest.records
        || trace.counts != honest.counts
        || trace.ratio != honest.ratio
    {
        return Err(CoreError::ValueError(
            "causal capacity trace failed exact replay validation against honest dynamics"
                .to_string(),
        ));
    }
    Ok(())
}

fn observable_cut_tuple(rec: &CutRecord) -> (i64, bool, &str, i64, i64) {
    (
        rec.effective_capacity,
        rec.outer_plus_retained,
        rec.retention_status.as_str(),
        rec.count_plus,
        rec.count_minus,
    )
}

struct ObservedAdvanceEntry {
    winding: TritWord,
    phase_start: TritRatio,
    phase_end: TritRatio,
    advance: TritRatio,
}

fn make_observed_advance_entry(
    winding: TritWord,
    phase_start: TritRatio,
    phase_end: TritRatio,
    name: &str,
) -> Result<ObservedAdvanceEntry, CoreError> {
    let tr_one = TritRatio::one();
    if phase_start.sign() < 0 || phase_start >= tr_one {
        return Err(CoreError::ValueError(format!(
            "{}.phase_start must lie in [0, 1), got {}",
            name, phase_start
        )));
    }
    if phase_end.sign() < 0 || phase_end >= tr_one {
        return Err(CoreError::ValueError(format!(
            "{}.phase_end must lie in [0, 1), got {}",
            name, phase_end
        )));
    }
    let adv = TritRatio::new(winding.clone(), TritWord::one())?
        .add(&phase_end)
        .sub(&phase_start);
    Ok(ObservedAdvanceEntry {
        winding,
        phase_start,
        phase_end,
        advance: adv,
    })
}

fn parse_observed_advance_entry(
    val: &JsonValue,
    name: &str,
) -> Result<ObservedAdvanceEntry, CoreError> {
    let obj = require_obj(val, name)?;
    if obj.len() != 3
        || !obj.contains_key("winding")
        || !obj.contains_key("phase_start")
        || !obj.contains_key("phase_end")
    {
        return Err(CoreError::ValueError(format!(
            "{} must have exact keys [phase_end, phase_start, winding]",
            name
        )));
    }
    let w_bi = require_json_int(&obj["winding"], &format!("{}.winding", name))?;
    if w_bi.is_negative() {
        return Err(CoreError::ValueError(format!(
            "{}.winding must be >= 0, got {}",
            name, w_bi
        )));
    }
    let tw_w = TritWord::from_bigint(w_bi);
    let phi0 = parse_trit_pair(&obj["phase_start"], &format!("{}.phase_start", name))?;
    let phi1 = parse_trit_pair(&obj["phase_end"], &format!("{}.phase_end", name))?;
    make_observed_advance_entry(tw_w, phi0, phi1, name)
}

struct ObservedAdvanceSummary {
    compared: TritRatio,
    reference: TritRatio,
    ratio: TritRatio,
    split_sum: TritRatio,
    clipped: TritRatio,
    signed: TritRatio,
}

fn eval_observed_advance_block(
    raw_opt: Option<&JsonValue>,
) -> Result<ObservedAdvanceSummary, CoreError> {
    let allowed: [&str; 5] = [
        "compared",
        "reference",
        "split_left",
        "split_right",
        "signed_control",
    ];
    let overrides: Option<&BTreeMap<String, JsonValue>> = match raw_opt {
        None => None,
        Some(v) => {
            let m = require_obj(v, "observed_advance")?;
            for k in m.keys() {
                if !allowed.contains(&k.as_str()) {
                    return Err(CoreError::ValueError(format!(
                        "unexpected key {:?} in observed_advance",
                        k
                    )));
                }
            }
            Some(m)
        }
    };

    let compared = match overrides.and_then(|m| m.get("compared")) {
        Some(v) => parse_observed_advance_entry(v, "observed_advance.compared")?,
        None => make_observed_advance_entry(
            tw_i64(4),
            TritRatio::new(tw_i64(2), tw_i64(3))?,
            TritRatio::new(tw_i64(1), tw_i64(6))?,
            "observed_advance.compared",
        )?,
    };
    let reference = match overrides.and_then(|m| m.get("reference")) {
        Some(v) => parse_observed_advance_entry(v, "observed_advance.reference")?,
        None => make_observed_advance_entry(
            tw_i64(8),
            TritRatio::new(tw_i64(1), tw_i64(4))?,
            TritRatio::new(tw_i64(3), tw_i64(4))?,
            "observed_advance.reference",
        )?,
    };
    let split_left = match overrides.and_then(|m| m.get("split_left")) {
        Some(v) => parse_observed_advance_entry(v, "observed_advance.split_left")?,
        None => make_observed_advance_entry(
            tw_i64(2),
            TritRatio::new(tw_i64(2), tw_i64(3))?,
            TritRatio::new(tw_i64(5), tw_i64(6))?,
            "observed_advance.split_left",
        )?,
    };
    let split_right = match overrides.and_then(|m| m.get("split_right")) {
        Some(v) => parse_observed_advance_entry(v, "observed_advance.split_right")?,
        None => make_observed_advance_entry(
            tw_i64(2),
            TritRatio::new(tw_i64(5), tw_i64(6))?,
            TritRatio::new(tw_i64(1), tw_i64(6))?,
            "observed_advance.split_right",
        )?,
    };
    let signed_control = match overrides.and_then(|m| m.get("signed_control")) {
        Some(v) => parse_observed_advance_entry(v, "observed_advance.signed_control")?,
        None => make_observed_advance_entry(
            TritWord::zero(),
            TritRatio::new(tw_i64(3), tw_i64(4))?,
            TritRatio::new(tw_i64(1), tw_i64(4))?,
            "observed_advance.signed_control",
        )?,
    };

    if reference.advance.sign() <= 0 {
        return Err(CoreError::ValueError(format!(
            "observed_advance.reference advance must be > 0, got {}",
            reference.advance
        )));
    }
    if split_left.phase_start != compared.phase_start {
        return Err(CoreError::ValueError(
            "split_left.phase_start must equal compared.phase_start".to_string(),
        ));
    }
    if split_left.phase_end != split_right.phase_start {
        return Err(CoreError::ValueError(
            "split_left.phase_end must equal split_right.phase_start".to_string(),
        ));
    }
    if split_right.phase_end != compared.phase_end {
        return Err(CoreError::ValueError(
            "split_right.phase_end must equal compared.phase_end".to_string(),
        ));
    }
    if split_left.winding.add(&split_right.winding) != compared.winding {
        return Err(CoreError::ValueError(
            "split_left.winding + split_right.winding must equal compared.winding".to_string(),
        ));
    }

    let split_sum = split_left.advance.add(&split_right.advance);
    if split_sum != compared.advance {
        return Err(CoreError::ValueError(format!(
            "observed advance additivity violated: {} != {}",
            split_sum, compared.advance
        )));
    }
    let ratio = compared.advance.checked_div(&reference.advance)?;
    let clipped = if signed_control.advance.sign() > 0 {
        signed_control.advance.clone()
    } else {
        TritRatio::zero()
    };

    Ok(ObservedAdvanceSummary {
        compared: compared.advance,
        reference: reference.advance,
        ratio,
        split_sum,
        clipped,
        signed: signed_control.advance,
    })
}

pub fn op_dec_temporal_si_bridge_bounds(
    inputs: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, CoreError> {
    let c_cuts = parse_strict_int_cuts(get_field(inputs, "compared_cuts")?, "compared_cuts", 2)?;
    let r_cuts = parse_strict_int_cuts(get_field(inputs, "ref_cuts")?, "ref_cuts", 2)?;
    let f_cs_bi = require_json_int(get_field(inputs, "f_cs_hz")?, "f_cs_hz")?;
    let cal_ref_bi = require_json_int(get_field(inputs, "cal_ref")?, "cal_ref")?;
    let fa = require_array(inputs, "field_a")?;
    let fb = require_array(inputs, "field_b")?;
    if fa.len() != 2 || fb.len() != 2 {
        return Err(CoreError::ValueError(
            "field_a and field_b must have 2 elements".to_string(),
        ));
    }
    let na_cal_bi = require_json_int(&fa[0], "na_cal")?;
    let na_val_bi = require_json_int(&fa[1], "na_val")?;
    let nb_cal_bi = require_json_int(&fb[0], "nb_cal")?;
    let nb_val_bi = require_json_int(&fb[1], "nb_val")?;
    if !f_cs_bi.is_positive()
        || !cal_ref_bi.is_positive()
        || !na_cal_bi.is_positive()
        || !nb_cal_bi.is_positive()
    {
        return Err(CoreError::ValueError(
            "f_cs_hz, cal_ref, na_cal, and nb_cal must be positive".to_string(),
        ));
    }
    if na_val_bi.is_negative() || nb_val_bi.is_negative() {
        return Err(CoreError::ValueError(
            "na_val and nb_val must be nonnegative".to_string(),
        ));
    }

    // Optional window, biases, directional RCD, and stipulated SI gains
    let (win_lo, win_hi) = match inputs.get("window") {
        Some(v) => parse_int_window(v, "window")?,
        None => (0, 30),
    };
    let compared_bias = match inputs.get("compared_bias") {
        Some(v) => parse_trit_pair(v, "compared_bias")?,
        None => TritRatio::new(TritWord::one(), tw_i64(4))?,
    };
    let ref_bias = match inputs.get("ref_bias") {
        Some(v) => parse_trit_pair(v, "ref_bias")?,
        None => TritRatio::new(TritWord::neg_one(), tw_i64(4))?,
    };

    let tw_rcd_rd = match inputs.get("rcd_rd") {
        Some(v) => {
            let bi = require_json_int(v, "rcd_rd")?;
            if !bi.is_positive() {
                return Err(CoreError::ValueError(format!(
                    "rcd_rd must be >= 1, got {}",
                    bi
                )));
            }
            TritWord::from_bigint(bi)
        }
        None => tw_i64(3),
    };
    let rcd_c_refs = match inputs.get("rcd_c_reflections") {
        Some(v) => parse_nonneg_bigint_list(v, "rcd_c_reflections")?,
        None => vec![BigInt::one(), BigInt::one()],
    };
    let rcd_r_refs = match inputs.get("rcd_r_reflections") {
        Some(v) => parse_nonneg_bigint_list(v, "rcd_r_reflections")?,
        None => vec![BigInt::from_i64(2), BigInt::from_i64(2)],
    };

    let a_c = match inputs.get("a_c") {
        Some(v) => parse_trit_pair(v, "a_c")?,
        None => TritRatio::one(),
    };
    let a_r = match inputs.get("a_r") {
        Some(v) => parse_trit_pair(v, "a_r")?,
        None => TritRatio::one(),
    };
    if a_c.sign() <= 0 || a_r.sign() <= 0 {
        return Err(CoreError::ValueError(
            "stipulated SI gains a_c and a_r must be positive".to_string(),
        ));
    }

    // 1. Half-open (u, v] filtering & anchor exclusion
    let tw_nc = count_post_anchor_in_half_open_window(&c_cuts, win_lo, win_hi, "compared_cuts")?;
    let tw_nr = count_post_anchor_in_half_open_window(&r_cuts, win_lo, win_hi, "ref_cuts")?;
    let tr_nc = TritRatio::new(tw_nc.clone(), TritWord::one())?;
    let tr_nr = TritRatio::new(tw_nr.clone(), TritWord::one())?;

    // 2. Cadence ratios, biases, directional RCD, stipulated SI gains & cross-field transfer
    let biz_cr = TritRatio::new(tw_nc.clone(), tw_nr.clone())?;
    let biz_rc = TritRatio::new(tw_nr.clone(), tw_nc.clone())?;
    if biz_cr.mul(&biz_rc) != TritRatio::one() {
        return Err(CoreError::ValueError(
            "cadence reciprocity biz_c|r * biz_r|c == 1 failed".to_string(),
        ));
    }

    let lag_fwd = TritRatio::new(tw_nc.sub(&tw_nr), TritWord::one())?
        .add(&compared_bias.sub(&ref_bias));
    let lag_rev = lag_fwd.neg();

    let mut tw_rcd_cr = tw_rcd_rd.clone();
    for bi in &rcd_c_refs {
        tw_rcd_cr = tw_rcd_cr.add(&TritWord::from_bigint(bi));
    }
    let mut tw_rcd_rc = tw_rcd_rd;
    for bi in &rcd_r_refs {
        tw_rcd_rc = tw_rcd_rc.add(&TritWord::from_bigint(bi));
    }

    let tr_fcs = TritRatio::new(TritWord::from_bigint(f_cs_bi), TritWord::one())?;
    let t_sec = tr_nr.mul(&a_r).checked_div(&tr_fcs)?;
    let nu_bar = tr_nc.mul(&a_c).checked_div(&t_sec)?;

    let tr_cal = TritRatio::new(TritWord::from_bigint(cal_ref_bi), TritWord::one())?;
    let tr_na_cal = TritRatio::new(TritWord::from_bigint(na_cal_bi), TritWord::one())?;
    let tr_na_val = TritRatio::new(TritWord::from_bigint(na_val_bi), TritWord::one())?;
    let pred_a = tr_cal.checked_div(&tr_na_cal)?.mul(&tr_na_val);
    let rel_a = pred_a.sub(&tr_cal).checked_div(&tr_cal)?;

    let tr_nb_cal = TritRatio::new(TritWord::from_bigint(nb_cal_bi), TritWord::one())?;
    let tr_nb_val = TritRatio::new(TritWord::from_bigint(nb_val_bi), TritWord::one())?;
    let pred_b = tr_cal.checked_div(&tr_nb_cal)?.mul(&tr_nb_val);
    let rel_b = pred_b.sub(&tr_cal).checked_div(&tr_cal)?;

    // 3. Cut-by-cut causal capacity-drop simulation & hostile disconnect rejection
    let causal_win = match inputs.get("causal_window") {
        Some(v) => parse_int_window(v, "causal_window")?,
        None => (0, 100),
    };
    let outer_plus = match inputs.get("causal_outer_plus") {
        Some(v) => parse_strict_int_cuts(v, "causal_outer_plus", 1)?,
        None => vec![16, 32, 48, 64, 80, 96],
    };
    let outer_minus = match inputs.get("causal_outer_minus") {
        Some(v) => parse_strict_int_cuts(v, "causal_outer_minus", 1)?,
        None => vec![15, 30, 45, 60, 75],
    };
    let cut_i = match inputs.get("intervention_cut") {
        Some(v) => parse_i64_elem(v, "intervention_cut")?,
        None => 40,
    };

    let baseline = step_cut40_causal_intervention(
        causal_win,
        &outer_plus,
        &outer_minus,
        cut_i,
        false,
        false,
    )?;
    let intervention = step_cut40_causal_intervention(
        causal_win,
        &outer_plus,
        &outer_minus,
        cut_i,
        true,
        false,
    )?;
    let disconnected = step_cut40_causal_intervention(
        causal_win,
        &outer_plus,
        &outer_minus,
        cut_i,
        true,
        true,
    )?;

    validate_causal_capacity_trace(&baseline, causal_win, &outer_plus, &outer_minus, cut_i, false)?;
    validate_causal_capacity_trace(
        &intervention,
        causal_win,
        &outer_plus,
        &outer_minus,
        cut_i,
        true,
    )?;
    let disconnect_rejected = validate_causal_capacity_trace(
        &disconnected,
        causal_win,
        &outer_plus,
        &outer_minus,
        cut_i,
        true,
    )
    .is_err();
    if !disconnect_rejected {
        return Err(CoreError::ValueError(
            "hostile disconnect_feedback trace must be rejected by replay validation".to_string(),
        ));
    }
    if disconnected.counts != baseline.counts || disconnected.ratio != baseline.ratio {
        return Err(CoreError::ValueError(
            "hostile disconnect_feedback trace must collapse back to baseline counts and ratio"
                .to_string(),
        ));
    }

    let mut common_prefix_through: Option<i64> = None;
    for ((rec_b, rec_i), rec_d) in baseline
        .records
        .iter()
        .zip(intervention.records.iter())
        .zip(disconnected.records.iter())
    {
        if rec_b == rec_i && rec_i == rec_d {
            common_prefix_through = Some(rec_b.cut);
        } else {
            break;
        }
    }
    let common_prefix_cut = match common_prefix_through {
        Some(k) if k == cut_i - 1 => k,
        other => {
            return Err(CoreError::ValueError(format!(
                "common_prefix_through mismatch: got {:?}, expected {}",
                other,
                cut_i - 1
            )));
        }
    };

    let mut first_divergent_cut: Option<i64> = None;
    for (rec_b, rec_i) in baseline.records.iter().zip(intervention.records.iter()) {
        let obs_b = observable_cut_tuple(rec_b);
        let obs_i = observable_cut_tuple(rec_i);
        if rec_b.cut <= cut_i {
            if obs_b != obs_i {
                return Err(CoreError::ValueError(format!(
                    "causal pre-intervention observable diverged at cut {} <= {}",
                    rec_b.cut, cut_i
                )));
            }
        } else if obs_b != obs_i && first_divergent_cut.is_none() {
            first_divergent_cut = Some(rec_b.cut);
        }
    }
    let first_div_cut = match first_divergent_cut {
        Some(k) if k > cut_i => k,
        _ => {
            return Err(CoreError::ValueError(
                "causal intervention must yield a strictly later observable divergence".to_string(),
            ));
        }
    };

    // 4. Observed-advance endpoint law A(W) = C(W) + phi_1 - phi_0
    let obs_adv = eval_observed_advance_block(inputs.get("observed_advance"))?;

    let mut out = BTreeMap::new();
    out.insert(
        "delta_bip_compared".to_string(),
        JsonValue::Int(tw_nc.to_bigint()),
    );
    out.insert("delta_bip_ref".to_string(), JsonValue::Int(tw_nr.to_bigint()));
    out.insert("biz_c_over_r".to_string(), trit_pair_json(&biz_cr));
    out.insert("biz_r_over_c".to_string(), trit_pair_json(&biz_rc));
    out.insert("lag_forward".to_string(), trit_pair_json(&lag_fwd));
    out.insert("lag_reverse".to_string(), trit_pair_json(&lag_rev));
    out.insert("T_seconds".to_string(), trit_pair_json(&t_sec));
    out.insert("nu_bar_hz".to_string(), trit_pair_json(&nu_bar));
    out.insert("transfer_A_pred".to_string(), trit_pair_json(&pred_a));
    out.insert("transfer_A_rel_resid".to_string(), trit_pair_json(&rel_a));
    out.insert("transfer_B_pred".to_string(), trit_pair_json(&pred_b));
    out.insert("transfer_B_rel_resid".to_string(), trit_pair_json(&rel_b));
    out.insert(
        "intervention_ratio_before".to_string(),
        trit_pair_json(&baseline.ratio),
    );
    out.insert(
        "intervention_ratio_after".to_string(),
        trit_pair_json(&intervention.ratio),
    );
    out.insert(
        "window".to_string(),
        JsonValue::Array(vec![int_json(win_lo), int_json(win_hi)]),
    );
    out.insert(
        "rcd_c_given_r".to_string(),
        JsonValue::Int(tw_rcd_cr.to_bigint()),
    );
    out.insert(
        "rcd_r_given_c".to_string(),
        JsonValue::Int(tw_rcd_rc.to_bigint()),
    );
    out.insert(
        "intervention_common_prefix_through".to_string(),
        int_json(common_prefix_cut),
    );
    out.insert(
        "intervention_first_divergent_cut".to_string(),
        int_json(first_div_cut),
    );
    out.insert(
        "intervention_counts_before".to_string(),
        JsonValue::Array(vec![
            int_json(baseline.counts.0),
            int_json(baseline.counts.1),
        ]),
    );
    out.insert(
        "intervention_counts_after".to_string(),
        JsonValue::Array(vec![
            int_json(intervention.counts.0),
            int_json(intervention.counts.1),
        ]),
    );
    out.insert(
        "intervention_disconnect_rejected".to_string(),
        JsonValue::Bool(disconnect_rejected),
    );
    out.insert(
        "observed_advance_compared".to_string(),
        trit_pair_json(&obs_adv.compared),
    );
    out.insert(
        "observed_advance_ref".to_string(),
        trit_pair_json(&obs_adv.reference),
    );
    out.insert(
        "observed_advance_ratio".to_string(),
        trit_pair_json(&obs_adv.ratio),
    );
    out.insert(
        "observed_advance_split_sum".to_string(),
        trit_pair_json(&obs_adv.split_sum),
    );
    out.insert(
        "observed_advance_clipped".to_string(),
        trit_pair_json(&obs_adv.clipped),
    );
    out.insert(
        "observed_advance_signed".to_string(),
        trit_pair_json(&obs_adv.signed),
    );
    Ok(JsonValue::Object(out))
}

// ---------------------------------------------------------------------------
// RC-038: dec_short_window_rcd_clipping
// ---------------------------------------------------------------------------

pub fn op_dec_short_window_rcd_clipping(
    inputs: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, CoreError> {
    let w_arr = require_array(inputs, "windows")?;
    if w_arr.is_empty() {
        return Err(CoreError::ValueError("windows must be non-empty".to_string()));
    }
    let mut windows = Vec::with_capacity(w_arr.len());
    for v in w_arr {
        let w = parse_i64_elem(v, "window")?;
        if w < 1 {
            return Err(CoreError::ValueError("window must be >= 1".to_string()));
        }
        windows.push(w);
    }
    let c3 = require_i64(inputs, "c3")?;
    let c_close = require_i64(inputs, "c_close")?;
    if c3 <= 0 || c_close <= 0 {
        return Err(CoreError::ValueError(
            "c3 and c_close must be positive".to_string(),
        ));
    }

    let supports: [(&str, i64); 3] = [("1:2", 9), ("3:3", 61), ("3:4", 137)];
    let mut records = Vec::with_capacity(supports.len() * windows.len());
    for &(fam, rd) in &supports {
        let c3_rd = checked_mul_i64(c3, rd, "RC-038 c3*RD")?;
        for &w in &windows {
            let rho_w = if rd < w { rd } else { w };
            let p_d = checked_mul_i64(c3, rho_w, "RC-038 p_D")?;
            let over = if rd > w {
                checked_sub_i64(rd, w, "RC-038 rd-w")?
            } else {
                0
            };
            let q_d = checked_mul_i64(c3, over, "RC-038 Q_D")?;
            let p_plus_q = checked_add_i64(p_d, q_d, "RC-038 p_D+Q_D")?;
            if p_plus_q != c3_rd {
                return Err(CoreError::ValueError(
                    "short-window conservation violated".to_string(),
                ));
            }
            let x_sh = if p_d > c_close {
                checked_sub_i64(p_d, c_close, "RC-038 X_shed")?
            } else {
                0
            };
            let mut rm = BTreeMap::new();
            rm.insert("support".to_string(), str_json(fam));
            rm.insert("RD".to_string(), int_json(rd));
            rm.insert("window".to_string(), int_json(w));
            rm.insert("rho_omega".to_string(), int_json(rho_w));
            rm.insert("p_D".to_string(), int_json(p_d));
            rm.insert("Q_D".to_string(), int_json(q_d));
            rm.insert("X_shed_vs_Cclose".to_string(), int_json(x_sh));
            records.push(JsonValue::Object(rm));
        }
    }

    let mut out = BTreeMap::new();
    out.insert("c3".to_string(), int_json(c3));
    out.insert("c_close".to_string(), int_json(c_close));
    out.insert("total_pairs".to_string(), int_json(records.len() as i64));
    out.insert("all_conserved".to_string(), int_json(1));
    out.insert("records".to_string(), JsonValue::Array(records));
    Ok(JsonValue::Object(out))
}

// ---------------------------------------------------------------------------
// RC-039: dec_hydrogen_shell_wavelet_step
// ---------------------------------------------------------------------------

pub fn op_dec_hydrogen_shell_wavelet_step(
    inputs: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, CoreError> {
    let tr_arr = require_array(inputs, "transitions")?;
    if tr_arr.is_empty() {
        return Err(CoreError::ValueError(
            "transitions must be non-empty".to_string(),
        ));
    }
    let mut rows_out = Vec::with_capacity(tr_arr.len());
    for item in tr_arr {
        let pair = match item {
            JsonValue::Array(v) if v.len() == 2 => v,
            _ => {
                return Err(CoreError::ValueError(
                    "transition must be [n, m]".to_string(),
                ))
            }
        };
        let n = parse_i64_elem(&pair[0], "n")?;
        let m = parse_i64_elem(&pair[1], "m")?;
        if n <= m || m < 1 {
            return Err(CoreError::ValueError(
                "require n > m >= 1 in shell transition".to_string(),
            ));
        }
        let m_sq = checked_mul_i64(m, m, "RC-039 m*m")?;
        let n_sq = checked_mul_i64(n, n, "RC-039 n*n")?;
        let m_base = checked_add_i64(m, 1, "RC-039 m+1")?;
        let m_base_sq = checked_mul_i64(m_base, m_base, "RC-039 (m+1)^2")?;
        let dp = &BigRat::from_i64_pair(1, m_sq)? - &BigRat::from_i64_pair(1, n_sq)?;
        let dp_base =
            &BigRat::from_i64_pair(1, m_sq)? - &BigRat::from_i64_pair(1, m_base_sq)?;
        let r_series = dp.checked_div(&dp_base)?;
        let lam_ratio = BigRat::one().checked_div(&r_series)?;
        let series_name = match m {
            1 => "Lyman".to_string(),
            2 => "Balmer".to_string(),
            3 => "Paschen".to_string(),
            other => format!("m{}", other),
        };
        let mut rm = BTreeMap::new();
        rm.insert("n".to_string(), int_json(n));
        rm.insert("m".to_string(), int_json(m));
        rm.insert("series".to_string(), str_json(&series_name));
        rm.insert("r_n_over_r1".to_string(), int_json(n_sq));
        rm.insert("r_m_over_r1".to_string(), int_json(m_sq));
        rm.insert("delta_P_hat".to_string(), pair_json(&dp));
        rm.insert("R_to_series_base".to_string(), pair_json(&r_series));
        rm.insert("wavelength_over_base".to_string(), pair_json(&lam_ratio));
        rows_out.push(JsonValue::Object(rm));
    }

    let mut out = BTreeMap::new();
    out.insert(
        "transition_count".to_string(),
        int_json(rows_out.len() as i64),
    );
    out.insert("transitions".to_string(), JsonValue::Array(rows_out));
    Ok(JsonValue::Object(out))
}

// ---------------------------------------------------------------------------
// RC-040: dec_solar_o0_boundary_audit
// ---------------------------------------------------------------------------

pub fn op_dec_solar_o0_boundary_audit(
    inputs: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, CoreError> {
    let recs = require_array(inputs, "records")?;
    if recs.len() != 3 {
        return Err(CoreError::ValueError(
            "records must have 3 O0 rows".to_string(),
        ));
    }
    let mut out_rows = Vec::with_capacity(3);
    for v in recs {
        let ro = require_obj(v, "solar_record")?;
        let rid = require_str(ro, "id")?;
        let ao_s = require_str(ro, "ao")?;
        let tg_s = require_str(ro, "target")?;
        let ao = parse_printed_rational(ao_s, false, false)?;
        let tg = parse_printed_rational(tg_s, false, false)?;
        if !tg.is_positive() {
            return Err(CoreError::ValueError(
                "solar target must be positive".to_string(),
            ));
        }
        let resid = &ao - &tg;
        let ape = (&resid.abs() * &BigRat::from_i64(100)).checked_div(&tg)?;
        let mut rm = BTreeMap::new();
        rm.insert("id".to_string(), str_json(rid));
        rm.insert("ao_exact".to_string(), pair_json(&ao));
        rm.insert("target_exact".to_string(), pair_json(&tg));
        rm.insert("residual_exact".to_string(), pair_json(&resid));
        rm.insert("abs_percent_error_exact".to_string(), pair_json(&ape));
        rm.insert(
            "abs_percent_error_7dp".to_string(),
            str_json(&format_fixed(&ape, 7)?),
        );
        out_rows.push(JsonValue::Object(rm));
    }

    let mut out = BTreeMap::new();
    out.insert("native_sadar_evaluated".to_string(), int_json(0));
    out.insert(
        "producer_gate_status".to_string(),
        str_json("HOLD_MISSING_NATIVE_SOLAR_PRODUCER"),
    );
    out.insert("records".to_string(), JsonValue::Array(out_rows));
    Ok(JsonValue::Object(out))
}

// ---------------------------------------------------------------------------
// RC-041: dec_run_tumble_q4_stepper
// ---------------------------------------------------------------------------

pub fn op_dec_run_tumble_q4_stepper(
    inputs: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, CoreError> {
    let ticks = require_i64(inputs, "ticks")?;
    let sat_lim = require_i64(inputs, "run_saturation_limit")?;
    let beta_a = require_i64(inputs, "beta_a")?;
    if ticks != 20 || sat_lim != 2 || beta_a != 5 {
        return Err(CoreError::ValueError(
            "canonical 20-tick run-tumble parameters required".to_string(),
        ));
    }

    let base_legs: [(usize, i64); 8] = [
        (0, 1),
        (1, 1),
        (2, -1),
        (3, 1),
        (0, -1),
        (1, -1),
        (2, 1),
        (3, -1),
    ];

    let mut h = [0i64; 4];
    let mut phase_counts = [0i64; 5];
    let mut octant_counts = [0i64; 8];
    let mut sum_q3 = 0i64;
    let mut sum_q4 = 0i64;
    let mut closure_at_16 = 0i64;

    for t in 1..=20usize {
        let leg_idx = ((t - 1) / 2) % base_legs.len();
        let (axis, sigma) = base_legs[leg_idx];
        h[axis] += sigma;
        let (x, y, z) = (h[0], h[1], h[2]);
        let q3 = x * x + y * y + z * z;
        let q4 = q3 + h[3] * h[3];
        let theta = (q3.rem_euclid(5)) as usize;
        let oc = octant_3d(x, y, z);
        phase_counts[theta] += 1;
        octant_counts[oc] += 1;
        sum_q3 += q3;
        sum_q4 += q4;
        if t == 16 && h == [0, 0, 0, 0] {
            closure_at_16 = 1;
        }
    }

    if closure_at_16 != 1 {
        return Err(CoreError::ValueError(
            "Q4 run-tumble walk failed closure at tick 16".to_string(),
        ));
    }

    let mut out = BTreeMap::new();
    out.insert("active_ticks".to_string(), int_json(ticks));
    out.insert("closure_at_tick_16".to_string(), int_json(closure_at_16));
    out.insert(
        "final_h4".to_string(),
        JsonValue::Array(h.iter().map(|&v| int_json(v)).collect()),
    );
    out.insert("sum_Q3".to_string(), int_json(sum_q3));
    out.insert("sum_Q4".to_string(), int_json(sum_q4));
    out.insert(
        "phase_counts".to_string(),
        JsonValue::Array(phase_counts.iter().map(|&v| int_json(v)).collect()),
    );
    out.insert(
        "octant_counts".to_string(),
        JsonValue::Array(octant_counts.iter().map(|&v| int_json(v)).collect()),
    );
    Ok(JsonValue::Object(out))
}

// ---------------------------------------------------------------------------
// RC-042: dec_lensing_ray_chiral_delta3
// ---------------------------------------------------------------------------

pub fn op_dec_lensing_ray_chiral_delta3(
    inputs: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, CoreError> {
    let shells = require_array(inputs, "shells")?;
    if shells.is_empty() {
        return Err(CoreError::ValueError("shells must be non-empty".to_string()));
    }
    let mut shell_out = Vec::with_capacity(shells.len());
    let mut flips_total = 0i64;
    let mut total_m = 0i64;
    let mut chi_state = 1i64;

    for v in shells {
        let so = require_obj(v, "shell")?;
        let k = require_i64(so, "k")?;
        let t0 = require_i64(so, "s_base")?;
        let c_x = require_i64(so, "c_cross")?;
        let flip = require_i64(so, "chiral_flip")?;
        let comp = require_i64(so, "comparator")?;
        if flip != 0 && flip != 1 {
            return Err(CoreError::ValueError(
                "chiral_flip must be 0 or 1".to_string(),
            ));
        }
        if flip == 1 {
            chi_state = -chi_state;
            flips_total = checked_add_i64(flips_total, 1, "RC-042 flips_total")?;
        }
        let tx = checked_add_i64(t0, c_x, "RC-042 T_cross")?;
        let dz = checked_sub_i64(tx, comp, "RC-042 Delta_Z")?;
        let sgn = if dz > 0 {
            1
        } else if dz < 0 {
            -1
        } else {
            0
        };
        let mag = checked_abs_i64(dz, "RC-042 delta3_m")?;
        total_m = checked_add_i64(total_m, mag, "RC-042 delta3_total_m")?;

        let mut sm = BTreeMap::new();
        sm.insert("k".to_string(), int_json(k));
        sm.insert("T0".to_string(), int_json(t0));
        sm.insert("C_cross".to_string(), int_json(c_x));
        sm.insert("T_cross".to_string(), int_json(tx));
        sm.insert("post_chi".to_string(), int_json(chi_state));
        sm.insert("Delta_Z".to_string(), int_json(dz));
        sm.insert("delta3_sgn".to_string(), int_json(sgn));
        sm.insert("delta3_m".to_string(), int_json(mag));
        shell_out.push(JsonValue::Object(sm));
    }

    let mut out = BTreeMap::new();
    out.insert("shell_count".to_string(), int_json(shell_out.len() as i64));
    out.insert("chiral_flips_total".to_string(), int_json(flips_total));
    out.insert("final_chirality".to_string(), int_json(chi_state));
    out.insert("delta3_total_m".to_string(), int_json(total_m));
    out.insert("target_quarantined_before_freeze".to_string(), int_json(1));
    out.insert("shells".to_string(), JsonValue::Array(shell_out));
    Ok(JsonValue::Object(out))
}

// ---------------------------------------------------------------------------
// RC-043: dec_cycle_shedding_exact_summary
// ---------------------------------------------------------------------------

pub fn op_dec_cycle_shedding_exact_summary(
    inputs: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, CoreError> {
    let eta = parse_rat_pair_field(inputs, "eta_ret")?;
    let gamma = parse_rat_pair_field(inputs, "gamma_span")?;
    let lam = parse_rat_pair_field(inputs, "lambda_reclose")?;
    let ticks = require_array(inputs, "ticks")?;
    if ticks.is_empty() {
        return Err(CoreError::ValueError("ticks must be non-empty".to_string()));
    }

    let one = BigRat::one();
    let one_minus_lam = &one - &lam;
    let mut prev_p = BigRat::zero();
    let mut sum_x = BigRat::zero();
    let mut sum_o = BigRat::zero();
    let mut sum_r = BigRat::zero();
    let mut steps_out = Vec::with_capacity(ticks.len());

    for (idx, v) in ticks.iter().enumerate() {
        let to = require_obj(v, "tick")?;
        let lead = parse_rat_pair_field(to, "lead")?;
        let lag = parse_rat_pair_field(to, "lag")?;
        let comp = parse_rat_pair_field(to, "comp")?;
        let span = (&lead - &lag).abs();
        let before = &(&eta * &prev_p) + &(&gamma * &span);
        let raw_exc = &before - &comp;
        let x_t = if raw_exc.is_positive() {
            raw_exc
        } else {
            BigRat::zero()
        };
        let p_t = &before - &x_t;
        let r_t = &lam * &x_t;
        let o_t = &one_minus_lam * &x_t;
        prev_p = p_t.clone();
        sum_x = &sum_x + &x_t;
        sum_o = &sum_o + &o_t;
        sum_r = &sum_r + &r_t;

        let mut sm = BTreeMap::new();
        sm.insert("tick".to_string(), int_json(idx as i64));
        sm.insert("span".to_string(), pair_json(&span));
        sm.insert("before_clip".to_string(), pair_json(&before));
        sm.insert("padar_burden".to_string(), pair_json(&p_t));
        sm.insert("shed_excess".to_string(), pair_json(&x_t));
        sm.insert("outward_O".to_string(), pair_json(&o_t));
        sm.insert("local_R".to_string(), pair_json(&r_t));
        steps_out.push(JsonValue::Object(sm));
    }

    let out_share = if sum_x.is_positive() {
        sum_o.checked_div(&sum_x)?
    } else {
        BigRat::zero()
    };
    let loc_share = if sum_x.is_positive() {
        sum_r.checked_div(&sum_x)?
    } else {
        BigRat::zero()
    };

    let mut out = BTreeMap::new();
    out.insert("tick_count".to_string(), int_json(steps_out.len() as i64));
    out.insert("total_shed_X".to_string(), pair_json(&sum_x));
    out.insert("total_outward_O".to_string(), pair_json(&sum_o));
    out.insert("total_local_R".to_string(), pair_json(&sum_r));
    out.insert("outward_share_on_shed".to_string(), pair_json(&out_share));
    out.insert("local_share_on_shed".to_string(), pair_json(&loc_share));
    out.insert("steps".to_string(), JsonValue::Array(steps_out));
    Ok(JsonValue::Object(out))
}

// ---------------------------------------------------------------------------
// RC-044: dec_coordinate_phase_3d_walk
// ---------------------------------------------------------------------------

const RC044_MAX_BETA_A: i64 = 10_000;

fn octant_3d_trit(dx: &TritWord, dy: &TritWord, dz: &TritWord, bit_order: &str) -> usize {
    if bit_order == "lsb_x" {
        (if dx.sign() < 0 { 1 } else { 0 })
            | (if dy.sign() < 0 { 2 } else { 0 })
            | (if dz.sign() < 0 { 4 } else { 0 })
    } else {
        (if dx.sign() < 0 { 4 } else { 0 })
            | (if dy.sign() < 0 { 2 } else { 0 })
            | (if dz.sign() < 0 { 1 } else { 0 })
    }
}

pub fn op_dec_coordinate_phase_3d_walk(
    inputs: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, CoreError> {
    let pts_arr = require_array(inputs, "points")?;
    let beta_bi = require_json_int(get_field(inputs, "beta_a")?, "beta_a")?;
    if pts_arr.len() < 2 {
        return Err(CoreError::ValueError(format!(
            "points must contain at least 2 points, got {}",
            pts_arr.len()
        )));
    }
    let beta_a = beta_bi
        .to_i64()
        .filter(|&b| (1..=RC044_MAX_BETA_A).contains(&b))
        .ok_or_else(|| {
            CoreError::ValueError(format!(
                "beta_a must be in 1..={}, got {}",
                RC044_MAX_BETA_A, beta_bi
            ))
        })?;

    let bit_order: &str = match inputs.get("octant_bit_order") {
        None => "msb_x",
        Some(JsonValue::Str(s)) => match s.as_str() {
            "msb_x" => "msb_x",
            "lsb_x" => "lsb_x",
            other => {
                return Err(CoreError::ValueError(format!(
                    "octant_bit_order must be 'msb_x' or 'lsb_x', got {:?}",
                    other
                )));
            }
        },
        Some(other) => {
            return Err(CoreError::TypeError(format!(
                "octant_bit_order must be a string, got {}",
                other.type_name()
            )));
        }
    };

    let mut pts: Vec<(TritWord, TritWord, TritWord)> = Vec::with_capacity(pts_arr.len());
    for (idx, v) in pts_arr.iter().enumerate() {
        let arr = match v {
            JsonValue::Array(a) => a,
            other => {
                return Err(CoreError::TypeError(format!(
                    "points[{}] must be a JSON array, got {}",
                    idx,
                    other.type_name()
                )));
            }
        };
        if arr.len() != 3 {
            return Err(CoreError::ValueError(format!(
                "points[{}] must have 3 ints, got {}",
                idx,
                arr.len()
            )));
        }
        let x = TritWord::from_bigint(require_json_int(&arr[0], &format!("points[{}][0]", idx))?);
        let y = TritWord::from_bigint(require_json_int(&arr[1], &format!("points[{}][1]", idx))?);
        let z = TritWord::from_bigint(require_json_int(&arr[2], &format!("points[{}][2]", idx))?);
        pts.push((x, y, z));
    }

    let n_steps = pts.len() - 1;
    let beta_u = beta_a as usize;
    let tw_n_steps = tw_i64(n_steps as i64);
    let tw_beta_a = tw_i64(beta_a);
    let tw_eight = tw_i64(8);
    let tw_one = TritWord::one();

    let mut phase_counts_tw = vec![TritWord::zero(); beta_u];
    let mut octant_counts_tw = vec![TritWord::zero(); 8];
    let mut q_vals_tw = Vec::with_capacity(n_steps);
    let mut sum_dx2 = TritWord::zero();
    let mut sum_dy2 = TritWord::zero();
    let mut sum_dz2 = TritWord::zero();
    let mut sum_q = TritWord::zero();

    for i in 0..n_steps {
        let dx = pts[i + 1].0.sub(&pts[i].0);
        let dy = pts[i + 1].1.sub(&pts[i].1);
        let dz = pts[i + 1].2.sub(&pts[i].2);
        let dx2 = dx.mul(&dx);
        let dy2 = dy.mul(&dy);
        let dz2 = dz.mul(&dz);
        let q_i = dx2.add(&dy2).add(&dz2);
        sum_dx2 = sum_dx2.add(&dx2);
        sum_dy2 = sum_dy2.add(&dy2);
        sum_dz2 = sum_dz2.add(&dz2);
        sum_q = sum_q.add(&q_i);
        let (_, th_tw) = q_i.divmod_floor(&tw_beta_a)?;
        let th = th_tw
            .to_bigint()
            .to_i64()
            .ok_or_else(|| CoreError::ValueError("phase residue exceeds i64".to_string()))?
            as usize;
        let oc = octant_3d_trit(&dx, &dy, &dz, bit_order);
        q_vals_tw.push(q_i);
        phase_counts_tw[th] = phase_counts_tw[th].add(&tw_one);
        octant_counts_tw[oc] = octant_counts_tw[oc].add(&tw_one);
    }

    if sum_q.sign() <= 0 {
        return Err(CoreError::ValueError(
            "sum_Q must be positive for axis ratios R_x, R_y, R_z".to_string(),
        ));
    }

    let (base_oct_tw, rem_oct_tw) = tw_n_steps.divmod_floor(&tw_eight)?;
    let rem_oct_u = rem_oct_tw
        .to_bigint()
        .to_i64()
        .ok_or_else(|| CoreError::ValueError("octant remainder exceeds i64".to_string()))?
        as usize;
    let mut dz_oct_tw = Vec::with_capacity(8);
    let mut sum_dz_oct = TritWord::zero();
    let mut m_oct_tw = TritWord::zero();
    for q in 0..8usize {
        let comp_q = if q < rem_oct_u {
            base_oct_tw.add(&tw_one)
        } else {
            base_oct_tw.clone()
        };
        let dz_q = comp_q.sub(&octant_counts_tw[q]);
        sum_dz_oct = sum_dz_oct.add(&dz_q);
        m_oct_tw = m_oct_tw.add(&dz_q.abs_word());
        dz_oct_tw.push(dz_q);
    }
    if sum_dz_oct.sign() != 0 {
        return Err(CoreError::ValueError(
            "octant delta_3 comparator failed count conservation".to_string(),
        ));
    }

    let (base_th_tw, rem_th_tw) = tw_n_steps.divmod_floor(&tw_beta_a)?;
    let rem_th_u = rem_th_tw
        .to_bigint()
        .to_i64()
        .ok_or_else(|| CoreError::ValueError("phase remainder exceeds i64".to_string()))?
        as usize;
    let mut dz_th_tw = Vec::with_capacity(beta_u);
    let mut sum_dz_th = TritWord::zero();
    let mut m_th_tw = TritWord::zero();
    for th in 0..beta_u {
        let comp_th = if th < rem_th_u {
            base_th_tw.add(&tw_one)
        } else {
            base_th_tw.clone()
        };
        let dz_t = comp_th.sub(&phase_counts_tw[th]);
        sum_dz_th = sum_dz_th.add(&dz_t);
        m_th_tw = m_th_tw.add(&dz_t.abs_word());
        dz_th_tw.push(dz_t);
    }
    if sum_dz_th.sign() != 0 {
        return Err(CoreError::ValueError(
            "phase delta_3 comparator failed count conservation".to_string(),
        ));
    }

    let r_q = TritRatio::new(sum_q.clone(), tw_n_steps)?;
    let r_x = TritRatio::new(sum_dx2, sum_q.clone())?;
    let r_y = TritRatio::new(sum_dy2, sum_q.clone())?;
    let r_z = TritRatio::new(sum_dz2, sum_q.clone())?;
    if r_x.add(&r_y).add(&r_z) != TritRatio::one() {
        return Err(CoreError::ValueError(
            "axis ratios R_x + R_y + R_z must sum to 1".to_string(),
        ));
    }

    let mut out = BTreeMap::new();
    out.insert("step_count".to_string(), int_json(n_steps as i64));
    out.insert(
        "Q_values".to_string(),
        JsonValue::Array(
            q_vals_tw
                .iter()
                .map(|v| JsonValue::Int(v.to_bigint()))
                .collect(),
        ),
    );
    out.insert("sum_Q".to_string(), JsonValue::Int(sum_q.to_bigint()));
    out.insert("R_Q_ratio".to_string(), trit_pair_json(&r_q));
    out.insert("R_x_ratio".to_string(), trit_pair_json(&r_x));
    out.insert("R_y_ratio".to_string(), trit_pair_json(&r_y));
    out.insert("R_z_ratio".to_string(), trit_pair_json(&r_z));
    out.insert(
        "phase_counts".to_string(),
        JsonValue::Array(
            phase_counts_tw
                .iter()
                .map(|v| JsonValue::Int(v.to_bigint()))
                .collect(),
        ),
    );
    out.insert(
        "phase_DeltaZ".to_string(),
        JsonValue::Array(
            dz_th_tw
                .iter()
                .map(|v| JsonValue::Int(v.to_bigint()))
                .collect(),
        ),
    );
    out.insert(
        "phase_delta3_M".to_string(),
        JsonValue::Int(m_th_tw.to_bigint()),
    );
    out.insert("octant_bit_order".to_string(), str_json(bit_order));
    out.insert(
        "octant_counts".to_string(),
        JsonValue::Array(
            octant_counts_tw
                .iter()
                .map(|v| JsonValue::Int(v.to_bigint()))
                .collect(),
        ),
    );
    out.insert(
        "octant_DeltaZ".to_string(),
        JsonValue::Array(
            dz_oct_tw
                .iter()
                .map(|v| JsonValue::Int(v.to_bigint()))
                .collect(),
        ),
    );
    out.insert(
        "octant_delta3_M".to_string(),
        JsonValue::Int(m_oct_tw.to_bigint()),
    );
    Ok(JsonValue::Object(out))
}

fn validate_coord0_support_spec(spec: &str) -> Result<(i64, i64, i64, i64), CoreError> {
    let (core_part, enc_part) = spec.split_once("::").ok_or_else(|| {
        CoreError::ValueError(format!("invalid support spec {:?}", spec))
    })?;
    let parts: Vec<&str> = core_part.split(':').collect();
    if parts.len() != 3 {
        return Err(CoreError::ValueError(format!(
            "support core must have a:b:c count-basis format, got {:?}",
            spec
        )));
    }
    let parse_part_i64 = |tok: &str| -> Result<i64, CoreError> {
        parse_exact_int_str(tok, false)?
            .to_i64()
            .ok_or_else(|| CoreError::ValueError(format!("support token {:?} exceeds i64", tok)))
    };
    let a_tritrio = parse_part_i64(parts[0])?;
    let b_tetratrio = parse_part_i64(parts[1])?;
    let c_dimon = parse_part_i64(parts[2])?;
    let enclosure = parse_part_i64(enc_part)?;
    if a_tritrio < 0 || b_tetratrio < 0 || c_dimon < 0 {
        return Err(CoreError::ValueError(format!(
            "non-negative count-basis exponents required in {:?}",
            spec
        )));
    }
    let basis_sum = checked_add_i64(
        checked_add_i64(a_tritrio, b_tetratrio, "a+b")?,
        c_dimon,
        "a+b+c",
    )?;
    if basis_sum < 1 {
        return Err(CoreError::ValueError(format!(
            "empty count-basis support forbidden in {:?}",
            spec
        )));
    }
    if enclosure < 6 || enclosure % 2 != 0 {
        return Err(CoreError::ValueError(format!(
            "even enclosure >= 6 required in {:?}",
            spec
        )));
    }
    Ok((a_tritrio, b_tetratrio, c_dimon, enclosure))
}

fn parse_printed_trit_ratio(token: &str) -> Result<TritRatio, CoreError> {
    let q = parse_printed_rational(token, false, false)?;
    TritRatio::new(TritWord::from_bigint(q.num()), TritWord::from_bigint(q.den()))
}

pub fn op_dec_fractal_shell_wavelet_atlas(
    inputs: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, CoreError> {
    if let Some(bad_val) = inputs.get("invalid_support_spec") {
        let bad_spec = match bad_val {
            JsonValue::Str(s) => s.as_str(),
            other => {
                return Err(CoreError::TypeError(format!(
                    "invalid_support_spec must be a string, got {}",
                    other.type_name()
                )));
            }
        };
        validate_coord0_support_spec(bad_spec)?;
    }

    let q4_steps = require_i64(inputs, "q4_walk_steps")?;
    if !(1..=16).contains(&q4_steps) {
        return Err(CoreError::ValueError(format!(
            "q4_walk_steps must be in 1..=16, got {}",
            q4_steps
        )));
    }

    let balmer_arr = require_array(inputs, "balmer_upper_shells")?;
    if balmer_arr.is_empty() {
        return Err(CoreError::ValueError(
            "balmer_upper_shells must be non-empty".to_string(),
        ));
    }
    let mut balmer_shells: Vec<i64> = Vec::with_capacity(balmer_arr.len());
    for v in balmer_arr {
        let sh = parse_i64_elem(v, "balmer_upper_shell")?;
        if !(3..=64).contains(&sh) {
            return Err(CoreError::ValueError(format!(
                "balmer_upper_shell must be in 3..=64, got {}",
                sh
            )));
        }
        balmer_shells.push(sh);
    }

    let enc_l = require_i64(inputs, "coord0_enclosure")?;
    if !(6..=64).contains(&enc_l) || enc_l % 2 != 0 {
        return Err(CoreError::ValueError(format!(
            "coord0_enclosure must be even in 6..=64, got {}",
            enc_l
        )));
    }

    let win_arr = require_array(inputs, "wavelet_windows")?;
    if win_arr.is_empty() {
        return Err(CoreError::ValueError(
            "wavelet_windows must be non-empty".to_string(),
        ));
    }
    let mut windows: Vec<(i64, i64)> = Vec::with_capacity(win_arr.len());
    for (idx, item) in win_arr.iter().enumerate() {
        let pair = match item {
            JsonValue::Array(a) => a,
            other => {
                return Err(CoreError::TypeError(format!(
                    "wavelet_windows[{}] must be an array, got {}",
                    idx,
                    other.type_name()
                )));
            }
        };
        if pair.len() != 2 {
            return Err(CoreError::ValueError(format!(
                "wavelet_windows[{}] must have length 2",
                idx
            )));
        }
        let ws = parse_i64_elem(&pair[0], "window_start")?;
        let we = parse_i64_elem(&pair[1], "window_end")?;
        if ws < 0 || ws >= we || we > 1024 {
            return Err(CoreError::ValueError(format!(
                "invalid wavelet window bounds [{}, {}]",
                ws, we
            )));
        }
        windows.push((ws, we));
    }

    let gal_obj = require_obj(get_field(inputs, "galactic_sample")?, "galactic_sample")?;
    let gal_name = require_str(gal_obj, "Gal")?;
    if gal_name.is_empty() {
        return Err(CoreError::ValueError(
            "galactic_sample.Gal must be non-empty".to_string(),
        ));
    }
    let r_gal_s = require_str(gal_obj, "r")?;
    let v_gas_s = require_str(gal_obj, "V_gas")?;
    let v_disk_s = require_str(gal_obj, "V_disk")?;
    let v_bul_s = require_str(gal_obj, "V_bul")?;
    let r_gal = parse_printed_trit_ratio(r_gal_s)?;
    let v_gas = parse_printed_trit_ratio(v_gas_s)?;
    let v_disk = parse_printed_trit_ratio(v_disk_s)?;
    let v_bul = parse_printed_trit_ratio(v_bul_s)?;
    if r_gal.sign() <= 0 {
        return Err(CoreError::ValueError(
            "galactic_sample.r must be positive".to_string(),
        ));
    }

    // 1. Exact 64-state non-backtracking Q4 Markov kernel (v in 0..16, anc_slot in 0..4)
    let mut state_probs: Vec<TritRatio> = vec![TritRatio::zero(); 64];
    let q_init = TritRatio::from_i64_pair(1, 4)?;
    for slot in 0usize..4usize {
        state_probs[((1usize << slot) << 2) | slot] = q_init.clone();
    }
    let q_step = TritRatio::from_i64_pair(1, 3)?;
    for _step in 1..q4_steps {
        let mut nxt: Vec<TritRatio> = vec![TritRatio::zero(); 64];
        for idx in 0usize..64usize {
            if state_probs[idx].sign() == 0 {
                continue;
            }
            let v = idx >> 2;
            let anc = idx & 3;
            let contrib = state_probs[idx].mul(&q_step);
            for j in 0usize..4usize {
                if j != anc {
                    let nxt_idx = ((v ^ (1usize << j)) << 2) | j;
                    nxt[nxt_idx] = nxt[nxt_idx].add(&contrib);
                }
            }
        }
        state_probs = nxt;
    }

    let mut shell_dist: Vec<TritRatio> = vec![TritRatio::zero(); 5];
    let mut total_mass = TritRatio::zero();
    for v in 0usize..16usize {
        let dh = POPCOUNT_4BIT[v] as usize;
        let mut v_mass = TritRatio::zero();
        for anc in 0usize..4usize {
            v_mass = v_mass.add(&state_probs[(v << 2) | anc]);
        }
        shell_dist[dh] = shell_dist[dh].add(&v_mass);
        total_mass = total_mass.add(&v_mass);
    }
    if total_mass != TritRatio::one() {
        return Err(CoreError::ValueError(
            "Q4 Markov state mass must sum to 1".to_string(),
        ));
    }

    // 2. Canonical Main App. B count-basis 1:0:0::L (Tritrio) vs 1:1:0::L (Tritrio::Tetratrio)
    let c100 = validate_coord0_support_spec(&format!("1:0:0::{}", enc_l))?;
    let c110 = validate_coord0_support_spec(&format!("1:1:0::{}", enc_l))?;
    let c101 = validate_coord0_support_spec(&format!("1:0:1::{}", enc_l))?;
    if c100 != (1, 0, 0, enc_l) || c110 != (1, 1, 0, enc_l) || c101 != (1, 0, 1, enc_l) {
        return Err(CoreError::ValueError(
            "unexpected canonical count-basis support decode".to_string(),
        ));
    }
    let bad_111_rejected = validate_coord0_support_spec("1:1:1").is_err();
    if !bad_111_rejected {
        return Err(CoreError::ValueError(
            "malformed 1:1:1 spec must fail closed".to_string(),
        ));
    }

    let pi_12 = 4i64;
    let rd_12 = checked_add_i64(checked_mul_i64(2, pi_12, "2*pi_12")?, 1, "rd_12")?;
    let pi_p = 30i64;
    let rd_p = checked_add_i64(checked_mul_i64(2, pi_p, "2*pi_p")?, 1, "rd_p")?;
    let pi_n = 68i64;
    let rd_n = checked_add_i64(checked_mul_i64(2, pi_n, "2*pi_n")?, 1, "rd_n")?;
    let rd_fuse = checked_add_i64(checked_add_i64(pi_p, 1, "pi_p+1")?, pi_n, "rd_fuse")?;
    let rho_p = rd_p.min(enc_l);
    let pd_p = checked_mul_i64(3, rho_p, "pd_p")?;
    let qd_p = checked_mul_i64(3, checked_sub_i64(rd_p, rho_p, "rd_p-rho_p")?, "qd_p")?;
    let rho_n = rd_n.min(enc_l);
    let pd_fuse_sum = checked_add_i64(pd_p, checked_mul_i64(3, rho_n, "3*rho_n")?, "pd_fuse_sum")?;

    let protium_counter_beat =
        TritRatio::from_i64_pair(rd_p, checked_sub_i64(rd_p, rd_12, "rd_p-rd_12")?)?;
    let deuterium_counter_beat =
        TritRatio::from_i64_pair(rd_n, checked_sub_i64(rd_n, rd_p, "rd_n-rd_p")?)?;
    let protium_co_beat =
        TritRatio::from_i64_pair(rd_p, checked_add_i64(rd_p, rd_12, "rd_p+rd_12")?)?;
    let deuterium_co_beat =
        TritRatio::from_i64_pair(rd_n, checked_add_i64(rd_n, rd_p, "rd_n+rd_p")?)?;

    // Computed 50-microslot 9 -> 61 -> 137 Q4 x mu impedance rotor (single source of truth)
    let (rotor_endo, rotor_exo, _) = run_q4_mu_impedance_rotor(rd_12, rd_p)?;
    let (rotor_visible, rotor_missing, _) = run_q4_mu_impedance_rotor(rd_p, rd_n)?;
    let rotor_microslots = checked_add_i64(rotor_endo, rotor_exo, "rotor_microslots")?;
    let rotor_microslots_2 = checked_add_i64(rotor_visible, rotor_missing, "rotor_microslots_2")?;
    if rotor_microslots != rotor_microslots_2 {
        return Err(CoreError::ValueError(
            "rotor microslot conservation mismatch across 9->61 and 61->137 legs".to_string(),
        ));
    }
    if checked_add_i64(rotor_endo, rotor_visible, "rotor_sum")? != 32 {
        return Err(CoreError::ValueError(
            "rotor endo + visible must match |E(Q4)| = 32".to_string(),
        ));
    }

    // 3. Optical Balmer normalized transitions (m = 2) and limit 9/5
    let tr_quarter = TritRatio::from_i64_pair(1, 4)?;
    let balmer_base = TritRatio::from_i64_pair(5, 36)?;
    let mut balmer_deltas: Vec<JsonValue> = Vec::with_capacity(balmer_shells.len());
    let mut balmer_ratios: Vec<JsonValue> = Vec::with_capacity(balmer_shells.len());
    for &n_hi in &balmer_shells {
        let n_sq = checked_mul_i64(n_hi, n_hi, "balmer n_hi^2")?;
        let d_p = tr_quarter.sub(&TritRatio::from_i64_pair(1, n_sq)?);
        let r_b = d_p.checked_div(&balmer_base)?;
        balmer_deltas.push(trit_pair_json(&d_p));
        balmer_ratios.push(trit_pair_json(&r_b));
    }
    let balmer_limit = tr_quarter.checked_div(&balmer_base)?;

    // 4. Localized DuonWaveletPacket overlap deduplication (closed integer tick windows [ws, we])
    //    & opposing-chiral cancellation driven by clipped pressure pd_p
    let mut raw_bip_sum = 0i64;
    let mut dedup_set: BTreeSet<i64> = BTreeSet::new();
    for &(ws, we) in &windows {
        let span = checked_add_i64(checked_sub_i64(we, ws, "win span")?, 1, "win len")?;
        raw_bip_sum = checked_add_i64(raw_bip_sum, span, "raw_bip_sum")?;
        for tick in ws..=we {
            dedup_set.insert(tick);
        }
    }
    let dedup_ticks_json: Vec<JsonValue> = dedup_set.iter().map(|&t| int_json(t)).collect();
    let dedup_count = dedup_set.len() as i64;

    let open_duon = ChiralPair4::from_lanes(TRIT_DWELL, TRIT_HINGE)?;
    let seated_duad = ChiralPair4::from_lanes(TRIT_ALPHA, TRIT_HINGE)?;
    let opposing_flipped = seated_duad.chiral_flip();
    let net_propagating = tw_i64(checked_add_i64(
        checked_mul_i64(pd_p, seated_duad.net_charge() as i64, "pd_p*q1")?,
        checked_mul_i64(pd_p, opposing_flipped.net_charge() as i64, "pd_p*q2")?,
        "net_propagating",
    )?);
    let net_prop_ratio = TritRatio::new(net_propagating, TritWord::one())?;
    let retained_standing_pressure = checked_add_i64(pd_p, pd_p, "retained_standing_pressure")?;

    // 5. Concentric fractal rank r = 3 G0 radial-ring sample evaluation (pure TritRatio)
    let half_tr = TritRatio::from_i64_pair(1, 2)?;
    let seven_tenths_tr = TritRatio::from_i64_pair(7, 10)?;
    let eight_tr = TritRatio::from_i64_pair(8, 1)?;
    let u_bar_tr = v_gas
        .mul(&v_gas)
        .add(&half_tr.mul(&v_disk.mul(&v_disk)))
        .add(&seven_tenths_tr.mul(&v_bul.mul(&v_bul)));
    let abs_sum_tr = v_gas
        .abs_ratio()
        .add(&v_disk.abs_ratio())
        .add(&v_bul.abs_ratio());
    let u_ao_tr = u_bar_tr.add(&eight_tr.mul(&r_gal.mul(&abs_sum_tr)));

    let pd_12_9 = 3i64 * rd_12.min(9);
    let ring_gap_x = (pd_12_9 - 24).max(0);
    let pd_12_6 = 3i64 * rd_12.min(6);
    let ring_seat_x = (pd_12_6 - 18).max(0);

    let mut r0 = BTreeMap::new();
    r0.insert("rank_r".to_string(), int_json(0));
    r0.insert("scale_domain".to_string(), str_json("atomic_hyperfine_and_balmer"));
    r0.insert("data_class".to_string(), str_json("D0"));
    r0.insert(
        "gate_status".to_string(),
        str_json("HOLD_UNCALIBRATED_Q4_SPIN_MULTIPLET_MAP"),
    );
    r0.insert(
        "primary_exact_ratio".to_string(),
        trit_pair_json(&deuterium_counter_beat),
    );

    let mut r1 = BTreeMap::new();
    r1.insert("rank_r".to_string(), int_json(1));
    r1.insert(
        "scale_domain".to_string(),
        str_json("planetary_ring_commensurability"),
    );
    r1.insert("data_class".to_string(), str_json("D0"));
    r1.insert(
        "gate_status".to_string(),
        str_json("DECLARED_RING_RESONANCE_MODEL"),
    );
    r1.insert("gap_X_shedding".to_string(), int_json(ring_gap_x));
    r1.insert("seated_X_shedding".to_string(), int_json(ring_seat_x));

    let mut r2 = BTreeMap::new();
    r2.insert("rank_r".to_string(), int_json(2));
    r2.insert(
        "scale_domain".to_string(),
        str_json("stellar_shell_comparator_gate"),
    );
    r2.insert("data_class".to_string(), str_json("O0"));
    r2.insert(
        "gate_status".to_string(),
        str_json("HOLD_MISSING_NATIVE_SOLAR_PRODUCER"),
    );
    r2.insert("native_sadar_evaluated".to_string(), int_json(0));

    let mut r3 = BTreeMap::new();
    r3.insert("rank_r".to_string(), int_json(3));
    r3.insert(
        "scale_domain".to_string(),
        str_json("galactic_radial_shell_G0"),
    );
    r3.insert("data_class".to_string(), str_json("G0"));
    r3.insert(
        "gate_status".to_string(),
        str_json("RETAINED_RADIAL_SHELL_DIAGNOSTIC"),
    );
    r3.insert("Gal".to_string(), str_json(gal_name));
    r3.insert("U_bar_exact".to_string(), trit_pair_json(&u_bar_tr));
    r3.insert("U_AO_exact".to_string(), trit_pair_json(&u_ao_tr));

    let mut out = BTreeMap::new();
    out.insert("q4_walk_steps".to_string(), int_json(q4_steps));
    out.insert(
        "q4_shell_distribution".to_string(),
        JsonValue::Array(shell_dist.iter().map(trit_pair_json).collect()),
    );
    out.insert("q4_antipode_arrival".to_string(), trit_pair_json(&shell_dist[4]));
    out.insert(
        "q4_square_face_reclosure".to_string(),
        trit_pair_json(&shell_dist[0]),
    );
    out.insert("coord0_enclosure".to_string(), int_json(enc_l));
    out.insert(
        "invalid_1_1_1_rejected".to_string(),
        JsonValue::Bool(bad_111_rejected),
    );
    out.insert("protium_RD".to_string(), int_json(rd_p));
    out.insert("neutron_RD".to_string(), int_json(rd_n));
    out.insert("deuterium_fused_RD".to_string(), int_json(rd_fuse));
    out.insert("protium_PD_clipped".to_string(), int_json(pd_p));
    out.insert("protium_QD_overhang".to_string(), int_json(qd_p));
    out.insert("deuterium_PD_sum_clipped".to_string(), int_json(pd_fuse_sum));
    out.insert(
        "protium_counter_chiral_beat".to_string(),
        trit_pair_json(&protium_counter_beat),
    );
    out.insert(
        "deuterium_counter_chiral_beat".to_string(),
        trit_pair_json(&deuterium_counter_beat),
    );
    out.insert(
        "protium_co_chiral_beat".to_string(),
        trit_pair_json(&protium_co_beat),
    );
    out.insert(
        "deuterium_co_chiral_beat".to_string(),
        trit_pair_json(&deuterium_co_beat),
    );
    out.insert("rotor_microslots".to_string(), int_json(rotor_microslots));
    out.insert("rotor_endo_slots".to_string(), int_json(rotor_endo));
    out.insert("rotor_exo_slots".to_string(), int_json(rotor_exo));
    out.insert("rotor_visible_slots".to_string(), int_json(rotor_visible));
    out.insert("rotor_missing_slots".to_string(), int_json(rotor_missing));
    out.insert(
        "rotor_endo_plus_visible".to_string(),
        int_json(rotor_endo + rotor_visible),
    );
    out.insert(
        "coord0_hold_gate".to_string(),
        str_json("HOLD_UNCALIBRATED_Q4_SPIN_MULTIPLET_MAP"),
    );
    out.insert("balmer_deltas".to_string(), JsonValue::Array(balmer_deltas));
    out.insert("balmer_ratios".to_string(), JsonValue::Array(balmer_ratios));
    out.insert("balmer_series_limit".to_string(), trit_pair_json(&balmer_limit));
    out.insert("wavelet_raw_bip_sum".to_string(), int_json(raw_bip_sum));
    out.insert("wavelet_dedup_bip_count".to_string(), int_json(dedup_count));
    out.insert("wavelet_dedup_ticks".to_string(), JsonValue::Array(dedup_ticks_json));
    out.insert(
        "wavelet_open_duon_has_hinge".to_string(),
        JsonValue::Bool(open_duon.has_hinge()),
    );
    out.insert(
        "wavelet_seated_duad_has_hinge".to_string(),
        JsonValue::Bool(seated_duad.has_hinge()),
    );
    out.insert(
        "wavelet_opposing_net_current".to_string(),
        trit_pair_json(&net_prop_ratio),
    );
    out.insert(
        "wavelet_retained_standing_pressure".to_string(),
        int_json(retained_standing_pressure),
    );
    out.insert(
        "fractal_ranks".to_string(),
        JsonValue::Array(vec![
            JsonValue::Object(r0),
            JsonValue::Object(r1),
            JsonValue::Object(r2),
            JsonValue::Object(r3),
        ]),
    );
    Ok(JsonValue::Object(out))
}
