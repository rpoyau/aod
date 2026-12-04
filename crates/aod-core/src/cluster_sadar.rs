//! Scale-invariant cluster SADAR, two-channel shed duad (`E_2^+-`) & open-duon
//! (`E_2^0`) wavelet packets, `1:2` shell kick/reflection/chiral-flip/unseated-pass,
//! Coord-0 H/D/T shell ladders & maser gates, `3:4 -> 3:3` decay & stability,
//! rank `r=1..2` planetary-ring / star-system orbital seating, and multi-`1:2`
//! heavy-metal FRG & Awareness shells (`RC-047`..`RC-052`).
//!
//! Pure `std`-only, zero-float, zero-`unsafe` arbitrary-precision exact arithmetic.

use std::collections::{BTreeMap, BTreeSet};

use crate::bigint::BigInt;
use crate::bigrat::BigRat;
use crate::json::JsonValue;
use crate::numeric::{
    format_fixed, parse_canonical_rational_pair, parse_exact_int_str, parse_printed_rational,
};
use crate::sadar_sim::run_q4_mu_impedance_rotor;
use crate::sha256::sha256_hex;
use crate::ternary::{ChiralPair4, TritWord, TRIT_ALPHA, TRIT_DWELL, TRIT_HINGE, TRIT_OMEGA};
use crate::CoreError;

const TAU_ROTOR_MICROSLOTS: i64 = 50;
const TAU_ROTOR_CAP_4D: i64 = 200;

fn int_json(v: i64) -> JsonValue {
    JsonValue::Int(BigInt::from_i64(v))
}

fn str_json(s: &str) -> JsonValue {
    JsonValue::Str(s.to_string())
}

fn pair_json(q: &BigRat) -> JsonValue {
    let [n, d] = q.canonical_pair();
    JsonValue::Array(vec![JsonValue::Str(n), JsonValue::Str(d)])
}

fn require_field<'a>(
    obj: &'a BTreeMap<String, JsonValue>,
    key: &str,
) -> Result<&'a JsonValue, CoreError> {
    obj.get(key)
        .ok_or_else(|| CoreError::ValueError(format!("missing required input field {:?}", key)))
}

fn require_i64(obj: &BTreeMap<String, JsonValue>, key: &str) -> Result<i64, CoreError> {
    match require_field(obj, key)? {
        JsonValue::Int(i) => i
            .to_i64()
            .ok_or_else(|| CoreError::ValueError(format!("{} exceeds i64", key))),
        other => Err(CoreError::TypeError(format!(
            "{} must be exact int, got {}",
            key,
            other.type_name()
        ))),
    }
}

fn require_str<'a>(obj: &'a BTreeMap<String, JsonValue>, key: &str) -> Result<&'a str, CoreError> {
    match require_field(obj, key)? {
        JsonValue::Str(s) => Ok(s.as_str()),
        other => Err(CoreError::TypeError(format!(
            "{} must be string, got {}",
            key,
            other.type_name()
        ))),
    }
}

fn require_array<'a>(
    obj: &'a BTreeMap<String, JsonValue>,
    key: &str,
) -> Result<&'a [JsonValue], CoreError> {
    match require_field(obj, key)? {
        JsonValue::Array(v) => Ok(v.as_slice()),
        other => Err(CoreError::TypeError(format!(
            "{} must be array, got {}",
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
            "{} must be object, got {}",
            name,
            other.type_name()
        ))),
    }
}

fn parse_rat_pair_field(
    obj: &BTreeMap<String, JsonValue>,
    key: &str,
) -> Result<BigRat, CoreError> {
    let arr = require_array(obj, key)?;
    if arr.len() != 2 {
        return Err(CoreError::ValueError(format!(
            "{} must be 2-element canonical rational pair",
            key
        )));
    }
    let n_s = match &arr[0] {
        JsonValue::Str(s) => s.as_str(),
        _ => {
            return Err(CoreError::TypeError(format!(
                "{}[0] must be decimal string",
                key
            )))
        }
    };
    let d_s = match &arr[1] {
        JsonValue::Str(s) => s.as_str(),
        _ => {
            return Err(CoreError::TypeError(format!(
                "{}[1] must be decimal string",
                key
            )))
        }
    };
    parse_canonical_rational_pair(n_s, d_s)
}

fn is_perfect_square_bigint(n: &BigInt) -> Result<bool, CoreError> {
    if n.is_negative() {
        return Ok(false);
    }
    if n.is_zero() {
        return Ok(true);
    }
    let mut lo = BigInt::one();
    let mut hi = n.clone();
    let two = BigInt::from_i64(2);
    while lo <= hi {
        let (mid, _) = (&lo + &hi).div_rem_euclid(&two)?;
        let sq = &mid * &mid;
        if sq == *n {
            return Ok(true);
        }
        if sq < *n {
            lo = &mid + &BigInt::one();
        } else {
            hi = &mid - &BigInt::one();
        }
    }
    Ok(false)
}

fn validate_coord0_support_spec(spec: &str) -> Result<(i64, i64, i64, i64), CoreError> {
    let split: Vec<&str> = spec.split("::").collect();
    if split.len() != 2 {
        return Err(CoreError::ValueError(format!(
            "support spec must have a:b:c::L format, got {:?}",
            spec
        )));
    }
    let parts: Vec<&str> = split[0].split(':').collect();
    if parts.len() != 3 {
        return Err(CoreError::ValueError(format!(
            "support core must have a:b:c count-basis format, got {:?}",
            spec
        )));
    }
    let parse_p = |tok: &str| -> Result<i64, CoreError> {
        parse_exact_int_str(tok, false)?
            .to_i64()
            .ok_or_else(|| CoreError::ValueError(format!("token {:?} exceeds i64", tok)))
    };
    let a = parse_p(parts[0])?;
    let b = parse_p(parts[1])?;
    let c = parse_p(parts[2])?;
    let l = parse_p(split[1])?;
    if a < 0 || b < 0 || c < 0 || a + b + c < 1 || l < 6 || l % 2 != 0 {
        return Err(CoreError::ValueError(format!(
            "invalid support spec {:?}",
            spec
        )));
    }
    Ok((a, b, c, l))
}

fn validate_coord0_seat_decl(
    decl: &str,
    expected_z: i64,
    expected_a: i64,
    expected_l: i64,
    expected_outer_seats: i64,
) -> Result<(), CoreError> {
    if !decl.starts_with("0|-::") || !decl.ends_with('>') {
        return Err(CoreError::ValueError(format!(
            "invalid coord0_seat_decl {:?}",
            decl
        )));
    }
    let body = &decl["0|-::".len()..decl.len() - 1];
    let split: Vec<&str> = body.splitn(2, '<').collect();
    if split.len() != 2 {
        return Err(CoreError::ValueError(format!(
            "missing '<...>' in coord0_seat_decl {:?}",
            decl
        )));
    }
    let head_parts: Vec<&str> = split[0].split(':').collect();
    if head_parts.len() != 4 {
        return Err(CoreError::ValueError(format!(
            "coord0_seat_decl head must have Z:A:c:L, got {:?}",
            decl
        )));
    }
    let parse_p = |tok: &str| -> Result<i64, CoreError> {
        parse_exact_int_str(tok, false)?
            .to_i64()
            .ok_or_else(|| CoreError::ValueError(format!("token {:?} exceeds i64", tok)))
    };
    let z_v = parse_p(head_parts[0])?;
    let a_v = parse_p(head_parts[1])?;
    let coord_v = parse_p(head_parts[2])?;
    let l_v = parse_p(head_parts[3])?;
    if z_v != expected_z || a_v != expected_a || coord_v != 0 || l_v != expected_l {
        return Err(CoreError::ValueError(format!(
            "coord0_seat_decl {:?} mismatches Z={}, A={}, coord=0, L={}",
            decl, expected_z, expected_a, expected_l
        )));
    }
    let (sa, sb, sc, sl) = validate_coord0_support_spec(split[1])?;
    if (sa, sb, sc, sl) != (expected_outer_seats, 0, expected_outer_seats, expected_l) {
        return Err(CoreError::ValueError(format!(
            "Coord-0 seat spec must be <{}:0:{}::{}>, got <{}>",
            expected_outer_seats, expected_outer_seats, expected_l, split[1]
        )));
    }
    Ok(())
}

type CrossingLedgerTuple = (
    Vec<JsonValue>,
    Vec<JsonValue>,
    i64,
    i64,
    i64,
    i64,
    i64,
    i64,
    String,
    JsonValue,
);

fn parse_crossing_ledger(
    raw_crossings: Option<&JsonValue>,
    raw_return_ids: Option<&JsonValue>,
    raw_walk_steps: Option<&JsonValue>,
    normal_orientation: &str,
    active_trit_count: i64,
    active_cuts: Option<&BTreeSet<i64>>,
    expected_lineage_id: Option<&str>,
    prior_origin_established: i64,
    raw_return_paths: Option<&JsonValue>,
) -> Result<CrossingLedgerTuple, CoreError> {
    if normal_orientation != "outward" && normal_orientation != "inward" {
        return Err(CoreError::ValueError(format!(
            "normal_orientation must be 'outward' or 'inward', got {:?}",
            normal_orientation
        )));
    }
    if active_trit_count < 1 {
        return Err(CoreError::ValueError(
            "active_trit_count must be >= 1".to_string(),
        ));
    }
    if prior_origin_established != 0 && prior_origin_established != 1 {
        return Err(CoreError::ValueError(
            "prior_origin_established must be 0 or 1".to_string(),
        ));
    }
    let mut expected_lin: Option<String> = match expected_lineage_id {
        None => None,
        Some(s) if !s.is_empty() => Some(s.to_string()),
        Some(_) => {
            return Err(CoreError::ValueError(
                "lineage_id must be non-empty".to_string(),
            ))
        }
    };
    let expected_paths: Option<Vec<String>> = match raw_return_paths {
        None | Some(JsonValue::Null) => None,
        Some(JsonValue::Array(arr)) => {
            let mut v = Vec::with_capacity(arr.len());
            for pv in arr {
                match pv {
                    JsonValue::Str(s) if !s.is_empty() => v.push(s.clone()),
                    _ => {
                        return Err(CoreError::ValueError(
                            "certified_return_path must be non-empty string".to_string(),
                        ))
                    }
                }
            }
            Some(v)
        }
        Some(other) => {
            return Err(CoreError::TypeError(format!(
                "certified_return_paths must be array, got {}",
                other.type_name()
            )))
        }
    };
    let empty_arr: [JsonValue; 0] = [];
    let cross_slice: &[JsonValue] = match raw_crossings {
        None => &empty_arr,
        Some(JsonValue::Array(v)) => v.as_slice(),
        Some(other) => {
            return Err(CoreError::TypeError(format!(
                "crossings must be array, got {}",
                other.type_name()
            )))
        }
    };
    let ret_slice: &[JsonValue] = match raw_return_ids {
        None => &empty_arr,
        Some(JsonValue::Array(v)) => v.as_slice(),
        Some(other) => {
            return Err(CoreError::TypeError(format!(
                "certified_return_ids must be array, got {}",
                other.type_name()
            )))
        }
    };
    let steps_slice: &[JsonValue] = match raw_walk_steps {
        None => &empty_arr,
        Some(JsonValue::Array(v)) => v.as_slice(),
        Some(other) => {
            return Err(CoreError::TypeError(format!(
                "walk_steps must be array, got {}",
                other.type_name()
            )))
        }
    };

    let mut norm_crossings = Vec::with_capacity(cross_slice.len());
    let mut declared_crossings: Vec<(i64, String, i64, i64)> =
        Vec::with_capacity(cross_slice.len());
    let mut inward = 0i64;
    let mut outward = 0i64;
    let mut prev_cut = -1i64;
    for entry_v in cross_slice {
        let entry = require_obj(entry_v, "crossing")?;
        let cut = require_i64(entry, "cut")?;
        let edge = require_str(entry, "edge")?;
        let c_dir = require_str(entry, "crossing_dir")?;
        let chi_mu = require_i64(entry, "chi_mu")?;
        let lin_id = require_str(entry, "lineage_id")?;
        let trit = require_i64(entry, "trit")?;
        if cut < 0 || cut > 4096 || cut < prev_cut {
            return Err(CoreError::ValueError(format!(
                "crossing cuts must be monotonic in [0,4096], got {} after {}",
                cut, prev_cut
            )));
        }
        if let Some(cuts) = active_cuts {
            if !cuts.contains(&cut) {
                return Err(CoreError::ValueError(format!(
                    "crossing cut {} lies outside packet tick_intervals",
                    cut
                )));
            }
        }
        if edge.is_empty() || lin_id.is_empty() {
            return Err(CoreError::ValueError(
                "crossing edge and lineage_id must be non-empty".to_string(),
            ));
        }
        match &expected_lin {
            None => expected_lin = Some(lin_id.to_string()),
            Some(exp) if exp != lin_id => {
                return Err(CoreError::ValueError(format!(
                    "crossing lineage_id {:?} mismatches {:?} within window",
                    lin_id, exp
                )))
            }
            _ => {}
        }
        if c_dir != "inward" && c_dir != "outward" {
            return Err(CoreError::ValueError(format!(
                "crossing_dir must be 'inward' or 'outward', got {:?}",
                c_dir
            )));
        }
        if chi_mu != -1 && chi_mu != 1 {
            return Err(CoreError::ValueError(
                "crossing chi_mu must be +1 (AO) or -1 (OA)".to_string(),
            ));
        }
        if trit != -1 && trit != 0 && trit != 1 {
            return Err(CoreError::ValueError(
                "crossing trit must be in {-1, 0, +1}".to_string(),
            ));
        }
        prev_cut = cut;
        let outward_sign = if c_dir == "inward" {
            inward += 1;
            -1i64
        } else {
            outward += 1;
            1i64
        };
        let reported_sign = if normal_orientation == "outward" {
            outward_sign
        } else {
            -outward_sign
        };
        declared_crossings.push((cut, c_dir.to_string(), chi_mu, trit));
        let pres = if chi_mu == 1 { "AO" } else { "OA" };
        let mut cm = BTreeMap::new();
        cm.insert("cut".to_string(), int_json(cut));
        cm.insert("edge".to_string(), str_json(edge));
        cm.insert("crossing_dir".to_string(), str_json(c_dir));
        cm.insert("reported_sign".to_string(), int_json(reported_sign));
        cm.insert("chi_mu".to_string(), int_json(chi_mu));
        cm.insert("hinge_presentation".to_string(), str_json(pres));
        cm.insert("lineage_id".to_string(), str_json(lin_id));
        cm.insert("trit".to_string(), int_json(trit));
        norm_crossings.push(JsonValue::Object(cm));
    }

    let mut ret_ids = Vec::with_capacity(ret_slice.len());
    let mut ret_strings = Vec::with_capacity(ret_slice.len());
    let mut seen_rets = BTreeSet::new();
    for rv in ret_slice {
        let s = match rv {
            JsonValue::Str(s) if !s.is_empty() => s.as_str(),
            _ => {
                return Err(CoreError::ValueError(
                    "certified_return_id must be non-empty string".to_string(),
                ))
            }
        };
        if !seen_rets.insert(s.to_string()) {
            return Err(CoreError::ValueError(format!(
                "duplicate certified_return_id {:?}",
                s
            )));
        }
        ret_strings.push(s.to_string());
        ret_ids.push(str_json(s));
    }

    let (hinge_flips, final_pres) = if steps_slice.is_empty() {
        if inward != 0 || outward != 0 || !ret_strings.is_empty() {
            return Err(CoreError::ValueError(
                "non-empty crossings or certified_return_ids require non-empty walk_steps witness"
                    .to_string(),
            ));
        }
        if let Some(ref ep) = expected_paths {
            if !ep.is_empty() {
                return Err(CoreError::ValueError(
                    "non-empty certified_return_paths require non-empty walk_steps witness"
                        .to_string(),
                ));
            }
        }
        (0i64, "AO".to_string())
    } else {
        let first_step = require_obj(&steps_slice[0], "walk_step")?;
        let start_v = require_i64(first_step, "v_from")?;
        let mut prev_inside = require_i64(first_step, "was_inside")?;
        let mut prev_chi = require_i64(first_step, "chi_mu")?;
        if !(0..=15).contains(&start_v)
            || (prev_inside != 0 && prev_inside != 1)
            || (prev_chi != -1 && prev_chi != 1)
        {
            return Err(CoreError::ValueError(
                "invalid initial walk_step".to_string(),
            ));
        }
        let mut prev_v = start_v;
        let mut cycle_start_v = start_v;
        let mut win_chi: Option<i64> = None;
        let mut prev_step_cut = -1i64;
        let mut prev_in_win = false;
        let mut phase_legs = 0i64;
        let mut leg_stage = 0i64;
        let mut outbound_trit = 0i64;
        let mut cycle_steps: Vec<String> = Vec::new();
        let mut visited_region = prev_inside == 1;
        let mut hflips = 0i64;
        let mut walk_in = 0i64;
        let mut walk_out = 0i64;
        let mut step_crossings: Vec<(i64, String, i64, i64)> = Vec::new();
        let mut derived_certs = Vec::new();
        let mut derived_paths: Vec<String> = Vec::new();

        for sv in steps_slice {
            let step = require_obj(sv, "walk_step")?;
            match step.get("lineage_id") {
                None | Some(JsonValue::Null) => {}
                Some(JsonValue::Str(s_lin)) if !s_lin.is_empty() => match &expected_lin {
                    None => expected_lin = Some(s_lin.clone()),
                    Some(exp) if exp != s_lin => {
                        return Err(CoreError::ValueError(format!(
                            "walk_step lineage_id {:?} mismatches {:?} within window",
                            s_lin, exp
                        )))
                    }
                    _ => {}
                },
                Some(_) => {
                    return Err(CoreError::ValueError(
                        "walk_step lineage_id must be non-empty string".to_string(),
                    ))
                }
            }
            let s_cut = require_i64(step, "cut")?;
            let vf = require_i64(step, "v_from")?;
            let vt = require_i64(step, "v_to")?;
            let role = require_str(step, "role")?;
            let s_chi = require_i64(step, "chi_mu")?;
            let was_in = require_i64(step, "was_inside")?;
            let in_after = require_i64(step, "inside_after")?;
            if s_cut <= prev_step_cut || !(0..=4096).contains(&s_cut) {
                return Err(CoreError::ValueError(format!(
                    "walk_step cut must strictly increase, got {}",
                    s_cut
                )));
            }
            if vf != prev_v || !(0..=15).contains(&vt) {
                return Err(CoreError::ValueError(format!(
                    "walk_step continuity broken at cut {}: {} != {}",
                    s_cut, vf, prev_v
                )));
            }
            if (was_in != 0 && was_in != 1) || (in_after != 0 && in_after != 1) {
                return Err(CoreError::ValueError(
                    "invalid walk_step was_inside or inside_after".to_string(),
                ));
            }
            if was_in != prev_inside {
                return Err(CoreError::ValueError(format!(
                    "walk_step boundary-membership continuity broken at cut {}: was_inside {} != {}",
                    s_cut, was_in, prev_inside
                )));
            }
            if role != "+1" && role != "0_H" && role != "-1" && role != "0_D" {
                return Err(CoreError::ValueError(format!(
                    "invalid walk_step role {:?}",
                    role
                )));
            }
            if s_chi != -1 && s_chi != 1 {
                return Err(CoreError::ValueError(
                    "invalid walk_step chi_mu".to_string(),
                ));
            }
            if role == "0_D" {
                if vt != vf {
                    return Err(CoreError::ValueError(
                        "0_D dwell step must keep Q4 vertex fixed".to_string(),
                    ));
                }
            } else if ((vf ^ vt) as u32).count_ones() != 1 {
                return Err(CoreError::ValueError(format!(
                    "walk_step {}->{} must be Hamming-1 on Q4",
                    vf, vt
                )));
            }
            let in_win = active_cuts.map_or(true, |cuts| cuts.contains(&s_cut));
            if s_chi != prev_chi {
                if role != "0_H" {
                    return Err(CoreError::ValueError(
                        "branch-order chi_mu flip requires 0_H hinge traversal".to_string(),
                    ));
                }
                if in_win {
                    hflips += 1;
                }
                prev_chi = s_chi;
            }
            let step_trit = if role == "+1" {
                1i64
            } else if role == "-1" {
                -1i64
            } else {
                0i64
            };
            if in_win {
                if prev_in_win {
                    if let Some(cuts) = active_cuts {
                        if ((prev_step_cut + 1)..s_cut).any(|k| !cuts.contains(&k)) {
                            cycle_start_v = vf;
                            phase_legs = 0;
                            leg_stage = 0;
                            outbound_trit = 0;
                            cycle_steps.clear();
                            visited_region = prev_inside == 1;
                        }
                    }
                }
                win_chi = Some(s_chi);
                if prev_inside == 0 && in_after == 1 {
                    walk_in += 1;
                    step_crossings.push((s_cut, "inward".to_string(), s_chi, step_trit));
                } else if prev_inside == 1 && in_after == 0 {
                    walk_out += 1;
                    step_crossings.push((s_cut, "outward".to_string(), s_chi, step_trit));
                }
                if prev_inside == 1 || in_after == 1 {
                    visited_region = true;
                }
                cycle_steps.push(format!("{}>{}:{}@{}", vf, vt, role, s_chi));
                if role == "+1" || role == "-1" {
                    phase_legs += 1;
                    if leg_stage == 0 {
                        outbound_trit = step_trit;
                        leg_stage = 1;
                    } else if leg_stage == 2 && step_trit == -outbound_trit {
                        leg_stage = 3;
                    }
                } else if role == "0_H" && leg_stage == 1 {
                    leg_stage = 2;
                }
                if vt == cycle_start_v
                    && (role == "+1" || role == "-1")
                    && leg_stage == 3
                    && phase_legs >= 2
                {
                    if visited_region {
                        let pres = if s_chi == 1 { "AO" } else { "OA" };
                        derived_certs.push(format!(
                            "cert@k{}:v{:02}:legs{}:{}",
                            s_cut, cycle_start_v, phase_legs, pres
                        ));
                        derived_paths.push(cycle_steps.join(";"));
                    }
                    phase_legs = 0;
                    leg_stage = 0;
                    outbound_trit = 0;
                    cycle_steps.clear();
                    visited_region = in_after == 1;
                }
            } else {
                cycle_start_v = vt;
                phase_legs = 0;
                leg_stage = 0;
                outbound_trit = 0;
                cycle_steps.clear();
                visited_region = in_after == 1;
            }
            prev_inside = in_after;
            prev_v = vt;
            prev_step_cut = s_cut;
            prev_in_win = in_win;
        }
        if walk_in != inward || walk_out != outward || declared_crossings != step_crossings {
            return Err(CoreError::ValueError(format!(
                "declared crossings {:?} mismatch in-window walk_steps crossings {:?}",
                declared_crossings, step_crossings
            )));
        }
        if ret_strings != derived_certs {
            return Err(CoreError::ValueError(format!(
                "certified_return_ids {:?} mismatch in-window walk-derived certificates {:?}",
                ret_strings, derived_certs
            )));
        }
        if let Some(ref ep) = expected_paths {
            if ep != &derived_paths {
                return Err(CoreError::ValueError(format!(
                    "certified_return_paths {:?} mismatch in-window walk trajectories {:?}",
                    ep, derived_paths
                )));
            }
        }
        let fp = match win_chi {
            Some(-1) => "OA",
            _ => "AO",
        };
        (hflips, fp.to_string())
    };

    let signed_net = if normal_orientation == "outward" {
        outward - inward
    } else {
        inward - outward
    };
    let total_cross = inward + outward;
    let raw_ret_cnt = ret_ids.len() as i64;
    let bip_cnt = if prior_origin_established == 1 {
        raw_ret_cnt
    } else {
        (raw_ret_cnt - 1).max(0)
    };
    let rate_json = if bip_cnt >= 1 {
        pair_json(&BigRat::from_i64_pair(active_trit_count, bip_cnt)?)
    } else {
        JsonValue::Null
    };
    Ok((
        norm_crossings,
        ret_ids,
        inward,
        outward,
        signed_net,
        total_cross,
        bip_cnt,
        hinge_flips,
        final_pres,
        rate_json,
    ))
}

