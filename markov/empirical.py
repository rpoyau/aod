"""Disjoint train/held-out Markov transition-count estimator and evaluator.

Enforces lineage/history isolation between training and held-out splits, preserves
unsmoothed integer exposure and transition counts, uses type-preserving collision-free
canonical JSON state keys, assigns undefined status with empty ``{}`` transition masses
to unvisited state rows, and validates full count/mass consistency on both production
and reread.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

from sympy import Rational

from .exact_v1 import (
    _parse_strict_rational_str,
    _reject_constant,
    _reject_float,
    _unique_object_pairs,
    format_rational,
)

EVIDENCE_KIND_EMPIRICAL = "trace_estimated_kernel"
EMPIRICAL_CONTRACT_V1 = "aod.markov.empirical.v1"


def _contains_bool(value: Any) -> bool:
    if type(value) is bool:
        return True
    if isinstance(value, (list, tuple)):
        return any(_contains_bool(item) for item in value)
    return False


def _normalize_state_value(state: Any, path: str, *, allow_bool: bool) -> Any:
    if type(state) is int:
        return state
    if type(state) is bool:
        if not allow_bool:
            raise ValueError(
                f"{path}: boolean state {state!r} is not permitted unless bool is declared in state_space"
            )
        return state
    if type(state) is str:
        if not state:
            raise ValueError(f"{path}: state string must be non-empty")
        return state
    if isinstance(state, (list, tuple)) and len(state) > 0:
        return [
            _normalize_state_value(item, f"{path}[{idx}]", allow_bool=allow_bool)
            for idx, item in enumerate(state)
        ]
    raise ValueError(f"{path}: unsupported state representation {type(state).__name__}")


def _canonical_state_key(state: Any, path: str, *, allow_bool: bool = True) -> str:
    norm = _normalize_state_value(state, path, allow_bool=allow_bool)
    return json.dumps(norm, separators=(",", ":"), ensure_ascii=True)


def _validate_canonical_state_key_str(key: Any, path: str) -> str:
    if type(key) is not str or not key:
        raise ValueError(f"{path}: expected non-empty canonical state key string, got {type(key).__name__}")
    try:
        parsed = json.loads(
            key,
            object_pairs_hook=_unique_object_pairs,
            parse_float=_reject_float,
            parse_constant=_reject_constant,
        )
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid canonical JSON state key {key!r}: {exc}") from exc
    recanon = _canonical_state_key(parsed, path, allow_bool=True)
    if recanon != key:
        raise ValueError(f"{path}: non-canonical state key {key!r} (expected {recanon!r})")
    return key


def _validate_history_list(
    histories: Any,
    split_name: str,
    declared_states: set[str] | None,
    *,
    allow_bool: bool,
) -> list[dict[str, Any]]:
    if not isinstance(histories, list) or len(histories) == 0:
        raise ValueError(f"{split_name}: expected non-empty list of trajectory records")
    seen_ids: set[str] = set()
    normalized: list[dict[str, Any]] = []
    for idx, raw in enumerate(histories):
        path = f"{split_name}[{idx}]"
        if not isinstance(raw, dict):
            raise ValueError(f"{path}: expected trajectory object, got {type(raw).__name__}")
        hid = raw.get("history_id")
        if type(hid) is not str or not hid:
            raise ValueError(f"{path}.history_id: expected non-empty string")
        if hid in seen_ids:
            raise ValueError(f"{split_name}: duplicate history_id {hid!r}")
        seen_ids.add(hid)

        lineage_id = raw.get("lineage_id", hid)
        if type(lineage_id) is not str or not lineage_id:
            raise ValueError(f"{path}.lineage_id: expected non-empty string")

        run_id = raw.get("run_id", lineage_id)
        if type(run_id) is not str or not run_id:
            raise ValueError(f"{path}.run_id: expected non-empty string")

        window = raw.get("window")
        norm_window: tuple[int, int] | None = None
        if window is not None:
            if (
                not isinstance(window, (list, tuple))
                or len(window) != 2
                or type(window[0]) is not int
                or type(window[1]) is not int
                or window[0] > window[1]
            ):
                raise ValueError(f"{path}.window: expected [start_cut, end_cut] integers with start <= end")
            norm_window = (window[0], window[1])

        states_raw = raw.get("states")
        if not isinstance(states_raw, (list, tuple)) or len(states_raw) < 2:
            raise ValueError(f"{path}.states: expected ordered state sequence of length >= 2")
        states = [
            _canonical_state_key(st, f"{path}.states[{s_idx}]", allow_bool=allow_bool)
            for s_idx, st in enumerate(states_raw)
        ]
        if declared_states is not None:
            for s_idx, st in enumerate(states):
                if st not in declared_states:
                    raise ValueError(
                        f"{path}.states[{s_idx}]: state {st!r} (from {states_raw[s_idx]!r}) "
                        "is outside declared state_space"
                    )

        canonical_payload = json.dumps(
            {
                "history_id": hid,
                "lineage_id": lineage_id,
                "run_id": run_id,
                "window": list(norm_window) if norm_window is not None else None,
                "states": states,
            },
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
        ).encode("utf-8")
        digest = hashlib.sha256(canonical_payload).hexdigest()
        seq_digest = hashlib.sha256(
            json.dumps(states, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
        ).hexdigest()

        normalized.append(
            {
                "history_id": hid,
                "lineage_id": lineage_id,
                "run_id": run_id,
                "window": norm_window,
                "states": states,
                "record_sha256": digest,
                "sequence_sha256": seq_digest,
            }
        )
    return normalized


def estimate_kernel_and_evaluate(
    train_histories: list[dict[str, Any]],
    held_out_histories: list[dict[str, Any]],
    *,
    state_space: list[Any] | tuple[Any, ...] | None = None,
    projection: str = "identity",
    smoothing: str = "none",
    manufactured_rows: dict[Any, Any] | None = None,
) -> dict[str, Any]:
    """Estimate an unsmoothed empirical transition kernel from ``train_histories``
    and evaluate next-event predictive residuals on disjoint ``held_out_histories``.

    - Preserves runtime types and component boundaries in canonical JSON state keys.
    - Rejects any shared ``history_id``, ``lineage_id``, or ``run_id`` across train and held-out.
    - Rejects any attempt to smooth/fabricate transition probabilities on unvisited rows.
    - Emits ``status="undefined"`` with empty ``transition_masses={}`` for zero-exposure rows.
    """
    if type(projection) is not str or not projection:
        raise ValueError("projection must be a non-empty string")
    if type(smoothing) is not str or smoothing != "none":
        raise ValueError(
            f"smoothing={smoothing!r} is not permitted: unvisited rows must remain 'undefined' "
            "and unsmoothed counts must be preserved"
        )
    if manufactured_rows:
        raise ValueError(
            f"manufactured_rows is not permitted: cannot manufacture unobserved state rows {sorted(map(str, manufactured_rows))}"
        )

    ordered_states: list[str] = []
    declared_set: set[str] | None = None
    allow_bool = False
    if state_space is not None:
        if not isinstance(state_space, (list, tuple)) or len(state_space) == 0:
            raise ValueError("state_space must be a non-empty sequence when provided")
        allow_bool = any(_contains_bool(st) for st in state_space)
        declared_set = set()
        for idx, st in enumerate(state_space):
            key = _canonical_state_key(st, f"state_space[{idx}]", allow_bool=True)
            if key in declared_set:
                raise ValueError(f"state_space: duplicate canonical state key {key!r}")
            declared_set.add(key)
            ordered_states.append(key)

    train_norm = _validate_history_list(
        train_histories, "train_histories", declared_set, allow_bool=allow_bool
    )
    held_norm = _validate_history_list(
        held_out_histories, "held_out_histories", declared_set, allow_bool=allow_bool
    )

    # Enforce strict train/held-out lineage and history isolation.
    train_hids = {h["history_id"] for h in train_norm}
    held_hids = {h["history_id"] for h in held_norm}
    shared_hids = sorted(train_hids & held_hids)
    if shared_hids:
        raise ValueError(f"train/held-out history_id leakage detected: {shared_hids}")

    train_lineages = {h["lineage_id"] for h in train_norm}
    held_lineages = {h["lineage_id"] for h in held_norm}
    shared_lineages = sorted(train_lineages & held_lineages)
    if shared_lineages:
        raise ValueError(f"train/held-out lineage_id leakage detected: {shared_lineages}")

    train_runs = {h["run_id"] for h in train_norm}
    held_runs = {h["run_id"] for h in held_norm}
    shared_runs = sorted(train_runs & held_runs)
    if shared_runs:
        raise ValueError(f"train/held-out run_id leakage detected: {shared_runs}")

    if declared_set is None:
        seen_auto: set[str] = set()
        for rec in (*train_norm, *held_norm):
            for st in rec["states"]:
                if st not in seen_auto:
                    seen_auto.add(st)
                    ordered_states.append(st)

    # Count training exposures and transitions ONLY from train_norm.
    train_exposure: dict[str, int] = {st: 0 for st in ordered_states}
    train_trans: dict[str, dict[str, int]] = {
        st: {dst: 0 for dst in ordered_states} for st in ordered_states
    }
    total_train_transitions = 0
    for rec in train_norm:
        seq = rec["states"]
        for src, dst in zip(seq[:-1], seq[1:], strict=True):
            train_exposure[src] += 1
            train_trans[src][dst] += 1
            total_train_transitions += 1

    state_rows: dict[str, Any] = {}
    train_probs: dict[str, dict[str, Rational] | None] = {}
    for st in ordered_states:
        exp_n = train_exposure[st]
        nonzero_counts = {
            dst: cnt for dst, cnt in train_trans[st].items() if cnt > 0
        }
        unobserved_targets = [
            dst for dst, cnt in train_trans[st].items() if cnt == 0
        ]
        if exp_n == 0:
            train_probs[st] = None
            state_rows[st] = {
                "state": st,
                "status": "undefined",
                "exposure_count": 0,
                "transition_counts": {},
                "unobserved_transitions": list(ordered_states),
                "transition_masses": {},
            }
        else:
            probs = {dst: Rational(cnt, exp_n) for dst, cnt in train_trans[st].items()}
            if sum(probs.values(), Rational(0, 1)) != Rational(1, 1):
                raise RuntimeError(f"empirical row {st!r} does not sum to 1")
            train_probs[st] = probs
            state_rows[st] = {
                "state": st,
                "status": "supported",
                "exposure_count": exp_n,
                "transition_counts": nonzero_counts,
                "unobserved_transitions": unobserved_targets,
                "transition_masses": {
                    dst: format_rational(probs[dst])
                    for dst in ordered_states
                    if train_trans[st][dst] > 0
                },
            }

    # Evaluate next-event predictions on disjoint complete held-out histories.
    held_exposure: dict[str, int] = {st: 0 for st in ordered_states}
    held_trans: dict[str, dict[str, int]] = {
        st: {dst: 0 for dst in ordered_states} for st in ordered_states
    }
    total_held_transitions = 0
    supported_held_transitions = 0
    undefined_held_transitions = 0
    brier_losses: list[Rational] = []
    encountered_undefined_states: set[str] = set()

    for rec in held_norm:
        seq = rec["states"]
        for src, dst in zip(seq[:-1], seq[1:], strict=True):
            held_exposure[src] += 1
            held_trans[src][dst] += 1
            total_held_transitions += 1
            row_p = train_probs[src]
            if row_p is None:
                undefined_held_transitions += 1
                encountered_undefined_states.add(src)
            else:
                supported_held_transitions += 1
                # Multiclass Brier loss on next-event indicator: sum_k (I(dst==k) - p_k)^2.
                step_loss = sum(
                    (
                        ((Rational(1, 1) if k == dst else Rational(0, 1)) - row_p[k]) ** 2
                        for k in ordered_states
                    ),
                    Rational(0, 1),
                )
                brier_losses.append(step_loss)

    per_state_eval: dict[str, Any] = {}
    for st in ordered_states:
        n_tr = train_exposure[st]
        n_ho = held_exposure[st]
        nonzero_ho = {dst: cnt for dst, cnt in held_trans[st].items() if cnt > 0}
        if n_tr == 0:
            per_state_eval[st] = {
                "state": st,
                "row_status": "undefined",
                "train_exposure_count": 0,
                "held_out_exposure_count": n_ho,
                "held_out_transition_counts": nonzero_ho,
                "tv_residual": "undefined",
                "max_sampling_variance_bound": "undefined",
            }
        elif n_ho == 0:
            per_state_eval[st] = {
                "state": st,
                "row_status": "supported",
                "train_exposure_count": n_tr,
                "held_out_exposure_count": 0,
                "held_out_transition_counts": {},
                "tv_residual": "undefined",
                "max_sampling_variance_bound": format_rational(Rational(1, 4 * n_tr)),
            }
        else:
            row_p = train_probs[st]
            if row_p is None:
                raise RuntimeError("unexpected None row_p on supported state")
            tv_res = (
                sum(
                    (
                        abs(Rational(held_trans[st][dst], n_ho) - row_p[dst])
                        for dst in ordered_states
                    ),
                    Rational(0, 1),
                )
                * Rational(1, 2)
            )
            # Worst-case Bernoulli coordinate difference variance bound 1/(4*n_tr) + 1/(4*n_ho).
            var_bound = Rational(1, 4 * n_tr) + Rational(1, 4 * n_ho)
            per_state_eval[st] = {
                "state": st,
                "row_status": "supported",
                "train_exposure_count": n_tr,
                "held_out_exposure_count": n_ho,
                "held_out_transition_counts": nonzero_ho,
                "tv_residual": format_rational(tv_res),
                "max_sampling_variance_bound": format_rational(var_bound),
            }

    if supported_held_transitions > 0:
        mean_brier = sum(brier_losses, Rational(0, 1)) * Rational(1, supported_held_transitions)
        if supported_held_transitions > 1:
            brier_var = sum(
                ((loss - mean_brier) ** 2 for loss in brier_losses),
                Rational(0, 1),
            ) * Rational(1, supported_held_transitions * (supported_held_transitions - 1))
            brier_var_str = format_rational(brier_var)
        else:
            brier_var_str = "undefined"
        mean_brier_str = format_rational(mean_brier)
    else:
        mean_brier_str = "undefined"
        brier_var_str = "undefined"

    record = {
        "contract": EMPIRICAL_CONTRACT_V1,
        "evidence_kind": EVIDENCE_KIND_EMPIRICAL,
        "projection": projection,
        "smoothing": "none",
        "uncertainty_assumptions": (
            "Conditional independent multinomial transitions per supported state row; "
            "unsmoothed counts preserved; zero-exposure rows remain undefined."
        ),
        "state_space": ordered_states,
        "train_summary": {
            "history_ids": [h["history_id"] for h in train_norm],
            "lineage_ids": sorted(train_lineages),
            "history_sha256": {h["history_id"]: h["record_sha256"] for h in train_norm},
            "total_transitions": total_train_transitions,
        },
        "held_out_summary": {
            "history_ids": [h["history_id"] for h in held_norm],
            "lineage_ids": sorted(held_lineages),
            "history_sha256": {h["history_id"]: h["record_sha256"] for h in held_norm},
            "total_transitions": total_held_transitions,
        },
        "state_rows": state_rows,
        "held_out_evaluation": {
            "supported_transitions": supported_held_transitions,
            "undefined_row_transitions": undefined_held_transitions,
            "encountered_undefined_states": sorted(encountered_undefined_states),
            "mean_brier_loss_supported": mean_brier_str,
            "brier_mean_variance_estimate": brier_var_str,
            "per_state": per_state_eval,
        },
    }
    validate_estimated_kernel_record(record)
    return record


def sample_variance_denominator(trajectories: int) -> int:
    """Return exact integer sample-variance denominator ``n * (n - 1)`` without fixed-width overflow."""
    if type(trajectories) is not int or trajectories <= 1:
        raise ValueError(
            f"sample_variance_denominator requires trajectories >= 2 int, got {trajectories!r}"
        )
    return trajectories * (trajectories - 1)


def _validate_steps_times_trajectories(
    obj: dict[str, Any],
    path: str,
    total_transitions: int,
    *,
    required: bool,
) -> None:
    has_steps = "steps" in obj
    has_traj = "trajectories" in obj
    if not required and not has_steps and not has_traj:
        return
    steps = obj.get("steps")
    traj = obj.get("trajectories")
    if type(steps) is not int or steps <= 0:
        raise ValueError(f"{path}.steps: must be positive integer, got {steps!r}")
    if type(traj) is not int or traj <= 0:
        raise ValueError(f"{path}.trajectories: must be positive integer, got {traj!r}")
    expected_total = steps * traj
    if total_transitions != expected_total:
        raise ValueError(
            f"{path}: total_transitions ({total_transitions}) != steps * trajectories ({steps} * {traj} = {expected_total})"
        )
    if "sample_variance_denominator" in obj:
        denom = obj.get("sample_variance_denominator")
        if type(denom) is not int or denom <= 0:
            raise ValueError(f"{path}.sample_variance_denominator: must be positive integer")
        expected_denom = sample_variance_denominator(traj)
        if denom != expected_denom:
            raise ValueError(
                f"{path}.sample_variance_denominator: got {denom}, expected trajectories * (trajectories - 1) = {expected_denom}"
            )


def validate_estimated_kernel_record(record: dict[str, Any]) -> None:
    """Validate an estimated-kernel record on production and reread.

    Enforces:
    - Canonical, collision-free declared ``state_space`` with no duplicates;
    - Disjoint train/held-out ``history_ids`` and ``lineage_ids`` on split records,
      or non-empty ``run_id``, ``held_out_evaluation == False``, and
      ``total_transitions == steps * trajectories`` on single-run records;
    - Every row key and destination key in ``transition_counts`` and ``transition_masses``
      belongs to ``state_space``;
    - Strict non-negative integer counts (rejecting ``bool``) summing to ``exposure_count``;
    - ``exposure_count == 0`` => ``status == "undefined"``, ``transition_counts == {}``,
      and ``transition_masses == {}`` (never fabricated ``0`` mass);
    - ``exposure_count > 0`` => ``status == "supported"``, ``set(transition_masses.keys())
      == set(transition_counts.keys())``, exact canonical ``Rational`` masses in ``[0, 1]``,
      ``sum(masses) == 1``, and ``Rational(transition_masses[dst]) ==
      Rational(transition_counts[dst], exposure_count)``.
    """
    if not isinstance(record, dict):
        raise ValueError("estimated kernel record must be a JSON object")
    if record.get("contract") != EMPIRICAL_CONTRACT_V1:
        raise ValueError(
            f"invalid contract {record.get('contract')!r} (expected {EMPIRICAL_CONTRACT_V1!r})"
        )
    if record.get("evidence_kind") != EVIDENCE_KIND_EMPIRICAL:
        raise ValueError(
            f"invalid evidence_kind {record.get('evidence_kind')!r} (expected {EVIDENCE_KIND_EMPIRICAL!r})"
        )
    if record.get("smoothing") != "none":
        raise ValueError(f"unsupported smoothing {record.get('smoothing')!r}")

    if "run_id" in record:
        rid = record.get("run_id")
        if type(rid) is not str or not rid.strip():
            raise ValueError("$.run_id: expected non-empty string")

    state_space_raw = record.get("state_space")
    if not isinstance(state_space_raw, list) or len(state_space_raw) == 0:
        raise ValueError("state_space must be a non-empty list of canonical state keys")
    state_space: list[str] = []
    state_space_set: set[str] = set()
    for idx, raw_key in enumerate(state_space_raw):
        key = _validate_canonical_state_key_str(raw_key, f"state_space[{idx}]")
        if key in state_space_set:
            raise ValueError(f"state_space: duplicate canonical state key {key!r}")
        state_space_set.add(key)
        state_space.append(key)

    rows = record.get("state_rows")
    if not isinstance(rows, dict) or not rows:
        raise ValueError("state_rows must be a non-empty object")

    extra_rows = sorted(set(rows.keys()) - state_space_set)
    missing_rows = sorted(state_space_set - set(rows.keys()))
    if extra_rows or missing_rows:
        raise ValueError(
            f"state_rows keys must match declared state_space (missing={missing_rows}, unexpected={extra_rows})"
        )

    total_row_exposure = 0
    row_exposure_by_state: dict[str, int] = {}
    train_probs_by_state: dict[str, dict[str, Rational]] = {}

    for st, row in rows.items():
        if st not in state_space_set:
            raise ValueError(f"state_rows[{st!r}]: row key outside declared state_space")
        if not isinstance(row, dict):
            raise ValueError(f"state_rows[{st!r}] must be an object")
        if row.get("state") != st:
            raise ValueError(
                f"state_rows[{st!r}].state mismatch: got {row.get('state')!r}, expected {st!r}"
            )

        exp_n = row.get("exposure_count")
        if type(exp_n) is not int or exp_n < 0:
            raise ValueError(f"state_rows[{st!r}].exposure_count must be a non-negative int")
        total_row_exposure += exp_n
        row_exposure_by_state[st] = exp_n

        t_counts = row.get("transition_counts")
        if not isinstance(t_counts, dict):
            raise ValueError(f"state_rows[{st!r}].transition_counts must be an object")
        count_sum = 0
        for dst, cnt in t_counts.items():
            if dst not in state_space_set:
                raise ValueError(
                    f"state_rows[{st!r}].transition_counts[{dst!r}]: target state outside declared state_space"
                )
            if type(cnt) is not int or cnt < 0:
                raise ValueError(
                    f"state_rows[{st!r}].transition_counts[{dst!r}] must be a strict non-negative int"
                )
            count_sum += cnt

        if count_sum != exp_n:
            raise ValueError(
                f"state_rows[{st!r}]: exposure_count={exp_n} disagrees with sum(transition_counts)={count_sum}"
            )

        t_masses = row.get("transition_masses")
        unobserved = row.get("unobserved_transitions")
        if unobserved is not None:
            if not isinstance(unobserved, list):
                raise ValueError(f"state_rows[{st!r}].unobserved_transitions must be a list")
            for u_idx, u_dst in enumerate(unobserved):
                if type(u_dst) is not str or u_dst not in state_space_set:
                    raise ValueError(
                        f"state_rows[{st!r}].unobserved_transitions[{u_idx}]: target {u_dst!r} outside state_space"
                    )

        if exp_n == 0:
            if row.get("status") != "undefined":
                raise ValueError(
                    f"state_rows[{st!r}]: unvisited state row (exposure_count=0) must have status='undefined'"
                )
            if t_counts != {}:
                raise ValueError(
                    f"state_rows[{st!r}]: unvisited state row must have empty transition_counts {{}}"
                )
            if not isinstance(t_masses, dict) or len(t_masses) != 0:
                raise ValueError(
                    f"state_rows[{st!r}]: unvisited state row (exposure_count=0) must have empty transition_masses {{}}"
                )
            if unobserved is not None and unobserved != state_space:
                raise ValueError(
                    f"state_rows[{st!r}]: unvisited state row unobserved_transitions must equal state_space"
                )
        else:
            if row.get("status") != "supported":
                raise ValueError(
                    f"state_rows[{st!r}]: visited state row (exposure_count={exp_n}) must have status='supported'"
                )
            if not isinstance(t_masses, dict) or len(t_masses) == 0:
                raise ValueError(
                    f"state_rows[{st!r}]: visited state row must report non-empty transition_masses dict"
                )
            for dst in t_masses:
                if dst not in state_space_set:
                    raise ValueError(
                        f"state_rows[{st!r}].transition_masses[{dst!r}]: target state outside declared state_space"
                    )
            if set(t_masses.keys()) != set(t_counts.keys()):
                raise ValueError(
                    f"state_rows[{st!r}]: transition_masses keys {sorted(t_masses.keys())} "
                    f"disagree with transition_counts keys {sorted(t_counts.keys())}"
                )
            mass_sum = Rational(0, 1)
            row_probs: dict[str, Rational] = {}
            for dst, m_str in t_masses.items():
                m_val = _parse_strict_rational_str(
                    m_str, f"state_rows[{st!r}].transition_masses[{dst!r}]"
                )
                if m_val < Rational(0, 1) or m_val > Rational(1, 1):
                    raise ValueError(
                        f"state_rows[{st!r}].transition_masses[{dst!r}]: probability mass {m_str!r} outside [0, 1]"
                    )
                expected_mass = Rational(t_counts[dst], exp_n)
                if m_val != expected_mass:
                    raise ValueError(
                        f"state_rows[{st!r}].transition_masses[{dst!r}]: mass {m_str!r} disagrees with "
                        f"count/exposure {t_counts[dst]}/{exp_n} ({format_rational(expected_mass)})"
                    )
                mass_sum += m_val
                row_probs[dst] = m_val
            if mass_sum != Rational(1, 1):
                raise ValueError(
                    f"state_rows[{st!r}]: transition_masses sum to {format_rational(mass_sum)} != 1"
                )
            train_probs_by_state[st] = row_probs
            if unobserved is not None:
                expected_unobs = [s for s in state_space if t_counts.get(s, 0) == 0]
                if unobserved != expected_unobs:
                    raise ValueError(
                        f"state_rows[{st!r}].unobserved_transitions mismatch: got {unobserved}, expected {expected_unobs}"
                    )

    has_split_summaries = ("train_summary" in record) or ("held_out_summary" in record)
    if has_split_summaries:
        tr_sum = record.get("train_summary")
        ho_sum = record.get("held_out_summary")
        if not isinstance(tr_sum, dict) or not isinstance(ho_sum, dict):
            raise ValueError("train_summary and held_out_summary must be JSON objects")
        tr_hids = tr_sum.get("history_ids")
        ho_hids = ho_sum.get("history_ids")
        if (
            not isinstance(tr_hids, list)
            or not tr_hids
            or not isinstance(ho_hids, list)
            or not ho_hids
            or any(type(s) is not str or not s.strip() for s in (*tr_hids, *ho_hids))
        ):
            raise ValueError("train_summary.history_ids and held_out_summary.history_ids must be non-empty string lists")
        tr_lins = tr_sum.get("lineage_ids")
        ho_lins = ho_sum.get("lineage_ids")
        if (
            not isinstance(tr_lins, list)
            or not tr_lins
            or not isinstance(ho_lins, list)
            or not ho_lins
            or any(type(s) is not str or not s.strip() for s in (*tr_lins, *ho_lins))
        ):
            raise ValueError("train_summary.lineage_ids and held_out_summary.lineage_ids must be non-empty string lists")

        overlap_hids = set(tr_hids) & set(ho_hids)
        if overlap_hids:
            raise ValueError(f"record contains leaked history_ids: {sorted(overlap_hids)}")
        overlap_lin = set(tr_lins) & set(ho_lins)
        if overlap_lin:
            raise ValueError(f"record contains leaked lineage_ids: {sorted(overlap_lin)}")

        tr_tot = tr_sum.get("total_transitions")
        if type(tr_tot) is not int or tr_tot < 0:
            raise ValueError("$.train_summary.total_transitions must be a non-negative int")
        if tr_tot != total_row_exposure:
            raise ValueError(
                f"$.train_summary.total_transitions ({tr_tot}) disagrees with sum(exposure_count) ({total_row_exposure})"
            )
        _validate_steps_times_trajectories(tr_sum, "$.train_summary", tr_tot, required=False)
        _validate_steps_times_trajectories(record, "$", tr_tot, required=False)

        ho_tot = ho_sum.get("total_transitions")
        if type(ho_tot) is not int or ho_tot < 0:
            raise ValueError("$.held_out_summary.total_transitions must be a non-negative int")
        _validate_steps_times_trajectories(ho_sum, "$.held_out_summary", ho_tot, required=False)

        ho_eval = record.get("held_out_evaluation")
        if not isinstance(ho_eval, dict):
            raise ValueError("$.held_out_evaluation must be a JSON object on split empirical records")
        sup_tr = ho_eval.get("supported_transitions")
        und_tr = ho_eval.get("undefined_row_transitions")
        if type(sup_tr) is not int or sup_tr < 0 or type(und_tr) is not int or und_tr < 0:
            raise ValueError("$.held_out_evaluation transition counts must be non-negative ints")
        if sup_tr + und_tr != ho_tot:
            raise ValueError(
                f"$.held_out_evaluation: supported_transitions ({sup_tr}) + undefined_row_transitions ({und_tr}) != held_out_summary.total_transitions ({ho_tot})"
            )
        enc_und = ho_eval.get("encountered_undefined_states")
        if not isinstance(enc_und, list) or any(type(s) is not str for s in enc_und):
            raise ValueError(
                "$.held_out_evaluation.encountered_undefined_states must be a list of strings"
            )
        mb_str = ho_eval.get("mean_brier_loss_supported")
        if type(mb_str) is not str:
            raise ValueError("$.held_out_evaluation.mean_brier_loss_supported must be a string")
        bv_str = ho_eval.get("brier_mean_variance_estimate")
        if type(bv_str) is not str:
            raise ValueError("$.held_out_evaluation.brier_mean_variance_estimate must be a string")

        per_st = ho_eval.get("per_state")
        if not isinstance(per_st, dict) or set(per_st.keys()) != state_space_set:
            raise ValueError("$.held_out_evaluation.per_state keys must match declared state_space")
        ho_exp_sum = 0
        recomputed_sup_tr = 0
        recomputed_und_tr = 0
        recomputed_enc_und: list[str] = []
        brier_weighted_losses: list[tuple[int, Rational]] = []

        for st, ps_row in per_st.items():
            pspath = f"$.held_out_evaluation.per_state[{st!r}]"
            if not isinstance(ps_row, dict):
                raise ValueError(f"{pspath} must be an object")
            if ps_row.get("state") != st:
                raise ValueError(
                    f"{pspath}.state mismatch: got {ps_row.get('state')!r}, expected {st!r}"
                )
            row_status = ps_row.get("row_status")
            if type(row_status) is not str:
                raise ValueError(f"{pspath}.row_status must be a string")
            tr_e = ps_row.get("train_exposure_count")
            if type(tr_e) is not int or tr_e != row_exposure_by_state[st]:
                raise ValueError(
                    f"{pspath}.train_exposure_count ({tr_e!r}) != state_rows[{st!r}].exposure_count ({row_exposure_by_state[st]})"
                )
            ho_e = ps_row.get("held_out_exposure_count")
            if type(ho_e) is not int or ho_e < 0:
                raise ValueError(f"{pspath}.held_out_exposure_count must be non-negative int")
            ho_exp_sum += ho_e

            ho_tc = ps_row.get("held_out_transition_counts")
            if not isinstance(ho_tc, dict):
                raise ValueError(f"{pspath}.held_out_transition_counts must be an object")
            ho_tc_sum = 0
            for dst, cnt in ho_tc.items():
                if dst not in state_space_set:
                    raise ValueError(
                        f"{pspath}.held_out_transition_counts[{dst!r}]: target state outside declared state_space"
                    )
                if type(cnt) is not int or cnt < 0:
                    raise ValueError(
                        f"{pspath}.held_out_transition_counts[{dst!r}] must be a strict non-negative int"
                    )
                ho_tc_sum += cnt
            if ho_tc_sum != ho_e:
                raise ValueError(
                    f"{pspath}: held_out_exposure_count={ho_e} disagrees with sum(held_out_transition_counts)={ho_tc_sum}"
                )

            tv_str = ps_row.get("tv_residual")
            if type(tv_str) is not str:
                raise ValueError(f"{pspath}.tv_residual must be a string")
            vb_str = ps_row.get("max_sampling_variance_bound")
            if type(vb_str) is not str:
                raise ValueError(f"{pspath}.max_sampling_variance_bound must be a string")

            if tr_e == 0:
                recomputed_und_tr += ho_e
                if ho_e > 0:
                    recomputed_enc_und.append(st)
                if row_status != "undefined":
                    raise ValueError(
                        f"{pspath}: zero-train-exposure row must have row_status='undefined', got {row_status!r}"
                    )
                if tv_str != "undefined":
                    raise ValueError(
                        f"{pspath}: zero-train-exposure row must have tv_residual='undefined', got {tv_str!r}"
                    )
                if vb_str != "undefined":
                    raise ValueError(
                        f"{pspath}: zero-train-exposure row must have max_sampling_variance_bound='undefined', got {vb_str!r}"
                    )
            else:
                recomputed_sup_tr += ho_e
                if row_status != "supported":
                    raise ValueError(
                        f"{pspath}: supported train row must have row_status='supported', got {row_status!r}"
                    )
                row_p = train_probs_by_state[st]
                expected_tr_vb = Rational(1, 4 * tr_e)
                if ho_e == 0:
                    if tv_str != "undefined":
                        raise ValueError(
                            f"{pspath}: zero-held-out-exposure row must have tv_residual='undefined', got {tv_str!r}"
                        )
                    vb_val = _parse_strict_rational_str(
                        vb_str, f"{pspath}.max_sampling_variance_bound"
                    )
                    if vb_val != expected_tr_vb:
                        raise ValueError(
                            f"{pspath}.max_sampling_variance_bound: got {vb_str!r}, expected {format_rational(expected_tr_vb)}"
                        )
                else:
                    tv_val = _parse_strict_rational_str(tv_str, f"{pspath}.tv_residual")
                    if tv_val < Rational(0, 1) or tv_val > Rational(1, 1):
                        raise ValueError(f"{pspath}.tv_residual: {tv_str!r} outside [0, 1]")
                    expected_tv = (
                        sum(
                            (
                                abs(
                                    Rational(ho_tc.get(dst, 0), ho_e)
                                    - row_p.get(dst, Rational(0, 1))
                                )
                                for dst in state_space
                            ),
                            Rational(0, 1),
                        )
                        * Rational(1, 2)
                    )
                    if tv_val != expected_tv:
                        raise ValueError(
                            f"{pspath}.tv_residual: got {tv_str!r}, expected {format_rational(expected_tv)}"
                        )
                    vb_val = _parse_strict_rational_str(
                        vb_str, f"{pspath}.max_sampling_variance_bound"
                    )
                    expected_vb = expected_tr_vb + Rational(1, 4 * ho_e)
                    if vb_val != expected_vb:
                        raise ValueError(
                            f"{pspath}.max_sampling_variance_bound: got {vb_str!r}, expected {format_rational(expected_vb)}"
                        )
                    for dst in state_space:
                        cnt = ho_tc.get(dst, 0)
                        if cnt > 0:
                            step_loss = sum(
                                (
                                    (
                                        (Rational(1, 1) if k == dst else Rational(0, 1))
                                        - row_p.get(k, Rational(0, 1))
                                    )
                                    ** 2
                                    for k in state_space
                                ),
                                Rational(0, 1),
                            )
                            brier_weighted_losses.append((cnt, step_loss))

        if ho_exp_sum != ho_tot:
            raise ValueError(
                f"$.held_out_evaluation.per_state: sum(held_out_exposure_count) ({ho_exp_sum}) != held_out_summary.total_transitions ({ho_tot})"
            )
        if sup_tr != recomputed_sup_tr:
            raise ValueError(
                f"$.held_out_evaluation.supported_transitions ({sup_tr}) != sum of supported held_out_exposure_count ({recomputed_sup_tr})"
            )
        if und_tr != recomputed_und_tr:
            raise ValueError(
                f"$.held_out_evaluation.undefined_row_transitions ({und_tr}) != sum of undefined held_out_exposure_count ({recomputed_und_tr})"
            )
        expected_enc_und = sorted(recomputed_enc_und)
        if enc_und != expected_enc_und:
            raise ValueError(
                f"$.held_out_evaluation.encountered_undefined_states mismatch: got {enc_und!r}, expected {expected_enc_und!r}"
            )

        if recomputed_sup_tr == 0:
            if mb_str != "undefined":
                raise ValueError(
                    f"$.held_out_evaluation.mean_brier_loss_supported: expected 'undefined' when supported_transitions == 0, got {mb_str!r}"
                )
            if bv_str != "undefined":
                raise ValueError(
                    f"$.held_out_evaluation.brier_mean_variance_estimate: expected 'undefined' when supported_transitions == 0, got {bv_str!r}"
                )
        else:
            mb_val = _parse_strict_rational_str(
                mb_str, "$.held_out_evaluation.mean_brier_loss_supported"
            )
            if mb_val < Rational(0, 1):
                raise ValueError(
                    f"$.held_out_evaluation.mean_brier_loss_supported must be non-negative, got {mb_str!r}"
                )
            sum_b = sum((cnt * loss for cnt, loss in brier_weighted_losses), Rational(0, 1))
            expected_mb = sum_b * Rational(1, recomputed_sup_tr)
            if mb_val != expected_mb:
                raise ValueError(
                    f"$.held_out_evaluation.mean_brier_loss_supported: got {mb_str!r}, expected {format_rational(expected_mb)}"
                )
            if recomputed_sup_tr == 1:
                if bv_str != "undefined":
                    raise ValueError(
                        f"$.held_out_evaluation.brier_mean_variance_estimate: expected 'undefined' when supported_transitions == 1, got {bv_str!r}"
                    )
            else:
                bv_val = _parse_strict_rational_str(
                    bv_str, "$.held_out_evaluation.brier_mean_variance_estimate"
                )
                if bv_val < Rational(0, 1):
                    raise ValueError(
                        f"$.held_out_evaluation.brier_mean_variance_estimate must be non-negative, got {bv_str!r}"
                    )
                sq_sum = sum(
                    (cnt * ((loss - expected_mb) ** 2) for cnt, loss in brier_weighted_losses),
                    Rational(0, 1),
                )
                denom = sample_variance_denominator(recomputed_sup_tr)
                expected_bv = sq_sum * Rational(1, denom)
                if bv_val != expected_bv:
                    raise ValueError(
                        f"$.held_out_evaluation.brier_mean_variance_estimate: got {bv_str!r}, expected {format_rational(expected_bv)}"
                    )
    else:
        rid = record.get("run_id")
        if type(rid) is not str or not rid.strip():
            raise ValueError("$.run_id: expected non-empty string")
        ho_eval = record.get("held_out_evaluation")
        if type(ho_eval) is not bool or ho_eval is not False:
            raise ValueError(
                "$.held_out_evaluation: single-run empirical record requires held_out_evaluation == false"
            )
        tot_tr = record.get("total_transitions")
        if type(tot_tr) is not int or tot_tr < 0:
            raise ValueError("$.total_transitions: must be non-negative integer")
        _validate_steps_times_trajectories(record, "$", tot_tr, required=True)
        if tot_tr != total_row_exposure:
            raise ValueError(
                f"$.total_transitions ({tot_tr}) disagrees with sum(exposure_count) ({total_row_exposure})"
            )
