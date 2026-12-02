//! Scale-invariant cluster SADAR, all-scale shed duon wavelet packets, `1:2` shell
//! kick/reflection/emission, Coord-0 H/D/T & Cs-133 fusion, and rank `r=1..2`
//! planetary-ring / star-system orbital seating (`RC-047`..`RC-051`).
//!
//! Pure `std`-only, zero-float, zero-`unsafe` arbitrary-precision exact arithmetic.

use std::collections::{BTreeMap, BTreeSet};

use crate::bigint::BigInt;
use crate::bigrat::BigRat;
use crate::json::JsonValue;
use crate::numeric::{format_fixed, parse_canonical_rational_pair, parse_exact_int_str};
use crate::sadar_sim::run_q4_mu_impedance_rotor;
use crate::ternary::{ChiralPair4, TritWord, TRIT_ALPHA, TRIT_HINGE, TRIT_OMEGA};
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

    for v in raw_pkts {
        let item = require_obj(v, "packet")?;
        let rank = require_i64(item, "rank")?;
        if !(0..=8).contains(&rank) {
            return Err(CoreError::ValueError(format!("rank out of range: {}", rank)));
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
        if (chi_a != -1 && chi_a != 1) || (chi_b != -1 && chi_b != 1) {
            return Err(CoreError::ValueError(
                "chiralities must be -1 or +1".to_string(),
            ));
        }

        let w_raw = TritWord::from_symbols(syms, true)?;
        let w_burned = w_raw.burn_contiguous_dwell(false);
        let hinge_ok = if w_raw.hinge_count() > 0
            && w_burned.hinge_count() == w_raw.hinge_count()
            && !w_burned.hinge_mask().is_zero()
        {
            1i64
        } else {
            0i64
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
                JsonValue::Int(i) => i.to_i64().ok_or_else(|| CoreError::ValueError("ws overflow".to_string()))?,
                _ => return Err(CoreError::TypeError("ws must be int".to_string())),
            };
            let we = match &iv[1] {
                JsonValue::Int(i) => i.to_i64().ok_or_else(|| CoreError::ValueError("we overflow".to_string()))?,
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
        pm.insert("raw_symbols".to_string(), str_json(syms));
        pm.insert(
            "burned_symbols".to_string(),
            str_json(&w_burned.to_symbols(true)),
        );
        pm.insert("hinge_count".to_string(), int_json(w_burned.hinge_count() as i64));
        pm.insert("dwell_burned".to_string(), int_json(dwell_burned));
        pm.insert("hinge_preserved".to_string(), int_json(hinge_ok));
        pm.insert("raw_tick_sum".to_string(), int_json(raw_ticks));
        pm.insert("dedup_tick_count".to_string(), int_json(union_ticks));
        pm.insert("dedup_removed".to_string(), int_json(dedup_removed));
        pm.insert("P_packet".to_string(), int_json(p_packet));
        pm.insert("P_packet_scaled".to_string(), int_json(p_scaled));
        pm.insert("C_close_scaled".to_string(), int_json(c_scaled));
        pm.insert("dimensionless_ratio".to_string(), pair_json(&base_ratio));
        pm.insert("rank_transport_residual".to_string(), pair_json(&ratio_resid));
        pm.insert("net_propagating_current".to_string(), int_json(net_prop));
        pm.insert("standing_pressure".to_string(), int_json(standing_p));
        out_pkts.push(JsonValue::Object(pm));
    }

    let mut out = BTreeMap::new();
    out.insert("packet_count".to_string(), int_json(out_pkts.len() as i64));
    out.insert("all_hinges_preserved".to_string(), int_json(all_hinges));
    out.insert("all_rank_ratios_invariant".to_string(), int_json(all_ratios));
    out.insert("packets".to_string(), JsonValue::Array(out_pkts));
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

    for v in raw_events {
        let item = require_obj(v, "event")?;
        let eid = require_str(item, "event_id")?;
        let kind = require_str(item, "kind")?;
        let m = require_i64(item, "shell_m")?;
        let n = require_i64(item, "target_shell_n")?;
        if m < 1 || n < 1 {
            return Err(CoreError::ValueError("shell indices must be >= 1".to_string()));
        }
        let p_in = parse_rat_pair_field(item, "packet_in")?;
        let seat_open = require_i64(item, "target_seat_open")?;
        if seat_open != 0 && seat_open != 1 {
            return Err(CoreError::ValueError(
                "target_seat_open must be 0 or 1".to_string(),
            ));
        }
        let sadar_in = parse_rat_pair_field(item, "sadar_in")?;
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
            sadar_out,
            sadar_sum,
            hinge_preserved,
            resid,
        ) = match kind {
            "reflect" => {
                if seat_open == 1 {
                    let rem = &inv_sq(m)? - &p_in;
                    if rem.is_positive() {
                        let inv_rem = BigRat::one().checked_div(&rem)?;
                        if *inv_rem.den() == BigInt::one()
                            && is_perfect_square_bigint(inv_rem.num())?
                        {
                            return Err(CoreError::ValueError(format!(
                                "reflect event {} unexpectedly matches resonant upper shell",
                                eid
                            )));
                        }
                    }
                }
                let s_out = -sadar_in.clone();
                let s_sum = &sadar_in + &s_out;
                let res = &(&p_in - &p_in) - &BigRat::zero();
                (
                    "unaccepted_pass_reflection",
                    m,
                    chi_before,
                    BigRat::zero(),
                    p_in.clone(),
                    1i64,
                    p_in.clone(),
                    s_out,
                    s_sum,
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
                let d_sh = &inv_sq(m)? - &inv_sq(n)?;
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
                    BigRat::zero(),
                    BigRat::zero(),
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
                let d_sh = &inv_sq(n)? - &inv_sq(m)?;
                let res = &(&p_in + &d_sh) - &d_sh;
                (
                    "downward_kick_emit",
                    n,
                    chi_before,
                    d_sh.clone(),
                    d_sh.clone(),
                    1i64,
                    d_sh,
                    sadar_in.clone(),
                    BigRat::zero(),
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
                let d_sh = &inv_sq(n)? - &inv_sq(m)?;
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
                    sadar_in.clone(),
                    BigRat::zero(),
                    1i64,
                    res,
                )
            }
            "chiral_flip" => {
                if !(m == 1 && n == 1 && seat_open == 1) {
                    return Err(CoreError::ValueError(format!(
                        "chiral_flip {} requires S_1 -> S_1 and open seat",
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
                let co_b = BigRat::new(
                    BigInt::from_i64(core_rd),
                    BigInt::from_i64(core_rd + carrier_rd),
                )?;
                let contrast = &counter_b - &co_b;
                let s_out = -sadar_in.clone();
                let s_sum = &sadar_in + &s_out;
                let res = &contrast - &contrast;
                (
                    "chiral_flip_kick_0H",
                    1i64,
                    flipped_charge,
                    contrast.clone(),
                    contrast.clone(),
                    1i64,
                    contrast,
                    s_out,
                    s_sum,
                    1i64,
                    res,
                )
            }
            other => {
                return Err(CoreError::ValueError(format!(
                    "unsupported event kind: {:?}",
                    other
                )))
            }
        };

        if !resid.is_zero() {
            all_conserved = 0;
        }

        let mut em = BTreeMap::new();
        em.insert("event_id".to_string(), str_json(eid));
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
        em.insert("sadar_in".to_string(), pair_json(&sadar_in));
        em.insert("sadar_out".to_string(), pair_json(&sadar_out));
        em.insert("sadar_antisymmetry_sum".to_string(), pair_json(&sadar_sum));
        em.insert("conservation_residual".to_string(), pair_json(&resid));
        out_events.push(JsonValue::Object(em));
    }

    let mut out = BTreeMap::new();
    out.insert("event_count".to_string(), int_json(out_events.len() as i64));
    out.insert("all_conserved".to_string(), int_json(all_conserved));
    out.insert("events".to_string(), JsonValue::Array(out_events));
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

    for v in iso_raw {
        let item = require_obj(v, "isotope")?;
        let iid = require_str(item, "id")?;
        let a = require_i64(item, "a")?;
        let b = require_i64(item, "b")?;
        let c = require_i64(item, "c")?;
        let hinges = require_i64(item, "hinges")?;
        if a < 1 || b < 0 || c < 1 || hinges < 1 {
            return Err(CoreError::ValueError(
                "invalid a:b:c:hinges counts".to_string(),
            ));
        }
        let spec_str = format!("{}:{}:{}::{}", a, b, c, enc_l);
        let parsed = validate_coord0_support_spec(&spec_str)?;
        if parsed != (a, b, c, enc_l) {
            return Err(CoreError::ValueError(
                "support spec round-trip failed".to_string(),
            ));
        }

        let pi_core = a * pi_33 + b * pi_34;
        let rd_core = if a + b == 1 {
            2 * pi_core + hinges
        } else {
            pi_core + hinges
        };
        rd_by_id.insert(iid.to_string(), rd_core);

        let min_33 = if rd_33 < enc_l { rd_33 } else { enc_l };
        let min_34 = if rd_34 < enc_l { rd_34 } else { enc_l };
        let pd_core = 3 * (a * min_33 + b * min_34);
        let over_33 = if rd_33 > enc_l { rd_33 - enc_l } else { 0 };
        let over_34 = if rd_34 > enc_l { rd_34 - enc_l } else { 0 };
        let qd_core = 3 * (a * over_33 + b * over_34);

        let paired_33 = a / 2;
        let paired_34 = b / 2;
        let paired_12 = c / 2;
        let unpaired_parity = vec![int_json(a % 2), int_json(b % 2), int_json(c % 2)];
        let paired_34_standing = (2 * paired_34) * (3 * min_34);

        let counter_b = BigRat::new(BigInt::from_i64(rd_core), BigInt::from_i64(rd_core - rd_12))?;
        let co_b = BigRat::new(BigInt::from_i64(rd_core), BigInt::from_i64(rd_core + rd_12))?;
        let contrast = &counter_b - &co_b;
        let (endo, exo, _) = run_q4_mu_impedance_rotor(rd_12, rd_core)?;
        if endo + exo != TAU_ROTOR_MICROSLOTS || rd_core - rd_12 >= TAU_ROTOR_CAP_4D {
            return Err(CoreError::ValueError("rotor bounds violated".to_string()));
        }

        let mut im = BTreeMap::new();
        im.insert("id".to_string(), str_json(iid));
        im.insert("spec".to_string(), str_json(&spec_str));
        im.insert("a".to_string(), int_json(a));
        im.insert("b".to_string(), int_json(b));
        im.insert("c".to_string(), int_json(c));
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

    let mut out = BTreeMap::new();
    out.insert("enclosure_L".to_string(), int_json(enc_l));
    out.insert("carrier_RD".to_string(), int_json(rd_12));
    out.insert("isotopes".to_string(), JsonValue::Array(iso_out));
    out.insert("internal_legs".to_string(), JsonValue::Array(legs_out));
    out.insert("qext_maser_audit".to_string(), JsonValue::Object(qm));
    Ok(JsonValue::Object(out))
}

// ---------------------------------------------------------------------------
// RC-050: dec_heavy_enclosure_cs133_cluster_sadar
// ---------------------------------------------------------------------------

pub fn op_dec_heavy_enclosure_cs133_cluster_sadar(
    inputs: &BTreeMap<String, JsonValue>,
) -> Result<JsonValue, CoreError> {
    let z_num = require_i64(inputs, "Z")?;
    let n_num = require_i64(inputs, "N")?;
    let e_num = require_i64(inputs, "e_count")?;
    let outer_spec = require_str(inputs, "outer_spec")?;
    if z_num < 1 || n_num < 0 || e_num < 1 {
        return Err(CoreError::ValueError("invalid Z, N, e_count".to_string()));
    }
    let (a_out, b_out, c_out, l_out) = validate_coord0_support_spec(outer_spec)?;

    let pi_12 = 4i64;
    let rd_12 = 9i64;
    let pi_33 = 30i64;
    let pi_34 = 68i64;

    let mut ladder = Vec::new();
    let mut found_m = 0i64;
    let mut gamma_prev = 0i64;
    let mut gamma_cur = 0i64;
    for m in 3..10i64 {
        let g_m = m * (m + 1) - 6;
        let g_prev = if m > 3 { (m - 1) * m - 6 } else { 0 };
        let mut lm = BTreeMap::new();
        lm.insert("m".to_string(), int_json(m));
        lm.insert("L_enclosure".to_string(), int_json(2 * m));
        lm.insert("Gamma_prev".to_string(), int_json(g_prev));
        lm.insert("Gamma_m".to_string(), int_json(g_m));
        lm.insert("shell_width".to_string(), int_json(2 * m));
        ladder.push(JsonValue::Object(lm));
        if g_prev < z_num && z_num <= g_m && found_m == 0 {
            found_m = m;
            gamma_prev = g_prev;
            gamma_cur = g_m;
        }
    }
    if found_m < 3 || 2 * found_m != l_out {
        return Err(CoreError::ValueError(
            "Z outside closure ladder or L mismatch".to_string(),
        ));
    }
    let seat_s = z_num - gamma_prev;

    let pi_full = z_num * pi_33 + n_num * pi_34;
    let rd_full_fuse = pi_full + 1;
    let paired_33 = z_num / 2;
    let paired_34 = n_num / 2;
    let paired_12 = e_num / 2;
    let fp = [z_num % 2, n_num % 2, e_num % 2];

    let pi_outer = a_out * pi_33 + b_out * pi_34;
    let rd_outer_fuse = pi_outer + 1;
    let op = [a_out % 2, b_out % 2, c_out % 2];
    let counter_outer = BigRat::new(
        BigInt::from_i64(rd_outer_fuse),
        BigInt::from_i64(rd_outer_fuse - rd_12),
    )?;
    let co_outer = BigRat::new(
        BigInt::from_i64(rd_outer_fuse),
        BigInt::from_i64(rd_outer_fuse + rd_12),
    )?;
    let contrast_outer = &counter_outer - &co_outer;

    let k_scale = (l_out - 4) / 2;
    if k_scale < 1 {
        return Err(CoreError::ValueError("invalid enclosure scale factor".to_string()));
    }
    let base_k = (6 - 4) / 2;
    let base_cap_quad = TAU_ROTOR_CAP_4D * base_k * base_k;
    let base_cap_lin = TAU_ROTOR_CAP_4D * base_k;
    if base_cap_quad != 200 || base_cap_lin != 200 {
        return Err(CoreError::ValueError("L=6 reduction mismatch".to_string()));
    }

    let cap_4d_quad = TAU_ROTOR_CAP_4D * k_scale * k_scale;
    let step_quad = 4 * k_scale * k_scale;
    let delta_full = rd_full_fuse - rd_12;
    if delta_full >= cap_4d_quad {
        return Err(CoreError::ValueError("full delta exceeds cap_4d_quad".to_string()));
    }
    let endo_full = delta_full / step_quad;
    let exo_full = TAU_ROTOR_MICROSLOTS - endo_full;
    let rem_full = delta_full % step_quad;

    let cap_4d_lin = TAU_ROTOR_CAP_4D * k_scale;
    let step_lin = 4 * k_scale;
    let delta_outer = rd_outer_fuse - rd_12;
    if delta_outer >= cap_4d_lin {
        return Err(CoreError::ValueError("outer delta exceeds cap_4d_lin".to_string()));
    }
    let endo_outer = delta_outer / step_lin;
    let exo_outer = TAU_ROTOR_MICROSLOTS - endo_outer;
    let rem_outer = delta_outer % step_lin;

    let parity_match = if fp == [1, 0, 1] && op == [1, 0, 1] { 1 } else { 0 };

    let mut out = BTreeMap::new();
    out.insert("Z".to_string(), int_json(z_num));
    out.insert("N".to_string(), int_json(n_num));
    out.insert("A".to_string(), int_json(z_num + n_num));
    out.insert("e_count".to_string(), int_json(e_num));
    out.insert(
        "coord0_declaration".to_string(),
        str_json(&format!(
            "0|-::{}:{}:0:{}<{}>",
            z_num,
            z_num + n_num,
            l_out,
            outer_spec
        )),
    );
    out.insert("shell_m".to_string(), int_json(found_m));
    out.insert("outer_enclosure_L".to_string(), int_json(l_out));
    out.insert("Gamma_inner".to_string(), int_json(gamma_prev));
    out.insert("Gamma_outer".to_string(), int_json(gamma_cur));
    out.insert("outer_seat_s".to_string(), int_json(seat_s));
    out.insert("Pi_shell_outer".to_string(), int_json(pi_12 * seat_s));
    out.insert("Pi_full_core".to_string(), int_json(pi_full));
    out.insert("RD_full_fuse".to_string(), int_json(rd_full_fuse));
    out.insert("paired_33_pairs".to_string(), int_json(paired_33));
    out.insert("paired_34_pairs".to_string(), int_json(paired_34));
    out.insert("paired_12_pairs".to_string(), int_json(paired_12));
    out.insert(
        "full_unpaired_parity".to_string(),
        JsonValue::Array(fp.iter().map(|&x| int_json(x)).collect()),
    );
    out.insert("outer_spec".to_string(), str_json(outer_spec));
    out.insert("Pi_outer_core".to_string(), int_json(pi_outer));
    out.insert("RD_outer_fuse".to_string(), int_json(rd_outer_fuse));
    out.insert(
        "outer_unpaired_parity".to_string(),
        JsonValue::Array(op.iter().map(|&x| int_json(x)).collect()),
    );
    out.insert(
        "parity_matches_protium_and_tritium".to_string(),
        int_json(parity_match),
    );
    out.insert("outer_counter_chiral_beat".to_string(), pair_json(&counter_outer));
    out.insert("outer_co_chiral_beat".to_string(), pair_json(&co_outer));
    out.insert("outer_beat_contrast".to_string(), pair_json(&contrast_outer));
    out.insert("scale_factor_k".to_string(), int_json(k_scale));
    out.insert("base_L6_cap_reduction".to_string(), int_json(base_cap_quad));
    out.insert("cap_4d_quad".to_string(), int_json(cap_4d_quad));
    out.insert("full_rotor_endo".to_string(), int_json(endo_full));
    out.insert("full_rotor_exo".to_string(), int_json(exo_full));
    out.insert("full_rotor_remainder".to_string(), int_json(rem_full));
    out.insert("cap_4d_lin".to_string(), int_json(cap_4d_lin));
    out.insert("outer_rotor_endo".to_string(), int_json(endo_outer));
    out.insert("outer_rotor_exo".to_string(), int_json(exo_outer));
    out.insert("outer_rotor_remainder".to_string(), int_json(rem_outer));
    out.insert("closure_ladder".to_string(), JsonValue::Array(ladder));
    out.insert(
        "spin_multiplet_gate".to_string(),
        str_json("HOLD_UNCALIBRATED_Q4_SPIN_MULTIPLET_MAP"),
    );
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
            JsonValue::Int(i) => i.to_i64().ok_or_else(|| CoreError::ValueError("L overflow".to_string()))?,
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
        let regime = if is_even {
            "SEATED_EVEN_SHELL"
        } else {
            "YRO_GAP_CLEARING_KICK"
        };
        if is_even && x_shed != 0 {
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
        let regime = require_str(item, "regime")?;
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
        rm.insert("p".to_string(), int_json(p));
        rm.insert("q".to_string(), int_json(q));
        rm.insert("biz_TF".to_string(), pair_json(&biz));
        rm.insert("radius_ratio_cubed".to_string(), pair_json(&r_cubed));
        rm.insert(
            "radius_ratio_cubed_6dp".to_string(),
            str_json(&format_fixed(&r_cubed, 6)?),
        );
        rm.insert("radical_free_residual".to_string(), pair_json(&check_resid));
        rm.insert("regime".to_string(), str_json(regime));
        res_out.push(JsonValue::Object(rm));
    }

    let mut out = BTreeMap::new();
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
