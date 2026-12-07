"""Exact finite-law evaluator for contract ``aod.markov.fixture.v1``.

Zero imports or file reads of ``dec/``, ``worked/``, ``fixtures/``, or native outputs.
All arithmetic uses exact integers and SymPy ``Rational`` / ``Matrix`` over ``QQ``.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
import hashlib
import itertools
import json
import math
import re
from typing import Any

from sympy import Matrix, Rational

CONTRACT_V1 = "aod.markov.fixture.v1"
CONTRACT_FULL_STATE_V1 = "aod.markov.full_state.v1"
EVIDENCE_KIND_EXACT = "declared_finite_exact"

_STRICT_RATIONAL_RE = re.compile(r"^(?:0|-?[1-9][0-9]*(?:/[1-9][0-9]*)?)$")

_EXPECTED_TOP_KEYS = frozenset({"r05_q4", "r07_current"})
_EXPECTED_Q4_KEYS = frozenset(
    {
        "model",
        "axes",
        "origin_vertex",
        "initial_incoming_axis",
        "path_law",
        "window_steps",
        "observable",
        "shell_order",
        "cases",
    }
)
_EXPECTED_Q4_CASES_ORDER = (
    ("incoming_axis_memory", "exclude immediate reversal"),
    ("immediate_reversal_control", "allow immediate reversal"),
)
_EXPECTED_CURRENT_KEYS = frozenset(
    {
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
    }
)
_EXPECTED_CARRIERS = frozenset({"proton", "neutron", "electron"})
_EXPECTED_RINGS_ORDER = (
    ("1H", ["proton", "electron"]),
    ("2H", ["proton", "neutron", "electron"]),
    ("3H", ["proton", "neutron", "neutron", "electron"]),
)


def _unique_object_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    obj: dict[str, Any] = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate JSON object key: {key!r}")
        obj[key] = value
    return obj


def _reject_float(token: str) -> Any:
    raise ValueError(f"floating-point JSON literal is not permitted: {token!r}")


def _reject_constant(token: str) -> Any:
    raise ValueError(f"non-finite JSON constant is not permitted: {token!r}")


def _parse_strict_json_bytes(raw_bytes: bytes) -> dict[str, Any]:
    if not isinstance(raw_bytes, bytes):
        raise TypeError(f"setup_bytes must be bytes, got {type(raw_bytes).__name__}")
    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"setup_bytes is not valid UTF-8: {exc}") from exc
    if text.startswith("\ufeff"):
        raise ValueError("UTF-8 BOM is not permitted in setup_bytes")
    try:
        parsed = json.loads(
            text,
            object_pairs_hook=_unique_object_pairs,
            parse_float=_reject_float,
            parse_constant=_reject_constant,
        )
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON syntax: {exc}") from exc
    if not isinstance(parsed, dict):
        raise ValueError(f"$: expected JSON object, got {type(parsed).__name__}")
    return parsed


def _req_dict(
    value: Any,
    path: str,
    expected_keys: frozenset[str],
) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected JSON object, got {type(value).__name__}")
    actual_keys = set(value.keys())
    missing = sorted(expected_keys - actual_keys)
    extra = sorted(actual_keys - expected_keys)
    if missing or extra:
        parts: list[str] = []
        if missing:
            parts.append(f"missing={missing}")
        if extra:
            parts.append(f"unexpected={extra}")
        raise ValueError(f"{path}: invalid object fields ({', '.join(parts)})")
    return value


def _req_strict_int(value: Any, path: str) -> int:
    if type(value) is not int:
        raise ValueError(f"{path}: expected strict integer, got {type(value).__name__}")
    return value


def _req_str(value: Any, path: str, expected: str | None = None) -> str:
    if type(value) is not str:
        raise ValueError(f"{path}: expected string, got {type(value).__name__}")
    if expected is not None and value != expected:
        raise ValueError(f"{path}: unsupported declaration {value!r} (expected {expected!r})")
    return value


def _parse_strict_rational_str(value: Any, path: str) -> Rational:
    raw = _req_str(value, path)
    if not _STRICT_RATIONAL_RE.match(raw):
        raise ValueError(f"{path}: invalid canonical rational string {raw!r}")
    if "/" in raw:
        num_s, den_s = raw.split("/", 1)
        num_i = int(num_s)
        den_i = int(den_s)
        if den_i <= 1 or math.gcd(abs(num_i), den_i) != 1:
            raise ValueError(f"{path}: non-reduced rational string {raw!r}")
        return Rational(num_i, den_i)
    return Rational(int(raw), 1)


def format_rational(value: Rational) -> str:
    if not isinstance(value, Rational):
        raise TypeError(f"expected SymPy Rational, got {type(value).__name__}")
    p = int(value.p)
    q = int(value.q)
    if q <= 0:
        raise ValueError(f"invalid Rational denominator: {q}")
    if p == 0:
        return "0"
    if q == 1:
        return str(p)
    return f"{p}/{q}"


def _hamming_weight_q4(vertex: int) -> int:
    if type(vertex) is not int or vertex < 0 or vertex > 15:
        raise ValueError(f"Q4 vertex out of range 0..15: {vertex!r}")
    return (vertex & 1) + ((vertex >> 1) & 1) + ((vertex >> 2) & 1) + ((vertex >> 3) & 1)


def _admissible_q4_axes(
    axes: tuple[int, ...],
    previous_axis: int | None,
    *,
    exclude_reversal: bool,
) -> tuple[int, ...]:
    if not exclude_reversal or previous_axis is None:
        return axes
    return tuple(ax for ax in axes if ax != previous_axis)


def _q4_positive_excludes_reversal() -> bool:
    """Hook returning True for the positive non-reversing Q4 case (fault-injectable in tests)."""
    return True


def _enumerate_q4_paths(
    origin_vertex: int,
    axes: tuple[int, ...],
    steps: int,
    shell_order: tuple[int, ...],
    *,
    exclude_reversal: bool,
) -> tuple[int, list[dict[str, Any]], list[Rational], list[dict[str, Any]], list[Rational]]:
    if steps < 1:
        raise ValueError(f"Q4 window steps must be >= 1, got {steps}")
    _hamming_weight_q4(origin_vertex)

    # Exact 64-state ((vertex, incoming_axis) in 16 x 4) Fraction dynamic programming: O(64 * |axes| * steps).
    adm0 = _admissible_q4_axes(axes, None, exclude_reversal=exclude_reversal)
    if not adm0:
        raise ValueError("empty admissible axis set during Q4 enumeration")
    init_prob = Fraction(1, len(adm0))
    counts_by_state: dict[tuple[int, int], int] = {
        (v, ax): 0 for v in range(16) for ax in range(4)
    }
    frac_by_state: dict[tuple[int, int], Fraction] = {
        (v, ax): Fraction(0, 1) for v in range(16) for ax in range(4)
    }
    for ax in adm0:
        nxt_v = origin_vertex ^ (1 << ax)
        counts_by_state[(nxt_v, ax)] += 1
        frac_by_state[(nxt_v, ax)] += init_prob

    if steps > 1:
        transitions: dict[tuple[int, int], tuple[tuple[tuple[int, int], ...], Fraction]] = {}
        for v in range(16):
            for prev_ax in axes:
                adm = _admissible_q4_axes(axes, prev_ax, exclude_reversal=exclude_reversal)
                if adm:
                    transitions[(v, prev_ax)] = (
                        tuple((v ^ (1 << ax), ax) for ax in adm),
                        Fraction(1, len(adm)),
                    )
        for _ in range(1, steps):
            next_counts: dict[tuple[int, int], int] = {
                (v, ax): 0 for v in range(16) for ax in range(4)
            }
            next_fracs: dict[tuple[int, int], Fraction] = {
                (v, ax): Fraction(0, 1) for v in range(16) for ax in range(4)
            }
            for state_key, cnt in counts_by_state.items():
                if cnt == 0:
                    continue
                if state_key not in transitions:
                    raise ValueError("empty admissible axis set during Q4 enumeration")
                dst_keys, bp = transitions[state_key]
                step_mass = frac_by_state[state_key] * bp
                for dst_key in dst_keys:
                    next_counts[dst_key] += cnt
                    next_fracs[dst_key] += step_mass
            counts_by_state = next_counts
            frac_by_state = next_fracs

    total_paths = sum(counts_by_state.values())
    counts_by_shell: dict[int, int] = {shell: 0 for shell in shell_order}
    fracs_by_shell: dict[int, Fraction] = {shell: Fraction(0, 1) for shell in shell_order}
    for (vertex, last_axis), cnt in counts_by_state.items():
        f_mass = frac_by_state[(vertex, last_axis)]
        if cnt == 0 and f_mass == 0:
            continue
        shell = _hamming_weight_q4(vertex)
        if shell not in counts_by_shell:
            raise ValueError(f"endpoint Hamming weight {shell} missing from shell_order")
        counts_by_shell[shell] += cnt
        fracs_by_shell[shell] += f_mass

    if sum(counts_by_shell.values()) != total_paths:
        raise RuntimeError("Q4 path multiplicity conservation check failed")
    if sum(fracs_by_shell.values(), Fraction(0, 1)) != Fraction(1, 1):
        raise RuntimeError("Q4 path probability normalization check failed")

    full_states: list[dict[str, Any]] = []
    full_masses: list[Rational] = []
    for v in range(16):
        sh = _hamming_weight_q4(v)
        for ax in range(4):
            sc = counts_by_state[(v, ax)]
            sf = frac_by_state[(v, ax)]
            if sf != Fraction(sc, total_paths):
                raise RuntimeError(f"Q4 equiprobable mass mismatch at state ({v}, {ax})")
            sm = Rational(sf.numerator, sf.denominator)
            full_masses.append(sm)
            full_states.append(
                {
                    "vertex": v,
                    "incoming_axis": ax,
                    "shell": sh,
                    "count": sc,
                    "mass": format_rational(sm),
                }
            )

    bins: list[dict[str, Any]] = []
    ordered_masses: list[Rational] = []
    for shell in shell_order:
        cnt = counts_by_shell[shell]
        sf = fracs_by_shell[shell]
        if sf != Fraction(cnt, total_paths):
            raise RuntimeError(f"Q4 equiprobable mass mismatch in shell {shell}")
        mass = Rational(sf.numerator, sf.denominator)
        ordered_masses.append(mass)
        bins.append(
            {
                "label": shell,
                "count": cnt,
                "mass": format_rational(mass),
            }
        )
    return total_paths, bins, ordered_masses, full_states, full_masses


def _build_q4_directed_edge_matrix(
    axes: tuple[int, ...] = (0, 1, 2, 3),
    *,
    exclude_reversal: bool,
) -> Matrix:
    """Construct the 64x64 row-stochastic matrix on (vertex in 0..15, incoming_axis in 0..3) over QQ."""
    rows: list[list[Rational]] = [
        [Rational(0, 1) for _ in range(64)] for _ in range(64)
    ]
    for vertex in range(16):
        for inc_axis in range(4):
            src_idx = 4 * vertex + inc_axis
            if inc_axis not in axes:
                rows[src_idx][src_idx] = Rational(1, 1)
                continue
            admissible = _admissible_q4_axes(axes, inc_axis, exclude_reversal=exclude_reversal)
            if not admissible:
                raise ValueError("empty admissible axis set in 64-edge matrix")
            step_prob = Rational(1, len(admissible))
            for nxt_axis in admissible:
                nxt_vertex = vertex ^ (1 << nxt_axis)
                dst_idx = 4 * nxt_vertex + nxt_axis
                rows[src_idx][dst_idx] += step_prob
    mat = Matrix(rows)
    for row_idx in range(64):
        row_sum = sum(mat.row(row_idx), Rational(0, 1))
        if row_sum != Rational(1, 1):
            raise RuntimeError(f"64-edge Q4 matrix row {row_idx} is not stochastic: sum={row_sum}")
    return mat


def _propagate_q4_edge64_shells(
    origin_vertex: int,
    axes: tuple[int, ...],
    max_step: int,
    shell_order: tuple[int, ...],
    *,
    exclude_reversal: bool,
) -> tuple[dict[int, list[Rational]], dict[int, list[Rational]]]:
    if max_step < 1:
        raise ValueError(f"max_step must be >= 1, got {max_step}")
    if not axes:
        raise ValueError("empty admissible axis set in 64-edge matrix")
    sparse_rows: list[tuple[tuple[int, ...], Fraction]] = []
    for vertex in range(16):
        for inc_axis in range(4):
            src_idx = 4 * vertex + inc_axis
            if inc_axis not in axes:
                sparse_rows.append(((src_idx,), Fraction(1, 1)))
                continue
            admissible = _admissible_q4_axes(axes, inc_axis, exclude_reversal=exclude_reversal)
            if not admissible:
                raise ValueError("empty admissible axis set in 64-edge matrix")
            step_prob = Fraction(1, len(admissible))
            dsts = tuple(4 * (vertex ^ (1 << nxt_ax)) + nxt_ax for nxt_ax in admissible)
            if step_prob * len(dsts) != Fraction(1, 1):
                raise RuntimeError("64-edge Q4 matrix row is not stochastic")
            sparse_rows.append((dsts, step_prob))

    vec = [Fraction(0, 1) for _ in range(64)]
    init_prob = Fraction(1, len(axes))
    for axis in axes:
        first_vertex = origin_vertex ^ (1 << axis)
        vec[4 * first_vertex + axis] = init_prob
    if sum(vec, Fraction(0, 1)) != Fraction(1, 1):
        raise RuntimeError("initial 64-edge Q4 vector does not sum to 1")

    laws_by_step: dict[int, list[Rational]] = {}
    full_by_step: dict[int, list[Rational]] = {}
    for step in range(1, max_step + 1):
        if step > 1:
            next_vec = [Fraction(0, 1) for _ in range(64)]
            for src_idx, mass in enumerate(vec):
                if mass == 0:
                    continue
                dsts, step_prob = sparse_rows[src_idx]
                contrib = mass * step_prob
                for dst_idx in dsts:
                    next_vec[dst_idx] += contrib
            vec = next_vec
        full_by_step[step] = [Rational(f.numerator, f.denominator) for f in vec]
        by_shell: dict[int, Fraction] = {shell: Fraction(0, 1) for shell in shell_order}
        for vertex in range(16):
            shell = _hamming_weight_q4(vertex)
            v_mass = sum((vec[4 * vertex + ax] for ax in range(4)), Fraction(0, 1))
            if shell in by_shell:
                by_shell[shell] += v_mass
        if sum(by_shell.values(), Fraction(0, 1)) != Fraction(1, 1):
            raise RuntimeError(f"64-edge Q4 shell law at step {step} does not sum to 1")
        ordered = [Rational(by_shell[shell].numerator, by_shell[shell].denominator) for shell in shell_order]
        laws_by_step[step] = ordered
    return laws_by_step, full_by_step


def _integer_dp_q4_shells(
    origin_vertex: int,
    axes: tuple[int, ...],
    max_step: int,
    shell_order: tuple[int, ...],
    *,
    exclude_reversal: bool,
) -> dict[int, list[Rational]]:
    counts: Counter[tuple[int, int | None]] = Counter({(origin_vertex, None): 1})
    laws: dict[int, list[Rational]] = {}
    for step in range(1, max_step + 1):
        nxt: Counter[tuple[int, int | None]] = Counter()
        for (vertex, prev_axis), mult in counts.items():
            for axis in _admissible_q4_axes(axes, prev_axis, exclude_reversal=exclude_reversal):
                nxt[(vertex ^ (1 << axis), axis)] += mult
        counts = nxt
        total = sum(counts.values())
        by_shell = {shell: 0 for shell in shell_order}
        for (vertex, _), mult in counts.items():
            by_shell[_hamming_weight_q4(vertex)] += mult
        laws[step] = [Rational(by_shell[shell], total) for shell in shell_order]
    return laws


def _compute_adjacent_step_tv(
    shell_laws: dict[int, list[Rational]],
    steps_to_check: tuple[int, ...],
    shell_order: tuple[int, ...],
) -> list[dict[str, Any]]:
    stationary_by_shell = {
        shell: Rational(math.comb(4, shell), 16) for shell in range(5)
    }
    stationary = [stationary_by_shell[shell] for shell in shell_order]
    if sum(stationary, Rational(0, 1)) != Rational(1, 1):
        raise RuntimeError("Q4 stationary shell distribution does not sum to 1")

    records: list[dict[str, Any]] = []
    for step in steps_to_check:
        law_t = shell_laws[step]
        law_t1 = shell_laws[step + 1]
        avg = [(a + b) * Rational(1, 2) for a, b in zip(law_t, law_t1, strict=True)]
        if sum(avg, Rational(0, 1)) != Rational(1, 1):
            raise RuntimeError(f"adjacent-step Q4 average at step {step} does not sum to 1")
        tv = sum((abs(val - st) for val, st in zip(avg, stationary, strict=True)), Rational(0, 1)) * Rational(1, 2)
        records.append({"step": step, "value": format_rational(tv)})
    return records


def _solve_current_ring(
    isotope: str,
    carriers: list[str],
    duration_by_carrier: dict[str, int],
    sign_masses: dict[int, Rational],
) -> dict[str, Any]:
    n = len(carriers)
    if n < 2:
        raise ValueError(f"$.r07_current.rings.{isotope}: ring must contain at least 2 carriers")
    if n > 20:
        raise ValueError(
            f"$.r07_current.rings.{isotope}: carrier count {n} exceeds bounded exact enumeration limit 20"
        )
    durations = [duration_by_carrier[name] for name in carriers]
    offsets = [
        durations[i] * (durations[i] + durations[(i - 1) % n])
        for i in range(n)
    ]
    active = [offsets[i] < offsets[(i + 1) % n] for i in range(n)]

    total_paths = 1 << n
    counts_by_current: dict[int, int] = {}
    masses_by_current: dict[int, Rational] = {}
    for signs in itertools.product((-1, 1), repeat=n):
        path_mass = Rational(1, 1)
        endpoint = 0
        for idx, sign_v in enumerate(signs):
            path_mass *= sign_masses[sign_v]
            if active[idx]:
                endpoint += -sign_v * durations[idx]
        counts_by_current[endpoint] = counts_by_current.get(endpoint, 0) + 1
        masses_by_current[endpoint] = masses_by_current.get(endpoint, Rational(0, 1)) + path_mass

    sorted_labels = sorted(counts_by_current.keys())
    if sum(counts_by_current.values()) != total_paths:
        raise RuntimeError(f"current/{isotope}: total orientation paths mismatch")
    if sum(masses_by_current.values(), Rational(0, 1)) != Rational(1, 1):
        raise RuntimeError(f"current/{isotope}: probability mass does not sum to 1")

    is_equiprobable = (
        sign_masses[-1] == Rational(1, 2) and sign_masses[1] == Rational(1, 2)
    )
    bins: list[dict[str, Any]] = []
    mean = Rational(0, 1)
    for label in sorted_labels:
        cnt = counts_by_current[label]
        mass = masses_by_current[label]
        if is_equiprobable and mass != Rational(cnt, total_paths):
            raise RuntimeError(f"current/{isotope}: equiprobable mass mismatch at {label}")
        mean += Rational(label, 1) * mass
        bins.append(
            {
                "label": label,
                "count": cnt,
                "mass": format_rational(mass),
            }
        )

    variance = sum(
        (((Rational(label, 1) - mean) ** 2) * masses_by_current[label] for label in sorted_labels),
        Rational(0, 1),
    )
    return {
        "case": f"current/{isotope}",
        "total_paths": total_paths,
        "bins": bins,
        "mean": format_rational(mean),
        "variance": format_rational(variance),
    }


def _validate_setup_v1(
    doc: dict[str, Any],
    *,
    strict_fixture_v1: bool = True,
) -> tuple[dict[str, Any], dict[str, Any]]:
    _req_dict(doc, "$", _EXPECTED_TOP_KEYS)

    q4_raw = _req_dict(doc["r05_q4"], "$.r05_q4", _EXPECTED_Q4_KEYS)
    _req_str(q4_raw["model"], "$.r05_q4.model", "four-bit cube with single-axis flips")

    axes_raw = q4_raw["axes"]
    if not isinstance(axes_raw, list):
        raise ValueError(f"$.r05_q4.axes: expected list, got {type(axes_raw).__name__}")
    axes: list[int] = []
    seen_axes: set[int] = set()
    for idx, item in enumerate(axes_raw):
        ax_i = _req_strict_int(item, f"$.r05_q4.axes[{idx}]")
        if ax_i < 0 or ax_i > 3:
            raise ValueError(f"$.r05_q4.axes[{idx}]: bit axis out of range 0..3: {ax_i}")
        if ax_i in seen_axes:
            raise ValueError(f"$.r05_q4.axes: duplicate axis {ax_i}")
        seen_axes.add(ax_i)
        axes.append(ax_i)
    if strict_fixture_v1 and axes != [0, 1, 2, 3]:
        raise ValueError(f"$.r05_q4.axes: expected [0, 1, 2, 3], got {axes!r}")
    if len(axes) < 2:
        raise ValueError("$.r05_q4.axes: at least 2 distinct axes are required")

    origin_vertex = _req_strict_int(q4_raw["origin_vertex"], "$.r05_q4.origin_vertex")
    if origin_vertex < 0 or origin_vertex > 15:
        raise ValueError(f"$.r05_q4.origin_vertex: must be in 0..15, got {origin_vertex}")

    if q4_raw["initial_incoming_axis"] is not None:
        raise ValueError(
            f"$.r05_q4.initial_incoming_axis: expected null, got {q4_raw['initial_incoming_axis']!r}"
        )

    _req_str(
        q4_raw["path_law"],
        "$.r05_q4.path_law",
        "uniform over admissible axes at every step",
    )

    win_raw = q4_raw["window_steps"]
    if not isinstance(win_raw, list) or len(win_raw) != 2:
        raise ValueError("$.r05_q4.window_steps: expected 2-element integer list [0, 4]")
    win_start = _req_strict_int(win_raw[0], "$.r05_q4.window_steps[0]")
    win_end = _req_strict_int(win_raw[1], "$.r05_q4.window_steps[1]")
    if win_start != 0 or win_end <= 0 or win_end > 10_000:
        raise ValueError(f"$.r05_q4.window_steps: invalid window [{win_start}, {win_end}]")
    if strict_fixture_v1 and win_end != 4:
        raise ValueError(
            f"$.r05_q4.window_steps: contract {CONTRACT_V1} requires 4 moves [0, 4], got [{win_start}, {win_end}]"
        )

    _req_str(
        q4_raw["observable"],
        "$.r05_q4.observable",
        "Hamming weight of the final vertex",
    )

    shells_raw = q4_raw["shell_order"]
    if not isinstance(shells_raw, list):
        raise ValueError(f"$.r05_q4.shell_order: expected list, got {type(shells_raw).__name__}")
    if len(shells_raw) != 5:
        raise ValueError("$.r05_q4.shell_order: expected 5 shell labels")
    shells: list[int] = []
    seen_shells: set[int] = set()
    for idx, item in enumerate(shells_raw):
        sh_i = _req_strict_int(item, f"$.r05_q4.shell_order[{idx}]")
        if sh_i < 0 or sh_i > 4:
            raise ValueError(f"$.r05_q4.shell_order[{idx}]: invalid shell {sh_i}")
        if sh_i in seen_shells:
            raise ValueError(f"$.r05_q4.shell_order: duplicate shell {sh_i}")
        seen_shells.add(sh_i)
        shells.append(sh_i)
    if strict_fixture_v1 and shells != [0, 1, 2, 3, 4]:
        raise ValueError(f"$.r05_q4.shell_order: expected [0, 1, 2, 3, 4], got {shells!r}")

    expected_case_keys = tuple(name for name, _ in _EXPECTED_Q4_CASES_ORDER)
    cases_raw = _req_dict(
        q4_raw["cases"],
        "$.r05_q4.cases",
        frozenset(expected_case_keys),
    )
    for case_name, expected_law in _EXPECTED_Q4_CASES_ORDER:
        _req_str(cases_raw[case_name], f"$.r05_q4.cases.{case_name}", expected_law)

    cur_raw = _req_dict(doc["r07_current"], "$.r07_current", _EXPECTED_CURRENT_KEYS)
    _req_str(
        cur_raw["model"],
        "$.r07_current.model",
        "conditional coupled-preparation first round",
    )
    _req_str(cur_raw["support"], "$.r07_current.support", "ordered cyclic ring")
    if _req_strict_int(cur_raw["initial_orientation_response"], "$.r07_current.initial_orientation_response") != 0:
        raise ValueError("$.r07_current.initial_orientation_response: expected 0")
    if _req_strict_int(cur_raw["initial_reflection_memory"], "$.r07_current.initial_reflection_memory") != 0:
        raise ValueError("$.r07_current.initial_reflection_memory: expected 0")
    _req_str(
        cur_raw["orientation_law"],
        "$.r07_current.orientation_law",
        "independent signs on the carriers",
    )

    sm_raw = _req_dict(cur_raw["sign_masses"], "$.r07_current.sign_masses", frozenset({"-1", "+1"}))
    mass_neg = _parse_strict_rational_str(sm_raw["-1"], "$.r07_current.sign_masses['-1']")
    mass_pos = _parse_strict_rational_str(sm_raw["+1"], "$.r07_current.sign_masses['+1']")
    if mass_neg < 0 or mass_pos < 0:
        raise ValueError("$.r07_current.sign_masses: negative sign mass is not permitted")
    if mass_neg + mass_pos != Rational(1, 1):
        raise ValueError(
            f"$.r07_current.sign_masses: sign masses must sum to 1, got {format_rational(mass_neg + mass_pos)}"
        )
    if strict_fixture_v1 and (mass_neg != Rational(1, 2) or mass_pos != Rational(1, 2)):
        raise ValueError(
            f"$.r07_current.sign_masses: contract {CONTRACT_V1} requires equiprobable ('1/2', '1/2')"
        )

    _req_str(cur_raw["commit_offset"], "$.r07_current.commit_offset", "r[i] * (r[i] + r[previous])")
    _req_str(
        cur_raw["boundary"],
        "$.r07_current.boundary",
        "post-formation oriented contacts at the prepared outer closure",
    )
    _req_str(
        cur_raw["window"],
        "$.r07_current.window",
        "end of formation through the first outer commit",
    )
    _req_str(
        cur_raw["observable"],
        "$.r07_current.observable",
        "sum -sign[i] * r[i] where offset[i] < offset[next]",
    )

    dur_val_raw = cur_raw["duration_by_carrier"]
    if strict_fixture_v1:
        dur_raw = _req_dict(dur_val_raw, "$.r07_current.duration_by_carrier", _EXPECTED_CARRIERS)
    else:
        if not isinstance(dur_val_raw, dict):
            raise ValueError(
                f"$.r07_current.duration_by_carrier: expected JSON object, got {type(dur_val_raw).__name__}"
            )
        if not dur_val_raw:
            raise ValueError("$.r07_current.duration_by_carrier: must be non-empty")
        dur_raw = dur_val_raw
    durations: dict[str, int] = {}
    for carrier_name, raw_dval in dur_raw.items():
        dur_val = _req_strict_int(
            raw_dval,
            f"$.r07_current.duration_by_carrier.{carrier_name}",
        )
        if dur_val <= 0:
            raise ValueError(
                f"$.r07_current.duration_by_carrier.{carrier_name}: duration must be positive, got {dur_val}"
            )
        durations[carrier_name] = dur_val

    validated_rings: list[tuple[str, list[str]]] = []
    if strict_fixture_v1:
        expected_ring_keys = tuple(iso for iso, _ in _EXPECTED_RINGS_ORDER)
        rings_raw = _req_dict(
            cur_raw["rings"],
            "$.r07_current.rings",
            frozenset(expected_ring_keys),
        )
        for isotope, expected_carriers in _EXPECTED_RINGS_ORDER:
            ring_val = rings_raw[isotope]
            if not isinstance(ring_val, list):
                raise ValueError(f"$.r07_current.rings.{isotope}: expected list of carrier names")
            carrier_list = [
                _req_str(cname, f"$.r07_current.rings.{isotope}[{idx}]")
                for idx, cname in enumerate(ring_val)
            ]
            for cname in carrier_list:
                if cname not in durations:
                    raise ValueError(f"$.r07_current.rings.{isotope}: unknown carrier {cname!r}")
            if carrier_list != expected_carriers:
                raise ValueError(
                    f"$.r07_current.rings.{isotope}: expected neutral carrier order {expected_carriers}, got {carrier_list}"
                )
            validated_rings.append((isotope, carrier_list))
    else:
        rings_val_raw = cur_raw["rings"]
        if not isinstance(rings_val_raw, dict):
            raise ValueError(
                f"$.r07_current.rings: expected JSON object, got {type(rings_val_raw).__name__}"
            )
        if not rings_val_raw:
            raise ValueError("$.r07_current.rings: must be non-empty")
        key_set = set(rings_val_raw.keys())
        if key_set == {"1H", "2H", "3H"}:
            ordered_keys = ["1H", "2H", "3H"]
        else:
            ordered_keys = sorted(key_set)
        for isotope in ordered_keys:
            ring_val = rings_val_raw[isotope]
            if not isinstance(ring_val, list):
                raise ValueError(f"$.r07_current.rings.{isotope}: expected list of carrier names")
            carrier_list = [
                _req_str(cname, f"$.r07_current.rings.{isotope}[{idx}]")
                for idx, cname in enumerate(ring_val)
            ]
            for cname in carrier_list:
                if cname not in durations:
                    raise ValueError(f"$.r07_current.rings.{isotope}: unknown carrier {cname!r}")
            if len(carrier_list) < 2:
                raise ValueError(
                    f"$.r07_current.rings.{isotope}: ring must contain at least 2 carriers"
                )
            if len(carrier_list) > 20:
                raise ValueError(
                    f"$.r07_current.rings.{isotope}: carrier count {len(carrier_list)} exceeds bounded exact enumeration limit 20"
                )
            validated_rings.append((isotope, carrier_list))

    q4_cfg = {
        "origin_vertex": origin_vertex,
        "axes": tuple(axes),
        "steps": win_end,
        "shell_order": tuple(shells),
    }
    cur_cfg = {
        "durations": durations,
        "sign_masses": {-1: mass_neg, 1: mass_pos},
        "rings": validated_rings,
    }
    return q4_cfg, cur_cfg


def exact(
    setup_bytes: bytes,
    *,
    contract: str = CONTRACT_V1,
    include_full_states: bool = False,
) -> dict[str, Any]:
    """Evaluate a neutral setup declaration and emit an exact ``aod.markov.fixture.v1`` dict."""
    if type(contract) is not str or contract not in (CONTRACT_V1, CONTRACT_FULL_STATE_V1):
        raise ValueError(
            f"unsupported contract {contract!r} (expected {CONTRACT_V1!r} or {CONTRACT_FULL_STATE_V1!r})"
        )
    if type(include_full_states) is not bool:
        raise TypeError("include_full_states must be bool")
    if not isinstance(setup_bytes, bytes):
        raise TypeError(f"setup_bytes must be raw bytes, got {type(setup_bytes).__name__}")

    strict_v1 = contract == CONTRACT_V1
    emit_full = include_full_states or (contract == CONTRACT_FULL_STATE_V1)

    # Hash original bytes before any decoding or normalization.
    setup_sha256 = hashlib.sha256(setup_bytes).hexdigest()
    doc = _parse_strict_json_bytes(setup_bytes)
    q4_cfg, cur_cfg = _validate_setup_v1(doc, strict_fixture_v1=strict_v1)

    origin_vertex: int = q4_cfg["origin_vertex"]
    axes: tuple[int, ...] = q4_cfg["axes"]
    steps: int = q4_cfg["steps"]
    shell_order: tuple[int, ...] = q4_cfg["shell_order"]

    pos_exclude = _q4_positive_excludes_reversal()

    # 1. Exact 64-state DP over Q4 for both cases.
    mem_total, mem_bins, mem_masses, mem_full_states, mem_full_masses = _enumerate_q4_paths(
        origin_vertex, axes, steps, shell_order, exclude_reversal=pos_exclude
    )
    rev_total, rev_bins, rev_masses, rev_full_states, rev_full_masses = _enumerate_q4_paths(
        origin_vertex, axes, steps, shell_order, exclude_reversal=False
    )

    # 2. Independent cross-verification via 64-directed-edge (16 vertices x 4 incoming axes)
    #    row-stochastic propagation, extended through max(steps, 11) for adjacent-step TV.
    max_tv_horizon = max(steps, 11)
    edge64_mem_laws, edge64_mem_full = _propagate_q4_edge64_shells(
        origin_vertex, axes, max_tv_horizon, shell_order, exclude_reversal=pos_exclude
    )
    edge64_rev_laws, edge64_rev_full = _propagate_q4_edge64_shells(
        origin_vertex, axes, steps, shell_order, exclude_reversal=False
    )
    if edge64_mem_laws[steps] != mem_masses or edge64_mem_full[steps] != mem_full_masses:
        raise RuntimeError(
            "Q4 incoming_axis_memory mismatch between path enumeration and 64-edge QQ matrix"
        )
    if edge64_rev_laws[steps] != rev_masses or edge64_rev_full[steps] != rev_full_masses:
        raise RuntimeError(
            "Q4 immediate_reversal_control mismatch between path enumeration and 64-edge QQ matrix"
        )

    dp_mem_laws = _integer_dp_q4_shells(
        origin_vertex, axes, max_tv_horizon, shell_order, exclude_reversal=pos_exclude
    )
    for horizon in range(1, max_tv_horizon + 1):
        if dp_mem_laws[horizon] != edge64_mem_laws[horizon]:
            raise RuntimeError(f"Q4 step-{horizon} mismatch between integer DP and 64-edge QQ matrix")

    tv_records = _compute_adjacent_step_tv(edge64_mem_laws, (4, 10), shell_order)

    # 3. Exact cyclic-ring post-formation contact current enumeration for 1H, 2H, 3H.
    mem_case: dict[str, Any] = {
        "case": "q4/incoming_axis_memory",
        "total_paths": mem_total,
    }
    if emit_full:
        mem_case["reachable_states"] = sum(1 for st in mem_full_states if st["count"] > 0)
        mem_case["full_states"] = mem_full_states
    mem_case["bins"] = mem_bins

    rev_case: dict[str, Any] = {
        "case": "q4/immediate_reversal_control",
        "total_paths": rev_total,
    }
    if emit_full:
        rev_case["reachable_states"] = sum(1 for st in rev_full_states if st["count"] > 0)
        rev_case["full_states"] = rev_full_states
    rev_case["bins"] = rev_bins

    cases_out: list[dict[str, Any]] = [mem_case, rev_case]
    for isotope, carrier_list in cur_cfg["rings"]:
        cases_out.append(
            _solve_current_ring(
                isotope,
                carrier_list,
                cur_cfg["durations"],
                cur_cfg["sign_masses"],
            )
        )

    return {
        "contract": contract,
        "evidence_kind": EVIDENCE_KIND_EXACT,
        "setup_sha256": setup_sha256,
        "cases": cases_out,
        "q4_memory_adjacent_step_tv": tv_records,
    }
