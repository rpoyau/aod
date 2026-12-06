"""Disjoint train/held-out Markov transition-count estimator and evaluator.

Enforces lineage/history isolation between training and held-out splits, preserves
unsmoothed integer exposure and transition counts, assigns ``"undefined"`` to
unvisited state rows, and rejects any attempt to manufacture unobserved state rows.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

from sympy import Rational

from .exact_v1 import format_rational

EVIDENCE_KIND_EMPIRICAL = "trace_estimated_kernel"
EMPIRICAL_CONTRACT_V1 = "aod.markov.empirical.v1"


def _canonical_state_key(state: Any, path: str) -> str:
    if type(state) is int:
        return str(state)
    if type(state) is str:
        if not state:
            raise ValueError(f"{path}: state string must be non-empty")
        return state
    if isinstance(state, (list, tuple)) and len(state) > 0:
        parts: list[str] = []
        for idx, item in enumerate(state):
            if type(item) not in (int, str):
                raise ValueError(f"{path}[{idx}]: unsupported tuple state element {type(item).__name__}")
            parts.append(str(item))
        return "(" + ",".join(parts) + ")"
    raise ValueError(f"{path}: unsupported state representation {type(state).__name__}")


def _validate_history_list(
    histories: Any,
    split_name: str,
    declared_states: set[str] | None,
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
            _canonical_state_key(st, f"{path}.states[{s_idx}]")
            for s_idx, st in enumerate(states_raw)
        ]
        if declared_states is not None:
            for s_idx, st in enumerate(states):
                if st not in declared_states:
                    raise ValueError(
                        f"{path}.states[{s_idx}]: state {st!r} is outside declared state_space"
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
        ).encode("utf-8")
        digest = hashlib.sha256(canonical_payload).hexdigest()
        seq_digest = hashlib.sha256(
            json.dumps(states, separators=(",", ":")).encode("utf-8")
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

    - Rejects any shared ``history_id``, ``lineage_id``, or ``run_id`` across train and held-out.
    - Rejects any attempt to smooth/fabricate transition probabilities on unvisited rows.
    - Emits ``"undefined"`` for any state row with zero training exposure.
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
    if state_space is not None:
        if not isinstance(state_space, (list, tuple)) or len(state_space) == 0:
            raise ValueError("state_space must be a non-empty sequence when provided")
        declared_set = set()
        for idx, st in enumerate(state_space):
            key = _canonical_state_key(st, f"state_space[{idx}]")
            if key in declared_set:
                raise ValueError(f"state_space: duplicate state {key!r}")
            declared_set.add(key)
            ordered_states.append(key)

    train_norm = _validate_history_list(train_histories, "train_histories", declared_set)
    held_norm = _validate_history_list(held_out_histories, "held_out_histories", declared_set)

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
                "transition_masses": "undefined",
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


def validate_estimated_kernel_record(record: dict[str, Any]) -> None:
    """Validate an estimated-kernel record, rejecting lineage leakage or manufactured unvisited rows."""
    if not isinstance(record, dict):
        raise ValueError("estimated kernel record must be a JSON object")
    if record.get("evidence_kind") != EVIDENCE_KIND_EMPIRICAL:
        raise ValueError(
            f"invalid evidence_kind {record.get('evidence_kind')!r} (expected {EVIDENCE_KIND_EMPIRICAL!r})"
        )
    if record.get("smoothing") != "none":
        raise ValueError(f"unsupported smoothing {record.get('smoothing')!r}")

    tr_sum = record.get("train_summary", {})
    ho_sum = record.get("held_out_summary", {})
    overlap_hids = set(tr_sum.get("history_ids", ())) & set(ho_sum.get("history_ids", ()))
    if overlap_hids:
        raise ValueError(f"record contains leaked history_ids: {sorted(overlap_hids)}")
    overlap_lin = set(tr_sum.get("lineage_ids", ())) & set(ho_sum.get("lineage_ids", ()))
    if overlap_lin:
        raise ValueError(f"record contains leaked lineage_ids: {sorted(overlap_lin)}")

    rows = record.get("state_rows")
    if not isinstance(rows, dict) or not rows:
        raise ValueError("state_rows must be a non-empty object")
    for st, row in rows.items():
        if not isinstance(row, dict):
            raise ValueError(f"state_rows[{st!r}] must be an object")
        exp_n = row.get("exposure_count")
        if type(exp_n) is not int or exp_n < 0:
            raise ValueError(f"state_rows[{st!r}].exposure_count must be a non-negative int")
        if exp_n == 0:
            if row.get("status") != "undefined" or row.get("transition_masses") != "undefined":
                raise ValueError(
                    f"state_rows[{st!r}]: unvisited state row (exposure_count=0) cannot have manufactured probabilities"
                )
            if row.get("transition_counts") != {}:
                raise ValueError(
                    f"state_rows[{st!r}]: unvisited state row must have empty transition_counts"
                )
        else:
            if row.get("status") != "supported" or not isinstance(row.get("transition_masses"), dict):
                raise ValueError(f"state_rows[{st!r}]: visited state row must report transition_masses dict")
