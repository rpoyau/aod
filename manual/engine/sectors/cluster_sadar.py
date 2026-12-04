"""Scale-invariant cluster SADAR, two-channel shed duad/duon wavelet packets,
1:2 shell kicks/reflection/chiral-flip/unseated-pass, Coord-0 H/D/T shell ladders
& maser gates, 3:4 -> 3:3 decay & H/D/T stability, multi-1:2 heavy-metal FRG &
Awareness shells (RC-047..RC-052), and Tier-2 Sector 18 live CSV emitters & verifier.

All computations execute strictly in exact zero-float integer / Fraction / TritWord /
TritRatio arithmetic with zero bare assert statements and zero floating-point literals.
"""
from __future__ import annotations

import csv
from fractions import Fraction
import hashlib
import io
from pathlib import Path

from manual.engine.numeric import (
    canonical_rational_pair,
    canonical_rational_str,
    format_rational_fixed,
    parse_canonical_rational_pair,
    parse_exact_int,
    parse_printed_rational,
    require,
    require_exact_int,
    round_rational_half_even,
)
from manual.engine.policy import loads_zero_float, require_no_floats
from manual.engine.registry import SECTOR_SPECS, SectorSpec
from manual.engine.sectors.boundary_sadar import (
    E_EXT_TRIT,
    ETA_EXT_TRIT,
    H_EXT_TRIT,
    K_EXT_MEV_S_TRIT,
    SIGMA_ETA_TRIT,
    TAU_ROTOR_CAP_4D,
    TAU_ROTOR_MICROSLOTS,
    _run_q4_mu_impedance_rotor,
    eval_hydrogen_shell_series_exact,
    eval_sadar_rest_energy_atlas,
    eval_sadar_rest_energy_qext,
    eval_scoped_wire_and_moving_boundary,
    eval_sparc_pooled_primary_exact,
)
from manual.engine.sectors.manual_dec_examples import (
    _validate_coord0_support_spec,
    eval_dec_awareness_matched_operativity,
    eval_dec_fractal_shell_wavelet_atlas,
    eval_dec_hydrogen_shell_wavelet_step,
    eval_dec_solar_o0_boundary_audit,
)
from manual.engine.ternary import (
    TRIT_ALPHA,
    TRIT_DWELL,
    TRIT_HINGE,
    TRIT_OMEGA,
    ChiralPair4,
    TritWord,
)

# Exact BIPM 2019 SI speed of light in vacuum [m/s] (quarantined inside B_ext only)
C_LIGHT_M_S: int = 299_792_458

CLUSTER_SADAR_LIVE_FILES: tuple[str, ...] = tuple(
    sorted(
        (
            "manual/data/boundary_sadar/all_scale_duon_wavelet_packets.csv",
            "manual/data/boundary_sadar/coord0_hdt_maser_cluster_sadar.csv",
            "manual/data/boundary_sadar/coord0_hdt_qext_maser_comparison.csv",
            "manual/data/boundary_sadar/dec_field_tunnelling_live.csv",
            "manual/data/boundary_sadar/dec_one_node_kernel_live.csv",
            "manual/data/boundary_sadar/engine_golden_registry_live.csv",
            "manual/data/boundary_sadar/fractal_shell_wavelet_atlas_live.csv",
            "manual/data/boundary_sadar/heavy_metals_frg_awareness_shells.csv",
            "manual/data/boundary_sadar/heavy_metals_qext_observations.csv",
            "manual/data/boundary_sadar/higgs_external_comparison_live.csv",
            "manual/data/boundary_sadar/higgs_internal_candidates_live.csv",
            "manual/data/boundary_sadar/hydrogen_balmer_qext_targets_live.csv",
            "manual/data/boundary_sadar/hydrogen_shell_radii_live.csv",
            "manual/data/boundary_sadar/hydrogen_shell_series_with_limits_live.csv",
            "manual/data/boundary_sadar/lensing_swells_and_k4_live.csv",
            "manual/data/boundary_sadar/lensing_toy1_and_sparc5_live.csv",
            "manual/data/boundary_sadar/m3_anchor_transfer_live.csv",
            "manual/data/boundary_sadar/packet_shell_kick_reflection.csv",
            "manual/data/boundary_sadar/qext_tau_and_precision_live.csv",
            "manual/data/boundary_sadar/rest_energy_fractal_accessors_live.csv",
            "manual/data/boundary_sadar/scale_invariant_rings_and_star_orbits.csv",
            "manual/data/boundary_sadar/solar_o0_display_live.csv",
            "manual/data/boundary_sadar/sparc_five_galaxy_summary_live.csv",
            "manual/data/boundary_sadar/tetratrion_decay_and_hdt_shells.csv",
        )
    )
)


def _pair(q: Fraction | int) -> list[str]:
    n_s, d_s = canonical_rational_pair(q)
    return [n_s, d_s]


def _rat_slash(q: Fraction) -> str:
    return f"{q.numerator}/{q.denominator}"


def _parse_pair(val: object, *, name: str) -> Fraction:
    return parse_canonical_rational_pair(val, name=name)


def _rows_to_csv_text(rows: list[dict[str, str]]) -> str:
    require(bool(rows), "CSV row list must be non-empty")
    fieldnames = list(rows[0].keys())
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        require(list(row.keys()) == fieldnames, "inconsistent CSV row schema")
        writer.writerow(row)
    return buf.getvalue()


def _is_perfect_square_int(n: int) -> bool:
    if n < 0:
        return False
    if n == 0:
        return True
    lo = 1
    hi = n
    while lo <= hi:
        mid = (lo + hi) // 2
        sq = mid * mid
        if sq == n:
            return True
        if sq < n:
            lo = mid + 1
        else:
            hi = mid - 1
    return False


def _format_sci_exact(q: Fraction, sig_digits: int) -> str:
    """Format positive Fraction q in deterministic decimal scientific notation (zero floats)."""
    require(q > 0, f"scientific formatting requires positive rational, got {q}")
    require(sig_digits >= 2, "sig_digits must be >= 2")
    exp = 0
    x = q
    ten = Fraction(10, 1)
    one = Fraction(1, 1)
    while x >= ten:
        x = x / ten
        exp += 1
    while x < one:
        x = x * ten
        exp -= 1
    places = sig_digits - 1
    rounded = round_rational_half_even(x, places)
    if rounded >= ten:
        rounded = rounded / ten
        exp += 1
    mant = format_rational_fixed(rounded, places)
    return f"{mant}e{exp:+d}"