fn run_committed_edge_passivity_audit(
    tag: &str,
    carrier_count: i64,
    steps: i64,
    sensor_threshold: u32,
) -> Result<JsonValue, CoreError> {
    if carrier_count < 1 || steps < 1 || sensor_threshold > 4 {
        return Err(CoreError::ValueError(
            "invalid passivity parameters".to_string(),
        ));
    }

    let replay = |trace_enabled: bool| -> (Vec<u8>, i64, i64, i64) {
        let mut buf = String::new();
        let mut sensor_in = 0i64;
        let mut sensor_out = 0i64;
        let mut sensor_bips = 0i64;
        for cid in 0..carrier_count {
            let mut v = (cid & 15) as u32;
            let mut anc = (cid & 3) as u32;
            let chi_mu = if cid % 2 == 0 { 1i64 } else { -1i64 };
            let mut prev_inside = v.count_ones() >= sensor_threshold;
            let mut visited_sensor = prev_inside;
            let start_v = v;
            let mut phase_legs = 0i64;
            let mut hinge_seen = false;
            for k in 1..=steps {
                let slot = ((cid + k) % 3) as usize;
                let mut avail = [0u32; 3];
                let mut ai = 0usize;
                for bit in 0..4u32 {
                    if bit != anc {
                        avail[ai] = bit;
                        ai += 1;
                    }
                }
                let edge_bit = avail[slot];
                let v_next = v ^ (1u32 << edge_bit);
                let role = if k % 3 == 1 {
                    "+1"
                } else if k % 3 == 2 {
                    "0_H"
                } else {
                    "-1"
                };
                let pres = if chi_mu > 0 { "AO" } else { "OA" };
                buf.push_str(&format!(
                    "{}|k={}|c={}|v={:02}->e{}->{:02}|role={}|chi={}\n",
                    tag, k, cid, v, edge_bit, v_next, role, pres
                ));
                if trace_enabled {
                    let was_inside = prev_inside;
                    let now_inside = v_next.count_ones() >= sensor_threshold;
                    if !was_inside && now_inside {
                        sensor_in += 1;
                    } else if was_inside && !now_inside {
                        sensor_out += 1;
                    }
                    if now_inside {
                        visited_sensor = true;
                    }
                    prev_inside = now_inside;
                    if role == "0_H" {
                        hinge_seen = true;
                    } else {
                        phase_legs += 1;
                    }
                    if v_next == start_v && phase_legs >= 2 && hinge_seen {
                        if visited_sensor {
                            sensor_bips += 1;
                        }
                        phase_legs = 0;
                        hinge_seen = false;
                        visited_sensor = now_inside;
                    }
                }
                anc = edge_bit;
                v = v_next;
            }
        }
        (buf.into_bytes(), sensor_in, sensor_out, sensor_bips)
    };

    let (bytes_on, s_in, s_out, s_bips) = replay(true);
    let (bytes_off, _, _, _) = replay(false);
    let sha_on = sha256_hex(&bytes_on);
    let sha_off = sha256_hex(&bytes_off);
    if bytes_on != bytes_off || sha_on != sha_off {
        return Err(CoreError::ValueError(
            "passive sensor tracing altered committed edge stream!".to_string(),
        ));
    }

    let mut pm = BTreeMap::new();
    pm.insert(
        "committed_edge_count".to_string(),
        int_json(carrier_count * steps),
    );
    pm.insert(
        "committed_edge_bytes".to_string(),
        int_json(bytes_on.len() as i64),
    );
    pm.insert(
        "committed_edges_trace_on_sha256".to_string(),
        str_json(&sha_on),
    );
    pm.insert(
        "committed_edges_trace_off_sha256".to_string(),
        str_json(&sha_off),
    );
    pm.insert("byte_for_byte_identical".to_string(), int_json(1));
    pm.insert("traced_sensor_inward".to_string(), int_json(s_in));
    pm.insert("traced_sensor_outward".to_string(), int_json(s_out));
    pm.insert(
        "traced_sensor_signed_net_outward".to_string(),
        int_json(s_out - s_in),
    );
    pm.insert("traced_sensor_bips".to_string(), int_json(s_bips));
    Ok(JsonValue::Object(pm))
}

// ---------------------------------------------------------------------------
// RC-047: dec_all_scale_duon_wavelet_packets
// ---------------------------------------------------------------------------

