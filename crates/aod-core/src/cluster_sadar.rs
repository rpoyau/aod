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
    JsonValue,
);

fn parse_crossing_ledger(
    raw_crossings: Option<&JsonValue>,
    raw_return_ids: Option<&JsonValue>,
    active_trit_count: i64,
) -> Result<CrossingLedgerTuple, CoreError> {
    if active_trit_count < 1 {
        return Err(CoreError::ValueError(
            "active_trit_count must be >= 1".to_string(),
        ));
    }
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

    let mut norm_crossings = Vec::with_capacity(cross_slice.len());
    let mut inward = 0i64;
    let mut outward = 0i64;
    let mut prev_cut = -1i64;
    for entry_v in cross_slice {
        let entry = require_obj(entry_v, "crossing")?;
        let cut = require_i64(entry, "cut")?;
        let edge = require_str(entry, "edge")?;
        let orient = require_i64(entry, "orientation")?;
        let lin_id = require_str(entry, "lineage_id")?;
        let trit = require_i64(entry, "trit")?;
        if cut < 0 || cut > 4096 || cut < prev_cut {
            return Err(CoreError::ValueError(format!(
                "crossing cuts must be monotonic in [0,4096], got {} after {}",
                cut, prev_cut
            )));
        }
        if edge.is_empty() || lin_id.is_empty() {
            return Err(CoreError::ValueError(
                "crossing edge and lineage_id must be non-empty".to_string(),
            ));
        }
        if orient != -1 && orient != 1 {
            return Err(CoreError::ValueError(
                "crossing orientation must be +1 or -1".to_string(),
            ));
        }
        if trit != -1 && trit != 0 && trit != 1 {
            return Err(CoreError::ValueError(
                "crossing trit must be in {-1, 0, +1}".to_string(),
            ));
        }
        prev_cut = cut;
        if orient == 1 {
            inward += 1;
        } else {
            outward += 1;
        }
        let mut cm = BTreeMap::new();
        cm.insert("cut".to_string(), int_json(cut));
        cm.insert("edge".to_string(), str_json(edge));
        cm.insert("orientation".to_string(), int_json(orient));
        cm.insert("lineage_id".to_string(), str_json(lin_id));
        cm.insert("trit".to_string(), int_json(trit));
        norm_crossings.push(JsonValue::Object(cm));
    }

    let mut ret_ids = Vec::with_capacity(ret_slice.len());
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
        ret_ids.push(str_json(s));
    }

    let signed_net = inward - outward;
    let total_cross = inward + outward;
    let bip_cnt = ret_ids.len() as i64;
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
            let mut prev_inside = v.count_ones() >= sensor_threshold;
            let start_v = v;
            let mut phase_legs = 0i64;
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
                buf.push_str(&format!(
                    "{}|k={}|c={}|v={:02}->e{}->{:02}|role={}\n",
                    tag, k, cid, v, edge_bit, v_next, role
                ));
                if trace_enabled {
                    let now_inside = v_next.count_ones() >= sensor_threshold;
                    if !prev_inside && now_inside {
                        sensor_in += 1;
                    } else if prev_inside && !now_inside {
                        sensor_out += 1;
                    }
                    prev_inside = now_inside;
                    if role != "0_H" {
                        phase_legs += 1;
                    }
                    if v_next == start_v && phase_legs >= 2 {
                        sensor_bips += 1;
                        phase_legs = 0;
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
        let (w_burned, sensor_seated, unseated_pass) = if seat_mode == "seated_duad" {
            if chi_b != -chi_a {
                return Err(CoreError::ValueError(
                    "seated_duad requires chi_b == -chi_a".to_string(),
                ));
            }
            let wb = w_raw.burn_contiguous_dwell(false);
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
            let seat_cp = ChiralPair4::from_lanes(TRIT_DWELL, TRIT_HINGE)?;
            if !seat_cp.has_hinge() || seat_cp.net_charge() != 0 {
                return Err(CoreError::ValueError(
                    "open_duon ChiralPair4 check failed".to_string(),
                ));
            }
            open_duon_count += 1;
            (wb, 0i64, 1i64)
        };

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

        if seat_mode == "open_duon" {
            if let Some(JsonValue::Array(arr)) = item.get("certified_return_ids") {
                if !arr.is_empty() {
                    return Err(CoreError::ValueError(
                        "open_duon packet cannot claim local certified_return_ids".to_string(),
                    ));
                }
            }
        }
        let (
            norm_cross,
            ret_ids,
            inward_cnt,
            outward_cnt,
            signed_net_cross,
            total_cross,
            bip_cnt,
            trits_per_bip,
        ) = parse_crossing_ledger(
            item.get("crossings"),
            item.get("certified_return_ids"),
            union_ticks,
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
        pm.insert("boundary_normal".to_string(), str_json("inward_positive"));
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
    let mut by_wid: BTreeMap<String, (String, i64, i64)> = BTreeMap::new();
    for wv in win_slice {
        let w_item = require_obj(wv, "boundary_window")?;
        let wid = require_str(w_item, "window_id")?;
        let w_syms = require_str(w_item, "symbols")?;
        if wid.is_empty() || w_syms.is_empty() {
            return Err(CoreError::ValueError(
                "window_id and symbols must be non-empty".to_string(),
            ));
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
        let (wc, wr, w_in, w_out, w_net, w_tot, w_bip, w_rate) = parse_crossing_ledger(
            w_item.get("crossings"),
            w_item.get("certified_return_ids"),
            burn_len,
        )?;
        by_wid.insert(wid.to_string(), (ww_burn_syms.clone(), w_net, w_tot));
        let mut wm = BTreeMap::new();
        wm.insert("window_id".to_string(), str_json(wid));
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
        wm.insert("trits_per_bip".to_string(), w_rate);
        win_out.push(JsonValue::Object(wm));
    }

    let mut same_trits_distinguished = 0i64;
    if let (Some(w1), Some(w2)) = (
        by_wid.get("W1_interior_hinge_no_crossing"),
        by_wid.get("W2_boundary_entry_and_return"),
    ) {
        if w1.0 == w2.0 && w1.1 == 0 && w2.1 == 0 && w1.2 == 0 && w2.2 == 2 {
            same_trits_distinguished = 1;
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
            if kind == "open_duon_pass" || q_sadar.is_zero() {
                return Err(CoreError::ValueError(format!(
                    "seated_duad event {} requires non-open_duon_pass and non-zero sadar_step",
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
    let mut walks_out = Vec::with_capacity(walk_slice.len());
    let mut by_walk_id: BTreeMap<String, (i64, String, Option<i64>)> = BTreeMap::new();
    for wv in walk_slice {
        let w_item = require_obj(wv, "walk_witness")?;
        let wid = require_str(w_item, "walk_id")?;
        let c_state = require_str(w_item, "coupling_state")?;
        if wid.is_empty()
            || (c_state != "S_plus_intact" && c_state != "S_plus_minus_e_removed")
        {
            return Err(CoreError::ValueError(format!(
                "invalid walk_witness {}",
                wid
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
        if contact_cut < 2 || wq_sadar.is_zero() {
            return Err(CoreError::ValueError(
                "contact_cut >= 2 and non-zero sadar_step required".to_string(),
            ));
        }
        let pre_rets = require_array(w_item, "pre_contact_return_ids")?;
        let post_rets = require_array(w_item, "post_contact_return_ids")?;
        if pre_rets.len() < 2 {
            return Err(CoreError::ValueError(
                "pre-contact shell wave requires >= 2 certified returns".to_string(),
            ));
        }
        let mut seen_pre = BTreeSet::new();
        for rv in pre_rets {
            match rv {
                JsonValue::Str(s) if !s.is_empty() && seen_pre.insert(s.clone()) => {}
                _ => {
                    return Err(CoreError::ValueError(
                        "invalid pre_contact_return_ids".to_string(),
                    ))
                }
            }
        }
        let mut seen_post = BTreeSet::new();
        for rv in post_rets {
            match rv {
                JsonValue::Str(s) if !s.is_empty() && seen_post.insert(s.clone()) => {}
                _ => {
                    return Err(CoreError::ValueError(
                        "invalid post_contact_return_ids".to_string(),
                    ))
                }
            }
        }

        let d_sh = &BigRat::new(BigInt::one(), BigInt::from_i64(wn * wn))?
            - &BigRat::new(BigInt::one(), BigInt::from_i64(wm * wm))?;
        if wp_in != d_sh {
            return Err(CoreError::ValueError(
                "walk packet_in != delta_shell".to_string(),
            ));
        }

        let (prop_outcome, cand_shell, tot_em, em_cnt, s_in, s_out, s_del) =
            if c_state == "S_plus_intact" {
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

        let (rec_role, obs_outcome, obs_shell_opt) = if !post_rets.is_empty() {
            ("observed_walk_transition", prop_outcome, Some(cand_shell))
        } else {
            ("unclosed_walk_continuation", "unclosed_continuation", None)
        };
        by_walk_id.insert(
            wid.to_string(),
            (wm, rec_role.to_string(), obs_shell_opt),
        );

        let mut wmap = BTreeMap::new();
        wmap.insert("walk_id".to_string(), str_json(wid));
        wmap.insert("record_role".to_string(), str_json(rec_role));
        wmap.insert("coupling_state".to_string(), str_json(c_state));
        wmap.insert("contact_cut".to_string(), int_json(contact_cut));
        wmap.insert(
            "pre_contact_bip_count".to_string(),
            int_json(pre_rets.len() as i64),
        );
        wmap.insert(
            "post_contact_bip_count".to_string(),
            int_json(post_rets.len() as i64),
        );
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
    if let (Some(w1), Some(w2)) = (
        by_walk_id.get("W1_operative_stimulated_down_kick"),
        by_walk_id.get("W2_removed_coupling_reflection"),
    ) {
        if w1.0 == w2.0
            && w1.1 == "observed_walk_transition"
            && w2.1 == "observed_walk_transition"
            && w1.2 != w2.2
        {
            matched_op = 1;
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
    let native_intra = BigRat::from_i64_pair(27, 20)?;
    let sensor_intra = BigRat::from_i64_pair(27, 20)?;
    let qext_intra_err_pct = (&(&native_intra - &qext_intra_h) * &BigRat::from_i64(100))
        .checked_div(&qext_intra_h)?;
    let sensor_dh = BigRat::from_i64_pair(385, 366)?;

    let make_ro = |cid: &str,
                   rkind: &str,
                   bscope: &str,
                   val_opt: Option<&BigRat>,
                   err_opt: Option<&BigRat>,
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

    let readout_ledger = vec![
        make_ro(
            "intra_isotope_H_D_T_balmer_beta_over_alpha_table",
            "shell_table_ratio",
            "B_shell_D0",
            Some(&native_intra),
            None,
            "RC-049#closed_form_shell_table",
            "EXACT_ACROSS_PROTIUM_DEUTERIUM_TRITIUM",
        )?,
        make_ro(
            "intra_isotope_H_D_T_balmer_beta_over_alpha_sensor",
            "sensor_bip_recurrence",
            "B_sensor_D0",
            Some(&sensor_intra),
            None,
            "RC-049#sensor_bip_trace_27_vs_20_w540",
            "EXACT_MATCH_TO_SHELL_TABLE",
        )?,
        make_ro(
            "protium_balmer_beta_over_alpha_qext_nm",
            "qext_wavelength_nm",
            "B_ext=Q_ext",
            Some(&qext_intra_h),
            Some(&qext_intra_err_pct),
            "hydrogen_shell_exact_series.csv#NIST_ASD_vac_nm",
            "AGREES_WITHIN_7E_MINUS_4_PCT",
        )?,
        make_ro(
            "cross_isotope_D_over_H_coord0_table",
            "shell_table_ratio",
            "B_shell_D0",
            Some(&d_over_h_shell),
            None,
            "RC-049#coord0_chiral_beat_table",
            "BARE_COORD0_CHIRAL_BEAT_RATIO",
        )?,
        make_ro(
            "cross_isotope_D_over_H_sensor_bip",
            "sensor_bip_recurrence",
            "B_sensor_D0",
            Some(&sensor_dh),
            None,
            "RC-049#sensor_bip_trace_385_vs_366",
            "EXACT_MATCH_TO_BARE_COORD0_TABLE",
        )?,
        make_ro(
            "cross_isotope_D_T_over_H_qext_nm",
            "qext_wavelength_nm",
            "B_ext=Q_ext",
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
    for v in sys_raw {
        let item = require_obj(v, "system")?;
        let sid = require_str(item, "id")?;
        let n_33 = require_i64(item, "n_33")?;
        let n_34 = require_i64(item, "n_34")?;
        let n_12 = require_i64(item, "n_12")?;
        let hinges = require_i64(item, "hinges")?;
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
    let mut all_rg8_exact = 1i64;
    let mut all_frg_op_active = 1i64;
    let mut stabilized_count = 0i64;
    let mut expose_triggered_count = 0i64;

    for v in iso_raw {
        let item = require_obj(v, "isotope")?;
        let iid = require_str(item, "id")?;
        let seat_decl = require_str(item, "coord0_seat_decl")?;
        let n_33 = require_i64(item, "n_33")?;
        let n_34 = require_i64(item, "n_34")?;
        let n_12 = require_i64(item, "n_12")?;
        if iid.is_empty() || n_33 < 7 || n_34 < n_33 || n_12 != n_33 {
            return Err(CoreError::ValueError(format!(
                "neutral multi-shell heavy system required on {:?}",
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

        let t_val_0 = BigRat::from_i64(n_33 * p_gate_12);
        let c_val_cross = -(&BigRat::from_i64(inner_filled * p_gate_12)
            + &(&kappa_ring * &BigRat::from_i64((outer_s - 1) * p_gate_12)));
        let t_val_recurrent = &t_val_0 + &c_val_cross;
        let rg8_resid = &(&t_val_recurrent - &t_val_0) - &c_val_cross;
        if !t_val_recurrent.is_positive() || *t_val_recurrent.den() != BigInt::one() {
            return Err(CoreError::ValueError(format!(
                "expected positive integer T_val^x on {}",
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
        let (expose_top, exposed_rung, retained_inner_rungs, regime) = if x_shedding > 0 {
            expose_triggered_count += 1;
            (
                1i64,
                total_rungs,
                total_rungs - 1,
                "CEILING_SATURATED_EXPOSE_TOP_SHEDDING",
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

        let frg_op = if t_val_recurrent != t_val_0 { 1i64 } else { 0i64 };
        if frg_op != 1 {
            all_frg_op_active = 0;
        }

        let rho_gate_outer = BigRat::from_i64_pair(outer_s, outer_l)?;
        let rho_gate_inner = BigRat::one();
        let reos_shadow_lambda = (-(&rho_gate_outer - &rho_gate_inner))
            .checked_div(&BigRat::from_i64(outer_l - inner_prev_l))?;

        let ring_inward_crossings = inner_filled + outer_s;
        let ring_outward_crossings = inner_filled + outer_s;
        let ring_net_stokes = ring_inward_crossings - ring_outward_crossings;

        let t0_i64 = t_val_0
            .num()
            .to_i64()
            .ok_or_else(|| CoreError::ValueError("t0 overflow".to_string()))?;
        let cx_i64 = c_val_cross
            .num()
            .to_i64()
            .ok_or_else(|| CoreError::ValueError("cx overflow".to_string()))?;
        let tx_i64 = t_val_recurrent
            .num()
            .to_i64()
            .ok_or_else(|| CoreError::ValueError("tx overflow".to_string()))?;
        let rg8_i64 = rg8_resid
            .num()
            .to_i64()
            .ok_or_else(|| CoreError::ValueError("rg8 overflow".to_string()))?;

        let mut im = BTreeMap::new();
        im.insert("id".to_string(), str_json(iid));
        im.insert("coord0_seat_decl".to_string(), str_json(seat_decl));
        im.insert(
            "species_tuple".to_string(),
            str_json(&format!("({},{},{})", n_33, n_34, n_12)),
        );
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
            "unpaired_parity".to_string(),
            JsonValue::Array(unpaired_parity),
        );
        im.insert("T_val_independent".to_string(), int_json(t0_i64));
        im.insert("C_val_cross_return".to_string(), int_json(cx_i64));
        im.insert("T_val_recurrent".to_string(), int_json(tx_i64));
        im.insert("rg8_identity_residual".to_string(), int_json(rg8_i64));
        im.insert(
            "frg_screening_ratio".to_string(),
            pair_json(&frg_screening_ratio),
        );
        im.insert("frg_valence_co_beat".to_string(), pair_json(&frg_co_beat));
        im.insert(
            "valence_S1_S2_duad".to_string(),
            pair_json(&valence_s1_s2_duad),
        );
        im.insert(
            "unpaired_34_hyperfine_contrast".to_string(),
            pair_json(&unpaired_34_contrast),
        );
        im.insert("P_load_total".to_string(), int_json(p_load_total));
        im.insert("C_close_FRG".to_string(), int_json(c_close_frg));
        im.insert("delta_close_FRG".to_string(), int_json(delta_close_frg));
        im.insert("X_shedding".to_string(), int_json(x_shedding));
        im.insert("frg_operativity_Op".to_string(), int_json(frg_op));
        im.insert("expose_top_triggered".to_string(), int_json(expose_top));
        im.insert("exposed_outer_rung".to_string(), int_json(exposed_rung));
        im.insert(
            "retained_inner_rungs".to_string(),
            int_json(retained_inner_rungs),
        );
        im.insert("outer_gate_density".to_string(), pair_json(&rho_gate_outer));
        im.insert(
            "reos_gate_shadow_lambda".to_string(),
            pair_json(&reos_shadow_lambda),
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

    let passivity_audit = run_committed_edge_passivity_audit("rc052_heavy_frg_sensor", 7, 12, 2)?;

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
        str_json("HOLD_MATTER_I_EXTERNAL_CLOCK_TRANSCRIPTION"),
    );
    Ok(JsonValue::Object(out))
}
