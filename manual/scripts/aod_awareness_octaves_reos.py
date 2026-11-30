"""Exact iterated octave carriage, rational field densities and REOS fixtures.

Extends the inherited R04 awareness witnesses (`aod_awareness.py`) without
modifying any frozen R04 source or dataset. All arithmetic uses exact integers
and `fractions.Fraction`; IEEE-754 floats are rejected at every boundary.
Run `--check-data` to verify all rows in
`manual/data/awareness/awareness_octave_reos_cases.jsonl`.
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import json
import sys
from dataclasses import dataclass, replace
from fractions import Fraction
from pathlib import Path
from typing import NoReturn

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import aod_awareness as a
import aod_native_closure_wave as n

Q = n.Q
require = n.require
AdmissionError = n.AdmissionError


def reos_price(
    rho_a: Fraction,
    rho_b: Fraction,
    control_a: int | Fraction,
    control_b: int | Fraction,
) -> Fraction:
    """Exact discrete REOS response price: lambda_a = -(rho_b - rho_a) / (R_b - R_a)."""
    ra = Q(control_a)
    rb = Q(control_b)
    dr = rb - ra
    require(dr != 0, "REOS control variation requires distinct boundary control values")
    return -(Q(rho_b) - Q(rho_a)) / dr


def octal_coord_span(total_cells: int) -> str:
    """Canonical base-8 fractal coordinate span starting at first anchor 00_8."""
    require(type(total_cells) is int and total_cells >= 0, "exact nonnegative integer cell count required")
    max_addr = total_cells - 1 if total_cells > 0 else 0
    return f"00_8 -> {max_addr:02o}_8"


def audit_exposed_hierarchy(
    exposed_waves: tuple[n.Wave, ...],
    expected_by_scale: dict[int, tuple[str, ...]],
) -> dict[int, tuple[str, ...]]:
    """Traverse exposed outer certificates down to B0 and verify every bound descendant identity.

    Validates each exposed wave, verifies distinct inner identities within every parent fold,
    derives descendant identities strictly from the exposed certificate tree (never from
    external shortcuts), and rejects any duplicated, missing, or substituted descendant.
    """
    require(bool(exposed_waves), "exposed hierarchy cannot be empty")
    seen_by_scale: dict[int, list[str]] = {}
    validated_ids: set[str] = set()

    def walk(waves: tuple[n.Wave, ...]) -> None:
        require(len({w.identity for w in waves}) == len(waves), "duplicate inner descendant identity in exposed fold")
        for w in waves:
            if w.identity not in validated_ids:
                n.validate_wave(w)
                validated_ids.add(w.identity)
            bucket = seen_by_scale.setdefault(w.scale, [])
            if w.identity not in bucket:
                bucket.append(w.identity)
            if w.scale > 0:
                outer_certs = [c for c in w.certificates if c.motif == "outer"]
                require(bool(outer_certs), "higher-scale wave lacks certified outer fold provenance")
                ref_inner = outer_certs[0].inner_waves
                require(bool(ref_inner), "outer certificate lost bound inner descendants")
                require(
                    all(c.inner_waves == ref_inner for c in outer_certs),
                    "outer wave certificates disagree on bound inner descendants",
                )
                require(
                    all(child.scale < w.scale for child in ref_inner),
                    "descendant scale violates strict scale descent",
                )
                walk(ref_inner)

    walk(exposed_waves)
    derived = {scale: tuple(ids) for scale, ids in sorted(seen_by_scale.items())}
    require(
        set(derived.keys()) == set(expected_by_scale.keys()),
        (
            f"exposed hierarchy scales differ from expected scales: "
            f"got {sorted(derived.keys())} expected {sorted(expected_by_scale.keys())}"
        ),
    )
    for scale in sorted(expected_by_scale):
        expected_ids = expected_by_scale[scale]
        require(
            derived.get(scale) == expected_ids,
            (
                f"individually valid exposed waves rejected: parent identities at scale B{scale} "
                f"differ from committed ancestry: got {derived.get(scale)} expected {expected_ids}"
            ),
        )
    return derived


def _construct_substituted_b2_waves(
    b0_a: n.Wave,
    b0_b: n.Wave,
    b1_wave: n.Wave,
    b1_peer: n.Wave,
) -> dict[str, object]:
    """Construct two distinct, individually valid B2 waves over (b1_wave, b1-substituted).

    Both substitute B2 waves validate individually under `n.validate_wave` and descend to
    the exact same B0 base waves `(b0_a, b0_b)`, isolating the rejection cause strictly to
    the differing B1 parent pair `(b1_wave, b1_sub) != (b1_wave, b1_peer)`.
    """
    b1_sub_start = max(b0_a.returns[-1].indices[-1], b0_b.returns[-1].indices[-1]) + 7
    b1_sub = n.wave(
        tuple(
            n.fold(
                (b0_a, b0_b),
                n.certified(
                    n.outer_trace((b0_a, b0_b), "b1-substituted", occ, "B1", 1, start_index=b1_sub_start + 8 * occ),
                    "outer",
                    inner=(b0_a, b0_b),
                ),
            )["outer"]
            for occ in range(3)
        )
    )
    b1_sub_valid = bool(n.validate_wave(b1_sub))
    require(
        b1_sub_valid and b1_sub.identity not in (b1_wave.identity, b1_peer.identity),
        "distinct valid B1 substitute required",
    )
    b2_sub_start = max(b1_wave.returns[-1].indices[-1], b1_sub.returns[-1].indices[-1]) + 2
    b2_sub_a = n.wave(
        tuple(
            n.fold(
                (b1_wave, b1_sub),
                n.certified(
                    n.outer_trace((b1_wave, b1_sub), "b2-sub-main", occ, "B2", 2, start_index=b2_sub_start + 12 * occ),
                    "outer",
                    inner=(b1_wave, b1_sub),
                ),
            )["outer"]
            for occ in range(3)
        )
    )
    b2_sub_b = n.wave(
        tuple(
            n.fold(
                (b1_wave, b1_sub),
                n.certified(
                    n.outer_trace((b1_wave, b1_sub), "b2-sub-peer", occ, "B2", 2, start_index=b2_sub_start + 11 * occ),
                    "outer",
                    inner=(b1_wave, b1_sub),
                ),
            )["outer"]
            for occ in range(3)
        )
    )
    b2_sub_a_valid = bool(n.validate_wave(b2_sub_a))
    b2_sub_b_valid = bool(n.validate_wave(b2_sub_b))
    require(b2_sub_a.identity != b2_sub_b.identity, "two distinct substitute B2 waves required")
    b1_parents_a = tuple(w.identity for w in b2_sub_a.certificates[0].inner_waves)
    b1_parents_b = tuple(w.identity for w in b2_sub_b.certificates[0].inner_waves)
    b0_from_sub = tuple(w.identity for w in b1_sub.certificates[0].inner_waves)
    return {
        "b1_sub": b1_sub,
        "b1_sub_valid": b1_sub_valid,
        "b2_sub_a": b2_sub_a,
        "b2_sub_b": b2_sub_b,
        "b2_sub_a_valid": b2_sub_a_valid,
        "b2_sub_b_valid": b2_sub_b_valid,
        "substitute_b2_waves": (b2_sub_a, b2_sub_b),
        "b1_parents_actual_a": b1_parents_a,
        "b1_parents_actual_b": b1_parents_b,
        "b1_parents_committed": (b1_wave.identity, b1_peer.identity),
        "b0_ancestry_matches_committed": b0_from_sub == (b0_a.identity, b0_b.identity),
    }


_OCTAVE_LADDER_MUTATIONS: frozenset[str] = frozenset(
    {
        "top_down_expose",
        "same_scale_b2",
        "duplicate_b1_descendant",
        "substituted_b1_descendant",
    }
)

_DENSITY_REOS_MUTATIONS: frozenset[str] = frozenset(
    {
        "zero_control_variation",
        "unmatched_control",
    }
)


@dataclass(frozen=True)
class _OctavePyramidCache:
    """Strictly immutable cached 4-octave (B0 -> B1 -> B2 -> B3) hierarchy nodes."""

    b0: tuple[n.Wave, n.Wave]
    b1: tuple[n.Wave, n.Wave]
    b2: tuple[n.Wave, n.Wave]
    b2_start: int
    b1_match_effect: bool
    b2_match_effect: bool
    b3_pos_admitted: bool
    b3_rem_admitted: bool
    b3_restored_equal: bool
    b3_shedding: n.SheddingRecord
    b3_res_shedding: n.SheddingRecord
    b3_restored_shedding_digest_equal: bool
    b3_top_trace: n.Trace
    b3_top_cert: n.Certificate
    exposed_b2: tuple[n.Wave, ...]
    derived_descendants: tuple[tuple[int, tuple[str, ...]], ...]
    expected_descendants: tuple[tuple[int, tuple[str, ...]], ...]
    active_cells: tuple[tuple[int, str], ...]


@functools.lru_cache(maxsize=1)
def _cached_octave_pyramid() -> _OctavePyramidCache:
    """Construct and memoize the clean certified 4-octave hierarchy as strictly immutable nodes."""
    base = a.contact_chain()
    b0_a, b0_b = base["positive"]["outer_one"]["inner"]
    b1_wave = base["positive"]["higher"]
    b1_peer = base["positive"]["higher_peer"]
    b1_state = base["higher_state"]
    b1_world = base["higher_world"]
    m = a.Model()

    b2_start = max(b1_state.present.committed, b1_wave.returns[-1].indices[-1], b1_peer.returns[-1].indices[-1]) + 2
    b2_folds_main = tuple(
        n.fold(
            (b1_wave, b1_peer),
            n.certified(
                n.outer_trace((b1_wave, b1_peer), "b2-chain-main", occ, "B2", 2, start_index=b2_start + 12 * occ),
                "outer",
                inner=(b1_wave, b1_peer),
            ),
        )
        for occ in range(3)
    )
    b2_wave = n.wave(tuple(f["outer"] for f in b2_folds_main))
    b2_peer = n.wave(
        tuple(
            n.certified(
                n.outer_trace((b1_wave, b1_peer), "b2-chain-peer", occ, "B2", 2, start_index=b2_start + 11 * occ),
                "outer",
                inner=(b1_wave, b1_peer),
            )
            for occ in range(3)
        )
    )
    require(n.validate_wave(b2_wave) and n.validate_wave(b2_peer), "invalid B2 recurrent waves")

    b2_contacts = n.contacts(b2_peer, b2_wave)
    k_b2 = max(e.committed for e in b2_contacts)
    b2_carriage = a.Carriage(
        b1_state.retained[0],
        b2_folds_main[0]["inner"],
        b2_folds_main[0]["outer"],
        b1_world.actions,
        b1_world.prior_commitments,
    )
    b2_prior = a.Prior(
        b2_peer.identity,
        b2_wave.identity,
        b2_wave.scope,
        b2_wave.scale,
        k_b2,
        k_b2 + 1,
        (Q(2),),
        (Q(b2_carriage.retained.value),),
        b2_contacts,
        "M1:unwrapped-count-lag",
        n.compare(b2_peer, b2_wave, b2_contacts, window=(0, k_b2))["lag"],
        n.wave_prefix(b2_peer, k_b2),
        n.wave_prefix(b2_wave, k_b2),
        origin="carried",
        carriage=b2_carriage,
    )
    b2_ret = a.retain(b2_prior)
    b2_world = a.World(b2_wave.identity, (b2_wave, b2_peer), prior_commitments=(a.digest(b2_prior),))
    b2_cut = max(k_b2 + 1, b2_wave.returns[-1].indices[-1], b2_peer.returns[-1].indices[-1]) + 1
    b2_native = n.initial_state(b2_wave)
    b2_state = a.State(
        replace(b2_native, committed=b2_cut, present=(0, 1), closure_memory=(), retained_rebalancing=()),
        b2_native.closure_memory,
        (b2_ret,),
    )
    b2_inputs = (a.Input(b2_cut, available=(b2_peer.identity,)),)
    b2_match = a.matched(b2_state, replace(b2_state, retained=()), b2_world, b2_world, m, m, b2_inputs, b2_inputs)

    expected_descendants = {
        2: (b2_wave.identity, b2_peer.identity),
        1: (b1_wave.identity, b1_peer.identity),
        0: (b0_a.identity, b0_b.identity),
    }

    def offer_b3(state: a.State) -> dict[str, object]:
        later, event = a.transition(state, b2_world, m, b2_inputs[0])
        if event["current"] <= 0:
            return {"admitted": False, "event": event, "shedding": None}
        b3_start = later.present.committed + 1
        b3_outer = n.certified(
            n.outer_trace((b2_wave, b2_peer), "b3-chain-top", 0, "B3", 3, start_index=b3_start),
            "outer",
            inner=(b2_wave, b2_peer),
        )
        b3_fold = n.fold((b2_wave, b2_peer), b3_outer)
        bridge = a.shedding_bridge(later, event)
        sheddic = n.shedding(
            b3_fold,
            later.present,
            bridge.closure_load,
            bridge.closure_cost,
            source_event_digest=bridge.source_event_digest,
            model_bridge=bridge.bridge_digest,
            committed=b3_fold["outer"][0].indices[-1] + 1,
            route="exoshedding",
            target_scope=b2_wave.scope,
            target_scale=b2_wave.scale,
        )
        exposed_b2 = n.expose(b3_fold, sheddic)
        derived_descendants = audit_exposed_hierarchy(exposed_b2, expected_descendants)
        return {
            "admitted": True,
            "event": event,
            "fold": b3_fold,
            "shedding": sheddic,
            "exposed_b2": exposed_b2,
            "derived_descendants": derived_descendants,
        }

    b3_pos = offer_b3(b2_state)
    b3_rem = offer_b3(replace(b2_state, retained=()))
    b3_res = offer_b3(replace(b2_state, retained=(b2_ret,)))
    b3_restored_equal = a.digest(b3_pos) == a.digest(b3_res)
    require(b3_restored_equal, "exact B3 restoration changed outcome or shedding digest")

    b3_top_trace = b3_pos["fold"]["outer"][0]
    b3_top_cert = b3_pos["fold"]["outer"][1]

    # Actual active native cell roster before top-peel (7 admitted cells across B0..B3):
    active_cells: tuple[tuple[int, str], ...] = (
        (b0_a.scale, b0_a.identity),
        (b0_b.scale, b0_b.identity),
        (b1_wave.scale, b1_wave.identity),
        (b1_peer.scale, b1_peer.identity),
        (b2_wave.scale, b2_wave.identity),
        (b2_peer.scale, b2_peer.identity),
        (b3_top_trace.scale, b3_top_cert.certificate_digest),
    )
    return _OctavePyramidCache(
        b0=(b0_a, b0_b),
        b1=(b1_wave, b1_peer),
        b2=(b2_wave, b2_peer),
        b2_start=b2_start,
        b1_match_effect=bool(base["higher_match"]["effect"]),
        b2_match_effect=bool(b2_match["effect"]),
        b3_pos_admitted=bool(b3_pos["admitted"]),
        b3_rem_admitted=bool(b3_rem["admitted"]),
        b3_restored_equal=b3_restored_equal,
        b3_shedding=b3_pos["shedding"],
        b3_res_shedding=b3_res["shedding"],
        b3_restored_shedding_digest_equal=a.digest(b3_pos["shedding"]) == a.digest(b3_res["shedding"]),
        b3_top_trace=b3_top_trace,
        b3_top_cert=b3_top_cert,
        exposed_b2=tuple(b3_pos["exposed_b2"]),
        derived_descendants=tuple(sorted(b3_pos["derived_descendants"].items())),
        expected_descendants=tuple(sorted(expected_descendants.items())),
        active_cells=active_cells,
    )


def _build_octave_pyramid(mutation: str | None = None) -> _OctavePyramidCache:
    """Return the certified 4-octave (B0 -> B1 -> B2 -> B3) hierarchy and apply any declared mutation."""
    require(
        mutation is None or (type(mutation) is str and mutation in _OCTAVE_LADDER_MUTATIONS),
        f"unknown octave_ladder mutation: {mutation!r}",
    )
    pyr = _cached_octave_pyramid()
    if mutation == "same_scale_b2":
        b2_wave, b2_peer = pyr.b2
        impostor_outer = n.certified(
            n.outer_trace((b2_wave, b2_peer), "b2-impostor", 0, "B2", 2, start_index=pyr.b2_start + 50),
            "outer",
            inner=(b2_wave, b2_peer),
        )
        n.fold((b2_wave, b2_peer), impostor_outer)
    elif mutation == "duplicate_b1_descendant":
        # Hostile tamper (M2-OCT-008): duplicate b1_wave and drop b1_peer inside the exposed B2 wave!
        b1_wave, _b1_peer = pyr.b1
        expected_desc = dict(pyr.expected_descendants)
        bad_certs = tuple(replace(c, inner_waves=(b1_wave, b1_wave)) for c in pyr.exposed_b2[0].certificates)
        tampered_b2 = (replace(pyr.exposed_b2[0], certificates=bad_certs), pyr.exposed_b2[1])
        audit_exposed_hierarchy(tampered_b2, expected_desc)
    elif mutation == "substituted_b1_descendant":
        # Hostile tamper (M2-OCT-009): construct two distinct, individually valid B2 waves
        # over (b1_wave, b1_sub) so each substitute wave passes n.validate_wave individually
        # and every scale has cardinality 2, proving rejection occurs specifically because
        # their B1 parents differ from the committed ancestry (b1_wave, b1_peer).
        b0_a, b0_b = pyr.b0
        b1_wave, b1_peer = pyr.b1
        expected_desc = dict(pyr.expected_descendants)
        sub = _construct_substituted_b2_waves(b0_a, b0_b, b1_wave, b1_peer)
        require(
            sub["b2_sub_a_valid"] and sub["b2_sub_b_valid"] and sub["b1_sub_valid"],
            "both substitute waves must validate individually",
        )
        audit_exposed_hierarchy(sub["substitute_b2_waves"], expected_desc)
    return pyr


def octave_ladder(mutation: str | None = None) -> dict[str, object]:
    """Build a 4-octave (B0 -> B1 -> B2 -> B3) chain-carriage ladder with audited top-down Expose↓."""
    pyr = _build_octave_pyramid(mutation=mutation)
    b0_a, b0_b = pyr.b0
    b1_wave, b1_peer = pyr.b1
    b2_wave, b2_peer = pyr.b2
    active_cells = pyr.active_cells

    rung_counts = {
        f"B{r}": sum(1 for sc, _cid in active_cells if sc == r)
        for r in range(max(sc for sc, _cid in active_cells) + 1)
    }
    total_cells = len(active_cells)
    q4_units = (total_cells + 15) // 16

    if mutation == "top_down_expose":
        desc = dict(pyr.derived_descendants)
        b3_id = pyr.b3_top_cert.certificate_digest
        # Derive active octave dynamically from the remaining active cells after peeling B3!
        remaining_active = tuple((sc, cid) for sc, cid in active_cells if cid != b3_id)
        active_after_peel = max(sc for sc, _cid in remaining_active)
        return {
            "b3_shedding_status": pyr.b3_shedding.status,
            "b3_shedding_surplus": pyr.b3_shedding.surplus,
            "b3_shedding_route": pyr.b3_shedding.route,
            "exposed_b2_count": len(desc[2]),
            "preserved_b1_count": len(desc[1]),
            "preserved_b0_count": len(desc[0]),
            "inner_b2_identities_match": desc[2] == (b2_wave.identity, b2_peer.identity),
            "inner_b1_identities_match": desc[1] == (b1_wave.identity, b1_peer.identity),
            "inner_b0_identities_match": desc[0] == (b0_a.identity, b0_b.identity),
            "restored_shedding_digest_equal": pyr.b3_restored_shedding_digest_equal,
            "active_octave_after_top_peel": active_after_peel,
        }

    return {
        "max_scale": max(sc for sc, _cid in active_cells),
        "occupied_octaves": len({sc for sc, _cid in active_cells}),
        "b0_cells": rung_counts["B0"],
        "contact_fusions": rung_counts["B1"],
        "chain_fusions": rung_counts["B2"] + rung_counts["B3"],
        "total_cells": total_cells,
        "q4_units": q4_units,
        "octal_coord_span": octal_coord_span(total_cells),
        "b1_match_effect": pyr.b1_match_effect,
        "b2_match_effect": pyr.b2_match_effect,
        "b3_positive_admitted": pyr.b3_pos_admitted,
        "b3_removed_admitted": pyr.b3_rem_admitted,
        "b3_restored_equal": pyr.b3_restored_equal,
    }


def _build_admitted_cells_b0_b3() -> tuple[tuple[int, str], ...]:
    """Build 7 distinct admitted native cells across B0..B3 (2 B0, 2 B1, 2 B2, 1 B3)."""
    b0_a = n.recurrent("cap-b0-a", n=2, spacing=6, scope="B0", scale=0)
    b0_b = n.recurrent("cap-b0-b", n=2, spacing=7, scope="B0", scale=0)
    k1 = max(b0_a.returns[-1].indices[-1], b0_b.returns[-1].indices[-1]) + 2
    b1_a = n.wave(
        tuple(
            n.fold(
                (b0_a, b0_b),
                n.certified(n.outer_trace((b0_a, b0_b), "cap-b1-a", j, "B1", 1, start_index=k1 + 5 * j), "outer", inner=(b0_a, b0_b)),
            )["outer"]
            for j in range(2)
        )
    )
    b1_b = n.wave(
        tuple(
            n.fold(
                (b0_a, b0_b),
                n.certified(n.outer_trace((b0_a, b0_b), "cap-b1-b", j, "B1", 1, start_index=k1 + 1 + 5 * j), "outer", inner=(b0_a, b0_b)),
            )["outer"]
            for j in range(2)
        )
    )
    k2 = max(b1_a.returns[-1].indices[-1], b1_b.returns[-1].indices[-1]) + 2
    b2_a = n.wave(
        tuple(
            n.fold(
                (b1_a, b1_b),
                n.certified(n.outer_trace((b1_a, b1_b), "cap-b2-a", j, "B2", 2, start_index=k2 + 5 * j), "outer", inner=(b1_a, b1_b)),
            )["outer"]
            for j in range(2)
        )
    )
    b2_b = n.wave(
        tuple(
            n.fold(
                (b1_a, b1_b),
                n.certified(n.outer_trace((b1_a, b1_b), "cap-b2-b", j, "B2", 2, start_index=k2 + 1 + 5 * j), "outer", inner=(b1_a, b1_b)),
            )["outer"]
            for j in range(2)
        )
    )
    k3 = max(b2_a.returns[-1].indices[-1], b2_b.returns[-1].indices[-1]) + 2
    b3_fold = n.fold(
        (b2_a, b2_b),
        n.certified(n.outer_trace((b2_a, b2_b), "cap-b3-top", 0, "B3", 3, start_index=k3), "outer", inner=(b2_a, b2_b)),
    )
    return (
        (b0_a.scale, b0_a.identity),
        (b0_b.scale, b0_b.identity),
        (b1_a.scale, b1_a.identity),
        (b1_b.scale, b1_b.identity),
        (b2_a.scale, b2_a.identity),
        (b2_b.scale, b2_b.identity),
        (b3_fold["outer"][0].scale, b3_fold["outer"][1].certificate_digest),
    )


def _bounded_cell_admit(cells: tuple[tuple[int, str], ...], capacity: int) -> tuple[tuple[int, str], ...]:
    """Deterministic capacity-bounded cell admission (retains up to `capacity` distinct cells)."""
    require(type(capacity) is int and capacity > 0, "positive integer cell capacity required")
    admitted_pool: list[tuple[int, str]] = []
    seen: set[str] = set()
    for sc, cid in cells:
        if cid in seen:
            continue
        if len(admitted_pool) < capacity:
            admitted_pool.append((sc, cid))
            seen.add(cid)
    return tuple(admitted_pool)


def density_reos(mutation: str | None = None) -> dict[str, object]:
    """Event-derived rational cell/window densities, REOS shadow prices, and passive-trace invariance.

    Every numerator is derived strictly from committed native records:
    - Net-current increments `delta_t` and unsigned channel-contribution transport `tau_t`
      from committed transition events (plus a simultaneous opposing-channel separation probe).
    - Reference reclosures (`bip`) from `outer_wave.returns[1:]` of a validated certified
      6-closure `n.wave` committing inside the 20-cut window (excluding origin creation).
    - Shedding surpluses from validated `n.SheddingRecord` objects bound to committed states
      and events inside the window via `a.shedding_bridge`.
    - Cell occupancy across two real capacity-bounded admission runs (`R^(1) in {4, 8}`) over
      7 admitted native B0..B3 cells.
    """
    require(
        mutation is None or (type(mutation) is str and mutation in _DENSITY_REOS_MUTATIONS),
        f"unknown density_reos mutation: {mutation!r}",
    )
    s, w, m, _base_inputs = a.context(peers=2, values=(1, -1))
    ids = tuple(x.identity for x in w.waves[1:])
    k0 = s.present.committed

    # 1. Execute 20 committed boundary cuts alternating operative +1 and -1 source channels
    inputs_20 = tuple(
        a.Input(k0 + step, available=(ids[0],) if step % 2 == 0 else (ids[1],))
        for step in range(20)
    )
    plain = a.execute(s, w, m, inputs_20, trace=False)
    traced = a.execute(s, w, m, inputs_20, trace=True)
    trace_equal = a.execution_bytes(plain) == a.execution_bytes(traced)
    require(trace_equal, "passive boundary observation mutated realized state or event bytes")

    if mutation == "unmatched_control":
        s_bad = replace(s, present=replace(s.present, pressure=Q(2)))
        a.matched(s, s_bad, w, w, m, m, inputs_20[:4], inputs_20[:4])

    # Extract per-cut net-current variation |delta_t| AND unsigned channel-contribution transport tau_t
    ev_cuts = tuple(int(ev["at"]) for ev in plain["events"])
    deltas: list[Fraction] = []
    chan_trans: list[Fraction] = []
    prev_j = Q(s.present.current)
    for ev in plain["events"]:
        cur_j = Q(ev["current"])
        deltas.append(cur_j - prev_j)
        chan_trans.append(sum((abs(Q(val)) for _src, val in ev["retained_terms"]), Q(0)))
        prev_j = cur_j

    # 2. Simultaneous opposing-channel separation probe (Finding 5):
    #    both +1 and -1 channels active together -> |delta_t| == 0 while sum |c_{t,j}| == 2!
    sim_inputs = tuple(a.Input(k0 + step, available=(ids[0], ids[1])) for step in range(2))
    sim_run = a.execute(s, w, m, sim_inputs, trace=False)
    sim_deltas: list[Fraction] = []
    sim_chan: list[Fraction] = []
    sim_prev_j = Q(s.present.current)
    for ev in sim_run["events"]:
        cur_j = Q(ev["current"])
        sim_deltas.append(cur_j - sim_prev_j)
        sim_chan.append(sum((abs(Q(val)) for _src, val in ev["retained_terms"]), Q(0)))
        sim_prev_j = cur_j
    sim_rho_trans_net = sum((abs(d) for d in sim_deltas), Q(0)) / Q(len(sim_deltas))
    sim_rho_trans_channel = sum(sim_chan, Q(0)) / Q(len(sim_chan))

    # 3. Real certified 6-closure outer wave over w.waves[:2] committing inside ev_cuts:
    #    occ 0 is origin creation (0 bips); occ 1..5 are 5 distinct later reclosures (bip = 5).
    inner_pair = (w.waves[0], w.waves[1])
    outer_folds = tuple(
        n.fold(
            inner_pair,
            n.certified(
                n.outer_trace(inner_pair, "window-outer", occ, "B1", 1, start_index=ev_cuts[3 * occ]),
                "outer",
                inner=inner_pair,
            ),
        )
        for occ in range(6)
    )
    outer_wave = n.wave(tuple(f["outer"] for f in outer_folds))
    require(n.validate_wave(outer_wave) and outer_wave.bip == 5, "derived outer wave must witness 5 distinct bips")
    reclosure_cuts = {t.indices[-1] for t in outer_wave.returns[1:]}
    require(reclosure_cuts <= set(ev_cuts), "reclosure commits must lie inside the committed window")

    # 4. Real validated SheddingRecords bound to committed states & events inside the final 10 cuts:
    #    states[10] (at ev_cuts[10], current=+1) -> outer_folds[4] (starts ev_cuts[12], ends ev_cuts[14]) -> shed at ev_cuts[15]
    #    states[14] (at ev_cuts[14], current=+1) -> outer_folds[5] (starts ev_cuts[15], ends ev_cuts[17]) -> shed at ev_cuts[18]
    shed_records: list[n.SheddingRecord] = []
    for st_idx, fold_idx, commit_idx in ((10, 4, 15), (14, 5, 18)):
        st_k = plain["states"][st_idx]
        ev_k = plain["events"][st_idx]
        br = a.shedding_bridge(st_k, ev_k)
        srec = n.shedding(
            outer_folds[fold_idx],
            st_k.present,
            br.closure_load,
            br.closure_cost,
            source_event_digest=br.source_event_digest,
            model_bridge=br.bridge_digest,
            committed=ev_cuts[commit_idx],
            route="exoshedding",
            target_scope=inner_pair[0].scope,
            target_scale=inner_pair[0].scale,
        )
        n.validate_shedding(outer_folds[fold_idx], srec)
        shed_records.append(srec)

    def window_densities(width: int) -> dict[str, Fraction]:
        require(type(width) is int and 1 <= width <= len(ev_cuts), "invalid boundary window width")
        win_cuts = set(ev_cuts[-width:])
        sub_d = deltas[-width:]
        sub_c = chan_trans[-width:]
        bips_in_w = sum(1 for cut in reclosure_cuts if cut in win_cuts)
        shed_in_w = sum((r.surplus for r in shed_records if r.committed in win_cuts), Q(0))
        return {
            "rho_flux": sum(sub_d, Q(0)) / Q(width),
            "rho_trans_net": sum((abs(d) for d in sub_d), Q(0)) / Q(width),
            "rho_trans_channel": sum(sub_c, Q(0)) / Q(width),
            "rho_bip": Q(bips_in_w, width),
            "rho_shed": shed_in_w / Q(width),
        }

    w10 = window_densities(10)
    w20 = window_densities(20)

    if mutation == "zero_control_variation":
        reos_price(w20["rho_bip"], w20["rho_bip"], 20, 20)

    # 5. Capacity-bounded occupancy runs R^(1) in {4, 8} over 7 admitted B0..B3 native cells
    pyramid_cells = _build_admitted_cells_b0_b3()
    pool_4 = _bounded_cell_admit(pyramid_cells, 4)
    pool_8 = _bounded_cell_admit(pyramid_cells, 8)
    n_cell_4 = len(pool_4)
    n_cell_8 = len(pool_8)
    rho_cell_4 = Q(n_cell_4, 4)
    rho_cell_8 = Q(n_cell_8, 8)
    rho_q4_8 = Q(n_cell_8, 16 * ((n_cell_8 + 15) // 16))
    require(rho_cell_4 <= Q(1) and rho_cell_8 <= Q(1), "scope-matched occupancy must not exceed 1")

    lambda_cap_4_8 = reos_price(rho_cell_4, rho_cell_8, 4, 8)
    lambda_win_bip_10_20 = reos_price(w10["rho_bip"], w20["rho_bip"], 10, 20)
    lambda_win_shed_10_20 = reos_price(w10["rho_shed"], w20["rho_shed"], 10, 20)

    return {
        "trace_equal": trace_equal,
        "observed_steps": len(ev_cuts),
        "derived_bips_total": outer_wave.bip,
        "derived_shed_records": len(shed_records),
        "n_cell_cap4": n_cell_4,
        "n_cell_cap8": n_cell_8,
        "rho_cell_4": rho_cell_4,
        "rho_cell_8": rho_cell_8,
        "rho_q4_8": rho_q4_8,
        "rho_flux_20": w20["rho_flux"],
        "rho_trans_net_20": w20["rho_trans_net"],
        "rho_trans_channel_20": w20["rho_trans_channel"],
        "sim_opposing_rho_trans_net": sim_rho_trans_net,
        "sim_opposing_rho_trans_channel": sim_rho_trans_channel,
        "rho_bip_10": w10["rho_bip"],
        "rho_bip_20": w20["rho_bip"],
        "rho_shed_10": w10["rho_shed"],
        "rho_shed_20": w20["rho_shed"],
        "lambda_cap_4_8": lambda_cap_4_8,
        "lambda_win_bip_10_20": lambda_win_bip_10_20,
        "lambda_win_shed_10_20": lambda_win_shed_10_20,
    }


def live_vs_playback() -> dict[str, object]:
    """Compare faithful replay equality and a matched common-world live-vs-tape replacement witness."""
    s0, w0, m, inputs = a.context()
    source = w0.waves[1]

    # Execute a shared common 1-cut neutral prefix before the return split
    prefix_inp = (a.Input(s0.present.committed, available=()),)
    prefix_run = a.execute(s0, w0, m, prefix_inp)
    s_pre = prefix_run["final"]
    next_inp = (a.Input(s_pre.present.committed, available=(source.identity,)),)

    action = a.Action(a.digest((w0.target, 13, Q(2), source.identity)), w0.target, 13, Q(2), source.identity)
    old = s0.retained[0].prior

    # Certified 4-traversal live return (y_live = 4, r = 2) vs certified 2-traversal fixed tape (y_play = 2, r = 0),
    # placed on disjoint non-overlapping intervals so both histories validate jointly in a single common World.
    live_trace = replace(
        n.trace("action:" + action.identity, occurrence=0, vertices=(0, 1, 3, 2, 0), dwell=2, turn=2, start_index=14),
        ancestor=action.identity,
    )
    play_trace = replace(
        n.trace("action:" + action.identity, occurrence=1, vertices=(0, 1, 0), dwell=0, turn=1, start_index=21),
        ancestor=action.identity,
    )
    live_cert = n.certify(live_trace)
    play_cert = n.certify(play_trace)
    require(
        set(live_trace.event_ids).isdisjoint(play_trace.event_ids),
        "live and playback return histories must carry disjoint event identities",
    )
    require(
        live_trace.indices[-1] < play_trace.indices[0],
        "live and playback return intervals must not overlap",
    )
    joint_reg = {
        live_cert.certificate_digest: live_cert,
        play_cert.certificate_digest: play_cert,
    }
    joint_wave = n.wave(((live_trace, live_cert, joint_reg), (play_trace, play_cert, joint_reg)))
    require(n.validate_wave(joint_wave), "joint live and playback return wave must validate")

    p_live = replace(old, action=action, action_return=live_trace, observed=Q(4), cross=(Q(2),), origin="action")
    p_play = replace(old, action=action, action_return=play_trace, observed=Q(2), cross=(Q(0),), origin="action")

    w_common = replace(w0, actions=(action,), prior_commitments=(a.digest(p_live), a.digest(p_play)))
    s_live = replace(s_pre, retained=(a.retain(p_live),))
    s_play = replace(s_pre, retained=(a.retain(p_play),))
    s_faithful = replace(s_pre, retained=(a.retain(p_play),))

    matched_pair = a.matched(s_live, s_play, w_common, w_common, m, m, next_inp, next_inp)
    require(matched_pair["effect"] is True, "matched live-vs-playback witness must diverge under common world")
    res_live = matched_pair["left"]
    res_play = matched_pair["right"]
    res_faithful = a.execute(s_faithful, w_common, m, next_inp)

    faithful_replay_equal = a.execution_bytes(res_faithful) == a.execution_bytes(res_play)
    require(faithful_replay_equal, "faithful replay of identical certified return must reproduce execution identically")

    ev_live = res_live["events"][0]
    ev_play = res_play["events"][0]

    return {
        "common_prefix_cut": s_pre.present.committed,
        "faithful_replay_equal": faithful_replay_equal,
        "matched_world_verified": True,
        "live_readout": Q(4),
        "playback_readout": Q(2),
        "live_residual": s_live.retained[0].value,
        "playback_residual": s_play.retained[0].value,
        "live_current": ev_live["current"],
        "playback_current": ev_play["current"],
        "live_edge": list(ev_live["edge"]),
        "playback_edge": list(ev_play["edge"]),
        "playback_diverges": (ev_live["edge"] != ev_play["edge"]) and (ev_live["current"] != ev_play["current"]),
    }


MEASURED_SLOT_900029_REUSE_PAIRS: tuple[tuple[int, int], ...] = (
    (50200, 30099),
    (50201, 30099),
    (50202, 30099),
    (50203, 30099),
    (50204, 30099),
    (50205, 30099),
    (50206, 30099),
    (50207, 30099),
)


def substituted_b1_descendant_control() -> dict[str, object]:
    """Return the M2-OCT-009 substitute waves and ancestry comparison prior to rejection."""
    pyr = _build_octave_pyramid()
    b0_a, b0_b = pyr.b0
    b1_wave, b1_peer = pyr.b1
    b2_wave, b2_peer = pyr.b2
    sub = _construct_substituted_b2_waves(b0_a, b0_b, b1_wave, b1_peer)
    sub["expected_descendants"] = {
        2: (b2_wave.identity, b2_peer.identity),
        1: (b1_wave.identity, b1_peer.identity),
        0: (b0_a.identity, b0_b.identity),
    }
    return sub


def lineage_slot_reuse_guard() -> dict[str, object]:
    """Prove sequential slot-ID reuse carries distinct ordered parent-pair motifs and keep recipient admission unobserved.

    Mirrors the single-lineage `900029` discipline in `AOD-Net`:
    - One top fold binds exact committed parent lineage (`b2-chain-main`, `b2-chain-peer`) with
      provenance digest `top_digest` and emits shedding surplus `1` with recipient admission unobserved.
    - Eight counterfactual runs assign the same sequential slot tag (`slot:900029`) to the eight
      previously measured ordered parent pairs `(50200, 30099)..(50207, 30099)`, extracting each
      ordered pair strictly from the certified bound `inner_waves` of each fold and confirming
      eight pairwise-distinct motifs and provenance digests all differing from `top_digest`.
    """
    pyr = _build_octave_pyramid()
    b0_a, b0_b = pyr.b0
    top_cert = pyr.b3_top_cert
    top_digest = top_cert.certificate_digest
    top_surplus = Q(pyr.b3_shedding.surplus)
    committed_top_parent_lineages = [w.lineage for w in top_cert.inner_waves]
    slot_tag = "slot:900029"

    shared_right = n.recurrent("30099", n=2, spacing=7, scope="B0", scale=0)
    require(n.validate_wave(shared_right), "shared right contact wave must validate")

    reuse_digests: list[str] = []
    reuse_parent_identities: list[tuple[str, str]] = []
    reuse_ordered_parent_pairs: list[list[int]] = []
    start_base = max(b0_a.returns[-1].indices[-1], b0_b.returns[-1].indices[-1], shared_right.returns[-1].indices[-1]) + 2
    for run_idx, (left_cid, right_cid) in enumerate(MEASURED_SLOT_900029_REUSE_PAIRS):
        require(right_cid == 30099, "expected shared right contact 30099")
        left_w = n.recurrent(str(left_cid), n=2, spacing=5 + run_idx, scope="B0", scale=0)
        require(n.validate_wave(left_w), "left reuse contact wave must validate")
        pair = (left_w, shared_right)
        k_start = max(start_base, left_w.returns[-1].indices[-1] + 2)
        alt_outer = n.certified(
            n.outer_trace(pair, f"reuse-slot-run-{run_idx}", 0, "B1", 1, start_index=k_start),
            "outer",
            inner=pair,
        )
        alt_fold = n.fold(pair, alt_outer)
        cert = alt_fold["outer"][1]
        d = cert.certificate_digest
        require(d != top_digest, "reused slot fold must not collide with top fold provenance digest")
        bound_pair = [int(w.lineage) for w in cert.inner_waves]
        reuse_digests.append(d)
        reuse_parent_identities.append(tuple(w.identity for w in cert.inner_waves))
        reuse_ordered_parent_pairs.append(bound_pair)

    require(len(set(reuse_digests)) == 8, "all eight slot-reuse runs must yield distinct provenance digests")
    require(len(set(reuse_parent_identities)) == 8, "all eight slot-reuse runs must carry distinct parent pairs")

    observed_upward_recipients = 0
    require(top_surplus > Q(0) and observed_upward_recipients == 0, "emitted surplus has unobserved recipient admission")

    return {
        "shared_slot_tag": slot_tag,
        "top_fold_scale": pyr.b3_top_trace.scale,
        "committed_top_parent_lineages": committed_top_parent_lineages,
        "reuse_ordered_parent_pairs": reuse_ordered_parent_pairs,
        "reuse_run_count": len(reuse_digests),
        "distinct_reuse_digests": len(set(reuse_digests)),
        "distinct_reuse_parent_pairs": len(set(reuse_parent_identities)),
        "all_reuse_differ_from_top": all(d != top_digest for d in reuse_digests),
        "slot_tag_alone_identifies_lineage": False,
        "emitted_shedding_surplus": top_surplus,
        "observed_upward_recipient_count": observed_upward_recipients,
        "recipient_admission_status": "unobserved",
    }


def _reject_json_float(token: str) -> NoReturn:
    """Reject IEEE-754 floats, NaN, and Infinity literals in JSON payloads."""
    raise AdmissionError(f"JSON float or non-finite literal forbidden: {token!r}")


def _loads_zero_float(text: str) -> object:
    """Parse JSON strictly rejecting floats, NaN, and Infinity."""
    require(type(text) is str, "JSON input must be str")
    return json.loads(
        text,
        parse_float=_reject_json_float,
        parse_constant=_reject_json_float,
    )


def _strict_json_equal(left: object, right: object) -> bool:
    """Recursive type-strict equality rejecting bool/int or int/float coercions."""
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        if set(left.keys()) != set(right.keys()):
            return False
        return all(_strict_json_equal(left[k], right[k]) for k in left)
    if isinstance(left, (list, tuple)):
        return len(left) == len(right) and all(
            _strict_json_equal(a_item, b_item) for a_item, b_item in zip(left, right)
        )
    return left == right


def run_case(op: str, args: dict[str, object]) -> dict[str, object]:
    require(isinstance(args, dict), f"inputs must be a JSON object for {op!r}")
    if op == "octave_ladder":
        extra = sorted(set(args.keys()) - {"mutation"})
        require(not extra, f"unexpected arguments for octave_ladder: {extra}")
        return octave_ladder(args.get("mutation"))  # type: ignore[arg-type]
    if op == "density_reos":
        extra = sorted(set(args.keys()) - {"mutation"})
        require(not extra, f"unexpected arguments for density_reos: {extra}")
        return density_reos(args.get("mutation"))  # type: ignore[arg-type]
    if op == "live_vs_playback":
        require(not args, f"unexpected arguments for live_vs_playback: {sorted(args.keys())}")
        return live_vs_playback()
    if op == "lineage_slot_reuse_guard":
        require(not args, f"unexpected arguments for lineage_slot_reuse_guard: {sorted(args.keys())}")
        return lineage_slot_reuse_guard()
    raise AdmissionError(f"unknown octave/REOS fixture operation: {op}")


def execute_row(row: dict[str, object]) -> dict[str, object]:
    try:
        require(isinstance(row, dict), "fixture row must be a JSON object")
        op = row.get("operation")
        require(type(op) is str and bool(op), f"invalid fixture operation: {op!r}")
        inputs = row.get("inputs")
        require(isinstance(inputs, dict), f"fixture inputs must be a JSON object for {op!r}")
        value = a.encode(run_case(op, inputs))
        verdict = "PASS"
        error = None
    except (AdmissionError, ValueError) as exc:
        value = None
        verdict = "REJECT"
        error = str(exc)
    expected_verdict = row.get("expected_verdict")
    expected_matched = (
        type(expected_verdict) is str
        and verdict == expected_verdict
        and (verdict == "REJECT" or _strict_json_equal(value, row.get("expected_exact")))
    )
    return {
        "fixture_id": row["fixture_id"],
        "verdict": verdict,
        "actual": value,
        "error": error,
        "input_digest": a.digest(row["inputs"]),
        "expected_matched": expected_matched,
    }


def load_case_rows(
    path: Path,
    *,
    expected_source_sha: str | None = None,
) -> list[dict[str, object]]:
    """Load JSONL fixture rows rejecting floats/NaN/Infinity and verifying per-row source_sha256."""
    rows: list[dict[str, object]] = []
    for idx, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        row = _loads_zero_float(line)
        require(isinstance(row, dict), f"JSONL row {idx} must be a JSON object")
        if expected_source_sha is not None:
            row_sha = row.get("source_sha256")
            require(
                type(row_sha) is str and row_sha == expected_source_sha,
                f"row {row.get('fixture_id', idx)} source_sha256 mismatch: "
                f"got {row_sha!r} expected {expected_source_sha!r}",
            )
        rows.append(row)
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-data", action="store_true")
    parser.add_argument("--data", type=Path, default=None)
    args = parser.parse_args(argv)
    path = (
        args.data
        if args.data is not None
        else Path(__file__).resolve().parents[1] / "data/awareness/awareness_octave_reos_cases.jsonl"
    )
    live_script_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    rows = load_case_rows(path, expected_source_sha=live_script_sha)
    results = [execute_row(row) for row in rows]
    print(
        json.dumps(
            {
                "source_sha256": live_script_sha,
                "results": results,
            },
            indent=2,
        )
    )
    return 0 if all(item["expected_matched"] for item in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
