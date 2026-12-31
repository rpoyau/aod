"""Pytest configuration for canonical Typst vs optional LaTeX-export test lanes.

Default ``pytest`` executes canonical Typst publication, scientific contract,
native figure, reference engine, Rust core, and packaging checks without
requiring generated ``latex/`` outputs, ``typ2tex`` generation, or a TeX
toolchain.

Optional Typst-to-LaTeX export, generated ``latex/`` freshness/equivalence,
XeLaTeX compilation, and historical cross-format parity tests are marked with
``@pytest.mark.latex_export`` and run only when explicitly requested via:
  - ``pytest --with-latex``
  - ``pytest -m latex_export``
  - ``AOD_RUN_LATEX_TESTS=1 pytest``
"""
from __future__ import annotations

import os

import pytest


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--with-latex",
        action="store_true",
        default=False,
        help="Include optional @pytest.mark.latex_export (typ2tex, generated latex/, XeLaTeX) tests.",
    )


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line(
        "markers",
        "latex_export: optional Typst-to-LaTeX export, generated latex/ freshness/equivalence, "
        "XeLaTeX compilation, and historical cross-format parity checks (opt-in via --with-latex or -m latex_export).",
    )


def _latex_export_requested(config: pytest.Config) -> bool:
    if config.getoption("--with-latex", default=False):
        return True
    env_flag = os.environ.get("AOD_RUN_LATEX_TESTS", "").strip().lower()
    if env_flag in {"1", "true", "yes"}:
        return True
    markexpr = str(getattr(config.option, "markexpr", "") or "")
    # Explicit positive selection such as `-m latex_export` enables the marker;
    # negated expressions such as `-m "not latex_export"` keep it excluded.
    if "latex_export" in markexpr and "not latex_export" not in markexpr:
        return True
    return False


def pytest_report_header(config: pytest.Config) -> str:
    if _latex_export_requested(config):
        return "AOD optional latex_export lane: ENABLED"
    return "AOD optional latex_export lane: deselected (pass --with-latex or -m latex_export to run)"


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    if _latex_export_requested(config):
        return
    kept: list[pytest.Item] = []
    deselected: list[pytest.Item] = []
    for item in items:
        if item.get_closest_marker("latex_export") is not None:
            deselected.append(item)
        else:
            kept.append(item)
    if deselected:
        config.hook.pytest_deselected(items=deselected)
        items[:] = kept
