"""Command-line entry point for ``python3 -m markov``.

Writes output atomically only after complete validation and calculation so any
pre-existing output file is preserved byte-for-byte on failure.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
import tempfile
from typing import Sequence

from .empirical import estimate_kernel_and_evaluate, validate_estimated_kernel_record
from .exact_v1 import CONTRACT_V1, _parse_strict_json_bytes, exact


class _StrictArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise ValueError(message)


def _atomic_write_json(output_path: Path, payload: dict) -> None:
    encoded = (json.dumps(payload, indent=2) + "\n").encode("utf-8")
    parent = output_path.parent if str(output_path.parent) else Path(".")
    if not parent.is_dir():
        raise OSError(f"output directory does not exist: {parent}")
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb",
            dir=parent,
            prefix=f".{output_path.name}.tmp.",
            delete=False,
        ) as handle:
            tmp_path = Path(handle.name)
            handle.write(encoded)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, output_path)
        tmp_path = None
    finally:
        if tmp_path is not None and tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass


def _build_parser() -> _StrictArgumentParser:
    parser = _StrictArgumentParser(
        prog="python3 -m markov",
        description="Independent exact and empirical stochastic reference for AOD.",
    )
    sub = parser.add_subparsers(dest="subcommand", required=True)

    p_exact = sub.add_parser(
        "exact",
        help="Evaluate a declared finite setup and emit exact rational results.",
    )
    p_exact.add_argument(
        "--contract",
        default=CONTRACT_V1,
        help=f"Output contract identifier (default: {CONTRACT_V1}).",
    )
    p_exact.add_argument(
        "--include-full-states",
        action="store_true",
        help="Include complete 64-state (vertex, incoming_axis) Q4 distributions before shell projection.",
    )
    p_exact.add_argument(
        "--setup",
        required=True,
        type=Path,
        help="Path to input setup JSON declaration.",
    )
    p_exact.add_argument(
        "--output",
        required=True,
        type=Path,
        help="Destination path for exact JSON payload.",
    )

    p_est = sub.add_parser(
        "estimate",
        help="Estimate an empirical transition kernel from disjoint train/held-out histories.",
    )
    p_est.add_argument(
        "--setup",
        "--input",
        dest="setup",
        required=True,
        type=Path,
        help="Path to empirical histories JSON input.",
    )
    p_est.add_argument(
        "--output",
        required=True,
        type=Path,
        help="Destination path for empirical kernel JSON payload.",
    )

    p_val = sub.add_parser(
        "validate-empirical",
        help="Validate a saved empirical transition-kernel JSON record.",
    )
    p_val.add_argument(
        "record",
        type=Path,
        help="Path to saved empirical kernel JSON record.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    try:
        args = parser.parse_args(argv)
        if args.subcommand == "exact":
            raw_setup = args.setup.read_bytes()
            payload = exact(
                raw_setup,
                contract=args.contract,
                include_full_states=args.include_full_states,
            )
            _atomic_write_json(args.output, payload)
            return 0
        if args.subcommand == "estimate":
            raw_doc = _parse_strict_json_bytes(args.setup.read_bytes())
            allowed = {
                "train_histories",
                "held_out_histories",
                "state_space",
                "projection",
                "smoothing",
                "manufactured_rows",
            }
            extra = sorted(set(raw_doc.keys()) - allowed)
            if extra:
                raise ValueError(f"unexpected empirical setup fields: {extra}")
            if "train_histories" not in raw_doc or "held_out_histories" not in raw_doc:
                raise ValueError("empirical setup requires 'train_histories' and 'held_out_histories'")
            payload = estimate_kernel_and_evaluate(
                raw_doc["train_histories"],
                raw_doc["held_out_histories"],
                state_space=raw_doc.get("state_space"),
                projection=raw_doc.get("projection", "identity"),
                smoothing=raw_doc.get("smoothing", "none"),
                manufactured_rows=raw_doc.get("manufactured_rows"),
            )
            _atomic_write_json(args.output, payload)
            return 0
        if args.subcommand == "validate-empirical":
            raw_doc = _parse_strict_json_bytes(args.record.read_bytes())
            validate_estimated_kernel_record(raw_doc)
            return 0
        raise ValueError(f"unknown subcommand: {args.subcommand!r}")
    except (OSError, ValueError, TypeError, RuntimeError) as exc:
        print(f"markov error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