pub fn op_dec_all_scale_duon_wavelet_packets(
    inputs: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, CoreError> {
    let raw_pkts = require_array(inputs, "packets")?;
    if raw_pkts.is_empty() {
        return Err(CoreError::ValueError(
            "packets must be non-empty".to_string(),
        ));
    }

    let mut out_pkts = Vec::with_capacity(raw_pkts.len());
    let mut all_hinges = 1i64;
    let mut all_ratios = 1i64;
    let mut seated_duad_count = 0i64;
    let mut open_duon_count = 0i64;

    for v in raw_pkts {
        let item = require_obj(v, "packet")?;
        let rank = require_i64(item, "rank")?;
        if !(0..=8).contains(&rank) {
            return Err(CoreError::ValueError(format!("rank out of range: {}", rank)));
        }
        let seat_mode = require_str(item, "seat_mode")?;
        if seat_mode != "seated_duad" && seat_mode != "open_duon" {
            return Err(CoreError::ValueError(format!(
                "invalid seat_mode {:?}",
                seat_mode
            )));
        }
        let syms = require_str(item, "symbols")?;
        let iv_raw = require_array(item, "tick_intervals")?;
        if iv_raw.is_empty() {
            return Err(CoreError::ValueError(
                "tick_intervals must be non-empty".to_string(),
            ));
        }
        let c3 = require_i64(item, "c3")?;
        let c_close = require_i64(item, "c_close")?;
        let p_stand_unit = require_i64(item, "p_pair_standing")?;
        let chi_a = require_i64(item, "chi_a")?;
        let chi_b = require_i64(item, "chi_b")?;
        let scale_factor = require_i64(item, "scale_factor")?;
        if c3 <= 0 || c_close <= 0 || p_stand_unit <= 0 || scale_factor <= 0 {
            return Err(CoreError::ValueError(
                "positive parameters required".to_string(),
            ));
        }
        if chi_a != -1 && chi_a != 1 {
            return Err(CoreError::ValueError(
                "chi_a must be -1 or +1".to_string(),
            ));
        }

        let w_raw = TritWord::from_symbols(syms, true)?;
        if w_raw.hinge_count() < 1 {
            return Err(CoreError::ValueError(
                "packet symbols must contain at least one structural 0_H hinge".to_string(),
            ));
        }
        let (w_burned, sensor_seated, unseated_pass) = if seat_mode == "seated_duad" {
            if chi_b != -chi_a {
                return Err(CoreError::ValueError(
                    "seated_duad requires chi_b == -chi_a".to_string(),
                ));
            }
            let wb = w_raw.burn_contiguous_dwell(false);
            if wb.to_symbols(true).len() <= wb.hinge_count() {
                return Err(CoreError::ValueError(
                    "seated_duad must retain at least one non-hinge phase trit".to_string(),
                ));
            }
            let lane = if chi_a > 0 { TRIT_ALPHA } else { TRIT_OMEGA };
            let seat_cp = ChiralPair4::from_lanes(lane, TRIT_HINGE)?;
            if !seat_cp.has_hinge() || i64::from(seat_cp.chiral_flip().net_charge()) != chi_b {
                return Err(CoreError::ValueError(
                    "seated_duad ChiralPair4 check failed".to_string(),
                ));
            }
            seated_duad_count += 1;
            (wb, 1i64, 0i64)
        } else {
            if chi_b != 0 {
                return Err(CoreError::ValueError(
                    "open_duon requires chi_b == 0".to_string(),
                ));
            }
            let wb = w_raw.burn_contiguous_dwell(true);
            if wb.dwell_count() < 1 {
                return Err(CoreError::ValueError(
                    "open_duon must retain at least one 0_D witness alongside 0_H".to_string(),
                ));
            }
            if wb.to_symbols(true).len() <= wb.hinge_count() + wb.dwell_count() {
                return Err(CoreError::ValueError(
                    "open_duon must retain at least one non-hinge phase trit alongside 0_D and 0_H"
                        .to_string(),
                ));
            }
            let seat_cp = ChiralPair4::from_lanes(TRIT_DWELL, TRIT_HINGE)?;
            if !seat_cp.has_hinge() || seat_cp.net_charge() != 0 {
                return Err(CoreError::ValueError(
                    "open_duon ChiralPair4 check failed".to_string(),
                ));
            }
            open_duon_count += 1;
            (wb, 0i64, 1i64)
        };

        let hinge_ok = if w_burned.hinge_count() == w_raw.hinge_count() && !w_burned.hinge_mask().is_zero() {
            1i64
        } else {
            return Err(CoreError::ValueError(
                "0_H hinge barrier lost under dwell reduction".to_string(),
            ));
        };
        let dwell_burned = (w_raw.dwell_count() - w_burned.dwell_count()) as i64;
        if hinge_ok != 1 {
            all_hinges = 0;
        }

        let mut raw_ticks = 0i64;
        let mut dedup_set: BTreeSet<i64> = BTreeSet::new();
        for iv_v in iv_raw {
            let iv = match iv_v {
                JsonValue::Array(a) if a.len() == 2 => a,
                _ => {
                    return Err(CoreError::ValueError(
                        "interval must be [start, end]".to_string(),
                    ))
                }
            };
            let ws = match &iv[0] {
                JsonValue::Int(i) => i
                    .to_i64()
                    .ok_or_else(|| CoreError::ValueError("ws overflow".to_string()))?,
                _ => return Err(CoreError::TypeError("ws must be int".to_string())),
            };
            let we = match &iv[1] {
                JsonValue::Int(i) => i
                    .to_i64()
                    .ok_or_else(|| CoreError::ValueError("we overflow".to_string()))?,
                _ => return Err(CoreError::TypeError("we must be int".to_string())),
            };
            if ws < 0 || ws > we || we > 4096 {
                return Err(CoreError::ValueError(format!(
                    "invalid tick interval [{}, {}]",
                    ws, we
                )));
            }
            raw_ticks += we - ws + 1;
            for t in ws..=we {
                dedup_set.insert(t);
            }
        }
        let union_ticks = dedup_set.len() as i64;
        let dedup_removed = raw_ticks - union_ticks;

        let pkt_norm = match item.get("normal_orientation") {
            None => "outward",
            Some(JsonValue::Str(s)) => s.as_str(),
            Some(other) => {
                return Err(CoreError::TypeError(format!(
                    "normal_orientation must be string, got {}",
                    other.type_name()
                )))
            }
        };
        if seat_mode == "open_duon" {
            if let Some(JsonValue::Array(arr)) = item.get("certified_return_ids") {
                if !arr.is_empty() {
                    return Err(CoreError::ValueError(
                        "open_duon packet cannot claim local certified_return_ids".to_string(),
                    ));
                }
            }
        }
        let pkt_lin: Option<&str> = match item.get("lineage_id") {
            None | Some(JsonValue::Null) => None,
            Some(JsonValue::Str(s)) => Some(s.as_str()),
            Some(other) => {
                return Err(CoreError::TypeError(format!(
                    "lineage_id must be string, got {}",
                    other.type_name()
                )))
            }
        };
        let pkt_prior = match item.get("prior_origin_established") {
            None => 1i64,
            Some(_) => require_i64(item, "prior_origin_established")?,
        };
        let (
            norm_cross,
            ret_ids,
            inward_cnt,
            outward_cnt,
            signed_net_cross,
            total_cross,
            bip_cnt,
            hinge_flips,
            final_pres,
            trits_per_bip,
        ) = parse_crossing_ledger(
            item.get("crossings"),
            item.get("certified_return_ids"),
            item.get("walk_steps"),
            pkt_norm,
            union_ticks,
            Some(&dedup_set),
            pkt_lin,
            pkt_prior,
            item.get("certified_return_paths"),
        )?;

        let p_packet = c3 * union_ticks;
        let p_scaled = p_packet * scale_factor;
        let c_scaled = c_close * scale_factor;
        let base_ratio = BigRat::new(BigInt::from_i64(p_packet), BigInt::from_i64(c_close))?;
        let scaled_ratio = BigRat::new(BigInt::from_i64(p_scaled), BigInt::from_i64(c_scaled))?;
        let ratio_resid = &scaled_ratio - &base_ratio;
        if !ratio_resid.is_zero() {
            all_ratios = 0;
        }

        let net_prop = (chi_a + chi_b) * p_stand_unit;
        let standing_p = (chi_a.abs() + chi_b.abs()) * p_stand_unit;

        let mut pm = BTreeMap::new();
        pm.insert("rank".to_string(), int_json(rank));
        pm.insert("seat_mode".to_string(), str_json(seat_mode));
        pm.insert("raw_symbols".to_string(), str_json(syms));
        pm.insert(
            "burned_symbols".to_string(),
            str_json(&w_burned.to_symbols(true)),
        );
        pm.insert("hinge_count".to_string(), int_json(w_burned.hinge_count() as i64));
        pm.insert("dwell_burned".to_string(), int_json(dwell_burned));
        pm.insert("hinge_preserved".to_string(), int_json(hinge_ok));
        pm.insert("sensor_seated".to_string(), int_json(sensor_seated));
        pm.insert("unseated_pass".to_string(), int_json(unseated_pass));
        pm.insert("raw_tick_sum".to_string(), int_json(raw_ticks));
        pm.insert("dedup_tick_count".to_string(), int_json(union_ticks));
        pm.insert("dedup_removed".to_string(), int_json(dedup_removed));
        pm.insert("normal_orientation".to_string(), str_json(pkt_norm));
        pm.insert("crossings".to_string(), JsonValue::Array(norm_cross));
        pm.insert(
            "certified_return_ids".to_string(),
            JsonValue::Array(ret_ids),
        );
        pm.insert("inward_count".to_string(), int_json(inward_cnt));
        pm.insert("outward_count".to_string(), int_json(outward_cnt));
        pm.insert(
            "signed_net_crossings".to_string(),
            int_json(signed_net_cross),
        );
        pm.insert("total_crossings".to_string(), int_json(total_cross));
        pm.insert("certified_bip_count".to_string(), int_json(bip_cnt));
        pm.insert("hinge_flip_count".to_string(), int_json(hinge_flips));
        pm.insert("final_hinge_presentation".to_string(), str_json(&final_pres));
        pm.insert("trits_per_bip".to_string(), trits_per_bip);
        pm.insert("P_packet".to_string(), int_json(p_packet));
        pm.insert("P_packet_scaled".to_string(), int_json(p_scaled));
        pm.insert("C_close_scaled".to_string(), int_json(c_scaled));
        pm.insert("dimensionless_ratio".to_string(), pair_json(&base_ratio));
        pm.insert("rank_transport_residual".to_string(), pair_json(&ratio_resid));
        pm.insert("net_propagating_current".to_string(), int_json(net_prop));
        pm.insert("standing_pressure".to_string(), int_json(standing_p));
        out_pkts.push(JsonValue::Object(pm));
    }

    let empty_win: [JsonValue; 0] = [];
    let win_slice: &[JsonValue] = match inputs.get("boundary_windows") {
        None => &empty_win,
        Some(JsonValue::Array(v)) => v.as_slice(),
        Some(other) => {
            return Err(CoreError::TypeError(format!(
                "boundary_windows must be array, got {}",
                other.type_name()
            )))
        }
    };
    let mut win_out = Vec::with_capacity(win_slice.len());
    let mut win_meta: Vec<(String, String, i64, i64, i64, i64, i64, String)> =
        Vec::with_capacity(win_slice.len());
    let mut seen_wids = BTreeSet::new();
    for wv in win_slice {
        let w_item = require_obj(wv, "boundary_window")?;
        let wid = require_str(w_item, "window_id")?;
        let w_syms = require_str(w_item, "symbols")?;
        let w_norm = match w_item.get("normal_orientation") {
            None => "outward",
            Some(JsonValue::Str(s)) => s.as_str(),
            Some(other) => {
                return Err(CoreError::TypeError(format!(
                    "normal_orientation must be string, got {}",
                    other.type_name()
                )))
            }
        };
        if wid.is_empty() || w_syms.is_empty() {
            return Err(CoreError::ValueError(
                "window_id and symbols must be non-empty".to_string(),
            ));
        }
        if !seen_wids.insert(wid.to_string()) {
            return Err(CoreError::ValueError(format!(
                "duplicate window_id {:?}",
                wid
            )));
        }
        let ww_raw = TritWord::from_symbols(w_syms, true)?;
        let ww_burn = ww_raw.burn_contiguous_dwell(false);
        if ww_burn.hinge_count() < 1 {
            return Err(CoreError::ValueError(format!(
                "boundary_window {} must retain mandatory 0_H",
                wid
            )));
        }
        let ww_burn_syms = ww_burn.to_symbols(true);
        let burn_len = ww_burn_syms.len() as i64;
        let w_cuts_opt: Option<BTreeSet<i64>> = match w_item.get("tick_intervals") {
            None | Some(JsonValue::Null) => None,
            Some(JsonValue::Array(w_ivs)) => {
                if w_ivs.is_empty() {
                    return Err(CoreError::ValueError(
                        "window tick_intervals must be non-empty".to_string(),
                    ));
                }
                let mut wc_set = BTreeSet::new();
                for wiv_v in w_ivs {
                    let wiv = match wiv_v {
                        JsonValue::Array(a) if a.len() == 2 => a,
                        _ => {
                            return Err(CoreError::ValueError(
                                "window interval must be [start, end]".to_string(),
                            ))
                        }
                    };
                    let wws = match &wiv[0] {
                        JsonValue::Int(i) => i
                            .to_i64()
                            .ok_or_else(|| CoreError::ValueError("wws overflow".to_string()))?,
                        _ => return Err(CoreError::TypeError("wws must be int".to_string())),
                    };
                    let wwe = match &wiv[1] {
                        JsonValue::Int(i) => i
                            .to_i64()
                            .ok_or_else(|| CoreError::ValueError("wwe overflow".to_string()))?,
                        _ => return Err(CoreError::TypeError("wwe must be int".to_string())),
                    };
                    if wws < 0 || wws > wwe || wwe > 4096 {
                        return Err(CoreError::ValueError(format!(
                            "invalid window tick interval [{}, {}]",
                            wws, wwe
                        )));
                    }
                    for wt in wws..=wwe {
                        wc_set.insert(wt);
                    }
                }
                Some(wc_set)
            }
            Some(other) => {
                return Err(CoreError::TypeError(format!(
                    "window tick_intervals must be array, got {}",
                    other.type_name()
                )))
            }
        };
        let w_lin: Option<&str> = match w_item.get("lineage_id") {
            None | Some(JsonValue::Null) => None,
            Some(JsonValue::Str(s)) => Some(s.as_str()),
            Some(other) => {
                return Err(CoreError::TypeError(format!(
                    "lineage_id must be string, got {}",
                    other.type_name()
                )))
            }
        };
        let w_prior = match w_item.get("prior_origin_established") {
            None => 1i64,
            Some(_) => require_i64(w_item, "prior_origin_established")?,
        };
        let (wc, wr, w_in, w_out, w_net, w_tot, w_bip, w_hflips, w_pres, w_rate) =
            parse_crossing_ledger(
                w_item.get("crossings"),
                w_item.get("certified_return_ids"),
                w_item.get("walk_steps"),
                w_norm,
                burn_len,
                w_cuts_opt.as_ref(),
                w_lin,
                w_prior,
                w_item.get("certified_return_paths"),
            )?;
        win_meta.push((
            ww_burn_syms.clone(),
            w_norm.to_string(),
            w_in,
            w_out,
            w_net,
            w_tot,
            w_hflips,
            w_pres.clone(),
        ));
        let mut wm = BTreeMap::new();
        wm.insert("window_id".to_string(), str_json(wid));
        wm.insert("normal_orientation".to_string(), str_json(w_norm));
        wm.insert("raw_symbols".to_string(), str_json(w_syms));
        wm.insert("burned_symbols".to_string(), str_json(&ww_burn_syms));
        wm.insert("burned_trit_count".to_string(), int_json(burn_len));
        wm.insert("crossings".to_string(), JsonValue::Array(wc));
        wm.insert("certified_return_ids".to_string(), JsonValue::Array(wr));
        wm.insert("inward_count".to_string(), int_json(w_in));
        wm.insert("outward_count".to_string(), int_json(w_out));
        wm.insert("signed_net_crossings".to_string(), int_json(w_net));
        wm.insert("total_crossings".to_string(), int_json(w_tot));
        wm.insert("certified_bip_count".to_string(), int_json(w_bip));
        wm.insert("hinge_flip_count".to_string(), int_json(w_hflips));
        wm.insert("final_hinge_presentation".to_string(), str_json(&w_pres));
        wm.insert("trits_per_bip".to_string(), w_rate);
        win_out.push(JsonValue::Object(wm));
    }

    let mut same_trits_distinguished = 0i64;
    let mut convention_vs_hinge_distinguished = 0i64;
    for i_idx in 0..win_meta.len() {
        for j_idx in (i_idx + 1)..win_meta.len() {
            let wa = &win_meta[i_idx];
            let wb = &win_meta[j_idx];
            if wa.0 == wb.0
                && wa.4 == 0
                && wb.4 == 0
                && ((wa.5 == 0 && wb.5 == 2) || (wa.5 == 2 && wb.5 == 0))
            {
                same_trits_distinguished = 1;
            }
            if wa.1 != wb.1
                && wa.2 == wb.2
                && wa.3 == wb.3
                && wa.7 == wb.7
                && wa.6 == 0
                && wb.6 == 0
            {
                for wc_item in &win_meta {
                    if wc_item.6 >= 1 && wc_item.7 != wa.7 {
                        convention_vs_hinge_distinguished = 1;
                    }
                }
            }
        }
    }

    let mut out = BTreeMap::new();
    out.insert("packet_count".to_string(), int_json(out_pkts.len() as i64));
    out.insert("seated_duad_count".to_string(), int_json(seated_duad_count));
    out.insert("open_duon_count".to_string(), int_json(open_duon_count));
    out.insert("all_hinges_preserved".to_string(), int_json(all_hinges));
    out.insert("all_rank_ratios_invariant".to_string(), int_json(all_ratios));
    out.insert(
        "same_trits_distinguished_by_crossing_history".to_string(),
        int_json(same_trits_distinguished),
    );
    out.insert(
        "convention_vs_hinge_flip_distinguished".to_string(),
        int_json(convention_vs_hinge_distinguished),
    );
    out.insert("packets".to_string(), JsonValue::Array(out_pkts));
    out.insert("boundary_window_audit".to_string(), JsonValue::Array(win_out));
    Ok(JsonValue::Object(out))
}

// ---------------------------------------------------------------------------
// RC-048: dec_packet_shell_kick_reflection
// ---------------------------------------------------------------------------

pub fn op_dec_packet_shell_kick_reflection(
    inputs: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, CoreError> {
    let raw_events = require_array(inputs, "events")?;
    if raw_events.is_empty() {
        return Err(CoreError::ValueError(
            "events must be non-empty".to_string(),
        ));
    }

    let mut out_events = Vec::with_capacity(raw_events.len());
    let mut all_conserved = 1i64;
    let mut all_sadar_balanced = 1i64;

    for v in raw_events {
        let item = require_obj(v, "event")?;
        let eid = require_str(item, "event_id")?;
        let seat_mode = require_str(item, "seat_mode")?;
        if seat_mode != "seated_duad" && seat_mode != "open_duon" {
            return Err(CoreError::ValueError(format!(
                "event {} invalid seat_mode {:?}",
                eid, seat_mode
            )));
        }
        let kind = require_str(item, "kind")?;
        let m = require_i64(item, "shell_m")?;
        let n = require_i64(item, "target_shell_n")?;
        if m < 1 || n < 1 {
            return Err(CoreError::ValueError("shell indices must be >= 1".to_string()));
        }
        let p_in = parse_rat_pair_field(item, "packet_in")?;
        if p_in.is_negative() {
            return Err(CoreError::ValueError(format!(
                "event {} packet_in must be nonnegative",
                eid
            )));
        }
        let seat_open = require_i64(item, "target_seat_open")?;
        if seat_open != 0 && seat_open != 1 {
            return Err(CoreError::ValueError(
                "target_seat_open must be 0 or 1".to_string(),
            ));
        }
        let q_sadar = if item.contains_key("sadar_step") {
            parse_rat_pair_field(item, "sadar_step")?
        } else {
            parse_rat_pair_field(item, "sadar_in")?
        };
        let chi_before = require_i64(item, "chi_before")?;
        if chi_before != -1 && chi_before != 1 {
            return Err(CoreError::ValueError(
                "chi_before must be -1 or +1".to_string(),
            ));
        }
        let core_rd = require_i64(item, "core_rd")?;
        let carrier_rd = require_i64(item, "carrier_rd")?;
        if !(core_rd > carrier_rd && carrier_rd > 0) {
            return Err(CoreError::ValueError(
                "require core_rd > carrier_rd > 0".to_string(),
            ));
        }

        let default_scale_mode = if kind == "chiral_flip" {
            "core_dressed_B_plus"
        } else {
            "normalized_hat"
        };
        let scale_mode = match item.get("shell_scale_mode") {
            None => default_scale_mode,
            Some(JsonValue::Str(s)) => s.as_str(),
            Some(other) => {
                return Err(CoreError::TypeError(format!(
                    "shell_scale_mode must be string, got {}",
                    other.type_name()
                )))
            }
        };
        if scale_mode != "normalized_hat" && scale_mode != "core_dressed_B_plus" {
            return Err(CoreError::ValueError(format!(
                "event {} invalid shell_scale_mode {:?}",
                eid, scale_mode
            )));
        }
        let branch_mode = match item.get("branch_mode") {
            None => "unrestricted_kernel",
            Some(JsonValue::Str(s)) => s.as_str(),
            Some(other) => {
                return Err(CoreError::TypeError(format!(
                    "branch_mode must be string, got {}",
                    other.type_name()
                )))
            }
        };
        if branch_mode != "unrestricted_kernel" && branch_mode != "partial_kernel_proposal" {
            return Err(CoreError::ValueError(format!(
                "event {} invalid branch_mode {:?}",
                eid, branch_mode
            )));
        }

        let co_b = BigRat::new(
            BigInt::from_i64(core_rd),
            BigInt::from_i64(core_rd + carrier_rd),
        )?;
        let shell_scale = if scale_mode == "core_dressed_B_plus" {
            co_b.clone()
        } else {
            BigRat::one()
        };

        let inv_sq = |k: i64| -> Result<BigRat, CoreError> {
            BigRat::new(BigInt::one(), BigInt::from_i64(k * k))
        };

        let (
            outcome,
            shell_after,
            chi_after,
            delta_shell,
            emitted_pkt,
            emitted_count,
            total_emitted,
            sadar_in_out,
            sadar_out_out,
            sadar_shell_delta,
            hinge_preserved,
            resid,
        ) = if seat_mode == "open_duon" {
            if kind != "open_duon_pass" || m != n || !p_in.is_positive() || !q_sadar.is_zero() {
                return Err(CoreError::ValueError(format!(
                    "open_duon event {} requires kind='open_duon_pass', m==n, p_in>0, sadar_step=0",
                    eid
                )));
            }
            let open_cp = ChiralPair4::from_lanes(TRIT_DWELL, TRIT_HINGE)?;
            if !open_cp.has_hinge() || open_cp.net_charge() != 0 {
                return Err(CoreError::ValueError(
                    "open_duon hinge check failed".to_string(),
                ));
            }
            let res = &p_in - &p_in;
            (
                "open_duon_unseated_pass",
                m,
                chi_before,
                BigRat::zero(),
                p_in.clone(),
                1i64,
                p_in.clone(),
                BigRat::zero(),
                BigRat::zero(),
                BigRat::zero(),
                1i64,
                res,
            )
        } else {
            if kind == "open_duon_pass" || !q_sadar.is_positive() {
                return Err(CoreError::ValueError(format!(
                    "seated_duad event {} requires non-open_duon_pass and positive sadar_step",
                    eid
                )));
            }
            match kind {
                "reflect" => {
                    if !p_in.is_positive() {
                        return Err(CoreError::ValueError(format!(
                            "reflect event {} requires p_in > 0",
                            eid
                        )));
                    }
                    if seat_open == 1 && branch_mode == "unrestricted_kernel" {
                        let inv_m2 = &shell_scale * &inv_sq(m)?;
                        let rem_up = &inv_m2 - &p_in;
                        if rem_up.is_positive() {
                            let inv_rem = shell_scale.checked_div(&rem_up)?;
                            if *inv_rem.den() == BigInt::one()
                                && is_perfect_square_bigint(inv_rem.num())?
                            {
                                return Err(CoreError::ValueError(format!(
                                    "reflect event {} unexpectedly matches resonant upper shell",
                                    eid
                                )));
                            }
                        }
                        if m > 1 {
                            let rem_dn = &inv_m2 + &p_in;
                            let inv_dn = shell_scale.checked_div(&rem_dn)?;
                            if *inv_dn.den() == BigInt::one() {
                                if let Some(nv) = inv_dn.num().to_i64() {
                                    if nv >= 1
                                        && nv < m * m
                                        && is_perfect_square_bigint(inv_dn.num())?
                                    {
                                        return Err(CoreError::ValueError(format!(
                                            "reflect event {} matches resonant lower shell under unrestricted_kernel",
                                            eid
                                        )));
                                    }
                                }
                            }
                        }
                    }
                    let res = &(&p_in - &p_in) - &BigRat::zero();
                    (
                        "unaccepted_pass_reflection",
                        m,
                        chi_before,
                        BigRat::zero(),
                        p_in.clone(),
                        1i64,
                        p_in.clone(),
                        -q_sadar.clone(),
                        q_sadar.clone(),
                        BigRat::zero(),
                        1i64,
                        res,
                    )
                }
                "up_kick" => {
                    if !(n > m && seat_open == 1) {
                        return Err(CoreError::ValueError(format!(
                            "up_kick {} requires n > m and open target seat",
                            eid
                        )));
                    }
                    let d_sh = &shell_scale * &(&inv_sq(m)? - &inv_sq(n)?);
                    if p_in != d_sh {
                        return Err(CoreError::ValueError(format!(
                            "up_kick {} packet_in != delta_shell",
                            eid
                        )));
                    }
                    let res = &(&p_in - &d_sh) - &BigRat::zero();
                    (
                        "upward_kick_absorb",
                        n,
                        chi_before,
                        d_sh,
                        BigRat::zero(),
                        0i64,
                        BigRat::zero(),
                        -q_sadar.clone(),
                        BigRat::zero(),
                        q_sadar.clone(),
                        1i64,
                        res,
                    )
                }
                "down_kick" => {
                    if !(m > n && seat_open == 1 && p_in.is_zero()) {
                        return Err(CoreError::ValueError(format!(
                            "down_kick {} requires m > n, open seat, p_in=0",
                            eid
                        )));
                    }
                    let d_sh = &shell_scale * &(&inv_sq(n)? - &inv_sq(m)?);
                    let res = &(&p_in + &d_sh) - &d_sh;
                    (
                        "downward_kick_emit",
                        n,
                        chi_before,
                        d_sh.clone(),
                        d_sh.clone(),
                        1i64,
                        d_sh,
                        BigRat::zero(),
                        q_sadar.clone(),
                        -q_sadar.clone(),
                        1i64,
                        res,
                    )
                }
                "stimulated_down_kick" => {
                    if !(m > n && seat_open == 1) {
                        return Err(CoreError::ValueError(format!(
                            "stimulated_down_kick {} requires m > n and open seat",
                            eid
                        )));
                    }
                    let d_sh = &shell_scale * &(&inv_sq(n)? - &inv_sq(m)?);
                    if p_in != d_sh {
                        return Err(CoreError::ValueError(format!(
                            "stimulated_down_kick {} packet_in != delta_shell",
                            eid
                        )));
                    }
                    let tot_em = &p_in + &d_sh;
                    let res = &(&p_in + &d_sh) - &tot_em;
                    (
                        "downward_kick_stimulated_emit",
                        n,
                        chi_before,
                        d_sh.clone(),
                        d_sh,
                        2i64,
                        tot_em,
                        -q_sadar.clone(),
                        &BigRat::from_i64(2) * &q_sadar,
                        -q_sadar.clone(),
                        1i64,
                        res,
                    )
                }
                "chiral_flip" => {
                    if !(m == 1 && n == 1 && seat_open == 1 && scale_mode == "core_dressed_B_plus")
                    {
                        return Err(CoreError::ValueError(format!(
                            "chiral_flip {} requires S_1 -> S_1, open seat, and core_dressed_B_plus",
                            eid
                        )));
                    }
                    let lane = if chi_before > 0 { TRIT_ALPHA } else { TRIT_OMEGA };
                    let cp = ChiralPair4::from_lanes(lane, TRIT_HINGE)?;
                    let flipped = cp.chiral_flip();
                    let flipped_charge = i64::from(flipped.net_charge());
                    if !flipped.has_hinge() || flipped_charge != -chi_before {
                        return Err(CoreError::ValueError(
                            "chiral flip broke 0_H or sign".to_string(),
                        ));
                    }
                    let counter_b = BigRat::new(
                        BigInt::from_i64(core_rd),
                        BigInt::from_i64(core_rd - carrier_rd),
                    )?;
                    let contrast = &counter_b - &co_b;
                    if chi_before == -1 {
                        if p_in != contrast {
                            return Err(CoreError::ValueError(format!(
                                "chiral_flip absorb {} requires resonant packet_in == contrast",
                                eid
                            )));
                        }
                        let res = &(&p_in - &contrast) - &BigRat::zero();
                        (
                            "chiral_flip_absorb_0H",
                            1i64,
                            flipped_charge,
                            contrast,
                            BigRat::zero(),
                            0i64,
                            BigRat::zero(),
                            -q_sadar.clone(),
                            BigRat::zero(),
                            q_sadar.clone(),
                            1i64,
                            res,
                        )
                    } else if p_in.is_zero() {
                        let res = &(&p_in + &contrast) - &contrast;
                        (
                            "chiral_flip_spont_emit_0H",
                            1i64,
                            flipped_charge,
                            contrast.clone(),
                            contrast.clone(),
                            1i64,
                            contrast,
                            BigRat::zero(),
                            q_sadar.clone(),
                            -q_sadar.clone(),
                            1i64,
                            res,
                        )
                    } else {
                        if p_in != contrast {
                            return Err(CoreError::ValueError(format!(
                                "chiral_flip stimulated maser {} requires packet_in == contrast (or 0)",
                                eid
                            )));
                        }
                        let tot_em = &p_in + &contrast;
                        let res = &(&p_in + &contrast) - &tot_em;
                        (
                            "chiral_flip_maser_stim_0H",
                            1i64,
                            flipped_charge,
                            contrast.clone(),
                            contrast,
                            2i64,
                            tot_em,
                            -q_sadar.clone(),
                            &BigRat::from_i64(2) * &q_sadar,
                            -q_sadar.clone(),
                            1i64,
                            res,
                        )
                    }
                }
                other => {
                    return Err(CoreError::ValueError(format!(
                        "unsupported event kind: {:?}",
                        other
                    )))
                }
            }
        };

        let sadar_bal_resid = &(&sadar_in_out + &sadar_out_out) + &sadar_shell_delta;
        let sadar_rev_sum = &sadar_out_out + &(-sadar_out_out.clone());
        if !resid.is_zero() {
            all_conserved = 0;
        }
        if !sadar_bal_resid.is_zero() || !sadar_rev_sum.is_zero() {
            all_sadar_balanced = 0;
        }

        let mut em = BTreeMap::new();
        em.insert("event_id".to_string(), str_json(eid));
        em.insert(
            "record_role".to_string(),
            str_json("proposed_conditional_branch"),
        );
        em.insert("boundary_normal".to_string(), str_json("outward"));
        em.insert("shell_scale_mode".to_string(), str_json(scale_mode));
        em.insert("seat_mode".to_string(), str_json(seat_mode));
        em.insert("kind".to_string(), str_json(kind));
        em.insert("outcome".to_string(), str_json(outcome));
        em.insert("shell_before".to_string(), int_json(m));
        em.insert("shell_after".to_string(), int_json(shell_after));
        em.insert("chi_before".to_string(), int_json(chi_before));
        em.insert("chi_after".to_string(), int_json(chi_after));
        em.insert("hinge_0H_preserved".to_string(), int_json(hinge_preserved));
        em.insert("packet_in".to_string(), pair_json(&p_in));
        em.insert("delta_shell".to_string(), pair_json(&delta_shell));
        em.insert("emitted_packet".to_string(), pair_json(&emitted_pkt));
        em.insert("emitted_count".to_string(), int_json(emitted_count));
        em.insert("total_emitted".to_string(), pair_json(&total_emitted));
        em.insert("sadar_in".to_string(), pair_json(&sadar_in_out));
        em.insert("sadar_out".to_string(), pair_json(&sadar_out_out));
        em.insert("sadar_shell_delta".to_string(), pair_json(&sadar_shell_delta));
        em.insert(
            "sadar_balance_residual".to_string(),
            pair_json(&sadar_bal_resid),
        );
        em.insert(
            "sadar_reverse_view_sum".to_string(),
            pair_json(&sadar_rev_sum),
        );
        em.insert("conservation_residual".to_string(), pair_json(&resid));
        out_events.push(JsonValue::Object(em));
    }

    let empty_walks: [JsonValue; 0] = [];
    let walk_slice: &[JsonValue] = match inputs.get("walk_witnesses") {
        None => &empty_walks,
        Some(JsonValue::Array(v)) => v.as_slice(),
        Some(other) => {
            return Err(CoreError::TypeError(format!(
                "walk_witnesses must be array, got {}",
                other.type_name()
            )))
        }
    };

    type BipTuple = (String, i64, i64, i64);
    type ArmSig = (i64, i64, BigRat, BigRat, i64, i64, Vec<BipTuple>);

    let parse_bip_list = |w_obj: &BTreeMap<String, JsonValue>,
                          wid: &str,
                          field: &str,
                          min_excl: i64,
                          max_incl: i64,
                          exp_period: i64|
     -> Result<(Vec<JsonValue>, Vec<BipTuple>, BTreeSet<String>), CoreError> {
        let arr = require_array(w_obj, field)?;
        let mut out_json = Vec::with_capacity(arr.len());
        let mut out_tup = Vec::with_capacity(arr.len());
        let mut id_set = BTreeSet::new();
        let mut prev_c = min_excl;
        for bv in arr {
            let b_obj = require_obj(bv, field)?;
            let rid = require_str(b_obj, "return_id")?;
            let c_cut = require_i64(b_obj, "close_cut")?;
            let p_legs = require_i64(b_obj, "phase_legs")?;
            let s_per = require_i64(b_obj, "shell_period")?;
            if rid.is_empty() || !id_set.insert(rid.to_string()) {
                return Err(CoreError::ValueError(format!(
                    "walk {} invalid or duplicate {} return_id {:?}",
                    wid, field, rid
                )));
            }
            if p_legs < 2 || s_per != exp_period {
                return Err(CoreError::ValueError(format!(
                    "walk {} {} invalid phase_legs={} or shell_period={} (expected {})",
                    wid, field, p_legs, s_per, exp_period
                )));
            }
            let min_step_span = s_per.max(p_legs + 1);
            if !(prev_c + min_step_span <= c_cut && c_cut <= max_incl) {
                return Err(CoreError::ValueError(format!(
                    "walk {} {} close_cut {} violates minimum period/leg spacing {} after {} (max {})",
                    wid, field, c_cut, min_step_span, prev_c, max_incl
                )));
            }
            prev_c = c_cut;
            let mut bm = BTreeMap::new();
            bm.insert("return_id".to_string(), str_json(rid));
            bm.insert("close_cut".to_string(), int_json(c_cut));
            bm.insert("phase_legs".to_string(), int_json(p_legs));
            bm.insert("shell_period".to_string(), int_json(s_per));
            out_json.push(JsonValue::Object(bm));
            out_tup.push((rid.to_string(), c_cut, p_legs, s_per));
        }
        Ok((out_json, out_tup, id_set))
    };

    let mut walks_out = Vec::with_capacity(walk_slice.len());
    let mut seen_walk_ids = BTreeSet::new();
    let mut groups: BTreeMap<String, Vec<(String, String, Option<i64>, ArmSig)>> = BTreeMap::new();

    for wv in walk_slice {
        let w_item = require_obj(wv, "walk_witness")?;
        let wid = require_str(w_item, "walk_id")?;
        if wid.is_empty() || !seen_walk_ids.insert(wid.to_string()) {
            return Err(CoreError::ValueError(format!(
                "invalid or duplicate walk_id {:?}",
                wid
            )));
        }
        let igroup_opt: Option<String> = match w_item.get("intervention_group") {
            None | Some(JsonValue::Null) => None,
            Some(JsonValue::Str(s)) if !s.is_empty() => Some(s.clone()),
            _ => {
                return Err(CoreError::ValueError(format!(
                    "walk {} invalid intervention_group",
                    wid
                )))
            }
        };
        let c_state = require_str(w_item, "coupling_state")?;
        if c_state != "S_plus_intact"
            && c_state != "S_plus_minus_e_removed"
            && c_state != "S_plus_restored"
        {
            return Err(CoreError::ValueError(format!(
                "walk {} invalid coupling_state {:?}",
                wid, c_state
            )));
        }
        let wm = require_i64(w_item, "prepared_shell_m")?;
        let wn = require_i64(w_item, "target_shell_n")?;
        if !(wm > wn && wn >= 1) {
            return Err(CoreError::ValueError(
                "walk requires prepared_shell_m > target_shell_n >= 1".to_string(),
            ));
        }
        let wp_in = parse_rat_pair_field(w_item, "packet_in")?;
        let wq_sadar = parse_rat_pair_field(w_item, "sadar_step")?;
        let contact_cut = require_i64(w_item, "contact_cut")?;
        let horizon_cut = require_i64(w_item, "horizon_cut")?;
        if !(2 <= contact_cut && contact_cut < horizon_cut && horizon_cut <= 4096)
            || !wq_sadar.is_positive()
        {
            return Err(CoreError::ValueError(
                "walk requires 2 <= contact_cut < horizon_cut <= 4096 and positive sadar_step"
                    .to_string(),
            ));
        }

        let d_sh = &BigRat::new(BigInt::one(), BigInt::from_i64(wn * wn))?
            - &BigRat::new(BigInt::one(), BigInt::from_i64(wm * wm))?;
        if wp_in != d_sh {
            return Err(CoreError::ValueError(
                "walk packet_in != delta_shell".to_string(),
            ));
        }

        let (prop_outcome, cand_shell, tot_em, em_cnt, s_in, s_out, s_del) =
            if c_state == "S_plus_intact" || c_state == "S_plus_restored" {
                (
                    "downward_kick_stimulated_emit",
                    wn,
                    &wp_in + &d_sh,
                    2i64,
                    -wq_sadar.clone(),
                    &BigRat::from_i64(2) * &wq_sadar,
                    -wq_sadar.clone(),
                )
            } else {
                (
                    "unaccepted_pass_reflection",
                    wm,
                    wp_in.clone(),
                    1i64,
                    -wq_sadar.clone(),
                    wq_sadar.clone(),
                    BigRat::zero(),
                )
            };

        let (pre_json, pre_tup, pre_ids) = parse_bip_list(
            w_item,
            wid,
            "pre_contact_bips",
            0,
            contact_cut - 1,
            wm * wm,
        )?;
        if pre_json.len() < 2 {
            return Err(CoreError::ValueError(
                "pre-contact shell wave requires >= 2 certified returns".to_string(),
            ));
        }
        let (post_json, _, post_ids) = parse_bip_list(
            w_item,
            wid,
            "post_contact_bips",
            contact_cut,
            horizon_cut,
            cand_shell * cand_shell,
        )?;
        if !pre_ids.is_disjoint(&post_ids) {
            return Err(CoreError::ValueError(format!(
                "walk {} post_contact_bips cannot reuse pre_contact_bips return_ids",
                wid
            )));
        }

        let (rec_role, obs_outcome, obs_shell_opt) = if post_json.len() >= 2 {
            ("observed_walk_transition", prop_outcome, Some(cand_shell))
        } else {
            ("unclosed_walk_continuation", "unclosed_continuation", None)
        };

        if let Some(ref ig) = igroup_opt {
            let sig: ArmSig = (
                wm,
                wn,
                wp_in.clone(),
                wq_sadar.clone(),
                contact_cut,
                horizon_cut,
                pre_tup,
            );
            groups.entry(ig.clone()).or_default().push((
                c_state.to_string(),
                rec_role.to_string(),
                obs_shell_opt,
                sig,
            ));
        }

        let mut wmap = BTreeMap::new();
        wmap.insert("walk_id".to_string(), str_json(wid));
        wmap.insert(
            "intervention_group".to_string(),
            match igroup_opt {
                Some(ref ig) => str_json(ig),
                None => JsonValue::Null,
            },
        );
        wmap.insert("record_role".to_string(), str_json(rec_role));
        wmap.insert("coupling_state".to_string(), str_json(c_state));
        wmap.insert("contact_cut".to_string(), int_json(contact_cut));
        wmap.insert("horizon_cut".to_string(), int_json(horizon_cut));
        wmap.insert(
            "pre_contact_bip_count".to_string(),
            int_json(pre_json.len() as i64),
        );
        wmap.insert(
            "post_contact_bip_count".to_string(),
            int_json(post_json.len() as i64),
        );
        wmap.insert("pre_contact_bips".to_string(), JsonValue::Array(pre_json));
        wmap.insert("post_contact_bips".to_string(), JsonValue::Array(post_json));
        wmap.insert("shell_observed_before".to_string(), int_json(wm));
        wmap.insert(
            "shell_observed_after".to_string(),
            match obs_shell_opt {
                Some(sv) => int_json(sv),
                None => JsonValue::Null,
            },
        );
        wmap.insert(
            "proposed_contact_branch".to_string(),
            str_json(prop_outcome),
        );
        wmap.insert("observed_outcome".to_string(), str_json(obs_outcome));
        wmap.insert("emitted_count".to_string(), int_json(em_cnt));
        wmap.insert("total_emitted".to_string(), pair_json(&tot_em));
        wmap.insert("sadar_in".to_string(), pair_json(&s_in));
        wmap.insert("sadar_out".to_string(), pair_json(&s_out));
        wmap.insert("sadar_shell_delta".to_string(), pair_json(&s_del));
        walks_out.push(JsonValue::Object(wmap));
    }

    let mut matched_op = 0i64;
    for (ig_name, arms) in &groups {
        let base_sig = &arms[0].3;
        let mut by_st: BTreeMap<&str, (&str, Option<i64>)> = BTreeMap::new();
        for (st, rrole, oshell, sig) in arms {
            if sig != base_sig {
                return Err(CoreError::ValueError(format!(
                    "intervention_group {:?} arms differ in prehistory, contact_cut, horizon_cut, or packet",
                    ig_name
                )));
            }
            if by_st.insert(st.as_str(), (rrole.as_str(), *oshell)).is_some() {
                return Err(CoreError::ValueError(format!(
                    "intervention_group {:?} duplicate {} arm",
                    ig_name, st
                )));
            }
        }
        if let (Some(w_in), Some(w_rm)) = (
            by_st.get("S_plus_intact"),
            by_st.get("S_plus_minus_e_removed"),
        ) {
            let rest_ok = match by_st.get("S_plus_restored") {
                None => true,
                Some(w_rs) => w_rs.0 == "observed_walk_transition" && w_rs.1 == w_in.1,
            };
            if w_in.0 == "observed_walk_transition"
                && w_rm.0 == "observed_walk_transition"
                && w_in.1 != w_rm.1
                && rest_ok
            {
                matched_op = 1;
            }
        }
    }

    let mut out = BTreeMap::new();
    out.insert("boundary_normal".to_string(), str_json("outward"));
    out.insert("event_count".to_string(), int_json(out_events.len() as i64));
    out.insert("all_conserved".to_string(), int_json(all_conserved));
    out.insert(
        "all_sadar_balanced".to_string(),
        int_json(all_sadar_balanced),
    );
    out.insert(
        "matched_walk_operativity_Op".to_string(),
        int_json(matched_op),
    );
    out.insert("events".to_string(), JsonValue::Array(out_events));
    out.insert(
        "witnessed_walk_transitions".to_string(),
        JsonValue::Array(walks_out),
    );
    Ok(JsonValue::Object(out))
}

// ---------------------------------------------------------------------------
// RC-049: dec_coord0_hdt_maser_cluster_sadar
// ---------------------------------------------------------------------------

pub fn op_dec_coord0_hdt_maser_cluster_sadar(
    inputs: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, CoreError> {
    let enc_l = require_i64(inputs, "enclosure_L")?;
    if enc_l < 6 || enc_l % 2 != 0 {
        return Err(CoreError::ValueError(format!(
            "enclosure_L must be even >= 6, got {}",
            enc_l
        )));
    }
    let iso_raw = require_array(inputs, "isotopes")?;
    if iso_raw.is_empty() {
        return Err(CoreError::ValueError(
            "isotopes must be non-empty".to_string(),
        ));
    }
    let qext_raw = require_obj(require_field(inputs, "qext_maser_hz")?, "qext_maser_hz")?;

    let pi_12 = 4i64;
    let rd_12 = 2 * pi_12 + 1;
    let pi_33 = 30i64;
    let rd_33 = 2 * pi_33 + 1;
    let pi_34 = 68i64;
    let rd_34 = 2 * pi_34 + 1;

    let mut iso_out = Vec::with_capacity(iso_raw.len());
    let mut rd_by_id: BTreeMap<String, i64> = BTreeMap::new();
    let mut co_by_id: BTreeMap<String, BigRat> = BTreeMap::new();
    let mut all_balmer_27_20 = 1i64;
    let expected_balmer_ratio = BigRat::from_i64_pair(27, 20)?;

    for v in iso_raw {
        let item = require_obj(v, "isotope")?;
        let iid = require_str(item, "id")?;
        if iid.is_empty() || rd_by_id.contains_key(iid) {
            return Err(CoreError::ValueError(format!(
                "invalid or duplicate isotope id {:?} in RC-049",
                iid
            )));
        }
        let seat_decl = require_str(item, "coord0_seat_decl")?;
        let n_33 = require_i64(item, "n_33")?;
        let n_34 = require_i64(item, "n_34")?;
        let n_12 = require_i64(item, "n_12")?;
        let hinges = require_i64(item, "hinges")?;
        let dur_model = require_str(item, "duration_model")?;
        if n_33 != 1 || n_34 < 0 || n_12 != 1 || hinges < 1 {
            return Err(CoreError::ValueError(
                "invalid Z=1 species/hinges counts".to_string(),
            ));
        }
        let exp_rc049 = match iid {
            "protium" => Some((1i64, 0i64, 1i64, 1i64)),
            "deuterium" => Some((1, 1, 1, 1)),
            "tritium_single_hinge" => Some((1, 2, 1, 1)),
            "tritium_two_hinge_witness" => Some((1, 2, 1, 2)),
            _ => None,
        };
        if let Some(exp_t) = exp_rc049 {
            if (n_33, n_34, n_12, hinges) != exp_t {
                return Err(CoreError::ValueError(format!(
                    "RC-049 isotope id {:?} requires inventory {:?}, got {:?}",
                    iid,
                    exp_t,
                    (n_33, n_34, n_12, hinges)
                )));
            }
        }
        validate_coord0_seat_decl(seat_decl, n_33, n_33 + n_34, enc_l, 1)?;

        let baryons = n_33 + n_34;
        let pi_core = n_33 * pi_33 + n_34 * pi_34;
        let rd_core = match dur_model {
            "single_carrier" => {
                if baryons != 1 || hinges != 1 {
                    return Err(CoreError::ValueError(
                        "single_carrier requires n_33+n_34 == 1 and hinges == 1".to_string(),
                    ));
                }
                2 * pi_core + hinges
            }
            "binary_fuse" => {
                if baryons != 2 || hinges != 1 {
                    return Err(CoreError::ValueError(
                        "binary_fuse requires n_33+n_34 == 2 and hinges == 1".to_string(),
                    ));
                }
                pi_core + hinges
            }
            "conditional_chain" => {
                if baryons < 3 || hinges < 1 || hinges > baryons - 1 {
                    return Err(CoreError::ValueError(
                        "conditional_chain requires n_33+n_34 >= 3 and 1 <= hinges <= baryons-1"
                            .to_string(),
                    ));
                }
                pi_core + hinges
            }
            other => {
                return Err(CoreError::ValueError(format!(
                    "unsupported duration_model on {}: {:?}",
                    iid, other
                )))
            }
        };
        rd_by_id.insert(iid.to_string(), rd_core);

        let min_33 = if rd_33 < enc_l { rd_33 } else { enc_l };
        let min_34 = if rd_34 < enc_l { rd_34 } else { enc_l };
        let pd_core = 3 * (n_33 * min_33 + n_34 * min_34);
        let over_33 = if rd_33 > enc_l { rd_33 - enc_l } else { 0 };
        let over_34 = if rd_34 > enc_l { rd_34 - enc_l } else { 0 };
        let qd_core = 3 * (n_33 * over_33 + n_34 * over_34);

        let paired_33 = n_33 / 2;
        let paired_34 = n_34 / 2;
        let paired_12 = n_12 / 2;
        let unpaired_parity = vec![int_json(n_33 % 2), int_json(n_34 % 2), int_json(n_12 % 2)];
        let paired_34_standing = (2 * paired_34) * (3 * min_34);

        let counter_b = BigRat::new(BigInt::from_i64(rd_core), BigInt::from_i64(rd_core - rd_12))?;
        let co_b = BigRat::new(BigInt::from_i64(rd_core), BigInt::from_i64(rd_core + rd_12))?;
        let contrast = &counter_b - &co_b;
        co_by_id.insert(iid.to_string(), co_b.clone());

        let s1_stand = -co_b.clone();
        let s2_stand = s1_stand.checked_div(&BigRat::from_i64(4))?;
        let s3_stand = s1_stand.checked_div(&BigRat::from_i64(9))?;
        let s4_stand = s1_stand.checked_div(&BigRat::from_i64(16))?;
        let lyman_a = &s2_stand - &s1_stand;
        let balmer_a = &s3_stand - &s2_stand;
        let balmer_b = &s4_stand - &s2_stand;
        let paschen_a = &s4_stand - &s3_stand;
        let intra_balmer = balmer_b.checked_div(&balmer_a)?;
        if intra_balmer != expected_balmer_ratio {
            all_balmer_27_20 = 0;
        }

        let (endo, exo, _) = run_q4_mu_impedance_rotor(rd_12, rd_core)?;
        if endo + exo != TAU_ROTOR_MICROSLOTS || rd_core - rd_12 >= TAU_ROTOR_CAP_4D {
            return Err(CoreError::ValueError("rotor bounds violated".to_string()));
        }

        let mut im = BTreeMap::new();
        im.insert("id".to_string(), str_json(iid));
        im.insert("coord0_seat_decl".to_string(), str_json(seat_decl));
        im.insert(
            "species_tuple".to_string(),
            str_json(&format!("({},{},{})", n_33, n_34, n_12)),
        );
        im.insert("duration_model".to_string(), str_json(dur_model));
        im.insert("n_33".to_string(), int_json(n_33));
        im.insert("n_34".to_string(), int_json(n_34));
        im.insert("n_12".to_string(), int_json(n_12));
        im.insert("hinges".to_string(), int_json(hinges));
        im.insert("Pi_core".to_string(), int_json(pi_core));
        im.insert("RD_core".to_string(), int_json(rd_core));
        im.insert("P_D_core".to_string(), int_json(pd_core));
        im.insert("Q_D_core".to_string(), int_json(qd_core));
        im.insert("paired_33_pairs".to_string(), int_json(paired_33));
        im.insert("paired_34_pairs".to_string(), int_json(paired_34));
        im.insert("paired_12_pairs".to_string(), int_json(paired_12));
        im.insert(
            "paired_34_standing_pressure".to_string(),
            int_json(paired_34_standing),
        );
        im.insert(
            "unpaired_parity".to_string(),
            JsonValue::Array(unpaired_parity),
        );
        im.insert("counter_chiral_beat".to_string(), pair_json(&counter_b));
        im.insert("co_chiral_beat".to_string(), pair_json(&co_b));
        im.insert("beat_contrast".to_string(), pair_json(&contrast));
        im.insert("shell_S1_standing".to_string(), pair_json(&s1_stand));
        im.insert("shell_S2_standing".to_string(), pair_json(&s2_stand));
        im.insert("shell_S3_standing".to_string(), pair_json(&s3_stand));
        im.insert("lyman_alpha_duad".to_string(), pair_json(&lyman_a));
        im.insert("balmer_alpha_duad".to_string(), pair_json(&balmer_a));
        im.insert("paschen_alpha_duad".to_string(), pair_json(&paschen_a));
        im.insert(
            "intra_balmer_beta_over_alpha".to_string(),
            pair_json(&intra_balmer),
        );
        im.insert("rotor_endo".to_string(), int_json(endo));
        im.insert("rotor_exo".to_string(), int_json(exo));
        im.insert("rotor_delta".to_string(), int_json(rd_core - rd_12));
        iso_out.push(JsonValue::Object(im));
    }

    let rd_prot = *rd_by_id
        .get("protium")
        .ok_or_else(|| CoreError::ValueError("missing protium".to_string()))?;
    let rd_deut = *rd_by_id
        .get("deuterium")
        .ok_or_else(|| CoreError::ValueError("missing deuterium".to_string()))?;
    let rd_trit = *rd_by_id
        .get("tritium_single_hinge")
        .ok_or_else(|| CoreError::ValueError("missing tritium_single_hinge".to_string()))?;
    let _rd_trit2 = *rd_by_id
        .get("tritium_two_hinge_witness")
        .ok_or_else(|| CoreError::ValueError("missing tritium_two_hinge_witness".to_string()))?;

    let co_h = &co_by_id["protium"];
    let d_over_h_shell = co_by_id["deuterium"].checked_div(co_h)?;
    let t1_over_h_shell = co_by_id["tritium_single_hinge"].checked_div(co_h)?;
    let t2_over_h_shell = co_by_id["tritium_two_hinge_witness"].checked_div(co_h)?;

    let legs_spec: [(&str, i64, i64); 3] = [
        ("3:3_to_3:4", rd_33, rd_34),
        ("protium_to_deuterium", rd_prot, rd_deut),
        ("deuterium_to_tritium_single_hinge", rd_deut, rd_trit),
    ];
    let mut legs_out = Vec::with_capacity(3);
    for (leg_id, r_lo, r_hi) in legs_spec {
        let c_beat = BigRat::new(BigInt::from_i64(r_hi), BigInt::from_i64(r_hi - r_lo))?;
        let co_beat = BigRat::new(BigInt::from_i64(r_hi), BigInt::from_i64(r_hi + r_lo))?;
        let (e_slots, x_slots, _) = run_q4_mu_impedance_rotor(r_lo, r_hi)?;
        let mut lm = BTreeMap::new();
        lm.insert("leg_id".to_string(), str_json(leg_id));
        lm.insert("rd_lo".to_string(), int_json(r_lo));
        lm.insert("rd_hi".to_string(), int_json(r_hi));
        lm.insert("delta_rd".to_string(), int_json(r_hi - r_lo));
        lm.insert("counter_chiral_beat".to_string(), pair_json(&c_beat));
        lm.insert("co_chiral_beat".to_string(), pair_json(&co_beat));
        lm.insert("rotor_endo".to_string(), int_json(e_slots));
        lm.insert("rotor_exo".to_string(), int_json(x_slots));
        legs_out.push(JsonValue::Object(lm));
    }

    let f_h = parse_rat_pair_field(qext_raw, "protium")?;
    let f_d = parse_rat_pair_field(qext_raw, "deuterium")?;
    let t_gate = require_str(qext_raw, "tritium_gate")?;
    if t_gate != "HOLD_PRIMARY_SOURCE_TRANSCRIPTION" || !f_h.is_positive() || !f_d.is_positive() {
        return Err(CoreError::ValueError(
            "invalid qext_maser_hz block".to_string(),
        ));
    }
    let h_over_d = f_h.checked_div(&f_d)?;
    let mut qm = BTreeMap::new();
    qm.insert("boundary_scope".to_string(), str_json("B_ext=Q_ext"));
    qm.insert("protium_hz".to_string(), pair_json(&f_h));
    qm.insert("protium_source".to_string(), str_json("Hellwig_1970"));
    qm.insert("deuterium_hz".to_string(), pair_json(&f_d));
    qm.insert("deuterium_source".to_string(), str_json("Wineland_Ramsey_1972"));
    qm.insert(
        "deuterium_provenance".to_string(),
        str_json("H_REFERENCED_NOT_INDEPENDENT"),
    );
    qm.insert("qext_H_over_D_exact".to_string(), pair_json(&h_over_d));
    qm.insert(
        "qext_H_over_D_6dp".to_string(),
        str_json(&format_fixed(&h_over_d, 6)?),
    );
    qm.insert("tritium_hz".to_string(), JsonValue::Null);
    qm.insert(
        "tritium_source".to_string(),
        str_json("Mathur_1967_untranscribed"),
    );
    qm.insert("tritium_gate".to_string(), str_json(t_gate));
    qm.insert(
        "spin_multiplet_gate".to_string(),
        str_json("HOLD_UNCALIBRATED_Q4_SPIN_MULTIPLET_MAP"),
    );

    let reduce_coupled_sensor_recurrence =
        |tag: &str, step_a: i64, mod_a: i64, step_b: i64, mod_b: i64, total_ticks: i64|
         -> Result<(i64, i64, String), CoreError> {
            if step_a <= 0
                || mod_a < 3 * step_a
                || step_b <= 0
                || mod_b < 3 * step_b
                || total_ticks < 3
            {
                return Err(CoreError::ValueError(
                    "each sensor cycle requires >= 3 integer ticks".to_string(),
                ));
            }
            let mut acc_a = 0i64;
            let mut acc_b = 0i64;
            let mut bips_a = 0i64;
            let mut bips_b = 0i64;
            let mut last_a = 0i64;
            let mut last_b = 0i64;
            let mut buf = String::new();
            for k in 1..=total_ticks {
                acc_a += step_a;
                if acc_a >= mod_a {
                    if k - last_a < 3 {
                        return Err(CoreError::ValueError(
                            "sensor A bip interval < 3 ticks".to_string(),
                        ));
                    }
                    acc_a -= mod_a;
                    bips_a += 1;
                    last_a = k;
                    buf.push_str(&format!("{}|k={}|ch=A|bip={}|rem={}\n", tag, k, bips_a, acc_a));
                }
                acc_b += step_b;
                if acc_b >= mod_b {
                    if k - last_b < 3 {
                        return Err(CoreError::ValueError(
                            "sensor B bip interval < 3 ticks".to_string(),
                        ));
                    }
                    acc_b -= mod_b;
                    bips_b += 1;
                    last_b = k;
                    buf.push_str(&format!("{}|k={}|ch=B|bip={}|rem={}\n", tag, k, bips_b, acc_b));
                }
            }
            if acc_a != 0 || acc_b != 0 || bips_a < 2 || bips_b < 2 {
                return Err(CoreError::ValueError(
                    "sensor window did not close cleanly".to_string(),
                ));
            }
            Ok((bips_a, bips_b, sha256_hex(buf.as_bytes())))
        };

    let (lam_ha_str, lam_hb_str) = match inputs.get("qext_optical_nm") {
        None => ("656.46", "486.27"),
        Some(v) => {
            let m = require_obj(v, "qext_optical_nm")?;
            let ha = match m.get("protium_balmer_alpha_vac_nm") {
                None => "656.46",
                Some(JsonValue::Str(s)) => s.as_str(),
                Some(o) => {
                    return Err(CoreError::TypeError(format!(
                        "protium_balmer_alpha_vac_nm must be string, got {}",
                        o.type_name()
                    )))
                }
            };
            let hb = match m.get("protium_balmer_beta_vac_nm") {
                None => "486.27",
                Some(JsonValue::Str(s)) => s.as_str(),
                Some(o) => {
                    return Err(CoreError::TypeError(format!(
                        "protium_balmer_beta_vac_nm must be string, got {}",
                        o.type_name()
                    )))
                }
            };
            (ha, hb)
        }
    };
    let lam_ha = parse_printed_rational(lam_ha_str, false, false)?;
    let lam_hb = parse_printed_rational(lam_hb_str, false, false)?;
    if !(lam_ha > lam_hb && lam_hb.is_positive()) {
        return Err(CoreError::ValueError(
            "require protium_balmer_alpha_vac_nm > protium_balmer_beta_vac_nm > 0".to_string(),
        ));
    }
    let qext_intra_h = lam_ha.checked_div(&lam_hb)?;
    let gcd_pos = |x: i64, y: i64| -> i64 {
        let mut a_v = x.abs();
        let mut b_v = y.abs();
        while b_v != 0 {
            let r = a_v % b_v;
            a_v = b_v;
            b_v = r;
        }
        a_v
    };
    let lcm_pos = |x: i64, y: i64| -> i64 { (x / gcd_pos(x, y)) * y };

    let bal_b_hat = &BigRat::from_i64_pair(1, 4)? - &BigRat::from_i64_pair(1, 16)?;
    let bal_a_hat = &BigRat::from_i64_pair(1, 4)? - &BigRat::from_i64_pair(1, 9)?;
    let native_intra = bal_b_hat.checked_div(&bal_a_hat)?;
    let b_step_a = bal_b_hat
        .num()
        .to_i64()
        .ok_or_else(|| CoreError::ValueError("bal_b_hat num overflow".to_string()))?;
    let b_mod_a = 2 * bal_b_hat
        .den()
        .to_i64()
        .ok_or_else(|| CoreError::ValueError("bal_b_hat den overflow".to_string()))?;
    let b_step_b = bal_a_hat
        .num()
        .to_i64()
        .ok_or_else(|| CoreError::ValueError("bal_a_hat num overflow".to_string()))?;
    let b_mod_b = 2 * bal_a_hat
        .den()
        .to_i64()
        .ok_or_else(|| CoreError::ValueError("bal_a_hat den overflow".to_string()))?;
    let mut ticks_balmer = lcm_pos(b_mod_a, b_mod_b);
    if ticks_balmer * b_step_a < 2 * b_mod_a || ticks_balmer * b_step_b < 2 * b_mod_b {
        ticks_balmer *= 2;
    }
    let (b_beta_bips, b_alpha_bips, sha_balmer) = reduce_coupled_sensor_recurrence(
        "balmer_beta_vs_alpha",
        b_step_a,
        b_mod_a,
        b_step_b,
        b_mod_b,
        ticks_balmer,
    )?;
    let sensor_intra = BigRat::from_i64_pair(b_beta_bips, b_alpha_bips)?;

    let co_d = &co_by_id["deuterium"];
    let dh_step_a = co_d
        .num()
        .to_i64()
        .ok_or_else(|| CoreError::ValueError("co_d num overflow".to_string()))?;
    let dh_mod_a = 3 * co_d
        .den()
        .to_i64()
        .ok_or_else(|| CoreError::ValueError("co_d den overflow".to_string()))?;
    let dh_step_b = co_h
        .num()
        .to_i64()
        .ok_or_else(|| CoreError::ValueError("co_h num overflow".to_string()))?;
    let dh_mod_b = 3 * co_h
        .den()
        .to_i64()
        .ok_or_else(|| CoreError::ValueError("co_h den overflow".to_string()))?;
    let mut ticks_dh = lcm_pos(dh_mod_a, dh_mod_b);
    if ticks_dh * dh_step_a < 2 * dh_mod_a || ticks_dh * dh_step_b < 2 * dh_mod_b {
        ticks_dh *= 2;
    }
    let (d_bips, h_bips, sha_dh) = reduce_coupled_sensor_recurrence(
        "coord0_D_vs_H",
        dh_step_a,
        dh_mod_a,
        dh_step_b,
        dh_mod_b,
        ticks_dh,
    )?;
    let sensor_dh = BigRat::from_i64_pair(d_bips, h_bips)?;

    let qext_intra_err_pct = (&(&native_intra - &qext_intra_h) * &BigRat::from_i64(100))
        .checked_div(&qext_intra_h)?;
    let abs_err_pct = qext_intra_err_pct.abs();
    let opt_src = if lam_ha_str == "656.46" && lam_hb_str == "486.27" {
        "hydrogen_shell_exact_series.csv#NIST_ASD_vac_nm"
    } else {
        "CUSTOM_QEXT_OPTICAL_OVERRIDE"
    };
    let opt_status = if abs_err_pct <= BigRat::from_i64_pair(7, 10_000)? {
        "AGREES_WITHIN_7E_MINUS_4_PCT"
    } else if abs_err_pct <= BigRat::from_i64_pair(1, 10)? {
        "WITHIN_1E_MINUS_1_PCT_EXCEEDS_7E_MINUS_4_PCT"
    } else {
        "DISCREPANT_EXCEEDS_1E_MINUS_1_PCT"
    };

    let make_ro = |cid: &str,
                   rkind: &str,
                   bscope: &str,
                   val_opt: Option<&BigRat>,
                   err_opt: Option<&BigRat>,
                   sensor_counts: Option<(i64, i64, i64)>,
                   src: &str,
                   ag: &str|
     -> Result<JsonValue, CoreError> {
        let mut m = BTreeMap::new();
        m.insert("comparison_id".to_string(), str_json(cid));
        m.insert("readout_kind".to_string(), str_json(rkind));
        m.insert("boundary_scope".to_string(), str_json(bscope));
        match val_opt {
            Some(vq) => {
                m.insert("value_exact".to_string(), pair_json(vq));
                m.insert("value_6dp".to_string(), str_json(&format_fixed(vq, 6)?));
            }
            None => {
                m.insert("value_exact".to_string(), JsonValue::Null);
                m.insert("value_6dp".to_string(), JsonValue::Null);
            }
        }
        if let Some((b_num, b_den, w_ticks)) = sensor_counts {
            m.insert("bips_numerator".to_string(), int_json(b_num));
            m.insert("bips_denominator".to_string(), int_json(b_den));
            m.insert("window_ticks".to_string(), int_json(w_ticks));
        }
        if let Some(eq) = err_opt {
            m.insert(
                "signed_pct_error_vs_table_6dp".to_string(),
                str_json(&format_fixed(eq, 6)?),
            );
        }
        m.insert("source_or_trace_id".to_string(), str_json(src));
        m.insert("agreement_status".to_string(), str_json(ag));
        Ok(JsonValue::Object(m))
    };

    let balmer_src = format!(
        "RC-049#coupled_rotor_w{}_{}v{}_sha256:{}",
        ticks_balmer,
        b_beta_bips,
        b_alpha_bips,
        &sha_balmer[..16]
    );
    let dh_src = format!(
        "RC-049#coupled_rotor_w{}_{}v{}_sha256:{}",
        ticks_dh,
        d_bips,
        h_bips,
        &sha_dh[..16]
    );
    let readout_ledger = vec![
        make_ro(
            "intra_isotope_H_D_T_balmer_beta_over_alpha_table",
            "shell_table_ratio",
            "B_shell_D0",
            Some(&native_intra),
            None,
            None,
            "RC-049#closed_form_shell_table",
            "EXACT_ACROSS_PROTIUM_DEUTERIUM_TRITIUM",
        )?,
        make_ro(
            "intra_isotope_H_D_T_balmer_beta_over_alpha_sensor",
            "declared_coupled_rotor_demo",
            "B_sensor_D0",
            Some(&sensor_intra),
            None,
            Some((b_beta_bips, b_alpha_bips, ticks_balmer)),
            &balmer_src,
            if sensor_intra == native_intra {
                "EXACT_MATCH_TO_SHELL_TABLE"
            } else {
                "SENSOR_TABLE_MISMATCH"
            },
        )?,
        make_ro(
            "protium_balmer_beta_over_alpha_qext_nm",
            "qext_wavelength_nm",
            "B_ext=Q_ext",
            Some(&qext_intra_h),
            Some(&qext_intra_err_pct),
            None,
            opt_src,
            opt_status,
        )?,
        make_ro(
            "cross_isotope_D_over_H_coord0_table",
            "shell_table_ratio",
            "B_shell_D0",
            Some(&d_over_h_shell),
            None,
            None,
            "RC-049#coord0_chiral_beat_table",
            "BARE_COORD0_CHIRAL_BEAT_RATIO",
        )?,
        make_ro(
            "cross_isotope_D_over_H_sensor_bip",
            "declared_coupled_rotor_demo",
            "B_sensor_D0",
            Some(&sensor_dh),
            None,
            Some((d_bips, h_bips, ticks_dh)),
            &dh_src,
            if sensor_dh == d_over_h_shell {
                "EXACT_MATCH_TO_BARE_COORD0_TABLE"
            } else {
                "SENSOR_TABLE_MISMATCH"
            },
        )?,
        make_ro(
            "cross_isotope_D_T_over_H_qext_nm",
            "qext_wavelength_nm",
            "B_ext=Q_ext",
            None,
            None,
            None,
            "UNTRANSCRIBED_NIST_ISOTOPE_NM",
            "HOLD_UNFOLDED_CORE_SHELL_MASS_OCTAVE",
        )?,
    ];

    let passivity_audit = run_committed_edge_passivity_audit("rc049_hdt_sensor", 4, 12, 2)?;

    let mut out = BTreeMap::new();
    out.insert("enclosure_L".to_string(), int_json(enc_l));
    out.insert("carrier_RD".to_string(), int_json(rd_12));
    out.insert(
        "all_intra_isotope_balmer_27_20".to_string(),
        int_json(all_balmer_27_20),
    );
    out.insert(
        "D_over_H_shell_ratio".to_string(),
        pair_json(&d_over_h_shell),
    );
    out.insert(
        "T1_over_H_shell_ratio".to_string(),
        pair_json(&t1_over_h_shell),
    );
    out.insert(
        "T2_over_H_shell_ratio".to_string(),
        pair_json(&t2_over_h_shell),
    );
    out.insert("isotopes".to_string(), JsonValue::Array(iso_out));
    out.insert("internal_legs".to_string(), JsonValue::Array(legs_out));
    out.insert("qext_maser_audit".to_string(), JsonValue::Object(qm));
    out.insert(
        "wavelength_readout_ledger".to_string(),
        JsonValue::Array(readout_ledger),
    );
    out.insert("passivity_audit".to_string(), passivity_audit);
    Ok(JsonValue::Object(out))
}

// ---------------------------------------------------------------------------
// RC-050: dec_tetratrion_decay_and_hdt_stability
// ---------------------------------------------------------------------------

pub fn op_dec_tetratrion_decay_and_hdt_stability(
    inputs: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, CoreError> {
    let enc_l = require_i64(inputs, "enclosure_L")?;
    if enc_l < 6 || enc_l % 2 != 0 {
        return Err(CoreError::ValueError(format!(
            "enclosure_L must be even >= 6, got {}",
            enc_l
        )));
    }
    let parse_pq = |key: &str, exp_p: i64, exp_q: i64| -> Result<(i64, i64), CoreError> {
        let arr = require_array(inputs, key)?;
        if arr.len() != 2 {
            return Err(CoreError::ValueError(format!("{} must be [p, q]", key)));
        }
        let p_v = match &arr[0] {
            JsonValue::Int(i) => i
                .to_i64()
                .ok_or_else(|| CoreError::ValueError("p overflow".to_string()))?,
            _ => return Err(CoreError::TypeError("p must be int".to_string())),
        };
        let q_v = match &arr[1] {
            JsonValue::Int(i) => i
                .to_i64()
                .ok_or_else(|| CoreError::ValueError("q overflow".to_string()))?,
            _ => return Err(CoreError::TypeError("q must be int".to_string())),
        };
        if p_v != exp_p || q_v != exp_q {
            return Err(CoreError::ValueError(format!(
                "{} must equal [{}, {}]",
                key, exp_p, exp_q
            )));
        }
        Ok((p_v, q_v))
    };

    let (p34, q34) = parse_pq("parent_pq", 3, 4)?;
    let (p33, q33) = parse_pq("daughter_core_pq", 3, 3)?;
    let (p12, q12) = parse_pq("shell_carrier_pq", 1, 2)?;

    let sys_raw = require_array(inputs, "systems")?;
    if sys_raw.is_empty() {
        return Err(CoreError::ValueError("systems must be non-empty".to_string()));
    }
    let qext_raw = require_obj(
        require_field(inputs, "qext_rest_targets_MeV")?,
        "qext_rest_targets_MeV",
    )?;

    let pi_34 = q34.pow(p34 as u32) + q34;
    let rd_34 = 2 * pi_34 + 1;
    let min_34 = if rd_34 < enc_l { rd_34 } else { enc_l };
    let pd_sup_34 = (p34 + q34) * min_34;
    let qd_sup_34 = (p34 + q34) * if rd_34 > enc_l { rd_34 - enc_l } else { 0 };

    let pi_33 = q33.pow(p33 as u32) + q33;
    let rd_33 = 2 * pi_33 + 1;
    let min_33 = if rd_33 < enc_l { rd_33 } else { enc_l };
    let pd_sup_33 = (p33 + q33) * min_33;
    let qd_sup_33 = (p33 + q33) * if rd_33 > enc_l { rd_33 - enc_l } else { 0 };

    let pi_12 = q12.pow(p12 as u32) + q12;
    let rd_12 = 2 * pi_12 + 1;
    let min_12 = if rd_12 < enc_l { rd_12 } else { enc_l };
    let pd_sup_12 = (p12 + q12) * min_12;
    let qd_sup_12 = (p12 + q12) * if rd_12 > enc_l { rd_12 - enc_l } else { 0 };

    let cp_parent = ChiralPair4::from_lanes(TRIT_DWELL, TRIT_HINGE)?;
    let cp_33 = ChiralPair4::from_lanes(TRIT_ALPHA, TRIT_HINGE)?;
    let cp_12 = cp_33.chiral_flip();
    if !cp_parent.has_hinge() || !cp_33.has_hinge() || !cp_12.has_hinge() {
        return Err(CoreError::ValueError(
            "mandatory 0_H missing in decay motifs".to_string(),
        ));
    }
    let chi_parent = i64::from(cp_parent.net_charge());
    let chi_33 = i64::from(cp_33.net_charge());
    let chi_12 = i64::from(cp_12.net_charge());
    let chiral_conserved = if chi_parent == chi_33 + chi_12 { 1i64 } else { 0i64 };

    let delta_pi_core = pi_34 - pi_33;
    let delta_rd_core = rd_34 - rd_33;
    let open_duon_pi = delta_pi_core - pi_12;
    let open_duon_rd = delta_rd_core - rd_12;
    let c6_pressure_drop = pd_sup_34 - pd_sup_33;

    let (endo_slots, exo_slots, rotor_word) = run_q4_mu_impedance_rotor(rd_33, rd_34)?;
    if rotor_word.hinge_count() as i64 != endo_slots || rotor_word.polar_count() as i64 != exo_slots
    {
        return Err(CoreError::ValueError(
            "rotor TritWord lane partition mismatch".to_string(),
        ));
    }
    let rotor_rem = (TAU_ROTOR_MICROSLOTS * delta_rd_core) - (endo_slots * TAU_ROTOR_CAP_4D);
    if endo_slots + exo_slots != TAU_ROTOR_MICROSLOTS {
        return Err(CoreError::ValueError("rotor microslot sum mismatch".to_string()));
    }
    let vis_frac = BigRat::from_i64_pair(endo_slots, TAU_ROTOR_MICROSLOTS)?;
    let miss_frac = BigRat::from_i64_pair(exo_slots, TAU_ROTOR_MICROSLOTS)?;
    let matches_tau = if endo_slots == 19 && exo_slots == 31 && rotor_rem == 0 {
        1i64
    } else {
        0i64
    };

    let three_quarters = BigRat::from_i64_pair(3, 4)?;
    let mut systems_out = Vec::with_capacity(sys_raw.len());
    let mut seen_sids = BTreeSet::new();
    for v in sys_raw {
        let item = require_obj(v, "system")?;
        let sid = require_str(item, "id")?;
        if sid.is_empty() || !seen_sids.insert(sid.to_string()) {
            return Err(CoreError::ValueError(format!(
                "invalid or duplicate system id {:?} in RC-050",
                sid
            )));
        }
        let n_33 = require_i64(item, "n_33")?;
        let n_34 = require_i64(item, "n_34")?;
        let n_12 = require_i64(item, "n_12")?;
        let hinges = require_i64(item, "hinges")?;
        let exp_rc050 = match sid {
            "free_neutron" => Some((0i64, 1i64, 0i64, 1i64)),
            "protium" => Some((1, 0, 1, 1)),
            "deuterium" => Some((1, 1, 1, 1)),
            "tritium" => Some((1, 2, 1, 1)),
            _ => None,
        };
        if let Some(exp_s) = exp_rc050 {
            if (n_33, n_34, n_12, hinges) != exp_s {
                return Err(CoreError::ValueError(format!(
                    "RC-050 system id {:?} requires inventory {:?}, got {:?}",
                    sid,
                    exp_s,
                    (n_33, n_34, n_12, hinges)
                )));
            }
        }
        let baryons = n_33 + n_34;
        let max_hinges = if baryons <= 2 { 1 } else { baryons - 1 };
        if !(0..=2).contains(&n_33)
            || n_34 < 0
            || !(0..=2).contains(&n_12)
            || baryons < 1
            || hinges < 1
            || hinges > max_hinges
        {
            return Err(CoreError::ValueError(format!(
                "invalid single-C6 system {} (multi-1:2 heavy systems belong in RC-052)",
                sid
            )));
        }

        let pi_c = n_33 * pi_33 + n_34 * pi_34;
        let rd_c = if baryons == 1 {
            2 * pi_c + hinges
        } else {
            pi_c + hinges
        };
        let excess_34 = if n_34 > n_33 { n_34 - n_33 } else { 0 };
        let photon_shells = if n_12 >= 1 { 1i64 } else { 0i64 };

        let (beta_active, d_counts, d_pi, dec_dpi, open_shed, regime) = if excess_34 > 0 {
            let dc = [n_33 + 1, n_34 - 1, n_12 + 1];
            let dp = dc[0] * pi_33 + dc[1] * pi_34;
            let reg = if n_33 == 0 {
                "BETA_DECAY_TO_PROTIUM"
            } else {
                "BETA_DECAY_AND_PHOTON_SHELLS"
            };
            (1i64, dc, dp, pi_c - dp, 1i64, reg)
        } else {
            let dc = [n_33, n_34, n_12];
            let reg = if n_34 == 0 {
                "CORE_STABLE_PHOTON_SHELLS"
            } else {
                "FUSION_STABILIZED_PHOTON_SHELLS"
            };
            (0i64, dc, pi_c, 0i64, 0i64, reg)
        };

        let co_beat = if n_12 >= 1 {
            BigRat::from_i64_pair(rd_c, rd_c + rd_12)?
        } else {
            BigRat::zero()
        };
        let ly_duad = &three_quarters * &co_beat;

        let mut sm = BTreeMap::new();
        sm.insert("id".to_string(), str_json(sid));
        sm.insert(
            "species_tuple".to_string(),
            str_json(&format!("({},{},{})", n_33, n_34, n_12)),
        );
        sm.insert("hinges".to_string(), int_json(hinges));
        sm.insert("Pi_core".to_string(), int_json(pi_c));
        sm.insert("RD_core".to_string(), int_json(rd_c));
        sm.insert("excess_34_over_33".to_string(), int_json(excess_34));
        sm.insert("beta_decay_active".to_string(), int_json(beta_active));
        sm.insert(
            "daughter_counts".to_string(),
            JsonValue::Array(d_counts.iter().map(|&x| int_json(x)).collect()),
        );
        sm.insert("daughter_Pi_core".to_string(), int_json(d_pi));
        sm.insert("decay_delta_Pi".to_string(), int_json(dec_dpi));
        sm.insert("open_duon_neutrino_shed".to_string(), int_json(open_shed));
        sm.insert(
            "seated_duad_photon_shells".to_string(),
            int_json(photon_shells),
        );
        sm.insert("co_chiral_beat".to_string(), pair_json(&co_beat));
        sm.insert("lyman_alpha_duad".to_string(), pair_json(&ly_duad));
        sm.insert("regime".to_string(), str_json(regime));
        systems_out.push(JsonValue::Object(sm));
    }

    let n_str = require_str(qext_raw, "neutron")?;
    let p_str = require_str(qext_raw, "proton")?;
    let e_str = require_str(qext_raw, "e_minus")?;
    let e_n = parse_printed_rational(n_str, false, false)?;
    let e_p = parse_printed_rational(p_str, false, false)?;
    let e_e = parse_printed_rational(e_str, false, false)?;
    let q_beta = &(&e_n - &e_p) - &e_e;
    if !q_beta.is_positive() {
        return Err(CoreError::ValueError(
            "free-neutron Q_beta must be positive".to_string(),
        ));
    }

    let make_motif = |p: i64, q: i64, state: &str, chi: i64, pi: i64, rd: i64, pd: i64, qd: i64| {
        let mut m = BTreeMap::new();
        m.insert("support".to_string(), str_json(&format!("{}:{}:{}", p, q, enc_l)));
        m.insert("shell_state".to_string(), str_json(state));
        m.insert("chi".to_string(), int_json(chi));
        m.insert("Pi".to_string(), int_json(pi));
        m.insert("RD".to_string(), int_json(rd));
        m.insert("PD_sup".to_string(), int_json(pd));
        m.insert("QD_sup".to_string(), int_json(qd));
        JsonValue::Object(m)
    };

    let mut qa = BTreeMap::new();
    qa.insert("boundary_scope".to_string(), str_json("B_ext=Q_ext"));
    qa.insert("Q_beta_exact_MeV".to_string(), pair_json(&q_beta));
    qa.insert(
        "Q_beta_6dp_MeV".to_string(),
        str_json(&format_fixed(&q_beta, 6)?),
    );
    qa.insert(
        "visible_19_50_6dp_MeV".to_string(),
        str_json(&format_fixed(&(&q_beta * &vis_frac), 6)?),
    );
    qa.insert(
        "open_duon_31_50_6dp_MeV".to_string(),
        str_json(&format_fixed(&(&q_beta * &miss_frac), 6)?),
    );
    qa.insert(
        "spin_multiplet_gate".to_string(),
        str_json("HOLD_UNCALIBRATED_Q4_SPIN_MULTIPLET_MAP"),
    );

    let mut out = BTreeMap::new();
    out.insert("enclosure_L".to_string(), int_json(enc_l));
    out.insert(
        "closure_rule_scope".to_string(),
        str_json("single_c6_unscreened"),
    );
    out.insert(
        "parent_motif".to_string(),
        make_motif(p34, q34, "E2_0_hexon", chi_parent, pi_34, rd_34, pd_sup_34, qd_sup_34),
    );
    out.insert(
        "daughter_core_motif".to_string(),
        make_motif(p33, q33, "E2_pm_hexon", chi_33, pi_33, rd_33, pd_sup_33, qd_sup_33),
    );
    out.insert(
        "co_created_shell_carrier".to_string(),
        make_motif(p12, q12, "E2_pm_hexon", chi_12, pi_12, rd_12, pd_sup_12, qd_sup_12),
    );
    out.insert("chiral_charge_conserved".to_string(), int_json(chiral_conserved));
    out.insert("delta_Pi_core".to_string(), int_json(delta_pi_core));
    out.insert("delta_RD_core".to_string(), int_json(delta_rd_core));
    out.insert("open_duon_Pi_budget".to_string(), int_json(open_duon_pi));
    out.insert("open_duon_RD_budget".to_string(), int_json(open_duon_rd));
    out.insert("c6_core_pressure_drop".to_string(), int_json(c6_pressure_drop));
    out.insert("open_duon_seat_mode".to_string(), str_json("open_duon"));
    out.insert("passive_sensor_unseated_pass".to_string(), int_json(1));
    out.insert("rotor_endo_slots".to_string(), int_json(endo_slots));
    out.insert("rotor_exo_slots".to_string(), int_json(exo_slots));
    out.insert("rotor_remainder".to_string(), int_json(rotor_rem));
    out.insert("visible_seated_fraction".to_string(), pair_json(&vis_frac));
    out.insert("unseated_open_duon_fraction".to_string(), pair_json(&miss_frac));
    out.insert("matches_tau_rc027_partition".to_string(), int_json(matches_tau));
    out.insert("systems".to_string(), JsonValue::Array(systems_out));
    out.insert("qext_beta_decay_audit".to_string(), JsonValue::Object(qa));
    Ok(JsonValue::Object(out))
}

// ---------------------------------------------------------------------------
// RC-051: dec_scale_invariant_rings_and_star_orbits
// ---------------------------------------------------------------------------

pub fn op_dec_scale_invariant_rings_and_star_orbits(
    inputs: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, CoreError> {
    let sweep_raw = require_array(inputs, "enclosure_sweep")?;
    let res_raw = require_array(inputs, "resonances")?;
    let c3 = require_i64(inputs, "c3")?;
    let carrier_rd = require_i64(inputs, "carrier_rd")?;
    if sweep_raw.is_empty() || res_raw.is_empty() || c3 <= 0 || carrier_rd < 1 {
        return Err(CoreError::ValueError(
            "invalid RC-051 inputs".to_string(),
        ));
    }

    let mut sweep_out = Vec::with_capacity(sweep_raw.len());
    let mut even_all_zero = 1i64;
    let mut odd_all_shed = 1i64;

    for v in sweep_raw {
        let l_val = match v {
            JsonValue::Int(i) => i
                .to_i64()
                .ok_or_else(|| CoreError::ValueError("L overflow".to_string()))?,
            _ => return Err(CoreError::TypeError("L must be int".to_string())),
        };
        if l_val < 6 {
            return Err(CoreError::ValueError(format!("enclosure L < 6: {}", l_val)));
        }
        let rho = if carrier_rd < l_val { carrier_rd } else { l_val };
        let p_d = c3 * rho;
        let is_even = l_val % 2 == 0;
        let c_close = if is_even { c3 * l_val } else { c3 * (l_val - 1) };
        let delta_c = p_d - c_close;
        let x_shed = if delta_c > 0 { delta_c } else { 0 };
        let regime = if x_shed > 0 {
            "YRO_GAP_CLEARING_KICK"
        } else if is_even && delta_c == 0 {
            "SEATED_EVEN_SHELL"
        } else {
            "DEFICIT_UNSEATED"
        };
        if is_even && (x_shed != 0 || delta_c != 0) {
            even_all_zero = 0;
        }
        if !is_even && x_shed <= 0 {
            odd_all_shed = 0;
        }
        let mut sm = BTreeMap::new();
        sm.insert("L".to_string(), int_json(l_val));
        sm.insert("is_even".to_string(), int_json(if is_even { 1 } else { 0 }));
        sm.insert("rho_omega".to_string(), int_json(rho));
        sm.insert("P_D".to_string(), int_json(p_d));
        sm.insert("C_close".to_string(), int_json(c_close));
        sm.insert("delta_close".to_string(), int_json(delta_c));
        sm.insert("X_shedding".to_string(), int_json(x_shed));
        sm.insert("regime".to_string(), str_json(regime));
        sweep_out.push(JsonValue::Object(sm));
    }

    let mut res_out = Vec::with_capacity(res_raw.len());
    let mut all_radical_free_exact = 1i64;
    for v in res_raw {
        let item = require_obj(v, "resonance")?;
        let rid = require_str(item, "id")?;
        let rank = require_i64(item, "rank")?;
        let domain = require_str(item, "domain")?;
        let p = require_i64(item, "p")?;
        let q = require_i64(item, "q")?;
        let comp_kind = require_str(item, "comparison_kind")?;
        let derived_regime = match comp_kind {
            "gap_locator" => "YRO_GAP_CLEARING_LOCATOR",
            "ring_boundary" => "BOUNDARY_CADENCE_STEP",
            "orbital_commensurability" => {
                if rank == 1 {
                    "SEATED_COMMENSURABLE_SHELL"
                } else {
                    "SEATED_CONCENTRIC_SHELL"
                }
            }
            other => {
                return Err(CoreError::ValueError(format!(
                    "invalid comparison_kind on {}: {:?}",
                    rid, other
                )))
            }
        };
        if (rank != 1 && rank != 2) || !(p > q && q >= 1) {
            return Err(CoreError::ValueError(format!(
                "invalid resonance parameters on {}",
                rid
            )));
        }
        let biz = BigRat::new(BigInt::from_i64(p), BigInt::from_i64(q))?;
        let r_cubed = &biz * &biz;
        let check_resid = &(&r_cubed * &BigRat::from_i64(q * q)) - &BigRat::from_i64(p * p);
        if !check_resid.is_zero() {
            all_radical_free_exact = 0;
        }
        let mut rm = BTreeMap::new();
        rm.insert("id".to_string(), str_json(rid));
        rm.insert("rank".to_string(), int_json(rank));
        rm.insert("domain".to_string(), str_json(domain));
        rm.insert("comparison_kind".to_string(), str_json(comp_kind));
        rm.insert("p".to_string(), int_json(p));
        rm.insert("q".to_string(), int_json(q));
        rm.insert("biz_TF".to_string(), pair_json(&biz));
        rm.insert("radius_ratio_cubed".to_string(), pair_json(&r_cubed));
        rm.insert(
            "radius_ratio_cubed_6dp".to_string(),
            str_json(&format_fixed(&r_cubed, 6)?),
        );
        rm.insert("radical_free_residual".to_string(), pair_json(&check_resid));
        rm.insert("regime".to_string(), str_json(derived_regime));
        res_out.push(JsonValue::Object(rm));
    }

    let mut out = BTreeMap::new();
    out.insert("carrier_rd".to_string(), int_json(carrier_rd));
    out.insert("sweep_count".to_string(), int_json(sweep_out.len() as i64));
    out.insert(
        "resonance_count".to_string(),
        int_json(res_out.len() as i64),
    );
    out.insert(
        "even_enclosures_all_seated".to_string(),
        int_json(even_all_zero),
    );
    out.insert(
        "odd_enclosures_all_yro_clearing".to_string(),
        int_json(odd_all_shed),
    );
    out.insert(
        "all_radical_free_exact".to_string(),
        int_json(all_radical_free_exact),
    );
    out.insert("enclosure_sweep".to_string(), JsonValue::Array(sweep_out));
    out.insert("resonances".to_string(), JsonValue::Array(res_out));
    out.insert(
        "o0_solar_gate".to_string(),
        str_json("PRESERVED_SEPARATE_IN_RC040"),
    );
    out.insert(
        "empirical_ephemeris_quarantine".to_string(),
        str_json("Q_EXT_SEPARATE_FROM_D0_CADENCE_LAW"),
    );
    Ok(JsonValue::Object(out))
}

// ---------------------------------------------------------------------------
// RC-052: dec_heavy_metals_frg_and_awareness_shells
// ---------------------------------------------------------------------------

fn coord0_gamma_m(m: i64) -> Result<i64, CoreError> {
    if m < 2 {
        return Err(CoreError::ValueError(format!(
            "coord0 group m must be >= 2, got {}",
            m
        )));
    }
    if m == 2 {
        Ok(0)
    } else {
        Ok(m * (m + 1) - 6)
    }
}

fn rat_slash(q: &BigRat) -> String {
    let [n, d] = q.canonical_pair();
    format!("{}/{}", n, d)
}

fn run_heavy_isotope_passivity_audit(
    iso_specs: &[(String, i64, i64, i64)],
) -> Result<JsonValue, CoreError> {
    if iso_specs.is_empty() {
        return Err(CoreError::ValueError(
            "iso_specs must be non-empty".to_string(),
        ));
    }
    let steps = 12i64;
    let sensor_threshold = 2u32;

    let replay = |trace_enabled: bool| -> (Vec<u8>, i64, i64, i64, i64) {
        let mut buf = String::new();
        let mut sensor_in = 0i64;
        let mut sensor_out = 0i64;
        let mut sensor_bips = 0i64;
        let mut edge_cnt = 0i64;
        for (iid, z_val, a_val, outer_s) in iso_specs {
            let n_34 = a_val - z_val;
            let carrier_n = outer_s + (n_34 % 2);
            for cid in 0..carrier_n {
                let mut v = ((z_val + a_val + cid) & 15) as u32;
                let mut anc = ((z_val + cid) & 3) as u32;
                let chi_mu = if cid % 2 == 0 { 1i64 } else { -1i64 };
                let mut prev_inside = v.count_ones() >= sensor_threshold;
                let mut visited_sensor = prev_inside;
                let start_v = v;
                let mut phase_legs = 0i64;
                let mut hinge_seen = false;
                for k in 1..=steps {
                    let slot = ((cid + k) % 3) as usize;
                    let mut avail = [0u32; 3];
                    let mut ai = 0usize;
                    for bit in 0..4u32 {
                        if bit != anc {
                            avail[ai] = bit;
                            ai += 1;
                        }
                    }
                    let edge_bit = avail[slot];
                    let v_next = v ^ (1u32 << edge_bit);
                    let role = if k % 3 == 1 {
                        "+1"
                    } else if k % 3 == 2 {
                        "0_H"
                    } else {
                        "-1"
                    };
                    let pres = if chi_mu > 0 { "AO" } else { "OA" };
                    buf.push_str(&format!(
                        "{}|k={}|c={}|v={:02}->e{}->{:02}|role={}|chi={}\n",
                        iid, k, cid, v, edge_bit, v_next, role, pres
                    ));
                    edge_cnt += 1;
                    if trace_enabled {
                        let was_inside = prev_inside;
                        let now_inside = v_next.count_ones() >= sensor_threshold;
                        if !was_inside && now_inside {
                            sensor_in += 1;
                        } else if was_inside && !now_inside {
                            sensor_out += 1;
                        }
                        if now_inside {
                            visited_sensor = true;
                        }
                        prev_inside = now_inside;
                        if role == "0_H" {
                            hinge_seen = true;
                        } else {
                            phase_legs += 1;
                        }
                        if v_next == start_v && phase_legs >= 2 && hinge_seen {
                            if visited_sensor {
                                sensor_bips += 1;
                            }
                            phase_legs = 0;
                            hinge_seen = false;
                            visited_sensor = now_inside;
                        }
                    }
                    anc = edge_bit;
                    v = v_next;
                }
            }
        }
        (buf.into_bytes(), edge_cnt, sensor_in, sensor_out, sensor_bips)
    };

    let (bytes_on, edge_cnt, s_in, s_out, s_bips) = replay(true);
    let (bytes_off, _, _, _, _) = replay(false);
    let sha_on = sha256_hex(&bytes_on);
    let sha_off = sha256_hex(&bytes_off);
    if bytes_on != bytes_off || sha_on != sha_off {
        return Err(CoreError::ValueError(
            "passive sensor tracing altered heavy-isotope committed edge stream!".to_string(),
        ));
    }

    let mut pm = BTreeMap::new();
    pm.insert("committed_edge_count".to_string(), int_json(edge_cnt));
    pm.insert(
        "committed_edge_bytes".to_string(),
        int_json(bytes_on.len() as i64),
    );
    pm.insert(
        "committed_edges_trace_on_sha256".to_string(),
        str_json(&sha_on),
    );
    pm.insert(
        "committed_edges_trace_off_sha256".to_string(),
        str_json(&sha_off),
    );
    pm.insert("byte_for_byte_identical".to_string(), int_json(1));
    pm.insert("traced_sensor_inward".to_string(), int_json(s_in));
    pm.insert("traced_sensor_outward".to_string(), int_json(s_out));
    pm.insert(
        "traced_sensor_signed_net_outward".to_string(),
        int_json(s_out - s_in),
    );
    pm.insert("traced_sensor_bips".to_string(), int_json(s_bips));
    Ok(JsonValue::Object(pm))
}

struct HeavyIsoMeta {
    seat_decl: String,
    species_tuple: String,
    z: i64,
    a: i64,
    excess_34: i64,
    c_close_frg: i64,
    outer_l: i64,
    outer_s: i64,
    x_shedding: i64,
    rd_core_coord0: i64,
    outer_gate_density: BigRat,
    unpaired_34_contrast: BigRat,
    cond_core_co_beat: BigRat,
}

fn heavy_element_z(sym: &str) -> Option<i64> {
    match sym {
        "N" => Some(7),
        "O" => Some(8),
        "F" => Some(9),
        "Ne" => Some(10),
        "Na" => Some(11),
        "Mg" => Some(12),
        "Al" => Some(13),
        "Si" => Some(14),
        "P" => Some(15),
        "S" => Some(16),
        "Cl" => Some(17),
        "Ar" => Some(18),
        "K" => Some(19),
        "Ca" => Some(20),
        "Sc" => Some(21),
        "Ti" => Some(22),
        "V" => Some(23),
        "Cr" => Some(24),
        "Mn" => Some(25),
        "Fe" => Some(26),
        "Co" => Some(27),
        "Ni" => Some(28),
        "Cu" => Some(29),
        "Zn" => Some(30),
        "Ga" => Some(31),
        "Ge" => Some(32),
        "As" => Some(33),
        "Se" => Some(34),
        "Br" => Some(35),
        "Kr" => Some(36),
        "Rb" => Some(37),
        "Sr" => Some(38),
        "Y" => Some(39),
        "Zr" => Some(40),
        "Nb" => Some(41),
        "Mo" => Some(42),
        "Tc" => Some(43),
        "Ru" => Some(44),
        "Rh" => Some(45),
        "Pd" => Some(46),
        "Ag" => Some(47),
        "Cd" => Some(48),
        "In" => Some(49),
        "Sn" => Some(50),
        "Sb" => Some(51),
        "Te" => Some(52),
        "I" => Some(53),
        "Xe" => Some(54),
        "Cs" => Some(55),
        "Ba" => Some(56),
        "La" => Some(57),
        "Ce" => Some(58),
        "Pr" => Some(59),
        "Nd" => Some(60),
        "Pm" => Some(61),
        "Sm" => Some(62),
        "Eu" => Some(63),
        "Gd" => Some(64),
        "Tb" => Some(65),
        "Dy" => Some(66),
        "Ho" => Some(67),
        "Er" => Some(68),
        "Tm" => Some(69),
        "Yb" => Some(70),
        "Lu" => Some(71),
        "Hf" => Some(72),
        "Ta" => Some(73),
        "W" => Some(74),
        "Re" => Some(75),
        "Os" => Some(76),
        "Ir" => Some(77),
        "Pt" => Some(78),
        "Au" => Some(79),
        "Hg" => Some(80),
        "Tl" => Some(81),
        "Pb" => Some(82),
        "Bi" => Some(83),
        "Po" => Some(84),
        "At" => Some(85),
        "Rn" => Some(86),
        "Fr" => Some(87),
        "Ra" => Some(88),
        "Ac" => Some(89),
        "Th" => Some(90),
        "Pa" => Some(91),
        "U" => Some(92),
        "Np" => Some(93),
        "Pu" => Some(94),
        "Am" => Some(95),
        "Cm" => Some(96),
        "Bk" => Some(97),
        "Cf" => Some(98),
        "Es" => Some(99),
        "Fm" => Some(100),
        "Md" => Some(101),
        "No" => Some(102),
        "Lr" => Some(103),
        "Rf" => Some(104),
        "Db" => Some(105),
        "Sg" => Some(106),
        "Bh" => Some(107),
        "Hs" => Some(108),
        "Mt" => Some(109),
        "Ds" => Some(110),
        "Rg" => Some(111),
        "Cn" => Some(112),
        "Nh" => Some(113),
        "Fl" => Some(114),
        "Mc" => Some(115),
        "Lv" => Some(116),
        "Ts" => Some(117),
        "Og" => Some(118),
        _ => None,
    }
}

fn validate_heavy_isotope_id(iid: &str, z_val: i64, a_val: i64) -> Result<(), CoreError> {
    let parts: Vec<&str> = iid.split('_').collect();
    let head = parts[0];
    let is_alpha_sym = (1..=2).contains(&head.len()) && head.chars().all(|c| c.is_ascii_alphabetic());
    let norm_sym = if is_alpha_sym {
        let mut chs = head.chars();
        let first = chs.next().unwrap_or(' ').to_ascii_uppercase();
        let rest: String = chs.map(|c| c.to_ascii_lowercase()).collect();
        format!("{}{}", first, rest)
    } else {
        head.to_string()
    };
    let has_mass_tok =
        parts.len() >= 2 && !parts[1].is_empty() && parts[1].chars().all(|c| c.is_ascii_digit());
    if let Some(exp_z) = heavy_element_z(&norm_sym) {
        if head != norm_sym || z_val != exp_z {
            return Err(CoreError::ValueError(format!(
                "isotope id {:?} requires canonical symbol {:?} with Z={}, got Z={}",
                iid, norm_sym, exp_z, z_val
            )));
        }
        if has_mass_tok {
            let exp_a = parts[1].parse::<i64>().map_err(|_| {
                CoreError::ValueError(format!("invalid mass token in isotope id {:?}", iid))
            })?;
            if a_val != exp_a {
                return Err(CoreError::ValueError(format!(
                    "isotope id {:?} requires mass A={}, got A={}",
                    iid, exp_a, a_val
                )));
            }
        }
    } else if has_mass_tok && !head.is_empty() && head.chars().all(|c| c.is_ascii_alphabetic()) {
        return Err(CoreError::ValueError(format!(
            "unrecognized element symbol {:?} in isotope id {:?}",
            head, iid
        )));
    }
    Ok(())
}

fn resolve_verified_iso<'a>(
    by_iso: &'a BTreeMap<String, HeavyIsoMeta>,
    canonical_id: &str,
    exp_z: i64,
    exp_a: i64,
) -> Result<Option<&'a HeavyIsoMeta>, CoreError> {
    match by_iso.get(canonical_id) {
        None => Ok(None),
        Some(rec) => {
            if rec.z != exp_z || rec.a != exp_a {
                return Err(CoreError::ValueError(format!(
                    "catalog join {} requires (Z={}, A={}), got (Z={}, A={})",
                    canonical_id, exp_z, exp_a, rec.z, rec.a
                )));
            }
            Ok(Some(rec))
        }
    }
}

fn build_qext_heavy_isotope_observations(
    by_iso: &BTreeMap<String, HeavyIsoMeta>,
) -> Result<Vec<JsonValue>, CoreError> {
    let yb_171 = resolve_verified_iso(by_iso, "Yb_171", 70, 171)?;
    let yb_174 = resolve_verified_iso(by_iso, "Yb_174", 70, 174)?;
    let yb_176 = resolve_verified_iso(by_iso, "Yb_176", 70, 176)?;
    let pb_206 = resolve_verified_iso(by_iso, "Pb_206", 82, 206)?;
    let pb_207 = resolve_verified_iso(by_iso, "Pb_207", 82, 207)?;
    let pb_208 = resolve_verified_iso(by_iso, "Pb_208", 82, 208)?;
    let po_210 = resolve_verified_iso(by_iso, "Po_210", 84, 210)?;

    let (yb_c_nat, yb_c_map, yb_u_nat, yb_u_map) = match (yb_171, yb_174) {
        (Some(yb171), Some(_yb174)) => {
            let hyp = rat_slash(&yb171.unpaired_34_contrast);
            (
                format!("unpaired_34_contrast={}", hyp),
                "UNBOUND_M1_OPTICAL_ISOTOPE_CENTROID_MAP",
                format!("unpaired_34_contrast={} (unsplit)", hyp),
                "UNBOUND_M1_HYPERFINE_DOUBLET_SPLITTING_MAP",
            )
        }
        _ => (
            "UNCOMPUTED_MISSING_PREPARATION".to_string(),
            "MISSING_NATIVE_PREPARATION_IN_RUN",
            "UNCOMPUTED_MISSING_PREPARATION".to_string(),
            "MISSING_NATIVE_PREPARATION_IN_RUN",
        ),
    };

    let (yb_ee_native, yb_ee_map) = match (yb_174, yb_176) {
        (Some(y174), Some(y176)) => {
            let db = &y176.cond_core_co_beat - &y174.cond_core_co_beat;
            (
                format!("parity_contrast=0/1;delta_B_plus_core={}", rat_slash(&db)),
                "UNBOUND_M1_CORE_DRESSED_EVEN_EVEN_SHIFT_MAP",
            )
        }
        _ => (
            "UNCOMPUTED_MISSING_PREPARATION".to_string(),
            "MISSING_NATIVE_PREPARATION_IN_RUN",
        ),
    };

    let (pb_c_nat, pb_c_map, pb_u_nat, pb_u_map) = match (pb_207, pb_208) {
        (Some(pb207), Some(_pb208)) => {
            let hyp = rat_slash(&pb207.unpaired_34_contrast);
            (
                format!("unpaired_34_contrast={}", hyp),
                "UNBOUND_M1_OPTICAL_ISOTOPE_CENTROID_MAP",
                format!("unpaired_34_contrast={} (unsplit)", hyp),
                "UNBOUND_M1_HYPERFINE_SHARED_SCALE_MAP",
            )
        }
        _ => (
            "UNCOMPUTED_MISSING_PREPARATION".to_string(),
            "MISSING_NATIVE_PREPARATION_IN_RUN",
            "UNCOMPUTED_MISSING_PREPARATION".to_string(),
            "MISSING_NATIVE_PREPARATION_IN_RUN",
        ),
    };

    let (po_nat, po_map) = match (po_210, pb_206) {
        (Some(po), Some(_pb)) => (
            format!(
                "X_shedding={};atom_stoich=(82,124,82)+(2,2,0)+(0,0,2)",
                po.x_shedding
            ),
            "STOICHIOMETRY_BALANCED_DECAY_TRACE_AND_SURVIVAL_MAP_UNBOUND",
        ),
        _ => (
            "UNCOMPUTED_MISSING_PREPARATION".to_string(),
            "MISSING_NATIVE_PREPARATION_IN_RUN",
        ),
    };

    let specs: [(&str, &str, &str, &str, &str, &str, &str, &str, &str); 8] = [
        (
            "yb_398nm_171_centroid_vs_174",
            "Yb-171 vs Yb-174",
            "398.8 nm (6s2 1S0 -> 6s6p 1P1) centroid",
            "+939.78",
            "0.54",
            "MHz",
            "Banerjee_et_al_2003_EPL63_340",
            &yb_c_nat,
            yb_c_map,
        ),
        (
            "yb_398nm_171_F3_2_vs_174",
            "Yb-171(F'=3/2) vs Yb-174",
            "398.8 nm inverted HFS lower component",
            "+833.24",
            "0.75",
            "MHz",
            "Banerjee_et_al_2003_EPL63_340",
            &yb_u_nat,
            yb_u_map,
        ),
        (
            "yb_398nm_171_F1_2_vs_174",
            "Yb-171(F'=1/2) vs Yb-174",
            "398.8 nm inverted HFS upper component",
            "+1152.86",
            "0.60",
            "MHz",
            "Banerjee_et_al_2003_EPL63_340",
            &yb_u_nat,
            yb_u_map,
        ),
        (
            "yb_398nm_176_even_even_vs_174",
            "Yb-176 vs Yb-174",
            "398.8 nm even-even centroid shift",
            "-509.98",
            "0.75",
            "MHz",
            "Banerjee_et_al_2003_EPL63_340",
            &yb_ee_native,
            yb_ee_map,
        ),
        (
            "pb_283nm_207_centroid_vs_208",
            "Pb-207 vs Pb-208",
            "283.3 nm (6p2 3P0 -> 6p7s 3P1) centroid",
            "-46.6",
            "0.6",
            "10^-3 cm^-1",
            "Moscatelli_et_al_1982_JOSA72_918",
            &pb_c_nat,
            pb_c_map,
        ),
        (
            "pb_283nm_207_low_comp_vs_208",
            "Pb-207(low) vs Pb-208",
            "283.3 nm hyperfine lower component (shared HFS scale)",
            "-340.2",
            "0.7",
            "10^-3 cm^-1",
            "Moscatelli_et_al_1982_JOSA72_918",
            &pb_u_nat,
            pb_u_map,
        ),
        (
            "pb_283nm_207_high_comp_vs_208",
            "Pb-207(high) vs Pb-208",
            "283.3 nm hyperfine upper component (shared HFS scale)",
            "+100.1",
            "0.7",
            "10^-3 cm^-1",
            "Moscatelli_et_al_1982_JOSA72_918",
            &pb_u_nat,
            pb_u_map,
        ),
        (
            "po210_alpha_decay_daughter_and_t12",
            "Po-210 -> Pb-206 + alpha",
            "alpha-decay daughter & parent half-life",
            "138.3763",
            "0.0025",
            "d",
            "Kondev_2025_NDS201_346_ENSDF",
            &po_nat,
            po_map,
        ),
    ];

    let mut out = Vec::with_capacity(8);
    let mut val_by_id: BTreeMap<String, BigRat> = BTreeMap::new();
    for (obs_id, pair_lbl, line_desc, val_str, unc_str, unit_str, src_id, nat_cand, map_stat) in
        specs
    {
        let stripped = val_str.strip_prefix('+').unwrap_or(val_str);
        let val_q = parse_printed_rational(stripped, false, false)?;
        let unc_q = parse_printed_rational(unc_str, false, false)?;
        if !unc_q.is_positive() {
            return Err(CoreError::ValueError(format!(
                "uncertainty on {} must be positive",
                obs_id
            )));
        }
        val_by_id.insert(obs_id.to_string(), val_q.clone());
        let mut m = BTreeMap::new();
        m.insert("observation_id".to_string(), str_json(obs_id));
        m.insert("boundary_scope".to_string(), str_json("B_ext=Q_ext"));
        m.insert("isotope_comparison".to_string(), str_json(pair_lbl));
        m.insert("apparatus_observable".to_string(), str_json(line_desc));
        m.insert("measured_value_str".to_string(), str_json(val_str));
        m.insert("measured_value_exact".to_string(), pair_json(&val_q));
        m.insert("uncertainty_str".to_string(), str_json(unc_str));
        m.insert("uncertainty_exact".to_string(), pair_json(&unc_q));
        m.insert("unit".to_string(), str_json(unit_str));
        m.insert("source_citation".to_string(), str_json(src_id));
        m.insert("native_d0_candidate".to_string(), str_json(nat_cand));
        m.insert("observation_map_status".to_string(), str_json(map_stat));
        m.insert("signed_residual".to_string(), JsonValue::Null);
        m.insert(
            "comparison_status".to_string(),
            str_json("MEASUREMENT_AVAILABLE_RESIDUAL_UNCOMPUTED"),
        );
        out.push(JsonValue::Object(m));
    }
    let yb_w = (&(&BigRat::from_i64(2) * &val_by_id["yb_398nm_171_F3_2_vs_174"])
        + &val_by_id["yb_398nm_171_F1_2_vs_174"])
        .checked_div(&BigRat::from_i64(3))?;
    if yb_w != val_by_id["yb_398nm_171_centroid_vs_174"] {
        return Err(CoreError::ValueError(
            "171Yb (2F'+1)-weighted hyperfine components mismatch published centroid".to_string(),
        ));
    }
    Ok(out)
}

pub fn op_dec_heavy_metals_frg_and_awareness_shells(
    inputs: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, CoreError> {
    let c3 = require_i64(inputs, "c3")?;
    let max_group_m = require_i64(inputs, "max_group_m")?;
    let iso_raw = require_array(inputs, "isotopes")?;
    if c3 != 3 || !(3..=12).contains(&max_group_m) || iso_raw.is_empty() {
        return Err(CoreError::ValueError(
            "invalid RC-052 inputs".to_string(),
        ));
    }

    let pi_12 = 4i64;
    let rd_12 = 2 * pi_12 + 1;
    let pi_33 = 30i64;
    let rd_33 = 2 * pi_33 + 1;
    let pi_34 = 68i64;
    let rd_34 = 2 * pi_34 + 1;
    let min_34_c6 = if rd_34 < 6 { rd_34 } else { 6 };
    let min_33_c6 = if rd_33 < 6 { rd_33 } else { 6 };
    let c6_drop = 7 * min_34_c6 - 6 * min_33_c6; // 42 - 36 = 6

    let mut enclosure_ladder = Vec::with_capacity((max_group_m - 2) as usize);
    let mut running_sum = 0i64;
    for m_idx in 3..=max_group_m {
        let l_k = 2 * m_idx;
        running_sum += l_k;
        let closed_gamma = coord0_gamma_m(m_idx)?;
        if running_sum != closed_gamma {
            return Err(CoreError::ValueError(format!(
                "Coord-0 Gamma_{} mismatch",
                m_idx
            )));
        }
        let mut em = BTreeMap::new();
        em.insert("group_m".to_string(), int_json(m_idx));
        em.insert("enclosure_L".to_string(), int_json(l_k));
        em.insert("ring_capacity".to_string(), int_json(l_k));
        em.insert("cumulative_Gamma_m".to_string(), int_json(closed_gamma));
        enclosure_ladder.push(JsonValue::Object(em));
    }

    let base_34_12_contrast = &BigRat::from_i64_pair(rd_34, rd_34 - rd_12)?
        - &BigRat::from_i64_pair(rd_34, rd_34 + rd_12)?;
    let three_quarters = BigRat::from_i64_pair(3, 4)?;

    let mut isotopes_out = Vec::with_capacity(iso_raw.len());
    let mut passivity_specs = Vec::with_capacity(iso_raw.len());
    let mut by_iso: BTreeMap<String, HeavyIsoMeta> = BTreeMap::new();
    let mut seen_za: BTreeSet<(i64, i64)> = BTreeSet::new();
    let mut all_rg8_exact = 1i64;
    let mut all_frg_op_active = 1i64;
    let mut stabilized_count = 0i64;
    let mut expose_triggered_count = 0i64;
    let mut core_overload_open_count = 0i64;

    for v in iso_raw {
        let item = require_obj(v, "isotope")?;
        let iid = require_str(item, "id")?;
        let seat_decl = require_str(item, "coord0_seat_decl")?;
        let n_33 = require_i64(item, "n_33")?;
        let n_34 = require_i64(item, "n_34")?;
        let n_12 = require_i64(item, "n_12")?;
        if iid.is_empty() || by_iso.contains_key(iid) {
            return Err(CoreError::ValueError(format!(
                "invalid or duplicate isotope id {:?} in RC-052",
                iid
            )));
        }
        if n_33 < 7 || n_34 < n_33 || n_12 != n_33 {
            return Err(CoreError::ValueError(format!(
                "neutral multi-shell heavy system required on {:?}",
                iid
            )));
        }
        validate_heavy_isotope_id(iid, n_33, n_33 + n_34)?;
        if !seen_za.insert((n_33, n_33 + n_34)) {
            return Err(CoreError::ValueError(format!(
                "duplicate (Z={}, A={}) inventory on {:?}",
                n_33,
                n_33 + n_34,
                iid
            )));
        }

        let mut group_m = 3i64;
        while coord0_gamma_m(group_m)? < n_33 {
            group_m += 1;
        }
        if group_m > max_group_m {
            return Err(CoreError::ValueError(format!(
                "{} Z={} exceeds max_group_m={}",
                iid, n_33, max_group_m
            )));
        }
        let inner_filled = coord0_gamma_m(group_m - 1)?;
        let outer_l = 2 * group_m;
        let outer_s = n_33 - inner_filled;
        let open_gates = outer_l - outer_s;
        if !(1..=outer_l).contains(&outer_s) {
            return Err(CoreError::ValueError(format!(
                "invalid outer seat count s={} on {}",
                outer_s, iid
            )));
        }
        validate_coord0_seat_decl(seat_decl, n_33, n_33 + n_34, outer_l, outer_s)?;

        let rho_outer_12 = if rd_12 < outer_l { rd_12 } else { outer_l };
        let p_gate_12 = c3 * rho_outer_12;
        let kappa_ring = BigRat::from_i64_pair(outer_l, outer_l + rd_12)?;

        let direct_edge_w = BigRat::from_i64(p_gate_12);
        let inner_ret_w = -BigRat::from_i64(p_gate_12);
        let outer_peer_w = -(&kappa_ring * &BigRat::from_i64(p_gate_12));

        let mut t_val_0 = BigRat::zero();
        for _ in 0..n_33 {
            t_val_0 = &t_val_0 + &direct_edge_w;
        }
        let mut c_val_cross = BigRat::zero();
        for _ in 0..inner_filled {
            c_val_cross = &c_val_cross + &inner_ret_w;
        }
        for _ in 0..(outer_s - 1) {
            c_val_cross = &c_val_cross + &outer_peer_w;
        }

        let outer_paired_duads = outer_s / 2;
        let outer_unpaired_12 = outer_s % 2;
        let outer_net_chiral_current = outer_unpaired_12 * p_gate_12;
        let outer_standing_pressure = outer_s * p_gate_12;
        let rg1_direct_edge_count = n_33;
        let rg4_return_edge_count = inner_filled + (outer_s - 1);

        let t_val_recurrent = &t_val_0 + &c_val_cross;
        let rg8_resid = &(&t_val_recurrent - &t_val_0) - &c_val_cross;
        if !t_val_recurrent.is_positive() {
            return Err(CoreError::ValueError(format!(
                "expected positive rational T_val^x on {}",
                iid
            )));
        }
        if !rg8_resid.is_zero() {
            all_rg8_exact = 0;
        }
        let frg_screening_ratio = t_val_recurrent.checked_div(&t_val_0)?;
        let frg_co_beat =
            t_val_recurrent.checked_div(&(&t_val_recurrent + &BigRat::from_i64(p_gate_12)))?;
        let valence_s1_s2_duad = &three_quarters * &frg_co_beat;

        let (single_edge_id, single_edge_weight) = if outer_s >= 2 {
            ("e_outer_peer_0", outer_peer_w.clone())
        } else {
            ("e_inner_shield_0", inner_ret_w.clone())
        };
        let t_val_minus_1 = &t_val_recurrent - &single_edge_weight;
        if !t_val_minus_1.is_positive() {
            return Err(CoreError::ValueError(format!(
                "expected positive T_val_minus_1 on {}",
                iid
            )));
        }
        let s12_minus_1 = &three_quarters
            * &t_val_minus_1.checked_div(&(&t_val_minus_1 + &BigRat::from_i64(p_gate_12)))?;
        let t_val_restored = &t_val_minus_1 + &single_edge_weight;
        let s12_restored = &three_quarters
            * &t_val_restored.checked_div(&(&t_val_restored + &BigRat::from_i64(p_gate_12)))?;
        let restored_resid = &s12_restored - &valence_s1_s2_duad;
        let single_edge_op = if valence_s1_s2_duad != s12_minus_1 && restored_resid.is_zero() {
            1i64
        } else {
            0i64
        };
        let grouped_all_returns_active = if t_val_recurrent != t_val_0 { 1i64 } else { 0i64 };
        let frg_op = single_edge_op;
        if frg_op != 1 {
            all_frg_op_active = 0;
        }

        let pi_core_coord0 = n_33 * pi_33 + n_34 * pi_34;
        let rd_core_coord0 = pi_core_coord0 + 1;
        let cond_core_co_beat = BigRat::from_i64_pair(rd_core_coord0, rd_core_coord0 + rd_12)?;

        let unpaired_parity = vec![int_json(n_33 % 2), int_json(n_34 % 2), int_json(n_12 % 2)];
        let unpaired_34_contrast = if n_34 % 2 == 1 {
            &frg_screening_ratio * &base_34_12_contrast
        } else {
            BigRat::zero()
        };

        let excess_34 = n_34 - n_33;
        let adm_outer_dwell = if open_gates >= 1 { 1i64 } else { 0i64 };
        let inner_prev_l = 2 * (group_m - 1);
        let inner_prev_seat_adm = 0i64;
        let p_excess_34 = c6_drop * excess_34;
        let p_outer_sat = (1 - adm_outer_dwell) * (p_gate_12 * outer_l);
        let p_load_total = p_excess_34 + p_outer_sat;
        let c_close_frg = c6_drop * inner_filled;
        let delta_close_frg = p_load_total - c_close_frg;
        let x_shedding = if delta_close_frg > 0 { delta_close_frg } else { 0 };

        let total_rungs = group_m - 2;
        let (expose_top, exposed_rung, retained_inner_rungs, regime) =
            if x_shedding > 0 && open_gates == 0 {
                expose_triggered_count += 1;
                (
                    1i64,
                    total_rungs,
                    total_rungs - 1,
                    "CEILING_SATURATED_EXPOSE_TOP_SHEDDING",
                )
            } else if x_shedding > 0 {
                core_overload_open_count += 1;
                (
                    0i64,
                    0i64,
                    total_rungs,
                    "CORE_34_EXCESS_OVERLOAD_OPEN_VALENCE",
                )
            } else {
                stabilized_count += 1;
                let reg = if n_34 % 2 == 1 {
                    "FRG_STABILIZED_UNPAIRED_34_HYPERFINE"
                } else {
                    "FRG_STABILIZED_PAIRED_CLOCK_SHELL"
                };
                (0i64, 0i64, total_rungs, reg)
            };

        let rho_gate_outer = BigRat::from_i64_pair(outer_s, outer_l)?;
        let rho_gate_inner = BigRat::one();
        let radial_occ_slope = (-(&rho_gate_outer - &rho_gate_inner))
            .checked_div(&BigRat::from_i64(outer_l - inner_prev_l))?;

        let ring_inward_crossings = inner_filled + outer_s;
        let ring_outward_crossings = inner_filled + outer_s;
        let ring_net_stokes = ring_outward_crossings - ring_inward_crossings;

        let species_str = format!("({},{},{})", n_33, n_34, n_12);
        passivity_specs.push((iid.to_string(), n_33, n_33 + n_34, outer_s));
        by_iso.insert(
            iid.to_string(),
            HeavyIsoMeta {
                seat_decl: seat_decl.to_string(),
                species_tuple: species_str.clone(),
                z: n_33,
                a: n_33 + n_34,
                excess_34,
                c_close_frg,
                outer_l,
                outer_s,
                x_shedding,
                rd_core_coord0,
                outer_gate_density: rho_gate_outer.clone(),
                unpaired_34_contrast: unpaired_34_contrast.clone(),
                cond_core_co_beat: cond_core_co_beat.clone(),
            },
        );

        let mut im = BTreeMap::new();
        im.insert("id".to_string(), str_json(iid));
        im.insert("coord0_seat_decl".to_string(), str_json(seat_decl));
        im.insert("species_tuple".to_string(), str_json(&species_str));
        im.insert("Z".to_string(), int_json(n_33));
        im.insert("A".to_string(), int_json(n_33 + n_34));
        im.insert("excess_34".to_string(), int_json(excess_34));
        im.insert("group_m".to_string(), int_json(group_m));
        im.insert("inner_filled_12_gates".to_string(), int_json(inner_filled));
        im.insert("outer_enclosure_L".to_string(), int_json(outer_l));
        im.insert("outer_seats_s".to_string(), int_json(outer_s));
        im.insert("open_valence_gates".to_string(), int_json(open_gates));
        im.insert(
            "outer_dwell_admissible".to_string(),
            int_json(adm_outer_dwell),
        );
        im.insert("inner_ring_L".to_string(), int_json(inner_prev_l));
        im.insert(
            "inner_ring_seat_admissible".to_string(),
            int_json(inner_prev_seat_adm),
        );
        im.insert(
            "outer_paired_12_duads".to_string(),
            int_json(outer_paired_duads),
        );
        im.insert(
            "outer_net_chiral_current".to_string(),
            int_json(outer_net_chiral_current),
        );
        im.insert(
            "outer_standing_pressure".to_string(),
            int_json(outer_standing_pressure),
        );
        im.insert(
            "rg1_direct_edge_count".to_string(),
            int_json(rg1_direct_edge_count),
        );
        im.insert(
            "rg4_return_edge_count".to_string(),
            int_json(rg4_return_edge_count),
        );
        im.insert(
            "unpaired_parity".to_string(),
            JsonValue::Array(unpaired_parity),
        );
        im.insert("Pi_core_coord0".to_string(), int_json(pi_core_coord0));
        im.insert("RD_core_coord0".to_string(), int_json(rd_core_coord0));
        im.insert(
            "conditional_core_co_beat".to_string(),
            pair_json(&cond_core_co_beat),
        );
        im.insert("T_val_independent".to_string(), pair_json(&t_val_0));
        im.insert("C_val_cross_return".to_string(), pair_json(&c_val_cross));
        im.insert("T_val_recurrent".to_string(), pair_json(&t_val_recurrent));
        im.insert("rg8_identity_residual".to_string(), pair_json(&rg8_resid));
        im.insert(
            "frg_screening_ratio".to_string(),
            pair_json(&frg_screening_ratio),
        );
        im.insert("frg_valence_co_beat".to_string(), pair_json(&frg_co_beat));
        im.insert(
            "valence_S1_S2_duad".to_string(),
            pair_json(&valence_s1_s2_duad),
        );
        im.insert("single_edge_removed_id".to_string(), str_json(single_edge_id));
        im.insert(
            "T_val_single_edge_removed".to_string(),
            pair_json(&t_val_minus_1),
        );
        im.insert(
            "valence_S1_S2_single_edge_removed".to_string(),
            pair_json(&s12_minus_1),
        );
        im.insert(
            "valence_S1_S2_restored_residual".to_string(),
            pair_json(&restored_resid),
        );
        im.insert(
            "single_edge_operativity_Op".to_string(),
            int_json(single_edge_op),
        );
        im.insert(
            "single_edge_operativity_mode".to_string(),
            str_json("occupancy_assigned_algebraic_sensitivity"),
        );
        im.insert(
            "grouped_all_returns_active".to_string(),
            int_json(grouped_all_returns_active),
        );
        im.insert("frg_operativity_Op".to_string(), int_json(frg_op));
        im.insert(
            "unpaired_34_hyperfine_contrast".to_string(),
            pair_json(&unpaired_34_contrast),
        );
        im.insert("P_load_total".to_string(), int_json(p_load_total));
        im.insert("C_close_FRG".to_string(), int_json(c_close_frg));
        im.insert("delta_close_FRG".to_string(), int_json(delta_close_frg));
        im.insert("X_shedding".to_string(), int_json(x_shedding));
        im.insert("expose_top_triggered".to_string(), int_json(expose_top));
        im.insert("exposed_outer_rung".to_string(), int_json(exposed_rung));
        im.insert(
            "retained_inner_rungs".to_string(),
            int_json(retained_inner_rungs),
        );
        im.insert("outer_gate_density".to_string(), pair_json(&rho_gate_outer));
        im.insert(
            "intra_prep_radial_occupancy_slope".to_string(),
            pair_json(&radial_occ_slope),
        );
        im.insert(
            "ring_inward_crossings".to_string(),
            int_json(ring_inward_crossings),
        );
        im.insert(
            "ring_outward_crossings".to_string(),
            int_json(ring_outward_crossings),
        );
        im.insert(
            "ring_signed_net_crossings".to_string(),
            int_json(ring_net_stokes),
        );
        im.insert(
            "readout_kind".to_string(),
            str_json("frg_screened_ring_ratio"),
        );
        im.insert("regime".to_string(), str_json(regime));
        isotopes_out.push(JsonValue::Object(im));
    }

    let mut single_control_reos_audits = Vec::new();
    for (ref_id, ref_z, ref_a) in [
        ("Xe_132", 54i64, 132i64),
        ("Yb_174", 70, 174),
        ("Pb_208", 82, 208),
        ("Po_210", 84, 210),
    ] {
        if let Some(mref) = resolve_verified_iso(&by_iso, ref_id, ref_z, ref_a)? {
            let s_fix = mref.outer_s;
            let l_1 = mref.outer_l;
            let l_2 = l_1 + 2;
            let adm_2 = if l_2 - s_fix >= 1 { 1i64 } else { 0i64 };
            let min_12_l2 = if rd_12 < l_2 { rd_12 } else { l_2 };
            let p_2 = c6_drop * mref.excess_34 + (1 - adm_2) * (c3 * min_12_l2 * l_2);
            let x_2_int = if p_2 > mref.c_close_frg {
                p_2 - mref.c_close_frg
            } else {
                0
            };
            let rho_1 = BigRat::from_i64_pair(s_fix, l_1)?;
            let rho_2 = BigRat::from_i64_pair(s_fix, l_2)?;
            let k_1 = BigRat::from_i64(l_1);
            let k_2 = BigRat::from_i64(l_2);
            let dk = BigRat::from_i64(l_2 - l_1);
            let x_1 = BigRat::from_i64(mref.x_shedding);
            let x_2 = BigRat::from_i64(x_2_int);
            let lam_rho = (-(&rho_2 - &rho_1)).checked_div(&dk)?;
            let lam_x = (-(&x_2 - &x_1)).checked_div(&dk)?;
            let mut sm = BTreeMap::new();
            sm.insert(
                "audit_id".to_string(),
                str_json(&format!("{}_fixed_inventory_enclosure_step", ref_id)),
            );
            sm.insert("comparison_kind".to_string(), str_json("single_control_reos"));
            sm.insert("fixed_species_tuple".to_string(), str_json(&mref.species_tuple));
            sm.insert("fixed_outer_seats_s".to_string(), int_json(s_fix));
            sm.insert("control_name".to_string(), str_json("outer_enclosure_L"));
            sm.insert("control_1".to_string(), pair_json(&k_1));
            sm.insert("control_2".to_string(), pair_json(&k_2));
            sm.insert("density_1".to_string(), pair_json(&rho_1));
            sm.insert("density_2".to_string(), pair_json(&rho_2));
            sm.insert("reos_lambda_a".to_string(), pair_json(&lam_rho));
            sm.insert("shedding_1".to_string(), pair_json(&x_1));
            sm.insert("shedding_2".to_string(), pair_json(&x_2));
            sm.insert("shedding_reos_lambda_a".to_string(), pair_json(&lam_x));
            single_control_reos_audits.push(JsonValue::Object(sm));
        }
    }

    let xe_132 = resolve_verified_iso(&by_iso, "Xe_132", 54, 132)?;
    let yb_174 = resolve_verified_iso(&by_iso, "Yb_174", 70, 174)?;
    let yb_176 = resolve_verified_iso(&by_iso, "Yb_176", 70, 176)?;
    let pb_206 = resolve_verified_iso(&by_iso, "Pb_206", 82, 206)?;
    let pb_208 = resolve_verified_iso(&by_iso, "Pb_208", 82, 208)?;
    let po_210 = resolve_verified_iso(&by_iso, "Po_210", 84, 210)?;

    let mut cross_species_finite_differences = Vec::new();
    if let (Some(xe), Some(yb)) = (xe_132, yb_174) {
        let k1 = BigRat::from_i64(xe.outer_l);
        let k2 = BigRat::from_i64(yb.outer_l);
        let slope_l = (-(&yb.outer_gate_density - &xe.outer_gate_density))
            .checked_div(&(&k2 - &k1))?;
        let mut rm = BTreeMap::new();
        rm.insert(
            "pair_id".to_string(),
            str_json("Xe_132_to_Yb_174_fixed_s4_cross_species"),
        );
        rm.insert(
            "comparison_kind".to_string(),
            str_json("descriptive_cross_species_finite_difference"),
        );
        rm.insert("index_name".to_string(), str_json("outer_enclosure_L"));
        rm.insert("index_1".to_string(), pair_json(&k1));
        rm.insert("index_2".to_string(), pair_json(&k2));
        rm.insert("density_1".to_string(), pair_json(&xe.outer_gate_density));
        rm.insert("density_2".to_string(), pair_json(&yb.outer_gate_density));
        rm.insert("density_slope".to_string(), pair_json(&slope_l));
        cross_species_finite_differences.push(JsonValue::Object(rm));
    }
    for (opt_a, opt_b, pid) in [
        (yb_174, pb_208, "Yb_174_to_Pb_208_C18_cross_species"),
        (pb_208, po_210, "Pb_208_to_Po_210_C18_cross_species"),
    ] {
        if let (Some(ma), Some(mb)) = (opt_a, opt_b) {
            let s1 = BigRat::from_i64(ma.outer_s);
            let s2 = BigRat::from_i64(mb.outer_s);
            let x1 = BigRat::from_i64(ma.x_shedding);
            let x2 = BigRat::from_i64(mb.x_shedding);
            let ds = &s2 - &s1;
            let slope_occ =
                (-(&mb.outer_gate_density - &ma.outer_gate_density)).checked_div(&ds)?;
            let slope_shed = (-(&x2 - &x1)).checked_div(&ds)?;
            let mut rm = BTreeMap::new();
            rm.insert("pair_id".to_string(), str_json(pid));
            rm.insert(
                "comparison_kind".to_string(),
                str_json("descriptive_cross_species_finite_difference"),
            );
            rm.insert("index_name".to_string(), str_json("outer_seats_s_on_C18"));
            rm.insert("index_1".to_string(), pair_json(&s1));
            rm.insert("index_2".to_string(), pair_json(&s2));
            rm.insert("density_1".to_string(), pair_json(&ma.outer_gate_density));
            rm.insert("density_2".to_string(), pair_json(&mb.outer_gate_density));
            rm.insert("density_slope".to_string(), pair_json(&slope_occ));
            rm.insert("shedding_slope".to_string(), pair_json(&slope_shed));
            cross_species_finite_differences.push(JsonValue::Object(rm));
        }
    }

    let even_even_yb_audit = match (yb_174, yb_176) {
        (Some(y174), Some(y176)) => {
            let db = &y176.cond_core_co_beat - &y174.cond_core_co_beat;
            let mut ym = BTreeMap::new();
            ym.insert(
                "yb174_unpaired_34_contrast".to_string(),
                pair_json(&y174.unpaired_34_contrast),
            );
            ym.insert(
                "yb176_unpaired_34_contrast".to_string(),
                pair_json(&y176.unpaired_34_contrast),
            );
            ym.insert("parity_contrast_identical_zero".to_string(), int_json(1));
            ym.insert(
                "yb174_RD_core_coord0".to_string(),
                int_json(y174.rd_core_coord0),
            );
            ym.insert(
                "yb176_RD_core_coord0".to_string(),
                int_json(y176.rd_core_coord0),
            );
            ym.insert(
                "conditional_core_co_beat_shift_176_minus_174".to_string(),
                pair_json(&db),
            );
            ym.insert("qext_398nm_shift_MHz".to_string(), str_json("-509.98 +- 0.75"));
            ym.insert(
                "observation_map_status".to_string(),
                str_json("UNBOUND_M1_CORE_DRESSED_EVEN_EVEN_SHIFT_MAP"),
            );
            ym.insert("signed_residual".to_string(), JsonValue::Null);
            JsonValue::Object(ym)
        }
        _ => JsonValue::Null,
    };

    let po210_decay_audit = match (po_210, pb_206) {
        (Some(po), Some(pb)) => {
            let parent_vec = [po.z, po.a - po.z, po.z];
            let daughter_vec = [pb.z, pb.a - pb.z, pb.z];
            let alpha_vec = [2i64, 2i64, 0i64];
            let dimon_vec = [0i64, 0i64, 2i64];
            let nuc_res = [
                parent_vec[0] - daughter_vec[0] - alpha_vec[0],
                parent_vec[1] - daughter_vec[1] - alpha_vec[1],
            ];
            let atom_res = [
                parent_vec[0] - daughter_vec[0] - alpha_vec[0] - dimon_vec[0],
                parent_vec[1] - daughter_vec[1] - alpha_vec[1] - dimon_vec[1],
                parent_vec[2] - daughter_vec[2] - alpha_vec[2] - dimon_vec[2],
            ];
            if nuc_res != [0, 0] || atom_res != [0, 0, 0] {
                return Err(CoreError::ValueError(
                    "Po-210 atom-level stoichiometry residual non-zero".to_string(),
                ));
            }
            let vec3_json = |v: [i64; 3]| -> JsonValue {
                JsonValue::Array(vec![int_json(v[0]), int_json(v[1]), int_json(v[2])])
            };
            let mut p_obj = BTreeMap::new();
            p_obj.insert("id".to_string(), str_json("Po_210"));
            p_obj.insert("species_tuple".to_string(), vec3_json(parent_vec));
            p_obj.insert("coord0_seat_decl".to_string(), str_json(&po.seat_decl));

            let mut d_obj = BTreeMap::new();
            d_obj.insert("id".to_string(), str_json("Pb_206"));
            d_obj.insert("species_tuple".to_string(), vec3_json(daughter_vec));
            d_obj.insert("coord0_seat_decl".to_string(), str_json(&pb.seat_decl));
            d_obj.insert(
                "channel_role".to_string(),
                str_json("measured_alpha_daughter_and_neutral_atom"),
            );

            let mut a_obj = BTreeMap::new();
            a_obj.insert("id".to_string(), str_json("He4_bare_core"));
            a_obj.insert("species_tuple".to_string(), vec3_json(alpha_vec));
            a_obj.insert(
                "channel_role".to_string(),
                str_json("measured_alpha_core_stoichiometry"),
            );

            let mut b_obj = BTreeMap::new();
            b_obj.insert(
                "id".to_string(),
                str_json("shed_C18_valence_12_duad_pair"),
            );
            b_obj.insert("species_tuple".to_string(), vec3_json(dimon_vec));
            b_obj.insert(
                "released_gates".to_string(),
                JsonValue::Array(vec![str_json("C18_g16_AO"), str_json("C18_g17_OA")]),
            );
            b_obj.insert("paired_net_chiral_current".to_string(), int_json(0));
            b_obj.insert(
                "channel_role".to_string(),
                str_json("native_atom_boundary_accounting"),
            );

            let mut pm = BTreeMap::new();
            pm.insert(
                "channel_assignment_mode".to_string(),
                str_json("declared_stoichiometric_decomposition"),
            );
            pm.insert("parent_atom".to_string(), JsonValue::Object(p_obj));
            pm.insert(
                "daughter_neutral_atom".to_string(),
                JsonValue::Object(d_obj),
            );
            pm.insert(
                "emitted_alpha_core_channel".to_string(),
                JsonValue::Object(a_obj),
            );
            pm.insert(
                "boundary_shed_dimon_carriers".to_string(),
                JsonValue::Object(b_obj),
            );
            pm.insert(
                "nuclear_balance_residual".to_string(),
                JsonValue::Array(vec![int_json(nuc_res[0]), int_json(nuc_res[1])]),
            );
            pm.insert(
                "atomic_species_balance_residual".to_string(),
                vec3_json(atom_res),
            );
            pm.insert(
                "all_three_channel_inventories_balanced".to_string(),
                int_json(1),
            );
            pm.insert("dynamical_decay_trace_witnessed".to_string(), int_json(0));
            pm.insert(
                "external_record_scope".to_string(),
                str_json("ALPHA_DAUGHTER_AND_HALF_LIFE_ONLY_DIMONS_NATIVE_ACCOUNTING"),
            );
            pm.insert(
                "half_life_ensemble_map_status".to_string(),
                str_json("UNBOUND_SINGLE_ATOM_SURPLUS_DOES_NOT_FIX_DECAY_RATE"),
            );
            JsonValue::Object(pm)
        }
        _ => JsonValue::Null,
    };

    let passivity_audit = run_heavy_isotope_passivity_audit(&passivity_specs)?;
    let qext_obs = build_qext_heavy_isotope_observations(&by_iso)?;

    let mut out = BTreeMap::new();
    out.insert("boundary_normal".to_string(), str_json("outward"));
    out.insert("carrier_12_RD".to_string(), int_json(rd_12));
    out.insert("max_group_m".to_string(), int_json(max_group_m));
    out.insert("isotope_count".to_string(), int_json(isotopes_out.len() as i64));
    out.insert("frg_stabilized_count".to_string(), int_json(stabilized_count));
    out.insert(
        "expose_top_shedding_count".to_string(),
        int_json(expose_triggered_count),
    );
    out.insert(
        "core_34_overload_open_count".to_string(),
        int_json(core_overload_open_count),
    );
    out.insert(
        "all_rg8_identities_exact".to_string(),
        int_json(all_rg8_exact),
    );
    out.insert(
        "all_frg_operativity_active".to_string(),
        int_json(all_frg_op_active),
    );
    out.insert(
        "enclosure_ladder".to_string(),
        JsonValue::Array(enclosure_ladder),
    );
    out.insert("isotopes".to_string(), JsonValue::Array(isotopes_out));
    out.insert(
        "single_control_reos_audits".to_string(),
        JsonValue::Array(single_control_reos_audits),
    );
    out.insert(
        "cross_species_finite_differences".to_string(),
        JsonValue::Array(cross_species_finite_differences),
    );
    out.insert("even_even_yb_audit".to_string(), even_even_yb_audit);
    out.insert("po210_boundary_decay_audit".to_string(), po210_decay_audit);
    out.insert(
        "qext_heavy_isotope_observations".to_string(),
        JsonValue::Array(qext_obs),
    );
    out.insert("passivity_audit".to_string(), passivity_audit);
    out.insert(
        "model_scope_gate".to_string(),
        str_json("DECLARED_MULTI_SHELL_FRG_AWARENESS_MODEL"),
    );
    out.insert(
        "volume_ii_hold_gate".to_string(),
        str_json("HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS"),
    );
    out.insert(
        "qext_clock_gate".to_string(),
        str_json("QUARANTINED_QEXT_OBSERVATIONS_RECORDED_RESIDUAL_UNCOMPUTED"),
    );
    Ok(JsonValue::Object(out))
}