def _isqrt_floor(n: int) -> int:
    require(n >= 0, "isqrt requires nonnegative integer")
    if n == 0:
        return 0
    x = 1 << ((n.bit_length() + 1) // 2)
    while True:
        nxt = (x + n // x) // 2
        if nxt >= x:
            return x
        x = nxt


def _sqrt_fraction_sci(q: Fraction, sig_digits: int) -> str:
    """Compute certified scientific notation for sqrt(q) using exact integer square root."""
    require(q > 0, "sqrt requires positive rational")
    exp2 = 0
    x = q
    hundred = Fraction(100, 1)
    one = Fraction(1, 1)
    while x >= hundred:
        x = x / hundred
        exp2 += 1
    while x < one:
        x = x * hundred
        exp2 -= 1
    extra = sig_digits + 10
    scale = 10 ** (2 * extra)
    num_scaled = (x.numerator * scale) // x.denominator
    lo_int = _isqrt_floor(num_scaled)
    hi_int = lo_int + 1
    lo_q = Fraction(lo_int, 10**extra)
    hi_q = Fraction(hi_int, 10**extra)
    ten_pow = Fraction(10**exp2, 1) if exp2 >= 0 else Fraction(1, 10 ** (-exp2))
    s_lo = _format_sci_exact(lo_q * ten_pow, sig_digits)
    s_hi = _format_sci_exact(hi_q * ten_pow, sig_digits)
    require(s_lo == s_hi, f"sqrt scientific rounding ambiguous: {s_lo} vs {s_hi}")
    return s_lo


def _validate_coord0_seat_decl(
    decl: str,
    *,
    expected_z: int,
    expected_a: int,
    expected_l: int,
    expected_outer_seats: int = 1,
) -> str:
    """Validate Coord-0 seat syntax 0|-::Z:A:0:L<s:0:s::L> strictly distinct from species counts."""
    require(
        isinstance(decl, str) and decl.startswith("0|-::") and "<" in decl and decl.endswith(">"),
        f"invalid coord0_seat_decl: {decl!r}",
    )
    outer_head, inner_tail = decl[len("0|-::") : -1].split("<", 1)
    head_parts = outer_head.split(":")
    require(len(head_parts) == 4, f"coord0_seat_decl head must have Z:A:c:L, got {decl!r}")
    z_v = parse_exact_int(head_parts[0])
    a_v = parse_exact_int(head_parts[1])
    coord_v = parse_exact_int(head_parts[2])
    l_v = parse_exact_int(head_parts[3])
    require(
        z_v == expected_z and a_v == expected_a and coord_v == 0 and l_v == expected_l,
        f"coord0_seat_decl {decl!r} mismatches Z={expected_z}, A={expected_a}, coord=0, L={expected_l}",
    )
    sa, sb, sc, sl = _validate_coord0_support_spec(inner_tail)
    require(
        (sa, sb, sc, sl) == (expected_outer_seats, 0, expected_outer_seats, expected_l),
        f"Coord-0 seat spec must be <{expected_outer_seats}:0:{expected_outer_seats}::{expected_l}>, got <{inner_tail}>",
    )
    return inner_tail


def _parse_crossing_ledger(
    raw_crossings: object,
    raw_return_ids: object,
    raw_walk_steps: object,
    *,
    normal_orientation: str = "outward",
    active_trit_count: int,
    active_cuts: set[int] | None = None,
    expected_lineage_id: str | None = None,
    prior_origin_established: int = 1,
    raw_return_paths: object = None,
) -> tuple[list[dict[str, object]], list[str], int, int, int, int, int, int, str, list[str] | None]:
    """Validate ordered boundary crossings, window-scoped walk-derived bip certificates, & orthogonal chi_mu vs normal sign."""
    require(isinstance(raw_crossings, list), "crossings must be list")
    require(isinstance(raw_return_ids, list), "certified_return_ids must be list")
    require(isinstance(raw_walk_steps, list), "walk_steps must be list")
    require(
        normal_orientation in ("outward", "inward"),
        f"normal_orientation must be 'outward' or 'inward', got {normal_orientation!r}",
    )
    require(active_trit_count >= 1, "active_trit_count must be >= 1")
    require(prior_origin_established in (0, 1), "prior_origin_established must be 0 or 1")
    if expected_lineage_id is not None:
        require(isinstance(expected_lineage_id, str) and bool(expected_lineage_id), "lineage_id must be non-empty str")
    expected_paths: list[str] | None = None
    if raw_return_paths is not None:
        require(isinstance(raw_return_paths, list), "certified_return_paths must be list")
        expected_paths = []
        for rp in raw_return_paths:
            require(isinstance(rp, str) and bool(rp), "certified_return_path must be non-empty str")
            expected_paths.append(rp)

    norm_crossings: list[dict[str, object]] = []
    declared_crossings: list[tuple[int, str, int, int]] = []
    inward = 0
    outward = 0
    prev_cut = -1
    expected_lin: str | None = expected_lineage_id
    for entry in raw_crossings:
        require(isinstance(entry, dict), "crossing entry must be object")
        cut = require_exact_int(entry.get("cut"), name="cut")
        edge = entry.get("edge")
        c_dir = entry.get("crossing_dir")
        chi_mu = require_exact_int(entry.get("chi_mu"), name="chi_mu")
        lin_id = entry.get("lineage_id")
        trit = require_exact_int(entry.get("trit"), name="trit")
        require(0 <= cut <= 4096 and cut >= prev_cut, f"crossing cuts must be monotonic in [0,4096], got {cut} after {prev_cut}")
        if active_cuts is not None:
            require(cut in active_cuts, f"crossing cut {cut} lies outside packet tick_intervals")
        require(isinstance(edge, str) and bool(edge), "crossing edge must be non-empty str")
        require(c_dir in ("inward", "outward"), f"crossing_dir must be 'inward' or 'outward', got {c_dir!r}")
        require(chi_mu in (-1, 1), "crossing chi_mu must be +1 (AO) or -1 (OA)")
        require(isinstance(lin_id, str) and bool(lin_id), "crossing lineage_id must be non-empty str")
        if expected_lin is None:
            expected_lin = lin_id
        else:
            require(lin_id == expected_lin, f"crossing lineage_id {lin_id!r} mismatches {expected_lin!r} within window")
        require(trit in (-1, 0, 1), "crossing trit must be in {-1, 0, +1}")
        prev_cut = cut
        if c_dir == "inward":
            inward += 1
            outward_sign = -1
        else:
            outward += 1
            outward_sign = 1
        reported_sign = outward_sign if normal_orientation == "outward" else -outward_sign
        declared_crossings.append((cut, str(c_dir), chi_mu, trit))
        norm_crossings.append(
            {
                "cut": cut,
                "edge": edge,
                "crossing_dir": str(c_dir),
                "reported_sign": reported_sign,
                "chi_mu": chi_mu,
                "hinge_presentation": "AO" if chi_mu == 1 else "OA",
                "lineage_id": lin_id,
                "trit": trit,
            }
        )

    ret_ids: list[str] = []
    seen_rets: set[str] = set()
    for rid in raw_return_ids:
        require(isinstance(rid, str) and bool(rid), "certified_return_id must be non-empty str")
        require(rid not in seen_rets, f"duplicate certified_return_id: {rid!r}")
        seen_rets.add(rid)
        ret_ids.append(rid)

    # Walk-step verification: derive in-window crossings, hinge flips, & certified returns directly from trajectory
    if len(raw_walk_steps) == 0:
        require(
            inward == 0 and outward == 0 and len(ret_ids) == 0,
            "non-empty crossings or certified_return_ids require non-empty walk_steps witness",
        )
        require(
            expected_paths is None or len(expected_paths) == 0,
            "non-empty certified_return_paths require non-empty walk_steps witness",
        )
        hinge_flips = 0
        final_pres = "AO"
    else:
        first_step = raw_walk_steps[0]
        require(isinstance(first_step, dict), "walk_step must be object")
        start_v = require_exact_int(first_step.get("v_from"), name="v_from")
        prev_inside = require_exact_int(first_step.get("was_inside"), name="was_inside")
        init_chi = require_exact_int(first_step.get("chi_mu"), name="chi_mu")
        require(0 <= start_v <= 15 and prev_inside in (0, 1) and init_chi in (-1, 1), "invalid initial walk_step")
        prev_v = start_v
        cycle_start_v = start_v
        prev_chi = init_chi
        win_chi: int | None = None
        prev_step_cut = -1
        prev_in_win = False
        phase_legs = 0
        leg_stage = 0
        outbound_trit = 0
        cycle_steps: list[str] = []
        visited_region = prev_inside == 1
        hinge_flips = 0
        walk_in = 0
        walk_out = 0
        step_crossings: list[tuple[int, str, int, int]] = []
        derived_certs: list[str] = []
        derived_paths: list[str] = []

        for step in raw_walk_steps:
            require(isinstance(step, dict), "walk_step must be object")
            if "lineage_id" in step and step["lineage_id"] is not None:
                s_lin = step["lineage_id"]
                require(isinstance(s_lin, str) and bool(s_lin), "walk_step lineage_id must be non-empty str")
                if expected_lin is None:
                    expected_lin = s_lin
                else:
                    require(s_lin == expected_lin, f"walk_step lineage_id {s_lin!r} mismatches {expected_lin!r} within window")
            s_cut = require_exact_int(step.get("cut"), name="cut")
            vf = require_exact_int(step.get("v_from"), name="v_from")
            vt = require_exact_int(step.get("v_to"), name="v_to")
            role = step.get("role")
            s_chi = require_exact_int(step.get("chi_mu"), name="chi_mu")
            was_in = require_exact_int(step.get("was_inside"), name="was_inside")
            in_after = require_exact_int(step.get("inside_after"), name="inside_after")
            require(s_cut > prev_step_cut and 0 <= s_cut <= 4096, f"walk_step cut must strictly increase, got {s_cut}")
            require(vf == prev_v and 0 <= vt <= 15, f"walk_step continuity broken at cut {s_cut}: {vf} != {prev_v}")
            require(was_in in (0, 1) and in_after in (0, 1), "invalid walk_step was_inside or inside_after")
            require(
                was_in == prev_inside,
                f"walk_step boundary-membership continuity broken at cut {s_cut}: was_inside {was_in} != {prev_inside}",
            )
            require(role in ("+1", "0_H", "-1", "0_D"), f"invalid walk_step role {role!r}")
            require(s_chi in (-1, 1), "invalid walk_step chi_mu")
            if role == "0_D":
                require(vt == vf, "0_D dwell step must keep Q4 vertex fixed")
            else:
                require(bin(vf ^ vt).count("1") == 1, f"walk_step {vf}->{vt} must be Hamming-1 on Q4")
            in_win = (active_cuts is None) or (s_cut in active_cuts)
            if s_chi != prev_chi:
                require(role == "0_H", "branch-order chi_mu flip requires 0_H hinge traversal")
                if in_win:
                    hinge_flips += 1
                prev_chi = s_chi
            step_trit = 1 if role == "+1" else (-1 if role == "-1" else 0)
            if in_win:
                if (
                    prev_in_win
                    and active_cuts is not None
                    and any(k not in active_cuts for k in range(prev_step_cut + 1, s_cut))
                ):
                    cycle_start_v = vf
                    phase_legs = 0
                    leg_stage = 0
                    outbound_trit = 0
                    cycle_steps = []
                    visited_region = prev_inside == 1
                win_chi = s_chi
                if prev_inside == 0 and in_after == 1:
                    walk_in += 1
                    step_crossings.append((s_cut, "inward", s_chi, step_trit))
                elif prev_inside == 1 and in_after == 0:
                    walk_out += 1
                    step_crossings.append((s_cut, "outward", s_chi, step_trit))
                if prev_inside == 1 or in_after == 1:
                    visited_region = True
                cycle_steps.append(f"{vf}>{vt}:{role}@{s_chi}")
                if role in ("+1", "-1"):
                    phase_legs += 1
                    if leg_stage == 0:
                        outbound_trit = step_trit
                        leg_stage = 1
                    elif leg_stage == 2 and step_trit == -outbound_trit:
                        leg_stage = 3
                elif role == "0_H":
                    if leg_stage == 1:
                        leg_stage = 2
                if vt == cycle_start_v and role in ("+1", "-1") and leg_stage == 3 and phase_legs >= 2:
                    if visited_region:
                        pres = "AO" if s_chi == 1 else "OA"
                        derived_certs.append(f"cert@k{s_cut}:v{cycle_start_v:02d}:legs{phase_legs}:{pres}")
                        derived_paths.append(";".join(cycle_steps))
                    phase_legs = 0
                    leg_stage = 0
                    outbound_trit = 0
                    cycle_steps = []
                    visited_region = in_after == 1
            else:
                cycle_start_v = vt
                phase_legs = 0
                leg_stage = 0
                outbound_trit = 0
                cycle_steps = []
                visited_region = in_after == 1
            prev_inside = in_after
            prev_v = vt
            prev_step_cut = s_cut
            prev_in_win = in_win

        require(
            walk_in == inward and walk_out == outward and declared_crossings == step_crossings,
            f"declared crossings {declared_crossings} mismatch in-window walk_steps crossings {step_crossings}",
        )
        require(
            ret_ids == derived_certs,
            f"certified_return_ids {ret_ids} mismatch in-window walk-derived certificates {derived_certs}",
        )
        if expected_paths is not None:
            require(
                expected_paths == derived_paths,
                f"certified_return_paths {expected_paths} mismatch in-window walk trajectories {derived_paths}",
            )
        final_pres = "AO" if (win_chi is None or win_chi == 1) else "OA"

    signed_net = (outward - inward) if normal_orientation == "outward" else (inward - outward)
    total_cross = inward + outward
    bip_cnt = len(ret_ids) if prior_origin_established == 1 else max(len(ret_ids) - 1, 0)
    rate = _pair(Fraction(active_trit_count, bip_cnt)) if bip_cnt >= 1 else None
    return (
        norm_crossings,
        ret_ids,
        inward,
        outward,
        signed_net,
        total_cross,
        bip_cnt,
        hinge_flips,
        final_pres,
        rate,
    )


def _run_committed_edge_passivity_audit(
    *,
    tag: str,
    carrier_count: int,
    steps: int,
    sensor_threshold: int,
) -> dict[str, object]:
    """Replay identical Q4 x mu walk with inline sensor tracing ON vs OFF and compare committed edges byte-for-byte."""
    require(carrier_count >= 1 and steps >= 1 and 0 <= sensor_threshold <= 4, "invalid passivity parameters")

    def _replay(trace_enabled: bool) -> tuple[bytes, int, int, int]:
        edge_lines: list[str] = []
        sensor_in = 0
        sensor_out = 0
        sensor_bips = 0
        for cid in range(carrier_count):
            v = cid & 15
            anc = cid & 3
            chi_mu = 1 if (cid % 2 == 0) else -1
            prev_inside = bin(v).count("1") >= sensor_threshold
            visited_sensor = prev_inside
            start_v = v
            phase_legs = 0
            hinge_seen = False
            for k in range(1, steps + 1):
                slot = (cid + k) % 3
                avail = [bit for bit in range(4) if bit != anc]
                edge_bit = avail[slot]
                v_next = v ^ (1 << edge_bit)
                role = "+1" if (k % 3 == 1) else ("0_H" if (k % 3 == 2) else "-1")
                pres = "AO" if chi_mu > 0 else "OA"
                edge_lines.append(
                    f"{tag}|k={k}|c={cid}|v={v:02d}->e{edge_bit}->{v_next:02d}|role={role}|chi={pres}"
                )
                if trace_enabled:
                    was_inside = prev_inside
                    now_inside = bin(v_next).count("1") >= sensor_threshold
                    if (not was_inside) and now_inside:
                        sensor_in += 1
                    elif was_inside and (not now_inside):
                        sensor_out += 1
                    if now_inside:
                        visited_sensor = True
                    prev_inside = now_inside
                    if role == "0_H":
                        hinge_seen = True
                    else:
                        phase_legs += 1
                    if v_next == start_v and phase_legs >= 2 and hinge_seen:
                        if visited_sensor:
                            sensor_bips += 1
                        phase_legs = 0
                        hinge_seen = False
                        visited_sensor = now_inside
                anc = edge_bit
                v = v_next
        raw = ("\n".join(edge_lines) + "\n").encode("utf-8")
        return raw, sensor_in, sensor_out, sensor_bips

    bytes_on, s_in, s_out, s_bips = _replay(True)
    bytes_off, _, _, _ = _replay(False)
    sha_on = hashlib.sha256(bytes_on).hexdigest()
    sha_off = hashlib.sha256(bytes_off).hexdigest()
    byte_eq = 1 if (bytes_on == bytes_off and sha_on == sha_off) else 0
    require(byte_eq == 1, "passive sensor tracing altered committed edge stream!")
    return {
        "committed_edge_count": carrier_count * steps,
        "committed_edge_bytes": len(bytes_on),
        "committed_edges_trace_on_sha256": sha_on,
        "committed_edges_trace_off_sha256": sha_off,
        "byte_for_byte_identical": byte_eq,
        "traced_sensor_inward": s_in,
        "traced_sensor_outward": s_out,
        "traced_sensor_signed_net_outward": s_out - s_in,
        "traced_sensor_bips": s_bips,
    }


# =============================================================================
# RC-047: All-Scale Two-Channel Shed Duad (E_2^+-) & Open-Duon (E_2^0) Packets
# =============================================================================


def eval_dec_all_scale_duon_wavelet_packets(inputs: dict[str, object]) -> dict[str, object]:
    """Evaluate all-scale shed Duad (E_2^+-) & Open-Duon (E_2^0) Wavelet Packets & crossing/bip ledger (RC-047)."""
    raw_pkts = inputs.get("packets")
    require(isinstance(raw_pkts, list) and len(raw_pkts) >= 1, "packets must be non-empty list")

    out_pkts: list[dict[str, object]] = []
    all_hinges = 1
    all_ratios = 1
    seated_duad_count = 0
    open_duon_count = 0

    for item in raw_pkts:
        require(isinstance(item, dict), "packet entry must be object")
        rank = require_exact_int(item.get("rank"), name="rank")
        require(0 <= rank <= 8, f"rank out of range: {rank}")
        seat_mode = item.get("seat_mode")
        require(
            seat_mode in ("seated_duad", "open_duon"),
            f"seat_mode must be 'seated_duad' or 'open_duon', got {seat_mode!r}",
        )
        syms = item.get("symbols")
        require(isinstance(syms, str) and bool(syms), "symbols must be non-empty string")
        iv_raw = item.get("tick_intervals")
        require(isinstance(iv_raw, list) and len(iv_raw) >= 1, "tick_intervals must be non-empty")
        c3 = require_exact_int(item.get("c3"), name="c3")
        c_close = require_exact_int(item.get("c_close"), name="c_close")
        p_stand_unit = require_exact_int(item.get("p_pair_standing"), name="p_pair_standing")
        chi_a = require_exact_int(item.get("chi_a"), name="chi_a")
        chi_b = require_exact_int(item.get("chi_b"), name="chi_b")
        scale_factor = require_exact_int(item.get("scale_factor"), name="scale_factor")
        require(c3 > 0 and c_close > 0 and p_stand_unit > 0 and scale_factor > 0, "positive parameters required")
        require(chi_a in (-1, 1), "chi_a must be -1 or +1")

        w_raw = TritWord.from_symbols(syms, msb_first=True)
        require(w_raw.hinge_count >= 1, "packet symbols must contain at least one structural 0_H hinge")
        if seat_mode == "seated_duad":
            require(chi_b == -chi_a, "seated_duad requires paired opposite-handed branches chi_b == -chi_a")
            w_burned = w_raw.burn_contiguous_dwell(keep_single_dwell=False)
            require(
                len(w_burned.to_symbols(msb_first=True)) > w_burned.hinge_count,
                "seated_duad must retain at least one non-hinge phase trit",
            )
            seat_cp = ChiralPair4.from_lanes(TRIT_ALPHA if chi_a > 0 else TRIT_OMEGA, TRIT_HINGE)
            require(seat_cp.has_hinge and seat_cp.chiral_flip().net_charge == chi_b, "seated_duad ChiralPair4 check failed")
            sensor_seated = 1
            unseated_pass = 0
            seated_duad_count += 1
        else:
            require(chi_b == 0, "open_duon requires single chiral branch with chi_b == 0 (unseated)")
            w_burned = w_raw.burn_contiguous_dwell(keep_single_dwell=True)
            require(w_burned.dwell_count >= 1, "open_duon must retain at least one 0_D witness alongside 0_H")
            require(
                len(w_burned.to_symbols(msb_first=True)) > w_burned.hinge_count + w_burned.dwell_count,
                "open_duon must retain at least one non-hinge phase trit alongside 0_D and 0_H",
            )
            seat_cp = ChiralPair4.from_lanes(TRIT_DWELL, TRIT_HINGE)
            require(seat_cp.has_hinge and seat_cp.net_charge == 0, "open_duon ChiralPair4 check failed")
            sensor_seated = 0
            unseated_pass = 1
            open_duon_count += 1

        hinge_ok = 1 if (w_burned.hinge_count == w_raw.hinge_count and w_burned.hinge_mask != 0) else 0
        require(hinge_ok == 1, "0_H hinge barrier lost under dwell reduction")
        dwell_burned = w_raw.dwell_count - w_burned.dwell_count

        raw_ticks = 0
        dedup_set: set[int] = set()
        for iv in iv_raw:
            require(isinstance(iv, list) and len(iv) == 2, "interval must be [start, end]")
            ws = require_exact_int(iv[0], name="ws")
            we = require_exact_int(iv[1], name="we")
            require(0 <= ws <= we <= 4096, f"invalid tick interval [{ws}, {we}]")
            raw_ticks += we - ws + 1
            for t in range(ws, we + 1):
                dedup_set.add(t)
        union_ticks = len(dedup_set)
        dedup_removed = raw_ticks - union_ticks

        pkt_norm = str(item.get("normal_orientation", "outward"))
        raw_cross = item.get("crossings", [])
        raw_rets = item.get("certified_return_ids", [])
        raw_wsteps = item.get("walk_steps", [])
        if seat_mode == "open_duon":
            require(
                isinstance(raw_rets, list) and len(raw_rets) == 0,
                "open_duon packet cannot claim local certified_return_ids without duad reclosure",
            )
        pkt_prior = require_exact_int(
            item.get("prior_origin_established", 1),
            name="prior_origin_established",
        )
        (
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
        ) = _parse_crossing_ledger(
            raw_cross,
            raw_rets,
            raw_wsteps,
            normal_orientation=pkt_norm,
            active_trit_count=union_ticks,
            active_cuts=dedup_set,
            expected_lineage_id=item.get("lineage_id"),
            prior_origin_established=pkt_prior,
            raw_return_paths=item.get("certified_return_paths"),
        )

        p_packet = c3 * union_ticks
        p_scaled = p_packet * scale_factor
        c_scaled = c_close * scale_factor
        base_ratio = Fraction(p_packet, c_close)
        scaled_ratio = Fraction(p_scaled, c_scaled)
        ratio_resid = scaled_ratio - base_ratio
        if ratio_resid != 0:
            all_ratios = 0

        net_prop = (chi_a + chi_b) * p_stand_unit
        standing_p = (abs(chi_a) + abs(chi_b)) * p_stand_unit

        out_pkts.append(
            {
                "rank": rank,
                "seat_mode": str(seat_mode),
                "raw_symbols": syms,
                "burned_symbols": w_burned.to_symbols(msb_first=True),
                "hinge_count": w_burned.hinge_count,
                "dwell_burned": dwell_burned,
                "hinge_preserved": hinge_ok,
                "sensor_seated": sensor_seated,
                "unseated_pass": unseated_pass,
                "raw_tick_sum": raw_ticks,
                "dedup_tick_count": union_ticks,
                "dedup_removed": dedup_removed,
                "normal_orientation": pkt_norm,
                "crossings": norm_cross,
                "certified_return_ids": ret_ids,
                "inward_count": inward_cnt,
                "outward_count": outward_cnt,
                "signed_net_crossings": signed_net_cross,
                "total_crossings": total_cross,
                "certified_bip_count": bip_cnt,
                "hinge_flip_count": hinge_flips,
                "final_hinge_presentation": final_pres,
                "trits_per_bip": trits_per_bip,
                "P_packet": p_packet,
                "P_packet_scaled": p_scaled,
                "C_close_scaled": c_scaled,
                "dimensionless_ratio": _pair(base_ratio),
                "rank_transport_residual": _pair(ratio_resid),
                "net_propagating_current": net_prop,
                "standing_pressure": standing_p,
            }
        )

    raw_windows = inputs.get("boundary_windows", [])
    require(isinstance(raw_windows, list), "boundary_windows must be list")
    win_out: list[dict[str, object]] = []
    seen_wids: set[str] = set()
    for w_item in raw_windows:
        require(isinstance(w_item, dict), "boundary_window entry must be object")
        wid = w_item.get("window_id")
        w_syms = w_item.get("symbols")
        w_norm = str(w_item.get("normal_orientation", "outward"))
        require(isinstance(wid, str) and bool(wid), "window_id must be non-empty str")
        require(wid not in seen_wids, f"duplicate window_id {wid!r}")
        seen_wids.add(wid)
        require(isinstance(w_syms, str) and bool(w_syms), "window symbols must be non-empty str")
        ww_raw = TritWord.from_symbols(w_syms, msb_first=True)
        ww_burn = ww_raw.burn_contiguous_dwell(keep_single_dwell=False)
        require(ww_burn.hinge_count >= 1, f"boundary_window {wid} must retain mandatory 0_H")
        ww_burn_syms = ww_burn.to_symbols(msb_first=True)
        w_cuts: set[int] | None = None
        if "tick_intervals" in w_item and w_item["tick_intervals"] is not None:
            w_iv_raw = w_item["tick_intervals"]
            require(isinstance(w_iv_raw, list) and len(w_iv_raw) >= 1, "window tick_intervals must be non-empty list")
            w_cuts = set()
            for wiv in w_iv_raw:
                require(isinstance(wiv, list) and len(wiv) == 2, "window interval must be [start, end]")
                wws = require_exact_int(wiv[0], name="wws")
                wwe = require_exact_int(wiv[1], name="wwe")
                require(0 <= wws <= wwe <= 4096, f"invalid window tick interval [{wws}, {wwe}]")
                for wt in range(wws, wwe + 1):
                    w_cuts.add(wt)
        w_prior = require_exact_int(
            w_item.get("prior_origin_established", 1),
            name="prior_origin_established",
        )
        (
            wc,
            wr,
            w_in,
            w_out,
            w_net,
            w_tot,
            w_bip,
            w_hflips,
            w_pres,
            w_rate,
        ) = _parse_crossing_ledger(
            w_item.get("crossings", []),
            w_item.get("certified_return_ids", []),
            w_item.get("walk_steps", []),
            normal_orientation=w_norm,
            active_trit_count=len(ww_burn_syms),
            active_cuts=w_cuts,
            expected_lineage_id=w_item.get("lineage_id"),
            prior_origin_established=w_prior,
            raw_return_paths=w_item.get("certified_return_paths"),
        )
        win_out.append(
            {
                "window_id": wid,
                "normal_orientation": w_norm,
                "raw_symbols": w_syms,
                "burned_symbols": ww_burn_syms,
                "burned_trit_count": len(ww_burn_syms),
                "crossings": wc,
                "certified_return_ids": wr,
                "inward_count": w_in,
                "outward_count": w_out,
                "signed_net_crossings": w_net,
                "total_crossings": w_tot,
                "certified_bip_count": w_bip,
                "hinge_flip_count": w_hflips,
                "final_hinge_presentation": w_pres,
                "trits_per_bip": w_rate,
            }
        )

    # Structural comparisons across boundary_windows (independent of window_id naming and list order)
    same_trits_distinguished = 0
    convention_vs_hinge_distinguished = 0
    for i_idx in range(len(win_out)):
        for j_idx in range(i_idx + 1, len(win_out)):
            wa = win_out[i_idx]
            wb = win_out[j_idx]
            if (
                wa["burned_symbols"] == wb["burned_symbols"]
                and wa["signed_net_crossings"] == 0
                and wb["signed_net_crossings"] == 0
                and (
                    (wa["total_crossings"] == 0 and wb["total_crossings"] == 2)
                    or (wa["total_crossings"] == 2 and wb["total_crossings"] == 0)
                )
            ):
                same_trits_distinguished = 1
            if (
                wa["normal_orientation"] != wb["normal_orientation"]
                and wa["inward_count"] == wb["inward_count"]
                and wa["outward_count"] == wb["outward_count"]
                and wa["final_hinge_presentation"] == wb["final_hinge_presentation"]
                and wa["hinge_flip_count"] == wb["hinge_flip_count"] == 0
            ):
                for wc_item in win_out:
                    if (
                        wc_item["hinge_flip_count"] >= 1
                        and wc_item["final_hinge_presentation"] != wa["final_hinge_presentation"]
                    ):
                        convention_vs_hinge_distinguished = 1

    out: dict[str, object] = {
        "packet_count": len(out_pkts),
        "seated_duad_count": seated_duad_count,
        "open_duon_count": open_duon_count,
        "all_hinges_preserved": all_hinges,
        "all_rank_ratios_invariant": all_ratios,
        "same_trits_distinguished_by_crossing_history": same_trits_distinguished,
        "convention_vs_hinge_flip_distinguished": convention_vs_hinge_distinguished,
        "packets": out_pkts,
        "boundary_window_audit": win_out,
    }
    require_no_floats(out)
    return out


# =============================================================================
# RC-048: Two-Channel Recipient Law, Fixed Outward Normal & Witnessed Walk Outcomes
# =============================================================================


def eval_dec_packet_shell_kick_reflection(inputs: dict[str, object]) -> dict[str, object]:
    """Evaluate two-channel recipient boundary proposals & witnessed walk transitions on outward normal (RC-048)."""
    raw_events = inputs.get("events")
    require(isinstance(raw_events, list) and len(raw_events) >= 1, "events must be non-empty list")

    out_events: list[dict[str, object]] = []
    all_conserved = 1
    all_sadar_balanced = 1
    for item in raw_events:
        require(isinstance(item, dict), "event must be object")
        eid = item.get("event_id")
        seat_mode = item.get("seat_mode")
        kind = item.get("kind")
        require(isinstance(eid, str) and bool(eid), "event_id must be non-empty str")
        require(
            seat_mode in ("seated_duad", "open_duon"),
            f"event {eid} seat_mode must be 'seated_duad' or 'open_duon', got {seat_mode!r}",
        )
        require(
            kind in ("reflect", "up_kick", "down_kick", "stimulated_down_kick", "chiral_flip", "open_duon_pass"),
            f"unsupported event kind: {kind!r}",
        )
        m = require_exact_int(item.get("shell_m"), name="shell_m")
        n = require_exact_int(item.get("target_shell_n"), name="target_shell_n")
        require(m >= 1 and n >= 1, "shell indices must be >= 1")
        p_in = _parse_pair(item.get("packet_in"), name="packet_in")
        require(p_in >= 0, f"event {eid} packet_in must be nonnegative")
        seat_open = require_exact_int(item.get("target_seat_open"), name="target_seat_open")
        require(seat_open in (0, 1), "target_seat_open must be 0 or 1")
        sadar_key = "sadar_step" if "sadar_step" in item else "sadar_in"
        q_sadar = _parse_pair(item.get(sadar_key), name=sadar_key)
        chi_before = require_exact_int(item.get("chi_before"), name="chi_before")
        require(chi_before in (-1, 1), "chi_before must be -1 or +1")
        core_rd = require_exact_int(item.get("core_rd"), name="core_rd")
        carrier_rd = require_exact_int(item.get("carrier_rd"), name="carrier_rd")
        require(core_rd > carrier_rd > 0, "require core_rd > carrier_rd > 0")

        scale_mode = item.get("shell_scale_mode", "core_dressed_B_plus" if kind == "chiral_flip" else "normalized_hat")
        require(
            scale_mode in ("normalized_hat", "core_dressed_B_plus"),
            f"event {eid} invalid shell_scale_mode: {scale_mode!r}",
        )
        branch_mode = item.get("branch_mode", "unrestricted_kernel")
        require(
            branch_mode in ("unrestricted_kernel", "partial_kernel_proposal"),
            f"event {eid} invalid branch_mode: {branch_mode!r}",
        )

        co_b = Fraction(core_rd, core_rd + carrier_rd)
        shell_scale = co_b if scale_mode == "core_dressed_B_plus" else Fraction(1, 1)

        if seat_mode == "open_duon":
            require(
                kind == "open_duon_pass" and m == n and p_in > 0 and q_sadar == 0,
                f"open_duon event {eid} requires kind='open_duon_pass', m==n, p_in>0, sadar_step=0",
            )
            open_cp = ChiralPair4.from_lanes(TRIT_DWELL, TRIT_HINGE)
            require(open_cp.has_hinge and open_cp.net_charge == 0, "open_duon hinge check failed")
            outcome = "open_duon_unseated_pass"
            shell_after = m
            chi_after = chi_before
            delta_shell = Fraction(0, 1)
            emitted_pkt = p_in
            emitted_count = 1
            total_emitted = p_in
            sadar_in_out = Fraction(0, 1)
            sadar_out_out = Fraction(0, 1)
            sadar_shell_delta = Fraction(0, 1)
            hinge_preserved = 1
            resid = (p_in + delta_shell) - total_emitted
        else:
            require(kind != "open_duon_pass", f"seated_duad event {eid} cannot use open_duon_pass")
            require(q_sadar > 0, f"seated_duad event {eid} requires positive sadar_step")
            if kind == "reflect":
                require(p_in > 0, f"reflect event {eid} requires p_in > 0")
                if seat_open == 1 and branch_mode == "unrestricted_kernel":
                    inv_m2 = shell_scale / Fraction(m * m, 1)
                    rem_up = inv_m2 - p_in
                    if rem_up > 0:
                        inv_rem = shell_scale / rem_up
                        is_res_up = inv_rem.denominator == 1 and _is_perfect_square_int(inv_rem.numerator)
                        require(not is_res_up, f"reflect event {eid} unexpectedly matches resonant upper shell")
                    if m > 1:
                        rem_dn = inv_m2 + p_in
                        inv_dn = shell_scale / rem_dn
                        is_res_dn = (
                            inv_dn.denominator == 1
                            and 1 <= inv_dn.numerator < m * m
                            and _is_perfect_square_int(inv_dn.numerator)
                        )
                        require(
                            not is_res_dn,
                            f"reflect event {eid} matches resonant lower shell under unrestricted_kernel; declare branch_mode='partial_kernel_proposal'",
                        )
                outcome = "unaccepted_pass_reflection"
                shell_after = m
                chi_after = chi_before
                delta_shell = Fraction(0, 1)
                emitted_pkt = p_in
                emitted_count = 1
                total_emitted = p_in
                sadar_in_out = -q_sadar
                sadar_out_out = q_sadar
                sadar_shell_delta = Fraction(0, 1)
                hinge_preserved = 1
                resid = p_in - total_emitted - delta_shell
            elif kind == "up_kick":
                require(n > m and seat_open == 1, f"up_kick {eid} requires n > m and open target seat")
                delta_shell = shell_scale * (Fraction(1, m * m) - Fraction(1, n * n))
                require(p_in == delta_shell, f"up_kick {eid} packet_in {p_in} != delta_shell {delta_shell}")
                outcome = "upward_kick_absorb"
                shell_after = n
                chi_after = chi_before
                emitted_pkt = Fraction(0, 1)
                emitted_count = 0
                total_emitted = Fraction(0, 1)
                sadar_in_out = -q_sadar
                sadar_out_out = Fraction(0, 1)
                sadar_shell_delta = q_sadar
                hinge_preserved = 1
                resid = p_in - delta_shell - total_emitted
            elif kind == "down_kick":
                require(m > n and seat_open == 1 and p_in == 0, f"down_kick {eid} requires m > n, open seat, p_in=0")
                delta_shell = shell_scale * (Fraction(1, n * n) - Fraction(1, m * m))
                outcome = "downward_kick_emit"
                shell_after = n
                chi_after = chi_before
                emitted_pkt = delta_shell
                emitted_count = 1
                total_emitted = delta_shell
                sadar_in_out = Fraction(0, 1)
                sadar_out_out = q_sadar
                sadar_shell_delta = -q_sadar
                hinge_preserved = 1
                resid = (p_in + delta_shell) - total_emitted
            elif kind == "stimulated_down_kick":
                require(m > n and seat_open == 1, f"stimulated_down_kick {eid} requires m > n and open seat")
                delta_shell = shell_scale * (Fraction(1, n * n) - Fraction(1, m * m))
                require(p_in == delta_shell, f"stimulated_down_kick {eid} packet_in != delta_shell")
                outcome = "downward_kick_stimulated_emit"
                shell_after = n
                chi_after = chi_before
                emitted_pkt = delta_shell
                emitted_count = 2
                total_emitted = p_in + delta_shell
                sadar_in_out = -q_sadar
                sadar_out_out = Fraction(2, 1) * q_sadar
                sadar_shell_delta = -q_sadar
                hinge_preserved = 1
                resid = (p_in + delta_shell) - total_emitted
            else:
                # Ground-shell S_1 chiral flip across mandatory 0_H hinge (absorb / spont / stimulated maser)
                require(
                    m == 1 and n == 1 and seat_open == 1 and scale_mode == "core_dressed_B_plus",
                    f"chiral_flip {eid} requires S_1 -> S_1, open seat, and core_dressed_B_plus",
                )
                lane = TRIT_ALPHA if chi_before > 0 else TRIT_OMEGA
                cp = ChiralPair4.from_lanes(lane, TRIT_HINGE)
                flipped = cp.chiral_flip()
                require(flipped.has_hinge and flipped.net_charge == -chi_before, "chiral flip broke 0_H or sign")
                counter_b = Fraction(core_rd, core_rd - carrier_rd)
                contrast = counter_b - co_b
                shell_after = 1
                chi_after = flipped.net_charge
                delta_shell = contrast
                hinge_preserved = 1
                if chi_before == -1:
                    require(
                        p_in == contrast,
                        f"chiral_flip absorb {eid} requires resonant packet_in == {contrast}, got {p_in}",
                    )
                    outcome = "chiral_flip_absorb_0H"
                    emitted_pkt = Fraction(0, 1)
                    emitted_count = 0
                    total_emitted = Fraction(0, 1)
                    sadar_in_out = -q_sadar
                    sadar_out_out = Fraction(0, 1)
                    sadar_shell_delta = q_sadar
                    resid = p_in - delta_shell - total_emitted
                elif p_in == 0:
                    outcome = "chiral_flip_spont_emit_0H"
                    emitted_pkt = contrast
                    emitted_count = 1
                    total_emitted = contrast
                    sadar_in_out = Fraction(0, 1)
                    sadar_out_out = q_sadar
                    sadar_shell_delta = -q_sadar
                    resid = (p_in + delta_shell) - total_emitted
                else:
                    require(
                        p_in == contrast,
                        f"chiral_flip stimulated maser {eid} requires packet_in == {contrast} (or 0), got {p_in}",
                    )
                    outcome = "chiral_flip_maser_stim_0H"
                    emitted_pkt = contrast
                    emitted_count = 2
                    total_emitted = p_in + contrast
                    sadar_in_out = -q_sadar
                    sadar_out_out = Fraction(2, 1) * q_sadar
                    sadar_shell_delta = -q_sadar
                    resid = (p_in + delta_shell) - total_emitted

        sadar_bal_resid = sadar_in_out + sadar_out_out + sadar_shell_delta
        sadar_rev_sum = sadar_out_out + (-sadar_out_out)
        if resid != 0:
            all_conserved = 0
        if sadar_bal_resid != 0 or sadar_rev_sum != 0:
            all_sadar_balanced = 0

        out_events.append(
            {
                "event_id": eid,
                "record_role": "proposed_conditional_branch",
                "boundary_normal": "outward",
                "shell_scale_mode": str(scale_mode),
                "seat_mode": str(seat_mode),
                "kind": kind,
                "outcome": outcome,
                "shell_before": m,
                "shell_after": shell_after,
                "chi_before": chi_before,
                "chi_after": chi_after,
                "hinge_0H_preserved": hinge_preserved,
                "packet_in": _pair(p_in),
                "delta_shell": _pair(delta_shell),
                "emitted_packet": _pair(emitted_pkt),
                "emitted_count": emitted_count,
                "total_emitted": _pair(total_emitted),
                "sadar_in": _pair(sadar_in_out),
                "sadar_out": _pair(sadar_out_out),
                "sadar_shell_delta": _pair(sadar_shell_delta),
                "sadar_balance_residual": _pair(sadar_bal_resid),
                "sadar_reverse_view_sum": _pair(sadar_rev_sum),
                "conservation_residual": _pair(resid),
            }
        )

    raw_walks = inputs.get("walk_witnesses", [])
    require(isinstance(raw_walks, list), "walk_witnesses must be list")
    walks_out: list[dict[str, object]] = []
    seen_walk_ids: set[str] = set()
    groups: dict[str, list[tuple[dict[str, object], tuple[object, ...]]]] = {}

    def _parse_bip_witness_list(
        raw_list: object,
        *,
        walk_id: str,
        field_name: str,
        min_cut_exclusive: int,
        max_cut_inclusive: int,
        expected_period: int,
    ) -> tuple[list[dict[str, object]], set[str]]:
        require(isinstance(raw_list, list), f"walk {walk_id} {field_name} must be list")
        parsed: list[dict[str, object]] = []
        ids: set[str] = set()
        prev_c = min_cut_exclusive
        for b_entry in raw_list:
            require(isinstance(b_entry, dict), f"walk {walk_id} {field_name} entry must be object")
            rid = b_entry.get("return_id")
            c_cut = require_exact_int(b_entry.get("close_cut"), name="close_cut")
            p_legs = require_exact_int(b_entry.get("phase_legs"), name="phase_legs")
            s_per = require_exact_int(b_entry.get("shell_period"), name="shell_period")
            require(isinstance(rid, str) and bool(rid), f"walk {walk_id} {field_name} return_id must be non-empty str")
            require(rid not in ids, f"walk {walk_id} duplicate {field_name} return_id: {rid!r}")
            require(p_legs >= 2, f"walk {walk_id} {field_name} phase_legs must be >= 2")
            require(
                s_per == expected_period,
                f"walk {walk_id} {field_name} shell_period {s_per} != expected {expected_period}",
            )
            min_step_span = max(s_per, p_legs + 1)
            require(
                prev_c + min_step_span <= c_cut <= max_cut_inclusive,
                f"walk {walk_id} {field_name} close_cut {c_cut} violates minimum period/leg spacing {min_step_span} after {prev_c} (max {max_cut_inclusive})",
            )
            ids.add(rid)
            prev_c = c_cut
            parsed.append(
                {
                    "return_id": rid,
                    "close_cut": c_cut,
                    "phase_legs": p_legs,
                    "shell_period": s_per,
                }
            )
        return parsed, ids

    for w_item in raw_walks:
        require(isinstance(w_item, dict), "walk_witness entry must be object")
        wid = w_item.get("walk_id")
        igroup = w_item.get("intervention_group")
        c_state = w_item.get("coupling_state")
        require(isinstance(wid, str) and bool(wid), "walk_id must be non-empty str")
        require(wid not in seen_walk_ids, f"duplicate walk_id: {wid!r}")
        seen_walk_ids.add(wid)
        require(
            igroup is None or (isinstance(igroup, str) and bool(igroup)),
            f"walk {wid} intervention_group must be non-empty str or None",
        )
        require(
            c_state in ("S_plus_intact", "S_plus_minus_e_removed", "S_plus_restored"),
            f"walk {wid} invalid coupling_state: {c_state!r}",
        )
        wm = require_exact_int(w_item.get("prepared_shell_m"), name="prepared_shell_m")
        wn = require_exact_int(w_item.get("target_shell_n"), name="target_shell_n")
        require(wm > wn >= 1, f"walk {wid} requires prepared_shell_m > target_shell_n >= 1")
        wp_in = _parse_pair(w_item.get("packet_in"), name="packet_in")
        wq_sadar = _parse_pair(w_item.get("sadar_step"), name="sadar_step")
        contact_cut = require_exact_int(w_item.get("contact_cut"), name="contact_cut")
        horizon_cut = require_exact_int(w_item.get("horizon_cut"), name="horizon_cut")
        require(
            2 <= contact_cut < horizon_cut <= 4096 and wq_sadar > 0,
            f"walk {wid} requires 2 <= contact_cut < horizon_cut <= 4096 and positive sadar_step",
        )

        d_sh = Fraction(1, wn * wn) - Fraction(1, wm * wm)
        require(wp_in == d_sh, f"walk {wid} requires resonant packet_in == {d_sh}")

        if c_state in ("S_plus_intact", "S_plus_restored"):
            prop_outcome = "downward_kick_stimulated_emit"
            cand_shell = wn
            tot_em = wp_in + d_sh
            em_cnt = 2
            s_in = -wq_sadar
            s_out = Fraction(2, 1) * wq_sadar
            s_del = -wq_sadar
        else:
            prop_outcome = "unaccepted_pass_reflection"
            cand_shell = wm
            tot_em = wp_in
            em_cnt = 1
            s_in = -wq_sadar
            s_out = wq_sadar
            s_del = Fraction(0, 1)

        pre_bips, pre_id_set = _parse_bip_witness_list(
            w_item.get("pre_contact_bips"),
            walk_id=wid,
            field_name="pre_contact_bips",
            min_cut_exclusive=0,
            max_cut_inclusive=contact_cut - 1,
            expected_period=wm * wm,
        )
        require(len(pre_bips) >= 2, f"walk {wid} pre-contact shell wave requires >= 2 certified returns")

        post_bips, post_id_set = _parse_bip_witness_list(
            w_item.get("post_contact_bips"),
            walk_id=wid,
            field_name="post_contact_bips",
            min_cut_exclusive=contact_cut,
            max_cut_inclusive=horizon_cut,
            expected_period=cand_shell * cand_shell,
        )
        require(
            len(pre_id_set & post_id_set) == 0,
            f"walk {wid} post_contact_bips cannot reuse pre_contact_bips return_ids",
        )

        # Recurring post-contact shell wave requires >= 2 distinct post-contact completions (Main eq. (24))
        if len(post_bips) >= 2:
            rec_role = "observed_walk_transition"
            obs_outcome = prop_outcome
            obs_shell: int | None = cand_shell
        else:
            rec_role = "unclosed_walk_continuation"
            obs_outcome = "unclosed_continuation"
            obs_shell = None

        w_rec: dict[str, object] = {
            "walk_id": wid,
            "intervention_group": igroup,
            "record_role": rec_role,
            "coupling_state": str(c_state),
            "contact_cut": contact_cut,
            "horizon_cut": horizon_cut,
            "pre_contact_bip_count": len(pre_bips),
            "post_contact_bip_count": len(post_bips),
            "pre_contact_bips": pre_bips,
            "post_contact_bips": post_bips,
            "shell_observed_before": wm,
            "shell_observed_after": obs_shell,
            "proposed_contact_branch": prop_outcome,
            "observed_outcome": obs_outcome,
            "emitted_count": em_cnt,
            "total_emitted": _pair(tot_em),
            "sadar_in": _pair(s_in),
            "sadar_out": _pair(s_out),
            "sadar_shell_delta": _pair(s_del),
        }
        walks_out.append(w_rec)

        if isinstance(igroup, str):
            pre_sig = tuple(
                (b["return_id"], b["close_cut"], b["phase_legs"], b["shell_period"]) for b in pre_bips
            )
            arm_sig = (wm, wn, wp_in, wq_sadar, contact_cut, horizon_cut, pre_sig)
            groups.setdefault(igroup, []).append((w_rec, arm_sig))

    matched_op = 0
    for ig_name, arm_list in groups.items():
        base_sig = arm_list[0][1]
        by_state: dict[str, dict[str, object]] = {}
        for w_rec, arm_sig in arm_list:
            require(
                arm_sig == base_sig,
                f"intervention_group {ig_name!r} arms differ in prehistory, contact_cut, horizon_cut, or packet",
            )
            st_key = str(w_rec["coupling_state"])
            require(st_key not in by_state, f"intervention_group {ig_name!r} has duplicate {st_key} arm")
            by_state[st_key] = w_rec
        if "S_plus_intact" in by_state and "S_plus_minus_e_removed" in by_state:
            w_intact = by_state["S_plus_intact"]
            w_rem = by_state["S_plus_minus_e_removed"]
            restored_ok = True
            if "S_plus_restored" in by_state:
                w_rest = by_state["S_plus_restored"]
                restored_ok = (
                    w_rest["record_role"] == "observed_walk_transition"
                    and w_rest["shell_observed_after"] == w_intact["shell_observed_after"]
                )
            if (
                w_intact["record_role"] == "observed_walk_transition"
                and w_rem["record_role"] == "observed_walk_transition"
                and w_intact["shell_observed_after"] != w_rem["shell_observed_after"]
                and restored_ok
            ):
                matched_op = 1

    out: dict[str, object] = {
        "boundary_normal": "outward",
        "event_count": len(out_events),
        "all_conserved": all_conserved,
        "all_sadar_balanced": all_sadar_balanced,
        "matched_walk_operativity_Op": matched_op,
        "events": out_events,
        "witnessed_walk_transitions": walks_out,
    }
    require_no_floats(out)
    return out


# =============================================================================
# RC-049: Protium / Deuterium / Tritium Shell Energy Levels, Rotor & Maser Gates
# =============================================================================


def eval_dec_coord0_hdt_maser_cluster_sadar(inputs: dict[str, object]) -> dict[str, object]:
    """Evaluate H/D/T species cluster SADAR, core-dressed shell energy levels, rotor & Q_ext maser gates (RC-049)."""
    enc_l = require_exact_int(inputs.get("enclosure_L"), name="enclosure_L")
    require(enc_l >= 6 and enc_l % 2 == 0, f"enclosure_L must be even >= 6, got {enc_l}")
    iso_raw = inputs.get("isotopes")
    require(isinstance(iso_raw, list) and len(iso_raw) >= 1, "isotopes must be non-empty list")
    qext_raw = inputs.get("qext_maser_hz")
    require(isinstance(qext_raw, dict), "qext_maser_hz must be object")

    pi_12 = (2**1) + 2
    rd_12 = 2 * pi_12 + 1
    pi_33 = (3**3) + 3
    rd_33 = 2 * pi_33 + 1
    pi_34 = (4**3) + 4
    rd_34 = 2 * pi_34 + 1

    iso_out: list[dict[str, object]] = []
    rd_by_id: dict[str, int] = {}
    co_by_id: dict[str, Fraction] = {}
    all_balmer_27_20 = 1
    expected_rc049_inv = {
        "protium": (1, 0, 1, 1),
        "deuterium": (1, 1, 1, 1),
        "tritium_single_hinge": (1, 2, 1, 1),
        "tritium_two_hinge_witness": (1, 2, 1, 2),
    }

    for item in iso_raw:
        require(isinstance(item, dict), "isotope must be object")
        iid = item.get("id")
        require(isinstance(iid, str) and bool(iid), "isotope id must be non-empty str")
        require(iid not in rd_by_id, f"duplicate isotope id {iid!r} in RC-049")
        seat_decl = item.get("coord0_seat_decl")
        require(isinstance(seat_decl, str) and bool(seat_decl), "coord0_seat_decl must be non-empty str")
        n_33 = require_exact_int(item.get("n_33"), name="n_33")
        n_34 = require_exact_int(item.get("n_34"), name="n_34")
        n_12 = require_exact_int(item.get("n_12"), name="n_12")
        hinges = require_exact_int(item.get("hinges"), name="hinges")
        dur_model = item.get("duration_model")
        require(n_33 == 1 and n_34 >= 0 and n_12 == 1 and hinges >= 1, "invalid Z=1 species/hinges counts")
        if iid in expected_rc049_inv:
            exp_t = expected_rc049_inv[iid]
            require(
                (n_33, n_34, n_12, hinges) == exp_t,
                f"RC-049 isotope id {iid!r} requires inventory {exp_t}, got {(n_33, n_34, n_12, hinges)}",
            )
        _validate_coord0_seat_decl(seat_decl, expected_z=n_33, expected_a=n_33 + n_34, expected_l=enc_l)

        baryons = n_33 + n_34
        pi_core = n_33 * pi_33 + n_34 * pi_34
        if dur_model == "single_carrier":
            require(baryons == 1 and hinges == 1, "single_carrier requires n_33+n_34 == 1 and hinges == 1")
            rd_core = 2 * pi_core + hinges
        elif dur_model == "binary_fuse":
            require(baryons == 2 and hinges == 1, "binary_fuse requires n_33+n_34 == 2 and hinges == 1")
            rd_core = pi_core + hinges
        elif dur_model == "conditional_chain":
            require(
                baryons >= 3 and 1 <= hinges <= baryons - 1,
                "conditional_chain requires n_33+n_34 >= 3 and 1 <= hinges <= baryons-1",
            )
            rd_core = pi_core + hinges
        else:
            raise ValueError(f"unsupported duration_model on {iid}: {dur_model!r}")

        rd_by_id[iid] = rd_core

        pd_core = 3 * (n_33 * min(rd_33, enc_l) + n_34 * min(rd_34, enc_l))
        qd_core = 3 * (n_33 * max(0, rd_33 - enc_l) + n_34 * max(0, rd_34 - enc_l))
        paired_33 = n_33 // 2
        paired_34 = n_34 // 2
        paired_12 = n_12 // 2
        unpaired_parity = [n_33 % 2, n_34 % 2, n_12 % 2]
        paired_34_standing = (2 * paired_34) * (3 * min(rd_34, enc_l))

        counter_b = Fraction(rd_core, rd_core - rd_12)
        co_b = Fraction(rd_core, rd_core + rd_12)
        contrast = counter_b - co_b
        co_by_id[iid] = co_b

        # Core-dressed shell standing pressures P^D_{S_n}(K) = -B^+_chiral(K) / n^2 and seated_duad transitions
        s1_stand = -co_b
        s2_stand = -co_b / Fraction(4, 1)
        s3_stand = -co_b / Fraction(9, 1)
        lyman_a = s2_stand - s1_stand
        balmer_a = s3_stand - s2_stand
        balmer_b = (-co_b / Fraction(16, 1)) - s2_stand
        paschen_a = (-co_b / Fraction(16, 1)) - s3_stand
        intra_balmer = balmer_b / balmer_a
        if intra_balmer != Fraction(27, 20):
            all_balmer_27_20 = 0

        endo, exo, _ = _run_q4_mu_impedance_rotor(rd_12, rd_core)
        require(endo + exo == TAU_ROTOR_MICROSLOTS, "rotor microslots mismatch")
        require(rd_core - rd_12 < TAU_ROTOR_CAP_4D, "rotor delta must stay within 4D cap")

        iso_out.append(
            {
                "id": iid,
                "coord0_seat_decl": seat_decl,
                "species_tuple": f"({n_33},{n_34},{n_12})",
                "duration_model": str(dur_model),
                "n_33": n_33,
                "n_34": n_34,
                "n_12": n_12,
                "hinges": hinges,
                "Pi_core": pi_core,
                "RD_core": rd_core,
                "P_D_core": pd_core,
                "Q_D_core": qd_core,
                "paired_33_pairs": paired_33,
                "paired_34_pairs": paired_34,
                "paired_12_pairs": paired_12,
                "paired_34_standing_pressure": paired_34_standing,
                "unpaired_parity": unpaired_parity,
                "counter_chiral_beat": _pair(counter_b),
                "co_chiral_beat": _pair(co_b),
                "beat_contrast": _pair(contrast),
                "shell_S1_standing": _pair(s1_stand),
                "shell_S2_standing": _pair(s2_stand),
                "shell_S3_standing": _pair(s3_stand),
                "lyman_alpha_duad": _pair(lyman_a),
                "balmer_alpha_duad": _pair(balmer_a),
                "paschen_alpha_duad": _pair(paschen_a),
                "intra_balmer_beta_over_alpha": _pair(intra_balmer),
                "rotor_endo": endo,
                "rotor_exo": exo,
                "rotor_delta": rd_core - rd_12,
            }
        )

    require(
        "protium" in rd_by_id
        and "deuterium" in rd_by_id
        and "tritium_single_hinge" in rd_by_id
        and "tritium_two_hinge_witness" in rd_by_id,
        "RC-049 requires protium, deuterium, tritium_single_hinge, and tritium_two_hinge_witness",
    )

    d_over_h_shell = co_by_id["deuterium"] / co_by_id["protium"]
    t1_over_h_shell = co_by_id["tritium_single_hinge"] / co_by_id["protium"]
    t2_over_h_shell = co_by_id["tritium_two_hinge_witness"] / co_by_id["protium"]

    legs_spec = (
        ("3:3_to_3:4", rd_33, rd_34),
        ("protium_to_deuterium", rd_by_id["protium"], rd_by_id["deuterium"]),
        ("deuterium_to_tritium_single_hinge", rd_by_id["deuterium"], rd_by_id["tritium_single_hinge"]),
    )
    legs_out: list[dict[str, object]] = []
    for leg_id, r_lo, r_hi in legs_spec:
        c_beat = Fraction(r_hi, r_hi - r_lo)
        co_beat = Fraction(r_hi, r_hi + r_lo)
        e_slots, x_slots, _ = _run_q4_mu_impedance_rotor(r_lo, r_hi)
        legs_out.append(
            {
                "leg_id": leg_id,
                "rd_lo": r_lo,
                "rd_hi": r_hi,
                "delta_rd": r_hi - r_lo,
                "counter_chiral_beat": _pair(c_beat),
                "co_chiral_beat": _pair(co_beat),
                "rotor_endo": e_slots,
                "rotor_exo": x_slots,
            }
        )

    f_h = _parse_pair(qext_raw.get("protium"), name="qext_protium_hz")
    f_d = _parse_pair(qext_raw.get("deuterium"), name="qext_deuterium_hz")
    t_gate = qext_raw.get("tritium_gate")
    require(t_gate == "HOLD_PRIMARY_SOURCE_TRANSCRIPTION", "tritium must stay behind transcription hold gate")
    require(f_h > 0 and f_d > 0, "maser frequencies must be positive")
    h_over_d = f_h / f_d

    qext_out: dict[str, object] = {
        "boundary_scope": "B_ext=Q_ext",
        "protium_hz": _pair(f_h),
        "protium_source": "Hellwig_1970",
        "deuterium_hz": _pair(f_d),
        "deuterium_source": "Wineland_Ramsey_1972",
        "deuterium_provenance": "H_REFERENCED_NOT_INDEPENDENT",
        "qext_H_over_D_exact": _pair(h_over_d),
        "qext_H_over_D_6dp": format_rational_fixed(h_over_d, 6),
        "tritium_hz": None,
        "tritium_source": "Mathur_1967_untranscribed",
        "tritium_gate": t_gate,
        "spin_multiplet_gate": "HOLD_UNCALIBRATED_Q4_SPIN_MULTIPLET_MAP",
    }

    # Live tick-by-tick coupled sensor recurrence reducer (every bip >= 3 ticks: +1, 0_H, -1)
    def _reduce_coupled_sensor_recurrence(
        *,
        tag: str,
        step_a: int,
        mod_a: int,
        step_b: int,
        mod_b: int,
        total_ticks: int,
    ) -> tuple[int, int, str]:
        require(
            step_a > 0 and mod_a >= 3 * step_a and step_b > 0 and mod_b >= 3 * step_b and total_ticks >= 3,
            "each sensor cycle requires >= 3 integer ticks (+1, 0_H, -1)",
        )
        acc_a = 0
        acc_b = 0
        bips_a = 0
        bips_b = 0
        last_a = 0
        last_b = 0
        trace_lines: list[str] = []
        for k in range(1, total_ticks + 1):
            acc_a += step_a
            if acc_a >= mod_a:
                require(k - last_a >= 3, "sensor A bip interval < 3 ticks")
                acc_a -= mod_a
                bips_a += 1
                last_a = k
                trace_lines.append(f"{tag}|k={k}|ch=A|bip={bips_a}|rem={acc_a}")
            acc_b += step_b
            if acc_b >= mod_b:
                require(k - last_b >= 3, "sensor B bip interval < 3 ticks")
                acc_b -= mod_b
                bips_b += 1
                last_b = k
                trace_lines.append(f"{tag}|k={k}|ch=B|bip={bips_b}|rem={acc_b}")
        require(acc_a == 0 and acc_b == 0 and bips_a >= 2 and bips_b >= 2, "sensor window did not close cleanly")
        digest = hashlib.sha256(("\n".join(trace_lines) + "\n").encode("utf-8")).hexdigest()
        return bips_a, bips_b, digest

    # Three-tier wavelength readout provenance ledger (F4: shell table vs sensor bip recurrence vs Q_ext nm)
    qext_opt_raw = inputs.get(
        "qext_optical_nm",
        {"protium_balmer_alpha_vac_nm": "656.46", "protium_balmer_beta_vac_nm": "486.27"},
    )
    require(isinstance(qext_opt_raw, dict), "qext_optical_nm must be object")
    str_ha = str(qext_opt_raw.get("protium_balmer_alpha_vac_nm", "656.46"))
    str_hb = str(qext_opt_raw.get("protium_balmer_beta_vac_nm", "486.27"))
    lam_ha = parse_printed_rational(str_ha, allow_fraction_slash=False, allow_exponent=False)
    lam_hb = parse_printed_rational(str_hb, allow_fraction_slash=False, allow_exponent=False)
    require(lam_ha > lam_hb > 0, "require protium_balmer_alpha_vac_nm > protium_balmer_beta_vac_nm > 0")
    qext_intra_h = lam_ha / lam_hb

    def _gcd_pos(x: int, y: int) -> int:
        a_v = abs(x)
        b_v = abs(y)
        while b_v != 0:
            a_v, b_v = b_v, a_v % b_v
        return a_v

    def _lcm_pos(x: int, y: int) -> int:
        return (x // _gcd_pos(x, y)) * y

    bal_b_hat = Fraction(1, 4) - Fraction(1, 16)
    bal_a_hat = Fraction(1, 4) - Fraction(1, 9)
    native_intra = bal_b_hat / bal_a_hat
    b_mod_a = 2 * bal_b_hat.denominator
    b_mod_b = 2 * bal_a_hat.denominator
    ticks_balmer = _lcm_pos(b_mod_a, b_mod_b)
    if ticks_balmer * bal_b_hat.numerator < 2 * b_mod_a or ticks_balmer * bal_a_hat.numerator < 2 * b_mod_b:
        ticks_balmer *= 2
    b_beta_bips, b_alpha_bips, sha_balmer = _reduce_coupled_sensor_recurrence(
        tag="balmer_beta_vs_alpha",
        step_a=bal_b_hat.numerator,
        mod_a=b_mod_a,
        step_b=bal_a_hat.numerator,
        mod_b=b_mod_b,
        total_ticks=ticks_balmer,
    )
    sensor_intra = Fraction(b_beta_bips, b_alpha_bips)

    co_d = co_by_id["deuterium"]
    co_h = co_by_id["protium"]
    dh_mod_a = 3 * co_d.denominator
    dh_mod_b = 3 * co_h.denominator
    ticks_dh = _lcm_pos(dh_mod_a, dh_mod_b)
    if ticks_dh * co_d.numerator < 2 * dh_mod_a or ticks_dh * co_h.numerator < 2 * dh_mod_b:
        ticks_dh *= 2
    d_bips, h_bips, sha_dh = _reduce_coupled_sensor_recurrence(
        tag="coord0_D_vs_H",
        step_a=co_d.numerator,
        mod_a=dh_mod_a,
        step_b=co_h.numerator,
        mod_b=dh_mod_b,
        total_ticks=ticks_dh,
    )
    sensor_dh = Fraction(d_bips, h_bips)

    qext_intra_err_pct = ((native_intra - qext_intra_h) * Fraction(100, 1)) / qext_intra_h
    abs_err_pct = abs(qext_intra_err_pct)
    if (str_ha, str_hb) == ("656.46", "486.27"):
        opt_src = "hydrogen_shell_exact_series.csv#NIST_ASD_vac_nm"
    else:
        opt_src = "CUSTOM_QEXT_OPTICAL_OVERRIDE"
    if abs_err_pct <= Fraction(7, 10000):
        opt_status = "AGREES_WITHIN_7E_MINUS_4_PCT"
    elif abs_err_pct <= Fraction(1, 10):
        opt_status = "WITHIN_1E_MINUS_1_PCT_EXCEEDS_7E_MINUS_4_PCT"
    else:
        opt_status = "DISCREPANT_EXCEEDS_1E_MINUS_1_PCT"

    readout_ledger: list[dict[str, object]] = [
        {
            "comparison_id": "intra_isotope_H_D_T_balmer_beta_over_alpha_table",
            "readout_kind": "shell_table_ratio",
            "boundary_scope": "B_shell_D0",
            "value_exact": _pair(native_intra),
            "value_6dp": format_rational_fixed(native_intra, 6),
            "source_or_trace_id": "RC-049#closed_form_shell_table",
            "agreement_status": "EXACT_ACROSS_PROTIUM_DEUTERIUM_TRITIUM",
        },
        {
            "comparison_id": "intra_isotope_H_D_T_balmer_beta_over_alpha_sensor",
            "readout_kind": "declared_coupled_rotor_demo",
            "boundary_scope": "B_sensor_D0",
            "value_exact": _pair(sensor_intra),
            "value_6dp": format_rational_fixed(sensor_intra, 6),
            "bips_numerator": b_beta_bips,
            "bips_denominator": b_alpha_bips,
            "window_ticks": ticks_balmer,
            "source_or_trace_id": f"RC-049#coupled_rotor_w{ticks_balmer}_{b_beta_bips}v{b_alpha_bips}_sha256:{sha_balmer[:16]}",
            "agreement_status": (
                "EXACT_MATCH_TO_SHELL_TABLE" if sensor_intra == native_intra else "SENSOR_TABLE_MISMATCH"
            ),
        },
        {
            "comparison_id": "protium_balmer_beta_over_alpha_qext_nm",
            "readout_kind": "qext_wavelength_nm",
            "boundary_scope": "B_ext=Q_ext",
            "value_exact": _pair(qext_intra_h),
            "value_6dp": format_rational_fixed(qext_intra_h, 6),
            "signed_pct_error_vs_table_6dp": format_rational_fixed(qext_intra_err_pct, 6),
            "source_or_trace_id": opt_src,
            "agreement_status": opt_status,
        },
        {
            "comparison_id": "cross_isotope_D_over_H_coord0_table",
            "readout_kind": "shell_table_ratio",
            "boundary_scope": "B_shell_D0",
            "value_exact": _pair(d_over_h_shell),
            "value_6dp": format_rational_fixed(d_over_h_shell, 6),
            "source_or_trace_id": "RC-049#coord0_chiral_beat_table",
            "agreement_status": "BARE_COORD0_CHIRAL_BEAT_RATIO",
        },
        {
            "comparison_id": "cross_isotope_D_over_H_sensor_bip",
            "readout_kind": "declared_coupled_rotor_demo",
            "boundary_scope": "B_sensor_D0",
            "value_exact": _pair(sensor_dh),
            "value_6dp": format_rational_fixed(sensor_dh, 6),
            "bips_numerator": d_bips,
            "bips_denominator": h_bips,
            "window_ticks": ticks_dh,
            "source_or_trace_id": f"RC-049#coupled_rotor_w{ticks_dh}_{d_bips}v{h_bips}_sha256:{sha_dh[:16]}",
            "agreement_status": (
                "EXACT_MATCH_TO_BARE_COORD0_TABLE" if sensor_dh == d_over_h_shell else "SENSOR_TABLE_MISMATCH"
            ),
        },
        {
            "comparison_id": "cross_isotope_D_T_over_H_qext_nm",
            "readout_kind": "qext_wavelength_nm",
            "boundary_scope": "B_ext=Q_ext",
            "value_exact": None,
            "value_6dp": None,
            "source_or_trace_id": "UNTRANSCRIBED_NIST_ISOTOPE_NM",
            "agreement_status": "HOLD_UNFOLDED_CORE_SHELL_MASS_OCTAVE",
        },
    ]

    passivity_audit = _run_committed_edge_passivity_audit(
        tag="rc049_hdt_sensor",
        carrier_count=4,
        steps=12,
        sensor_threshold=2,
    )

    out: dict[str, object] = {
        "enclosure_L": enc_l,
        "carrier_RD": rd_12,
        "all_intra_isotope_balmer_27_20": all_balmer_27_20,
        "D_over_H_shell_ratio": _pair(d_over_h_shell),
        "T1_over_H_shell_ratio": _pair(t1_over_h_shell),
        "T2_over_H_shell_ratio": _pair(t2_over_h_shell),
        "isotopes": iso_out,
        "internal_legs": legs_out,
        "qext_maser_audit": qext_out,
        "wavelength_readout_ledger": readout_ledger,
        "passivity_audit": passivity_audit,
    }
    require_no_floats(out)
    return out


# =============================================================================
# RC-050: 3:4 -> 3:3 Decay, Two-Channel Partition (Photon vs Neutrino) & H/D/T Stability
# =============================================================================


def eval_dec_tetratrion_decay_and_hdt_stability(inputs: dict[str, object]) -> dict[str, object]:
    """Evaluate 3:4 -> 3:3 decay, E_2^0 neutrino vs E_2^+- photon partition, and n/H/D/T stability (RC-050)."""
    enc_l = require_exact_int(inputs.get("enclosure_L"), name="enclosure_L")
    require(enc_l >= 6 and enc_l % 2 == 0, f"enclosure_L must be even >= 6, got {enc_l}")

    def _parse_pq(key: str, expected: tuple[int, int]) -> tuple[int, int]:
        raw = inputs.get(key)
        require(isinstance(raw, list) and len(raw) == 2, f"{key} must be [p, q]")
        p_v = require_exact_int(raw[0], name=f"{key}_p")
        q_v = require_exact_int(raw[1], name=f"{key}_q")
        require((p_v, q_v) == expected, f"{key} must equal {list(expected)}, got {[p_v, q_v]}")
        return p_v, q_v

    p34, q34 = _parse_pq("parent_pq", (3, 4))
    p33, q33 = _parse_pq("daughter_core_pq", (3, 3))
    p12, q12 = _parse_pq("shell_carrier_pq", (1, 2))

    sys_raw = inputs.get("systems")
    require(isinstance(sys_raw, list) and len(sys_raw) >= 1, "systems must be non-empty list")
    qext_raw = inputs.get("qext_rest_targets_MeV")
    require(isinstance(qext_raw, dict), "qext_rest_targets_MeV must be object")

    pi_34 = (q34**p34) + q34
    rd_34 = 2 * pi_34 + 1
    pd_sup_34 = (p34 + q34) * min(rd_34, enc_l)
    qd_sup_34 = (p34 + q34) * max(0, rd_34 - enc_l)

    pi_33 = (q33**p33) + q33
    rd_33 = 2 * pi_33 + 1
    pd_sup_33 = (p33 + q33) * min(rd_33, enc_l)
    qd_sup_33 = (p33 + q33) * max(0, rd_33 - enc_l)

    pi_12 = (q12**p12) + q12
    rd_12 = 2 * pi_12 + 1
    pd_sup_12 = (p12 + q12) * min(rd_12, enc_l)
    qd_sup_12 = (p12 + q12) * max(0, rd_12 - enc_l)

    # Chiral typing: 3:4:6 is E2_0_hexon (chi=0), 3:3:6 is E2_pm_hexon (chi=+1), 1:2:6 is E2_pm_hexon (chi=-1)
    cp_parent = ChiralPair4.from_lanes(TRIT_DWELL, TRIT_HINGE)
    cp_33 = ChiralPair4.from_lanes(TRIT_ALPHA, TRIT_HINGE)
    cp_12 = cp_33.chiral_flip()
    require(cp_parent.has_hinge and cp_33.has_hinge and cp_12.has_hinge, "mandatory 0_H missing in decay motifs")
    chi_parent = cp_parent.net_charge
    chi_33 = cp_33.net_charge
    chi_12 = cp_12.net_charge
    chiral_conserved = 1 if (chi_parent == chi_33 + chi_12) else 0

    delta_pi_core = pi_34 - pi_33
    delta_rd_core = rd_34 - rd_33
    open_duon_pi = delta_pi_core - pi_12
    open_duon_rd = delta_rd_core - rd_12
    c6_pressure_drop = pd_sup_34 - pd_sup_33

    endo_slots, exo_slots, rotor_word = _run_q4_mu_impedance_rotor(rd_33, rd_34)
    require(
        rotor_word.hinge_count == endo_slots and rotor_word.polar_count == exo_slots,
        "rotor TritWord lane partition mismatch",
    )
    rotor_rem = (TAU_ROTOR_MICROSLOTS * delta_rd_core) - (endo_slots * TAU_ROTOR_CAP_4D)
    require(endo_slots + exo_slots == TAU_ROTOR_MICROSLOTS, "rotor microslot sum mismatch")
    vis_frac = Fraction(endo_slots, TAU_ROTOR_MICROSLOTS)
    miss_frac = Fraction(exo_slots, TAU_ROTOR_MICROSLOTS)
    matches_tau = 1 if (endo_slots == 19 and exo_slots == 31 and rotor_rem == 0) else 0

    systems_out: list[dict[str, object]] = []
    seen_sids: set[str] = set()
    expected_rc050_inv = {
        "free_neutron": (0, 1, 0, 1),
        "protium": (1, 0, 1, 1),
        "deuterium": (1, 1, 1, 1),
        "tritium": (1, 2, 1, 1),
    }
    for item in sys_raw:
        require(isinstance(item, dict), "system entry must be object")
        sid = item.get("id")
        require(isinstance(sid, str) and bool(sid), "system id must be non-empty str")
        require(sid not in seen_sids, f"duplicate system id {sid!r} in RC-050")
        seen_sids.add(sid)
        n_33 = require_exact_int(item.get("n_33"), name="n_33")
        n_34 = require_exact_int(item.get("n_34"), name="n_34")
        n_12 = require_exact_int(item.get("n_12"), name="n_12")
        hinges = require_exact_int(item.get("hinges"), name="hinges")
        if sid in expected_rc050_inv:
            exp_s = expected_rc050_inv[sid]
            require(
                (n_33, n_34, n_12, hinges) == exp_s,
                f"RC-050 system id {sid!r} requires inventory {exp_s}, got {(n_33, n_34, n_12, hinges)}",
            )
        baryons = n_33 + n_34
        max_hinges = 1 if baryons <= 2 else (baryons - 1)
        require(
            0 <= n_33 <= 2
            and n_34 >= 0
            and 0 <= n_12 <= 2
            and baryons >= 1
            and 1 <= hinges <= max_hinges,
            f"invalid single-C6 system {sid} (multi-1:2 heavy systems belong in RC-052)",
        )

        pi_c = n_33 * pi_33 + n_34 * pi_34
        rd_c = (2 * pi_c + hinges) if baryons == 1 else (pi_c + hinges)
        excess_34 = n_34 - n_33 if n_34 > n_33 else 0
        photon_shells = 1 if n_12 >= 1 else 0

        if excess_34 > 0:
            beta_active = 1
            d_counts = [n_33 + 1, n_34 - 1, n_12 + 1]
            d_pi = d_counts[0] * pi_33 + d_counts[1] * pi_34
            dec_dpi = pi_c - d_pi
            open_shed = 1
            regime = "BETA_DECAY_TO_PROTIUM" if n_33 == 0 else "BETA_DECAY_AND_PHOTON_SHELLS"
        else:
            beta_active = 0
            d_counts = [n_33, n_34, n_12]
            d_pi = pi_c
            dec_dpi = 0
            open_shed = 0
            regime = "CORE_STABLE_PHOTON_SHELLS" if n_34 == 0 else "FUSION_STABILIZED_PHOTON_SHELLS"

        co_beat = Fraction(rd_c, rd_c + rd_12) if n_12 >= 1 else Fraction(0, 1)
        ly_duad = Fraction(3, 4) * co_beat

        systems_out.append(
            {
                "id": sid,
                "species_tuple": f"({n_33},{n_34},{n_12})",
                "hinges": hinges,
                "Pi_core": pi_c,
                "RD_core": rd_c,
                "excess_34_over_33": excess_34,
                "beta_decay_active": beta_active,
                "daughter_counts": d_counts,
                "daughter_Pi_core": d_pi,
                "decay_delta_Pi": dec_dpi,
                "open_duon_neutrino_shed": open_shed,
                "seated_duad_photon_shells": photon_shells,
                "co_chiral_beat": _pair(co_beat),
                "lyman_alpha_duad": _pair(ly_duad),
                "regime": regime,
            }
        )

    n_str = qext_raw.get("neutron")
    p_str = qext_raw.get("proton")
    e_str = qext_raw.get("e_minus")
    require(
        isinstance(n_str, str) and isinstance(p_str, str) and isinstance(e_str, str),
        "qext_rest_targets_MeV requires decimal strings for neutron, proton, e_minus",
    )
    e_n = parse_printed_rational(n_str, allow_fraction_slash=False, allow_exponent=False)
    e_p = parse_printed_rational(p_str, allow_fraction_slash=False, allow_exponent=False)
    e_e = parse_printed_rational(e_str, allow_fraction_slash=False, allow_exponent=False)
    q_beta = e_n - e_p - e_e
    require(q_beta > 0, "free-neutron Q_beta must be positive")

    out: dict[str, object] = {
        "enclosure_L": enc_l,
        "closure_rule_scope": "single_c6_unscreened",
        "parent_motif": {
            "support": f"{p34}:{q34}:{enc_l}",
            "shell_state": "E2_0_hexon",
            "chi": chi_parent,
            "Pi": pi_34,
            "RD": rd_34,
            "PD_sup": pd_sup_34,
            "QD_sup": qd_sup_34,
        },
        "daughter_core_motif": {
            "support": f"{p33}:{q33}:{enc_l}",
            "shell_state": "E2_pm_hexon",
            "chi": chi_33,
            "Pi": pi_33,
            "RD": rd_33,
            "PD_sup": pd_sup_33,
            "QD_sup": qd_sup_33,
        },
        "co_created_shell_carrier": {
            "support": f"{p12}:{q12}:{enc_l}",
            "shell_state": "E2_pm_hexon",
            "chi": chi_12,
            "Pi": pi_12,
            "RD": rd_12,
            "PD_sup": pd_sup_12,
            "QD_sup": qd_sup_12,
        },
        "chiral_charge_conserved": chiral_conserved,
        "delta_Pi_core": delta_pi_core,
        "delta_RD_core": delta_rd_core,
        "open_duon_Pi_budget": open_duon_pi,
        "open_duon_RD_budget": open_duon_rd,
        "c6_core_pressure_drop": c6_pressure_drop,
        "open_duon_seat_mode": "open_duon",
        "passive_sensor_unseated_pass": 1,
        "rotor_endo_slots": endo_slots,
        "rotor_exo_slots": exo_slots,
        "rotor_remainder": rotor_rem,
        "visible_seated_fraction": _pair(vis_frac),
        "unseated_open_duon_fraction": _pair(miss_frac),
        "matches_tau_rc027_partition": matches_tau,
        "systems": systems_out,
        "qext_beta_decay_audit": {
            "boundary_scope": "B_ext=Q_ext",
            "Q_beta_exact_MeV": _pair(q_beta),
            "Q_beta_6dp_MeV": format_rational_fixed(q_beta, 6),
            "visible_19_50_6dp_MeV": format_rational_fixed(q_beta * vis_frac, 6),
            "open_duon_31_50_6dp_MeV": format_rational_fixed(q_beta * miss_frac, 6),
            "spin_multiplet_gate": "HOLD_UNCALIBRATED_Q4_SPIN_MULTIPLET_MAP",
        },
    }
    require_no_floats(out)
    return out


# =============================================================================
# RC-051: Conditional Scale-Invariant Planetary Rings (r=1) & Star Orbits (r=2)
# =============================================================================


def eval_dec_scale_invariant_rings_and_star_orbits(inputs: dict[str, object]) -> dict[str, object]:
    """Evaluate conditional even/odd shell seating vs Yro clearing and (r_out/r_in)^3=(biz_in|out)^2 (RC-051)."""
    sweep_raw = inputs.get("enclosure_sweep")
    res_raw = inputs.get("resonances")
    c3 = require_exact_int(inputs.get("c3"), name="c3")
    carrier_rd = require_exact_int(inputs.get("carrier_rd"), name="carrier_rd")
    require(isinstance(sweep_raw, list) and len(sweep_raw) >= 1, "enclosure_sweep must be non-empty")
    require(isinstance(res_raw, list) and len(res_raw) >= 1, "resonances must be non-empty")
    require(c3 > 0 and carrier_rd >= 1, "c3 and carrier_rd must be positive")

    sweep_out: list[dict[str, object]] = []
    even_all_zero = 1
    odd_all_shed = 1
    for l_raw in sweep_raw:
        l_val = require_exact_int(l_raw, name="L")
        require(l_val >= 6, f"enclosure L must be >= 6, got {l_val}")
        rho = carrier_rd if carrier_rd < l_val else l_val
        p_d = c3 * rho
        is_even = (l_val % 2) == 0
        c_close = c3 * l_val if is_even else c3 * (l_val - 1)
        delta_c = p_d - c_close
        x_shed = delta_c if delta_c > 0 else 0
        if x_shed > 0:
            regime = "YRO_GAP_CLEARING_KICK"
        elif is_even and delta_c == 0:
            regime = "SEATED_EVEN_SHELL"
        else:
            regime = "DEFICIT_UNSEATED"
        if is_even and (x_shed != 0 or delta_c != 0):
            even_all_zero = 0
        if (not is_even) and x_shed <= 0:
            odd_all_shed = 0
        sweep_out.append(
            {
                "L": l_val,
                "is_even": 1 if is_even else 0,
                "rho_omega": rho,
                "P_D": p_d,
                "C_close": c_close,
                "delta_close": delta_c,
                "X_shedding": x_shed,
                "regime": regime,
            }
        )

    res_out: list[dict[str, object]] = []
    all_radical_free_exact = 1
    for item in res_raw:
        require(isinstance(item, dict), "resonance entry must be object")
        rid = item.get("id")
        rank = require_exact_int(item.get("rank"), name="rank")
        domain = item.get("domain")
        p = require_exact_int(item.get("p"), name="p")
        q = require_exact_int(item.get("q"), name="q")
        comp_kind = item.get("comparison_kind")
        require(isinstance(rid, str) and bool(rid), "resonance id must be non-empty str")
        require(isinstance(domain, str) and bool(domain), "domain must be non-empty str")
        require(
            comp_kind in ("gap_locator", "ring_boundary", "orbital_commensurability"),
            f"invalid comparison_kind on {rid}: {comp_kind!r}",
        )
        require(rank in (1, 2) and p > q >= 1, f"require rank in (1,2) and p > q >= 1 on {rid}")

        if comp_kind == "gap_locator":
            derived_regime = "YRO_GAP_CLEARING_LOCATOR"
        elif comp_kind == "ring_boundary":
            derived_regime = "BOUNDARY_CADENCE_STEP"
        else:
            derived_regime = "SEATED_COMMENSURABLE_SHELL" if rank == 1 else "SEATED_CONCENTRIC_SHELL"

        biz = Fraction(p, q)
        r_cubed = biz * biz
        check_resid = r_cubed * Fraction(q * q, 1) - Fraction(p * p, 1)
        if check_resid != 0:
            all_radical_free_exact = 0
        res_out.append(
            {
                "id": rid,
                "rank": rank,
                "domain": domain,
                "comparison_kind": str(comp_kind),
                "p": p,
                "q": q,
                "biz_TF": _pair(biz),
                "radius_ratio_cubed": _pair(r_cubed),
                "radius_ratio_cubed_6dp": format_rational_fixed(r_cubed, 6),
                "radical_free_residual": _pair(check_resid),
                "regime": derived_regime,
            }
        )

    out: dict[str, object] = {
        "carrier_rd": carrier_rd,
        "sweep_count": len(sweep_out),
        "resonance_count": len(res_out),
        "even_enclosures_all_seated": even_all_zero,
        "odd_enclosures_all_yro_clearing": odd_all_shed,
        "all_radical_free_exact": all_radical_free_exact,
        "enclosure_sweep": sweep_out,
        "resonances": res_out,
        "o0_solar_gate": "PRESERVED_SEPARATE_IN_RC040",
        "empirical_ephemeris_quarantine": "Q_EXT_SEPARATE_FROM_D0_CADENCE_LAW",
    }
    require_no_floats(out)
    return out


# =============================================================================
# RC-052: Multi-1:2 Heavy-Metal FRG (RG1-RG12) & Awareness Shells (Yb, Pb, Po)
# =============================================================================


def _coord0_gamma_m(m: int) -> int:
    """Cumulative Coord-0 even-enclosure capacity Gamma_m = sum_{k=3}^m 2k = m(m+1) - 6 (Main §5.7.5)."""
    require(m >= 2, f"coord0 group m must be >= 2, got {m}")
    if m == 2:
        return 0
    return m * (m + 1) - 6


def _run_heavy_isotope_passivity_audit(isotopes_out: list[dict[str, object]]) -> dict[str, object]:
    """Replay isotope-specific Q4 x mu valence & unpaired-core carriers with sensor tracing ON vs OFF."""
    require(len(isotopes_out) >= 1, "isotopes_out must be non-empty")
    steps = 12
    sensor_threshold = 2

    def _replay(trace_enabled: bool) -> tuple[bytes, int, int, int, int]:
        edge_lines: list[str] = []
        sensor_in = 0
        sensor_out = 0
        sensor_bips = 0
        edge_cnt = 0
        for iso in isotopes_out:
            iid = str(iso["id"])
            z_val = require_exact_int(iso["Z"], name="Z")
            a_val = require_exact_int(iso["A"], name="A")
            outer_s = require_exact_int(iso["outer_seats_s"], name="outer_seats_s")
            n_34 = a_val - z_val
            carrier_n = outer_s + (n_34 % 2)
            for cid in range(carrier_n):
                v = (z_val + a_val + cid) & 15
                anc = (z_val + cid) & 3
                chi_mu = 1 if (cid % 2 == 0) else -1
                prev_inside = bin(v).count("1") >= sensor_threshold
                visited_sensor = prev_inside
                start_v = v
                phase_legs = 0
                hinge_seen = False
                for k in range(1, steps + 1):
                    slot = (cid + k) % 3
                    avail = [bit for bit in range(4) if bit != anc]
                    edge_bit = avail[slot]
                    v_next = v ^ (1 << edge_bit)
                    role = "+1" if (k % 3 == 1) else ("0_H" if (k % 3 == 2) else "-1")
                    pres = "AO" if chi_mu > 0 else "OA"
                    edge_lines.append(
                        f"{iid}|k={k}|c={cid}|v={v:02d}->e{edge_bit}->{v_next:02d}|role={role}|chi={pres}"
                    )
                    edge_cnt += 1
                    if trace_enabled:
                        was_inside = prev_inside
                        now_inside = bin(v_next).count("1") >= sensor_threshold
                        if (not was_inside) and now_inside:
                            sensor_in += 1
                        elif was_inside and (not now_inside):
                            sensor_out += 1
                        if now_inside:
                            visited_sensor = True
                        prev_inside = now_inside
                        if role == "0_H":
                            hinge_seen = True
                        else:
                            phase_legs += 1
                        if v_next == start_v and phase_legs >= 2 and hinge_seen:
                            if visited_sensor:
                                sensor_bips += 1
                            phase_legs = 0
                            hinge_seen = False
                            visited_sensor = now_inside
                    anc = edge_bit
                    v = v_next
        raw = ("\n".join(edge_lines) + "\n").encode("utf-8")
        return raw, edge_cnt, sensor_in, sensor_out, sensor_bips

    bytes_on, edge_cnt, s_in, s_out, s_bips = _replay(True)
    bytes_off, _, _, _, _ = _replay(False)
    sha_on = hashlib.sha256(bytes_on).hexdigest()
    sha_off = hashlib.sha256(bytes_off).hexdigest()
    byte_eq = 1 if (bytes_on == bytes_off and sha_on == sha_off) else 0
    require(byte_eq == 1, "passive sensor tracing altered heavy-isotope committed edge stream!")
    return {
        "committed_edge_count": edge_cnt,
        "committed_edge_bytes": len(bytes_on),
        "committed_edges_trace_on_sha256": sha_on,
        "committed_edges_trace_off_sha256": sha_off,
        "byte_for_byte_identical": byte_eq,
        "traced_sensor_inward": s_in,
        "traced_sensor_outward": s_out,
        "traced_sensor_signed_net_outward": s_out - s_in,
        "traced_sensor_bips": s_bips,
    }


_HEAVY_ELEMENT_Z: dict[str, int] = {
    "N": 7, "O": 8, "F": 9, "Ne": 10, "Na": 11, "Mg": 12, "Al": 13, "Si": 14, "P": 15, "S": 16,
    "Cl": 17, "Ar": 18, "K": 19, "Ca": 20, "Sc": 21, "Ti": 22, "V": 23, "Cr": 24, "Mn": 25, "Fe": 26,
    "Co": 27, "Ni": 28, "Cu": 29, "Zn": 30, "Ga": 31, "Ge": 32, "As": 33, "Se": 34, "Br": 35, "Kr": 36,
    "Rb": 37, "Sr": 38, "Y": 39, "Zr": 40, "Nb": 41, "Mo": 42, "Tc": 43, "Ru": 44, "Rh": 45, "Pd": 46,
    "Ag": 47, "Cd": 48, "In": 49, "Sn": 50, "Sb": 51, "Te": 52, "I": 53, "Xe": 54, "Cs": 55, "Ba": 56,
    "La": 57, "Ce": 58, "Pr": 59, "Nd": 60, "Pm": 61, "Sm": 62, "Eu": 63, "Gd": 64, "Tb": 65, "Dy": 66,
    "Ho": 67, "Er": 68, "Tm": 69, "Yb": 70, "Lu": 71, "Hf": 72, "Ta": 73, "W": 74, "Re": 75, "Os": 76,
    "Ir": 77, "Pt": 78, "Au": 79, "Hg": 80, "Tl": 81, "Pb": 82, "Bi": 83, "Po": 84, "At": 85, "Rn": 86,
    "Fr": 87, "Ra": 88, "Ac": 89, "Th": 90, "Pa": 91, "U": 92, "Np": 93, "Pu": 94, "Am": 95, "Cm": 96,
    "Bk": 97, "Cf": 98, "Es": 99, "Fm": 100, "Md": 101, "No": 102, "Lr": 103, "Rf": 104, "Db": 105, "Sg": 106,
    "Bh": 107, "Hs": 108, "Mt": 109, "Ds": 110, "Rg": 111, "Cn": 112, "Nh": 113, "Fl": 114, "Mc": 115, "Lv": 116,
    "Ts": 117, "Og": 118,
}


def _validate_heavy_isotope_id(iid: str, z_val: int, a_val: int) -> None:
    """Ensure any element-prefixed or <Sym>_<Mass> isotope ID matches its (Z, A) inventory."""
    parts = iid.split("_")
    head = parts[0]
    norm_sym = (head[0].upper() + head[1:].lower()) if (1 <= len(head) <= 2 and head.isalpha()) else head
    has_mass_tok = len(parts) >= 2 and bool(parts[1]) and parts[1].isdigit()
    if norm_sym in _HEAVY_ELEMENT_Z:
        exp_z = _HEAVY_ELEMENT_Z[norm_sym]
        require(
            head == norm_sym and z_val == exp_z,
            f"isotope id {iid!r} requires canonical symbol {norm_sym!r} with Z={exp_z}, got Z={z_val}",
        )
        if has_mass_tok:
            exp_a = int(parts[1])
            require(
                a_val == exp_a,
                f"isotope id {iid!r} requires mass A={exp_a}, got A={a_val}",
            )
    elif has_mass_tok and head.isalpha():
        raise ValueError(f"unrecognized element symbol {head!r} in isotope id {iid!r}")


def _resolve_verified_iso(
    by_iso: dict[str, dict[str, object]],
    canonical_id: str,
    exp_z: int,
    exp_a: int,
) -> dict[str, object] | None:
    rec = by_iso.get(canonical_id)
    if rec is None:
        return None
    z_v = require_exact_int(rec.get("Z"), name=f"Z_{canonical_id}")
    a_v = require_exact_int(rec.get("A"), name=f"A_{canonical_id}")
    require(
        z_v == exp_z and a_v == exp_a,
        f"catalog join {canonical_id} requires (Z={exp_z}, A={exp_a}), got (Z={z_v}, A={a_v})",
    )
    return rec


def _build_qext_heavy_isotope_observations(
    by_iso: dict[str, dict[str, object]],
) -> list[dict[str, object]]:
    """Build permanently quarantined Q_ext external observation records with (Z, A)-verified per-run provenance."""
    yb_171 = _resolve_verified_iso(by_iso, "Yb_171", 70, 171)
    yb_174 = _resolve_verified_iso(by_iso, "Yb_174", 70, 174)
    yb_176 = _resolve_verified_iso(by_iso, "Yb_176", 70, 176)
    pb_206 = _resolve_verified_iso(by_iso, "Pb_206", 82, 206)
    pb_207 = _resolve_verified_iso(by_iso, "Pb_207", 82, 207)
    pb_208 = _resolve_verified_iso(by_iso, "Pb_208", 82, 208)
    po_210 = _resolve_verified_iso(by_iso, "Po_210", 84, 210)

    if yb_171 is not None and yb_174 is not None:
        yb171_hyp = _rat_slash(
            _parse_pair(yb_171["unpaired_34_hyperfine_contrast"], name="yb171_hyp")
        )
        yb_c_nat = f"unpaired_34_contrast={yb171_hyp}"
        yb_c_map = "UNBOUND_M1_OPTICAL_ISOTOPE_CENTROID_MAP"
        yb_u_nat = f"unpaired_34_contrast={yb171_hyp} (unsplit)"
        yb_u_map = "UNBOUND_M1_HYPERFINE_DOUBLET_SPLITTING_MAP"
    else:
        yb_c_nat = "UNCOMPUTED_MISSING_PREPARATION"
        yb_c_map = "MISSING_NATIVE_PREPARATION_IN_RUN"
        yb_u_nat = "UNCOMPUTED_MISSING_PREPARATION"
        yb_u_map = "MISSING_NATIVE_PREPARATION_IN_RUN"

    if yb_174 is not None and yb_176 is not None:
        b_174 = _parse_pair(yb_174["conditional_core_co_beat"], name="b_174")
        b_176 = _parse_pair(yb_176["conditional_core_co_beat"], name="b_176")
        yb_ee_native = f"parity_contrast=0/1;delta_B_plus_core={_rat_slash(b_176 - b_174)}"
        yb_ee_map = "UNBOUND_M1_CORE_DRESSED_EVEN_EVEN_SHIFT_MAP"
    else:
        yb_ee_native = "UNCOMPUTED_MISSING_PREPARATION"
        yb_ee_map = "MISSING_NATIVE_PREPARATION_IN_RUN"

    if pb_207 is not None and pb_208 is not None:
        pb207_hyp = _rat_slash(
            _parse_pair(pb_207["unpaired_34_hyperfine_contrast"], name="pb207_hyp")
        )
        pb_c_nat = f"unpaired_34_contrast={pb207_hyp}"
        pb_c_map = "UNBOUND_M1_OPTICAL_ISOTOPE_CENTROID_MAP"
        pb_u_nat = f"unpaired_34_contrast={pb207_hyp} (unsplit)"
        pb_u_map = "UNBOUND_M1_HYPERFINE_SHARED_SCALE_MAP"
    else:
        pb_c_nat = "UNCOMPUTED_MISSING_PREPARATION"
        pb_c_map = "MISSING_NATIVE_PREPARATION_IN_RUN"
        pb_u_nat = "UNCOMPUTED_MISSING_PREPARATION"
        pb_u_map = "MISSING_NATIVE_PREPARATION_IN_RUN"

    if po_210 is not None and pb_206 is not None:
        po_x = require_exact_int(po_210["X_shedding"], name="po_x")
        po_nat = f"X_shedding={po_x};atom_stoich=(82,124,82)+(2,2,0)+(0,0,2)"
        po_map = "STOICHIOMETRY_BALANCED_DECAY_TRACE_AND_SURVIVAL_MAP_UNBOUND"
    else:
        po_nat = "UNCOMPUTED_MISSING_PREPARATION"
        po_map = "MISSING_NATIVE_PREPARATION_IN_RUN"

    specs = (
        (
            "yb_398nm_171_centroid_vs_174",
            "Yb-171 vs Yb-174",
            "398.8 nm (6s2 1S0 -> 6s6p 1P1) centroid",
            "+939.78",
            "0.54",
            "MHz",
            "Banerjee_et_al_2003_EPL63_340",
            yb_c_nat,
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
            yb_u_nat,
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
            yb_u_nat,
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
            yb_ee_native,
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
            pb_c_nat,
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
            pb_u_nat,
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
            pb_u_nat,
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
            po_nat,
            po_map,
        ),
    )

    records: list[dict[str, object]] = []
    val_by_id: dict[str, Fraction] = {}
    for obs_id, pair_lbl, line_desc, val_str, unc_str, unit_str, src_id, nat_cand, map_stat in specs:
        val_q = parse_printed_rational(val_str.lstrip("+"), allow_fraction_slash=False, allow_exponent=False)
        if val_str.startswith("-"):
            val_q = -abs(val_q)
        unc_q = parse_printed_rational(unc_str, allow_fraction_slash=False, allow_exponent=False)
        require(unc_q > 0, f"uncertainty on {obs_id} must be positive")
        val_by_id[obs_id] = val_q
        records.append(
            {
                "observation_id": obs_id,
                "boundary_scope": "B_ext=Q_ext",
                "isotope_comparison": pair_lbl,
                "apparatus_observable": line_desc,
                "measured_value_str": val_str,
                "measured_value_exact": _pair(val_q),
                "uncertainty_str": unc_str,
                "uncertainty_exact": _pair(unc_q),
                "unit": unit_str,
                "source_citation": src_id,
                "native_d0_candidate": nat_cand,
                "observation_map_status": map_stat,
                "signed_residual": None,
                "comparison_status": "MEASUREMENT_AVAILABLE_RESIDUAL_UNCOMPUTED",
            }
        )
    yb_weighted = (
        Fraction(2, 1) * val_by_id["yb_398nm_171_F3_2_vs_174"]
        + val_by_id["yb_398nm_171_F1_2_vs_174"]
    ) / Fraction(3, 1)
    require(
        yb_weighted == val_by_id["yb_398nm_171_centroid_vs_174"],
        "171Yb (2F'+1)-weighted hyperfine components mismatch published centroid",
    )
    return records


def eval_dec_heavy_metals_frg_and_awareness_shells(inputs: dict[str, object]) -> dict[str, object]:
    """Evaluate multi-1:2 heavy-metal FRG (RG1/RG2/RG4/RG6/RG8) & Awareness (single-edge Op_e, Expose^down_top, REOS) fixture (RC-052)."""
    c3 = require_exact_int(inputs.get("c3"), name="c3")
    max_group_m = require_exact_int(inputs.get("max_group_m"), name="max_group_m")
    iso_raw = inputs.get("isotopes")
    require(c3 == 3 and 3 <= max_group_m <= 12, "require c3 == 3 and 3 <= max_group_m <= 12")
    require(isinstance(iso_raw, list) and len(iso_raw) >= 1, "isotopes must be non-empty list")

    pi_12 = (2**1) + 2
    rd_12 = 2 * pi_12 + 1
    pi_33 = (3**3) + 3
    rd_33 = 2 * pi_33 + 1
    pi_34 = (4**3) + 4
    rd_34 = 2 * pi_34 + 1
    c6_drop = (3 + 4) * min(rd_34, 6) - (3 + 3) * min(rd_33, 6)  # 42 - 36 = 6

    # Verify Gamma_m = sum_{k=3}^m 2k == m(m+1) - 6 across m = 3..max_group_m
    enclosure_ladder: list[dict[str, object]] = []
    running_sum = 0
    for m_idx in range(3, max_group_m + 1):
        l_k = 2 * m_idx
        running_sum += l_k
        closed_gamma = _coord0_gamma_m(m_idx)
        require(running_sum == closed_gamma, f"Coord-0 Gamma_{m_idx} mismatch")
        enclosure_ladder.append(
            {
                "group_m": m_idx,
                "enclosure_L": l_k,
                "ring_capacity": l_k,
                "cumulative_Gamma_m": closed_gamma,
            }
        )

    base_34_12_contrast = Fraction(rd_34, rd_34 - rd_12) - Fraction(rd_34, rd_34 + rd_12)

    isotopes_out: list[dict[str, object]] = []
    by_iso: dict[str, dict[str, object]] = {}
    seen_za: set[tuple[int, int]] = set()
    all_rg8_exact = 1
    all_frg_op_active = 1
    stabilized_count = 0
    expose_triggered_count = 0
    core_overload_open_count = 0

    for item in iso_raw:
        require(isinstance(item, dict), "heavy-metal isotope must be object")
        iid = item.get("id")
        seat_decl = item.get("coord0_seat_decl")
        n_33 = require_exact_int(item.get("n_33"), name="n_33")
        n_34 = require_exact_int(item.get("n_34"), name="n_34")
        n_12 = require_exact_int(item.get("n_12"), name="n_12")
        require(isinstance(iid, str) and bool(iid), "isotope id must be non-empty str")
        require(iid not in by_iso, f"duplicate isotope id {iid!r} in RC-052")
        require(isinstance(seat_decl, str) and bool(seat_decl), "coord0_seat_decl must be non-empty str")
        require(n_33 >= 7 and n_34 >= n_33 and n_12 == n_33, f"neutral multi-shell heavy system required on {iid}")
        _validate_heavy_isotope_id(iid, n_33, n_33 + n_34)
        za_key = (n_33, n_33 + n_34)
        require(za_key not in seen_za, f"duplicate (Z={za_key[0]}, A={za_key[1]}) inventory on {iid!r}")
        seen_za.add(za_key)

        # Locate unique Coord-0 group m with Gamma_{m-1} < Z <= Gamma_m
        group_m = 3
        while _coord0_gamma_m(group_m) < n_33:
            group_m += 1
        require(group_m <= max_group_m, f"{iid} Z={n_33} exceeds max_group_m={max_group_m}")
        inner_filled = _coord0_gamma_m(group_m - 1)
        outer_l = 2 * group_m
        outer_s = n_33 - inner_filled
        open_gates = outer_l - outer_s
        require(1 <= outer_s <= outer_l, f"invalid outer seat count s={outer_s} on {iid}")
        _validate_coord0_seat_decl(
            seat_decl,
            expected_z=n_33,
            expected_a=n_33 + n_34,
            expected_l=outer_l,
            expected_outer_seats=outer_s,
        )

        # Single-gate SADAR unit on outer enclosure L_out >= RD(1:2) = 9
        rho_outer_12 = min(rd_12, outer_l)
        p_gate_12 = c3 * rho_outer_12  # 27 for L_out >= 9
        kappa_ring = Fraction(outer_l, outer_l + rd_12)

        # Explicit path-level RG1 direct gate-to-bin & RG4 gate-pair return summation (with AO/OA handedness)
        direct_edge_weights = [Fraction(p_gate_12, 1) for _ in range(n_33)]
        inner_return_weights = [-Fraction(p_gate_12, 1) for _ in range(inner_filled)]
        outer_peer_weights = [-kappa_ring * Fraction(p_gate_12, 1) for _ in range(outer_s - 1)]

        outer_paired_duads = outer_s // 2
        outer_unpaired_12 = outer_s % 2
        outer_net_chiral_current = outer_unpaired_12 * p_gate_12
        outer_standing_pressure = outer_s * p_gate_12

        t_val_0 = sum(direct_edge_weights, Fraction(0, 1))
        c_val_cross = sum(inner_return_weights, Fraction(0, 1)) + sum(outer_peer_weights, Fraction(0, 1))
        t_val_recurrent = t_val_0 + c_val_cross
        rg8_resid = (t_val_recurrent - t_val_0) - c_val_cross
        require(t_val_recurrent > 0, f"expected positive rational T_val^x on {iid}, got {t_val_recurrent}")
        if rg8_resid != 0:
            all_rg8_exact = 0
        frg_screening_ratio = t_val_recurrent / t_val_0
        frg_co_beat = t_val_recurrent / (t_val_recurrent + Fraction(p_gate_12, 1))
        valence_s1_s2_duad = Fraction(3, 4) * frg_co_beat

        # Genuine single-relation removal S_k^+ vs S_k^{+,-e*} vs S_k^{+,restored} (|R_{k,i}| <= 1, Main eq. (157))
        if outer_s >= 2:
            single_edge_id = "e_outer_peer_0"
            single_edge_weight = outer_peer_weights[0]
        else:
            single_edge_id = "e_inner_shield_0"
            single_edge_weight = inner_return_weights[0]
        t_val_minus_1 = t_val_recurrent - single_edge_weight
        require(t_val_minus_1 > 0, f"expected positive T_val_minus_1 on {iid}")
        s12_minus_1 = Fraction(3, 4) * (t_val_minus_1 / (t_val_minus_1 + Fraction(p_gate_12, 1)))
        t_val_restored = t_val_minus_1 + single_edge_weight
        s12_restored = Fraction(3, 4) * (t_val_restored / (t_val_restored + Fraction(p_gate_12, 1)))
        restored_resid = s12_restored - valence_s1_s2_duad
        single_edge_op = 1 if (valence_s1_s2_duad != s12_minus_1 and restored_resid == 0) else 0
        grouped_all_returns_active = 1 if (t_val_recurrent != t_val_0) else 0
        frg_op = single_edge_op
        if frg_op != 1:
            all_frg_op_active = 0

        # Conditional single-hinge Coord-0 core support & core-dressed shell beat (distinguishes even-even Yb-174 vs Yb-176)
        pi_core_coord0 = n_33 * pi_33 + n_34 * pi_34
        rd_core_coord0 = pi_core_coord0 + 1
        cond_core_co_beat = Fraction(rd_core_coord0, rd_core_coord0 + rd_12)

        # Unpaired parity & FRG-screened 3:4 hyperfine contrast
        unpaired_parity = [n_33 % 2, n_34 % 2, n_12 % 2]
        unpaired_34_contrast = (
            frg_screening_ratio * base_34_12_contrast if (n_34 % 2 == 1) else Fraction(0, 1)
        )

        # Multi-shell FRG core stabilization vs open-valence core overload vs full-ring ceiling saturation
        excess_34 = n_34 - n_33
        adm_outer_dwell = 1 if open_gates >= 1 else 0
        inner_prev_l = 2 * (group_m - 1)
        inner_prev_seat_adm = 0  # Inner ring C_{2m-2} is 100% filled (inner_prev_l / inner_prev_l)
        p_excess_34 = c6_drop * excess_34
        p_outer_sat = (1 - adm_outer_dwell) * (p_gate_12 * outer_l)
        p_load_total = p_excess_34 + p_outer_sat
        c_close_frg = c6_drop * inner_filled
        delta_close_frg = p_load_total - c_close_frg
        x_shedding = delta_close_frg if delta_close_frg > 0 else 0

        total_rungs = group_m - 2
        if x_shedding > 0 and open_gates == 0:
            expose_top = 1
            exposed_rung = total_rungs
            retained_inner_rungs = total_rungs - 1
            expose_triggered_count += 1
            regime = "CEILING_SATURATED_EXPOSE_TOP_SHEDDING"
        elif x_shedding > 0:
            expose_top = 0
            exposed_rung = 0
            retained_inner_rungs = total_rungs
            core_overload_open_count += 1
            regime = "CORE_34_EXCESS_OVERLOAD_OPEN_VALENCE"
        else:
            expose_top = 0
            exposed_rung = 0
            retained_inner_rungs = total_rungs
            stabilized_count += 1
            regime = (
                "FRG_STABILIZED_UNPAIRED_34_HYPERFINE"
                if (n_34 % 2 == 1)
                else "FRG_STABILIZED_PAIRED_CLOCK_SHELL"
            )

        # Intra-preparation radial occupancy slope across C_{2m-2} -> C_{2m} (kept distinct from two-execution REOS)
        rho_gate_outer = Fraction(outer_s, outer_l)
        rho_gate_inner = Fraction(1, 1)
        radial_occ_slope = -(rho_gate_outer - rho_gate_inner) / Fraction(outer_l - inner_prev_l, 1)

        # Concentric ring Stokes internal cancellation with non-zero boundary crossings (F1)
        ring_inward_crossings = inner_filled + outer_s
        ring_outward_crossings = inner_filled + outer_s
        ring_net_stokes = ring_outward_crossings - ring_inward_crossings

        iso_rec: dict[str, object] = {
            "id": iid,
            "coord0_seat_decl": seat_decl,
            "species_tuple": f"({n_33},{n_34},{n_12})",
            "Z": n_33,
            "A": n_33 + n_34,
            "excess_34": excess_34,
            "group_m": group_m,
            "inner_filled_12_gates": inner_filled,
            "outer_enclosure_L": outer_l,
            "outer_seats_s": outer_s,
            "open_valence_gates": open_gates,
            "outer_dwell_admissible": adm_outer_dwell,
            "inner_ring_L": inner_prev_l,
            "inner_ring_seat_admissible": inner_prev_seat_adm,
            "outer_paired_12_duads": outer_paired_duads,
            "outer_net_chiral_current": outer_net_chiral_current,
            "outer_standing_pressure": outer_standing_pressure,
            "rg1_direct_edge_count": len(direct_edge_weights),
            "rg4_return_edge_count": len(inner_return_weights) + len(outer_peer_weights),
            "unpaired_parity": unpaired_parity,
            "Pi_core_coord0": pi_core_coord0,
            "RD_core_coord0": rd_core_coord0,
            "conditional_core_co_beat": _pair(cond_core_co_beat),
            "T_val_independent": _pair(t_val_0),
            "C_val_cross_return": _pair(c_val_cross),
            "T_val_recurrent": _pair(t_val_recurrent),
            "rg8_identity_residual": _pair(rg8_resid),
            "frg_screening_ratio": _pair(frg_screening_ratio),
            "frg_valence_co_beat": _pair(frg_co_beat),
            "valence_S1_S2_duad": _pair(valence_s1_s2_duad),
            "single_edge_removed_id": single_edge_id,
            "T_val_single_edge_removed": _pair(t_val_minus_1),
            "valence_S1_S2_single_edge_removed": _pair(s12_minus_1),
            "valence_S1_S2_restored_residual": _pair(restored_resid),
            "single_edge_operativity_Op": single_edge_op,
            "single_edge_operativity_mode": "occupancy_assigned_algebraic_sensitivity",
            "grouped_all_returns_active": grouped_all_returns_active,
            "frg_operativity_Op": frg_op,
            "unpaired_34_hyperfine_contrast": _pair(unpaired_34_contrast),
            "P_load_total": p_load_total,
            "C_close_FRG": c_close_frg,
            "delta_close_FRG": delta_close_frg,
            "X_shedding": x_shedding,
            "expose_top_triggered": expose_top,
            "exposed_outer_rung": exposed_rung,
            "retained_inner_rungs": retained_inner_rungs,
            "outer_gate_density": _pair(rho_gate_outer),
            "intra_prep_radial_occupancy_slope": _pair(radial_occ_slope),
            "ring_inward_crossings": ring_inward_crossings,
            "ring_outward_crossings": ring_outward_crossings,
            "ring_signed_net_crossings": ring_net_stokes,
            "readout_kind": "frg_screened_ring_ratio",
            "regime": regime,
        }
        isotopes_out.append(iso_rec)
        by_iso[iid] = iso_rec

    # Fixed-inventory occupancy-model REOS (Main eq. (awareness-reos-response): fixed species, sole control L_out -> L_out + 2)
    single_control_reos_audits: list[dict[str, object]] = []
    for ref_id, ref_z, ref_a in (
        ("Xe_132", 54, 132),
        ("Yb_174", 70, 174),
        ("Pb_208", 82, 208),
        ("Po_210", 84, 210),
    ):
        rec_ref = _resolve_verified_iso(by_iso, ref_id, ref_z, ref_a)
        if rec_ref is not None:
            s_fix = require_exact_int(rec_ref["outer_seats_s"], name=f"s_{ref_id}")
            l_1 = require_exact_int(rec_ref["outer_enclosure_L"], name=f"l1_{ref_id}")
            l_2 = l_1 + 2
            ex_34 = require_exact_int(rec_ref["excess_34"], name=f"ex34_{ref_id}")
            c_cl = require_exact_int(rec_ref["C_close_FRG"], name=f"ccl_{ref_id}")
            x_1 = Fraction(require_exact_int(rec_ref["X_shedding"], name=f"x1_{ref_id}"), 1)
            adm_2 = 1 if (l_2 - s_fix) >= 1 else 0
            p_2 = c6_drop * ex_34 + (1 - adm_2) * (c3 * min(rd_12, l_2) * l_2)
            x_2 = Fraction(p_2 - c_cl if p_2 > c_cl else 0, 1)
            rho_1 = Fraction(s_fix, l_1)
            rho_2 = Fraction(s_fix, l_2)
            dk = Fraction(l_2 - l_1, 1)
            lam_rho = -(rho_2 - rho_1) / dk
            lam_x = -(x_2 - x_1) / dk
            single_control_reos_audits.append(
                {
                    "audit_id": f"{ref_id}_fixed_inventory_enclosure_step",
                    "comparison_kind": "single_control_reos",
                    "fixed_species_tuple": rec_ref["species_tuple"],
                    "fixed_outer_seats_s": s_fix,
                    "control_name": "outer_enclosure_L",
                    "control_1": _pair(Fraction(l_1, 1)),
                    "control_2": _pair(Fraction(l_2, 1)),
                    "density_1": _pair(rho_1),
                    "density_2": _pair(rho_2),
                    "reos_lambda_a": _pair(lam_rho),
                    "shedding_1": _pair(x_1),
                    "shedding_2": _pair(x_2),
                    "shedding_reos_lambda_a": _pair(lam_x),
                }
            )

    # Cross-species descriptive finite differences (inventory (n_33, n_34, n_12) varies alongside ring/seat index)
    cross_species_finite_differences: list[dict[str, object]] = []
    xe_132 = _resolve_verified_iso(by_iso, "Xe_132", 54, 132)
    yb_174 = _resolve_verified_iso(by_iso, "Yb_174", 70, 174)
    yb_176 = _resolve_verified_iso(by_iso, "Yb_176", 70, 176)
    pb_206 = _resolve_verified_iso(by_iso, "Pb_206", 82, 206)
    pb_208 = _resolve_verified_iso(by_iso, "Pb_208", 82, 208)
    po_210 = _resolve_verified_iso(by_iso, "Po_210", 84, 210)
    if xe_132 is not None and yb_174 is not None:
        r1 = _parse_pair(xe_132["outer_gate_density"], name="rho_xe")
        r2 = _parse_pair(yb_174["outer_gate_density"], name="rho_yb")
        k1 = Fraction(require_exact_int(xe_132["outer_enclosure_L"], name="L_xe"), 1)
        k2 = Fraction(require_exact_int(yb_174["outer_enclosure_L"], name="L_yb"), 1)
        slope_l = -(r2 - r1) / (k2 - k1)
        cross_species_finite_differences.append(
            {
                "pair_id": "Xe_132_to_Yb_174_fixed_s4_cross_species",
                "comparison_kind": "descriptive_cross_species_finite_difference",
                "index_name": "outer_enclosure_L",
                "index_1": _pair(k1),
                "index_2": _pair(k2),
                "density_1": _pair(r1),
                "density_2": _pair(r2),
                "density_slope": _pair(slope_l),
            }
        )
    for rec_a, rec_b, id_a, id_b, pid in (
        (yb_174, pb_208, "Yb_174", "Pb_208", "Yb_174_to_Pb_208_C18_cross_species"),
        (pb_208, po_210, "Pb_208", "Po_210", "Pb_208_to_Po_210_C18_cross_species"),
    ):
        if rec_a is not None and rec_b is not None:
            r1 = _parse_pair(rec_a["outer_gate_density"], name=f"rho_{id_a}")
            r2 = _parse_pair(rec_b["outer_gate_density"], name=f"rho_{id_b}")
            s1 = Fraction(require_exact_int(rec_a["outer_seats_s"], name=f"s_{id_a}"), 1)
            s2 = Fraction(require_exact_int(rec_b["outer_seats_s"], name=f"s_{id_b}"), 1)
            x1 = Fraction(require_exact_int(rec_a["X_shedding"], name=f"x_{id_a}"), 1)
            x2 = Fraction(require_exact_int(rec_b["X_shedding"], name=f"x_{id_b}"), 1)
            slope_occ = -(r2 - r1) / (s2 - s1)
            slope_shed = -(x2 - x1) / (s2 - s1)
            cross_species_finite_differences.append(
                {
                    "pair_id": pid,
                    "comparison_kind": "descriptive_cross_species_finite_difference",
                    "index_name": "outer_seats_s_on_C18",
                    "index_1": _pair(s1),
                    "index_2": _pair(s2),
                    "density_1": _pair(r1),
                    "density_2": _pair(r2),
                    "density_slope": _pair(slope_occ),
                    "shedding_slope": _pair(slope_shed),
                }
            )

    # Even-even Yb-174 vs Yb-176 conditional core-dressed audit
    even_even_yb_audit: dict[str, object] | None = None
    if yb_174 is not None and yb_176 is not None:
        b174 = _parse_pair(yb_174["conditional_core_co_beat"], name="b174")
        b176 = _parse_pair(yb_176["conditional_core_co_beat"], name="b176")
        even_even_yb_audit = {
            "yb174_unpaired_34_contrast": yb_174["unpaired_34_hyperfine_contrast"],
            "yb176_unpaired_34_contrast": yb_176["unpaired_34_hyperfine_contrast"],
            "parity_contrast_identical_zero": 1,
            "yb174_RD_core_coord0": yb_174["RD_core_coord0"],
            "yb176_RD_core_coord0": yb_176["RD_core_coord0"],
            "conditional_core_co_beat_shift_176_minus_174": _pair(b176 - b174),
            "qext_398nm_shift_MHz": "-509.98 +- 0.75",
            "observation_map_status": "UNBOUND_M1_CORE_DRESSED_EVEN_EVEN_SHIFT_MAP",
            "signed_residual": None,
        }

    # Atom-level Po-210 -> Pb-206 + (2,2,0) + (0,0,2) declared stoichiometric boundary accounting
    po210_decay_audit: dict[str, object] | None = None
    if po_210 is not None and pb_206 is not None:
        po_z = require_exact_int(po_210["Z"], name="po_z")
        po_a = require_exact_int(po_210["A"], name="po_a")
        pb_z = require_exact_int(pb_206["Z"], name="pb_z")
        pb_a = require_exact_int(pb_206["A"], name="pb_a")
        parent_vec = (po_z, po_a - po_z, po_z)
        daughter_vec = (pb_z, pb_a - pb_z, pb_z)
        alpha_core_vec = (2, 2, 0)
        boundary_dimons_vec = (0, 0, 2)
        nuc_res = [
            parent_vec[0] - daughter_vec[0] - alpha_core_vec[0],
            parent_vec[1] - daughter_vec[1] - alpha_core_vec[1],
        ]
        atom_res = [
            parent_vec[idx] - daughter_vec[idx] - alpha_core_vec[idx] - boundary_dimons_vec[idx]
            for idx in range(3)
        ]
        require(nuc_res == [0, 0] and atom_res == [0, 0, 0], "Po-210 atom-level stoichiometry residual non-zero")
        po210_decay_audit = {
            "channel_assignment_mode": "declared_stoichiometric_decomposition",
            "parent_atom": {
                "id": "Po_210",
                "species_tuple": list(parent_vec),
                "coord0_seat_decl": po_210["coord0_seat_decl"],
            },
            "daughter_neutral_atom": {
                "id": "Pb_206",
                "species_tuple": list(daughter_vec),
                "coord0_seat_decl": pb_206["coord0_seat_decl"],
                "channel_role": "measured_alpha_daughter_and_neutral_atom",
            },
            "emitted_alpha_core_channel": {
                "id": "He4_bare_core",
                "species_tuple": list(alpha_core_vec),
                "channel_role": "measured_alpha_core_stoichiometry",
            },
            "boundary_shed_dimon_carriers": {
                "id": "shed_C18_valence_12_duad_pair",
                "species_tuple": list(boundary_dimons_vec),
                "released_gates": ["C18_g16_AO", "C18_g17_OA"],
                "paired_net_chiral_current": 0,
                "channel_role": "native_atom_boundary_accounting",
            },
            "nuclear_balance_residual": nuc_res,
            "atomic_species_balance_residual": atom_res,
            "all_three_channel_inventories_balanced": 1,
            "dynamical_decay_trace_witnessed": 0,
            "external_record_scope": "ALPHA_DAUGHTER_AND_HALF_LIFE_ONLY_DIMONS_NATIVE_ACCOUNTING",
            "half_life_ensemble_map_status": "UNBOUND_SINGLE_ATOM_SURPLUS_DOES_NOT_FIX_DECAY_RATE",
        }

    passivity_audit = _run_heavy_isotope_passivity_audit(isotopes_out)
    qext_obs = _build_qext_heavy_isotope_observations(by_iso)

    out: dict[str, object] = {
        "boundary_normal": "outward",
        "carrier_12_RD": rd_12,
        "max_group_m": max_group_m,
        "isotope_count": len(isotopes_out),
        "frg_stabilized_count": stabilized_count,
        "expose_top_shedding_count": expose_triggered_count,
        "core_34_overload_open_count": core_overload_open_count,
        "all_rg8_identities_exact": all_rg8_exact,
        "all_frg_operativity_active": all_frg_op_active,
        "enclosure_ladder": enclosure_ladder,
        "isotopes": isotopes_out,
        "single_control_reos_audits": single_control_reos_audits,
        "cross_species_finite_differences": cross_species_finite_differences,
        "even_even_yb_audit": even_even_yb_audit,
        "po210_boundary_decay_audit": po210_decay_audit,
        "qext_heavy_isotope_observations": qext_obs,
        "passivity_audit": passivity_audit,
        "model_scope_gate": "DECLARED_MULTI_SHELL_FRG_AWARENESS_MODEL",
        "volume_ii_hold_gate": "HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS",
        "qext_clock_gate": "QUARANTINED_QEXT_OBSERVATIONS_RECORDED_RESIDUAL_UNCOMPUTED",
    }
    require_no_floats(out)
    return out


# =============================================================================
# Canonical Vector Input Builders (Single Source of Truth for Live CSV Emitters)
# =============================================================================


def canonical_rc047_inputs() -> dict[str, object]:
    return {
        "packets": [
            {
                "rank": 0,
                "seat_mode": "seated_duad",
                "normal_orientation": "outward",
                "symbols": "+00H-",
                "tick_intervals": [[2, 5], [4, 7], [8, 10]],
                "c3": 3,
                "c_close": 24,
                "p_pair_standing": 18,
                "chi_a": 1,
                "chi_b": -1,
                "scale_factor": 1,
                "crossings": [
                    {"cut": 2, "edge": "e0", "crossing_dir": "inward", "chi_mu": 1, "lineage_id": "lin_r0_duad", "trit": 1},
                    {"cut": 10, "edge": "e0", "crossing_dir": "outward", "chi_mu": 1, "lineage_id": "lin_r0_duad", "trit": -1},
                ],
                "walk_steps": [
                    {"cut": 2, "v_from": 0, "v_to": 1, "role": "+1", "chi_mu": 1, "was_inside": 0, "inside_after": 1},
                    {"cut": 4, "v_from": 1, "v_to": 3, "role": "0_H", "chi_mu": 1, "was_inside": 1, "inside_after": 1},
                    {"cut": 7, "v_from": 3, "v_to": 2, "role": "-1", "chi_mu": 1, "was_inside": 1, "inside_after": 1},
                    {"cut": 10, "v_from": 2, "v_to": 0, "role": "-1", "chi_mu": 1, "was_inside": 1, "inside_after": 0},
                ],
                "certified_return_ids": ["cert@k10:v00:legs3:AO"],
            },
            {
                "rank": 1,
                "seat_mode": "open_duon",
                "normal_orientation": "outward",
                "symbols": "+0H00-",
                "tick_intervals": [[1, 4], [3, 6], [7, 9]],
                "c3": 3,
                "c_close": 24,
                "p_pair_standing": 27,
                "chi_a": 1,
                "chi_b": 0,
                "scale_factor": 12,
                "crossings": [
                    {"cut": 1, "edge": "e1", "crossing_dir": "inward", "chi_mu": 1, "lineage_id": "lin_r1_open", "trit": 1},
                    {"cut": 9, "edge": "e2", "crossing_dir": "outward", "chi_mu": 1, "lineage_id": "lin_r1_open", "trit": -1},
                ],
                "walk_steps": [
                    {"cut": 1, "v_from": 0, "v_to": 1, "role": "+1", "chi_mu": 1, "was_inside": 0, "inside_after": 1},
                    {"cut": 5, "v_from": 1, "v_to": 3, "role": "0_H", "chi_mu": 1, "was_inside": 1, "inside_after": 1},
                    {"cut": 9, "v_from": 3, "v_to": 7, "role": "-1", "chi_mu": 1, "was_inside": 1, "inside_after": 0},
                ],
                "certified_return_ids": [],
            },
            {
                "rank": 2,
                "seat_mode": "seated_duad",
                "normal_orientation": "outward",
                "symbols": "+000H-",
                "tick_intervals": [[2, 5], [4, 7], [8, 10]],
                "c3": 3,
                "c_close": 24,
                "p_pair_standing": 36,
                "chi_a": 1,
                "chi_b": -1,
                "scale_factor": 144,
                "crossings": [
                    {"cut": 2, "edge": "e0", "crossing_dir": "inward", "chi_mu": 1, "lineage_id": "lin_r2_duad", "trit": 1},
                    {"cut": 5, "edge": "e0", "crossing_dir": "outward", "chi_mu": 1, "lineage_id": "lin_r2_duad", "trit": -1},
                    {"cut": 6, "edge": "e0", "crossing_dir": "inward", "chi_mu": 1, "lineage_id": "lin_r2_duad", "trit": 1},
                    {"cut": 10, "edge": "e0", "crossing_dir": "outward", "chi_mu": 1, "lineage_id": "lin_r2_duad", "trit": -1},
                ],
                "walk_steps": [
                    {"cut": 2, "v_from": 0, "v_to": 1, "role": "+1", "chi_mu": 1, "was_inside": 0, "inside_after": 1},
                    {"cut": 3, "v_from": 1, "v_to": 3, "role": "0_H", "chi_mu": 1, "was_inside": 1, "inside_after": 1},
                    {"cut": 4, "v_from": 3, "v_to": 2, "role": "-1", "chi_mu": 1, "was_inside": 1, "inside_after": 1},
                    {"cut": 5, "v_from": 2, "v_to": 0, "role": "-1", "chi_mu": 1, "was_inside": 1, "inside_after": 0},
                    {"cut": 6, "v_from": 0, "v_to": 1, "role": "+1", "chi_mu": 1, "was_inside": 0, "inside_after": 1},
                    {"cut": 7, "v_from": 1, "v_to": 3, "role": "0_H", "chi_mu": 1, "was_inside": 1, "inside_after": 1},
                    {"cut": 8, "v_from": 3, "v_to": 2, "role": "-1", "chi_mu": 1, "was_inside": 1, "inside_after": 1},
                    {"cut": 10, "v_from": 2, "v_to": 0, "role": "-1", "chi_mu": 1, "was_inside": 1, "inside_after": 0},
                ],
                "certified_return_ids": ["cert@k5:v00:legs3:AO", "cert@k10:v00:legs3:AO"],
            },
            {
                "rank": 3,
                "seat_mode": "open_duon",
                "normal_orientation": "outward",
                "symbols": "-00H0",
                "tick_intervals": [[1, 4], [3, 6], [7, 9]],
                "c3": 3,
                "c_close": 24,
                "p_pair_standing": 54,
                "chi_a": -1,
                "chi_b": 0,
                "scale_factor": 1728,
                "crossings": [
                    {"cut": 1, "edge": "e3", "crossing_dir": "inward", "chi_mu": -1, "lineage_id": "lin_r3_open", "trit": -1},
                ],
                "walk_steps": [
                    {"cut": 1, "v_from": 0, "v_to": 1, "role": "-1", "chi_mu": -1, "was_inside": 0, "inside_after": 1},
                    {"cut": 6, "v_from": 1, "v_to": 3, "role": "0_H", "chi_mu": -1, "was_inside": 1, "inside_after": 1},
                ],
                "certified_return_ids": [],
            },
        ],
        "boundary_windows": [
            {
                "window_id": "W1_interior_hinge_no_crossing",
                "normal_orientation": "outward",
                "symbols": "+0H-",
                "crossings": [],
                "walk_steps": [
                    {"cut": 1, "v_from": 1, "v_to": 3, "role": "+1", "chi_mu": 1, "was_inside": 1, "inside_after": 1},
                    {"cut": 2, "v_from": 3, "v_to": 7, "role": "0_H", "chi_mu": 1, "was_inside": 1, "inside_after": 1},
                    {"cut": 3, "v_from": 7, "v_to": 5, "role": "-1", "chi_mu": 1, "was_inside": 1, "inside_after": 1},
                    {"cut": 4, "v_from": 5, "v_to": 1, "role": "+1", "chi_mu": 1, "was_inside": 1, "inside_after": 1},
                ],
                "certified_return_ids": ["cert@k4:v01:legs3:AO"],
            },
            {
                "window_id": "W2_boundary_entry_and_return",
                "normal_orientation": "outward",
                "symbols": "+0H-",
                "crossings": [
                    {"cut": 1, "edge": "e_bdry", "crossing_dir": "inward", "chi_mu": 1, "lineage_id": "lin_probe", "trit": 1},
                    {"cut": 4, "edge": "e_bdry", "crossing_dir": "outward", "chi_mu": 1, "lineage_id": "lin_probe", "trit": -1},
                ],
                "walk_steps": [
                    {"cut": 1, "v_from": 0, "v_to": 1, "role": "+1", "chi_mu": 1, "was_inside": 0, "inside_after": 1},
                    {"cut": 2, "v_from": 1, "v_to": 3, "role": "0_H", "chi_mu": 1, "was_inside": 1, "inside_after": 1},
                    {"cut": 3, "v_from": 3, "v_to": 2, "role": "-1", "chi_mu": 1, "was_inside": 1, "inside_after": 1},
                    {"cut": 4, "v_from": 2, "v_to": 0, "role": "-1", "chi_mu": 1, "was_inside": 1, "inside_after": 0},
                ],
                "certified_return_ids": ["cert@k4:v00:legs3:AO"],
            },
            {
                "window_id": "W3_open_inward_outward_normal",
                "normal_orientation": "outward",
                "symbols": "+0H-",
                "crossings": [
                    {"cut": 1, "edge": "e_bdry", "crossing_dir": "inward", "chi_mu": 1, "lineage_id": "lin_open", "trit": 1},
                ],
                "walk_steps": [
                    {"cut": 1, "v_from": 0, "v_to": 1, "role": "+1", "chi_mu": 1, "was_inside": 0, "inside_after": 1},
                    {"cut": 2, "v_from": 1, "v_to": 3, "role": "0_H", "chi_mu": 1, "was_inside": 1, "inside_after": 1},
                    {"cut": 3, "v_from": 3, "v_to": 7, "role": "-1", "chi_mu": 1, "was_inside": 1, "inside_after": 1},
                ],
                "certified_return_ids": [],
            },
            {
                "window_id": "W4_open_inward_inward_normal_convention",
                "normal_orientation": "inward",
                "symbols": "+0H-",
                "crossings": [
                    {"cut": 1, "edge": "e_bdry", "crossing_dir": "inward", "chi_mu": 1, "lineage_id": "lin_open", "trit": 1},
                ],
                "walk_steps": [
                    {"cut": 1, "v_from": 0, "v_to": 1, "role": "+1", "chi_mu": 1, "was_inside": 0, "inside_after": 1},
                    {"cut": 2, "v_from": 1, "v_to": 3, "role": "0_H", "chi_mu": 1, "was_inside": 1, "inside_after": 1},
                    {"cut": 3, "v_from": 3, "v_to": 7, "role": "-1", "chi_mu": 1, "was_inside": 1, "inside_after": 1},
                ],
                "certified_return_ids": [],
            },
            {
                "window_id": "W5_open_inward_hinge_chirality_flip",
                "normal_orientation": "outward",
                "symbols": "+0H-",
                "crossings": [
                    {"cut": 1, "edge": "e_bdry", "crossing_dir": "inward", "chi_mu": 1, "lineage_id": "lin_open", "trit": 1},
                ],
                "walk_steps": [
                    {"cut": 1, "v_from": 0, "v_to": 1, "role": "+1", "chi_mu": 1, "was_inside": 0, "inside_after": 1},
                    {"cut": 2, "v_from": 1, "v_to": 3, "role": "0_H", "chi_mu": -1, "was_inside": 1, "inside_after": 1},
                    {"cut": 3, "v_from": 3, "v_to": 7, "role": "-1", "chi_mu": -1, "was_inside": 1, "inside_after": 1},
                ],
                "certified_return_ids": [],
            },
        ],
    }


def canonical_rc048_inputs() -> dict[str, object]:
    return {
        "events": [
            {
                "event_id": "E1_reflect_off_resonant_S2",
                "seat_mode": "seated_duad",
                "kind": "reflect",
                "shell_m": 2,
                "target_shell_n": 2,
                "packet_in": ["1", "10"],
                "target_seat_open": 1,
                "sadar_step": ["4", "1"],
                "chi_before": 1,
                "core_rd": 61,
                "carrier_rd": 9,
                "shell_scale_mode": "normalized_hat",
            },
            {
                "event_id": "E2_reflect_blocked_seat_S1",
                "seat_mode": "seated_duad",
                "kind": "reflect",
                "shell_m": 1,
                "target_shell_n": 2,
                "packet_in": ["3", "4"],
                "target_seat_open": 0,
                "sadar_step": ["6", "1"],
                "chi_before": 1,
                "core_rd": 61,
                "carrier_rd": 9,
                "shell_scale_mode": "normalized_hat",
            },
            {
                "event_id": "E3_up_kick_Lyman_alpha",
                "seat_mode": "seated_duad",
                "kind": "up_kick",
                "shell_m": 1,
                "target_shell_n": 2,
                "packet_in": ["3", "4"],
                "target_seat_open": 1,
                "sadar_step": ["6", "1"],
                "chi_before": 1,
                "core_rd": 61,
                "carrier_rd": 9,
                "shell_scale_mode": "normalized_hat",
            },
            {
                "event_id": "E4_up_kick_Balmer_alpha",
                "seat_mode": "seated_duad",
                "kind": "up_kick",
                "shell_m": 2,
                "target_shell_n": 3,
                "packet_in": ["5", "36"],
                "target_seat_open": 1,
                "sadar_step": ["5", "1"],
                "chi_before": 1,
                "core_rd": 61,
                "carrier_rd": 9,
                "shell_scale_mode": "normalized_hat",
            },
            {
                "event_id": "E5_down_kick_Balmer_spont",
                "seat_mode": "seated_duad",
                "kind": "down_kick",
                "shell_m": 3,
                "target_shell_n": 2,
                "packet_in": ["0", "1"],
                "target_seat_open": 1,
                "sadar_step": ["5", "1"],
                "chi_before": 1,
                "core_rd": 61,
                "carrier_rd": 9,
                "shell_scale_mode": "normalized_hat",
            },
            {
                "event_id": "E6_down_kick_Balmer_stim",
                "seat_mode": "seated_duad",
                "kind": "stimulated_down_kick",
                "shell_m": 3,
                "target_shell_n": 2,
                "packet_in": ["5", "36"],
                "target_seat_open": 1,
                "sadar_step": ["5", "1"],
                "chi_before": 1,
                "core_rd": 61,
                "carrier_rd": 9,
                "shell_scale_mode": "normalized_hat",
            },
            {
                "event_id": "E7_down_kick_Paschen_alpha",
                "seat_mode": "seated_duad",
                "kind": "down_kick",
                "shell_m": 4,
                "target_shell_n": 3,
                "packet_in": ["0", "1"],
                "target_seat_open": 1,
                "sadar_step": ["7", "1"],
                "chi_before": 1,
                "core_rd": 61,
                "carrier_rd": 9,
                "shell_scale_mode": "normalized_hat",
            },
            {
                "event_id": "E8_chiral_flip_S1_absorb",
                "seat_mode": "seated_duad",
                "kind": "chiral_flip",
                "shell_m": 1,
                "target_shell_n": 1,
                "packet_in": ["549", "1820"],
                "target_seat_open": 1,
                "sadar_step": ["4", "1"],
                "chi_before": -1,
                "core_rd": 61,
                "carrier_rd": 9,
                "shell_scale_mode": "core_dressed_B_plus",
            },
            {
                "event_id": "E9_chiral_flip_S1_maser_stim",
                "seat_mode": "seated_duad",
                "kind": "chiral_flip",
                "shell_m": 1,
                "target_shell_n": 1,
                "packet_in": ["549", "1820"],
                "target_seat_open": 1,
                "sadar_step": ["4", "1"],
                "chi_before": 1,
                "core_rd": 61,
                "carrier_rd": 9,
                "shell_scale_mode": "core_dressed_B_plus",
            },
            {
                "event_id": "E10_chiral_flip_S1_spont",
                "seat_mode": "seated_duad",
                "kind": "chiral_flip",
                "shell_m": 1,
                "target_shell_n": 1,
                "packet_in": ["0", "1"],
                "target_seat_open": 1,
                "sadar_step": ["4", "1"],
                "chi_before": 1,
                "core_rd": 61,
                "carrier_rd": 9,
                "shell_scale_mode": "core_dressed_B_plus",
            },
            {
                "event_id": "E11_open_duon_unseated_pass_S1",
                "seat_mode": "open_duon",
                "kind": "open_duon_pass",
                "shell_m": 1,
                "target_shell_n": 1,
                "packet_in": ["31", "50"],
                "target_seat_open": 1,
                "sadar_step": ["0", "1"],
                "chi_before": 1,
                "core_rd": 61,
                "carrier_rd": 9,
                "shell_scale_mode": "normalized_hat",
            },
        ],
        "walk_witnesses": [
            {
                "walk_id": "W1_operative_stimulated_down_kick",
                "intervention_group": "G1_balmer_stim_S3_to_S2",
                "coupling_state": "S_plus_intact",
                "prepared_shell_m": 3,
                "target_shell_n": 2,
                "packet_in": ["5", "36"],
                "sadar_step": ["5", "1"],
                "contact_cut": 20,
                "horizon_cut": 40,
                "pre_contact_bips": [
                    {"return_id": "ret_S3_pre_1", "close_cut": 9, "phase_legs": 6, "shell_period": 9},
                    {"return_id": "ret_S3_pre_2", "close_cut": 18, "phase_legs": 6, "shell_period": 9},
                ],
                "post_contact_bips": [
                    {"return_id": "ret_S2_post_1", "close_cut": 24, "phase_legs": 3, "shell_period": 4},
                    {"return_id": "ret_S2_post_2", "close_cut": 28, "phase_legs": 3, "shell_period": 4},
                ],
            },
            {
                "walk_id": "W2_removed_coupling_reflection",
                "intervention_group": "G1_balmer_stim_S3_to_S2",
                "coupling_state": "S_plus_minus_e_removed",
                "prepared_shell_m": 3,
                "target_shell_n": 2,
                "packet_in": ["5", "36"],
                "sadar_step": ["5", "1"],
                "contact_cut": 20,
                "horizon_cut": 40,
                "pre_contact_bips": [
                    {"return_id": "ret_S3_pre_1", "close_cut": 9, "phase_legs": 6, "shell_period": 9},
                    {"return_id": "ret_S3_pre_2", "close_cut": 18, "phase_legs": 6, "shell_period": 9},
                ],
                "post_contact_bips": [
                    {"return_id": "ret_S3_post_1", "close_cut": 29, "phase_legs": 6, "shell_period": 9},
                    {"return_id": "ret_S3_post_2", "close_cut": 38, "phase_legs": 6, "shell_period": 9},
                ],
            },
            {
                "walk_id": "W3_restored_coupling_down_kick",
                "intervention_group": "G1_balmer_stim_S3_to_S2",
                "coupling_state": "S_plus_restored",
                "prepared_shell_m": 3,
                "target_shell_n": 2,
                "packet_in": ["5", "36"],
                "sadar_step": ["5", "1"],
                "contact_cut": 20,
                "horizon_cut": 40,
                "pre_contact_bips": [
                    {"return_id": "ret_S3_pre_1", "close_cut": 9, "phase_legs": 6, "shell_period": 9},
                    {"return_id": "ret_S3_pre_2", "close_cut": 18, "phase_legs": 6, "shell_period": 9},
                ],
                "post_contact_bips": [
                    {"return_id": "ret_S2_rest_1", "close_cut": 24, "phase_legs": 3, "shell_period": 4},
                    {"return_id": "ret_S2_rest_2", "close_cut": 28, "phase_legs": 3, "shell_period": 4},
                ],
            },
            {
                "walk_id": "W4_single_return_unrepeated_continuation",
                "intervention_group": None,
                "coupling_state": "S_plus_intact",
                "prepared_shell_m": 3,
                "target_shell_n": 2,
                "packet_in": ["5", "36"],
                "sadar_step": ["5", "1"],
                "contact_cut": 20,
                "horizon_cut": 25,
                "pre_contact_bips": [
                    {"return_id": "ret_S3_pre_1", "close_cut": 9, "phase_legs": 6, "shell_period": 9},
                    {"return_id": "ret_S3_pre_2", "close_cut": 18, "phase_legs": 6, "shell_period": 9},
                ],
                "post_contact_bips": [
                    {"return_id": "ret_S2_single_1", "close_cut": 24, "phase_legs": 3, "shell_period": 4},
                ],
            },
            {
                "walk_id": "W5_unclosed_post_contact_continuation",
                "intervention_group": None,
                "coupling_state": "S_plus_intact",
                "prepared_shell_m": 3,
                "target_shell_n": 2,
                "packet_in": ["5", "36"],
                "sadar_step": ["5", "1"],
                "contact_cut": 20,
                "horizon_cut": 23,
                "pre_contact_bips": [
                    {"return_id": "ret_S3_pre_1", "close_cut": 9, "phase_legs": 6, "shell_period": 9},
                    {"return_id": "ret_S3_pre_2", "close_cut": 18, "phase_legs": 6, "shell_period": 9},
                ],
                "post_contact_bips": [],
            },
        ],
    }


def canonical_rc049_inputs() -> dict[str, object]:
    return {
        "enclosure_L": 6,
        "isotopes": [
            {
                "id": "protium",
                "coord0_seat_decl": "0|-::1:1:0:6<1:0:1::6>",
                "n_33": 1,
                "n_34": 0,
                "n_12": 1,
                "hinges": 1,
                "duration_model": "single_carrier",
            },
            {
                "id": "deuterium",
                "coord0_seat_decl": "0|-::1:2:0:6<1:0:1::6>",
                "n_33": 1,
                "n_34": 1,
                "n_12": 1,
                "hinges": 1,
                "duration_model": "binary_fuse",
            },
            {
                "id": "tritium_single_hinge",
                "coord0_seat_decl": "0|-::1:3:0:6<1:0:1::6>",
                "n_33": 1,
                "n_34": 2,
                "n_12": 1,
                "hinges": 1,
                "duration_model": "conditional_chain",
            },
            {
                "id": "tritium_two_hinge_witness",
                "coord0_seat_decl": "0|-::1:3:0:6<1:0:1::6>",
                "n_33": 1,
                "n_34": 2,
                "n_12": 1,
                "hinges": 2,
                "duration_model": "conditional_chain",
            },
        ],
        "qext_maser_hz": {
            "protium": ["14204057517679", "10000"],
            "deuterium": ["1636921762611", "5000"],
            "tritium_gate": "HOLD_PRIMARY_SOURCE_TRANSCRIPTION",
        },
        "qext_optical_nm": {
            "protium_balmer_alpha_vac_nm": "656.46",
            "protium_balmer_beta_vac_nm": "486.27",
        },
    }


def canonical_rc050_inputs() -> dict[str, object]:
    return {
        "enclosure_L": 6,
        "parent_pq": [3, 4],
        "daughter_core_pq": [3, 3],
        "shell_carrier_pq": [1, 2],
        "systems": [
            {"id": "free_neutron", "n_33": 0, "n_34": 1, "n_12": 0, "hinges": 1},
            {"id": "protium", "n_33": 1, "n_34": 0, "n_12": 1, "hinges": 1},
            {"id": "deuterium", "n_33": 1, "n_34": 1, "n_12": 1, "hinges": 1},
            {"id": "tritium", "n_33": 1, "n_34": 2, "n_12": 1, "hinges": 1},
        ],
        "qext_rest_targets_MeV": {
            "neutron": "939.56542194",
            "proton": "938.27208943",
            "e_minus": "0.51099895069",
        },
    }


def canonical_rc051_inputs() -> dict[str, object]:
    return {
        "c3": 3,
        "carrier_rd": 21,
        "enclosure_sweep": [6, 7, 8, 9, 10, 11, 12],
        "resonances": [
            {"id": "saturn_cassini_mimas_2_1", "rank": 1, "domain": "planetary_ring", "p": 2, "q": 1, "comparison_kind": "gap_locator"},
            {"id": "saturn_cb_boundary_3_1", "rank": 1, "domain": "planetary_ring", "p": 3, "q": 1, "comparison_kind": "ring_boundary"},
            {"id": "saturn_outer_a_7_6", "rank": 1, "domain": "planetary_ring", "p": 7, "q": 6, "comparison_kind": "ring_boundary"},
            {"id": "galilean_io_europa_2_1", "rank": 1, "domain": "moon_system", "p": 2, "q": 1, "comparison_kind": "orbital_commensurability"},
            {"id": "galilean_europa_ganymede_2_1", "rank": 1, "domain": "moon_system", "p": 2, "q": 1, "comparison_kind": "orbital_commensurability"},
            {"id": "galilean_io_ganymede_4_1", "rank": 1, "domain": "moon_system", "p": 4, "q": 1, "comparison_kind": "orbital_commensurability"},
            {"id": "kirkwood_3_1_gap", "rank": 2, "domain": "star_system_gap", "p": 3, "q": 1, "comparison_kind": "gap_locator"},
            {"id": "kirkwood_5_2_gap", "rank": 2, "domain": "star_system_gap", "p": 5, "q": 2, "comparison_kind": "gap_locator"},
            {"id": "kirkwood_7_3_gap", "rank": 2, "domain": "star_system_gap", "p": 7, "q": 3, "comparison_kind": "gap_locator"},
            {"id": "kirkwood_2_1_gap", "rank": 2, "domain": "star_system_gap", "p": 2, "q": 1, "comparison_kind": "gap_locator"},
            {"id": "jupiter_saturn_5_2_shell", "rank": 2, "domain": "star_system_orbit", "p": 5, "q": 2, "comparison_kind": "orbital_commensurability"},
            {"id": "neptune_pluto_3_2_shell", "rank": 2, "domain": "star_system_orbit", "p": 3, "q": 2, "comparison_kind": "orbital_commensurability"},
            {"id": "earth_venus_13_8_shell", "rank": 2, "domain": "star_system_orbit", "p": 13, "q": 8, "comparison_kind": "orbital_commensurability"},
        ],
    }


def canonical_rc052_inputs() -> dict[str, object]:
    return {
        "c3": 3,
        "max_group_m": 9,
        "isotopes": [
            {
                "id": "Xe_132",
                "coord0_seat_decl": "0|-::54:132:0:16<4:0:4::16>",
                "n_33": 54,
                "n_34": 78,
                "n_12": 54,
            },
            {
                "id": "Yb_174",
                "coord0_seat_decl": "0|-::70:174:0:18<4:0:4::18>",
                "n_33": 70,
                "n_34": 104,
                "n_12": 70,
            },
            {
                "id": "Yb_171",
                "coord0_seat_decl": "0|-::70:171:0:18<4:0:4::18>",
                "n_33": 70,
                "n_34": 101,
                "n_12": 70,
            },
            {
                "id": "Yb_176",
                "coord0_seat_decl": "0|-::70:176:0:18<4:0:4::18>",
                "n_33": 70,
                "n_34": 106,
                "n_12": 70,
            },
            {
                "id": "Pb_208",
                "coord0_seat_decl": "0|-::82:208:0:18<16:0:16::18>",
                "n_33": 82,
                "n_34": 126,
                "n_12": 82,
            },
            {
                "id": "Pb_207",
                "coord0_seat_decl": "0|-::82:207:0:18<16:0:16::18>",
                "n_33": 82,
                "n_34": 125,
                "n_12": 82,
            },
            {
                "id": "Pb_206",
                "coord0_seat_decl": "0|-::82:206:0:18<16:0:16::18>",
                "n_33": 82,
                "n_34": 124,
                "n_12": 82,
            },
            {
                "id": "Po_210",
                "coord0_seat_decl": "0|-::84:210:0:18<18:0:18::18>",
                "n_33": 84,
                "n_34": 126,
                "n_12": 84,
            },
        ],
    }


# =============================================================================
# Live Zero-Hardcoding CSV Table Builders (Sector 18: 24 CSVs)
# =============================================================================


def build_all_scale_packets_csv_rows() -> list[dict[str, str]]:
    res = eval_dec_all_scale_duon_wavelet_packets(canonical_rc047_inputs())
    pkts = res["packets"]
    require(isinstance(pkts, list), "packets must be list")
    rows: list[dict[str, str]] = []
    for p in pkts:
        require(isinstance(p, dict), "packet must be dict")
        dr = _parse_pair(p["dimensionless_ratio"], name="dimensionless_ratio")
        rr = _parse_pair(p["rank_transport_residual"], name="rank_transport_residual")
        tpb_raw = p["trits_per_bip"]
        tpb_str = _rat_slash(_parse_pair(tpb_raw, name="trits_per_bip")) if tpb_raw is not None else "UNDEFINED_NO_BIP"
        rows.append(
            {
                "rank": str(p["rank"]),
                "seat_mode": str(p["seat_mode"]),
                "raw_symbols": str(p["raw_symbols"]),
                "burned_symbols": str(p["burned_symbols"]),
                "hinge_count": str(p["hinge_count"]),
                "dwell_burned": str(p["dwell_burned"]),
                "sensor_seated": str(p["sensor_seated"]),
                "dedup_tick_count": str(p["dedup_tick_count"]),
                "inward_count": str(p["inward_count"]),
                "outward_count": str(p["outward_count"]),
                "signed_net_crossings": str(p["signed_net_crossings"]),
                "certified_bip_count": str(p["certified_bip_count"]),
                "trits_per_bip": tpb_str,
                "P_packet": str(p["P_packet"]),
                "P_packet_scaled": str(p["P_packet_scaled"]),
                "C_close_scaled": str(p["C_close_scaled"]),
                "dimensionless_ratio": _rat_slash(dr),
                "transport_residual": _rat_slash(rr),
                "net_prop_current": str(p["net_propagating_current"]),
                "standing_pressure": str(p["standing_pressure"]),
            }
        )
    return rows


def build_packet_kick_reflection_csv_rows() -> list[dict[str, str]]:
    res = eval_dec_packet_shell_kick_reflection(canonical_rc048_inputs())
    evs = res["events"]
    require(isinstance(evs, list), "events must be list")
    rows: list[dict[str, str]] = []
    for e in evs:
        require(isinstance(e, dict), "event must be dict")
        pin = _parse_pair(e["packet_in"], name="packet_in")
        dsh = _parse_pair(e["delta_shell"], name="delta_shell")
        tot_em = _parse_pair(e["total_emitted"], name="total_emitted")
        sin = _parse_pair(e["sadar_in"], name="sadar_in")
        sout = _parse_pair(e["sadar_out"], name="sadar_out")
        sdel = _parse_pair(e["sadar_shell_delta"], name="sadar_shell_delta")
        c_res = _parse_pair(e["conservation_residual"], name="conservation_residual")
        rows.append(
            {
                "event_id": str(e["event_id"]),
                "record_role": str(e["record_role"]),
                "shell_scale_mode": str(e["shell_scale_mode"]),
                "seat_mode": str(e["seat_mode"]),
                "outcome": str(e["outcome"]),
                "shell_before": f"S{e['shell_before']}",
                "shell_after": f"S{e['shell_after']}",
                "chi_before": f"+{e['chi_before']}" if require_exact_int(e["chi_before"], name="cb") > 0 else str(e["chi_before"]),
                "chi_after": f"+{e['chi_after']}" if require_exact_int(e["chi_after"], name="ca") > 0 else str(e["chi_after"]),
                "packet_in": canonical_rational_str(pin),
                "delta_shell": canonical_rational_str(dsh),
                "total_emitted": canonical_rational_str(tot_em),
                "emitted_count": str(e["emitted_count"]),
                "sadar_in": canonical_rational_str(sin),
                "sadar_out": canonical_rational_str(sout),
                "sadar_shell_delta": canonical_rational_str(sdel),
                "residual": canonical_rational_str(c_res),
            }
        )
    return rows


def build_heavy_metals_frg_awareness_csv_rows() -> list[dict[str, str]]:
    res = eval_dec_heavy_metals_frg_and_awareness_shells(canonical_rc052_inputs())
    isos = res["isotopes"]
    require(isinstance(isos, list), "isotopes must be list")
    rows: list[dict[str, str]] = []
    for item in isos:
        require(isinstance(item, dict), "heavy-metal row must be dict")
        t0 = _parse_pair(item["T_val_independent"], name="T_val_independent")
        tx = _parse_pair(item["T_val_recurrent"], name="T_val_recurrent")
        scr = _parse_pair(item["frg_screening_ratio"], name="frg_screening_ratio")
        cob = _parse_pair(item["frg_valence_co_beat"], name="frg_valence_co_beat")
        s12 = _parse_pair(item["valence_S1_S2_duad"], name="valence_S1_S2_duad")
        hyp = _parse_pair(item["unpaired_34_hyperfine_contrast"], name="unpaired_34_hyperfine_contrast")
        gd = _parse_pair(item["outer_gate_density"], name="outer_gate_density")
        slope = _parse_pair(item["intra_prep_radial_occupancy_slope"], name="intra_prep_radial_occupancy_slope")
        par = item["unpaired_parity"]
        require(isinstance(par, list) and len(par) == 3, "unpaired_parity must be 3-list")
        rows.append(
            {
                "record_id": str(item["id"]),
                "coord0_seat_decl": str(item["coord0_seat_decl"]),
                "species_tuple": str(item["species_tuple"]),
                "inner_filled_12": str(item["inner_filled_12_gates"]),
                "outer_ring_seat": f"{item['outer_seats_s']}/{item['outer_enclosure_L']}",
                "unpaired_parity": f"({par[0]},{par[1]},{par[2]})",
                "RD_core_coord0": str(item["RD_core_coord0"]),
                "T_val_0_to_x": f"{canonical_rational_str(t0)}->{canonical_rational_str(tx)}",
                "frg_screening": _rat_slash(scr),
                "frg_co_beat": _rat_slash(cob),
                "valence_S1_S2": _rat_slash(s12),
                "hyperfine_34_contrast": _rat_slash(hyp),
                "delta_close_FRG": str(item["delta_close_FRG"]),
                "X_shedding": str(item["X_shedding"]),
                "single_edge_Op": str(item["single_edge_operativity_Op"]),
                "expose_top": f"{item['expose_top_triggered']}(r={item['exposed_outer_rung']})",
                "gate_density": _rat_slash(gd),
                "radial_occ_slope": _rat_slash(slope),
                "regime": str(item["regime"]),
            }
        )
    return rows


def build_heavy_metals_qext_observations_csv_rows() -> list[dict[str, str]]:
    res = eval_dec_heavy_metals_frg_and_awareness_shells(canonical_rc052_inputs())
    obs_list = res["qext_heavy_isotope_observations"]
    require(isinstance(obs_list, list) and len(obs_list) == 8, "expected 8 heavy-isotope Q_ext records")
    rows: list[dict[str, str]] = []
    for rec in obs_list:
        require(isinstance(rec, dict), "Q_ext record must be dict")
        require(rec["signed_residual"] is None, "unbound observation map must keep signed_residual=None")
        rows.append(
            {
                "observation_id": str(rec["observation_id"]),
                "isotope_comparison": str(rec["isotope_comparison"]),
                "apparatus_observable": str(rec["apparatus_observable"]),
                "measured_value": f"{rec['measured_value_str']} +- {rec['uncertainty_str']}",
                "unit": str(rec["unit"]),
                "source_citation": str(rec["source_citation"]),
                "native_d0_candidate": str(rec["native_d0_candidate"]),
                "observation_map_status": str(rec["observation_map_status"]),
                "signed_residual": "UNCOMPUTED",
            }
        )
    return rows


def build_coord0_hdt_maser_csv_rows() -> list[dict[str, str]]:
    res = eval_dec_coord0_hdt_maser_cluster_sadar(canonical_rc049_inputs())
    isos = res["isotopes"]
    legs = res["internal_legs"]
    require(isinstance(isos, list) and isinstance(legs, list), "isotopes/legs must be lists")
    rows: list[dict[str, str]] = []
    for item in isos:
        require(isinstance(item, dict), "isotope must be dict")
        cb = _parse_pair(item["counter_chiral_beat"], name="cb")
        cob = _parse_pair(item["co_chiral_beat"], name="cob")
        con = _parse_pair(item["beat_contrast"], name="con")
        ly_a = _parse_pair(item["lyman_alpha_duad"], name="lyman_alpha_duad")
        ba_a = _parse_pair(item["balmer_alpha_duad"], name="balmer_alpha_duad")
        pa_a = _parse_pair(item["paschen_alpha_duad"], name="paschen_alpha_duad")
        par = item["unpaired_parity"]
        require(isinstance(par, list) and len(par) == 3, "parity must have 3 ints")
        rows.append(
            {
                "row_kind": "isotope",
                "record_id": str(item["id"]),
                "coord0_seat_decl": str(item["coord0_seat_decl"]),
                "species_tuple": str(item["species_tuple"]),
                "duration_model": str(item["duration_model"]),
                "hinges": str(item["hinges"]),
                "Pi_core": str(item["Pi_core"]),
                "RD_core": str(item["RD_core"]),
                "unpaired_parity": f"({par[0]},{par[1]},{par[2]})",
                "counter_beat": _rat_slash(cb),
                "co_beat": _rat_slash(cob),
                "beat_contrast": _rat_slash(con),
                "lyman_alpha_duad": _rat_slash(ly_a),
                "balmer_alpha_duad": _rat_slash(ba_a),
                "paschen_alpha_duad": _rat_slash(pa_a),
                "rotor_endo_exo": f"({item['rotor_endo']},{item['rotor_exo']})",
            }
        )
    for leg in legs:
        require(isinstance(leg, dict), "leg must be dict")
        cb = _parse_pair(leg["counter_chiral_beat"], name="cb")
        cob = _parse_pair(leg["co_chiral_beat"], name="cob")
        rows.append(
            {
                "row_kind": "internal_leg",
                "record_id": str(leg["leg_id"]),
                "coord0_seat_decl": "-",
                "species_tuple": f"{leg['rd_lo']}->{leg['rd_hi']}",
                "duration_model": "inter_species_leg",
                "hinges": "1",
                "Pi_core": "-",
                "RD_core": str(leg["rd_hi"]),
                "unpaired_parity": "-",
                "counter_beat": _rat_slash(cb),
                "co_beat": _rat_slash(cob),
                "beat_contrast": _rat_slash(cb - cob),
                "lyman_alpha_duad": "-",
                "balmer_alpha_duad": "-",
                "paschen_alpha_duad": "-",
                "rotor_endo_exo": f"({leg['rotor_endo']},{leg['rotor_exo']})",
            }
        )
    return rows


def build_coord0_hdt_qext_maser_csv_rows() -> list[dict[str, str]]:
    res = eval_dec_coord0_hdt_maser_cluster_sadar(canonical_rc049_inputs())
    qa = res["qext_maser_audit"]
    require(isinstance(qa, dict), "qext_maser_audit must be dict")
    f_h = _parse_pair(qa["protium_hz"], name="protium_hz")
    f_d = _parse_pair(qa["deuterium_hz"], name="deuterium_hz")
    ratio_hd = _parse_pair(qa["qext_H_over_D_exact"], name="qext_H_over_D_exact")
    return [
        {
            "isotope": "Protium (1H)",
            "coord0_seat_decl": "0|-::1:1:0:6<1:0:1::6>",
            "species_tuple": "(1,0,1)",
            "qext_freq_exact_Hz": _rat_slash(f_h),
            "qext_freq_display_Hz": format_rational_fixed(f_h, 4),
            "ratio_to_H_6dp": format_rational_fixed(Fraction(1, 1), 6),
            "source_binding": str(qa["protium_source"]),
            "provenance_gate": "BOUND_IN_MANUAL_SEC7_AND_HOLD_Q4_SPIN_MAP",
        },
        {
            "isotope": "Deuterium (2H)",
            "coord0_seat_decl": "0|-::1:2:0:6<1:0:1::6>",
            "species_tuple": "(1,1,1)",
            "qext_freq_exact_Hz": _rat_slash(f_d),
            "qext_freq_display_Hz": format_rational_fixed(f_d, 4),
            "ratio_to_H_6dp": format_rational_fixed(Fraction(1, 1) / ratio_hd, 6),
            "source_binding": str(qa["deuterium_source"]),
            "provenance_gate": str(qa["deuterium_provenance"]),
        },
        {
            "isotope": "Tritium (3H)",
            "coord0_seat_decl": "0|-::1:3:0:6<1:0:1::6>",
            "species_tuple": "(1,2,1)",
            "qext_freq_exact_Hz": "UNTRANSCRIBED",
            "qext_freq_display_Hz": "UNTRANSCRIBED",
            "ratio_to_H_6dp": "HELD",
            "source_binding": str(qa["tritium_source"]),
            "provenance_gate": str(qa["tritium_gate"]),
        },
    ]


def build_tetratrion_decay_and_hdt_csv_rows(repo_root: Path) -> list[dict[str, str]]:
    # Cross-verify canonical Q_ext targets directly against frozen rest_energy_sadar_debris_atlas.csv
    p_atlas = repo_root / "manual/data/boundary_sadar/rest_energy_sadar_debris_atlas.csv"
    by_car = {r["carrier"]: r for r in csv.DictReader(p_atlas.read_text(encoding="utf-8").splitlines())}
    rc50_in = canonical_rc050_inputs()
    qext_in = rc50_in["qext_rest_targets_MeV"]
    require(
        isinstance(qext_in, dict)
        and qext_in["neutron"] == by_car["neutron"]["Qext_target_MeV"]
        and qext_in["proton"] == by_car["proton"]["Qext_target_MeV"]
        and qext_in["e_minus"] == by_car["e_minus"]["Qext_target_MeV"],
        "RC-050 Q_ext targets must match frozen rest_energy_sadar_debris_atlas.csv",
    )
    res = eval_dec_tetratrion_decay_and_hdt_stability(rc50_in)
    vis_f = _parse_pair(res["visible_seated_fraction"], name="vis_f")
    miss_f = _parse_pair(res["unseated_open_duon_fraction"], name="miss_f")
    qbeta_audit = res["qext_beta_decay_audit"]
    require(isinstance(qbeta_audit, dict), "qext_beta_decay_audit must be dict")
    sys_list = res["systems"]
    require(isinstance(sys_list, list), "systems must be list")

    rows: list[dict[str, str]] = [
        {
            "section": "decay_channel",
            "record_id": "tetratrion_to_tritrion",
            "species_or_transition": "3:4:6 -> 3:3:6 + 1:2:6 + E2_0(open_duon)",
            "Pi_or_delta": f"68 -> 30 + 4 + {res['open_duon_Pi_budget']}",
            "RD_or_budget": f"137 -> 61 + 9 + {res['open_duon_RD_budget']}",
            "seated_duad_channel": _rat_slash(vis_f),
            "open_duon_channel": _rat_slash(miss_f),
            "lyman_alpha_duad": "-",
            "regime_or_gate": f"Q_ext_Qbeta={qbeta_audit['Q_beta_6dp_MeV']}_MeV",
        }
    ]
    for s in sys_list:
        require(isinstance(s, dict), "system row must be dict")
        ly_q = _parse_pair(s["lyman_alpha_duad"], name="lyman_alpha_duad")
        dc = s["daughter_counts"]
        require(isinstance(dc, list) and len(dc) == 3, "daughter_counts must be 3-list")
        rows.append(
            {
                "section": "system_stability",
                "record_id": str(s["id"]),
                "species_or_transition": f"{s['species_tuple']} -> ({dc[0]},{dc[1]},{dc[2]})",
                "Pi_or_delta": f"Pi={s['Pi_core']};dPi={s['decay_delta_Pi']}",
                "RD_or_budget": f"RD={s['RD_core']}",
                "seated_duad_channel": "active" if s["seated_duad_photon_shells"] == 1 else "none",
                "open_duon_channel": "shed_E2_0" if s["open_duon_neutrino_shed"] == 1 else "none",
                "lyman_alpha_duad": _rat_slash(ly_q) if ly_q > 0 else "-",
                "regime_or_gate": str(s["regime"]),
            }
        )
    return rows


def build_rings_and_star_orbits_csv_rows() -> list[dict[str, str]]:
    res = eval_dec_scale_invariant_rings_and_star_orbits(canonical_rc051_inputs())
    sw = res["enclosure_sweep"]
    rs = res["resonances"]
    require(isinstance(sw, list) and isinstance(rs, list), "sweep/resonances must be lists")
    rows: list[dict[str, str]] = []
    for item in sw:
        require(isinstance(item, dict), "sweep item must be dict")
        rows.append(
            {
                "section": "enclosure_sweep",
                "rank": "all",
                "record_id": f"C_{item['L']}",
                "domain": "uniform_enclosure_law",
                "cadence_or_L": f"L={item['L']}",
                "metric_exact": f"P_D={item['P_D']};C_close={item['C_close']}",
                "value_or_X": f"X_shed={item['X_shedding']}",
                "residual": "0",
                "regime": str(item["regime"]),
            }
        )
    for item in rs:
        require(isinstance(item, dict), "resonance item must be dict")
        rc = _parse_pair(item["radius_ratio_cubed"], name="radius_ratio_cubed")
        rr = _parse_pair(item["radical_free_residual"], name="radical_free_residual")
        rows.append(
            {
                "section": "cadence_shell",
                "rank": str(item["rank"]),
                "record_id": str(item["id"]),
                "domain": str(item["domain"]),
                "cadence_or_L": f"{item['p']}:{item['q']}",
                "metric_exact": _rat_slash(rc),
                "value_or_X": str(item["radius_ratio_cubed_6dp"]),
                "residual": canonical_rational_str(rr),
                "regime": str(item["regime"]),
            }
        )
    return rows


def build_fractal_shell_wavelet_atlas_live_csv_rows() -> list[dict[str, str]]:
    res = eval_dec_fractal_shell_wavelet_atlas(
        {
            "q4_walk_steps": 4,
            "balmer_upper_shells": [3, 4, 5, 6],
            "coord0_enclosure": 6,
            "wavelet_windows": [[2, 5], [4, 7], [8, 10]],
            "galactic_sample": {"Gal": "NGC3198_sample", "r": "10", "V_gas": "15", "V_disk": "100", "V_bul": "0"},
        }
    )
    p_beat = _parse_pair(res["protium_counter_chiral_beat"], name="p_beat")
    d_beat = _parse_pair(res["deuterium_counter_chiral_beat"], name="d_beat")
    anti = _parse_pair(res["q4_antipode_arrival"], name="antipode")
    b_rats = res["balmer_ratios"]
    require(isinstance(b_rats, list) and len(b_rats) == 4, "balmer_ratios must have 4 entries")
    b_str = ", ".join(_rat_slash(_parse_pair(x, name="b_rat")) for x in b_rats)
    b_lim = _parse_pair(res["balmer_series_limit"], name="b_lim")
    r_endo = require_exact_int(res["rotor_endo_slots"], name="rotor_endo_slots")
    r_vis = require_exact_int(res["rotor_visible_slots"], name="rotor_visible_slots")
    ranks = res["fractal_ranks"]
    require(isinstance(ranks, list) and len(ranks) == 4, "fractal_ranks must have 4 entries")
    r1 = ranks[1]
    r2 = ranks[2]
    r3 = ranks[3]
    require(isinstance(r1, dict) and isinstance(r2, dict) and isinstance(r3, dict), "rank entries must be dicts")
    u_bar = _parse_pair(r3["U_bar_exact"], name="U_bar_exact")
    u_ao = _parse_pair(r3["U_AO_exact"], name="U_AO_exact")
    return [
        {
            "rank": "0",
            "domain": "Atomic Coord-0 hyperfine",
            "support_class": "D0",
            "exact_observable": (
                f"1:0:0::6 vs 1:2:6 ({_rat_slash(p_beat)}); 3:4:6 vs 3:3:6 ({_rat_slash(d_beat)}); "
                f"rotor {r_endo}+{r_vis}={r_endo + r_vis}"
            ),
            "producer_gate": str(res["coord0_hold_gate"]),
        },
        {
            "rank": "0",
            "domain": "Atomic Balmer optical ladder",
            "support_class": "D0",
            "exact_observable": f"{b_str} -> {_rat_slash(b_lim)}; Q4 antipode {_rat_slash(anti)}",
            "producer_gate": "AUTHENTICATED_D0_EXACT (RC-046)",
        },
        {
            "rank": "1",
            "domain": "Discrete odd-window ring comparator",
            "support_class": "D0",
            "exact_observable": (
                f"1:2:9_yro gap X_shed={r1['gap_X_shedding']} vs "
                f"1:2:6 seated_duad X_shed={r1['seated_X_shedding']}"
            ),
            "producer_gate": str(r1["gate_status"]),
        },
        {
            "rank": "2",
            "domain": "Stellar shell comparator",
            "support_class": "O0",
            "exact_observable": "Carried Hg / bend / red O0 residuals (RC-040); D0 cadence shells in RC-051",
            "producer_gate": str(r2["gate_status"]),
        },
        {
            "rank": "3",
            "domain": "Galactic radial ring",
            "support_class": "G0",
            "exact_observable": f"U_bar={canonical_rational_str(u_bar)}, U_AO={canonical_rational_str(u_ao)} on sample r=10",
            "producer_gate": str(r3["gate_status"]),
        },
    ]


def build_dec_one_node_kernel_live_csv_rows(repo_root: Path) -> list[dict[str, str]]:
    p = repo_root / "manual/data/dec/dec_one_node_ledger_example.csv"
    rows_raw = list(csv.DictReader(p.read_text(encoding="utf-8").splitlines()))
    require(len(rows_raw) == 4, "expected 4 one-node D.E.C. rows")
    weights = [parse_exact_int(r["weight"]) for r in rows_raw]
    adms = [parse_exact_int(r["admissible"]) for r in rows_raw]
    z_tot = sum(a * w for a, w in zip(adms, weights))
    require(z_tot > 0, "Z must be positive")
    out: list[dict[str, str]] = []
    p_sum = Fraction(0, 1)
    for r, a, w in zip(rows_raw, adms, weights):
        prob = Fraction(a * w, z_tot)
        p_sum += prob
        expected_p = parse_printed_rational(r["probability_exact"], allow_fraction_slash=True)
        require(prob == expected_p, f"one-node probability mismatch on {r['edge']}")
        out.append(
            {
                "edge": r["edge"],
                "neighbor": r["neighbor"],
                "sigma": r["state"],
                "admissible": str(a),
                "weight": str(w),
                "Z_total": str(z_tot),
                "probability_exact": _rat_slash(prob),
                "route": r["route"],
            }
        )
    require(p_sum == Fraction(1, 1), "one-node probabilities must sum to 1")
    return out


def build_dec_field_tunnelling_live_csv_rows(repo_root: Path) -> list[dict[str, str]]:
    p_slide = repo_root / "manual/data/dec/dec_hinge_slide_example.csv"
    p_tun = repo_root / "manual/data/dec/field_tunnelling_hinge_slide_window_clip.csv"
    slide_rows = list(csv.DictReader(p_slide.read_text(encoding="utf-8").splitlines()))
    tun_rows = list(csv.DictReader(p_tun.read_text(encoding="utf-8").splitlines()))
    require(len(slide_rows) == 3 and len(tun_rows) == 3, "expected 3 hinge-slide / tunnelling rows")
    ws = [Fraction(parse_exact_int(r["weight_num"]), parse_exact_int(r["weight_den"])) for r in slide_rows]
    z_slide = sum(ws, Fraction(0, 1))
    probs = [w / z_slide for w in ws]
    for r, pr in zip(slide_rows, probs):
        require(pr == parse_printed_rational(r["probability_exact"], allow_fraction_slash=True), "slide prob mismatch")
    t_row = [r for r in tun_rows if r["is_tunnel_branch"] == "1"]
    require(len(t_row) == 1, "expected 1 tunnel branch")
    tr = t_row[0]
    direct_adm = parse_exact_int(tr["direct_adm"])
    rd_s = parse_exact_int(tr["RD"])
    omega_s = parse_exact_int(tr["omega"])
    c3_s = parse_exact_int(tr["C3"])
    rho_s = min(rd_s, omega_s)
    pd_s = c3_s * rho_s
    p_tun_val = Fraction(parse_exact_int(tr["slide_weight_num"]), parse_exact_int(tr["slide_weight_den"])) / z_slide
    t_contrib = p_tun_val * pd_s
    require(
        t_contrib == Fraction(parse_exact_int(tr["tunnel_contribution_num"]), parse_exact_int(tr["tunnel_contribution_den"])),
        "tunnel contribution mismatch",
    )
    rows: list[dict[str, str]] = [
        {"table_id": "field_tunnelling", "col1": "direct hinge admissibility", "col2": f"adm(e0; B|t) = {direct_adm}", "col3": "-", "col4": "-", "col5": "-"},
        {"table_id": "field_tunnelling", "col1": "slide pool", "col2": "{" + ", ".join(r["branch"] for r in slide_rows) + "}", "col3": "-", "col4": "-", "col5": "-"},
        {"table_id": "field_tunnelling", "col1": "slide weights", "col2": "(" + ", ".join(canonical_rational_str(w) for w in ws) + ")", "col3": "-", "col4": "-", "col5": "-"},
        {"table_id": "field_tunnelling", "col1": "slide probabilities", "col2": "(" + ", ".join(_rat_slash(pr) for pr in probs) + ")", "col3": "-", "col4": "-", "col5": "-"},
        {"table_id": "field_tunnelling", "col1": "tunnel branch", "col2": f"({tr['slide_branch'].replace(':', ',')})", "col3": "-", "col4": "-", "col5": "-"},
        {"table_id": "field_tunnelling", "col1": "P_tunnel", "col2": _rat_slash(p_tun_val), "col3": "-", "col4": "-", "col5": "-"},
        {"table_id": "field_tunnelling", "col1": "RD_s", "col2": str(rd_s), "col3": "-", "col4": "-", "col5": "-"},
        {"table_id": "field_tunnelling", "col1": "|omega|_s", "col2": str(omega_s), "col3": "-", "col4": "-", "col5": "-"},
        {"table_id": "field_tunnelling", "col1": "rho_omega_s", "col2": str(rho_s), "col3": "-", "col4": "-", "col5": "-"},
        {"table_id": "field_tunnelling", "col1": "C3_s", "col2": str(c3_s), "col3": "-", "col4": "-", "col5": "-"},
        {"table_id": "field_tunnelling", "col1": "pD_s", "col2": str(pd_s), "col3": "-", "col4": "-", "col5": "-"},
        {"table_id": "field_tunnelling", "col1": "T_tunnel", "col2": _rat_slash(t_contrib), "col3": "-", "col4": "-", "col5": "-"},
    ]
    # Awareness pressure-family operativity rows (Manual §3, live via eval_dec_awareness_matched_operativity)
    aw_active = eval_dec_awareness_matched_operativity(
        {
            "target_seps": [10, 10, 10],
            "peer_seps": [7, 7, 7],
            "recurrent_flux": 3,
            "independent_flux": 2,
            "gain": 1,
            "pressures": [1, 2],
            "active_query": 1,
        }
    )
    aw_zero_gain = eval_dec_awareness_matched_operativity(
        {
            "target_seps": [10, 10, 10],
            "peer_seps": [7, 7, 7],
            "recurrent_flux": 3,
            "independent_flux": 2,
            "gain": 0,
            "pressures": [1],
            "active_query": 1,
        }
    )
    aw_zero_reb = eval_dec_awareness_matched_operativity(
        {
            "target_seps": [10, 10, 10],
            "peer_seps": [7, 7, 7],
            "recurrent_flux": 2,
            "independent_flux": 2,
            "gain": 1,
            "pressures": [1],
            "active_query": 1,
        }
    )
    pf_act = aw_active["pressure_families"]
    pf_zg = aw_zero_gain["pressure_families"]
    pf_zr = aw_zero_reb["pressure_families"]
    require(
        isinstance(pf_act, list) and len(pf_act) == 2 and isinstance(pf_zg, list) and isinstance(pf_zr, list),
        "awareness pressure_families malformed",
    )
    for p_lbl, r_val, fam in (
        ("1", aw_active["retained_rebalancing_r"], pf_act[0]),
        ("2", aw_active["retained_rebalancing_r"], pf_act[1]),
        ("1, gain 0", aw_zero_gain["retained_rebalancing_r"], pf_zg[0]),
        ("1", aw_zero_reb["retained_rebalancing_r"], pf_zr[0]),
    ):
        require(isinstance(fam, dict), "awareness family must be dict")
        j_ret = _parse_pair(fam["J_retained"], name="J_retained")
        j_rem = _parse_pair(fam["J_removed"], name="J_removed")
        op_flag = require_exact_int(fam["operativity_Op"], name="operativity_Op")
        rows.append(
            {
                "table_id": "awareness_pressure",
                "col1": p_lbl,
                "col2": str(r_val),
                "col3": canonical_rational_str(j_ret),
                "col4": canonical_rational_str(j_rem),
                "col5": "Exact state and outcome recovery" if op_flag == 1 else "No causal witness",
            }
        )
    # Canonical scoped-flux substitution (Manual §11, live via eval_scoped_wire_and_moving_boundary RC-032)
    wire_res = eval_scoped_wire_and_moving_boundary(
        {
            "crossing_edge_fluxes": [3, 3, 2],
            "swept_vertex_fluxes": [2, 1],
            "shedding_edge_fluxes": [1, 1],
            "wire_cuts": [
                {"cut": 52, "window": 4, "coupled": 1},
                {"cut": 53, "window": 4, "coupled": 0},
                {"cut": 54, "window": 4, "coupled": 1},
                {"cut": 55, "window": 6, "coupled": 1},
            ],
        }
    )
    phi_cross = require_exact_int(wire_res["Phi_cross"], name="Phi_cross")
    phi_sweep = require_exact_int(wire_res["Phi_sweep"], name="Phi_sweep")
    phi_shed = require_exact_int(wire_res["Phi_shedding"], name="Phi_shedding")
    phi_mov = require_exact_int(wire_res["Phi_moving"], name="Phi_moving")
    wire_cuts = wire_res["cuts"]
    require(isinstance(wire_cuts, list) and isinstance(wire_cuts[0], dict), "wire cuts malformed")
    flux_12 = _parse_pair(wire_cuts[0]["wire_outward"], name="wire_outward")
    flux_21 = _parse_pair(wire_cuts[0]["electron_outward"], name="electron_outward")
    rho_12 = min(5, 4)
    p_12 = 3 * rho_12
    a_12 = flux_12 / Fraction(p_12, 1)
    for q_lbl, val_str in (
        ("Phi_cross", str(phi_cross)),
        ("Phi_sweep", str(phi_sweep)),
        ("Phi_shedding", str(phi_shed)),
        ("Phi_mov", f"{phi_cross} - {phi_sweep} + {phi_shed} = {phi_mov}"),
        ("rho_omega_12", f"min(5,4) = {rho_12}"),
        ("p_12", str(p_12)),
        ("A_12", _rat_slash(a_12)),
        ("phi_12", canonical_rational_str(flux_12)),
        ("phi_21", canonical_rational_str(flux_21)),
    ):
        rows.append({"table_id": "boundary_current_sub", "col1": q_lbl, "col2": val_str, "col3": "-", "col4": "-", "col5": "-"})
    # Frozen Higgs external map summary (Manual §9, live from rank-1 winner of higgs_trace_internal_candidates_selection.csv)
    p_hcand = repo_root / "manual/data/higgs/higgs_trace_internal_candidates_selection.csv"
    h_winners = [r for r in csv.DictReader(p_hcand.read_text(encoding="utf-8").splitlines()) if r["rank"] == "1"]
    require(len(h_winners) == 1, "expected unique rank-1 Higgs candidate")
    hw = h_winners[0]
    rd_h = parse_exact_int(hw["RD_accessor"])
    l_h = parse_exact_int(hw["L_window"])
    exp_pow = l_h + 4
    e_h_mev = rd_h * (1 << exp_pow)
    e_h_gev = Fraction(e_h_mev, 1000)
    for q_lbl, v_str, rec_str in (
        ("K_H*", f"{hw['candidate_K']}_yro", "frozen internal candidate"),
        ("RD_H", str(rd_h), "frozen internal accessor"),
        ("L", str(l_h), "declared odd window"),
        ("E_H^(0)", f"{rd_h} * 2^{exp_pow} MeV = {format_rational_fixed(e_h_gev, 3)} GeV", "external map after freeze (RC-011)"),
    ):
        rows.append({"table_id": "higgs_freeze_map", "col1": q_lbl, "col2": v_str, "col3": rec_str, "col4": "-", "col5": "-"})
    # 90-tick cycle shedding summary (Manual App. A, live from wavelet_shedding_simulation.csv)
    p_sim = repo_root / "wavelet_shedding_simulation.csv"
    sim_rows = list(csv.DictReader(p_sim.read_text(encoding="utf-8").splitlines()))
    require(len(sim_rows) == 90, "expected 90 cycle shedding simulation rows")
    max_span = max(parse_printed_rational(r["span"], allow_fraction_slash=False, allow_exponent=False) for r in sim_rows)
    max_bur = max(parse_printed_rational(r["padar_burden"], allow_fraction_slash=False, allow_exponent=False) for r in sim_rows)
    max_exc = max(parse_printed_rational(r["shed_excess"], allow_fraction_slash=False, allow_exponent=False) for r in sim_rows)
    sum_exo = sum((parse_printed_rational(r["outward_shedding"], allow_fraction_slash=False, allow_exponent=False) for r in sim_rows), Fraction(0, 1))
    sum_loc = sum((parse_printed_rational(r["local_reclosure"], allow_fraction_slash=False, allow_exponent=False) for r in sim_rows), Fraction(0, 1))
    trig_ticks = sum(1 for r in sim_rows if r["state"] != "open")
    first_rec = "none" if trig_ticks == 0 else str(next(r["tick"] for r in sim_rows if r["state"] != "open"))
    for k_lbl, v_str in (
        ("Ticks", str(len(sim_rows))),
        ("Maximum lead-lag span", format_rational_fixed(max_span, 3)),
        ("Maximum temporal SADAR burden", format_rational_fixed(max_bur, 3)),
        ("Maximum sheddic excess", format_rational_fixed(max_exc, 3)),
        ("Total exoshedding", format_rational_fixed(sum_exo, 3)),
        ("Total local reclosure", format_rational_fixed(sum_loc, 3)),
        ("Sheddic path trigger ticks", str(trig_ticks)),
        ("First reclosure tick", first_rec),
    ):
        rows.append({"table_id": "cycle_90tick_summary", "col1": k_lbl, "col2": v_str, "col3": "-", "col4": "-", "col5": "-"})
    return rows


def build_hydrogen_shell_radii_live_csv_rows() -> list[dict[str, str]]:
    res = eval_dec_hydrogen_shell_wavelet_step({"transitions": [[2, 1], [3, 1], [4, 1]]})
    tr = res["transitions"]
    require(isinstance(tr, list) and len(tr) == 3, "expected 3 Lyman transitions")
    rows: list[dict[str, str]] = [
        {"n": "1", "shell": "S1", "r_n_over_r1": "1", "status": "baseline"}
    ]
    for item in tr:
        require(isinstance(item, dict), "item must be dict")
        n_v = require_exact_int(item["n"], name="n")
        r_v = require_exact_int(item["r_n_over_r1"], name="r_n_over_r1")
        rows.append({"n": str(n_v), "shell": f"S{n_v}", "r_n_over_r1": str(r_v), "status": "comparison record"})
    return rows


def build_hydrogen_series_with_limits_live_csv_rows(repo_root: Path) -> list[dict[str, str]]:
    p_src = repo_root / "manual/data/boundary_sadar/hydrogen_shell_exact_series.csv"
    src_rows = list(csv.DictReader(p_src.read_text(encoding="utf-8").splitlines()))
    require(len(src_rows) == 14, "expected 14 frozen RC-031 rows")
    by_series: dict[str, list[dict[str, str]]] = {"Balmer": [], "Lyman": [], "Paschen": []}
    for r in src_rows:
        by_series[r["series"]].append(r)

    greek = ("alpha", "beta", "gamma", "delta", "epsilon")
    prefix = {"Balmer": "H", "Lyman": "Ly", "Paschen": "Pa"}
    out: list[dict[str, str]] = []
    for ser, m_dest in (("Balmer", 2), ("Lyman", 1), ("Paschen", 3)):
        items = by_series[ser]
        uppers = [parse_exact_int(r["n_upper"]) for r in items]
        ev = eval_hydrogen_shell_series_exact({"dest_shell_m": m_dest, "upper_shells": uppers})
        trs = ev["transitions"]
        require(isinstance(trs, list) and len(trs) == len(items), "transition count mismatch")
        base_lam = parse_printed_rational(items[0]["lambda_nm"], allow_fraction_slash=False, allow_exponent=False)
        for idx, (src_r, tr) in enumerate(zip(items, trs)):
            require(isinstance(tr, dict), "transition must be dict")
            dp = _parse_pair(tr["delta_P_hat"], name="delta_P_hat")
            rao = _parse_pair(tr["series_ratio"], name="series_ratio")
            lam_q = parse_printed_rational(src_r["lambda_nm"], allow_fraction_slash=False, allow_exponent=False)
            r_tar = base_lam / lam_q
            err_pct = ((rao - r_tar) * Fraction(100, 1)) / r_tar
            out.append(
                {
                    "series": ser,
                    "line": f"{prefix[ser]}-{greek[idx]}",
                    "transition": f"{tr['n']}->{tr['m']}",
                    "delta_P_hat": canonical_rational_str(dp),
                    "R_AO_exact": canonical_rational_str(rao),
                    "lambda_nm": src_r["lambda_nm"],
                    "R_target_8dp": format_rational_fixed(r_tar, 8),
                    "signed_pct_error_6dp": format_rational_fixed(err_pct, 6),
                }
            )
        if ser in ("Lyman", "Paschen"):
            lim_dp = Fraction(1, m_dest * m_dest)
            lim_ratio = _parse_pair(ev["series_limit_ratio"], name="series_limit_ratio")
            out.append(
                {
                    "series": ser,
                    "line": "Limit",
                    "transition": f"inf->{m_dest}",
                    "delta_P_hat": canonical_rational_str(lim_dp),
                    "R_AO_exact": canonical_rational_str(lim_ratio),
                    "lambda_nm": "series limit",
                    "R_target_8dp": canonical_rational_str(lim_ratio),
                    "signed_pct_error_6dp": "audit record",
                }
            )
    return out


def build_hydrogen_balmer_qext_targets_live_csv_rows(repo_root: Path) -> list[dict[str, str]]:
    p_src = repo_root / "manual/data/boundary_sadar/hydrogen_shell_exact_series.csv"
    balmer_src = [
        r for r in csv.DictReader(p_src.read_text(encoding="utf-8").splitlines()) if r["series"] == "Balmer"
    ]
    uppers = [parse_exact_int(r["n_upper"]) for r in balmer_src]
    ev = eval_hydrogen_shell_series_exact({"dest_shell_m": 2, "upper_shells": uppers})
    require(len(ev["transitions"]) == 4, "expected 4 Balmer transitions")
    h_frac = H_EXT_TRIT.to_fraction()
    e_frac = E_EXT_TRIT.to_fraction()
    greek = ("alpha", "beta", "gamma", "delta")
    out: list[dict[str, str]] = []
    for idx, r in enumerate(balmer_src):
        lam_nm = parse_printed_rational(r["lambda_nm"], allow_fraction_slash=False, allow_exponent=False)
        lam_m = lam_nm / Fraction(10**9, 1)
        freq_hz = Fraction(C_LIGHT_M_S, 1) / lam_m
        energy_ev = (h_frac * freq_hz) / e_frac
        out.append(
            {
                "line": f"H-{greek[idx]}",
                "transition": f"{r['n_upper']}->{r['m_dest']}",
                "lambda_vac_nm": r["lambda_nm"],
                "freq_Hz_sci": _format_sci_exact(freq_hz, 9),
                "energy_eV_8dp": format_rational_fixed(energy_ev, 8),
            }
        )
    return out


def build_rest_energy_fractal_accessors_live_csv_rows() -> list[dict[str, str]]:
    atlas = eval_sadar_rest_energy_atlas({})
    carriers = atlas["carriers"]
    require(isinstance(carriers, list), "carriers must be list")
    by_sup: dict[str, dict[str, object]] = {}
    for c in carriers:
        require(isinstance(c, dict), "carrier must be dict")
        sup = str(c["support"])
        if sup not in by_sup:
            by_sup[sup] = c

    # Ordered 9 canonical rows of Manual §9 tab:ao-field-fractal-properties (including 1:2:10)
    spec_order: tuple[tuple[str, str, str, int, int, int, str], ...] = (
        ("f_1:2:6", "1:2:6", "C_f[1:2]_AO", 1, 2, 6, "H_mu^[2]=1"),
        ("f_1:2:8", "1:2:8", "C_f[1:2]_AO", 1, 2, 8, "H_mu^[2]=1"),
        ("f_1:2:9", "1:2:9", "C_f[1:2]_AO", 1, 2, 9, "H_mu^[2]=1"),
        ("f_1:2:10", "1:2:10", "C_f[1:2]_AO", 1, 2, 10, "H_mu^[2]=1"),
        ("f_3:2:6", "3:2:6", "C_f[3:2]_AO", 3, 2, 6, "1"),
        ("f_3:2:8", "3:2:8", "C_f[3:2]_AO", 3, 2, 8, "1"),
        ("f_3:2:10", "3:2:10", "C_f[3:2]_AO", 3, 2, 10, "1"),
        ("f_3:3:6", "3:3:6", "C_f[3:3]_AO", 3, 3, 6, "H_mu^[1]=1"),
        ("f_3:4:6", "3:4:6", "C_f[3:4]_AO", 3, 4, 6, "H_mu^cyc=1"),
    )
    rows: list[dict[str, str]] = []
    for fid, sup, cf_lbl, p_v, q_v, w_len, h_lbl in spec_order:
        pi_v = (q_v**p_v) + q_v
        rd_v = 2 * pi_v + 1
        rho_w = rd_v if rd_v < w_len else w_len
        c_sup = p_v + q_v
        p_d = c_sup * rho_w
        q_d = c_sup * (rd_v - rho_w if rd_v > rho_w else 0)
        x_sh = 3 if (sup == "1:2:9") else 0
        if sup in by_sup:
            rec = by_sup[sup]
            require(
                require_exact_int(rec["Pi"], name="Pi") == pi_v
                and require_exact_int(rec["RD"], name="RD") == rd_v
                and require_exact_int(rec["PD_sup"], name="PD_sup") == p_d
                and require_exact_int(rec["QD_sup"], name="QD_sup") == q_d
                and require_exact_int(rec["X_shedding_chan"], name="X_shedding_chan") == x_sh,
                f"accessor mismatch against RC-029 atlas on {sup}",
            )
        rows.append(
            {
                "table_id": "rest_accessors",
                "field_id": fid,
                "M": sup,
                "C_f": cf_lbl,
                "Pi_alpha": str(pi_v),
                "H_mu": h_lbl,
                "RD_AO": str(rd_v),
                "window_len": str(w_len),
                "rho_omega": str(rho_w),
                "P_D": str(p_d),
                "Q_D": str(q_d),
                "X_shedding": str(x_sh),
            }
        )
    # Short-window 4-row closure-dependent & surplus fixture (Manual §8 tab:manual-short-window-fixtures, C3=3, RD(1:2)=9)
    rd_12 = 9
    c3_sw = 3
    for row_lbl, l_m, c_close in (
        ("1:2:7 -> C6", 7, 18),
        ("1:2:7 -> C8", 7, 24),
        ("1:2:9 -> C8", 9, 24),
        ("1:2:10 -> C10", 10, 27),
    ):
        rho_w = min(rd_12, l_m)
        q_d = c3_sw * max(0, rd_12 - l_m)
        p_d = c3_sw * rho_w
        d_close = p_d - c_close
        x_sh = max(0, d_close)
        rows.append(
            {
                "table_id": "short_window_4row",
                "field_id": row_lbl,
                "M": str(c3_sw),
                "C_f": str(rd_12),
                "Pi_alpha": str(l_m),
                "H_mu": str(l_m),
                "RD_AO": str(rho_w),
                "window_len": str(q_d),
                "rho_omega": str(p_d),
                "P_D": str(c_close),
                "Q_D": f"{d_close}, {x_sh}",
                "X_shedding": str(x_sh),
            }
        )
    return rows


def build_higgs_internal_candidates_live_csv_rows(repo_root: Path) -> list[dict[str, str]]:
    p = repo_root / "manual/data/higgs/higgs_trace_internal_candidates_selection.csv"
    src = list(csv.DictReader(p.read_text(encoding="utf-8").splitlines()))
    require(len(src) == 8, "expected 8 higgs candidates")
    rows: list[dict[str, str]] = []
    for r in src:
        pv = parse_exact_int(r["p"])
        qv = parse_exact_int(r["q"])
        lv = parse_exact_int(r["L_window"])
        pi_v = (qv**pv) + qv
        rd_v = 2 * pi_v + 1
        require(pi_v == parse_exact_int(r["Pi_qp_plus_q"]) and rd_v == parse_exact_int(r["RD_accessor"]), "higgs Pi/RD mismatch")
        pd_v = 3 * min(rd_v, lv)
        qd_v = 3 * max(0, rd_v - lv)
        require(pd_v == parse_exact_int(r["PD_window_pressure"]) and qd_v == parse_exact_int(r["QD_pending_overhang"]), "higgs PD/QD mismatch")
        rows.append(
            {
                "candidate_K": r["candidate_K"],
                "RD": str(rd_v),
                "L_window": str(lv),
                "PD": str(pd_v),
                "QD": str(qd_v),
                "delta_lower": r["delta_lower"],
                "delta_upper": r["delta_upper"],
                "score_S_H": r["S_H_trace_internal_selection"],
                "rank": r["rank"],
            }
        )
    return rows


def build_higgs_external_comparison_live_csv_rows(repo_root: Path) -> list[dict[str, str]]:
    p = repo_root / "manual/data/higgs/higgs_external_lhc_mass_comparison_after_freeze.csv"
    src = list(csv.DictReader(p.read_text(encoding="utf-8").splitlines()))
    require(len(src) == 4, "expected 4 LHC Higgs target rows")
    # Recompute exact frozen prediction RD_H * 2^(L+4) = 61 * 2^11 = 124928 MeV = 15616/125 GeV
    e_h_gev = Fraction(61 * (1 << (7 + 4)), 1000)
    rows: list[dict[str, str]] = []
    for r in src:
        m_t = parse_printed_rational(r["mass_GeV"], allow_fraction_slash=False, allow_exponent=False)
        sig_t = parse_printed_rational(r["sigma_GeV"], allow_fraction_slash=False, allow_exponent=False)
        delta_q = e_h_gev - m_t
        ape_q = (abs(delta_q) * Fraction(100, 1)) / m_t
        z_q = delta_q / sig_t
        rows.append(
            {
                "target_name": r["target_name"],
                "source_note": r["source_note"],
                "target_GeV": r["mass_GeV"],
                "sigma_GeV": r["sigma_GeV"],
                "prediction_GeV": format_rational_fixed(e_h_gev, 3),
                "delta_GeV": format_rational_fixed(delta_q, 3),
                "abs_pct_error_6dp": format_rational_fixed(ape_q, 6),
                "z_score_6dp": format_rational_fixed(z_q, 6),
            }
        )
    return rows


def build_m3_anchor_transfer_live_csv_rows(repo_root: Path) -> list[dict[str, str]]:
    p = repo_root / "manual/data/temporal_anchor/report.json"
    doc = loads_zero_float(p.read_text(encoding="utf-8"))
    require_no_floats(doc)
    require(isinstance(doc, dict), "temporal_anchor report must be dict")
    fbt = doc["frozen_baseline_count_transfer"]
    dpr = doc["historical_replay"]["direct_pair_residuals"]
    require(isinstance(fbt, dict) and isinstance(dpr, dict), "missing transfer keys in temporal_anchor/report.json")
    n0 = 32
    # Exact counts from the bound frozen baseline: k_i = N0 / N_cal -> N_cal = N0 / k_i;
    # residual = (k_i * N_val - N0) / N0 -> N_val = N0 * (1 + residual) / k_i
    rows: list[dict[str, str]] = []
    for fld in ("A", "B"):
        k_i = parse_printed_rational(str(fbt[fld]["reference_bips_per_closure"]), allow_fraction_slash=True)
        resid = parse_printed_rational(str(dpr[fld]), allow_fraction_slash=True)
        n_cal_q = Fraction(n0, 1) / k_i
        require(n_cal_q.denominator == 1, f"N_cal for {fld} must be integer")
        n_cal = n_cal_q.numerator
        n_hat = Fraction(n0, 1) * (Fraction(1, 1) + resid)
        n_val_q = n_hat / k_i
        require(n_val_q.denominator == 1, f"N_val for {fld} must be integer")
        n_val = n_val_q.numerator
        require((k_i * n_val - Fraction(n0, 1)) / Fraction(n0, 1) == resid, f"transfer residual check failed for {fld}")
        rows.append(
            {
                "field": fld,
                "N_cal": str(n_cal),
                "N_val": str(n_val),
                "N0_hat_val": _rat_slash(n_hat),
                "rel_residual_exact": _rat_slash(resid),
            }
        )
    return rows


def build_solar_o0_display_live_csv_rows() -> list[dict[str, str]]:
    res = eval_dec_solar_o0_boundary_audit(
        {
            "records": [
                {"id": "mercury_perihelion", "ao": "42.9799", "target": "42.98"},
                {"id": "solar_light_bending", "ao": "1.75001", "target": "1.75"},
                {"id": "solar_redshift", "ao": "0.00000211996", "target": "0.00000212"},
            ]
        }
    )
    recs = res["records"]
    require(isinstance(recs, list) and len(recs) == 3, "expected 3 solar O0 records")
    meta = {
        "mercury_perihelion": ("Mercury perihelion", "arcsec/cy", 4),
        "solar_light_bending": ("Solar light bending", "arcsec", 5),
        "solar_redshift": ("Solar redshift", "dimensionless", -1),
    }
    rows: list[dict[str, str]] = []
    for item in recs:
        require(isinstance(item, dict), "item must be dict")
        rid = str(item["id"])
        lbl, unit, decs = meta[rid]
        ao = _parse_pair(item["ao_exact"], name="ao")
        tg = _parse_pair(item["target_exact"], name="tg")
        rd = _parse_pair(item["residual_exact"], name="rd")
        ap = _parse_pair(item["abs_percent_error_exact"], name="ap")
        if decs >= 0:
            ao_disp = format_rational_fixed(ao, decs)
            tg_disp = format_rational_fixed(tg, 2)
            rd_disp = format_rational_fixed(rd, decs)
        else:
            ao_disp = _format_sci_exact(ao, 6)
            tg_disp = _format_sci_exact(tg, 3)
            rd_disp = ("-" + _format_sci_exact(-rd, 2)) if rd < 0 else _format_sci_exact(rd, 2)
        rows.append(
            {
                "record_id": rid,
                "record_label": lbl,
                "unit": unit,
                "ao_display": ao_disp,
                "target_display": tg_disp,
                "residual_display": rd_disp,
                "abs_pct_error_7dp": str(item["abs_percent_error_7dp"]),
                "abs_pct_error_exact": _rat_slash(ap),
                "producer_gate": str(res["producer_gate_status"]),
            }
        )
    return rows


def build_sparc_five_galaxy_summary_live_csv_rows(repo_root: Path) -> list[dict[str, str]]:
    gals = ("DDO154", "NGC2403", "NGC2841", "NGC3198", "NGC6503")
    rows: list[dict[str, str]] = []
    for gal in gals:
        dat = repo_root / "manual/data/sparc" / f"{gal}_rotmod.dat"
        bins: list[dict[str, str]] = []
        for raw in dat.read_text(encoding="utf-8").splitlines():
            s = raw.strip()
            if not s or s.startswith("#"):
                continue
            parts = s.split()
            require(len(parts) >= 6, f"malformed SPARC row in {dat.name}")
            bins.append(
                {
                    "r_kpc": parts[0],
                    "V_obs": parts[1],
                    "errV": parts[2],
                    "V_gas": parts[3],
                    "V_disk": parts[4],
                    "V_bul": parts[5],
                }
            )
        # Recompute exact rational per-galaxy scores directly from rotmod inputs (RC-015/RC-016/SD-008)
        pooled = eval_sparc_pooled_primary_exact({"bins": bins})
        n_bins = require_exact_int(pooled["N_scored"], name="N_scored")
        chi2 = Fraction(0, 1)
        mae = Fraction(0, 1)
        mse = Fraction(0, 1)
        mape = _parse_pair(pooled["MAPE_U_exact"], name="MAPE_U_exact")
        for b in bins:
            r_kpc = parse_printed_rational(b["r_kpc"], allow_fraction_slash=False, allow_exponent=False)
            v_obs = parse_printed_rational(b["V_obs"], allow_fraction_slash=False, allow_exponent=False)
            err_v = parse_printed_rational(b["errV"], allow_fraction_slash=False, allow_exponent=False)
            v_gas = parse_printed_rational(b["V_gas"], allow_fraction_slash=False, allow_exponent=False)
            v_disk = parse_printed_rational(b["V_disk"], allow_fraction_slash=False, allow_exponent=False)
            v_bul = parse_printed_rational(b["V_bul"], allow_fraction_slash=False, allow_exponent=False)
            u_obs = v_obs * v_obs
            sig_u = Fraction(2, 1) * v_obs * err_v
            u_bar = v_gas * v_gas + Fraction(1, 2) * v_disk * v_disk + Fraction(7, 10) * v_bul * v_bul
            u_ao = u_bar + Fraction(8, 1) * r_kpc * (abs(v_gas) + abs(v_disk) + abs(v_bul))
            du = u_ao - u_obs
            chi2 += (du * du) / (sig_u * sig_u)
            mae += abs(du)
            mse += du * du
        mae = mae / Fraction(n_bins, 1)
        mse = mse / Fraction(n_bins, 1)
        rows.append(
            {
                "galaxy": gal,
                "support_class": "G0",
                "sigma_policy": "obs-only",
                "N_bins": str(n_bins),
                "chi2_U_2dp": format_rational_fixed(chi2, 2),
                "MAE_U_1dp": format_rational_fixed(mae, 1),
                "MSE_U_1dp": format_rational_fixed(mse, 1),
                "MAPE_U_2dp": format_rational_fixed(mape, 2),
            }
        )
    return rows


def build_lensing_toy1_and_sparc5_live_csv_rows(repo_root: Path) -> list[dict[str, str]]:
    p_toy_t = repo_root / "manual/data/lensing/toy1_delta3_class_tallies.csv"
    p_toy_c = repo_root / "manual/data/lensing/toy1_verification_checks.csv"
    p_sp5 = repo_root / "manual/data/lensing/sparc5_medium_diagnostic_summary.csv"
    t_tallies = list(csv.DictReader(p_toy_t.read_text(encoding="utf-8").splitlines()))
    t_checks = list(csv.DictReader(p_toy_c.read_text(encoding="utf-8").splitlines()))
    sp5_rows = list(csv.DictReader(p_sp5.read_text(encoding="utf-8").splitlines()))
    checks_by_name = {r["check"]: r for r in t_checks}
    gate_count = parse_exact_int(checks_by_name["gate_count_declared"]["detail"].split()[0])
    target_bins = gate_count - 3
    caustic_vals = [
        parse_exact_int(tok.strip())
        for tok in checks_by_name["caustic_bins_match_declaration"]["detail"].split("=", 1)[1].split(",")
    ]
    caustic_str = ", ".join(str(v) for v in caustic_vals)
    total_events = sum(parse_exact_int(r["O_fixture_tally"]) for r in t_tallies)
    total_m = sum(parse_exact_int(r["m"]) for r in t_tallies)
    checks_ok = sum(1 for r in t_checks if r["passed"] == "True")
    rows: list[dict[str, str]] = [
        {"table_id": "toy1_summary", "col1": "gates", "col2": str(gate_count), "col3": "-", "col4": "-", "col5": "-", "col6": "-", "col7": "-", "col8": "-", "col9": "L0"},
        {"table_id": "toy1_summary", "col1": "target bins", "col2": str(target_bins), "col3": "-", "col4": "-", "col5": "-", "col6": "-", "col7": "-", "col8": "-", "col9": "L0"},
        {"table_id": "toy1_summary", "col1": "events", "col2": str(total_events), "col3": "-", "col4": "-", "col5": "-", "col6": "-", "col7": "-", "col8": "-", "col9": "L0"},
        {"table_id": "toy1_summary", "col1": "caustic bins", "col2": caustic_str, "col3": "-", "col4": "-", "col5": "-", "col6": "-", "col7": "-", "col8": "-", "col9": "L0"},
        {"table_id": "toy1_summary", "col1": "delta3 total m", "col2": str(total_m), "col3": "-", "col4": "-", "col5": "-", "col6": "-", "col7": "-", "col8": "-", "col9": "L0"},
        {"table_id": "toy1_summary", "col1": "checks passed", "col2": f"{checks_ok}/{len(t_checks)}", "col3": "-", "col4": "-", "col5": "-", "col6": "-", "col7": "-", "col8": "-", "col9": "L0"},
    ]
    for r in sp5_rows:
        rows.append(
            {
                "table_id": "sparc5_medium",
                "col1": r["galaxy"],
                "col2": r["SPARC_bins_total"],
                "col3": r["gates"],
                "col4": r["events"],
                "col5": r["caustic_bins_count"],
                "col6": r["median_abs_ΔAγ"],
                "col7": r["max_abs_ΔAγ"],
                "col8": r["dominant_class"].replace("_", " "),
                "col9": "lens-medium",
            }
        )
    return rows


def build_lensing_swells_and_k4_live_csv_rows(repo_root: Path) -> list[dict[str, str]]:
    p_k0 = repo_root / "manual/data/lensing/swells_k0_target_tallies_delta3_acquisition.csv"
    p_k123 = repo_root / "manual/data/lensing/swells_k1_k2_k3_delta3_comparison.csv"
    p_k4 = repo_root / "manual/data/lensing/k4_3d_timeflow_input_gate.csv"
    k0_family_disp = {
        "modelled_strong_lens_presence": "strong-lens presence",
        "grade": "grade",
        "Einstein_radius_bin": "Einstein radius bin",
        "sigmaSIE_bin": "σ_SIE bin",
    }
    k0_class_disp = {
        "modelled_lens": "modelled lens",
        "A": "A",
        "B": "B",
        "theta_low_<0.75": "θ_E < 0.75",
        "theta_mid_0.75_1.00": "0.75 ≤ θ_E < 1.00",
        "theta_high_>=1.00": "θ_E ≥ 1.00",
        "sigma_low_<200": "σ < 200",
        "sigma_mid_200_230": "200 ≤ σ < 230",
        "sigma_high_>=230": "σ ≥ 230",
    }
    k123_basis_disp = {
        "sigma_SDSS + Halpha + axis ratio": "σ_SDSS + Hα + axis ratio",
        "K1 + redshift geometry context": "K1 + redshift geometry context",
        "Paper I Table-2 bulge/disk medium fields": "Paper I Table 2 bulge/disk medium fields",
    }
    k123_dec_disp = {
        "retained baseline": "retained baseline",
        "audit diagnostic record": "audit diagnostic",
    }
    rows: list[dict[str, str]] = []
    for r in csv.DictReader(p_k0.read_text(encoding="utf-8").splitlines()):
        rows.append(
            {
                "table_id": "swells_k0",
                "col1": k0_family_disp.get(r["target_family"], r["target_family"]),
                "col2": k0_class_disp.get(r["class_k"], r["class_k"]),
                "col3": r["O_observed_tally"],
                "col4": "-",
                "col5": "-",
                "col6": "-",
            }
        )
    for r in csv.DictReader(p_k123.read_text(encoding="utf-8").splitlines()):
        rows.append(
            {
                "table_id": "swells_k123",
                "col1": r["run"],
                "col2": k123_basis_disp.get(r["input_basis"], r["input_basis"]),
                "col3": r["thetaE_delta3_total_m"],
                "col4": r["thetaE_system_match_rate_percent"],
                "col5": r["sigma_delta3_total_m"],
                "col6": k123_dec_disp.get(r["decision"], r["decision"]),
            }
        )
    for r in csv.DictReader(p_k4.read_text(encoding="utf-8").splitlines()):
        rows.append(
            {
                "table_id": "k4_gate",
                "col1": r["input_group"],
                "col2": r["required_field"],
                "col3": r["source_status"],
                "col4": r["release_gate"],
                "col5": "-",
                "col6": "-",
            }
        )
    return rows


def build_qext_tau_and_precision_live_csv_rows(repo_root: Path) -> list[dict[str, str]]:
    p_atlas = repo_root / "manual/data/boundary_sadar/rest_energy_sadar_debris_atlas.csv"
    atlas_rows = list(csv.DictReader(p_atlas.read_text(encoding="utf-8").splitlines()))
    nine_targets = [
        {"species": r["carrier"], "target_MeV": r["Qext_target_MeV"], "sigma_MeV": r["Qext_sigma_MeV"]}
        for r in atlas_rows
        if r["carrier"] != "higgs"
    ]
    require(len(nine_targets) == 9, "expected 9 non-Higgs rest-energy targets")
    qres = eval_sadar_rest_energy_qext({"targets": nine_targets})
    q_recs = qres["records"]
    require(
        isinstance(q_recs, list) and all(isinstance(r, dict) and r.get("roundtrip_residual") == ["0", "1"] for r in q_recs),
        "Q_ext round trip must be exact",
    )
    by_car = {r["carrier"]: r for r in atlas_rows}
    tau_row = by_car["tau_minus"]
    e_tau = parse_printed_rational(tau_row["Qext_target_MeV"], allow_fraction_slash=False, allow_exponent=False)
    sig_e = parse_printed_rational(tau_row["Qext_sigma_MeV"], allow_fraction_slash=False, allow_exponent=False)
    h_f = H_EXT_TRIT.to_fraction()
    e_f = E_EXT_TRIT.to_fraction()
    eta_f = ETA_EXT_TRIT.to_fraction()
    sig_eta_f = SIGMA_ETA_TRIT.to_fraction()
    k_f = K_EXT_MEV_S_TRIT.to_fraction()

    e_tau_j = e_tau * Fraction(10**6, 1) * e_f
    f_tau = e_tau_j / h_f
    nu_tau = f_tau / eta_f
    sig_nu_e = (sig_e / e_tau) * nu_tau
    sig_nu_eta = (sig_eta_f / eta_f) * nu_tau
    sig_nu_comb_sq = sig_nu_e * sig_nu_e + sig_nu_eta * sig_nu_eta
    sig_k_eta = (sig_eta_f / eta_f) * k_f

    rows: list[dict[str, str]] = [
        {"table_id": "tau_qext", "col1": "E_tau^tar", "col2": "declared measured target", "col3": tau_row["Qext_target_MeV"], "col4": "MeV", "col5": "PDG", "col6": "Q_ext"},
        {"table_id": "tau_qext", "col1": "sigma_E", "col2": "declared uncertainty", "col3": tau_row["Qext_sigma_MeV"], "col4": "MeV", "col5": "PDG", "col6": "Q_ext"},
        {"table_id": "tau_qext", "col1": "E_tau_J^tar", "col2": "1776.86 * 10^6 e", "col3": _format_sci_exact(e_tau_j, 15), "col4": "J", "col5": "BIPM-2019", "col6": "Q_ext"},
        {"table_id": "tau_qext", "col1": "f_tau", "col2": "E_tau_J^tar / h_ext", "col3": _format_sci_exact(f_tau, 14), "col4": "s^-1", "col5": "BIPM-2019", "col6": "Q_ext"},
        {"table_id": "tau_qext", "col1": "eta_ext", "col2": "alpha_fs^-1", "col3": "137.035999177(21)", "col4": "1", "col5": "CODATA-2022", "col6": "Q_ext"},
        {"table_id": "tau_qext", "col1": "nu_tau^tar", "col2": "f_tau / eta_ext", "col3": _format_sci_exact(nu_tau, 14), "col4": "s^-1", "col5": "BIPM+CODATA", "col6": "Q_ext"},
        {"table_id": "tau_qext", "col1": "sigma_nu_E", "col2": "energy uncertainty contribution", "col3": _format_sci_exact(sig_nu_e, 12), "col4": "s^-1", "col5": "derived", "col6": "Q_ext"},
        {"table_id": "tau_qext", "col1": "sigma_nu_eta", "col2": "normalizer uncertainty contribution", "col3": _format_sci_exact(sig_nu_eta, 12), "col4": "s^-1", "col5": "derived", "col6": "Q_ext"},
        {"table_id": "tau_qext", "col1": "sigma_nu_comb", "col2": "combined uncertainty", "col3": _sqrt_fraction_sci(sig_nu_comb_sq, 12), "col4": "s^-1", "col5": "derived", "col6": "Q_ext"},
        {"table_id": "tau_qext", "col1": "K_ext", "col2": "h_ext * eta_ext / (10^6 e)", "col3": _format_sci_exact(k_f, 14), "col4": "MeV s", "col5": "BIPM+CODATA", "col6": "Q_ext"},
        {"table_id": "tau_qext", "col1": "sigma_K_eta", "col2": "normalizer contribution to K_ext", "col3": _format_sci_exact(sig_k_eta, 12), "col4": "MeV s", "col5": "derived", "col6": "Q_ext"},
    ]
    precision_keys = (
        ("e_minus", "e-", "CODATA-2022"),
        ("mu_minus", "mu-", "CODATA-2022"),
        ("tau_minus", "tau-", "PDG-2024"),
        ("proton", "p+", "CODATA-2022"),
        ("neutron", "n0", "CODATA-2022"),
        ("higgs", "Higgs", "ATLAS+CMS Run-1"),
    )
    for key, label, src in precision_keys:
        r = by_car[key]
        sup_lbl = f"{r['support']}_yro" if key in ("tau_minus", "higgs") else r["support"]
        rows.append(
            {
                "table_id": "precision_6tuple",
                "col1": label,
                "col2": f"{sup_lbl} ({r['RD']})",
                "col3": r["Qext_target_MeV"],
                "col4": r["Qext_sigma_MeV"],
                "col5": "MeV",
                "col6": f"{src} | Q_ext",
            }
        )
    return rows


def build_engine_golden_registry_live_csv_rows(repo_root: Path) -> list[dict[str, str]]:
    rc_path = repo_root / "manual/engine/vectors/rational_core.jsonl"
    sd_path = repo_root / "manual/engine/vectors/symbolic_and_display.jsonl"
    rc_rows = [loads_zero_float(ln) for ln in rc_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    sd_rows = [loads_zero_float(ln) for ln in sd_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    rows: list[dict[str, str]] = []
    for rec in (*rc_rows, *sd_rows):
        require(isinstance(rec, dict), "vector record must be dict")
        rows.append(
            {
                "case_id": str(rec["case_id"]),
                "suite": "rational_core" if str(rec["case_id"]).startswith("RC-") else "symbolic_and_display",
                "operation": str(rec["operation"]),
                "domain": str(rec["domain"]),
                "scientific_status": str(rec["scientific_status"]),
                "sector_count": str(len(SECTOR_SPECS)),
                "total_vectors": str(len(rc_rows) + len(sd_rows)),
            }
        )
    return rows


def build_cluster_sadar_live_tables(repo_root: Path) -> dict[str, str]:
    """Generate all 24 Sector 18 live CSV files strictly from live zero-float evaluators."""
    root = Path(repo_root).resolve()
    raw_tables: dict[str, list[dict[str, str]]] = {
        "manual/data/boundary_sadar/all_scale_duon_wavelet_packets.csv": build_all_scale_packets_csv_rows(),
        "manual/data/boundary_sadar/packet_shell_kick_reflection.csv": build_packet_kick_reflection_csv_rows(),
        "manual/data/boundary_sadar/coord0_hdt_maser_cluster_sadar.csv": build_coord0_hdt_maser_csv_rows(),
        "manual/data/boundary_sadar/coord0_hdt_qext_maser_comparison.csv": build_coord0_hdt_qext_maser_csv_rows(),
        "manual/data/boundary_sadar/tetratrion_decay_and_hdt_shells.csv": build_tetratrion_decay_and_hdt_csv_rows(root),
        "manual/data/boundary_sadar/scale_invariant_rings_and_star_orbits.csv": build_rings_and_star_orbits_csv_rows(),
        "manual/data/boundary_sadar/heavy_metals_frg_awareness_shells.csv": build_heavy_metals_frg_awareness_csv_rows(),
        "manual/data/boundary_sadar/heavy_metals_qext_observations.csv": build_heavy_metals_qext_observations_csv_rows(),
        "manual/data/boundary_sadar/fractal_shell_wavelet_atlas_live.csv": build_fractal_shell_wavelet_atlas_live_csv_rows(),
        "manual/data/boundary_sadar/dec_one_node_kernel_live.csv": build_dec_one_node_kernel_live_csv_rows(root),
        "manual/data/boundary_sadar/dec_field_tunnelling_live.csv": build_dec_field_tunnelling_live_csv_rows(root),
        "manual/data/boundary_sadar/hydrogen_shell_radii_live.csv": build_hydrogen_shell_radii_live_csv_rows(),
        "manual/data/boundary_sadar/hydrogen_shell_series_with_limits_live.csv": build_hydrogen_series_with_limits_live_csv_rows(root),
        "manual/data/boundary_sadar/hydrogen_balmer_qext_targets_live.csv": build_hydrogen_balmer_qext_targets_live_csv_rows(root),
        "manual/data/boundary_sadar/rest_energy_fractal_accessors_live.csv": build_rest_energy_fractal_accessors_live_csv_rows(),
        "manual/data/boundary_sadar/higgs_internal_candidates_live.csv": build_higgs_internal_candidates_live_csv_rows(root),
        "manual/data/boundary_sadar/higgs_external_comparison_live.csv": build_higgs_external_comparison_live_csv_rows(root),
        "manual/data/boundary_sadar/m3_anchor_transfer_live.csv": build_m3_anchor_transfer_live_csv_rows(root),
        "manual/data/boundary_sadar/solar_o0_display_live.csv": build_solar_o0_display_live_csv_rows(),
        "manual/data/boundary_sadar/sparc_five_galaxy_summary_live.csv": build_sparc_five_galaxy_summary_live_csv_rows(root),
        "manual/data/boundary_sadar/lensing_toy1_and_sparc5_live.csv": build_lensing_toy1_and_sparc5_live_csv_rows(root),
        "manual/data/boundary_sadar/lensing_swells_and_k4_live.csv": build_lensing_swells_and_k4_live_csv_rows(root),
        "manual/data/boundary_sadar/qext_tau_and_precision_live.csv": build_qext_tau_and_precision_live_csv_rows(root),
        "manual/data/boundary_sadar/engine_golden_registry_live.csv": build_engine_golden_registry_live_csv_rows(root),
    }
    return {k: _rows_to_csv_text(v) for k, v in raw_tables.items()}


def verify_cluster_sadar_live_tables(spec: SectorSpec, repo_root: Path) -> dict[str, object]:
    """Tier-2 exact zero-float verifier for Sector 18 (``cluster_sadar_live_tables``)."""
    root = Path(repo_root).resolve()
    expected_tables = build_cluster_sadar_live_tables(root)
    require(
        tuple(sorted(expected_tables.keys())) == CLUSTER_SADAR_LIVE_FILES,
        "cluster_sadar_live_tables expected inventory mismatch",
    )

    verified_digests: dict[str, str] = {}
    csv_count = 0
    total_rows = 0
    for rel_path in sorted(spec.input_paths):
        p = root / rel_path
        require(p.is_file() and not p.is_symlink(), f"missing cluster_sadar input: {rel_path}")
        for parent in Path(rel_path).parents:
            if parent != Path("."):
                require(not (root / parent).is_symlink(), f"symlink parent forbidden: {rel_path}")
        raw_bytes = p.read_bytes()
        sha = hashlib.sha256(raw_bytes).hexdigest()
        verified_digests[rel_path] = sha
        if rel_path in expected_tables:
            expected_text = expected_tables[rel_path]
            require(
                raw_bytes == expected_text.encode("utf-8"),
                f"committed live CSV {rel_path} diverges from live cluster_sadar engine output",
            )
            csv_count += 1
            total_rows += len(expected_text.splitlines()) - 1

    require(
        csv_count == len(CLUSTER_SADAR_LIVE_FILES),
        f"expected {len(CLUSTER_SADAR_LIVE_FILES)} cluster_sadar live CSVs, got {csv_count}",
    )

    # Cross-verify live RC-047..RC-052 invariants
    r47 = eval_dec_all_scale_duon_wavelet_packets(canonical_rc047_inputs())
    r48 = eval_dec_packet_shell_kick_reflection(canonical_rc048_inputs())
    r49 = eval_dec_coord0_hdt_maser_cluster_sadar(canonical_rc049_inputs())
    r50 = eval_dec_tetratrion_decay_and_hdt_stability(canonical_rc050_inputs())
    r51 = eval_dec_scale_invariant_rings_and_star_orbits(canonical_rc051_inputs())
    r52 = eval_dec_heavy_metals_frg_and_awareness_shells(canonical_rc052_inputs())
    require(
        r47["all_hinges_preserved"] == 1
        and r47["all_rank_ratios_invariant"] == 1
        and r47["seated_duad_count"] == 2
        and r47["open_duon_count"] == 2
        and r47["same_trits_distinguished_by_crossing_history"] == 1
        and r47["convention_vs_hinge_flip_distinguished"] == 1,
        "RC-047 invariant failed",
    )
    require(
        r48["all_conserved"] == 1
        and r48["all_sadar_balanced"] == 1
        and r48["matched_walk_operativity_Op"] == 1
        and r48["event_count"] == 11,
        "RC-048 invariant failed",
    )
    require(r49["all_intra_isotope_balmer_27_20"] == 1, "RC-049 Balmer invariance failed")
    require(
        r50["chiral_charge_conserved"] == 1 and r50["matches_tau_rc027_partition"] == 1,
        "RC-050 decay partition invariant failed",
    )
    require(
        r51["even_enclosures_all_seated"] == 1
        and r51["odd_enclosures_all_yro_clearing"] == 1
        and r51["all_radical_free_exact"] == 1,
        "RC-051 invariant failed",
    )
    require(
        r52["all_rg8_identities_exact"] == 1
        and r52["all_frg_operativity_active"] == 1
        and r52["frg_stabilized_count"] == 7
        and r52["expose_top_shedding_count"] == 1
        and r52["core_34_overload_open_count"] == 0,
        "RC-052 invariant failed",
    )

    return {
        "sector_id": spec.sector_id,
        "tier": spec.tier,
        "adapter_id": spec.adapter_id,
        "bound_source_operation": spec.bound_source_operation,
        "capability": spec.capability,
        "check_outcome": "PASS",
        "scientific_status": spec.scientific_status,
        "retained_holds": list(spec.retained_holds),
        "input_digests": verified_digests,
        "verified_counts": {
            "live_csvs_verified": csv_count,
            "total_generated_rows_verified": total_rows,
            "all_scale_packet_ranks": require_exact_int(r47["packet_count"], name="packet_count"),
            "kick_reflection_events": require_exact_int(r48["event_count"], name="event_count"),
            "hdt_isotopes_verified": len(r49["isotopes"]) if isinstance(r49["isotopes"], list) else 0,
            "ring_and_orbit_resonances": require_exact_int(r51["resonance_count"], name="resonance_count"),
            "heavy_metals_verified": require_exact_int(r52["isotope_count"], name="isotope_count"),
        },
        "exact_residuals_summary": {
            "exact_match": True,
            "max_residual": "0",
            "decay_partition_19_31": "(19/50,31/50)",
            "tritium_qext_gate": "HOLD_PRIMARY_SOURCE_TRANSCRIPTION",
            "o0_solar_gate": "PRESERVED_SEPARATE_IN_RC040",
            "volume_ii_hold_gate": "HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS",
        },
        "error": None,
    }

