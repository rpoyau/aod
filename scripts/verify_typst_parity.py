#!/usr/bin/env python3
"""Direct scientific-content, structural-math, diagram, generated-LaTeX, and rendered-PDF
parity verifier for AOD M4 Phase 2 (Typst primary publication + generated LaTeX compatibility
vs the immutable 98ddfa0 historical LaTeX baseline).

Enforces all five verification gates:
  Gate A: Historical 98ddfa0 baseline immutability (211 protected scientific files: 41 archived
          byte-for-byte under archive/latex_baseline_98ddfa0/ and 170 preserved in-place) plus
          representation-only contract change ledger verification.
  Gate A2: Evaluation policy. Manifest typst_sha256 enforced for all 48 units + 4 shared diagram
          components; template and driver files pinned by verifier-internal digests; no undeclared
          .typ files; mode-aware allowlist over content files and diagram components.
  Gate B: Complete ordered source-bound content parity across all 48 active files against the
          materialized 98ddfa0 baseline AND generated latex/ compatibility verification (include
          graph, 7 immutable tables, 218 labeled equations, 455+227 labels, 4 exported vector
          diagram PDFs, and typ2tex --check freshness).
  Gate C: Evaluated & rendered PDF parity:
          - Deterministic Typst build (--creation-timestamp) producing canonical main.pdf and
            manual.pdf with strict committed registry.
          - Delivered peer-PDF link integrity (main.pdf#page=N, zero stale/wrong peer links,
            SHA-256 peer identity, and 172/172 exact target-page anchor landings).
          - Exact numbered block-equation count, per-label equation/Table/Figure/Heading numbers,
            clickable external /URI set, inline citation sequence, case-sensitive bibliography,
            prose clause count parity, insertion detection, glyph parity, decimals, and PDF
            text-paint scan against historical 98ddfa0 XeLaTeX baseline PDFs.
          - Optional generated-LaTeX PDF verification (--generated-latex-main-pdf /
            --generated-latex-manual-pdf) against the historical baseline PDFs + sibling peer links.
  Gate D: Mandatory negative controls (29 isolated mutations), each rejected by its intended check.
  Gate E: Honest coverage, cryptographic bindings, and explicit non-acceptance verdict on partial
          runs.

Uses no bare `assert` statements so normal (`python3`) and optimized (`python3 -O`)
invocations execute identical checks and emit byte-identical JSON reports.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import csv
import difflib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
from typing import NamedTuple
import unicodedata
import xml.etree.ElementTree as ET
import zlib

ROOT = Path(__file__).resolve().parents[1]

SCIENTIFIC_BASELINE_COMMIT = "98ddfa0ebb38293adfa99c8c11da5a15cdd9eea3"
PHASE1_ACCEPTED_COMMIT = "e6f20970c8ac63713c112000e3fe83b9695c7ffc"
PHASE1_ACCEPTED_TREE = "b4df64481b4f1d53b7b2d0fff1c0fd29ab007659"
PHASE1_ORIGIN_INVENTORY_REL = "archive/phase1_e6f2097/PHASE1_ORIGIN_INVENTORY.json"
PHASE1_ORIGIN_INVENTORY_SHA256 = "728df1ba649ba779e8583485ac95ff8927cbec21ddb169b09ef2cae9fd00d60f"

# Bounded R2 generated-LaTeX spacing/unit boundary checks (surface_rel, required_substring, forbidden_glued)
REQUIRED_GENERATED_TEX_BOUNDARIES = (
    ("sections/05_curl_closure_duon_current.tex", r"\mathrm{Duon}\ \text{has the support of }", r"\mathrm{Duon}\text{has"),
    ("sections/08_awareness_learning_mindfulness.tex", r"R_e\ \text{is valid}", r"R_e\text{is valid}"),
    ("appendices/B_curling_curls.tex", r"\mathrm{tetron}\ \text{is the }E_4\text{ enclosure of }", r"\mathrm{tetron}\text{is the"),
    ("manual/appendices/B_quarantined_external_comparison.tex", r"10^{-10}\,\mathrm{J}", r"10^{-10}\mathrm{J}"),
)

# Bounded R3 generated-LaTeX source heading checks (surface_rel, required_texorpdfstring_substring, forbidden_raw_heading)
REQUIRED_GENERATED_TEX_BOOKMARKS = (
    ("sections/06_field.tex", r"\subsubsection{E2\texorpdfstring{$^{\pm}$}{±} duad}", r"\subsubsection{E2$^{\pm}$ duad}"),
    ("appendices/J_ao_field_fractal_properties.tex", r"\section{A\texorpdfstring{$\leftrightarrow\Omega$}{<->Omega} Field Fractal Properties}", r"\section{A$\leftrightarrow\Omega$ Field Fractal Properties}"),
    ("manual/sections/01_rest_energy_prediction.tex", r"\subsection{A\texorpdfstring{$\Omega$}{Omega} field-map table}", r"\subsection{A$\Omega$ field-map table}"),
    ("manual/sections/06_field_dynamics_applications.tex", r"\subsection{3D Brownian phase-cycle \texorpdfstring{$\delta_3$}{delta3} fixture}", r"\subsection{3D Brownian phase-cycle $\delta_3$ fixture}"),
    ("manual/appendices/C_3d_coordinate_phase_cycle_delta3_fixture.tex", r"\section{3D coordinate phase-cycle \texorpdfstring{$\delta_3$}{delta3} fixture specification}", r"\section{3D coordinate phase-cycle $\delta_3$ fixture specification}"),
    ("manual/appendices/C_3d_coordinate_phase_cycle_delta3_fixture.tex", r"\subsection{AFC/A\texorpdfstring{$\Omega$}{Omega}D mapping}", r"\subsection{AFC/A$\Omega$D mapping}"),
)

# Bounded R3 restored mathematical bookmark titles (must appear; symbol-stripped counterparts must not)
REQUIRED_PDF_BOOKMARK_TITLES = {
    "main": (
        ("E2\u00b1 duad", ("E2 duad",)),
        ("A<->Omega Field Fractal Properties", ("A Field Fractal Properties",)),
    ),
    "manual": (
        ("AOmega field-map table", ("A field-map table",)),
        ("3D Brownian phase-cycle delta3 fixture", ("3D Brownian phase-cycle 3 fixture", "3D Brownian phase-cycle fixture")),
        ("3D coordinate phase-cycle delta3 fixture specification", ("3D coordinate phase-cycle 3 fixture specification", "3D coordinate phase-cycle fixture specification")),
        ("AFC/AOmegaD mapping", ("AFC/AD mapping",)),
    ),
}

ALLOWED_ENGINEERING_FROZEN_AMENDMENTS = {
    "scripts/build_release_bundle.py",
    "tests/test_ci_release_builder.py",
}
IMMUTABLE_MANUAL_TABLES = (
    "manual/data/run_tumble/run_tumble_trace_table.tex",
    "manual/data/derived/sparc_summary_table.tex",
    "manual/data/lensing/sparc5_medium_diagnostic_summary_table.tex",
    "manual/data/lensing/swells_k0_target_tallies_table.tex",
    "manual/data/lensing/swells_k1_k2_k3_comparison_table.tex",
    "manual/data/lensing/k4_3d_timeflow_input_gate_table.tex",
    "cycle_shedding_summary.tex",
)
SCIENTIFIC_QUALIFIERS = (
    "no", "not", "never", "only", "without", "unless", "none", "cannot",
    "neither", "nor", "conditional", "scoped", "quarantined", "declared",
    "unresolved", "absent", "distinct", "independent", "external",
    "immutable", "falsification", "necessary", "sufficient",
)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


# =============================================================================
# Comment stripping & balanced delimiter scanning (linear time)
# =============================================================================

def strip_tex_comments(text: str) -> str:
    return re.sub(r"(?<!\\)%[^\n]*", "", text)


def strip_typst_comments(text: str) -> str:
    lines = []
    for line in text.splitlines():
        out = []
        in_str = False
        i = 0
        while i < len(line):
            c = line[i]
            if c == '"' and (i == 0 or line[i - 1] != "\\"):
                in_str = not in_str
                out.append(c)
                i += 1
            elif not in_str and line.startswith("//", i) and (i == 0 or line[i - 1] != ":"):
                break
            else:
                out.append(c)
                i += 1
        lines.append("".join(out))
    return "\n".join(lines)


def read_balanced_group(s: str, pos: int, op: str = "{", cl: str = "}") -> tuple[str, int]:
    """Read a balanced group; ignore delimiters inside `"..."` for `(...)` calls and inside `$...$` for `(...)`/`[...]`."""
    while pos < len(s) and s[pos] in " \t\n\r":
        pos += 1
    require(pos < len(s) and s[pos] == op, f"Expected {op!r} at {pos}")
    depth = 0
    start = pos + 1
    i = pos
    in_str = False
    in_math = False
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s):
            i += 2
            continue
        if op == "(" and not in_math and s[i] == '"':
            in_str = not in_str
            i += 1
            continue
        if op in ("(", "[") and not in_str and s[i] == "$":
            in_math = not in_math
            i += 1
            continue
        if not in_str and not in_math:
            if s[i] == op:
                depth += 1
            elif s[i] == cl:
                depth -= 1
                if depth == 0:
                    return s[start:i], i + 1
        i += 1
    raise ValueError(f"Unclosed {op!r}")


def parse_typ_str_lit(s: str, pos: int) -> tuple[str, int]:
    require(pos < len(s) and s[pos] == '"', f"Expected string literal at {pos}")
    j = pos + 1
    buf: list[str] = []
    while j < len(s):
        if s[j] == "\\" and j + 1 < len(s):
            buf.append(s[j + 1])
            j += 2
            continue
        if s[j] == '"':
            return "".join(buf), j + 1
        buf.append(s[j])
        j += 1
    raise ValueError("Unclosed Typst string literal")


def norm_prose_typography(text: str) -> str:
    """Declared typography-only normalization for prose (never applied to literal code/commands)."""
    t = unicodedata.normalize("NFKC", text)
    for src, dst in (
        ("\u201c", '"'), ("\u201d", '"'), ("\u2018", "'"), ("\u2019", "'"),
        ("\u2014", "-"), ("\u2013", "-"), ("\u2212", "-"),
        ("\u00a0", " "), ("\u2009", " "), ("\u2004", " "),
        ("---", "-"), ("--", "-"), ("``", '"'), ("''", '"'),
    ):
        t = t.replace(src, dst)
    return t


# =============================================================================
# Bounded Recursive-Descent Math AST Parsers (LaTeX & Typst -> Canonical AST)
# Preserves explicit grouping, fractions, roots, accents, scripts, numbers,
# operators, symbols, and matrix/cases shape. Fail-closed on unknown macros.
# =============================================================================

TEX_MATH_SPACE = {
    "quad", "qquad", ",", ";", ":", "!", " ", "enspace", "thinspace", "medspace", "thickspace",
    "displaystyle", "textstyle", "scriptstyle", "scriptscriptstyle", "limits", "nolimits",
    "notag", "nonumber", "allowdisplaybreaks", "big", "Big", "bigg", "Bigg",
    "bigl", "bigr", "Bigl", "Bigr", "biggl", "biggr", "Biggl", "Biggr",
    "bigm", "Bigm", "left", "right", "middle", "cr", "newline", "hfill", "phantom",
    "mathstrut", "strut", "vphantom", "hphantom", "smash", "mathclap", "substack",
    "boldmath", "relax", "allowbreak",
}
TYP_MATH_SPACE = {
    "quad", "wide", "thin", "med", "thick", "space", "display", "inline", "limits", "scripts",
    "stretch", "size", "bold", "italic",
}

NAMED_OPERATORS = {
    "Re", "Im", "Tr", "tr", "det", "dim", "ker", "im", "deg", "min", "max", "sup", "inf",
    "arg", "argmin", "argmax", "log", "ln", "exp", "sin", "cos", "tan", "arctan",
    "sgn", "sign", "supp", "span", "card", "rank", "diag", "mod", "gcd", "lcm", "lim", "Pr",
}

TEX_MATH_SYMS = {
    "to": "->", "rightarrow": "->", "longrightarrow": "->", "mapsto": "|->", "longmapsto": "|->",
    "leftrightarrow": "<->", "longleftrightarrow": "<->", "Leftrightarrow": "<=>", "Longleftrightarrow": "<=>", "iff": "<=>",
    "Rightarrow": "=>", "Longrightarrow": "=>", "nRightarrow": "not=>", "implies": "=>",
    "leftarrow": "<-", "longleftarrow": "<-", "Leftarrow": "<=",
    "uparrow": "up", "downarrow": "down", "Downarrow": "Down", "Uparrow": "Up",
    "leadsto": "~>", "rightsquigarrow": "~>",
    "hookrightarrow": "hook->", "twoheadrightarrow": "->>",
    "equiv": "==", "neq": "!=", "ne": "!=", "le": "<=", "leq": "<=", "ge": ">=", "geq": ">=",
    "nleq": "not<=", "ngeq": "not>=",
    "approx": "approx", "sim": "sim", "simeq": "simeq", "cong": "cong", "propto": "propto", "asymp": "asymp",
    "ll": "<<", "gg": ">>", "prec": "prec", "succ": "succ", "preceq": "preceq", "succeq": "succeq",
    "in": "in", "notin": "notin", "ni": "ni", "subset": "subset", "subseteq": "subseteq",
    "subsetneq": "subsetneq", "supset": "supset", "supseteq": "supseteq",
    "cup": "cup", "cap": "cap", "sqcup": "sqcup",
    "bigcup": "bigcup", "bigcap": "bigcap", "bigsqcup": "bigsqcup", "setminus": "setminus",
    "emptyset": "emptyset", "varnothing": "emptyset",
    "times": "times", "cdot": "cdot", "cdots": "dots", "dots": "dots", "ldots": "dots", "vdots": "vdots", "ddots": "ddots",
    "pm": "pm", "mp": "mp", "circ": "circ", "bullet": "bullet", "star": "star", "ast": "*",
    "oplus": "oplus", "otimes": "otimes", "odot": "odot", "bigoplus": "bigoplus", "bigotimes": "bigotimes",
    "bowtie": "bowtie", "Join": "bowtie", "wr": "wr", "checkmark": "check",
    "Box": "square", "square": "square",
    "wedge": "wedge", "vee": "vee", "land": "wedge", "lor": "vee", "neg": "neg", "lnot": "neg",
    "vdash": "|-", "models": "|=",
    "sum": "sum", "prod": "prod", "int": "int", "oint": "oint",
    "partial": "partial", "nabla": "nabla", "forall": "forall", "exists": "exists",
    "infty": "infty", "perp": "perp", "parallel": "parallel", "mid": "|", "colon": ":",
    "det": "det", "tr": "tr", "Tr": "Tr", "dim": "dim", "ker": "ker", "im": "im", "deg": "deg",
    "min": "min", "max": "max", "sup": "sup", "inf": "inf", "arg": "arg", "argmin": "argmin", "argmax": "argmax",
    "log": "log", "ln": "ln", "exp": "exp", "sin": "sin", "cos": "cos", "tan": "tan", "arctan": "arctan",
    "sgn": "sgn", "sign": "sign", "supp": "supp", "span": "span", "card": "card", "rank": "rank", "diag": "diag",
    "mod": "mod", "bmod": "mod", "pmod": "mod", "gcd": "gcd", "lcm": "lcm", "lim": "lim", "Pr": "Pr",
    "ell": "ell", "hbar": "hbar", "Re": "Re", "Im": "Im", "aleph": "aleph", "wp": "wp",
    "prime": "'", "dagger": "dagger", "top": "top", "bot": "bot", "angle": "angle", "triangle": "triangle",
    "backslash": "setminus", "S": "section", "degree": "circ",
    "lvert": "|", "rvert": "|", "vert": "|", "lVert": "||", "rVert": "||", "Vert": "||",
    "langle": "angle.l", "rangle": "angle.r", "lfloor": "floor.l", "rfloor": "floor.r",
    "lceil": "ceil.l", "rceil": "ceil.r",
    "coloneqq": ":=", "eqqcolon": "=:",
    # Greek (preserving accepted Tau / pi / Pi / Phi / Omega / Delta / delta / iota roles)
    "alpha": "alpha", "beta": "beta", "gamma": "gamma", "delta": "delta",
    "epsilon": "epsilon", "varepsilon": "epsilon", "zeta": "zeta", "eta": "eta",
    "theta": "theta", "vartheta": "theta", "iota": "iota", "kappa": "kappa",
    "lambda": "lambda", "mu": "mu", "nu": "nu", "xi": "xi", "pi": "pi", "varpi": "pi",
    "rho": "rho", "varrho": "rho", "sigma": "sigma", "varsigma": "sigma", "tau": "tau",
    "upsilon": "upsilon", "phi": "phi", "varphi": "phi", "chi": "chi", "psi": "psi", "omega": "omega",
    "Gamma": "Gamma", "Delta": "Delta", "Theta": "Theta", "Lambda": "Lambda",
    "Xi": "Xi", "Pi": "Pi", "Sigma": "Sigma", "Upsilon": "Upsilon", "Phi": "Phi", "Psi": "Psi", "Omega": "Omega",
    # AOD declared preamble macros (exact 1-to-1)
    "Null": "AOD:Null", "NullPot": "AOD:Null", "AODNull": "AOD:Null", "infD": "AOD:infD",
    "DistSet": "AOD:DistSet", "RelSet": "AOD:RelSet",
    "Qfour": "AOD:Qfour", "AO": "AOD:AO", "Qext": "AOD:Qext",
    "SADAR": "AOD:SADAR", "ADAR": "AOD:ADAR", "RCD": "AOD:RCD",
    "SADARop": "AOD:SADARop", "ADARop": "AOD:ADARop", "RCDop": "AOD:RCDop",
    "AoD": "AOD:AoD", "AFC": "AOD:AFC", "AOm": "AOD:AOm",
}

TYP_MATH_SYMS = {
    "arrow.r": "->", "arrow.r.long": "->", "arrow.r.bar": "|->", "mapsto": "|->", "arrow.r.long.bar": "|->",
    "arrow.l.r": "<->", "arrow.l.r.long": "<->", "arrow.l.r.double": "<=>", "arrow.l.r.double.long": "<=>",
    "arrow.r.double": "=>", "arrow.r.double.long": "=>", "arrow.r.double.not": "not=>",
    "arrow.l": "<-", "arrow.l.long": "<-", "arrow.l.double": "<=",
    "arrow.t": "up", "arrow.b": "down", "arrow.b.double": "Down", "arrow.t.double": "Up",
    "arrow.r.squiggly": "~>", "arrow.r.hook": "hook->", "arrow.r.twohead": "->>",
    "equiv": "==", "eq.not": "!=", "lt.eq": "<=", "gt.eq": ">=",
    "lt.eq.not": "not<=", "gt.eq.not": "not>=",
    "approx": "approx", "tilde.op": "sim", "tilde.eq": "simeq", "tilde.equiv": "cong", "prop": "propto", "asymp": "asymp",
    "lt.double": "<<", "gt.double": ">>", "prec": "prec", "succ": "succ", "prec.eq": "preceq", "succ.eq": "succeq",
    "in": "in", "in.not": "notin", "in.rev": "ni", "subset": "subset", "subset.eq": "subseteq",
    "subset.neq": "subsetneq", "supset": "supset", "supset.eq": "supseteq",
    "union": "cup", "inter": "cap", "union.sq": "sqcup",
    "union.big": "bigcup", "inter.big": "bigcap", "union.sq.big": "bigsqcup", "without": "setminus",
    "emptyset": "emptyset",
    "times": "times", "dot.op": "cdot", "dots.c": "dots", "dots.h": "dots", "dots": "dots", "dots.v": "vdots", "dots.down": "ddots",
    "plus.minus": "pm", "minus.plus": "mp", "circle.small": "circ", "circle.tiny": "circ", "compose": "circ",
    "bullet": "bullet", "star.op": "star", "star": "star", "ast.op": "*",
    "plus.circle": "oplus", "dot.circle": "odot", "angle.l": "angle.l", "angle.r": "angle.r",
    "plus.o": "oplus", "times.o": "otimes", "dot.o": "odot", "plus.o.big": "bigoplus", "times.o.big": "bigotimes",
    "bowtie": "bowtie", "join": "bowtie", "checkmark": "check",
    "square.stroked": "square", "square": "square",
    "and": "wedge", "or": "vee", "not": "neg",
    "tack.r": "|-", "tack.r.double": "|=",
    "sum": "sum", "product": "prod", "integral": "int", "integral.cont": "oint",
    "partial": "partial", "nabla": "nabla", "forall": "forall", "exists": "exists",
    "infinity": "infty", "perp": "perp", "parallel": "parallel",
    "det": "det", "tr": "tr", "Tr": "Tr", "dim": "dim", "ker": "ker", "im": "im", "deg": "deg",
    "min": "min", "max": "max", "sup": "sup", "inf": "inf", "arg": "arg", "argmin": "argmin", "argmax": "argmax",
    "log": "log", "ln": "ln", "exp": "exp", "sin": "sin", "cos": "cos", "tan": "tan", "arctan": "arctan",
    "sgn": "sgn", "sign": "sign", "supp": "supp", "span": "span", "card": "card", "rank": "rank", "diag": "diag",
    "mod": "mod", "gcd": "gcd", "lcm": "lcm", "lim": "lim", "Pr": "Pr",
    "ell": "ell", "planck.reduce": "hbar", "Re": "Re", "Im": "Im", "aleph": "aleph",
    "dagger": "dagger", "top": "top", "bot": "bot", "angle": "angle", "triangle": "triangle", "slash": "/",
    "section": "section", "bar.v": "|", "bar.v.double": "||",
    "chevron.l": "angle.l", "chevron.r": "angle.r", "floor.l": "floor.l", "floor.r": "floor.r",
    "ceil.l": "ceil.l", "ceil.r": "ceil.r",
    "paren.l": "(", "paren.r": ")", "bracket.l": "[", "bracket.r": "]", "brace.l": "{", "brace.r": "}",
    "eq.colon": "=:", "colon.eq": ":=", "dif": "d",
    "epsilon.alt": "epsilon", "phi.alt": "phi", "theta.alt": "theta", "rho.alt": "rho", "sigma.alt": "sigma", "pi.alt": "pi",
    "alpha": "alpha", "beta": "beta", "gamma": "gamma", "delta": "delta",
    "epsilon": "epsilon", "zeta": "zeta", "eta": "eta", "theta": "theta", "iota": "iota", "kappa": "kappa",
    "lambda": "lambda", "mu": "mu", "nu": "nu", "xi": "xi", "pi": "pi", "rho": "rho",
    "sigma": "sigma", "tau": "tau", "upsilon": "upsilon", "phi": "phi", "chi": "chi", "psi": "psi", "omega": "omega",
    "Gamma": "Gamma", "Delta": "Delta", "Theta": "Theta", "Lambda": "Lambda",
    "Xi": "Xi", "Pi": "Pi", "Sigma": "Sigma", "Upsilon": "Upsilon", "Phi": "Phi", "Psi": "Psi", "Omega": "Omega",
    # AOD declared schema macros (exact 1-to-1)
    "Null": "AOD:Null", "NullPot": "AOD:Null", "AODNull": "AOD:Null", "infD": "AOD:infD",
    "DistSet": "AOD:DistSet", "RelSet": "AOD:RelSet",
    "Qfour": "AOD:Qfour", "AO": "AOD:AO", "Qext": "AOD:Qext",
    "SADAR": "AOD:SADAR", "ADAR": "AOD:ADAR", "RCD": "AOD:RCD",
    "SADARop": "AOD:SADARop", "ADARop": "AOD:ADARop", "RCDop": "AOD:RCDop",
    "AoD": "AOD:AoD", "AFC": "AOD:AFC", "AOm": "AOD:AOm",
}

FONT_MAP_TEX = {
    "mathrm": "text", "text": "text", "textrm": "text", "hbox": "text",
    "operatorname": "op", "operatorname*": "op",
    "mathsf": "text", "textbf": "text", "texttt": "text", "mathtt": "text", "tt": "text",
    "mathbf": "bf", "boldsymbol": "bf", "bm": "bf",
    "mathcal": "cal", "mathscr": "cal", "mathbb": "bb", "mathfrak": "frak",
    "mathit": "it",
}
FONT_MAP_TYP = {
    "upright": "text", "op": "op", "sans": "text", "mono": "text", "bold": "bf",
    "cal": "cal", "bb": "bb", "frak": "frak", "italic": "it",
}
ACCENT_TEX = {
    "hat": "hat", "widehat": "hat", "bar": "bar", "overline": "overline",
    "tilde": "tilde", "widetilde": "tilde", "vec": "vec", "dot": "dot", "ddot": "ddot",
    "underline": "underline", "cancel": "cancel",
    "overbrace": "overbrace", "underbrace": "underbrace", "mathring": "ring",
}
ACCENT_TYP = {
    "hat": "hat", "macron": "bar", "overline": "overline", "tilde": "tilde", "arrow": "vec",
    "dot": "dot", "dot.double": "ddot", "underline": "underline", "cancel": "cancel",
    "overbrace": "overbrace", "underbrace": "underbrace", "circle": "ring",
}


def _norm_math_text(s: str) -> str:
    s = s.replace(r"\,", " ").replace(r"\;", " ").replace(r"\ ", " ")
    s = s.replace(r"\_", "_").replace(r"\-", "-").replace(r"\%", "%").replace(r"\&", "&").replace("~", " ")
    s = s.replace("\u2013", "-").replace("\u2014", "-").replace("\u2212", "-").replace("\u00a0", " ")
    return re.sub(r"\s+", " ", s).strip()


def _attach_scripts(base, sub=None, sup=None):
    if sub is not None and sup is not None:
        return ("subsup", base, sub, sup)
    if sub is not None:
        return ("sub", base, sub)
    if sup is not None:
        return ("sup", base, sup)
    return base


def _make_seq(items: list) -> tuple:
    flat = []
    for x in items:
        if x is None:
            continue
        if isinstance(x, tuple) and x[0] == "seq":
            flat.extend(x[1])
        else:
            flat.append(x)

    def pair_delims(lst, open_tok, close_tok, kind):
        def unwrap_close(tok):
            if tok == close_tok:
                return True, None, None
            if isinstance(tok, tuple) and len(tok) >= 3 and tok[1] == close_tok:
                if tok[0] == "sub":
                    return True, tok[2], None
                if tok[0] == "sup":
                    return True, None, tok[2]
                if tok[0] == "subsup":
                    return True, tok[2], tok[3]
            return False, None, None

        out = []
        i = 0
        while i < len(lst):
            if lst[i] == open_tok:
                depth = 1
                j = i + 1
                c_sub = c_sup = None
                while j < len(lst) and depth > 0:
                    if lst[j] == open_tok:
                        depth += 1
                    else:
                        is_cl, s1, s2 = unwrap_close(lst[j])
                        if is_cl:
                            depth -= 1
                            if depth == 0:
                                c_sub, c_sup = s1, s2
                    j += 1
                if depth == 0:
                    inner = _make_seq(lst[i + 1:j - 1])
                    out.append(_attach_scripts(("group", kind, inner), c_sub, c_sup))
                    i = j
                    continue
            out.append(lst[i])
            i += 1
        return out

    flat = pair_delims(flat, ("sym", "angle.l"), ("sym", "angle.r"), "angle")
    flat = pair_delims(flat, ("sym", "floor.l"), ("sym", "floor.r"), "floor")
    flat = pair_delims(flat, ("sym", "ceil.l"), ("sym", "ceil.r"), "ceil")
    flat = pair_delims(flat, ("op", "{"), ("op", "}"), "{")
    flat = pair_delims(flat, ("op", "("), ("op", ")"), "(")
    flat = pair_delims(flat, ("op", "["), ("op", "]"), "[")

    merged = []
    i = 0
    while i < len(flat):
        if i + 1 < len(flat) and flat[i] == ("op", ":") and flat[i + 1] == ("op", "="):
            merged.append(("op", ":="))
            i += 2
        elif i + 1 < len(flat) and flat[i] == ("op", "=") and flat[i + 1] == ("op", ":"):
            merged.append(("op", "=:"))
            i += 2
        elif (
            i + 1 < len(flat)
            and isinstance(flat[i], tuple) and flat[i][0] == "text"
            and isinstance(flat[i + 1], tuple) and flat[i + 1][0] == "text"
        ):
            # Merge adjacent upright unit segments (e.g. upright("MeV") thin upright("s") == \mathrm{MeV\,s})
            merged.append(("text", flat[i][1] + " " + flat[i + 1][1]))
            i += 2
        else:
            merged.append(flat[i])
            i += 1
    if len(merged) == 1:
        return merged[0]
    return ("seq", tuple(merged))


def _normalize_ast(node):
    if not isinstance(node, tuple):
        return node
    tag = node[0]
    if tag == "seq":
        return _make_seq([_normalize_ast(x) for x in node[1]])
    if tag == "text" and node[1] in NAMED_OPERATORS:
        return ("sym", node[1])
    if tag == "not":
        inner = _normalize_ast(node[1])
        if inner == ("op", "=>"):
            return ("sym", "not=>")
        if inner == ("op", "="):
            return ("op", "!=")
        if inner == ("sym", "in"):
            return ("sym", "notin")
        return ("not", inner)
    if tag == "group":
        return ("group", node[1], _normalize_ast(node[2]))
    if tag == "font":
        return ("font", node[1], _normalize_ast(node[2]))
    if tag in ("sub", "sup"):
        return (tag, _normalize_ast(node[1]), _normalize_ast(node[2]))
    if tag == "subsup":
        return ("subsup", _normalize_ast(node[1]), _normalize_ast(node[2]), _normalize_ast(node[3]))
    if tag in ("frac", "binom", "root", "overset", "underset"):
        return (tag, _normalize_ast(node[1]), _normalize_ast(node[2]))
    if tag in ("sqrt", "boxed"):
        return (tag, _normalize_ast(node[1]))
    if tag == "accent":
        return ("accent", node[1], _normalize_ast(node[2]))
    if tag == "arrow_labeled":
        return ("arrow_labeled", node[1], _normalize_ast(node[2]))
    if tag == "cases":
        return ("cases", tuple(tuple(_normalize_ast(c) for c in r) for r in node[1]))
    if tag == "matrix":
        return ("matrix", node[1], node[2], tuple(tuple(_normalize_ast(c) for c in r) for r in node[3]))
    return node


TEX_MATRIX_DELIMS: dict[str, str | None] = {
    "pmatrix": "(",
    "bmatrix": "[",
    "vmatrix": "|",
    "Bmatrix": "{",
    "matrix": None,
    "smallmatrix": None,
    "array": None,
}


def _parse_latex_array_augment(col_spec: str) -> int | tuple[int, ...] | None:
    """Return column index (or tuple of indices) of vertical rule(s) `|` in LaTeX array col_spec."""
    bars: list[int] = []
    col_idx = 0
    i = 0
    n = len(col_spec)
    while i < n:
        c = col_spec[i]
        if c in " \t\n\r":
            i += 1
        elif c == "|":
            bars.append(col_idx)
            i += 1
        elif c in "lcr":
            col_idx += 1
            i += 1
        elif c in "pbm@><!":
            _, i = read_balanced_group(col_spec, i + 1, "{", "}")
            if c in "pbm":
                col_idx += 1
        else:
            i += 1
    if not bars:
        return None
    return bars[0] if len(bars) == 1 else tuple(bars)


class TexMathParser:
    def __init__(self, s: str):
        s = re.sub(r"\\label\{[^}]+\}", "", s)
        s = re.sub(r"\\tag\{[^}]+\}", "", s)
        s = re.sub(r"\\begin\{(?:split|aligned|gathered)\}(?:\[[^\]]*\])?", "", s)
        s = re.sub(r"\\end\{(?:split|aligned|gathered)\}", "", s)
        s = re.sub(r"\\(?:hspace|vspace|mkern|mskip|kern)\*?\{[^}]*\}", "", s)
        s = re.sub(r"\\(?:left|right)\.", "", s)
        s = re.sub(r"\{\\(?:rm|tt|sf|bf)\s+([^{}]+)\}", lambda m: r"\mathrm{" + m.group(1) + "}", s)
        self.s = s
        self.n = len(s)
        self.i = 0
        self.unsupported: list[str] = []

    def skip_ws(self) -> None:
        while self.i < self.n and self.s[self.i] in " \t\n\r":
            self.i += 1

    def parse_seq(self, stop_tokens: tuple[str, ...] = ()) -> tuple:
        items = []
        while True:
            self.skip_ws()
            if self.i >= self.n:
                break
            if any(self.s.startswith(st, self.i) for st in stop_tokens):
                break
            if self.s[self.i] == "&" and "&" not in stop_tokens:
                self.i += 1
                continue
            if self.s.startswith(r"\\", self.i) and r"\\" not in stop_tokens:
                self.i += 2
                self.skip_ws()
                if self.i < self.n and self.s[self.i] == "[":
                    eb = self.s.find("]", self.i)
                    if eb >= 0:
                        self.i = eb + 1
                continue
            atom = self.parse_scripted(stop_tokens)
            if atom is not None:
                items.append(atom)
        return _normalize_ast(_make_seq(items))

    def parse_scripted(self, stop_tokens: tuple[str, ...] = ()):
        base = self.parse_atom(stop_tokens)
        if base is None:
            return None
        sub = None
        sup = None
        primes = 0
        while True:
            self.skip_ws()
            if self.i >= self.n:
                break
            if self.s[self.i] == "'":
                primes += 1
                self.i += 1
            elif self.s[self.i] == "_":
                self.i += 1
                sub = self.parse_arg()
            elif self.s[self.i] == "^":
                self.i += 1
                sup = self.parse_arg()
            else:
                break
        if primes:
            p_node = ("sym", "'" * primes)
            sup = _make_seq([sup, p_node]) if sup is not None else p_node
        return _attach_scripts(base, sub, sup)

    def parse_arg(self):
        self.skip_ws()
        if self.i >= self.n:
            return ("seq", ())
        if self.s[self.i] == "{":
            self.i += 1
            inner = self.parse_seq(stop_tokens=("}",))
            if self.i < self.n and self.s[self.i] == "}":
                self.i += 1
            return inner
        # TeX unbraced macro argument rule: \frac14 takes single token '1' then '4'
        if self.s[self.i].isdigit():
            ch = self.s[self.i]
            self.i += 1
            return ("num", ch)
        return self.parse_atom(()) or ("seq", ())

    def read_raw_brace_text(self) -> str:
        self.skip_ws()
        if self.i < self.n and self.s[self.i] != "{":
            ch = self.s[self.i]
            self.i += 1
            return ch
        if self.i < self.n and self.s[self.i] == "{":
            depth = 0
            start = self.i + 1
            while self.i < self.n:
                if self.s[self.i] == "\\" and self.i + 1 < self.n:
                    self.i += 2
                    continue
                if self.s[self.i] == "{":
                    depth += 1
                elif self.s[self.i] == "}":
                    depth -= 1
                    if depth == 0:
                        res = self.s[start:self.i]
                        self.i += 1
                        return res
                self.i += 1
        return ""

    def parse_atom(self, stop_tokens: tuple[str, ...] = ()):
        self.skip_ws()
        if self.i >= self.n:
            return None
        c = self.s[self.i]
        if c == "{":
            self.i += 1
            inner = self.parse_seq(stop_tokens=("}",))
            if self.i < self.n and self.s[self.i] == "}":
                self.i += 1
            return inner
        if c == "(":
            self.i += 1
            inner = self.parse_seq(stop_tokens=(")",))
            if self.i < self.n and self.s[self.i] == ")":
                self.i += 1
                return ("group", "(", inner)
            return _make_seq([("op", "("), inner])
        if c == "[":
            self.i += 1
            inner = self.parse_seq(stop_tokens=("]",))
            if self.i < self.n and self.s[self.i] == "]":
                self.i += 1
                return ("group", "[", inner)
            return _make_seq([("op", "["), inner])
        if c in ")]}":
            self.i += 1
            return ("op", c)
        if c.isdigit():
            m = re.match(r"\d+(?:\.\d+)?", self.s[self.i:])
            self.i += m.end()
            return ("num", m.group(0))
        if c.isalpha():
            self.i += 1
            return ("sym", c)
        if c in "^_":
            self.i += 1
            arg = self.parse_arg()
            return ("sup" if c == "^" else "sub", ("empty",), arg)
        if c in "+-=<>/*|,;:!?~.":
            self.i += 1
            return ("op", c)
        if c == "\\":
            self.i += 1
            if self.i >= self.n:
                return None
            if not self.s[self.i].isalpha():
                ch = self.s[self.i]
                self.i += 1
                if ch in ",;:! \n\t\r":
                    return None
                if ch == "{":
                    return ("op", "{")
                if ch == "}":
                    return ("op", "}")
                if ch == "|":
                    return ("op", "||")
                if ch in "%_$&#":
                    return ("sym", ch)
                return ("op", ch)
            m = re.match(r"[A-Za-z]+\*?", self.s[self.i:])
            cmd = m.group(0)
            self.i += m.end()
            if cmd in TEX_MATH_SPACE:
                return None
            if cmd == "begin":
                env = self.read_raw_brace_text()
                return self.parse_env(env)
            if cmd in ("frac", "dfrac", "tfrac", "cfrac"):
                return ("frac", self.parse_arg(), self.parse_arg())
            if cmd == "binom":
                return ("binom", self.parse_arg(), self.parse_arg())
            if cmd == "sqrt":
                self.skip_ws()
                idx = None
                if self.i < self.n and self.s[self.i] == "[":
                    self.i += 1
                    idx = self.parse_seq(stop_tokens=("]",))
                    if self.i < self.n and self.s[self.i] == "]":
                        self.i += 1
                arg = self.parse_arg()
                return ("root", idx, arg) if idx is not None else ("sqrt", arg)
            if cmd in ACCENT_TEX:
                return ("accent", ACCENT_TEX[cmd], self.parse_arg())
            if cmd == "boxed":
                return ("boxed", self.parse_arg())
            if cmd in FONT_MAP_TEX:
                role = FONT_MAP_TEX[cmd]
                if role in ("text", "op"):
                    raw = self.read_raw_brace_text()
                    if role == "op" and ("\\" in raw and not re.fullmatch(r"[A-Za-z0-9_\\\- ]+", raw)):
                        subp = TexMathParser(raw)
                        res = subp.parse_seq()
                        self.unsupported.extend(subp.unsupported)
                        return res
                    # Normalize inline math snippets inside \text{...} (e.g. \(\Omega\), \(\delta_3\))
                    cleaned = re.sub(r"\\(?:text|mathrm|textbf|texttt)\{([^}]*)\}", r"\1", raw)
                    cleaned = re.sub(r"\\\(\\([A-Za-z]+)(?:_([0-9A-Za-z]+))?\\\)", lambda mm: mm.group(1) + (f"_{mm.group(2)}" if mm.group(2) else ""), cleaned)
                    cleaned = _norm_math_text(cleaned)
                    if cleaned == "":
                        return None
                    return ("text", cleaned)
                return ("font", role, self.parse_arg())
            if cmd == "not":
                return ("not", self.parse_atom(stop_tokens))
            if cmd == "xrightarrow":
                self.skip_ws()
                if self.i < self.n and self.s[self.i] == "[":
                    eb = self.s.find("]", self.i)
                    if eb >= 0:
                        self.i = eb + 1
                return ("arrow_labeled", "->", self.parse_arg())
            if cmd in ("overset", "underset"):
                return (cmd, self.parse_arg(), self.parse_arg())
            if cmd in ("eqref", "ref", "eqnref", "secref", "mainequation"):
                return ("ref", self.read_raw_brace_text())
            if cmd in TEX_MATH_SYMS:
                val = TEX_MATH_SYMS[cmd]
                return ("sym", val) if val[0].isalpha() else ("op", val)
            self.unsupported.append(f"\\{cmd}")
            return ("UNSUPPORTED_TEX", cmd)
        self.i += 1
        return ("sym", c)

    def parse_env(self, env: str):
        end_tag = f"\\end{{{env}}}"
        if env in ("cases", "dcases", "pmatrix", "bmatrix", "vmatrix", "matrix", "Bmatrix", "smallmatrix", "array"):
            augment = _parse_latex_array_augment(self.read_raw_brace_text()) if env == "array" else None
            kind = "cases" if env in ("cases", "dcases") else "matrix"
            delim = TEX_MATRIX_DELIMS.get(env)
            rows = []
            while self.i < self.n and not self.s.startswith(end_tag, self.i):
                row_parts = []
                while self.i < self.n and not self.s.startswith(end_tag, self.i) and not self.s.startswith(r"\\", self.i):
                    cell = self.parse_seq(stop_tokens=("&", r"\\", end_tag))
                    row_parts.append(cell)
                    if self.s.startswith("&", self.i):
                        self.i += 1
                if row_parts and not (len(row_parts) == 1 and row_parts[0] == ("seq", ())):
                    rows.append(tuple(row_parts))
                if self.s.startswith(r"\\", self.i):
                    self.i += 2
                    self.skip_ws()
                    if self.i < self.n and self.s[self.i] == "[":
                        eb = self.s.find("]", self.i)
                        if eb >= 0:
                            self.i = eb + 1
            if self.s.startswith(end_tag, self.i):
                self.i += len(end_tag)
            if kind == "cases":
                return ("cases", tuple(rows))
            return ("matrix", delim, augment, tuple(rows))
        end_idx = self.s.find(end_tag, self.i)
        if end_idx >= 0:
            self.i = end_idx + len(end_tag)
        self.unsupported.append(f"env:{env}")
        return ("UNSUPPORTED_ENV", env)


class TypMathParser:
    def __init__(self, s: str):
        self.s = s
        self.n = len(s)
        self.i = 0
        self.unsupported: list[str] = []

    def skip_ws(self) -> None:
        while self.i < self.n and self.s[self.i] in " \t\n\r":
            self.i += 1

    def parse_seq(self, stop_chars: tuple[str, ...] = ()) -> tuple:
        items = []
        while True:
            self.skip_ws()
            if self.i >= self.n:
                break
            if self.s[self.i] in stop_chars:
                break
            if self.s[self.i] == "&" and "&" not in stop_chars:
                self.i += 1
                continue
            if self.s[self.i] == "\\" and (self.i + 1 >= self.n or self.s[self.i + 1] in " \t\n\r"):
                self.i += 1
                continue
            atom = self.parse_scripted(stop_chars)
            if atom is not None:
                items.append(atom)
        return _normalize_ast(_make_seq(items))

    def parse_scripted(self, stop_chars: tuple[str, ...] = ()):
        base = self.parse_atom(stop_chars)
        if base is None:
            return None
        sub = None
        sup = None
        primes = 0
        while True:
            saved = self.i
            self.skip_ws()
            if self.i < self.n and self.s[self.i] == "'":
                primes += 1
                self.i += 1
                continue
            if self.i < self.n and self.s[self.i] == "_":
                self.i += 1
                sub = self.parse_script_arg()
            elif self.i < self.n and self.s[self.i] == "^":
                self.i += 1
                sup = self.parse_script_arg()
            else:
                self.i = saved
                break
        if primes:
            p_node = ("sym", "'" * primes)
            sup = _make_seq([sup, p_node]) if sup is not None else p_node
        return _attach_scripts(base, sub, sup)

    def parse_script_arg(self):
        self.skip_ws()
        if self.i >= self.n:
            return ("seq", ())
        if self.s[self.i] == "(":
            self.i += 1
            inner = self.parse_seq(stop_chars=(")",))
            if self.i < self.n and self.s[self.i] == ")":
                self.i += 1
            return inner
        return self.parse_atom(()) or ("seq", ())

    def _read_kw_value(self) -> str:
        start = self.i
        depth = 0
        while self.i < self.n:
            ch = self.s[self.i]
            if ch == '"':
                _, self.i = parse_typ_str_lit(self.s, self.i)
                continue
            if ch in "([":
                depth += 1
            elif ch in ")]":
                if depth == 0:
                    break
                depth -= 1
            elif ch == "," and depth == 0:
                val = self.s[start:self.i]
                self.i += 1
                return val.strip()
            self.i += 1
        return self.s[start:self.i].strip()

    def parse_call_args(self) -> list:
        self.i += 1
        args = []
        while self.i < self.n:
            self.skip_ws()
            if self.i < self.n and self.s[self.i] == ")":
                self.i += 1
                break
            m_kw = re.match(r"[A-Za-z][A-Za-z0-9_-]*\s*:", self.s[self.i:])
            if m_kw:
                self.i += m_kw.end()
                self._read_kw_value()
                continue
            args.append(self.parse_seq(stop_chars=(",", ")")))
            self.skip_ws()
            if self.i < self.n and self.s[self.i] == ",":
                self.i += 1
            elif self.i < self.n and self.s[self.i] == ")":
                self.i += 1
                break
        return args

    def parse_mat_or_cases(self, kind: str) -> tuple:
        self.i += 1
        delim: str | None = "(" if kind == "matrix" else None
        augment: int | str | None = None
        rows = []
        cur_row = []
        while self.i < self.n:
            self.skip_ws()
            if self.i < self.n and self.s[self.i] == ")":
                self.i += 1
                break
            m_kw = re.match(r"([A-Za-z][A-Za-z0-9_-]*)\s*:", self.s[self.i:])
            if m_kw:
                kw_name = m_kw.group(1)
                self.i += m_kw.end()
                raw_v = self._read_kw_value().strip().lstrip("#").strip()
                if kind == "matrix" and kw_name == "delim":
                    if raw_v == "none":
                        delim = None
                    elif len(raw_v) >= 2 and raw_v[0] == '"' and raw_v[-1] == '"':
                        delim = raw_v[1:-1]
                    else:
                        delim = raw_v
                elif kind == "matrix" and kw_name == "augment":
                    if raw_v == "none":
                        augment = None
                    elif raw_v.isdigit():
                        augment = int(raw_v)
                    else:
                        augment = raw_v
                continue
            if kind == "cases":
                cur_row.append(self.parse_seq(stop_chars=("&", ",", ")")))
                self.skip_ws()
                if self.i < self.n and self.s[self.i] == "&":
                    self.i += 1
                elif self.i < self.n and self.s[self.i] == ",":
                    rows.append(tuple(cur_row))
                    cur_row = []
                    self.i += 1
                elif self.i < self.n and self.s[self.i] == ")":
                    rows.append(tuple(cur_row))
                    cur_row = []
                    self.i += 1
                    break
            else:
                cur_row.append(self.parse_seq(stop_chars=(",", ";", ")")))
                self.skip_ws()
                if self.i < self.n and self.s[self.i] == ",":
                    self.i += 1
                elif self.i < self.n and self.s[self.i] == ";":
                    rows.append(tuple(cur_row))
                    cur_row = []
                    self.i += 1
                elif self.i < self.n and self.s[self.i] == ")":
                    rows.append(tuple(cur_row))
                    cur_row = []
                    self.i += 1
                    break
        if cur_row and not (len(cur_row) == 1 and cur_row[0] == ("seq", ())):
            rows.append(tuple(cur_row))
        if kind == "cases":
            return ("cases", tuple(rows))
        return ("matrix", delim, augment, tuple(rows))

    def parse_atom(self, stop_chars: tuple[str, ...] = ()):
        self.skip_ws()
        if self.i >= self.n:
            return None
        c = self.s[self.i]
        if c == "\\" and self.i + 1 < self.n:
            ch = self.s[self.i + 1]
            self.i += 2
            return ("op", ch)
        if c == '"':
            raw_val, self.i = parse_typ_str_lit(self.s, self.i)
            val = _norm_math_text(raw_val)
            if val == "":
                return None
            if val in (",", ";", ".", ":"):
                return ("op", val)
            if val in ("#", "%", "&", "$"):
                return ("sym", val)
            return ("text", val)
        if c == "(":
            self.i += 1
            inner = self.parse_seq(stop_chars=(")",))
            if self.i < self.n and self.s[self.i] == ")":
                self.i += 1
                return ("group", "(", inner)
            return _make_seq([("op", "("), inner])
        if c == "[":
            depth = 0
            j = self.i
            while j < self.n:
                if self.s[j] == "[":
                    depth += 1
                elif self.s[j] == "]":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            raw_in = self.s[self.i + 1:j] if j < self.n else ""
            if "$" in raw_in and j < self.n:
                self.i = j + 1
                cleaned = _norm_math_text(re.sub(r"\$([^$]+)\$", lambda mm: mm.group(1), raw_in))
                return ("text", cleaned)
            self.i += 1
            inner = self.parse_seq(stop_chars=("]",))
            if self.i < self.n and self.s[self.i] == "]":
                self.i += 1
                return ("group", "[", inner)
            return _make_seq([("op", "["), inner])
        if c == "{":
            self.i += 1
            inner = self.parse_seq(stop_chars=("}",))
            if self.i < self.n and self.s[self.i] == "}":
                self.i += 1
                return ("group", "{", inner)
            return _make_seq([("op", "{"), inner])
        if c in ")]}":
            self.i += 1
            return ("op", c)
        if c.isdigit():
            m = re.match(r"\d+(?:\.\d+)?", self.s[self.i:])
            self.i += m.end()
            return ("num", m.group(0))
        if c == "#":
            self.i += 1
            m = re.match(r"[A-Za-z][A-Za-z0-9_.-]*", self.s[self.i:])
            if not m:
                return None
            name = m.group(0)
            self.i += m.end()
            if name == "box":
                if self.i < self.n and self.s[self.i] == "(":
                    self.parse_call_args()
                if self.i < self.n and self.s[self.i] == "[":
                    self.i += 1
                    self.skip_ws()
                    if self.i < self.n and self.s[self.i] == "$":
                        self.i += 1
                        inner = self.parse_seq(stop_chars=("$",))
                        if self.i < self.n and self.s[self.i] == "$":
                            self.i += 1
                    else:
                        inner = self.parse_seq(stop_chars=("]",))
                    self.skip_ws()
                    if self.i < self.n and self.s[self.i] == "]":
                        self.i += 1
                    return ("boxed", inner)
            if name in ("eqref", "eqnref", "secref", "mainequation", "bare-ref") and self.i < self.n and self.s[self.i] == "(":
                args = self.parse_call_args()
                return ("ref", args[0][1] if args and isinstance(args[0], tuple) and args[0][0] == "text" else str(args))
            if name in TYP_MATH_SYMS:
                val = TYP_MATH_SYMS[name]
                return ("sym", val) if val[0].isalpha() else ("op", val)
            if self.i < self.n and self.s[self.i] == "(":
                self.parse_call_args()
            return ("sym", name)
        if c.isalpha():
            m = re.match(r"[A-Za-z][A-Za-z0-9]*(?:\.[A-Za-z0-9]+)*", self.s[self.i:])
            ident = m.group(0)
            self.i += m.end()
            if self.i < self.n and self.s[self.i] == "(":
                if ident == "frac":
                    args = self.parse_call_args()
                    return ("frac", args[0] if len(args) > 0 else ("seq", ()), args[1] if len(args) > 1 else ("seq", ()))
                if ident == "binom":
                    args = self.parse_call_args()
                    return ("binom", args[0], args[1])
                if ident == "sqrt":
                    args = self.parse_call_args()
                    return ("sqrt", args[0])
                if ident == "root":
                    args = self.parse_call_args()
                    return ("root", args[0], args[1])
                if ident == "abs":
                    args = self.parse_call_args()
                    return ("group", "|", args[0])
                if ident == "norm":
                    args = self.parse_call_args()
                    return ("group", "||", args[0])
                if ident == "floor":
                    args = self.parse_call_args()
                    return ("group", "floor", args[0])
                if ident == "ceil":
                    args = self.parse_call_args()
                    return ("group", "ceil", args[0])
                if ident in ("mid", "lr", "stretch"):
                    args = self.parse_call_args()
                    return args[0] if len(args) == 1 else _make_seq(args)
                if ident == "mat":
                    return self.parse_mat_or_cases("matrix")
                if ident == "cases":
                    return self.parse_mat_or_cases("cases")
                if ident == "attach":
                    self.i += 1
                    pos_args, kw_args = [], {}
                    while self.i < self.n:
                        self.skip_ws()
                        if self.i < self.n and self.s[self.i] == ")":
                            self.i += 1
                            break
                        m_kw = re.match(r"([A-Za-z][A-Za-z0-9_-]*)\s*:", self.s[self.i:])
                        if m_kw:
                            k = m_kw.group(1)
                            self.i += m_kw.end()
                            kw_args[k] = self.parse_seq(stop_chars=(",", ")"))
                        else:
                            pos_args.append(self.parse_seq(stop_chars=(",", ")")))
                        self.skip_ws()
                        if self.i < self.n and self.s[self.i] == ",":
                            self.i += 1
                        elif self.i < self.n and self.s[self.i] == ")":
                            self.i += 1
                            break
                    base_a = pos_args[0] if pos_args else ("seq", ())
                    if base_a == ("op", "->") and "t" in kw_args:
                        return ("arrow_labeled", "->", kw_args["t"])
                    return ("attach", base_a, tuple(sorted(kw_args.items())))
                if ident in ACCENT_TYP:
                    args = self.parse_call_args()
                    return ("accent", ACCENT_TYP[ident], args[0] if args else ("seq", ()))
                if ident in FONT_MAP_TYP:
                    role = FONT_MAP_TYP[ident]
                    raw_arg_start = self.i
                    args = self.parse_call_args()
                    raw_arg = self.s[raw_arg_start:self.i]
                    arg0 = args[0] if args else ("seq", ())
                    if role in ("text", "op"):
                        if isinstance(arg0, tuple) and arg0[0] in ("text", "sym"):
                            return arg0
                        if role == "op":
                            return arg0
                        return ("text", str(arg0))
                    if (
                        ident == "bold"
                        and isinstance(arg0, tuple)
                        and arg0[0] == "sym"
                        and len(arg0[1]) == 1
                        and arg0[1].isalpha()
                        and "upright(" not in raw_arg
                    ):
                        return ("font", "bf_it", arg0)
                    return ("font", role, arg0)
                if ident in ("limits", "scripts", "display", "inline", "accent"):
                    args = self.parse_call_args()
                    return args[0] if len(args) == 1 else _make_seq(args)
            if ident in TYP_MATH_SPACE:
                return None
            if ident in TYP_MATH_SYMS:
                val = TYP_MATH_SYMS[ident]
                return ("sym", val) if val[0].isalpha() else ("op", val)
            if len(ident) == 1:
                return ("sym", ident)
            self.unsupported.append(ident)
            return ("UNSUPPORTED_TYP", ident)
        if c in "^_":
            self.i += 1
            arg = self.parse_script_arg()
            return ("sup" if c == "^" else "sub", ("empty",), arg)
        if c in "+-=<>/*|,;:!?~.":
            self.i += 1
            return ("op", c)
        self.i += 1
        return ("sym", c)


def parse_tex_math_ast(expr: str) -> tuple[tuple, list[str]]:
    p = TexMathParser(expr)
    return p.parse_seq(), p.unsupported


def parse_typst_math_ast(expr: str) -> tuple[tuple, list[str]]:
    p = TypMathParser(expr)
    return p.parse_seq(), p.unsupported


# =============================================================================
# Unified Ordered Content Stream Extractors (Prose + Punct + Code + Math AST)
# Preserves ALL words (length >= 1), exact order, exact case, punctuation,
# verbatim CLI commands, refs, citations, and ALL inline/display Math ASTs.
# =============================================================================

def _norm_image_path(path: str, base_dir: str) -> str:
    """Repository-root-relative POSIX path of an included image (TeX relative to its driver dir; Typst root-absolute)."""
    p = path.strip().replace("\\", "/")
    if p.startswith("/"):
        p = p.lstrip("/")
    elif base_dir:
        p = base_dir + "/" + p
    return posixpath.normpath(p)


def _emit_prose_tokens(text: str, tokens: list[tuple]) -> None:
    t = norm_prose_typography(text)
    for m in re.finditer(r"[A-Za-z0-9]+(?:['][A-Za-z]+)?|[;:.,?!]", t):
        tok = m.group(0)
        if tok in ";:.,?!":
            tokens.append(("P", tok))
        else:
            tokens.append(("W", tok))


def _parse_latex_col_math_flags(col_spec: str) -> list[bool]:
    """Return per-column boolean indicating LaTeX `>{$}...<{$}` auto-math columns."""
    flags: list[bool] = []
    i = 0
    n = len(col_spec)
    pending_math = False
    while i < n:
        c = col_spec[i]
        if c in " \t\n\r|!":
            i += 1
            continue
        if c == ">":
            grp, i = read_balanced_group(col_spec, i + 1, "{", "}")
            if "$" in grp:
                pending_math = True
            continue
        if c == "<":
            _, i = read_balanced_group(col_spec, i + 1, "{", "}")
            continue
        if c == "@":
            _, i = read_balanced_group(col_spec, i + 1, "{", "}")
            continue
        if c in "pbm":
            _, i = read_balanced_group(col_spec, i + 1, "{", "}")
            flags.append(pending_math)
            pending_math = False
            continue
        if c in "lcrX":
            flags.append(pending_math)
            pending_math = False
            i += 1
            continue
        i += 1
    return flags


def _is_escaped(s: str, idx: int) -> bool:
    """Return True iff character at s[idx] is preceded by an odd number of backslashes."""
    bs = 0
    k = idx - 1
    while k >= 0 and s[k] == "\\":
        bs += 1
        k -= 1
    return (bs % 2) == 1


def _extract_tex_flowchart(tikz_body: str, fname: str) -> tuple[tuple, list[str]]:
    """Parse a TikZ schematic into ordered node token tuples + index-mapped directed edges."""
    node_ids: dict[str, int] = {}
    nodes: list[tuple] = []
    edges: list[tuple[int, int]] = []
    unsup: list[str] = []
    i = 0
    n = len(tikz_body)
    while i < n:
        if tikz_body.startswith(r"\node", i):
            j = i + len(r"\node")
            while j < n and tikz_body[j] in " \t\n\r":
                j += 1
            if j < n and tikz_body[j] == "[":
                _, j = read_balanced_group(tikz_body, j, "[", "]")
            while j < n and tikz_body[j] in " \t\n\r":
                j += 1
            nid, j = read_balanced_group(tikz_body, j, "(", ")")
            nid = nid.strip()
            body, j = read_balanced_group(tikz_body, j, "{", "}")
            ntoks, nunsup = extract_tex_ordered(body, fname)
            unsup.extend(nunsup)
            require(nid not in node_ids, f"Duplicate TikZ node id {nid!r} in {fname}")
            node_ids[nid] = len(nodes)
            nodes.append(tuple(ntoks))
            i = j
            continue
        if tikz_body.startswith(r"\draw", i):
            j = i + len(r"\draw")
            while j < n and tikz_body[j] in " \t\n\r":
                j += 1
            opts = ""
            if j < n and tikz_body[j] == "[":
                opts, j = read_balanced_group(tikz_body, j, "[", "]")
            semi = tikz_body.find(";", j)
            require(semi >= 0, f"Unterminated \\draw in {fname}")
            stmt = tikz_body[j:semi]
            m_edge = re.fullmatch(r"\s*\(\s*([^)]+?)\s*\)\s*--\s*\(\s*([^)]+?)\s*\)\s*", stmt)
            require(m_edge is not None, f"Unsupported TikZ \\draw statement in {fname}: {stmt!r}")
            src, dst = m_edge.group(1).strip(), m_edge.group(2).strip()
            require(src in node_ids and dst in node_ids, f"Unknown TikZ edge endpoint ({src!r}, {dst!r}) in {fname}")
            if "-{Latex}" in opts or "->" in opts:
                edges.append((node_ids[src], node_ids[dst]))
            elif "{Latex}-" in opts or "<-" in opts:
                edges.append((node_ids[dst], node_ids[src]))
            else:
                raise ValueError(f"Unsupported TikZ arrow direction {opts!r} in {fname}")
            i = semi + 1
            continue
        i += 1
    require(len(nodes) > 0 and len(edges) > 0, f"Empty TikZ flowchart parsed in {fname}")
    return ("FLOWCHART", tuple(nodes), tuple(edges)), unsup


def _extract_typst_flowchart(paren_arg: str, fname: str, root: Path | None = None) -> tuple[tuple, list[str]]:
    """Parse #aod-flowchart(...) into ordered node token tuples + index-mapped directed edges."""
    _, pos = _typ_split_args(paren_arg)
    require(len(pos) == 2, f"Expected 2 positional arguments (nodes, edges) in #aod-flowchart in {fname}, got {len(pos)}")
    nodes_raw, edges_raw = pos[0].strip(), pos[1].strip()
    require(nodes_raw.startswith("(") and nodes_raw.endswith(")"), f"Malformed flowchart nodes tuple in {fname}")
    require(edges_raw.startswith("(") and edges_raw.endswith(")"), f"Malformed flowchart edges tuple in {fname}")
    _, node_entries = _typ_split_args(nodes_raw[1:-1])
    _, edge_entries = _typ_split_args(edges_raw[1:-1])

    node_ids: dict[str, int] = {}
    nodes: list[tuple] = []
    edges: list[tuple[int, int]] = []
    unsup: list[str] = []
    for entry in node_entries:
        e = entry.strip()
        require(e.startswith("(") and e.endswith(")"), f"Malformed flowchart node dict in {fname}: {e[:60]!r}")
        nd, npos = _typ_split_args(e[1:-1])
        require(not npos and "id" in nd and "body" in nd, f"Flowchart node missing id/body in {fname}")
        nid, _ = parse_typ_str_lit(nd["id"].strip(), 0)
        b_raw = nd["body"].strip()
        require(b_raw.startswith("[") and b_raw.endswith("]"), f"Flowchart node body must be [...] in {fname}")
        ntoks, nunsup = extract_typst_ordered(b_raw[1:-1], fname, root=root)
        unsup.extend(nunsup)
        require(nid not in node_ids, f"Duplicate flowchart node id {nid!r} in {fname}")
        node_ids[nid] = len(nodes)
        nodes.append(tuple(ntoks))
    for entry in edge_entries:
        e = entry.strip()
        require(e.startswith("(") and e.endswith(")"), f"Malformed flowchart edge dict in {fname}: {e[:60]!r}")
        ed, epos = _typ_split_args(e[1:-1])
        require(not epos and "from" in ed and "to" in ed, f"Flowchart edge missing from/to in {fname}")
        src, _ = parse_typ_str_lit(ed["from"].strip(), 0)
        dst, _ = parse_typ_str_lit(ed["to"].strip(), 0)
        require(src in node_ids and dst in node_ids, f"Unknown flowchart edge endpoint ({src!r}, {dst!r}) in {fname}")
        edges.append((node_ids[src], node_ids[dst]))
    require(len(nodes) > 0 and len(edges) > 0, f"Empty #aod-flowchart parsed in {fname}")
    return ("FLOWCHART", tuple(nodes), tuple(edges)), unsup


_LATEX_CODE_UNESCAPE_RE = re.compile(
    r"\\allowbreak\{\}|\\allowbreak(?![A-Za-z])"
    r"|\\textasciicircum\{\}|\\textasciitilde\{\}|\\textbackslash\{\}"
    r"|\\([_\-%{}$&#])"
)


def _unescape_latex_code(arg: str) -> str:
    """Invert typ2tex escape_latex_text(..., in_texttt=True) in a single pass."""
    def _repl(m: re.Match) -> str:
        tok = m.group(0)
        if tok.startswith(r"\allowbreak"):
            return ""
        if tok == r"\textasciicircum{}":
            return "^"
        if tok == r"\textasciitilde{}":
            return "~"
        if tok == r"\textbackslash{}":
            return "\\"
        return m.group(1)

    return _LATEX_CODE_UNESCAPE_RE.sub(_repl, arg)


_EXTRACT_TEX_CACHE: dict[tuple[str, str, bool], tuple[tuple, tuple[str, ...]]] = {}


def extract_tex_ordered(tex_raw: str, fname: str = "", emit_boundaries: bool = False) -> tuple[list[tuple], list[str]]:
    _cache_key = (hashlib.sha256(tex_raw.encode("utf-8")).hexdigest(), fname, bool(emit_boundaries))
    _cached = _EXTRACT_TEX_CACHE.get(_cache_key)
    if _cached is not None:
        return list(_cached[0]), list(_cached[1])
    t = strip_tex_comments(tex_raw)
    t = re.sub(r"\\endfirsthead.*?\\endhead", "", t, flags=re.S)
    tokens: list[tuple] = []
    unsup_math: list[str] = []
    buf: list[str] = []

    def flush_buf() -> None:
        if buf:
            _emit_prose_tokens("".join(buf), tokens)
            buf.clear()

    def emit_br() -> None:
        if emit_boundaries:
            flush_buf()
            tokens.append(("BR",))

    def emit_math(expr: str) -> None:
        ast_m, u = parse_tex_math_ast(expr)
        unsup_math.extend(u)
        if ast_m == ("sym", "AOD:SADARop"):
            tokens.append(("W", "SADAR"))
        else:
            tokens.append(("MATH", ast_m))

    i = 0
    n = len(t)
    while i < n:
        c = t[i]
        if t.startswith(r"\[", i):
            flush_buf()
            end_i = t.find(r"\]", i + 2)
            require(end_i >= 0, f"Unclosed \\[ in {fname}")
            emit_math(t[i + 2:end_i])
            i = end_i + 2
            continue
        if t.startswith(r"\(", i):
            flush_buf()
            end_i = t.find(r"\)", i + 2)
            require(end_i >= 0, f"Unclosed \\( in {fname}")
            emit_math(t[i + 2:end_i])
            i = end_i + 2
            continue
        if c == "$" and not _is_escaped(t, i):
            flush_buf()
            if i + 1 < n and t[i + 1] == "$":
                end_i = t.find("$$", i + 2)
                require(end_i >= 0, f"Unclosed $$ in {fname}")
                body = t[i + 2:end_i]
                i = end_i + 2
            else:
                j = i + 1
                while j < n:
                    if t[j] == "\\" and j + 1 < n:
                        j += 2
                        continue
                    if t[j] == "$":
                        break
                    j += 1
                require(j < n, f"Unclosed $ in {fname}")
                body = t[i + 1:j]
                i = j + 1
            emit_math(body)
            continue
        if c == "\\":
            if i + 1 < n and not t[i + 1].isalpha():
                ch = t[i + 1]
                i += 2
                if ch == "\\":
                    while i < n and t[i] in " \t":
                        i += 1
                    if i < n and t[i] == "[":
                        eb = t.find("]", i)
                        if eb >= 0:
                            i = eb + 1
                    if emit_boundaries:
                        emit_br()
                    else:
                        buf.append(" ")
                elif ch in "_%&$-#{}":
                    buf.append(ch)
                else:
                    buf.append(" ")
                continue
            m = re.match(r"\\([A-Za-z]+\*?)", t[i:])
            if m:
                cmd = m.group(1)
                i += m.end()
                if cmd == "begin":
                    env, i = read_balanced_group(t, i)
                    if env == "tikzpicture":
                        flush_buf()
                        end_tag = r"\end{tikzpicture}"
                        end_i = t.find(end_tag, i)
                        require(end_i >= 0, f"Unclosed tikzpicture in {fname}")
                        if not emit_boundaries:
                            fc_tok, fc_unsup = _extract_tex_flowchart(t[i:end_i], fname)
                            tokens.append(fc_tok)
                            unsup_math.extend(fc_unsup)
                        else:
                            emit_br()
                        i = end_i + len(end_tag)
                        continue
                    if env in ("equation", "equation*", "align", "align*", "gather", "gather*"):
                        flush_buf()
                        end_tag = f"\\end{{{env}}}"
                        end_i = t.find(end_tag, i)
                        require(end_i >= 0, f"Unclosed {env} in {fname}")
                        emit_math(t[i:end_i])
                        i = end_i + len(end_tag)
                        continue
                    if env == "quote":
                        end_tag = r"\end{quote}"
                        end_i = t.find(end_tag, i)
                        qbody = t[i:end_i]
                        if r"\ttfamily" in qbody:
                            flush_buf()
                            cmd_str = re.sub(r"\\(?:small|ttfamily|footnotesize|normalsize)\b", "", qbody)
                            cmd_str = cmd_str.replace(r"\_", "_").strip()
                            tokens.append(("CODE", re.sub(r"\s+", " ", cmd_str)))
                            i = end_i + len(end_tag)
                            continue
                        emit_br()
                    if env == "abstract":
                        emit_br()
                        buf.append(" Abstract ")
                        emit_br()
                    elif env in ("tabular", "longtable", "tabularx"):
                        emit_br()
                        if env == "tabularx":
                            _, i = read_balanced_group(t, i)
                            col_spec, i = read_balanced_group(t, i)
                        else:
                            while i < n and t[i] in " \t\n\r":
                                i += 1
                            if i < n and t[i] == "[":
                                _, i = read_balanced_group(t, i, "[", "]")
                            col_spec, i = read_balanced_group(t, i)
                        col_flags = _parse_latex_col_math_flags(col_spec)
                        if any(col_flags):
                            flush_buf()
                            end_tag = f"\\end{{{env}}}"
                            end_i = t.find(end_tag, i)
                            require(end_i >= 0, f"Unclosed {env} in {fname}")
                            tbody = t[i:end_i]
                            tbody = re.sub(r"\\(?:toprule|midrule|bottomrule|hline)\b", "", tbody)
                            for raw_row in re.split(r"\\\\(?:\[[^\]]*\])?", tbody):
                                row = raw_row.strip()
                                if not row:
                                    continue
                                cells = row.split("&")
                                for ci, cell in enumerate(cells):
                                    c_str = cell.strip()
                                    if not c_str:
                                        continue
                                    if ci < len(col_flags) and col_flags[ci]:
                                        emit_math(c_str)
                                    else:
                                        sub_t, sub_u = extract_tex_ordered(c_str, fname, emit_boundaries=emit_boundaries)
                                        tokens.extend(sub_t)
                                        unsup_math.extend(sub_u)
                                    emit_br()
                                emit_br()
                            i = end_i + len(end_tag)
                            continue
                    elif env in ("table", "table*", "figure", "figure*"):
                        emit_br()
                        while i < n and t[i] in " \t\n\r":
                            i += 1
                        if i < n and t[i] == "[":
                            _, i = read_balanced_group(t, i, "[", "]")
                    elif env == "definition":
                        emit_br()
                        while i < n and t[i] in " \t\n\r":
                            i += 1
                        if i < n and t[i] == "[":
                            title, i = read_balanced_group(t, i, "[", "]")
                            flush_buf()
                            sub_t, sub_u = extract_tex_ordered(title, fname, emit_boundaries=emit_boundaries)
                            tokens.extend(sub_t)
                            unsup_math.extend(sub_u)
                            emit_br()
                    elif env == "noteblock":
                        emit_br()
                        title, i = read_balanced_group(t, i)
                        flush_buf()
                        sub_t, sub_u = extract_tex_ordered(title, fname, emit_boundaries=emit_boundaries)
                        tokens.extend(sub_t)
                        unsup_math.extend(sub_u)
                        emit_br()
                    elif env == "minipage":
                        while i < n and t[i] in " \t\n\r":
                            i += 1
                        if i < n and t[i] == "[":
                            _, i = read_balanced_group(t, i, "[", "]")
                        _, i = read_balanced_group(t, i)
                    elif env in ("enumerate", "itemize"):
                        emit_br()
                        while i < n and t[i] in " \t\n\r":
                            i += 1
                        if i < n and t[i] == "[":
                            _, i = read_balanced_group(t, i, "[", "]")
                    continue
                if cmd == "end":
                    env_end, i = read_balanced_group(t, i)
                    if env_end in ("tabular", "longtable", "tabularx", "table", "table*", "figure", "figure*",
                                   "itemize", "enumerate", "quote", "abstract", "definition", "noteblock"):
                        emit_br()
                    continue
                if cmd in ("texttt", "path", "url"):
                    flush_buf()
                    arg, i = read_balanced_group(t, i)
                    tokens.append(("CODE", _unescape_latex_code(arg).strip()))
                    continue
                if cmd == "texorpdfstring":
                    a_arg, i = read_balanced_group(t, i)
                    _, i = read_balanced_group(t, i)
                    flush_buf()
                    sub_t, sub_u = extract_tex_ordered(a_arg, fname, emit_boundaries=emit_boundaries)
                    tokens.extend(sub_t)
                    unsup_math.extend(sub_u)
                    continue
                if cmd == "href":
                    flush_buf()
                    _, i = read_balanced_group(t, i)
                    disp_arg, i = read_balanced_group(t, i)
                    m_tt = re.fullmatch(r"\\texttt\{(.*)\}", disp_arg.strip())
                    if m_tt:
                        tokens.append(("CODE", _unescape_latex_code(m_tt.group(1))))
                    else:
                        _emit_prose_tokens(disp_arg, tokens)
                    continue
                if cmd in ("eqref", "eqnref", "secref", "appref", "figref", "tabref", "ref",
                           "mainequation", "mainsection", "mainappendix", "maintable"):
                    flush_buf()
                    rid, i = read_balanced_group(t, i)
                    tokens.append(("REF", rid.strip()))
                    continue
                if cmd == "cite":
                    flush_buf()
                    supp = None
                    while i < n and t[i] in " \t\n\r":
                        i += 1
                    if i < n and t[i] == "[":
                        supp, i = read_balanced_group(t, i, "[", "]")
                    keys, i = read_balanced_group(t, i)
                    tokens.append(("CITE", tuple(k.strip() for k in keys.split(",") if k.strip())))
                    if supp:
                        _emit_prose_tokens(re.sub(r"\\S", " ", supp), tokens)
                    continue
                if cmd == "includegraphics":
                    flush_buf()
                    while i < n and t[i] in " \t\n\r":
                        i += 1
                    if i < n and t[i] == "[":
                        _, i = read_balanced_group(t, i, "[", "]")
                    gpath = ""
                    if i < n and t[i] == "{":
                        gpath, i = read_balanced_group(t, i)
                    tokens.append(("IMG", _norm_image_path(gpath.strip(), "manual" if fname.startswith("manual/") else "")))
                    continue
                if cmd in ("label", "input", "include", "vspace", "hspace",
                           "setlength", "addtolength", "renewcommand", "newcommand", "captionsetup",
                           "pagestyle", "thispagestyle", "setcounter", "addtocounter", "phantomsection",
                           "hypersetup", "bibliographystyle", "bibliography", "documentclass", "usepackage"):
                    while i < n and t[i] in " \t\n\r":
                        i += 1
                    if i < n and t[i] == "[":
                        _, i = read_balanced_group(t, i, "[", "]")
                    if i < n and t[i] == "{":
                        _, i = read_balanced_group(t, i)
                    if cmd in ("setlength", "addtolength", "renewcommand", "newcommand", "setcounter", "addtocounter"):
                        if i < n and t[i] == "{":
                            _, i = read_balanced_group(t, i)
                    continue
                if cmd == "item":
                    emit_br()
                    buf.append(" ")
                    continue
                if emit_boundaries and cmd == "aodnoteblock":
                    emit_br()
                    if i < n and t[i] == "{":
                        title_arg, i = read_balanced_group(t, i)
                        sub_t, sub_u = extract_tex_ordered(title_arg, fname, emit_boundaries=True)
                        tokens.extend(sub_t)
                        unsup_math.extend(sub_u)
                    emit_br()
                    if i < n and t[i] == "{":
                        body_arg, i = read_balanced_group(t, i)
                        sub_t, sub_u = extract_tex_ordered(body_arg, fname, emit_boundaries=True)
                        tokens.extend(sub_t)
                        unsup_math.extend(sub_u)
                    emit_br()
                    continue
                if emit_boundaries and cmd in ("section", "subsection", "subsubsection", "paragraph",
                                               "caption", "footnote"):
                    while i < n and t[i] in " \t\n\r":
                        i += 1
                    if i < n and t[i] == "[":
                        _, i = read_balanced_group(t, i, "[", "]")
                    emit_br()
                    if i < n and t[i] == "{":
                        blk_arg, i = read_balanced_group(t, i)
                        sub_t, sub_u = extract_tex_ordered(blk_arg, fname, emit_boundaries=True)
                        tokens.extend(sub_t)
                        unsup_math.extend(sub_u)
                    emit_br()
                    continue
                if cmd in ("section", "subsection", "subsubsection", "paragraph", "textbf", "textit",
                           "emph", "textrm", "textsc", "text", "mathrm", "caption", "footnote", "mbox", "multicolumn"):
                    if cmd == "multicolumn":
                        _, i = read_balanced_group(t, i)
                        _, i = read_balanced_group(t, i)
                    while i < n and t[i] in " \t\n\r":
                        i += 1
                    if i < n and t[i] == "[":
                        _, i = read_balanced_group(t, i, "[", "]")
                    buf.append(" ")
                    continue
                if cmd == "SADARop":
                    buf.append(" SADAR ")
                    continue
                if cmd == "ADARop":
                    buf.append(" ADAR ")
                    continue
                if cmd == "RCDop":
                    buf.append(" RCD ")
                    continue
                if cmd == "AoD":
                    buf.append(" AoD ")
                    continue
                if cmd == "AFC":
                    buf.append(" AFC ")
                    continue
                if cmd == "AOm":
                    buf.append(" AOmega ")
                    continue
                if cmd == "AODDocumentAuthor":
                    buf.append(" Reginald Poyau ")
                    continue
                if cmd == "AODDocumentDate":
                    buf.append(" ")
                    continue
                if cmd in ("textendash", "textemdash"):
                    buf.append("-")
                    continue
                if cmd == "textasciicircum":
                    if i + 1 < n and t[i:i + 2] == "{}":
                        i += 2
                    buf.append("^")
                    continue
                if cmd == "textasciitilde":
                    if i + 1 < n and t[i:i + 2] == "{}":
                        i += 2
                    buf.append("~")
                    continue
                if cmd == "textbackslash":
                    if i + 1 < n and t[i:i + 2] == "{}":
                        i += 2
                    buf.append("\\")
                    continue
                if cmd == "allowbreak":
                    if i + 1 < n and t[i:i + 2] == "{}":
                        i += 2
                    continue
                buf.append(" ")
                continue
        if c == "&":
            if emit_boundaries:
                emit_br()
            else:
                buf.append(" ")
            i += 1
            continue
        if c in "{}~":
            buf.append(" ")
            i += 1
            continue
        buf.append(c)
        i += 1
    flush_buf()
    _EXTRACT_TEX_CACHE[_cache_key] = (tuple(tokens), tuple(unsup_math))
    return tokens, unsup_math


def _parse_csv_cell_spec_parity(raw: str, where: str, depth: int = 0) -> dict:
    """Parse one declarative cell spec from #aod-csv-table(cells: (...)) (fail-closed)."""
    require(depth <= 4, f"{where}: aod-csv-table cell spec recursion depth exceeded")
    s = raw.strip()
    lit = _parse_exact_typ_str_lit(s)
    if lit is not None:
        require(bool(CSV_TABLE_COL_RE.fullmatch(lit)), f"{where}: aod-csv-table column name {lit!r} is invalid")
        return {"kind": "plain", "col": lit}
    require(
        s.startswith("(") and s.endswith(")") and _typ_balanced(s, 0, "(", ")") == len(s),
        f"{where}: malformed aod-csv-table cell spec: {s[:60]!r}",
    )
    nd, npos = _typ_split_args(s[1:-1])
    require(not npos and "kind" in nd, f"{where}: aod-csv-table cell spec requires named `kind:` and no positional args")
    kind = _parse_exact_typ_str_lit(nd["kind"])
    require(kind is not None, f"{where}: aod-csv-table cell spec `kind` must be a string literal")

    def _req_col(key: str) -> str:
        require(key in nd, f"{where}: aod-csv-table `{kind}` spec missing `{key}:`")
        v = _parse_exact_typ_str_lit(nd[key])
        require(
            v is not None and bool(CSV_TABLE_COL_RE.fullmatch(v)),
            f"{where}: aod-csv-table `{kind}` key `{key}` must be a literal column identifier",
        )
        return v

    keys = set(nd)
    if kind in CSV_TABLE_SINGLE_COL_KINDS:
        require(keys == {"kind", "col"}, f"{where}: aod-csv-table `{kind}` spec must have exact keys (kind, col), got {sorted(keys)}")
        return {"kind": kind, "col": _req_col("col")}
    if kind == "arrow":
        require(keys == {"kind", "left", "right"}, f"{where}: aod-csv-table `arrow` spec must have exact keys (kind, left, right)")
        return {"kind": "arrow", "left": _req_col("left"), "right": _req_col("right")}
    if kind == "wrap-paren":
        require(keys == {"kind", "col", "paren"}, f"{where}: aod-csv-table `wrap-paren` spec must have exact keys (kind, col, paren)")
        return {"kind": "wrap-paren", "col": _req_col("col"), "paren": _req_col("paren")}
    if kind == "stack":
        require(
            {"kind", "top", "bottom"} <= keys <= {"kind", "top", "bottom", "style"},
            f"{where}: aod-csv-table `stack` spec keys {sorted(keys)} not allowed",
        )
        style = _parse_exact_typ_str_lit(nd["style"]) if "style" in nd else "plain"
        require(style in CSV_TABLE_STACK_STYLES, f"{where}: unsupported aod-csv-table `stack` style {style!r}")
        return {"kind": "stack", "top": _req_col("top"), "bottom": _req_col("bottom"), "style": style}
    if kind == "tuple":
        require(keys == {"kind", "cols"}, f"{where}: aod-csv-table `tuple` spec must have exact keys (kind, cols)")
        ct = nd["cols"].strip()
        require(
            ct.startswith("(") and ct.endswith(")") and _typ_balanced(ct, 0, "(", ")") == len(ct),
            f"{where}: aod-csv-table `tuple` cols must be a literal tuple",
        )
        cnd, cpos = _typ_split_args(ct[1:-1])
        require(not cnd and bool(cpos), f"{where}: aod-csv-table `tuple` cols must be a non-empty positional tuple")
        cols: list[str] = []
        for item in cpos:
            cname = _parse_exact_typ_str_lit(item)
            require(
                cname is not None and bool(CSV_TABLE_COL_RE.fullmatch(cname)),
                f"{where}: aod-csv-table `tuple` column {item!r} must be a literal column identifier",
            )
            cols.append(cname)
        return {"kind": "tuple", "cols": cols}
    if kind == "slot":
        require(keys == {"kind", "edge", "sigma"}, f"{where}: aod-csv-table `slot` spec must have exact keys (kind, edge, sigma)")
        return {"kind": "slot", "edge": _req_col("edge"), "sigma": _req_col("sigma")}
    if kind == "sweep-shed":
        require(keys == {"kind", "sweep", "shed"}, f"{where}: aod-csv-table `sweep-shed` spec must have exact keys (kind, sweep, shed)")
        return {"kind": "sweep-shed", "sweep": _req_col("sweep"), "shed": _req_col("shed")}
    if kind == "math-eq":
        require(keys == {"kind", "lhs", "col"}, f"{where}: aod-csv-table `math-eq` spec must have exact keys (kind, lhs, col)")
        require(_is_exact_typ_content_block(nd["lhs"]), f"{where}: aod-csv-table `math-eq` lhs must be [...]")
        return {"kind": "math-eq", "lhs": nd["lhs"].strip()[1:-1], "col": _req_col("col")}
    if kind == "union-cur":
        require(
            {"kind", "union", "cur"} <= keys <= {"kind", "union", "cur", "lhs"},
            f"{where}: aod-csv-table `union-cur` spec keys {sorted(keys)} not allowed",
        )
        lhs_inner = None
        if "lhs" in nd:
            require(_is_exact_typ_content_block(nd["lhs"]), f"{where}: aod-csv-table `union-cur` lhs must be [...]")
            lhs_inner = nd["lhs"].strip()[1:-1]
        return {"kind": "union-cur", "union": _req_col("union"), "cur": _req_col("cur"), "lhs": lhs_inner}
    if kind == "when":
        require(
            keys == {"kind", "col", "eq", "then", "otherwise"},
            f"{where}: aod-csv-table `when` spec must have exact keys (kind, col, eq, then, otherwise)",
        )
        eq_val = _parse_exact_typ_str_lit(nd["eq"])
        require(eq_val is not None, f"{where}: aod-csv-table `when` eq must be a string literal")
        return {
            "kind": "when",
            "col": _req_col("col"),
            "eq": eq_val,
            "then": _parse_csv_cell_spec_parity(nd["then"], where, depth + 1),
            "otherwise": _parse_csv_cell_spec_parity(nd["otherwise"], where, depth + 1),
        }
    raise ValueError(f"{where}: unsupported aod-csv-table cell spec kind {kind!r}")


_EXTRACT_TYPST_CACHE: dict[tuple[str, str, bool], tuple[tuple, tuple[str, ...]]] = {}


def extract_typst_ordered(
    typ_raw: str, fname: str = "", root: Path | None = None, *, emit_boundaries: bool = False
) -> tuple[list[tuple], list[str]]:
    _is_pure = (
        "aod-csv-table" not in typ_raw
        and "csv(" not in typ_raw
        and "#include" not in typ_raw
        and "read(" not in typ_raw
    )
    _cache_key = (
        (hashlib.sha256(typ_raw.encode("utf-8")).hexdigest(), fname, bool(emit_boundaries))
        if _is_pure
        else None
    )
    if _cache_key is not None:
        _cached = _EXTRACT_TYPST_CACHE.get(_cache_key)
        if _cached is not None:
            return list(_cached[0]), list(_cached[1])
    base_root = (ROOT if root is None else Path(root)).resolve()
    t = strip_typst_comments(typ_raw)
    tokens: list[tuple] = []
    unsup_math: list[str] = []
    buf: list[str] = []

    def flush_buf() -> None:
        if buf:
            _emit_prose_tokens("".join(buf), tokens)
            buf.clear()

    def emit_br() -> None:
        if emit_boundaries:
            flush_buf()
            tokens.append(("BR",))

    def emit_math(expr: str) -> None:
        ast_m, u = parse_typst_math_ast(expr)
        unsup_math.extend(u)
        tokens.append(("MATH", ast_m))

    def emit_csv_text(text: str) -> None:
        cleaned = text.replace("\u200b", "")
        for part in re.split(r"([\u2212\u2194\u03a9])", cleaned):
            if not part:
                continue
            if part == "\u2212":
                flush_buf()
                tokens.append(("MATH", ("op", "-")))
            elif part == "\u2194":
                flush_buf()
                tokens.append(("MATH", ("op", "<->")))
            elif part == "\u03a9":
                flush_buf()
                tokens.append(("MATH", ("sym", "Omega")))
            else:
                buf.append(part)
        buf.append(" ")

    def emit_csv_cell(row: dict[str, str], spec: dict) -> None:
        def _col(col_name: str) -> str:
            require(col_name in row, f"{fname}: CSV row missing declared column {col_name!r}")
            return row[col_name]

        k = spec["kind"]
        if k in ("plain", "wrap"):
            emit_csv_text(_col(spec["col"]))
            return
        if k in ("raw", "raw-wrap"):
            flush_buf()
            tokens.append(("CODE", _col(spec["col"]).strip()))
            return
        if k == "minus":
            emit_csv_text(_col(spec["col"]).replace("-", "\u2212"))
            return
        if k == "signed":
            v = _col(spec["col"])
            if v == "0":
                emit_csv_text("0")
            elif v.startswith("-"):
                emit_csv_text("\u2212" + v[1:])
            elif v.startswith("+"):
                emit_csv_text(v)
            else:
                emit_csv_text("+" + v)
            return
        if k == "rat":
            emit_csv_text(_col(spec["col"]).replace("-", "\u2212"))
            return
        if k == "vec":
            emit_csv_text(_col(spec["col"]).replace(",", ", ").replace("-", "\u2212"))
            return
        if k == "arrow":
            emit_csv_text(_col(spec["left"]))
            flush_buf()
            tokens.append(("MATH", ("op", "->")))
            emit_csv_text(_col(spec["right"]))
            return
        if k == "wrap-paren":
            emit_csv_text(f"{_col(spec['col'])} ({_col(spec['paren'])})")
            return
        if k == "stack":
            st = spec["style"]
            if st == "plain":
                emit_csv_text(_col(spec["top"]))
                emit_csv_text(_col(spec["bottom"]))
                return
            if st == "raw-wrap":
                flush_buf()
                tokens.append(("CODE", _col(spec["top"]).strip()))
                tokens.append(("CODE", _col(spec["bottom"]).strip()))
                return
            if st == "wrap-sub-paren":
                emit_csv_text(_col(spec["top"]))
                emit_csv_text(f"({_col(spec['bottom'])})")
                return
            raise ValueError(f"{fname}: unsupported aod-csv-table stack style {st!r}")
        if k == "tuple":
            emit_csv_text("(" + ", ".join(_col(c).replace("-", "\u2212") for c in spec["cols"]) + ")")
            return
        if k == "slot":
            e = _col(spec["edge"])
            sig = _col(spec["sigma"])
            if e == "-":
                emit_csv_text("\u2212")
            else:
                s_val = "+1" if sig == "1" else sig.replace("-", "\u2212")
                emit_csv_text(f"({e}, {s_val})")
            return
        if k == "sweep-shed":
            emit_csv_text(f"\u2212{_col(spec['sweep'])} + {_col(spec['shed'])}")
            return
        if k == "math-eq":
            buf.append(" ")
            scan_markup(spec["lhs"])
            buf.append(" ")
            emit_csv_text(_col(spec["col"]))
            return
        if k == "union-cur":
            emit_csv_text(f"{_col(spec['union'])} /")
            lhs_markup = spec["lhs"] if spec["lhs"] is not None else "$J_e =$"
            buf.append(" ")
            scan_markup(lhs_markup)
            buf.append(" ")
            emit_csv_text(_col(spec["cur"]))
            return
        if k == "when":
            branch = spec["then"] if _col(spec["col"]) == spec["eq"] else spec["otherwise"]
            emit_csv_cell(row, branch)
            return
        raise ValueError(f"{fname}: unsupported aod-csv-table cell spec kind {k!r}")

    def emit_csv_table(call_args: str) -> None:
        named, pos = _typ_split_args(call_args)
        require(len(pos) == 1, f"{fname}: #aod-csv-table requires 1 positional CSV path argument")
        csv_uri = _parse_exact_typ_str_lit(pos[0])
        require(
            csv_uri is not None and bool(CSV_TABLE_PATH_RE.fullmatch(csv_uri)),
            f"{fname}: disallowed CSV path in #aod-csv-table: {pos[0]!r}",
        )
        disk_path = (base_root / csv_uri.lstrip("/")).resolve()
        require(
            disk_path.is_file() and disk_path.is_relative_to(base_root),
            f"{fname}: missing CSV asset for #aod-csv-table: {csv_uri}",
        )

        def _req_tuple(arg_name: str, *, allow_empty: bool = False) -> list[str]:
            require(arg_name in named, f"{fname}: #aod-csv-table missing required `{arg_name}`")
            raw = named[arg_name].strip()
            require(
                raw.startswith("(") and raw.endswith(")") and _typ_balanced(raw, 0, "(", ")") == len(raw),
                f"{fname}: #aod-csv-table `{arg_name}` must be a literal tuple (...)",
            )
            tnd, items = _typ_split_args(raw[1:-1])
            require(
                not tnd and (allow_empty or bool(items)),
                f"{fname}: #aod-csv-table `{arg_name}` must be a non-empty positional tuple",
            )
            return items

        header_items = _req_tuple("headers", allow_empty=True)
        cell_items = _req_tuple("cells")
        require(
            len(header_items) in (0, len(cell_items)),
            f"{fname}: #aod-csv-table header/cell arity mismatch",
        )
        cell_specs = [_parse_csv_cell_spec_parity(c, fname) for c in cell_items]

        with disk_path.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            fieldnames = list(reader.fieldnames or [])
            rows = list(reader)

        if "filter-col" in named or "filter-values" in named:
            require(
                "filter-col" in named and "filter-values" in named,
                f"{fname}: #aod-csv-table requires both filter-col and filter-values",
            )
            fcol = _parse_exact_typ_str_lit(named["filter-col"])
            require(
                fcol is not None and fcol in fieldnames,
                f"{fname}: filter-col {fcol!r} not in CSV header {fieldnames}",
            )
            fval_items = _req_tuple("filter-values")
            fvals: set[str] = set()
            for fv in fval_items:
                lit = _parse_exact_typ_str_lit(fv)
                require(lit is not None, f"{fname}: #aod-csv-table filter-values item {fv!r} must be a string literal")
                fvals.add(lit)
            rows = [r for r in rows if r[fcol] in fvals]

        for h_raw in header_items:
            require(_is_exact_typ_content_block(h_raw), f"{fname}: #aod-csv-table header must be [...]")
            emit_br()
            buf.append(" ")
            scan_markup(h_raw.strip()[1:-1])
            buf.append(" ")
            emit_br()
        for r in rows:
            for spec in cell_specs:
                emit_br()
                emit_csv_cell(r, spec)
                emit_br()
        flush_buf()

    def scan_code_block(blk: str) -> None:
        i = 0
        n = len(blk)
        while i < n:
            if blk[i] == '"':
                _, i = parse_typ_str_lit(blk, i)
                continue
            if blk[i] == "[":
                inner, i = read_balanced_group(blk, i, "[", "]")
                emit_br()
                buf.append(" ")
                scan_markup(inner)
                buf.append(" ")
                emit_br()
                continue
            i += 1

    def scan_figure_args(fargs: str) -> None:
        is_tbl = bool(re.search(r"kind\s*:\s*table\b", fargs))
        cap_blocks, other_blocks = [], []
        i = 0
        n = len(fargs)
        while i < n:
            if fargs[i] == '"':
                _, i = parse_typ_str_lit(fargs, i)
                continue
            m_cap = re.match(r"caption\s*:\s*\[", fargs[i:])
            if m_cap:
                inner, i = read_balanced_group(fargs, i + m_cap.end() - 1, "[", "]")
                cap_blocks.append(inner)
                continue
            if fargs[i] == "[":
                inner, i = read_balanced_group(fargs, i, "[", "]")
                other_blocks.append(inner)
                continue
            i += 1
        ordered = (cap_blocks + other_blocks) if is_tbl else (other_blocks + cap_blocks)
        for blk in ordered:
            emit_br()
            buf.append(" ")
            scan_markup(blk)
            buf.append(" ")
            emit_br()

    def scan_markup(s: str) -> None:
        i = 0
        end = len(s)
        while i < end:
            c = s[i]
            if c == "#":
                if i + 1 < end and s[i + 1] == "{":
                    blk, i = read_balanced_group(s, i + 1, "{", "}")
                    scan_code_block(blk)
                    continue
                m = re.match(r"#([A-Za-z][A-Za-z0-9_.-]*)", s[i:end])
                if m:
                    name = m.group(1)
                    i += m.end()
                    if name in ("import", "include", "set", "show", "let", "counter"):
                        depth = 0
                        in_s = False
                        while i < end:
                            ch = s[i]
                            if ch == "\\" and i + 1 < end:
                                i += 2
                                continue
                            if ch == '"':
                                in_s = not in_s
                                i += 1
                                continue
                            if not in_s:
                                if ch in "([":
                                    depth += 1
                                elif ch in ")]":
                                    depth = max(0, depth - 1)
                                elif depth == 0 and ch in "\n;":
                                    i += 1
                                    break
                            i += 1
                        continue
                    paren_arg = None
                    if i < end and s[i] == "(":
                        paren_arg, i = read_balanced_group(s, i, "(", ")")
                    bracket_arg = None
                    if i < end and s[i] == "[":
                        bracket_arg, i = read_balanced_group(s, i, "[", "]")
                    # Simulate Typst markup parser consuming an unescaped `;` immediately
                    # after a `#call(...)` expression (only `\;` survives as literal `;`).
                    if i < end and s[i] == ";":
                        i += 1

                    if name in ("raw", "aod-raw-wrap") and paren_arg is not None:
                        flush_buf()
                        p_s = paren_arg.strip()
                        if p_s.startswith('"'):
                            val, _ = parse_typ_str_lit(p_s, 0)
                            tokens.append(("CODE", val))
                        continue
                    if name == "image" and paren_arg is not None:
                        flush_buf()
                        p_s = paren_arg.strip()
                        img_path = None
                        if p_s.startswith('"'):
                            img_path, _ = parse_typ_str_lit(p_s, 0)
                        tokens.append(("IMG", _norm_image_path(img_path or "<non-literal-image-path>", "")))
                        continue
                    if name == "link" and paren_arg is not None:
                        flush_buf()
                        if bracket_arg is not None:
                            scan_markup(bracket_arg)
                        else:
                            p_s = paren_arg.strip()
                            if p_s.startswith('"'):
                                val, _ = parse_typ_str_lit(p_s, 0)
                                tokens.append(("CODE", val))
                        continue
                    if name in ("eqref", "eqnref", "secref", "appref", "figref", "tabref", "bare-ref",
                                "mainequation", "mainsection", "mainappendix", "maintable") and paren_arg is not None:
                        flush_buf()
                        p_s = paren_arg.strip()
                        if p_s.startswith('"'):
                            rid, _ = parse_typ_str_lit(p_s, 0)
                            tokens.append(("REF", rid.strip()))
                        continue
                    if name == "aod-cite" and paren_arg is not None:
                        flush_buf()
                        p_s = paren_arg.strip()
                        keys_s, pos2 = parse_typ_str_lit(p_s, 0)
                        tokens.append(("CITE", tuple(k.strip() for k in keys_s.split(",") if k.strip())))
                        ms = re.search(r"supplement\s*:\s*\[", p_s[pos2:])
                        if ms:
                            supp, _ = read_balanced_group(p_s, pos2 + ms.end() - 1, "[", "]")
                            scan_markup(supp)
                        continue
                    if name == "aod-flowchart" and paren_arg is not None:
                        flush_buf()
                        if not emit_boundaries:
                            fc_tok, fc_unsup = _extract_typst_flowchart(paren_arg, fname, root=base_root)
                            tokens.append(fc_tok)
                            unsup_math.extend(fc_unsup)
                        else:
                            emit_br()
                        continue
                    if name == "aod-csv-table" and paren_arg is not None:
                        flush_buf()
                        emit_br()
                        emit_csv_table(paren_arg)
                        emit_br()
                        continue
                    if name == "aod-boxed" and paren_arg is not None:
                        flush_buf()
                        m_d = paren_arg.find("$")
                        require(m_d >= 0, f"Malformed #aod-boxed without math span in {fname}")
                        end_d = paren_arg.rfind("$")
                        require(end_d > m_d, f"Unclosed math span in #aod-boxed in {fname}")
                        ast_m, u = parse_typst_math_ast(paren_arg[m_d + 1:end_d])
                        unsup_math.extend(u)
                        tokens.append(("MATH", ("boxed", ast_m)))
                        continue
                    if name in ("tagged-eq", "math.equation") and paren_arg is not None:
                        flush_buf()
                        m_d = paren_arg.find("$")
                        if m_d >= 0:
                            end_d = paren_arg.rfind("$")
                            emit_math(paren_arg[m_d + 1:end_d])
                        continue
                    if name == "figure" and paren_arg is not None:
                        emit_br()
                        flush_buf()
                        scan_figure_args(paren_arg)
                        if bracket_arg is not None:
                            emit_br()
                            scan_markup(bracket_arg)
                        emit_br()
                        continue
                    if name == "aod-definition":
                        emit_br()
                        if paren_arg:
                            mt = re.search(r'title\s*:\s*"', paren_arg)
                            if mt:
                                val, _ = parse_typ_str_lit(paren_arg, mt.end() - 1)
                                buf.append(" " + val + " ")
                                emit_br()
                            mt2 = re.search(r"title\s*:\s*\[", paren_arg)
                            if mt2:
                                val, _ = read_balanced_group(paren_arg, mt2.end() - 1, "[", "]")
                                scan_markup(val)
                                emit_br()
                        if bracket_arg is not None:
                            scan_markup(bracket_arg)
                        emit_br()
                        continue
                    if name == "aod-noteblock":
                        emit_br()
                        if paren_arg:
                            p_s = paren_arg.strip()
                            if p_s.startswith('"'):
                                val, _ = parse_typ_str_lit(p_s, 0)
                                buf.append(" " + val + " ")
                                emit_br()
                            elif p_s.startswith("["):
                                val, _ = read_balanced_group(p_s, 0, "[", "]")
                                scan_markup(val)
                                emit_br()
                        if bracket_arg is not None:
                            scan_markup(bracket_arg)
                        emit_br()
                        continue
                    if name in ("aod-provenance", "aod-literature-note", "aod-remark", "aod-paragraph",
                                "aod-uncaptioned-longtable", "pad", "align", "footnote", "block", "page"):
                        emit_br()
                        if bracket_arg is not None:
                            buf.append(" ")
                            scan_markup(bracket_arg)
                            buf.append(" ")
                        emit_br()
                        continue
                    if name in ("aod-nowrap", "emph", "strong", "text", "box"):
                        if bracket_arg is not None:
                            buf.append(" ")
                            scan_markup(bracket_arg)
                            buf.append(" ")
                        continue
                    if name == "aod-panel":
                        emit_br()
                        if paren_arg:
                            mc = re.search(r"caption\s*:\s*\[", paren_arg)
                            if mc:
                                val, _ = read_balanced_group(paren_arg, mc.end() - 1, "[", "]")
                                scan_markup(val)
                                emit_br()
                        if bracket_arg is not None:
                            scan_markup(bracket_arg)
                        emit_br()
                        continue
                    if name in ("grid", "table") and paren_arg is not None:
                        emit_br()
                        scan_code_block(paren_arg)
                        emit_br()
                        continue
                    if name in ("aod-anchor", "v", "h", "pagebreak", "colbreak", "image",
                                "aod-start-appendix", "aod-render-bibliography", "outline"):
                        if name in ("pagebreak", "colbreak"):
                            emit_br()
                        continue
                    if name == "SADARop":
                        buf.append(" SADAR ")
                        continue
                    if name == "ADARop":
                        buf.append(" ADAR ")
                        continue
                    if name == "RCDop":
                        buf.append(" RCD ")
                        continue
                    if name == "AoD":
                        buf.append(" AoD ")
                        continue
                    if name == "AFC":
                        buf.append(" AFC ")
                        continue
                    if name == "AOm":
                        buf.append(" AOmega ")
                        continue
                    if name == "AODDocumentAuthor":
                        buf.append(" Reginald Poyau ")
                        continue
                    if name == "AODDocumentDate":
                        buf.append(" ")
                        continue
                    if bracket_arg is not None:
                        scan_markup(bracket_arg)
                    continue
            if c == "\\" and i + 1 < end:
                ch = s[i + 1]
                i += 2
                if emit_boundaries and ch in " \t\n\r":
                    emit_br()
                else:
                    buf.append(" " if ch in " \t\n\r" else ch)
                continue
            if c == "@" and (i == 0 or not (s[i - 1].isalnum() or s[i - 1] == "_")):
                m_at = re.match(r"@((?:tab|fig|sec|eq|app):[A-Za-z0-9:._-]+)", s[i:end])
                if m_at:
                    flush_buf()
                    tokens.append(("REF", m_at.group(1)))
                    i += m_at.end()
                    continue
            if c == "<":
                m_lbl = re.match(r"<[A-Za-z0-9_:.-]+>", s[i:end])
                if m_lbl:
                    i += m_lbl.end()
                    continue
            if c == "=" and (i == 0 or s[i - 1] == "\n"):
                j = i
                while j < end and s[j] == "=":
                    j += 1
                if j < end and s[j] == " ":
                    if emit_boundaries:
                        emit_br()
                        eol = s.find("\n", j + 1)
                        if eol < 0:
                            eol = end
                        scan_markup(s[j + 1:eol])
                        emit_br()
                        i = min(eol + 1, end)
                    else:
                        i = j + 1
                    continue
            if c in "-+" and (i == 0 or s[i - 1] == "\n") and i + 1 < end and s[i + 1] == " ":
                emit_br()
                i += 2
                continue
            if emit_boundaries and c == "\n":
                j = i + 1
                while j < end and s[j] in " \t":
                    j += 1
                if j < end and s[j] == "\n":
                    emit_br()
                    i = j + 1
                    continue
            if c == "*":
                i += 1
                continue
            if c == "_" and (i == 0 or not s[i - 1].isalnum()) and (i + 1 >= end or not s[i + 1].isalnum()):
                i += 1
                continue
            if c == "$":
                flush_buf()
                j = i + 1
                in_s = False
                while j < end:
                    if s[j] == "\\" and j + 1 < end:
                        j += 2
                        continue
                    if s[j] == '"':
                        in_s = not in_s
                        j += 1
                        continue
                    if not in_s and s[j] == "$":
                        break
                    j += 1
                require(j < end, f"Unclosed $ in {fname}")
                emit_math(s[i + 1:j])
                i = j + 1
                continue
            buf.append(c)
            i += 1

    scan_markup(t)
    flush_buf()
    if _cache_key is not None:
        _EXTRACT_TYPST_CACHE[_cache_key] = (tuple(tokens), tuple(unsup_math))
    return tokens, unsup_math


# =============================================================================
# Labeled equation extraction & immutable table cell extraction
# =============================================================================

def extract_tex_equations(parts: list[tuple[str, str]]) -> dict[str, tuple[str, str | None]]:
    out: dict[str, tuple[str, str | None]] = {}
    env_pat = re.compile(r"\\begin\{(equation\*?|align\*?|gather\*?)\}(.*?)\\end\{\1\}", re.S)
    for _, text in parts:
        cleaned = strip_tex_comments(text)
        for m in env_pat.finditer(cleaned):
            body = m.group(2)
            labels = re.findall(r"\\label\{([^}]+)\}", body)
            tag_m = re.search(r"\\tag\{([^}]+)\}", body)
            tag = tag_m.group(1) if tag_m else None
            for lbl in labels:
                out[lbl] = (body, tag)
    return out


def extract_typst_equations(files: list[Path]) -> dict[str, tuple[str, str | None]]:
    out: dict[str, tuple[str, str | None]] = {}
    tagged_pat = re.compile(
        r'#tagged-eq\(\s*"([^"]+)"\s*,\s*\$(.*?)\$\s*(?:,\s*(?:lbl:\s*)?<([^>]+)>)?\s*\)', re.S
    )
    disp_pat = re.compile(r'(?<!\\)\$\s+((?:[^$"\\]|\\.|"[^"]*")*?)\s+\$\s*<([^>]+)>', re.S)
    for p in files:
        text = strip_typst_comments(p.read_text(encoding="utf-8"))
        for m in tagged_pat.finditer(text):
            tag, body, lbl = m.group(1), m.group(2), m.group(3)
            if lbl:
                out[lbl] = (body, tag)
        for m in disp_pat.finditer(text):
            body, lbl = m.group(1), m.group(2)
            if lbl not in out:
                out[lbl] = (body, None)
    return out


def _norm_cell_text(cell: str, is_typst: bool) -> str:
    s = cell.strip()
    if is_typst:
        s = re.sub(r'#raw\("([^"]*)"\)', r"\1", s)
        s = re.sub(r'#(?:eqref|eqnref|secref|appref|figref|tabref|mainequation|mainsection|mainappendix|maintable)\("([^"]+)"\)', r"REF(\1)", s)
        s = re.sub(r'#aod-cite\("([^"]+)"(?:[^)]*)\)', r"CITE(\1)", s)
        s = re.sub(r"\\([_\-$#&%{}])", r"\1", s)
        s = re.sub(r"\$([^$]*)\$", lambda m: " " + str(parse_typst_math_ast(m.group(1))[0]) + " ", s)
    else:
        s = re.sub(r"\\\((.*?)\\\)", lambda m: " " + str(parse_tex_math_ast(m.group(1))[0]) + " ", s)
        s = re.sub(r"\$([^$]*)\$", lambda m: " " + str(parse_tex_math_ast(m.group(1))[0]) + " ", s)
        s = re.sub(r"\\(?:texttt|path|url)\{([^}]*)\}", r"\1", s)
        s = re.sub(r"\\(?:textbf|textit|emph|mathrm|text)\{([^}]*)\}", r"\1", s)
        s = re.sub(r"\\(?:eqref|eqnref|secref|appref|figref|tabref|mainequation|mainsection|mainappendix|maintable)\{([^}]+)\}", r"REF(\1)", s)
        s = re.sub(r"\\cite(?:\[[^\]]*\])?\{([^}]+)\}", r"CITE(\1)", s)
        s = re.sub(r"\\([_\-$#&%{}])", r"\1", s)
    s = norm_prose_typography(s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def extract_tex_table_rows(tex_path: Path) -> list[list[str]]:
    text = strip_tex_comments(tex_path.read_text(encoding="utf-8"))
    m = re.search(r"\\begin\{(tabularx?|longtable)\}", text)
    require(m is not None, f"No tabular/longtable found in {tex_path}")
    env = m.group(1)
    pos = m.end()
    if env == "tabularx":
        _, pos = read_balanced_group(text, pos)
        _, pos = read_balanced_group(text, pos)
    else:
        _, pos = read_balanced_group(text, pos)
    end_idx = text.find(f"\\end{{{env}}}", pos)
    require(end_idx >= 0, f"Missing \\end{{{env}}} in {tex_path}")
    body = text[pos:end_idx]
    body = re.sub(r"\\caption\{.*?\}(?:\\label\{[^}]+\})?\s*\\\\", "", body, flags=re.S)
    body = re.sub(r"\\endfirsthead.*?\\endhead", "", body, flags=re.S)
    body = re.sub(r"\\(?:toprule|midrule|bottomrule|hline|endfirsthead|endhead|endfoot|endlastfoot)\b", "", body)
    rows: list[list[str]] = []
    for raw_row in re.split(r"\\\\(?:\[[^\]]*\])?", body):
        r = raw_row.strip()
        if not r or r.startswith("\\multicolumn"):
            continue
        cells = [_norm_cell_text(c, is_typst=False) for c in re.split(r"(?<!\\)&", r)]
        if any(cells):
            rows.append(cells)
    return rows


_CSV_UNICODE_MATH_LABEL_TO_TYPST = {
    "θ_E < 0.75": "$theta_E < 0.75$",
    "0.75 ≤ θ_E < 1.00": "$0.75 lt.eq theta_E < 1.00$",
    "θ_E ≥ 1.00": "$theta_E gt.eq 1.00$",
    "σ_SIE bin": "$sigma_(upright(\"SIE\"))$ bin",
    "σ < 200": "$sigma < 200$",
    "200 ≤ σ < 230": "$200 lt.eq sigma < 230$",
    "σ ≥ 230": "$sigma gt.eq 230$",
    "σ_SDSS + Hα + axis ratio": "$sigma_(upright(\"SDSS\"))$ + H$alpha$ + axis ratio",
}


def _render_csv_cell_for_table_rows(row: dict[str, str], spec: dict, where: str) -> str:
    def _col(col_name: str) -> str:
        require(col_name in row, f"{where}: CSV row missing declared column {col_name!r}")
        return row[col_name]

    k = spec["kind"]
    if k in ("plain", "wrap"):
        v = _col(spec["col"])
        return _CSV_UNICODE_MATH_LABEL_TO_TYPST.get(v, v)
    if k in ("raw", "raw-wrap"):
        return _col(spec["col"]).strip()
    if k == "minus":
        return _col(spec["col"]).replace("-", "\u2212")
    if k == "signed":
        v = _col(spec["col"])
        if v == "0":
            return "0"
        if v.startswith("-"):
            return "\u2212" + v[1:]
        if v.startswith("+"):
            return v
        return "+" + v
    if k == "rat":
        return _col(spec["col"]).replace("-", "\u2212")
    if k == "vec":
        return _col(spec["col"]).replace(",", ", ").replace("-", "\u2212")
    if k == "tuple":
        return "(" + ",".join(_col(c).replace("-", "\u2212") for c in spec["cols"]) + ")"
    if k == "when":
        branch = spec["then"] if _col(spec["col"]) == spec["eq"] else spec["otherwise"]
        return _render_csv_cell_for_table_rows(row, branch, where)
    if k == "stack":
        return f"{_col(spec['top'])} {_col(spec['bottom'])}"
    if k == "wrap-paren":
        return f"{_col(spec['col'])} ({_col(spec['paren'])})"
    if k == "arrow":
        return f"{_col(spec['left'])} $arrow.r$ {_col(spec['right'])}"
    if k == "slot":
        e = _col(spec["edge"])
        sig = _col(spec["sigma"])
        if e == "-":
            return "\u2212"
        s_val = "+1" if sig == "1" else sig.replace("-", "\u2212")
        return f"({e}, {s_val})"
    if k == "sweep-shed":
        return f"\u2212{_col(spec['sweep'])} + {_col(spec['shed'])}"
    if k == "math-eq":
        return f"{spec['lhs']} {_col(spec['col'])}"
    if k == "union-cur":
        lhs_m = spec["lhs"] if spec["lhs"] is not None else "$J_e =$"
        return f"{_col(spec['union'])} / {lhs_m} {_col(spec['cur'])}"
    raise ValueError(f"{where}: unsupported aod-csv-table cell spec kind {k!r}")


def extract_typst_table_rows(typ_path: Path, root: Path | None = None) -> list[list[str]]:
    text = strip_typst_comments(typ_path.read_text(encoding="utf-8"))
    m_csv = re.search(r"#aod-csv-table\s*\(", text)
    if m_csv is not None:
        base_root = (root if root is not None else typ_path.resolve().parents[3]).resolve()
        call_args, _ = read_balanced_group(text, m_csv.end() - 1, "(", ")")
        named, pos = _typ_split_args(call_args)
        where = str(typ_path)
        require(len(pos) == 1, f"{where}: #aod-csv-table requires 1 positional CSV path argument")
        csv_uri = _parse_exact_typ_str_lit(pos[0])
        require(
            csv_uri is not None and bool(CSV_TABLE_PATH_RE.fullmatch(csv_uri)),
            f"{where}: disallowed CSV path in #aod-csv-table: {pos[0]!r}",
        )
        disk_path = (base_root / csv_uri.lstrip("/")).resolve()
        require(
            disk_path.is_file() and disk_path.is_relative_to(base_root),
            f"{where}: missing CSV asset for #aod-csv-table: {csv_uri}",
        )

        def _req_tuple(arg_name: str, *, allow_empty: bool = False) -> list[str]:
            require(arg_name in named, f"{where}: #aod-csv-table missing required `{arg_name}`")
            raw = named[arg_name].strip()
            require(
                raw.startswith("(") and raw.endswith(")") and _typ_balanced(raw, 0, "(", ")") == len(raw),
                f"{where}: #aod-csv-table `{arg_name}` must be a literal tuple (...)",
            )
            tnd, items = _typ_split_args(raw[1:-1])
            require(
                not tnd and (allow_empty or bool(items)),
                f"{where}: #aod-csv-table `{arg_name}` must be a positional tuple",
            )
            return items

        header_items = _req_tuple("headers", allow_empty=True)
        cell_items = _req_tuple("cells")
        require(len(header_items) in (0, len(cell_items)), f"{where}: #aod-csv-table header/cell arity mismatch")
        cell_specs = [_parse_csv_cell_spec_parity(c, where) for c in cell_items]

        with disk_path.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            fieldnames = list(reader.fieldnames or [])
            rows_in = list(reader)

        if "filter-col" in named or "filter-values" in named:
            require("filter-col" in named and "filter-values" in named, f"{where}: requires filter-col and filter-values")
            fcol = _parse_exact_typ_str_lit(named["filter-col"])
            require(fcol is not None and fcol in fieldnames, f"{where}: filter-col {fcol!r} not in CSV header")
            fvals = set()
            for fv in _req_tuple("filter-values"):
                lit = _parse_exact_typ_str_lit(fv)
                require(lit is not None, f"{where}: filter-values item {fv!r} must be a string literal")
                fvals.add(lit)
            rows_in = [r for r in rows_in if r[fcol] in fvals]

        out_rows: list[list[str]] = []
        if header_items:
            hdr_cells: list[str] = []
            for h_raw in header_items:
                require(_is_exact_typ_content_block(h_raw), f"{where}: #aod-csv-table header must be [...]")
                hdr_cells.append(_norm_cell_text(h_raw.strip()[1:-1], is_typst=True))
            out_rows.append(hdr_cells)
        for r in rows_in:
            out_rows.append(
                [
                    _norm_cell_text(_render_csv_cell_for_table_rows(r, spec, where), is_typst=True)
                    for spec in cell_specs
                ]
            )
        return out_rows

    m_cols = re.search(r"columns\s*:\s*\(([^)]+)\)", text)
    require(m_cols is not None, f"Missing columns(...) in {typ_path}")
    ncols = len([c for c in m_cols.group(1).split(",") if c.strip()])
    m_tbl = re.search(r"table\s*\(", text)
    require(m_tbl is not None, f"Missing table(...) in {typ_path}")
    tbl_body, _ = read_balanced_group(text, m_tbl.end() - 1, "(", ")")
    cells: list[str] = []
    i = 0
    while i < len(tbl_body):
        if tbl_body[i] == "[":
            content, i = read_balanced_group(tbl_body, i, "[", "]")
            cells.append(_norm_cell_text(content, is_typst=True))
        else:
            i += 1
    require(len(cells) % ncols == 0, f"Typst table cell count {len(cells)} not divisible by {ncols} in {typ_path}")
    return [cells[k:k + ncols] for k in range(0, len(cells), ncols)]


def resolve_typst_includes(root: Path, entry_rel: str) -> list[str]:
    visited: list[str] = []
    seen: set[str] = set()

    def walk(rel: str) -> None:
        if rel in seen:
            return
        seen.add(rel)
        visited.append(rel)
        p = root / rel
        require(p.is_file(), f"Missing Typst included file: {rel}")
        text = strip_typst_comments(p.read_text(encoding="utf-8"))
        for m in re.finditer(r'#(?:include|import)\s+"([^"]+\.typ)"', text):
            target = (p.parent / m.group(1)).resolve()
            t_rel = target.relative_to(root.resolve()).as_posix()
            if not t_rel.startswith("typst/lib/"):
                walk(t_rel)

    walk(entry_rel)
    return visited


def load_module(root: Path, name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, root / rel_path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# =============================================================================
# Helpers: Materialized Historical Baseline & Shared Diagram Include Resolution
# =============================================================================

def _resolve_baseline_root(
    root: Path, baseline_root: Path | None = None
) -> tuple[Path, tempfile.TemporaryDirectory | None]:
    """Return a directory containing the historical 98ddfa0 LaTeX tree.

    Uses an explicit --baseline-root if supplied, falls back to `root` if legacy root TeX files
    are still present (e.g., pre-cutover trees), and otherwise materializes the verified 211-file
    snapshot from `archive/latex_baseline_98ddfa0/BASELINE_MANIFEST.json` into a temporary directory.
    """
    if baseline_root is not None:
        return Path(baseline_root).resolve(), None
    if (root / "main.tex").is_file() and (root / "manual/main.tex").is_file():
        return root.resolve(), None
    mat = load_module(root, "aod_materialize_latex_baseline", "scripts/materialize_latex_baseline.py")
    td = tempfile.TemporaryDirectory(prefix="aod_baseline_98ddfa0_")
    mat.materialize_baseline(root, Path(td.name))
    return Path(td.name), td


def _load_figure_inventory_map(root: Path) -> dict[str, dict]:
    inv_path = root / "typst/figure_inventory.json"
    if not inv_path.is_file():
        return {}
    data = json.loads(inv_path.read_text(encoding="utf-8"))
    require(
        data.get("schema") == "aod.m4.s1b.figure-inventory.v1",
        "Invalid typst/figure_inventory.json schema",
    )
    out: dict[str, dict] = {}
    for entry in data.get("figures", []):
        comp = entry.get("target_typst_component")
        require(isinstance(comp, str) and comp not in out, f"Duplicate or missing figure component in inventory: {comp!r}")
        out[comp] = entry
    return out


def _inline_typst_diagram_includes(
    root: Path, typ_rel: str, text: str, *, for_generated_latex: bool = False
) -> str:
    """Expand diagram includes for flowchart AST parity and resolve native vector figure includes
    to their audited historical raster_path (or exported PDF path) via typst/figure_inventory.json."""
    base_dir = posixpath.dirname(typ_rel)
    inv_map = _load_figure_inventory_map(root)

    def _repl(m: re.Match) -> str:
        rel_inc = m.group(1)
        resolved = posixpath.normpath(posixpath.join(base_dir, rel_inc))
        if resolved.startswith("typst/lib/diagrams/") and resolved.endswith(".typ"):
            p = root / resolved
            require(p.is_file(), f"Missing included shared Typst diagram component: {resolved} (from {typ_rel})")
            if for_generated_latex:
                slug = Path(resolved).stem.replace("_", "-")
                prefix = "manual/figures/generated" if typ_rel.startswith("typst/manual/") else "figures/generated"
                return f'#image("/{prefix}/{slug}.pdf", width: 100%)'
            body = p.read_text(encoding="utf-8")
            body = re.sub(r'^\s*#import\s+"[^"]+"\s*:\s*\*\s*\n?', "", body, flags=re.M)
            return body
        if resolved.startswith("typst/lib/figures/") and resolved.endswith(".typ"):
            p = root / resolved
            require(p.is_file(), f"Missing included native Typst vector figure: {resolved} (from {typ_rel})")
            require(
                resolved in inv_map,
                f"Included native Typst vector figure is undeclared in typst/figure_inventory.json: {resolved}",
            )
            entry = inv_map[resolved]
            if for_generated_latex or entry.get("raster_path") is None:
                exp_rel = entry["target_exported_pdf"].removeprefix("latex/")
                return f'#image("/{exp_rel}", width: 100%)'
            raster_path = entry["raster_path"]
            return f'#image("/{raster_path}", width: 100%)'
        return m.group(0)

    return re.sub(r'#include\s+"([^"]+)"', _repl, text)


# =============================================================================
# Gate A: Baseline Immutability (Archived 98ddfa0 Snapshot + Representation Ledger)
# =============================================================================

def _unique_ledger_map(records: list, key_field: str, section_name: str) -> dict[str, dict]:
    """Index ledger records by key_field, explicitly rejecting duplicates and malformed rows."""
    require(isinstance(records, list), f"Representation ledger {section_name} must be a list")
    out: dict[str, dict] = {}
    for rec in records:
        require(isinstance(rec, dict) and isinstance(rec.get(key_field), str) and rec[key_field],
                f"Malformed entry in representation ledger {section_name}: {rec!r}")
        k = rec[key_field]
        require(k not in out, f"Duplicate entry in representation ledger {section_name}: {k}")
        out[k] = rec
    return out


M4_5_SCIENTIFIC_CONTRACT_EXTENSIONS: dict[str, str] = {
    "contracts/scientific/CELL_MEASURE_SPEC.json": "m4_5_g6_tesseract_extension",
    "contracts/scientific/M3_WAVELET_COMPACTION_BINDINGS.json": "phase1_main_compaction_and_scale_invariant_sadar_source_digests",
}


# Task 08 v2. Historical mappings and template hashes retain their original meaning.
TASK08_FILES = {'typst/main.typ': 'c62dd75c47fb2701817d1d95ec1853668bb1c7f3909e58650bee1fdcc94d69cc',
 'typst/sections/08_ao_dynamics.typ': '0963b36ab1d1ee3ffe586375834bcefb83cf6d0c6fba373a1b621741281d4c09',
 'typst/appendices/B_curling_curls.typ': '7d2f28e828012d109a07d769a988e1e0ea3c5c10e6c3bb59a05d65e8f5180c67',
 'typst/sections/06_field.typ': '5330f5842d73b0791555e3e3b9727ebd0c2f289c2bb6be8c0eb13ebfdbe4cf39',
 'typst/appendices/K_declared_edge_computation.typ': '32d16234c5d5372b97b4df054e829a8d6120a419b738bf850961c7ecbb59a0f2',
 'typst/lib/main_registry.json': '187896e2b3bddb758d34c449713066f99a1444d13b0ed981766db9fb4e10d386'}
TASK08_NATIVE = [{'typst_target': 'typst/sections/08_ao_dynamics.typ',
  'placement': 'after sections/07_cell_measures_mappings.typ',
  'source_sha256': '0963b36ab1d1ee3ffe586375834bcefb83cf6d0c6fba373a1b621741281d4c09',
  'surface': 'main'},
 {'typst_target': 'typst/appendices/K_declared_edge_computation.typ',
  'placement': 'after appendices/J_ao_field_fractal_properties.typ',
  'source_sha256': '32d16234c5d5372b97b4df054e829a8d6120a419b738bf850961c7ecbb59a0f2',
  'surface': 'main'}]
TASK08_RESTORE = {'typst/appendices/B_curling_curls.typ': (6357,
                                          0,
                                          '5a3ea8f3f8bc48e097c99679ad1ed72cb920501ab2c539992ed328540228cb22'),
 'typst/sections/06_field.typ': (78220,
                                 173,
                                 'b8285fb95f21902102b5c288bd63f8486e78198662233bc32864c0d8b9008063')}
TASK08_HEADINGS = {'sec:ao-dynamics': ('typst/sections/08_ao_dynamics.typ', 'A|Ω Dynamics'),
 'subsec:ao-transcription': ('typst/sections/08_ao_dynamics.typ', 'Direct trit transcription'),
 'subsec:ao-frozen-wave': ('typst/sections/08_ao_dynamics.typ', 'Two-bank wave law and finite transport'),
 'subsec:ao-edge-offers': ('typst/sections/08_ao_dynamics.typ', 'Isolated-edge offers and linearity'),
 'subsec:ao-chain-fusion': ('typst/sections/08_ao_dynamics.typ', 'Chain fusion and three-scope accounting'),
 'app:cc-framed-spellings': ('typst/appendices/B_curling_curls.typ', 'Framed spellings'),
 'app:cc-c6-winding': ('typst/appendices/B_curling_curls.typ', 'C₆ projection and signed winding'),
 'app:dc-declared-edge': ('typst/appendices/K_declared_edge_computation.typ',
                          'Declared Edge Computation (d|c): Surface Aliasing, Containment & Downstream '
                          'Evaluators'),
 'app:dc-surface-forms': ('typst/appendices/K_declared_edge_computation.typ',
                          'Surface forms and lossless aliasing'),
 'app:dc-containment': ('typst/appendices/K_declared_edge_computation.typ', 'Sparse frontier and containment'),
 'app:dc-algebra': ('typst/appendices/K_declared_edge_computation.typ', 'Algebraic expression engine'),
 'app:dc-markov': ('typst/appendices/K_declared_edge_computation.typ', 'Markov stochastics engine')}
TASK08_CONTRACTS = {'contracts/scientific/CANONICAL_BINDINGS.json': ('0a4ade2fc54ff53fe0fe68c28d304c72e70f4fc2fc5e8959b4ae6e5daf50985a',
                                                  'aec500dfb5fb8973ee27785d1ddbd015e94c4b4b3d229e63a18496c71b28badd'),
 'contracts/scientific/M3_WAVELET_COMPACTION_BINDINGS.json': ('92101c89d9edf5e6a983f34b13af2e7e4f1b344d246f421301d5ecd93e1a6489',
                                                              '279ee1de90a7efb87135d3faa66acc620305efff4a5ecfbb010b542872d9bb36')}
TASK08_LEDGER = 'ffbb4d440002a296d8eaec1afce4497164c5c7a0bae001d0dd3e78daede3374b'
TASK08_MANIFEST = '9284cca757bee7a4576ab53cc12d133f2514ec2b018af0fb3a0ae5f8d54a881f'
TASK08_IDENTITIES = 'fbac16d2c39bf611f1e6b6d5134a731c3267e3fb4ef4bd8e2e18fcef7044f09c'
RETAINED_IDENTITIES = '54dbf3dd404ca620538a4feaeec54d79e1d490c36f12aa3d197ba7b5c4d26810'
MANUAL_IDENTITIES = '11f3bff49a0a166ee4484f53e884cd5d92f2133aaefa575d6acd6a7ba7628eb1'
MANUAL_OCCURRENCES = '1f34775d6893253fbbede2ccad7da3542e3abcf52187a3198bb21400eda6b8d3'


def _v2_hash(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


# The historical driver and POST_BASELINE_* data remain the 479 origin.
# Only the two native units change inventory between Task 08 and Task 12.
TASK12_FILES = {
    **TASK08_FILES,
    "typst/sections/08_ao_dynamics.typ": "cc3dcd8dd97168639373c33f547bb507e38993665cc38bf22676b87cde28aeee",
    "typst/appendices/K_declared_edge_computation.typ": "6eab042546c362f6c589d66aacd41c1d7002684fafd0e230245cf17525787aa6",
    "typst/sections/06_field.typ": "018102d4d27e7898584a5af0ec76a502b141c060b480e07db11a278eb2af4430",
    "typst/lib/main_registry.json": "57af311f7c99cb6264fb89cf245df08f88fb0bbcbe0cb0bb43bf5ea658b8303a",
}
TASK12_NATIVE = [
    dict(unit, source_sha256=TASK12_FILES[unit["typst_target"]]) for unit in TASK08_NATIVE
]
TASK12_HEADINGS = {
    **TASK08_HEADINGS,
    "subsec:ao-flux-folding": (
        "typst/sections/08_ao_dynamics.typ",
        "Flux-identified nodes, dimensional folding and shedding cadences",
    ),
}
_WAVELET = "contracts/scientific/M3_WAVELET_COMPACTION_BINDINGS.json"
TASK12_CONTRACTS = {
    **TASK08_CONTRACTS,
    _WAVELET: (TASK08_CONTRACTS[_WAVELET][0], "c20da1072a07fa6fddf70f7461f42d9a9815cfcccf0400266e53ed53a4992eb9"),
}
TASK12_LEDGER = "e2734b58f17d76cc151d6b89b3d36cd64d0bc4e023f3761a99f684c760055046"
TASK12_MANIFEST = "9a7c01c9f026e5649744e4571a8a07846f4a6750d451183d996620897e281258"
TASK12_IDENTITIES = "a2136e4aeac245f8fc3ece6ca787729dd970863e79a4660cbac5dba965e6472f"


class NativePins(NamedTuple):
    files: dict
    units: list
    headings: dict
    contracts: dict
    ledger: str
    manifest: str
    identities: str
    main_labels: int
    added_rows: int


_NATIVE_PINS = {
    "task08": NativePins(TASK08_FILES, TASK08_NATIVE, TASK08_HEADINGS, TASK08_CONTRACTS,
                         TASK08_LEDGER, TASK08_MANIFEST, TASK08_IDENTITIES, 491, 13),
    "task12": NativePins(TASK12_FILES, TASK12_NATIVE, TASK12_HEADINGS, TASK12_CONTRACTS,
                         TASK12_LEDGER, TASK12_MANIFEST, TASK12_IDENTITIES, 492, 18),
}


class ManualSlice(NamedTuple):
    offset: int
    size: int
    before: str
    after: str
    insertion: str
    math_order: str
    # The coordinates below are relative to the start of the inserted block.
    citations: tuple[tuple[int, str, str], ...]


TASK10_ORDER = "4aa21352e303c7772f41231c4651fa1cab19d0c9675b4c3d5a6ca6bc0e993cd2"
TASK10_WORKED = "045fe04041e386f88eb762905d40ff7dec2b04de1eaf87483381cb8992ef54f9"
TASK10_CSV = "794643eeecc1d9a1206af518ecee1bf82753a38b8de7a4120b4e0e8de04f0d97"
TASK10_WRAPS = 11
TASK10_SLICES = {
    "typst/manual/sections/00_scope.typ": ManualSlice(
        2448, 2629,
        "12ec4bb5e80dcbaad0a8d2ac12596596ca6aa05806518e3d1a586c9e24888a06",
        "e214e0dff3dec1d5755f461f0d3bf2a0d8bedac67ba8a90ec0a206768974edf0",
        "e4b5624d082e9d7efe067e7b494311a98052af717fcbf59cf63bf01fab1cefc0",
        "bfafe8322eeb86b4d022a166ccc9b9cee801b6bb7eeb73e1bd19ba810fda3559",
        (
            (2, "section", "subsec:duon-tick-click"),
            (7, "section", "subsec:ao-flux-folding"),
            (10, "appendix", "app:dc-surface-forms"),
            (10, "appendix", "app:dc-containment"),
            (12, "section", "subsec:ao-transcription"),
            (12, "section", "subsec:ao-frozen-wave"),
            (12, "section", "subsec:ao-edge-offers"),
            (12, "section", "subsec:ao-chain-fusion"),
            (12, "equation", "eq:m3-finite-law"),
        ),
    ),
    "typst/manual/sections/00_native_closure_wave_temporal_fixtures.typ": ManualSlice(
        9812, 7638,
        "1b90056edd771c6bd811a7076431812caa14b25666f8aebbbcc1c9b20b7aa6a0",
        "fd2b1ebab5bab6d0aa91f48c9ddc12f4772c2c8692abcc916dffe147f9ef7cb6",
        "f382b342d75565f5996f43e0e29d8d1927895a46e9dab49d1f7e6aee109d7132",
        "fe5fa0caa1ef43edc38aa0eb85188cf5e16e61cec291799d445adfe391f47cdd",
        (
            (21, "equation", "eq:b-scoped-stokes"),
            (78, "appendix", "app:cc-framed-spellings"),
            (101, "appendix", "app:cc-c6-winding"),
        ),
    ),
    "typst/manual/sections/00_dec_ledger.typ": ManualSlice(
        20019, 8198,
        "e0f9c950a06e613842058b6543a769985985e166339976f4b401a6ee230df759",
        "c90d3b8fd5d9be06541d6d5c49fa5982685a986f3d41be92e1014ec49cf9cd18",
        "b74ce3fe373f19a57d27a7acbc73fb479022ebcefda5ca90688eb8e71068fd94",
        "ce954f37c04a7df161e3e91c912322ffd00b03ce792dbae7acb3d4ec2d80616d",
        (
            (2, "appendix", "app:dc-algebra"),
            (24, "equation", "eq:awareness-operative-set"),
            (56, "appendix", "app:dc-markov"),
            (84, "equation", "eq:relational-time"),
        ),
    ),
    "typst/manual/sections/03_short_window_rcd_shedding_fixtures.typ": ManualSlice(
        16714, 7079,
        "eaa5d551c55b1685b15717aab5f91b30dd9e8161f9352ca37fdfda29cf40e0e2",
        "3843d76fd15c1765cd986368d435e8a40eccf2a122b3d2b01f3243f0d3d5e6de",
        "32d61981644edb9952dd47d1c1fa034a8ab504f839b5307e6481ccbe62fc2050",
        "abbb0b57f979ad6edd60ed3a834f9185f01d29a3781a8d124507e4d8f099766a",
        (
            (2, "section", "subsec:ao-flux-folding"),
            (50, "equation", "eq:single-hinge-symmetric-fixture"),
            (50, "equation", "eq:burden-overhang"),
            (52, "equation", "eq:b-scoped-flux-expanded"),
            (56, "equation", "eq:window-current"),
            (56, "equation", "eq:cluster-chiral-parity-split"),
            (63, "section", "subsec:support-enclosure-even-sequence"),
            (73, "equation", "eq:shedding-route-partition"),
            (73, "equation", "eq:exoshedding-lift"),
        ),
    ),
    "typst/manual/sections/01_rest_energy_prediction.typ": ManualSlice(
        20952, 12913,
        "24dd4ec06cc87ba6701ffd141c45dd5f4d36a881c97a80c615b4e36a078d6555",
        "c4c0bfcf19b095fac53ab8a09a5a854bb7ee4f9a2d832f5406d7cfe8e0beac9b",
        "119c9df6f1de7571540795bfb81b699ad49fcb7bc3d4809820c982fb935c63a1",
        "a140ed59669b8087f9bf327879c9acfe08c29980ee1c4d87112017412006171a",
        (
            (2, "section", "subsec:ao-transcription"),
            (90, "section", "subsec:duon-tick-click"),
            (94, "section", "subsec:ao-flux-folding"),
            (106, "appendix", "app:dc-algebra"),
            (124, "equation", "eq:temporal-sadar-burden"),
            (132, "equation", "eq:moving-boundary"),
            (163, "equation", "eq:shedding-route-partition"),
            (169, "equation", "eq:packet-standing-propagating-split"),
            (169, "section", "subsec:ao-chain-fusion"),
            (174, "equation", "eq:cadence-ratio"),
        ),
    ),
}
TASK10_NEW_USES = sum(len(s.citations) for s in TASK10_SLICES.values())
_NATIVE_PINS["manual10"] = _NATIVE_PINS["task12"]._replace(
    ledger="7c9ce56ef7eff1e4db3bcb12fc4a44c1f9449e2fd8ed3a3cdb7c46540cf45f33",
    manifest="a3d2c3dc79d17975b830c13bdfd4f8d691c791ec21751a5c9367004bc14eef6b",
)


# The two-book edition shares all manuscript pins with Manual 10. Its
# independent discriminator is the exact appended retirement entry.
_TASK11_KEY = "task11_legacy_dec_retirement"
_TASK11_DELTA = "12502b399e831083b586e541a2519f306a8eff18a487351664877e07fd48ab28"
_CANONICAL = "contracts/scientific/CANONICAL_BINDINGS.json"
_AWARENESS = "contracts/scientific/AWARENESS_ACTIVE_CAUSAL_SPEC.json"
_NATIVE_PINS["twobook11"] = _NATIVE_PINS["manual10"]._replace(
    ledger="24afeda2435da12667ee54286fcbaeb6f2ef1dbc4ea5bcadabca42edc6f64e1d",
    contracts={
        **TASK12_CONTRACTS,
        _CANONICAL: (TASK12_CONTRACTS[_CANONICAL][0],
                     "ca861575cc1e7e3ed36ee3c7fb5823db16dfc076ad1d0a741cdd23ce45c89161"),
        _AWARENESS: ("76964f3d130b51a249b81d8cae414dfce2b24e87c46a85e348ae91969b94119c",
                     "7e598191b8a6d732daecfa27f1353ab45f7f8c26b33f79fb2f43ad8a40d89003"),
    },
)
# Task 13 keeps the numbered registry intact. Only the native unit hashes and
# exact Manual targets identify this edition. A count or page number cannot.
_TASK13_KEY = "task13_ontology_delta"
_TASK13_DELTA = "106b5124ef692c612ddef351d6f71700885b11d50f650465633cb77bf8c2a436"
_TASK13_MANUAL = "831e51f5be5268360f6b89fd6b7ef1533e1fc858076a34931abb94354c5ef449"
TASK13_ORDER = "ccfcdf4be09108fcc73be89ce7348b8ef53948a65d7d90edcad37382dd93ce5d"
TASK13_WORKED = "33ba1fc7aa0745f97892e3801b696269622957d09e7dd0e7c0f51c748e6efd99"
TASK13_WRAPS = 11
_TASK13_FILES = {
    **TASK12_FILES,
    "typst/sections/08_ao_dynamics.typ": "2a454b0550a059efd906137464c97c713b17c33bd3f18386b8a0803a95ed3b5b",
    "typst/lib/main_registry.json": "43fc8aa40e5bf8ddf24b1057c95efe3ba56c07de8061ab0328e4162aa587726c",
}
_CELL_BINDING = "contracts/scientific/CELL_MAPPING_MATHEMATICAL_BINDINGS.json"
_NATIVE_PINS["task13"] = _NATIVE_PINS["twobook11"]._replace(
    files=_TASK13_FILES,
    units=[dict(u, source_sha256=_TASK13_FILES[u["typst_target"]]) for u in TASK12_NATIVE],
    ledger="8a2adfa69367026af4582e31369c3edef71ae6ba152a81b4a815ba9fc1b0ec20",
    manifest="8a058898725625cbe2a2c281c34f404ecedbca58dac0b2a4806cf12201506913",
    contracts={
        **_NATIVE_PINS["twobook11"].contracts,
        _CANONICAL: (TASK12_CONTRACTS[_CANONICAL][0],
                     "48cf43807f269def729a070dc32ffec689439fbb68229700ec29476454d6e466"),
        _AWARENESS: (_NATIVE_PINS["twobook11"].contracts[_AWARENESS][0],
                     "b7f48a55342028b49fa57df61c2b826b0204fdc598a8f38d95ada63dd06231f4"),
        _CELL_BINDING: ("a480ccbba62f67bd9c2b047cfcae5d990aa6dc9fbd7d7036733259ff8231b65e",
                        "cb4d32a1dd40d424af001dc74586ed90a0a833dc6b6b556ce25e94c23e8a02d0"),
    },
)
_TASK13 = _NATIVE_PINS["task13"]
_MANUAL10_EDITIONS = ("manual10", "twobook11", "task13", "task14", "task15")
_TASK14_KEY = "task14_ontological_reduction_delta"
_TASK14_DELTA = "6c18ecf1dbfb46684b1cc734cf2124fcb8efac964d69ede3280ee36d430dc8b6"
_TASK14_MANUAL = "cda0ea6bc470a13573e43054bddbd36d6cf301ca40de65f30755961b1e49a9f5"
_TASK14_FILES = {
    **_TASK13_FILES,
    "typst/sections/08_ao_dynamics.typ": "f3b12482507301fddfba3ec3bd3240417774220dd1ab7d6d18577a86c8f07418",
    "typst/appendices/K_declared_edge_computation.typ": "f8c8e0f90d1671b9cef27a2a74260377a59057d01d243459dabe9359986aa2bf",
    "typst/sections/06_field.typ": "02ca2e8cf290d334b37b141294fb60129ef937a1629ed72a7077e433d9099165",
    "typst/lib/main_registry.json": "d39b965cd7f8d0b8bfa1b0795073064fc7ee5d54c1393c3951b58ac18063c7a6",
}
_TASK14_TITLES = {
    "subsec:ao-chain-fusion": "Folding across boundaries and successive closures",
    "app:dc-declared-edge": "Relational spellings, containment and mathematical corollaries",
    "app:dc-algebra": "Exact relations among retained motifs and boundary traces",
    "app:dc-markov": "Relative multiplicities of admissible continuations and lumpability",
}
_NATIVE_PINS["task14"] = _TASK13._replace(
    files=_TASK14_FILES,
    units=[dict(u, source_sha256=_TASK14_FILES[u["typst_target"]]) for u in TASK12_NATIVE],
    headings={k: (p, _TASK14_TITLES.get(k, title)) for k, (p, title) in _TASK13.headings.items()},
    contracts={**_TASK13.contracts, _WAVELET: (_TASK13.contracts[_WAVELET][0],
                                             "e48a360bbac75d410caf817911b7e93e7ea1e0e860c466e7f40c5a2e9ddd60ed")},
    ledger="054ff5e2e0c9860e4020ce47b682560bd63d20efb25487eb9a9930d759f8a58f",
    manifest="12612e449a2b242bd60d6aba33bfc8975d122d9b0ba7558cfba51a7ec48a6bcd",
)
_TASK14 = _NATIVE_PINS["task14"]


_TASK15_KEY = "task15_stokes_tautology_delta"
_TASK15_DELTA = "3301ebc3209165cdd656678b3172db9a1557b6cddef6d3a151b6715c2aa9a08a"
_TASK15_MANUAL = "887c489903a1b74c54a61017eb043831502d8f871a931bbf2dd07af4c0b079c1"
_TASK15_FILES = {
    **_TASK14_FILES,
    "typst/sections/08_ao_dynamics.typ": "ba1dd4faf6adadcd99522fe51c1eea46319d2b7e90caa1376a32167f4b30a50c",
    "typst/appendices/K_declared_edge_computation.typ": "60992d90ec5fa83e525d346ec2f2602f222d5e0d266219672f6b486a3b006582",
    "typst/sections/06_field.typ": "5d66b578fa85b366c947d5dadb0e99d9f2fbebdd1af926cff8a72ba35d11db7a",
    "typst/lib/main_registry.json": "e1bc482e118e1e37db14fe712e2e38557e4ba7b0a0ec70289b3dd2855222c8f2",
}
_NATIVE_PINS["task15"] = _TASK14._replace(
    files=_TASK15_FILES,
    units=[dict(u, source_sha256=_TASK15_FILES[u["typst_target"]]) for u in TASK12_NATIVE],
    contracts={**_TASK14.contracts, _WAVELET: (_TASK14.contracts[_WAVELET][0],
                                             "661d7972a42ae7508b6a27a2ab7a108785e58e9b8b11885b502b58629cfdc472")},
    ledger="13d4e174aa6eb693b0371d127e294b005f212ff64f43a321ab7c6fa7d38753cc",
    manifest="83da3076c0c98fa923c7cec7b03c96cc92a0f433faeec4223b28bd8b7697767b",
)
_TASK15 = _NATIVE_PINS["task15"]


def _task15_ledger(root):
    """Authenticate both sides of the append before reading any reversal instructions."""
    require(native_edition(root) == "task15" and sha256_file(root / "typst/manifest.json") == _TASK15.manifest,
            "Mixed Task 15 edition")
    data = (root / "typst/representation_change_ledger.json").read_bytes()
    prefix, marker, _ = data.partition(b',\n  "task15_stokes_tautology_delta":')
    prior = prefix + b"\n}\n"
    require(marker and hashlib.sha256(data).hexdigest() == _TASK15.ledger
            and hashlib.sha256(prior).hexdigest() == _TASK14.ledger,
            "Task 15 must append to the sealed Task 14 ledger")
    delta = json.loads(data, object_pairs_hook=_unique_fields)[_TASK15_KEY]
    require(delta["previous_ledger_sha256"] == _TASK14.ledger and _v2_hash(delta) == _TASK15_DELTA,
            "Task 15 delta mismatch")
    return delta, prior


def _task15_delta(root):
    return _task15_ledger(root)[0]


def _task14_delta(root):
    """Authenticate the exact historical ledger even when running the successor."""
    if native_edition(root) == "task15":
        _, data = _task15_ledger(root)
    else:
        require(native_edition(root) == "task14" and sha256_file(root / "typst/manifest.json") == _TASK14.manifest,
                "Mixed Task 14 edition")
        data = (root / "typst/representation_change_ledger.json").read_bytes()
    prefix, marker, _ = data.partition(b',\n  "task14_ontological_reduction_delta":')
    require(marker and hashlib.sha256(data).hexdigest() == _TASK14.ledger
            and hashlib.sha256(prefix + b"\n}\n").hexdigest() == _TASK13.ledger,
            "Task 14 must append to the sealed Task 13 ledger")
    return json.loads(data, object_pairs_hook=_unique_fields)[_TASK14_KEY]


def _reverse_unit(unit, path, data, task):
    """Reverse authenticated spans and check the two entire files, including all gaps."""
    require(hashlib.sha256(data).hexdigest() == unit["after"],
            f"Ordered content/math parity mismatch in Task {task} {path}")
    lines = data.splitlines(keepends=True)
    for span in reversed(unit["reverse"]):
        i = span["line"] - 1
        j = i + span["lines"]
        require(hashlib.sha256(b"".join(lines[i:j])).hexdigest() == span["sha256"],
                f"Task {task} span mismatch in {path}:{i+1}")
        lines[i:j] = [span["restore"].encode()]
    parent = b"".join(lines)
    require(hashlib.sha256(parent).hexdigest() == unit["before"], f"Task {task-1} restoration mismatch in {path}")
    return parent


def _before15(root, path, data):
    delta = _task15_delta(root)
    return _reverse_unit((delta["units"] | delta["bindings"])[path], path, data, 15)


def _before14(root, path, data):
    return _reverse_unit(_task14_delta(root)["units"][path], path, data, 14)


def _through14(root, path, data):
    if native_edition(root) == "task15":
        data = _before15(root, path, data)
    return _before14(root, path, data)


def _task14_sources(root):
    delta = _task14_delta(root)
    successor = native_edition(root) == "task15"

    def read(path):
        data = (root / path).read_bytes()
        return _before15(root, path, data) if successor else data

    for path in delta["units"]:
        _before14(root, path, read(path))
    for path, change in delta["bindings"].items():
        require(hashlib.sha256(read(path)).hexdigest() == change["after"], f"Task 14 binding mismatch in {path}")
    if successor:
        restored = json.loads(read("typst/figure_inventory.json"), object_pairs_hook=_unique_fields)
        record, = [r for r in restored["figures"] if r["label"] == "Figure A"]
    else:
        record = _load_figure_inventory_map(root)["typst/lib/figures/main/ao_contact_fusion.typ"]
    owner = read(record["typst_section"]).decode()
    caption = owner.split("*Figure A.* ", 1)[1].split("]]", 1)[0]
    require(hashlib.sha256(caption.encode()).hexdigest() == record["caption_sha256"]
            and all(record[key] == digest for key, digest in delta["figure_a"].items()),
            "Task 14 Figure A caption, source or vector mismatch")
    peers = _manual_occurrences(root)
    require(peers == _manual_occurrences(root, before14=True)
            and _v2_hash(peers) == TASK13_ORDER, "Task 14 peer sequence changed")
    return dict(restored=len(delta["units"]), peers=len(peers), added=0, figure_a=delta["figure_a"])



def _task15_sources(root):
    delta, previous = _task15_delta(root), _task14_delta(root)
    for group in ("units", "bindings"):
        require(delta[group].keys() == previous[group].keys(), f"Task 15 changed {group} scope")
        for path in delta[group]:
            prior = _before15(root, path, (root / path).read_bytes())
            require(hashlib.sha256(prior).hexdigest() == previous[group][path]["after"],
                    f"Task 15 predecessor mismatch in {path}")
    record = _load_figure_inventory_map(root)["typst/lib/figures/main/ao_contact_fusion.typ"]
    owner = (root / record["typst_section"]).read_text(encoding="utf-8")
    caption = owner.split("*Figure A.* ", 1)[1].split("]]", 1)[0]
    require(hashlib.sha256(caption.encode()).hexdigest() == record["caption_sha256"]
            and all(record[key] == digest for key, digest in delta["figure_a"].items()),
            "Task 15 Figure A caption, source or vector mismatch")
    require(not re.search(r"(?i)\b(?:cpu|cache|ram|machine[- ]code|engine)\b|/ctl", owner),
            "Task 15 substrate leakage into section 8")
    scope = "typst/manual/sections/00_scope.typ"
    active = (root / scope).read_bytes()
    _, worked = _manual10_split(root, scope, task13=True)
    head, sep, _ = worked.partition("#aod-paragraph[Falsification.]")
    require(head and sep and active.count(head.encode()) == 1
            and _before15(root, scope, active).count(head.encode()) == 1, "Lost Manual 10 scope derivation")
    peers = _manual_occurrences(root)
    require(len(peers) == 295 and _v2_hash(peers) == TASK13_ORDER
            and not delta["ordered_peers"]["additions"], "Task 15 peer sequence changed")
    return dict(restored=len(delta["units"]), bindings=len(delta["bindings"]),
                peers=len(peers), added=0, figure_a=delta["figure_a"])


def _task13_delta(root):
    data = (root / "typst/representation_change_ledger.json").read_bytes()
    prefix, marker, _ = data.partition(b',\n  "task13_ontology_delta":')
    require(marker and hashlib.sha256(prefix + b"\n}\n").hexdigest() == _NATIVE_PINS["twobook11"].ledger,
            "Task 13 must append to the sealed two-book ledger")
    delta = json.loads(data, object_pairs_hook=_unique_fields)[_TASK13_KEY]
    require(_v2_hash(delta) == _TASK13_DELTA, "Task 13 delta mismatch")
    return delta


def _before13(root, path, data):
    """Reverse only independently pinned line spans. Preserve all other bytes for the older gates."""
    if path in ("typst/manual/sections/00_scope.typ", "typst/sections/08_ao_dynamics.typ") and native_edition(root) in ("task14", "task15"):
        data = _through14(root, path, data)
    record = _task13_delta(root)["units"].get(path)
    if record is None:
        return data
    lines = data.splitlines(keepends=True)
    for span in reversed(record["reverse"]):
        i = span["line"] - 1
        j = i + span["lines"]
        block = b"".join(lines[i:j])
        require(hashlib.sha256(block).hexdigest() == span["sha256"],
                f"Ordered content/math parity mismatch in Task 13 {path}:{i+1}")
        lines[i:j] = [span["restore"].encode()]
    return b"".join(lines)


def _task13_sources(root):
    delta = _task13_delta(root)
    active = _task14_delta(root) if native_edition(root) in ("task14", "task15") else None
    for path, unit in delta["units"].items():
        current = (root / path).read_bytes()
        original = _before13(root, path, current)
        inherited = _through14(root, path, current) if active and path in active["units"] else current
        require(hashlib.sha256(inherited).hexdigest() == unit["after"]
                and hashlib.sha256(original).hexdigest() == unit["before"],
                f"Ordered content/math parity mismatch in Task 13 {path}")
        text = current.decode()
        _guard_main_name(text)
        require(not re.search(r"dec-engine|dec/(?:engine|stdlib|src)/|--check-zero-float", text),
                f"Retired execution instruction in {path}")
        # The native transcriber, including both generated tables, is closed over local inputs.
        if path.endswith("02_hydrogen_facing_shell_tests.typ"):
            calc = text.split("[Setup. Two orders at one inventory.]", 1)[1].split("== Tetratrion-to-", 1)[0]
            require(not re.search(r"(?i)\bcsv\b|\b(read|import|image|eval|json|yaml|xml|plugin)\s*\(", calc)
                    and calc.count("#table(") == 3, "Task 13 external input or missing native table")
    inventory = _load_figure_inventory_map(root)
    require(len(inventory) == 70 and len(delta["lettered_plates"]) == 3, "Task 13 figure inventory mismatch")
    plates = {}
    for rel, digest in delta["lettered_plates"].items():
        item = inventory[rel]
        if active and rel in active["units"]:
            require(digest == active["units"][rel]["before"], "Task 13 figure predecessor mismatch")
            digest = active["units"][rel]["after"]
            if native_edition(root) == "task15":
                change = _task15_delta(root)["units"][rel]
                require(change["before"] == digest, "Task 14 figure predecessor mismatch")
                digest = change["after"]
        label = item["label"]
        owner = (root / item["typst_section"]).read_text(encoding="utf-8")
        component = (root / rel).read_text(encoding="utf-8")
        require(label in ("Figure A", "Figure B", "Figure C") and label not in plates
                and owner.count(Path(rel).name + '"') == owner.count("*" + label + ".*") == 1
                and item["data_sources"] == [] and "#aod-canvas(" in component
                and digest == item["typst_component_sha256"] == sha256_file(root / rel),
                f"Task 13 plate mismatch in {rel}")
        plates[label] = rel
    return {"units": len(delta["units"]), "plates": plates}


def _task13_order(root, source):
    """Compare path, macro and named target at every occurrence before resolving page links."""
    require(len(source) == 295 and _v2_hash(source) == TASK13_ORDER, "Manual ordered source mismatch")
    additions = dict(_task13_delta(root)["ordered_peers"]["additions"])
    old = _manual_occurrences(root, before13=True)
    kept = [i for i in range(len(source)) if i + 1 not in additions]
    require(len(old) == len(kept) == 292 and _v2_hash(old) == TASK10_ORDER
            and all(source[i-1] == row for i, row in additions.items())
            and all(source[i][0] == row[0] and source[i][2:] == row[2:] for i, row in zip(kept, old)),
            "Task 13 inherited peer order mismatch")
    return kept, [kept[i] for i in _manual10_order(root, old)]


def _task13_rendered(main, manual, values):
    require(_v2_hash(values) == TASK13_WORKED, "Task 13 evaluated contact transcript mismatch")
    require("Figure A." in main and "Figure B." in main and "Figure C." in manual,
            "Missing rendered lettered figure")
    require(not re.search(r"dec-engine|dec/(?:engine|stdlib|src)/|--check-zero-float", manual),
            "Retired execution instruction in the rendered Manual")
    totals = values[0]
    base, coupled = totals["independent"], totals["coupled"]
    require(f"The independent and coupled totals are {base} and {coupled}. "
            f"Removing that pair gives {base} at unchanged winding." in " ".join(manual.split()),
            "Task 13 printed gate totals mismatch")
    compact = re.sub(r"\s+", "", manual)
    for run in values[0]["runs"]:
        if (run["z"], run["n"]) == (1, 1):
            for encoding in ("oct", "hex"):
                require(run["current"][encoding] in compact, f"Lost rendered {encoding} transcription")
    return dict(sha256=TASK13_WORKED, preparations=len(values[0]["runs"]), retired_commands=0)


_MANUAL10_PINS = tuple(_NATIVE_PINS[name] for name in _MANUAL10_EDITIONS)


def _release_edition(root, books, ledger):
    require((_TASK15_KEY in ledger) == (books == "task15"), "Mixed Task 15 edition")
    if books == "task15":
        require(_v2_hash(ledger[_TASK15_KEY]) == _TASK15_DELTA, "Task 15 delta mismatch")
    require((_TASK14_KEY in ledger) == (books in ("task14", "task15")), "Mixed Task 14 edition")
    if books in ("task14", "task15"):
        require(_v2_hash(ledger[_TASK14_KEY]) == _TASK14_DELTA, "Task 14 delta mismatch")
    if _TASK11_KEY not in ledger:
        require(books not in ("task13", "task14", "task15") and _TASK13_KEY not in ledger, "Task 13 requires Task 11")
        return books
    require(books in ("manual10", "task13", "task14", "task15"), "Task 11 retirement requires Manual 10 on 492 Main")
    require(_v2_hash(ledger[_TASK11_KEY]) == _TASK11_DELTA, "Task 11 retirement inventory mismatch")
    require(not os.path.lexists(root / "dec"), "Retired engine directory present")
    require((_TASK13_KEY in ledger) == (books in ("task13", "task14", "task15")), "Mixed Task 13 edition")
    if books in ("task13", "task14", "task15"):
        require(_v2_hash(ledger[_TASK13_KEY]) == _TASK13_DELTA, "Task 13 delta mismatch")
        return books
    return "twobook11"


def _retirement_transition(delta, added, amended, current):
    """Reconcile historical additions and amendments with the final frozen set."""
    removed = delta["unbound_frozen_sha256"]
    updated = delta["refreshed_frozen_sha256"]
    require({p: row["sha256"] for p, row in added.items() if p.startswith("dec/")} == removed
            and removed.items() <= delta["retired_sha256"].items(),
            "Retired bindings disagree with historical additions")
    require(not any(p.startswith("dec/") for p in current) and len(current) == 181,
            "Unexpected two-book frozen inventory")
    for path, change in updated.items():
        require(path in amended and amended[path]["new_sha256"] == change["old_sha256"]
                and current.get(path) == change["new_sha256"],
                f"Task 11 frozen amendment mismatch: {path}")
    return removed, updated


def _manual10_files(manifest):
    rows = [(e["typst_target"], e["typst_sha256"]) for e in manifest.get("active_source_map", ())
            if e["typst_target"] in TASK10_SLICES]
    require(len(dict(rows)) == len(rows), "Duplicate Manual unit in manifest")
    if any(sha == TASK10_SLICES[path].after for path, sha in rows):
        require(dict(rows) == {k: s.after for k, s in TASK10_SLICES.items()},
                "Mixed Manual 10 target digests")
        return True
    if rows:
        require(dict(rows) == {k: s.before for k, s in TASK10_SLICES.items()},
                "Unrecognized inherited Manual target digests")
    return False


def _manual10_csv(root):
    inventory = {p.relative_to(root).as_posix(): sha256_file(p)
                 for name in ("manual/data", "typst/manual")
                 for p in (root / name).rglob("*") if p.is_file() and p.suffix.lower() == ".csv"}
    require(_v2_hash(inventory) == TASK10_CSV, "Manual CSV inventory or payload changed")
    return len(inventory)


def _manual10_split(root, path, *, task13=False):
    """Only these exact, standalone, IO-free insertions may compute new inline tables."""
    pin = TASK10_SLICES[path]
    data = (root / path).read_bytes()
    if task13:
        data = _before13(root, path, data)
    first, last = pin.offset, pin.offset + pin.size
    chunk = data[first:last]
    _guard_main_name(data.decode("utf-8"))
    require(not re.search(rb"(?i)\bcsv\b|\b(?:read|include|import|image|eval|json|yaml|xml|plugin)\s*\(", chunk),
            f"Manual 10 external input in {path}")
    require(hashlib.sha256(chunk).hexdigest() == pin.insertion,
            f"Ordered content/math parity mismatch in Manual 10 block {path}")
    return data[:first] + data[last:], chunk.decode("utf-8")


def _manual10_math(text, path):
    # Include math nested in procedural table headers and generated cells.
    fields = text.split("$")
    require(len(fields) % 2 == 1, f"Unclosed Manual math in {path}")
    expressions = []
    for field in fields[1::2]:
        ast_value, errors = parse_typst_math_ast(field)
        require(not errors, f"Unsupported Manual math in {path}: {errors}")
        expressions.append(ast_value)
    return expressions


def _manual10_sources(root):
    report = {}
    task13 = native_edition(root) in ("task13", "task14", "task15")
    for path, pin in TASK10_SLICES.items():
        inherited, addition = _manual10_split(root, path, task13=task13)
        require(hashlib.sha256(inherited).hexdigest() == pin.before,
                f"Ordered content/math parity mismatch in inherited {path}")
        exprs = _manual10_math(addition, path)
        require(_v2_hash(exprs) == pin.math_order, f"Manual math sequence mismatch in {path}")
        tokens, unsupported = extract_typst_ordered(addition, path, root=root, emit_boundaries=True)
        require(not unsupported, f"Unsupported Manual derivation in {path}: {unsupported}")
        report[path] = dict(math=len(exprs), math_sha256=pin.math_order, ordered_sha256=_v2_hash(tokens),
                            tokens=len(tokens), events=len(scan_typst_events(addition)), added=len(pin.citations))
    return report


def _manual10_order(root, source):
    """Recover inherited line numbers and place new uses from the independent plan."""
    retained, intended, indexes = [], [], []
    task13 = native_edition(root) in ("task13", "task14", "task15")
    for path in resolve_typst_includes(root, "typst/manual/main.typ"):
        rows = [r for r in source if r[0] == path]
        if path not in TASK10_SLICES:
            indexes.extend(range(len(intended), len(intended) + len(rows)))
            intended.extend(rows)
            retained.extend(rows)
            continue
        pin = TASK10_SLICES[path]
        original, addition = _manual10_split(root, path, task13=task13)
        start = original[:pin.offset].count(b"\n") + 1
        shift = addition.count("\n")
        for row in rows:
            if row[1] < start:
                indexes.append(len(intended))
                intended.append(row)
                retained.append(row)
        intended.extend([path, start + line - 1, macro, key] for line, macro, key in pin.citations)
        for row in rows:
            if row[1] >= start + shift:
                indexes.append(len(intended))
                intended.append(row)
                retained.append([path, row[1] - shift, *row[2:]])
    require(len(retained) == 257 and _v2_hash(retained) == MANUAL_OCCURRENCES,
            "Inherited Manual ordered source mismatch")
    require(intended == source and _v2_hash(intended) == TASK10_ORDER,
            "Manual ordered source mismatch against Task 10 plan")
    return indexes


def _manual10_rendered(stream, values):
    _guard_main_name(stream)
    require(_v2_hash(values) == TASK10_WORKED, "Manual 10 evaluated derivation mismatch")
    first = stream.index("Option 1. Whole tones.")
    score = stream[first:stream.index("Falsification.", first)]
    require([score.count(c) for c in "♯♭×"] == [2, 4, 73], "Local Manual score glyph mismatch")
    compact = re.sub(r"\s+", "", score)
    for row in values[0]["attacks"]:
        require(str(row["end"]) + "".join(row["voices"]) + row["joint"] in compact,
                "Manual percussion lane mismatch")
    return {"derivations": [v["task10"] for v in values], "sha256": TASK10_WORKED,
            "attacks": score.count("×") - 1}


def _select_edition(driver_hash: str, manifest: dict) -> str:
    """Identify Main first, then distinguish its authorized Manual variants."""
    if driver_hash == TRUSTED_TEMPLATE_SHA256["typst/main.typ"]:
        require("native_additions" not in manifest, "Native additions with retained driver")
        require(not _manual10_files(manifest), "Manual 10 requires 492 Main")
        return "retained"
    require(driver_hash == TASK08_FILES["typst/main.typ"], "Trusted Typst template/driver changed")
    if manifest.get("native_additions") == _TASK15.units:
        rows = [(r["typst_target"], r["typst_sha256"]) for r in manifest.get("active_source_map", ())
                if r["typst_target"] in TASK10_SLICES]
        require(len(rows) == len(TASK10_SLICES) and _v2_hash(dict(rows)) == _TASK15_MANUAL,
                "Mixed Task 15 Manual targets")
        return "task15"
    if manifest.get("native_additions") == _TASK14.units:
        rows = [(r["typst_target"], r["typst_sha256"]) for r in manifest.get("active_source_map", ())
                if r["typst_target"] in TASK10_SLICES]
        require(len(rows) == len(TASK10_SLICES) and _v2_hash(dict(rows)) == _TASK14_MANUAL,
                "Mixed Task 14 Manual targets")
        return "task14"
    if manifest.get("native_additions") == _TASK13.units:
        rows = [(r["typst_target"], r["typst_sha256"]) for r in manifest.get("active_source_map", ())
                if r["typst_target"] in TASK10_SLICES]
        require(len(rows) == len(TASK10_SLICES) and _v2_hash(dict(rows)) == _TASK13_MANUAL,
                "Mixed Task 13 Manual targets")
        return "task13"
    matches = [name for name, pins in _NATIVE_PINS.items()
               if name in ("task08", "task12") and manifest.get("native_additions") == pins.units]
    require(len(matches) == 1, "Native unit order or digest mismatch")
    if _manual10_files(manifest):
        require(matches == ["task12"], "Manual 10 requires 492 Main")
        return "manual10"
    return matches[0]


def _unique_fields(pairs):
    fields = dict(pairs)
    require(len(fields) == len(pairs), "Duplicate edition metadata key")
    return fields


def native_edition(root: Path) -> str:
    manifest = json.loads((root / "typst/manifest.json").read_bytes(), object_pairs_hook=_unique_fields)
    books = _select_edition(sha256_file(root / "typst/main.typ"), manifest)
    ledger = json.loads((root / "typst/representation_change_ledger.json").read_bytes(),
                        object_pairs_hook=_unique_fields)
    return _release_edition(root, books, ledger)


def task08_edition(root: Path) -> bool:
    """Compatibility predicate for callers asking whether the Task 08 layer is present."""
    return native_edition(root) != "retained"


def _guard_main_name(text: str) -> None:
    # Fold whitespace and emphasis across inline spans, including PDF line wrapping.
    letters = "".join(c for c in unicodedata.normalize("NFKC", text).casefold() if c.isalpha())
    require("eyeofsauron" not in letters, "Retired Main name in inline prose")


def _matrix_signatures(root: Path, splice: str) -> None:
    """The compaction audit strips floats. Check definitions in these cells separately."""
    tree = ast.parse((root / "scripts/audit_ontology_compaction.py").read_bytes())
    definitions = [ast.literal_eval(s.value) for s in tree.body if isinstance(s, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == "TYPST_SIGNATURE_PATTERNS"
                           for t in s.targets)]
    require(len(definitions) == 1 and _v2_hash(definitions[0]) == "dde79b332b48672b579f035fb79bcb0703c9af60f5f0d0086ae2de650ea426cd",
            "Compaction signature inventory changed")
    compact = re.sub(r"\s+", "", strip_typst_comments(splice))
    for label, pattern in definitions[0].items():
        require(not re.search(pattern, compact), f"Competing signature in Table 4 splice: {label}")
    hooks = re.findall(r"^    \[([^\[\]]+)\],", splice, re.M)
    names = [re.sub(r"\s+", "", label).casefold() for label in hooks]
    require(len(names) == len(set(names)), "Competing signature in Table 4 splice: repeated hook")


# Both the 491 and 492 editions carry the same two scores. Each region must
# supply its own legend and its own 42 + 30 attacks, even across a page break.
_SCORE_COUNTS = {"B.7": (3, 6, 72), "K.1": (15, 30, 72)}


def _guard_scores(regions: dict[str, str]) -> dict:
    observed = {}
    for unit, expected in _SCORE_COUNTS.items():
        counts = tuple(regions[unit].count(g) for g in "♯♭×")
        require(counts == expected, f"Local winding glyph mismatch in {unit}: {counts}")
        observed[unit] = dict(zip("♯♭×", counts))
    return observed


def _score_sources(root: Path) -> dict[str, str]:
    b = (root / "typst/appendices/B_curling_curls.typ").read_text(encoding="utf-8")
    k = (root / "typst/appendices/K_declared_edge_computation.typ").read_text(encoding="utf-8")
    return {"B.7": b.split("<app:cc-c6-winding>", 1)[-1],
            "K.1": k.split("<app:dc-surface-forms>", 1)[-1].split("== Sparse frontier", 1)[0]}


def _score_regions(stream: str, entries: dict) -> dict:
    pages = stream.split("\f")
    regions = {}
    for unit, first, last, start, stop in (
        ("B.7", "app:cc-c6-winding", "app:stochastic-crowning",
         "B.7 C₆ projection and signed winding", "C Stochastic crowning"),
        ("K.1", "app:dc-surface-forms", "app:dc-containment",
         "K.1 Surface forms and lossless aliasing", "K.2 Sparse frontier and containment"),
    ):
        lo, hi = entries[first]["page"], entries[last]["page"]
        require(1 <= lo <= hi <= len(pages), f"Invalid local score pages in {unit}")
        region = "\n".join(pages[lo-1:hi])
        require(start in pages[lo-1] and stop in pages[hi-1] and region.index(start) < region.index(stop),
                f"Missing local winding headings in {unit}")
        regions[unit] = region.split(start, 1)[1].split(stop, 1)[0]
    return regions


def _guard_splice(root: Path, data: bytes, pins: NativePins) -> None:
    left, right, _ = TASK08_RESTORE["typst/sections/06_field.typ"]
    _matrix_signatures(root, data[left:-right].decode("utf-8"))
    if pins is _TASK15:
        data = _before15(root, "typst/sections/06_field.typ", data)
        _matrix_signatures(root, data[left:-right].decode("utf-8"))
    if pins in (_TASK14, _TASK15):
        data = _before14(root, "typst/sections/06_field.typ", data)
        _matrix_signatures(root, data[left:-right].decode("utf-8"))
    if pins in (_NATIVE_PINS["task12"], *_MANUAL10_PINS):
        # Undo only the five new rows and recover the complete 491 field unit.
        retained = data[:80153] + data[-right:]
        require(hashlib.sha256(retained).hexdigest() == TASK08_FILES["typst/sections/06_field.typ"],
                "Retained Table 4 rows or surrounding field text changed")


def _guard_additions(root: Path, pins: NativePins) -> None:
    if pins in (_TASK14, _TASK15):
        _task14_sources(root)
    if pins is _TASK15:
        _task15_sources(root)
    _guard_splice(root, (root / "typst/sections/06_field.typ").read_bytes(), pins)
    _guard_scores(_score_sources(root))
    for rel in resolve_typst_includes(root, "typst/main.typ"):
        _guard_main_name(strip_typst_comments((root / rel).read_text(encoding="utf-8")))
    if pins in (_NATIVE_PINS["task12"], *_MANUAL10_PINS):
        sec = "typst/sections/08_ao_dynamics.typ"
        section = (root / sec).read_bytes()
        if pins in (_TASK13, _TASK14, _TASK15):
            section = _before13(root, sec, section)
            require(hashlib.sha256(section).hexdigest() == TASK12_FILES[sec], "Altered Task 12 source")
        require(hashlib.sha256(section[:15265]).hexdigest() == TASK08_FILES[sec],
                "Retained §8.1–§8.4 changed")
        k = (root / "typst/appendices/K_declared_edge_computation.typ").read_bytes()
        if pins in (_TASK14, _TASK15):
            k = _through14(root, "typst/appendices/K_declared_edge_computation.typ", k)
        require(hashlib.sha256(k[:5772]).hexdigest() == "50a33945c39c2bf6070c956f85979a7206e1f9484765cd56c32e95953146fac5",
                "Retained K.1–K.2 changed")


def _task08_inherited(root, rel, active):
    data = (root / rel).read_bytes()
    if active in _MANUAL10_PINS and rel in TASK10_SLICES:
        data, _ = _manual10_split(root, rel, task13=active in (_TASK13, _TASK14, _TASK15))
    elif active in (_TASK13, _TASK14, _TASK15) and rel.startswith("typst/manual/"):
        data = _before13(root, rel, data)
    if active and rel in TASK08_RESTORE:
        prefix, suffix, original = TASK08_RESTORE[rel]
        data = data[:prefix] + (data[-suffix:] if suffix else b"")
        require(hashlib.sha256(data).hexdigest() == original,
                f"Ordered content/math parity mismatch in retained {rel}")
    return data.decode("utf-8")


def _native_sources(root, clauses, pins: NativePins):
    """Validate the entire native layer separately from the restored historical units."""
    report = {}
    _guard_additions(root, pins)
    for rel, digest in pins.files.items():
        if rel.endswith(".json") or rel == "typst/main.typ":
            continue
        data = (root / rel).read_bytes()
        require(hashlib.sha256(data).hexdigest() == digest,
                f"Ordered content/math parity mismatch in native addition {rel}")
        start, suffix, _ = TASK08_RESTORE.get(rel, (0, 0, None))
        text = data[start:len(data)-suffix].decode("utf-8")
        headings = re.findall(r"^=+ (.+?) <([^>]+)>$", text, re.M)
        require(headings == [(title, key) for key, (owner, title) in pins.headings.items()
                             if rel == owner], f"Native heading order or owner mismatch in {rel}")
        if suffix:
            rows = [re.findall(r"\[([^\[\]]*)\]", line) for line in text.splitlines()]
            require(len(rows) == pins.added_rows and all(len(r) == 4 and all(c.strip() for c in r) for r in rows), "Matrix row or cell mismatch")
            units = [cell for row in rows for cell in row]
        else:
            units = [text]
        ordered = []
        before = len(clauses)
        for source in units:
            tokens, unsupported = extract_typst_ordered(source, rel, root=root, emit_boundaries=True)
            require(not unsupported, f"Unsupported native math in {rel}: {unsupported}")
            ordered.extend(tokens)
            current = []
            for token in tokens + [("end",)]:
                if token[0] in ("W", "P"):
                    current.append(token[1])
                else:
                    if sum(word not in ";:.,?!" for word in current) >= 3:
                        clauses.append((rel, " ".join(current)))
                    current = []
        report[rel] = dict(source_sha256=digest, tokens=len(ordered), token_classes=dict(
            Counter(t[0] for t in ordered)), ordered_sha256=_v2_hash(ordered),
            unsupported=0, clauses=len(clauses)-before, units=len(units))
    return report


def _check_raw_labels(raw, expected, book):
    ids = [x["value"]["id"] for x in raw]
    require(len(ids) == len(set(ids)), f"Duplicate raw ID in {book}")
    fields = ("id", "kind", "number", "display")
    identities = sorted([[r["value"][f] for f in fields] for r in raw])
    require(_v2_hash(identities) == expected, f"Typed native identity mismatch in {book}")


def _manual_occurrences(root, *, before13=False, before14=False):
    occurrences = []
    for rel in resolve_typst_includes(root, "typst/manual/main.typ"):
        raw = (root / rel).read_bytes()
        if before14 and rel == "typst/manual/sections/00_scope.typ":
            raw = _through14(root, rel, raw)
        text = (_before13(root, rel, raw) if before13 else raw).decode("utf-8")
        for m in re.finditer(r'#main(equation|section|appendix|table)\("main:([^"]+)"\)', text):
            occurrences.append([rel, text.count("\n", 0, m.start()) + 1, m[1], m[2]])
    return occurrences


def _peer_fragments(pdf):
    from pypdf import PdfReader

    lines = {}
    for pg, words in _extract_pdf_bbox_lines(pdf):
        lines.setdefault(pg, []).extend(words)
    fragments = []
    for pg, page in enumerate(PdfReader(str(pdf)).pages, 1):
        height = float(page.mediabox.height)
        for ref in page.get("/Annots") or []:
            obj = ref.get_object()
            action = obj.get("/A")
            if not action:
                continue
            uri = str(action.get_object().get("/URI", ""))
            if ".pdf#" not in uri:
                continue
            x0, y0, x1, y1 = map(float, obj["/Rect"])
            lo, hi = height - y1, height - y0
            words = [w for x, y, u, v, w in lines[pg]
                     if lo <= (y+v)/2 <= hi and x0 <= (x+u)/2 <= x1]
            fragments.append((pg, x0, lo, x1, hi, uri, "".join(words)))
    return fragments


def _check_peer_occurrences(source, queries, entries, digest, fragments, *, manual10=False, task13=False):
    """Join by ordinal and source identity before examining any page number."""
    expected = TASK13_ORDER if task13 else TASK10_ORDER if manual10 else MANUAL_OCCURRENCES
    count = 295 if task13 else 257 + (TASK10_NEW_USES if manual10 else 0)
    require(len(source) == len(queries) == count and _v2_hash(source) == expected,
            "Manual ordered source mismatch")
    offset = wrapped = deferred = 0
    for n, ((path, line, macro, key), query) in enumerate(zip(source, queries), 1):
        val, at = query["value"], query["at"]
        entry = entries[key]
        display = {"section": "§", "appendix": "App. ", "table": "Table ", "equation": ""}
        shown = "Main " + display[macro] + entry["display"]
        dest = "main.pdf#page=" + str(entry["page"])
        require(val == dict(macro="main"+macro, raw_id=key, ref_id="main:"+key,
                            resolved_kind=entry["kind"], resolved_number=entry["number"],
                            resolved_display=shown, registry_digest=digest, peer_pdf="main.pdf",
                            target_page=entry["page"], pdf_destination=dest),
                f"Manual query identity mismatch at {path}:{line} (use {n})")
        require(offset < len(fragments), f"Missing annotation at use {n}")
        pg, x, y, u, v, uri, text = fragments[offset]
        offset += 1
        require(uri == dest, f"Peer destination mismatch at use {n}")
        dx, dy = float(at["x"][:-2]) - x, float(at["y"][:-2]) - y
        same = abs(dx) < 0.1 and 0 < dy < v-y
        following = dx > 450 and -8 < dy < 0
        require(pg == at["page"] and (same or following) and u>x and v>y,
                f"Peer geometry mismatch at use {n}")
        deferred += int(following)
        if text.lstrip("(") == "Main":
            require(offset < len(fragments), f"Missing wrapped annotation at use {n}")
            p2, x2, y2, u2, v2, uri2, part = fragments[offset]
            require(uri2 == dest and p2 == pg and 0 < y2-y < 25 and x2 < x and u2>x2
                    and v2>y2 and part and "Main" not in part,
                    f"Broken peer wrap at use {n}")
            offset += 1
            wrapped += 1
            text += part
        require(re.fullmatch(r"[(]?" + re.escape(shown.replace(" ", "")) + r"[).,;:!?]*", text),
                f"Peer display mismatch at use {n}: {text!r}")
    require(offset == len(fragments), "Orphan peer annotation")
    return {"uses": len(source), "fragments": offset, "wrapped": wrapped,
            "moved_to_next_line": deferred, "source_digest": expected}


def _task08_controls(root, out, build, main, raw, queries, identities):
    """Fault the positive native observations one property at a time."""
    source = _manual_occurrences(root)
    edition = native_edition(root)
    manual10 = edition in _MANUAL10_EDITIONS
    task13 = edition in ("task13", "task14", "task15")
    if task13:
        inherited, original = _task13_order(root, source)
    else:
        inherited = _manual10_order(root, source) if manual10 else list(range(257))
        original = inherited
    frags = _peer_fragments(out / "manual.pdf")
    entries = main["entries"]
    digest = main["main_sources_sha256"]
    def check(fragments=frags, records=queries, occurrences=source):
        return _check_peer_occurrences(occurrences, records, entries, digest, fragments, manual10=manual10, task13=task13)
    answer = check()
    rejects = {}
    def reject(key, diagnostic, run):
        try:
            run()
        except ValueError as exc:
            require(diagnostic in str(exc), f"{key} unexpected failure: {exc}")
            rejects[key] = str(exc)
        else:
            raise ValueError(f"{key} accepted a damaged observation")
    def changed(i, uri):
        return (*frags[i][:5], uri, frags[i][6])
    require(frags[0][5] != frags[1][5], "Swap must change two destinations")
    reject("swapped_pages", "destination", lambda: check([
        changed(0, frags[1][5]), changed(1, frags[0][5]), *frags[2:]]))
    reject("duplicate_destination", "destination", lambda: check([changed(0, frags[1][5]), *frags[1:]]))
    reject("noncanonical", "destination", lambda: check([changed(0, "stale.pdf#page=14"), *frags[1:]]))
    reject("range", "destination", lambda: check([changed(0, "main.pdf#page=9999"), *frags[1:]]))
    reject("duplicate_fragment", "Orphan", lambda: check(frags + [frags[-1]]))
    for i, frag in enumerate(frags):
        if frag[6].lstrip("(") == "Main":
            reject(f"missing_wrap_{i+1}", "wrap",
                   lambda: check(frags[:i+1] + frags[i+2:]))
            reject(f"misdirected_wrap_{i+1}", "wrap", lambda: check(
                frags[:i+1] + [changed(i+1, "main.pdf#page=0")] + frags[i+2:]))
    wraps = TASK13_WRAPS if task13 else TASK10_WRAPS if manual10 else 7
    require(answer["wrapped"] == wraps, "Wrapped controls missing")
    answer.update(inherited=len(inherited), added=len(source) - len(inherited))
    i, j = original[98], original[104]
    a, b = queries[i]["value"], queries[j]["value"]
    require(a["raw_id"] != b["raw_id"] and a["resolved_display"] == b["resolved_display"]
            and a["target_page"] == b["target_page"], "Distinct same-page alias witness missing")
    reject("wrong_alias", "identity", lambda: check(records=queries[:i] + [
        dict(queries[i], value=b)] + queries[i+1:]))
    if manual10:
        new = next(n for n in inherited if n not in original) if task13 else next(
            n for n in range(len(source)) if n not in inherited)
        if task13:
            for n in sorted(set(range(len(source))) - set(inherited)):
                reject(f"lost_task13_{n+1}", "ordered source",
                       lambda: check(occurrences=source[:n] + source[n+1:]))
                reject(f"wrong_task13_{n+1}", "identity", lambda: check(records=queries[:n] + [
                    dict(queries[n], value=dict(queries[n]["value"], raw_id="missing"))] + queries[n+1:]))

        reject("lost_new_use", "ordered source", lambda: check(occurrences=source[:new] + source[new+1:]))
        reject("repeated_new_use", "ordered source", lambda: check(occurrences=source[:new+1] + source[new:]))
        reject("wrong_new_identity", "identity", lambda: check(records=queries[:new] + [
            dict(queries[new], value=dict(queries[new]["value"], raw_id="missing"))] + queries[new+1:]))
    reject("wrong_source_order", "ordered source",
           lambda: check(occurrences=[source[1], source[0], *source[2:]]))
    reject("stale_peer_hash", "SHA-256", lambda: verify_delivered_peer_links(
        out, dict(build, main_pdf_sha256="0"*64), main, queries))
    reject("duplicate_raw_id", "Duplicate raw ID",
           lambda: _check_raw_labels([raw[0], *raw[:-1]], identities, "Main"))
    reject("typed_label", "identity", lambda: _check_raw_labels(
        [dict(value=dict(raw[0]["value"], kind="equation")), *raw[1:]], identities, "Main"))
    answer["rejections"] = rejects
    return answer


def verify_baseline_immutability(
    root: Path, manifest: dict, baseline_root: Path | None = None
) -> dict:
    pins = _NATIVE_PINS.get(native_edition(root))
    protected = manifest["baseline_protected_sha256"]
    require(len(protected) == 211, f"Expected 211 protected baseline files, got {len(protected)}")

    tex_count = bib_count = img_count = data_count = 0
    for rel in sorted(protected):
        if rel.endswith(".tex"):
            tex_count += 1
        if rel.endswith(".bib"):
            bib_count += 1
        if rel.endswith((".png", ".jpg")):
            img_count += 1
        if rel.startswith("manual/data/"):
            data_count += 1
    require(tex_count == 54, f"Expected 54 protected TeX files, got {tex_count}")
    require(bib_count == 2, f"Expected 2 protected BibTeX files, got {bib_count}")
    require(img_count == 49, f"Expected 49 protected images, got {img_count}")
    require(data_count == 116, f"Expected 116 protected manual/data files, got {data_count}")

    snap_manifest_path = root / "archive/latex_baseline_98ddfa0/BASELINE_MANIFEST.json"
    archived_rel_map: dict[str, str] = {}
    archived_editorial_count = 0
    archived_data_count = 0
    inplace_paths: list[str] = []
    if snap_manifest_path.is_file():
        mat = load_module(root, "aod_materialize_latex_baseline", "scripts/materialize_latex_baseline.py")
        base_manifest = mat.load_and_verify_baseline(root)
        by_orig = {e["original_path"]: e for e in base_manifest["entries"]}
        require(
            set(by_orig) == set(protected),
            f"BASELINE_MANIFEST.json entry set differs from typst/manifest.json: "
            f"missing={sorted(set(protected) - set(by_orig))}, extra={sorted(set(by_orig) - set(protected))}",
        )
        for orig, expected_sha in sorted(protected.items()):
            entry = by_orig[orig]
            require(
                entry["sha256"] == expected_sha,
                f"Baseline digest mismatch between manifest and archive for {orig}",
            )
            if entry["role"] in ("archived_editorial_tex", "archived_baseline_data"):
                archived_rel_map[orig] = entry["retained_location"]
                if entry["role"] == "archived_editorial_tex":
                    archived_editorial_count += 1
                else:
                    archived_data_count += 1
            else:
                inplace_paths.append(orig)
        if baseline_root is not None:
            for key_tex in ("main.tex", "manual/main.tex"):
                p_b = Path(baseline_root) / key_tex
                require(p_b.is_file() and sha256_file(p_b) == protected[key_tex],
                        f"Materialized baseline root digest mismatch for {key_tex}")
    else:
        for rel, expected_sha in sorted(protected.items()):
            p = root / rel
            require(p.is_file(), f"Protected baseline file missing: {rel}")
            actual_sha = sha256_file(p)
            require(actual_sha == expected_sha, f"Protected baseline file modified: {rel}")
            inplace_paths.append(rel)

    # Load independently verifier-pinned Phase 1 origin inventory (works in BOTH Git and non-Git source.zip!)
    origin_inv_path = root / PHASE1_ORIGIN_INVENTORY_REL
    require(
        origin_inv_path.is_file(),
        f"Missing bound accepted Phase 1 origin inventory: {PHASE1_ORIGIN_INVENTORY_REL}",
    )
    actual_origin_sha = sha256_file(origin_inv_path)
    require(
        actual_origin_sha == PHASE1_ORIGIN_INVENTORY_SHA256,
        f"Accepted Phase 1 origin inventory digest mismatch ({PHASE1_ORIGIN_INVENTORY_REL}): "
        f"expected {PHASE1_ORIGIN_INVENTORY_SHA256}, got {actual_origin_sha}",
    )
    origin_inv = json.loads(origin_inv_path.read_text(encoding="utf-8"))
    require(
        origin_inv.get("schema") == "aod.m4.phase1.origin-inventory.v1"
        and origin_inv.get("phase1_accepted_commit") == PHASE1_ACCEPTED_COMMIT
        and origin_inv.get("phase1_accepted_tree") == PHASE1_ACCEPTED_TREE
        and origin_inv.get("historical_scientific_baseline_commit") == SCIENTIFIC_BASELINE_COMMIT,
        "Accepted Phase 1 origin inventory metadata mismatch",
    )

    p1_contracts: dict[str, str] = origin_inv["phase1_contracts_sha256"]
    p1_cb: dict = origin_inv["phase1_canonical_bindings"]
    p1_frozen: dict[str, str] = p1_cb["frozen_sha256"]

    # Cross-check against live Git commits when .git is present (both 98ddfa0 and e6f2097)
    git_hist_checked = False
    git_p1_checked = False
    if (root / ".git").exists():
        chk_hist = subprocess.run(
            ["git", "rev-parse", "--verify", f"{SCIENTIFIC_BASELINE_COMMIT}^{{commit}}"],
            cwd=root, capture_output=True, text=True,
        )
        if chk_hist.returncode == 0:
            git_hist_checked = True
            if inplace_paths:
                diff_proc = subprocess.run(
                    ["git", "diff", "--name-only", SCIENTIFIC_BASELINE_COMMIT, "--", *sorted(inplace_paths)],
                    cwd=root, capture_output=True, text=True, check=True,
                )
                changed = [ln for ln in diff_proc.stdout.splitlines() if ln.strip()]
                require(not changed, f"Preserved baseline files differ from {SCIENTIFIC_BASELINE_COMMIT}: {changed}")
            for orig, retained in sorted(archived_rel_map.items()):
                orig_bytes = subprocess.run(
                    ["git", "show", f"{SCIENTIFIC_BASELINE_COMMIT}:{orig}"],
                    cwd=root, capture_output=True, check=True,
                ).stdout
                require(
                    hashlib.sha256(orig_bytes).hexdigest() == sha256_file(root / retained),
                    f"Archived baseline copy differs from {SCIENTIFIC_BASELINE_COMMIT}:{orig}: {retained}",
                )
            hist_cb_bytes = subprocess.run(
                ["git", "show", f"{SCIENTIFIC_BASELINE_COMMIT}:contracts/scientific/CANONICAL_BINDINGS.json"],
                cwd=root, capture_output=True, check=True,
            ).stdout
            require(
                hashlib.sha256(hist_cb_bytes).hexdigest() == origin_inv["historical_canonical_bindings_sha256"],
                "Historical 98ddfa0 CANONICAL_BINDINGS.json digest disagrees with origin inventory",
            )

        chk_p1 = subprocess.run(
            ["git", "rev-parse", "--verify", f"{PHASE1_ACCEPTED_COMMIT}^{{commit}}"],
            cwd=root, capture_output=True, text=True,
        )
        if chk_p1.returncode == 0:
            git_p1_checked = True
            p1_tree_actual = subprocess.run(
                ["git", "rev-parse", f"{PHASE1_ACCEPTED_COMMIT}^{{tree}}"],
                cwd=root, capture_output=True, text=True, check=True,
            ).stdout.strip()
            require(
                p1_tree_actual == PHASE1_ACCEPTED_TREE,
                f"Accepted Phase 1 tree mismatch: expected {PHASE1_ACCEPTED_TREE}, got {p1_tree_actual}",
            )
            for c_rel, c_sha in sorted(p1_contracts.items()):
                c_bytes = subprocess.run(
                    ["git", "show", f"{PHASE1_ACCEPTED_COMMIT}:{c_rel}"],
                    cwd=root, capture_output=True, check=True,
                ).stdout
                require(
                    hashlib.sha256(c_bytes).hexdigest() == c_sha,
                    f"Phase 1 contract digest mismatch vs Git {PHASE1_ACCEPTED_COMMIT}:{c_rel}",
                )

    # -------------------------------------------------------------------------
    # Relation 1: Historical Scientific Preservation (98ddfa0 -> candidate)
    # Runs identically in BOTH Git and non-Git source.zip contexts.
    # -------------------------------------------------------------------------
    curr_cb = json.loads((root / "contracts/scientific/CANONICAL_BINDINGS.json").read_text(encoding="utf-8"))
    tex_to_typ = {e["tex_source"]: e["typst_target"] for e in manifest["active_source_map"]}

    require(curr_cb.get("schema") == p1_cb["contract_schema"], "CANONICAL_BINDINGS.json schema changed")
    require(curr_cb.get("formulas") == p1_cb["formulas"],
            "Scientific formulas in CANONICAL_BINDINGS.json changed")
    require(len(curr_cb.get("ownership", [])) == len(p1_cb["ownership"]),
            "Ownership group count changed in CANONICAL_BINDINGS.json")
    for b_row, c_row in zip(p1_cb["ownership"], curr_cb["ownership"]):
        exp_row = dict(b_row)
        if c_row.get("path") != b_row["path"]:
            exp_row["path"] = tex_to_typ.get(b_row["path"], b_row["path"])
        require(c_row == exp_row, f"Ownership scientific content changed for {b_row.get('concept')}")
    for b_fam, c_fam in zip(p1_cb["manual_families"], curr_cb["manual_families"]):
        exp_fam = dict(b_fam)
        if c_fam.get("manual_path") != b_fam["manual_path"]:
            exp_fam["manual_path"] = tex_to_typ.get(b_fam["manual_path"], b_fam["manual_path"])
        require(c_fam == exp_fam, f"Manual family scientific content changed for {b_fam.get('id')}")
    for b_sig, c_sig in zip(p1_cb["unique_signatures"], curr_cb["unique_signatures"]):
        exp_sig = dict(b_sig)
        if c_sig.get("path") != b_sig["path"]:
            exp_sig["path"] = tex_to_typ.get(b_sig["path"], b_sig["path"])
        require(c_sig == exp_sig, f"Unique signature scientific content changed for {b_sig.get('anchor')}")
    require(set(curr_cb.get("supplemental_formulas", {})) == set(p1_cb["supplemental_formulas"]),
            "Supplemental formula keys changed in CANONICAL_BINDINGS.json")
    for k, b_sup in p1_cb["supplemental_formulas"].items():
        c_sup = curr_cb["supplemental_formulas"][k]
        exp_sup = dict(b_sup)
        if c_sup.get("path") != b_sup["path"]:
            exp_sup["path"] = tex_to_typ.get(b_sup["path"], b_sup["path"])
        require(c_sup == exp_sup, f"Supplemental formula content changed for {k}")

    # -------------------------------------------------------------------------
    # Relation 2: Accepted Phase 1 (e6f2097) -> Phase 2 Representation Transition
    # Runs identically in BOTH Git and non-Git source.zip contexts.
    # -------------------------------------------------------------------------
    ledger_path = root / "typst/representation_change_ledger.json"
    require(ledger_path.is_file(), f"Missing representation change ledger: {ledger_path}")
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    require(
        ledger.get("schema") == "aod.m4.phase2.representation-change-ledger.v1",
        "Invalid representation_change_ledger.json schema",
    )
    require(
        ledger.get("historical_scientific_baseline_commit") == SCIENTIFIC_BASELINE_COMMIT,
        f"Representation ledger historical_scientific_baseline_commit mismatch: "
        f"expected {SCIENTIFIC_BASELINE_COMMIT}, got {ledger.get('historical_scientific_baseline_commit')!r}",
    )
    require(
        ledger.get("phase1_accepted_commit") == PHASE1_ACCEPTED_COMMIT,
        f"Representation ledger declared origin phase1_accepted_commit mismatch: "
        f"expected {PHASE1_ACCEPTED_COMMIT}, got {ledger.get('phase1_accepted_commit')!r}",
    )

    # 2a. Complete contracts/scientific/ transition check (all 17 contracts vs Phase 1)
    contract_amendments = _unique_ledger_map(
        ledger.get("contract_amendments", []), "contract", "contract_amendments"
    )
    contracts_dir = root / "contracts/scientific"
    on_disk_contracts = {
        p.relative_to(root).as_posix()
        for p in contracts_dir.rglob("*")
        if p.is_file() or p.is_symlink()
    }
    require(
        on_disk_contracts == set(p1_contracts),
        f"contracts/scientific/ inventory changed vs Phase 1: "
        f"extra={sorted(on_disk_contracts - set(p1_contracts))}, "
        f"missing={sorted(set(p1_contracts) - on_disk_contracts)}",
    )
    for c_path, rec in sorted(contract_amendments.items()):
        require(c_path in p1_contracts, f"Contract amendment references unknown Phase 1 contract: {c_path}")
        if c_path in M4_5_SCIENTIFIC_CONTRACT_EXTENSIONS:
            expected_scope = M4_5_SCIENTIFIC_CONTRACT_EXTENSIONS[c_path]
            require(
                rec.get("scientific_substance_changed") is True
                and rec.get("scope") == expected_scope,
                f"Scientific contract extension must declare scientific_substance_changed=true "
                f"and scope={expected_scope!r}: {c_path}",
            )
        else:
            require(rec.get("scientific_substance_changed") is False,
                    f"Contract amendment must declare scientific_substance_changed=false: {c_path}")
        require(
            rec.get("old_sha256") == p1_contracts[c_path],
            f"Contract amendment old_sha256 for {c_path} disagrees with accepted Phase 1 ({PHASE1_ACCEPTED_COMMIT}): "
            f"expected {p1_contracts[c_path]}, got {rec.get('old_sha256')}",
        )
        actual_c_sha = sha256_file(root / c_path)
        require(
            (rec.get("new_sha256"), actual_c_sha) == (
                pins.contracts[c_path] if pins and c_path in pins.contracts
                else (actual_c_sha, actual_c_sha)),
            f"Contract amendment new_sha256 for {c_path} disagrees with current file: "
            f"ledger={rec.get('new_sha256')}, disk={actual_c_sha}",
        )
        require(
            rec.get("old_sha256") != rec.get("new_sha256"),
            f"No-op contract amendment declared in ledger: {c_path}",
        )
    untouched_contracts = 0
    for c_path, p1_sha in sorted(p1_contracts.items()):
        if c_path not in contract_amendments:
            actual_c_sha = sha256_file(root / c_path)
            require(
                actual_c_sha == p1_sha,
                f"Undeclared contract transition outside representation ledger: {c_path} "
                f"(Phase 1={p1_sha}, current={actual_c_sha})",
            )
            untouched_contracts += 1

    # 2b. Complete frozen_sha256 transition check (vs accepted Phase 1 e6f2097, NOT 98ddfa0)
    rel_by_old = _unique_ledger_map(
        ledger.get("frozen_sha256_relocations", []), "old_path", "frozen_sha256_relocations(old_path)"
    )
    rel_by_new = _unique_ledger_map(
        ledger.get("frozen_sha256_relocations", []), "new_path", "frozen_sha256_relocations(new_path)"
    )
    amended = _unique_ledger_map(
        ledger.get("frozen_sha256_amendments", []), "path", "frozen_sha256_amendments"
    )
    retired = _unique_ledger_map(
        ledger.get("frozen_sha256_retirements", []), "path", "frozen_sha256_retirements"
    )
    added = _unique_ledger_map(
        ledger.get("frozen_sha256_additions", []), "path", "frozen_sha256_additions"
    )

    # Disjointness & domain checks
    overlap_ra = (set(rel_by_old) & set(amended)) | (set(rel_by_old) & set(retired)) | (set(amended) & set(retired))
    require(not overlap_ra, f"Path declared in multiple frozen transition lists: {sorted(overlap_ra)}")
    overlap_add = (set(added) & set(p1_frozen)) | (set(added) & set(rel_by_new))
    require(not overlap_add, f"Added frozen_sha256 path collides with Phase 1 or relocated path: {sorted(overlap_add)}")
    unknown_rel = set(rel_by_old) - set(p1_frozen)
    require(not unknown_rel, f"Relocation references path absent from Phase 1 frozen_sha256: {sorted(unknown_rel)}")
    unknown_amd = set(amended) - set(p1_frozen)
    require(not unknown_amd, f"Amendment references path absent from Phase 1 frozen_sha256: {sorted(unknown_amd)}")
    unknown_ret = set(retired) - set(p1_frozen)
    require(not unknown_ret, f"Retirement references path absent from Phase 1 frozen_sha256: {sorted(unknown_ret)}")

    curr_frozen = curr_cb["frozen_sha256"]
    removed, updated = {}, {}
    if pins in (_TASK13, _TASK14, _TASK15):
        prior = _NATIVE_PINS["twobook11"].contracts[_AWARENESS][1]
        active = pins.contracts[_AWARENESS][1]
        require(curr_frozen.get(_AWARENESS) == active and
                ledger[_TASK13_KEY]["contract_digests"][_AWARENESS] == dict(before=prior, after=active),
                "Task 13 Awareness transition mismatch")
        removed, updated = _retirement_transition(ledger[_TASK11_KEY], added, amended,
                                                  {**curr_frozen, _AWARENESS: prior})
        updated = {**updated, _AWARENESS: dict(old_sha256=prior, new_sha256=active)}
    elif pins is _NATIVE_PINS["twobook11"]:
        removed, updated = _retirement_transition(ledger[_TASK11_KEY], added, amended, curr_frozen)
    for p1_k, p1_sha in sorted(p1_frozen.items()):
        if p1_k in rel_by_old:
            rel_rec = rel_by_old[p1_k]
            new_k = rel_rec["new_path"]
            require(
                rel_rec.get("sha256") == p1_sha,
                f"Relocated frozen_sha256 ledger digest mismatch for {p1_k}: "
                f"Phase 1={p1_sha}, ledger={rel_rec.get('sha256')}",
            )
            require(
                curr_frozen.get(new_k) == p1_sha,
                f"Relocated frozen_sha256 entry {p1_k} -> {new_k} digest mismatch in CANONICAL_BINDINGS.json",
            )
            require(
                (root / new_k).is_file() and sha256_file(root / new_k) == p1_sha,
                f"Relocated file on disk disagrees with Phase 1 digest: {new_k}",
            )
        elif p1_k in retired:
            ret_rec = retired[p1_k]
            require(
                ret_rec.get("old_sha256") == p1_sha,
                f"Retired frozen_sha256 old_sha256 for {p1_k} disagrees with accepted Phase 1 "
                f"({PHASE1_ACCEPTED_COMMIT}): expected {p1_sha}, got {ret_rec.get('old_sha256')}",
            )
            require(
                p1_k not in curr_frozen and not (root / p1_k).exists(),
                f"Retired frozen_sha256 path still present in contract or on disk: {p1_k}",
            )
            repl = ret_rec.get("replaced_by", "")
            # This replacement was present at Phase 2. Prove both links
            # through the pinned historical addition and subsequent retirement.
            if repl in removed:
                require(added[repl]["sha256"] == removed[repl],
                        f"Unverified historical replacement for {p1_k}")
                continue
            require(
                isinstance(repl, str) and bool(repl) and repl in curr_frozen and (root / repl).is_file(),
                f"Retired frozen_sha256 path {p1_k} must name an active replacement in frozen_sha256: {repl!r}",
            )
        elif p1_k in amended:
            amd_rec = amended[p1_k]
            require(
                amd_rec.get("old_sha256") == p1_sha,
                f"Amended frozen_sha256 old_sha256 for {p1_k} disagrees with accepted Phase 1 "
                f"({PHASE1_ACCEPTED_COMMIT}): expected {p1_sha}, got {amd_rec.get('old_sha256')}",
            )
            require(
                updated.get(p1_k, amd_rec).get("new_sha256") == curr_frozen.get(p1_k),
                f"Amended frozen_sha256 new_sha256 for {p1_k} disagrees with CANONICAL_BINDINGS.json: "
                f"ledger={amd_rec.get('new_sha256')}, contract={curr_frozen.get(p1_k)}",
            )
            require(
                (root / p1_k).is_file() and sha256_file(root / p1_k) == curr_frozen[p1_k],
                f"Amended file on disk disagrees with ledger new_sha256: {p1_k}",
            )
            require(
                amd_rec["old_sha256"] != amd_rec["new_sha256"],
                f"No-op frozen_sha256 amendment declared in ledger: {p1_k}",
            )
        else:
            require(
                curr_frozen.get(p1_k) == p1_sha,
                f"Undeclared frozen_sha256 transition outside representation ledger: {p1_k} "
                f"(Phase 1={p1_sha}, current={curr_frozen.get(p1_k)})",
            )
            require(
                (root / p1_k).is_file() and sha256_file(root / p1_k) == p1_sha,
                f"Untouched frozen_sha256 file on disk disagrees with Phase 1 digest: {p1_k}",
            )

    expected_keys = (set(p1_frozen) - set(rel_by_old) - set(retired)) | set(rel_by_new) | set(added)
    expected_keys -= removed.keys()
    require(
        set(curr_frozen) == expected_keys,
        f"frozen_sha256 key set disagrees with representation ledger: "
        f"extra={sorted(set(curr_frozen) - expected_keys)}, "
        f"missing={sorted(expected_keys - set(curr_frozen))}",
    )
    for add_k, add_rec in sorted(added.items()):
        if add_k in removed:
            continue  # Already matched to the sealed pre-removal digest.
        wanted = add_rec.get("sha256")
        if pins and add_k == "typst/main.typ":
            require(wanted == TRUSTED_TEMPLATE_SHA256[add_k], "Historical driver pin changed")
            wanted = pins.files[add_k]
        require(
            curr_frozen.get(add_k) == wanted,
            f"Added frozen_sha256 entry {add_k} disagrees with CANONICAL_BINDINGS.json",
        )
        require(
            (root / add_k).is_file() and sha256_file(root / add_k) == wanted,
            f"Added frozen_sha256 file on disk disagrees with ledger: {add_k}",
        )

    expected_summary = {
        "contracts_amended": len(contract_amendments),
        "contracts_untouched": untouched_contracts,
        "frozen_relocations": len(rel_by_old),
        "frozen_additions": len(added),
        "frozen_amendments": len(amended),
        "frozen_total_after": len(curr_frozen) + len(removed),
    }
    if "frozen_sha256_retirements" in ledger:
        expected_summary["frozen_retirements"] = len(retired)
    require(
        ledger.get("summary") == expected_summary,
        f"Representation ledger summary disagrees with actual entries: "
        f"expected={expected_summary}, got={ledger.get('summary')}",
    )

    if pins:
        require(sha256_file(root / "typst/representation_change_ledger.json") == pins.ledger,
                "Native representation ledger mismatch")
    return {
        "protected_baseline_files": len(protected),
        "archived_editorial_tex_files": archived_editorial_count,
        "archived_baseline_data_files": archived_data_count,
        "preserved_in_place_files": len(inplace_paths),
        "tex_files_unchanged": tex_count,
        "bib_files_unchanged": bib_count,
        "image_files_unchanged": img_count,
        "manual_data_files_unchanged": data_count,
        "historical_baseline_preservation_verified": True,
        "phase1_transition_verified": True,
        "phase1_accepted_commit": PHASE1_ACCEPTED_COMMIT,
        "phase1_origin_inventory_sha256": PHASE1_ORIGIN_INVENTORY_SHA256,
        "git_baseline_cross_checked": git_hist_checked,
        "git_phase1_cross_checked": git_p1_checked,
        "representation_change_ledger_verified": True,
        "amended_contracts_count": len(contract_amendments),
        "amended_frozen_entries_count": len(amended),
        "edition": native_edition(root),
        "active_frozen_entries": len(curr_frozen),
        "task11_retired_bindings": len(removed),
        "task11_refreshed_bindings": len(updated),
    }


# =============================================================================
# Gate A2: Evaluation Policy (trusted template pins, manifest digests, and a
# mode-aware allowlist for every Typst content file). Typst show rules, local
# definitions, styling and overlays can change the evaluated publication without
# changing source tokens; content files may therefore only use the reviewed,
# content-neutral vocabulary below, and the files that define evaluation
# semantics are pinned byte-for-byte by this verifier.
# =============================================================================

def _math_ast_sha256(mtk: tuple) -> str:
    return hashlib.sha256(repr(mtk).encode("utf-8")).hexdigest()


POST_BASELINE_MAIN_EXTENSION_UNITS = frozenset({
    "typst/sections/03_afc_basis.typ",
    "typst/sections/08_awareness_learning_mindfulness.typ",
})

POST_BASELINE_MAIN_EQUATION_LABELS = frozenset({
    "eq:awareness-cell-density",
    "eq:awareness-iterated-carriage",
    "eq:awareness-reos-response",
    "eq:cluster-chiral-parity-split",
    "eq:cluster-core-shell-chiral-beat",
    "eq:cluster-sadar-balance",
    "eq:duon-wavelet-packet",
    "eq:packet-rank-transport",
    "eq:packet-recipient-three-outcomes",
    "eq:packet-shedding-conservation",
    "eq:packet-standing-propagating-split",
    "eq:scale-invariant-cadence-shell-law",
})

POST_BASELINE_MAIN_LABELS = frozenset({
    "app:cc-compact-shorthand",
    "eq:awareness-cell-density",
    "eq:awareness-iterated-carriage",
    "eq:awareness-reos-response",
    "eq:cluster-chiral-parity-split",
    "eq:cluster-core-shell-chiral-beat",
    "eq:cluster-sadar-balance",
    "eq:duon-wavelet-packet",
    "eq:packet-rank-transport",
    "eq:packet-recipient-three-outcomes",
    "eq:packet-shedding-conservation",
    "eq:packet-standing-propagating-split",
    "eq:scale-invariant-cadence-shell-law",
    "fig:all-scale-packet-kick-reflection",
    "fig:scale-invariant-concentric-shells-r0-to-r3",
    "subsec:all-scale-duon-wavelet-packets",
    "subsec:awareness-density-reos",
    "subsec:awareness-octaves",
    "subsec:cluster-sadar-scale-invariant",
    "subsec:packet-shell-kick-reflection",
    "tab:main-audit-falsification-matrix",
    "tab:main-cluster-sadar-operators",
    "tab:main-enclosure-shedding-ladder",
    "tab:main-ontology-type-separation",
})

POST_BASELINE_MANUAL_EXTENSION_UNITS = frozenset({
    'typst/manual/sections/00_scope.typ',
    'typst/manual/sections/09_prediction_test_fixture_registry.typ',
})

POST_BASELINE_COMPACTED_MAIN_UNITS = frozenset({
    'typst/appendices/B_curling_curls.typ',
    'typst/appendices/D_cycle_shedding_demonstration.typ',
    'typst/appendices/F_wave.typ',
    'typst/sections/05_curl_closure_duon_current.typ',
    'typst/sections/06_field.typ',
    'typst/sections/06_wave_state_relational_time.typ',
})

POST_BASELINE_COMPACTED_MAIN_INLINE_MATH: dict[str, frozenset] = {
    'typst/appendices/B_curling_curls.typ': frozenset({
        ('MATH', ('seq', (('sub', ('sym', 'Gamma'), ('seq', (('sym', 'm'), ('op', '-'), ('num', '1')))), ('op', '<'), ('sym', 'a'), ('op', '<='), ('sub', ('sym', 'Gamma'), ('sym', 'm'))))),
        ('MATH', ('seq', (('sub', ('sym', 'L'), ('text', 'def')), ('group', '(', ('sym', 'a')), ('op', '='), ('num', '2'), ('sym', 'm')))),
        ('MATH', ('seq', (('sym', 'L'), ('op', '='), ('sub', ('sym', 'L'), ('text', 'def')), ('group', '(', ('sym', 'a'))))),
        ('MATH', ('seq', (('sym', 'a'), ('op', '='), ('num', '0')))),
        ('MATH', ('seq', (('sym', 'a'), ('op', '>'), ('num', '0')))),
        ('MATH', ('seq', (('sym', 'b'), ('op', '='), ('num', '0')))),
        ('MATH', ('seq', (('sym', 'c'), ('op', '!='), ('sym', 'a')))),
        ('MATH', ('seq', (('sym', 'c'), ('op', '='), ('sym', 'a')))),
        ('MATH', ('sym', 'L')),
    }),
    'typst/appendices/D_cycle_shedding_demonstration.typ': frozenset({
        ('MATH', ('group', '(', ('seq', (('sub', ('sym', 'eta'), ('text', 'ret')), ('op', ','), ('sub', ('sym', 'gamma'), ('sym', 'span')), ('op', ','), ('sub', ('sym', 'lambda'), ('text', 'reclose')))))),
        ('MATH', ('seq', (('sub', ('accent', 'tilde', ('sym', 'P')), ('sym', 't')), ('op', '='), ('sub', ('sym', 'P'), ('sym', 't')), ('op', '+'), ('sub', ('sym', 'X'), ('sym', 't'))))),
    }),
    'typst/appendices/F_wave.typ': frozenset(),
    'typst/sections/05_curl_closure_duon_current.typ': frozenset(),
    'typst/sections/06_field.typ': frozenset({
        ('MATH', ('font', 'cal', ('sym', 'K'))),
        ('MATH', ('group', '(', ('seq', (('num', '3'), ('op', ':'), ('num', '3'), ('op', ','), ('num', '3'), ('op', ':'), ('num', '4'), ('op', ','), ('num', '1'), ('op', ':'), ('num', '2'))))),
        ('MATH', ('group', '(', ('seq', (('sub', ('sym', 'n'), ('num', '33')), ('op', ','), ('sub', ('sym', 'n'), ('num', '34')), ('op', ','), ('sub', ('sym', 'n'), ('num', '12')))))),
        ('MATH', ('group', '(', ('seq', (('sub', ('sym', 'n'), ('num', '33')), ('sym', 'mod'), ('num', '2'), ('op', ','), ('sub', ('sym', 'n'), ('num', '34')), ('sym', 'mod'), ('num', '2'), ('op', ','), ('sub', ('sym', 'n'), ('num', '12')), ('sym', 'mod'), ('num', '2'))))),
        ('MATH', ('group', 'angle', ('seq', (('sym', 'a'), ('group', '(', ('sym', 's')), ('op', ':'), ('sym', 'b'), ('group', '(', ('sym', 's')), ('op', ':'), ('sym', 'c'), ('group', '(', ('sym', 's')), ('text', '::'), ('sym', 'L'))))),
        ('MATH', ('num', '1')),
        ('MATH', ('op', '+')),
        ('MATH', ('seq', (('font', 'cal', ('sym', 'E')), ('group', '(', ('seq', (('sym', 'R'), ('op', ','), ('sym', 'B')))), ('op', '='), ('num', '0')))),
        ('MATH', ('seq', (('font', 'cal', ('sym', 'K')), ('op', '='), ('group', '{', ('seq', (('sub', ('sym', 'F'), ('num', '1')), ('op', ','), ('sym', 'dots'), ('op', ','), ('sub', ('sym', 'F'), ('sym', 'M')))))))),
        ('MATH', ('seq', (('group', '(', ('seq', (('sub', ('sym', 'n'), ('num', '33')), ('op', ','), ('sub', ('sym', 'n'), ('num', '34')), ('op', ','), ('sub', ('sym', 'n'), ('num', '12'))))), ('sym', 'mod'), ('num', '2')))),
        ('MATH', ('seq', (('num', '1'), ('op', ':'), ('num', '2')))),
        ('MATH', ('seq', (('num', '3'), ('op', ':'), ('num', '3')))),
        ('MATH', ('seq', (('num', '3'), ('op', ':'), ('num', '4')))),
        ('MATH', ('seq', (('num', '3'), ('op', ':'), ('num', '4'), ('op', '->'), ('num', '3'), ('op', ':'), ('num', '3')))),
        ('MATH', ('seq', (('op', '|'), ('sym', 'G'), ('op', '|'), ('op', '='), ('sym', 'N')))),
        ('MATH', ('seq', (('sub', ('font', 'bf', ('sym', 'A')), ('font', 'cal', ('sym', 'K'))), ('group', '(', ('sub', ('sym', 'B'), ('sym', 'r')))))),
        ('MATH', ('seq', (('sub', ('font', 'bf', ('sym', 'A')), ('font', 'cal', ('sym', 'K'))), ('group', '(', ('sub', ('sym', 'B'), ('sym', 'r'))), ('op', '='), ('subsup', ('sym', 'sum'), ('seq', (('sym', 'i'), ('op', '='), ('num', '1'))), ('sym', 'M')), ('sub', ('font', 'bf', ('sym', 'A')), ('sub', ('sym', 'F'), ('sym', 'i'))), ('group', '(', ('sub', ('sym', 'B'), ('seq', (('sym', 'r'), ('op', ','), ('sym', 'i'))))), ('op', '+'), ('sub', ('sym', 'sum'), ('seq', (('num', '1'), ('op', '<='), ('sym', 'i'), ('op', '!='), ('sym', 'j'), ('op', '<='), ('sym', 'M')))), ('sub', ('font', 'bf', ('sym', 'A')), ('seq', (('sym', 'i'), ('op', '<-'), ('sym', 'j')))), ('group', '(', ('sub', ('sym', 'B'), ('sym', 'r'))), ('op', '+'), ('subsup', ('sym', 'sum'), ('seq', (('sym', 's'), ('op', '='), ('num', '1'))), ('sym', 'n')), ('sub', ('font', 'bf', ('sym', 'A')), ('seq', (('sub', ('font', 'cal', ('sym', 'K')), ('num', '0')), ('op', '<->'), ('sub', ('sym', 'S'), ('sym', 's'))))), ('group', '(', ('sub', ('sym', 'B'), ('sym', 'r'))), ('op', '.')))),
        ('MATH', ('seq', (('sub', ('font', 'bf', ('sym', 'A')), ('font', 'cal', ('sym', 'K'))), ('group', '(', ('sub', ('sym', 'B'), ('sym', 'r'))), ('op', '='), ('sym', 'sum'), ('sub', ('font', 'bf', ('sym', 'A')), ('sub', ('sym', 'F'), ('sym', 'i'))), ('op', '+'), ('sym', 'sum'), ('sub', ('font', 'bf', ('sym', 'A')), ('seq', (('sym', 'i'), ('op', '<-'), ('sym', 'j')))), ('op', '+'), ('sym', 'sum'), ('sub', ('font', 'bf', ('sym', 'A')), ('seq', (('sub', ('font', 'cal', ('sym', 'K')), ('num', '0')), ('op', '<->'), ('sub', ('sym', 'S'), ('sym', 's')))))))),
        ('MATH', ('seq', (('sub', ('font', 'bf', ('sym', 'A')), ('sub', ('sym', 'F'), ('sym', 'i'))), ('group', '(', ('sub', ('sym', 'B'), ('seq', (('sym', 'r'), ('op', ','), ('sym', 'i')))))))),
        ('MATH', ('seq', (('sub', ('font', 'bf', ('sym', 'A')), ('sym', 'F')), ('group', '(', ('sym', 'B')), ('op', '='), ('sub', ('sym', 'sum'), ('sym', 'e')), ('subsup', ('sym', 'p'), ('sym', 'e'), ('sym', 'D')), ('sub', ('sym', 'A'), ('sym', 'e'))))),
        ('MATH', ('seq', (('sub', ('font', 'cal', ('sym', 'C')), ('sym', 'f')), ('group', '[', ('seq', (('sym', 'p'), ('op', ':'), ('sym', 'q'))))))),
        ('MATH', ('seq', (('sub', ('sym', 'B'), ('seq', (('sym', 'r'), ('op', ','), ('sym', 's')))), ('op', '='), ('group', '(', ('seq', (('sub', ('sym', 'partial'), ('sym', 'T')), ('sub', ('sym', 'S'), ('sym', 's')), ('op', ','), ('sub', ('sym', 'omega'), ('seq', (('sym', 'r'), ('op', ','), ('sym', 's')))))))))),
        ('MATH', ('seq', (('sub', ('sym', 'B'), ('sym', 'r')), ('op', '='), ('group', '(', ('seq', (('sub', ('sym', 'partial'), ('sym', 'T')), ('sub', ('sym', 'F'), ('font', 'cal', ('sym', 'K'))), ('op', ','), ('sub', ('sym', 'omega'), ('sym', 'r')))))))),
        ('MATH', ('seq', (('sub', ('sym', 'Delta'), ('text', 'close')), ('group', '(', ('seq', (('font', 'cal', ('sym', 'K')), ('op', ','), ('sub', ('sym', 'S'), ('sym', 's')), ('op', ';'), ('sub', ('sym', 'B'), ('sym', 'r'))))), ('op', '='), ('subsup', ('sym', 'P'), ('font', 'cal', ('sym', 'K')), ('sym', 'AOD:SADARop')), ('group', '(', ('sub', ('sym', 'B'), ('seq', (('sym', 'r'), ('op', ','), ('sym', 's'))))), ('op', '-'), ('sup', ('sym', 'C'), ('text', 'close')), ('group', '(', ('seq', (('font', 'cal', ('sym', 'K')), ('op', ','), ('sub', ('sym', 'S'), ('sym', 's')), ('op', ';'), ('sub', ('sym', 'B'), ('sym', 'r'))))), ('op', '>'), ('num', '0')))),
        ('MATH', ('seq', (('sub', ('sym', 'Delta'), ('text', 'close')), ('op', '<='), ('num', '0')))),
        ('MATH', ('seq', (('sub', ('sym', 'Delta'), ('text', 'close')), ('op', '>'), ('num', '0')))),
        ('MATH', ('seq', (('sub', ('sym', 'E'), ('num', '2')), ('op', ','), ('subsup', ('sym', 'E'), ('num', '2'), ('num', '0'))))),
        ('MATH', ('seq', (('sub', ('sym', 'E'), ('num', '4')), ('op', '='), ('text', 'tetron')))),
        ('MATH', ('seq', (('sub', ('sym', 'N'), ('text', 'em')), ('op', '='), ('num', '1')))),
        ('MATH', ('seq', (('sub', ('sym', 'N'), ('text', 'em')), ('op', '='), ('num', '2')))),
        ('MATH', ('seq', (('sub', ('sym', 'R'), ('num', '0')), ('sym', 'subset'), ('sym', 'dots'), ('sym', 'subset'), ('sub', ('sym', 'R'), ('sym', 'm'))))),
        ('MATH', ('seq', (('sub', ('sym', 'S'), ('num', '1')), ('sym', 'subset'), ('sym', 'dots'), ('sym', 'subset'), ('sub', ('sym', 'S'), ('sym', 'n'))))),
        ('MATH', ('seq', (('sub', ('sym', 'S'), ('sym', 'n')), ('op', '<->'), ('sub', ('sym', 'S'), ('sym', 'm'))))),
        ('MATH', ('seq', (('sub', ('sym', 'S'), ('text', 'int')), ('group', '(', ('seq', (('sym', 'R'), ('op', ';'), ('sym', 'B')))), ('op', '='), ('num', '0')))),
        ('MATH', ('seq', (('sub', ('sym', 'X'), ('text', 'shed')), ('op', '='), ('num', '0')))),
        ('MATH', ('seq', (('sub', ('sym', 'X'), ('text', 'shed')), ('op', '='), ('num', '3')))),
        ('MATH', ('seq', (('sub', ('sym', 'X'), ('text', 'shed')), ('op', '>'), ('num', '0')))),
        ('MATH', ('seq', (('sub', ('sym', 'X'), ('text', 'shedding')), ('op', '='), ('num', '0')))),
        ('MATH', ('seq', (('sub', ('sym', 'X'), ('text', 'shedding')), ('op', '>'), ('num', '0')))),
        ('MATH', ('seq', (('sub', ('sym', 'Z'), ('sym', 'f')), ('op', '='), ('group', '(', ('seq', (('sub', ('font', 'frak', ('sym', 'c')), ('sym', 'f')), ('op', ','), ('subsup', ('sym', 'I'), ('sym', 'f'), ('sym', 'c')), ('op', ','), ('subsup', ('sym', 'B'), ('sym', 'f'), ('sym', 'e'))))), ('op', '->'), ('sub', ('sym', 'Z'), ('seq', (('sym', 'f'), ('op', '+'), ('num', '1')))), ('op', '='), ('group', '(', ('seq', (('sub', ('font', 'frak', ('sym', 'c')), ('seq', (('sym', 'f'), ('op', '+'), ('num', '1')))), ('op', ','), ('subsup', ('sym', 'I'), ('seq', (('sym', 'f'), ('op', '+'), ('num', '1'))), ('sym', 'c')), ('op', ','), ('subsup', ('sym', 'B'), ('seq', (('sym', 'f'), ('op', '+'), ('num', '1'))), ('sym', 'e')))))))),
        ('MATH', ('seq', (('sub', ('text', 'C'), ('num', '10')), ('op', '='), ('text', 'decon')))),
        ('MATH', ('seq', (('sub', ('text', 'C'), ('num', '6')), ('op', ','), ('sub', ('text', 'C'), ('num', '8')), ('op', ','), ('sub', ('text', 'C'), ('num', '10')), ('op', ','), ('sym', 'dots')))),
        ('MATH', ('seq', (('sub', ('text', 'C'), ('num', '6')), ('op', '='), ('text', 'hexon')))),
        ('MATH', ('seq', (('sub', ('text', 'C'), ('num', '8')), ('op', '='), ('text', 'octon')))),
        ('MATH', ('seq', (('sub', ('text', 'C'), ('seq', (('num', '2'), ('sym', 'm')))), ('op', '='), ('text', 'support enclosure of order'), ('num', '2'), ('sym', 'm'), ('op', ','), ('sym', 'm'), ('op', '>='), ('num', '3'), ('op', ',')))),
        ('MATH', ('seq', (('subsup', ('accent', 'hat', ('sym', 'P')), ('sub', ('sym', 'S'), ('sym', 'n')), ('sym', 'D')), ('op', '='), ('op', '-'), ('num', '1'), ('op', '/'), ('sup', ('sym', 'n'), ('num', '2'))))),
        ('MATH', ('seq', (('subsup', ('sym', 'P'), ('sub', ('sym', 'S'), ('sym', 'n')), ('sym', 'D')), ('group', '(', ('font', 'cal', ('sym', 'K')))))),
        ('MATH', ('seq', (('subsup', ('sym', 'P'), ('sub', ('sym', 'S'), ('sym', 'n')), ('sym', 'D')), ('group', '(', ('font', 'cal', ('sym', 'K'))), ('op', ':='), ('op', '-'), ('frac', ('seq', (('subsup', ('font', 'cal', ('sym', 'B')), ('text', 'chiral'), ('op', '+')), ('group', '(', ('font', 'cal', ('sym', 'K'))))), ('sup', ('sym', 'n'), ('num', '2'))), ('op', ','), ('frac', ('sub', ('sym', 'r'), ('sym', 'n')), ('sub', ('sym', 'r'), ('num', '1'))), ('op', '='), ('sup', ('sym', 'n'), ('num', '2')), ('op', ','), ('sup', ('group', '(', ('frac', ('sub', ('sym', 'r'), ('text', 'out')), ('sub', ('sym', 'r'), ('text', 'in')))), ('num', '3')), ('op', '='), ('sup', ('group', '(', ('subsup', ('text', 'biz'), ('seq', (('text', 'in'), ('op', '|'), ('text', 'out'))), ('seq', (('sym', 'T'), ('sym', 'F'))))), ('num', '2')), ('op', '='), ('sup', ('group', '(', ('frac', ('sym', 'p'), ('sym', 'q'))), ('num', '2')), ('op', '.')))),
        ('MATH', ('seq', (('subsup', ('sym', 'P'), ('sub', ('sym', 'S'), ('sym', 'n')), ('sym', 'D')), ('op', '='), ('op', '-'), ('sup', ('font', 'cal', ('sym', 'B')), ('op', '+')), ('op', '/'), ('sup', ('sym', 'n'), ('num', '2'))))),
        ('MATH', ('seq', (('subsup', ('sym', 'P'), ('text', 'in'), ('sym', 'D')), ('op', '+'), ('sub', ('sym', 'Delta'), ('text', 'state')), ('op', '='), ('sub', ('sym', 'N'), ('text', 'em')), ('sub', ('sym', 'Delta'), ('text', 'beat'))))),
        ('MATH', ('seq', (('subsup', ('sym', 'P'), ('text', 'in'), ('sym', 'D')), ('op', '='), ('num', '0')))),
        ('MATH', ('seq', (('subsup', ('sym', 'P'), ('text', 'in'), ('sym', 'D')), ('op', '='), ('sym', 'Delta'), ('sup', ('sym', 'P'), ('sym', 'D'))))),
        ('MATH', ('seq', (('subsup', ('sym', 'P'), ('text', 'pre'), ('sym', 'D')), ('op', '='), ('subsup', ('sym', 'P'), ('text', 'post'), ('sym', 'D')), ('op', '+'), ('sup', ('sym', 'P'), ('sym', 'D')), ('group', '(', ('sup', ('font', 'cal', ('sym', 'P')), ('sym', 'pm'))), ('op', '+'), ('sup', ('sym', 'P'), ('sym', 'D')), ('group', '(', ('sup', ('font', 'cal', ('sym', 'P')), ('num', '0')))))),
        ('MATH', ('seq', (('subsup', ('sym', 'T'), ('sym', 'k'), ('sym', 'times')), ('op', '-'), ('subsup', ('sym', 'T'), ('sym', 'k'), ('num', '0')), ('op', '='), ('sym', 'sum'), ('subsup', ('sym', 'C'), ('seq', (('sym', 'i'), ('sym', 'j'), ('op', ','), ('sym', 'k'))), ('sym', 'times')), ('group', '(', ('sym', 'B'))))),
        ('MATH', ('seq', (('subsup', ('text', 'biz'), ('seq', (('text', 'in'), ('op', '|'), ('text', 'out'))), ('seq', (('sym', 'T'), ('sym', 'F')))), ('op', '='), ('sym', 'Delta'), ('sub', ('text', 'bip'), ('text', 'in')), ('op', '/'), ('sym', 'Delta'), ('sub', ('text', 'bip'), ('text', 'out')), ('op', '='), ('sym', 'p'), ('op', '/'), ('sym', 'q')))),
        ('MATH', ('seq', (('subsup', ('text', 'biz'), ('seq', (('text', 'in'), ('op', '|'), ('text', 'out'))), ('seq', (('sym', 'T'), ('sym', 'F')))), ('op', '='), ('sym', 'p'), ('op', '/'), ('sym', 'q')))),
        ('MATH', ('seq', (('sup', ('sym', 'C'), ('text', 'close')), ('group', '(', ('seq', (('font', 'cal', ('sym', 'K')), ('op', ','), ('sub', ('sym', 'S'), ('sym', 's')), ('op', ';'), ('sub', ('sym', 'B'), ('sym', 'r')))))))),
        ('MATH', ('seq', (('sup', ('sym', 'P'), ('seq', (('sym', 'D'), ('op', ','), ('text', 'stand')))), ('op', '>'), ('num', '0')))),
        ('MATH', ('seq', (('sup', ('sym', 'P'), ('seq', (('sym', 'D'), ('op', ','), ('text', 'stand')))), ('op', '>='), ('num', '0')))),
        ('MATH', ('seq', (('sup', ('sym', 'P'), ('sym', 'D')), ('group', '(', ('sub', ('font', 'cal', ('sym', 'P')), ('text', 'shed'))), ('op', '='), ('sup', ('sym', 'P'), ('sym', 'D')), ('group', '(', ('subsup', ('font', 'cal', ('sym', 'P')), ('text', 'duad'), ('sym', 'pm'))), ('op', '+'), ('sup', ('sym', 'P'), ('sym', 'D')), ('group', '(', ('subsup', ('font', 'cal', ('sym', 'P')), ('text', 'duon'), ('num', '0'))), ('op', '='), ('sub', ('sym', 'X'), ('text', 'shedding')), ('group', '(', ('seq', (('font', 'cal', ('sym', 'K')), ('op', ','), ('sub', ('sym', 'S'), ('sym', 's')), ('op', ';'), ('sub', ('sym', 'B'), ('sym', 'r'))))), ('op', ','), ('subsup', ('sym', 'P'), ('text', 'pre'), ('sym', 'D')), ('op', '='), ('subsup', ('sym', 'P'), ('text', 'post'), ('sym', 'D')), ('op', '+'), ('sup', ('sym', 'P'), ('sym', 'D')), ('group', '(', ('sub', ('font', 'cal', ('sym', 'P')), ('text', 'shed'))), ('op', '.')))),
        ('MATH', ('seq', (('sym', 'Delta'), ('sup', ('sym', 'P'), ('sym', 'D')), ('op', ':='), ('sym', 'Delta'), ('sup', ('sym', 'P'), ('sym', 'D')), ('group', '(', ('seq', (('sym', 'm'), ('op', '->'), ('sym', 'n'))))))),
        ('MATH', ('seq', (('sym', 'L'), ('op', '='), ('num', '2'), ('sym', 'm')))),
        ('MATH', ('seq', (('sym', 'L'), ('op', '='), ('num', '2'), ('sym', 'm'), ('op', '+'), ('num', '1')))),
        ('MATH', ('seq', (('sym', 'M'), ('op', '='), ('num', '1')))),
        ('MATH', ('seq', (('sym', 'M'), ('op', '>='), ('num', '1')))),
        ('MATH', ('seq', (('sym', 'M'), ('op', '>='), ('num', '2')))),
        ('MATH', ('seq', (('sym', 'R'), ('sub', ('sym', 'D'), ('text', 'car')), ('op', '>='), ('sym', 'L')))),
        ('MATH', ('seq', (('sym', 'R'), ('sym', 'D'), ('group', '(', ('seq', (('num', '3'), ('op', ':'), ('num', '4'))))))),
        ('MATH', ('seq', (('sym', 'R'), ('sym', 'D'), ('group', '(', ('seq', (('sub', ('font', 'cal', ('sym', 'C')), ('sym', 'f')), ('group', '[', ('seq', (('sym', 'p'), ('op', ':'), ('sym', 'q')))))))))),
        ('MATH', ('seq', (('sym', 'S'), ('op', '='), ('sub', ('sym', 'sum'), ('sym', 'g')), ('sym', 'eta'), ('group', '(', ('sym', 'g')), ('op', '='), ('sym', 'eta'), ('group', '(', ('sym', 'a')), ('sym', 'S'), ('op', '='), ('num', '0')))),
        ('MATH', ('seq', (('sym', 'a'), ('op', ':'), ('sym', 'b'), ('op', ':'), ('sym', 'c'), ('text', '::'), ('sym', 'L')))),
        ('MATH', ('seq', (('sym', 'chi'), ('op', '='), ('num', '0')))),
        ('MATH', ('seq', (('sym', 'chi'), ('op', '='), ('op', '+'), ('num', '1')))),
        ('MATH', ('seq', (('sym', 'chi'), ('op', '='), ('op', '-'), ('num', '1')))),
        ('MATH', ('seq', (('sym', 'i'), ('op', '!='), ('sym', 'j')))),
        ('MATH', ('seq', (('sym', 'm'), ('op', ':'), ('sym', 'm'), ('op', ':'), ('num', '0'), ('op', ':'), ('op', ':'), ('num', '2'), ('sym', 'm')))),
        ('MATH', ('seq', (('sym', 'm'), ('op', '>='), ('num', '3')))),
        ('MATH', ('seq', (('sym', 'n'), ('op', '>'), ('num', '5')))),
        ('MATH', ('seq', (('sym', 'p'), ('op', '>'), ('sym', 'q'), ('op', '>='), ('num', '1')))),
        ('MATH', ('seq', (('sym', 'r'), ('op', '='), ('num', '0')))),
        ('MATH', ('seq', (('sym', 'r'), ('op', '='), ('num', '0'), ('op', '.'), ('op', '.'), ('num', '3')))),
        ('MATH', ('seq', (('sym', 'r'), ('op', '='), ('num', '1')))),
        ('MATH', ('seq', (('sym', 'r'), ('op', '='), ('num', '2')))),
        ('MATH', ('seq', (('sym', 'r'), ('op', '='), ('num', '3')))),
        ('MATH', ('seq', (('sym', 'r'), ('op', '>='), ('num', '0')))),
        ('MATH', ('seq', (('sym', 'r'), ('op', '>='), ('num', '1')))),
        ('MATH', ('seq', (('sym', 'r'), ('sym', 'in'), ('sub', ('font', 'bb', ('sym', 'Z')), ('seq', (('op', '>='), ('num', '0'))))))),
        ('MATH', ('seq', (('sym', 's'), ('op', '='), ('sym', 'Z'), ('op', '-'), ('sub', ('sym', 'Gamma'), ('seq', (('sym', 'm'), ('op', '-'), ('num', '1'))))))),
        ('MATH', ('seq', (('sym', 't'), ('op', '>'), ('sym', 'k')))),
        ('MATH', ('seq', (('text', 'ChiralParity'), ('group', '(', ('seq', (('sub', ('sym', 'n'), ('num', '33')), ('op', ','), ('sub', ('sym', 'n'), ('num', '34')), ('op', ','), ('sub', ('sym', 'n'), ('num', '12'))))), ('op', '='), ('group', '(', ('seq', (('sub', ('sym', 'n'), ('num', '33')), ('sym', 'mod'), ('num', '2'), ('op', ','), ('sub', ('sym', 'n'), ('num', '34')), ('sym', 'mod'), ('num', '2'), ('op', ','), ('sub', ('sym', 'n'), ('num', '12')), ('sym', 'mod'), ('num', '2')))), ('op', ','), ('subsup', ('sym', 'P'), ('font', 'cal', ('sym', 'K')), ('seq', (('sym', 'D'), ('op', ','), ('text', 'stand')))), ('op', '='), ('sub', ('sym', 'sum'), ('seq', (('sym', 'u'), ('sym', 'in'), ('font', 'cal', ('sym', 'K'))))), ('subsup', ('sym', 'p'), ('sym', 'u'), ('sym', 'D')), ('group', '(', ('sub', ('sym', 'B'), ('sym', 'r'))), ('op', '>='), ('num', '0'), ('op', '.')))),
        ('MATH', ('sub', ('font', 'bf', ('sym', 'A')), ('font', 'cal', ('sym', 'K')))),
        ('MATH', ('sub', ('font', 'cal', ('sym', 'K')), ('num', '0'))),
        ('MATH', ('sub', ('num', '0'), ('sym', 'H'))),
        ('MATH', ('sub', ('sym', 'AOD:ADAR'), ('seq', (('num', '1'), ('op', '<-'), ('num', '1'))))),
        ('MATH', ('sub', ('sym', 'AOD:ADAR'), ('seq', (('sym', 'i'), ('op', '<-'), ('sym', 'i'))))),
        ('MATH', ('sub', ('sym', 'S'), ('sym', 'm'))),
        ('MATH', ('sub', ('sym', 'S'), ('sym', 'n'))),
        ('MATH', ('sub', ('sym', 'S'), ('sym', 's'))),
        ('MATH', ('subsup', ('font', 'cal', ('sym', 'P')), ('sub', ('sym', 'B'), ('sym', 'r')), ('num', '0'))),
        ('MATH', ('subsup', ('font', 'cal', ('sym', 'P')), ('sub', ('sym', 'B'), ('sym', 'r')), ('sym', 'pm'))),
        ('MATH', ('subsup', ('font', 'cal', ('sym', 'P')), ('text', 'duad'), ('sym', 'pm'))),
        ('MATH', ('subsup', ('font', 'cal', ('sym', 'P')), ('text', 'duon'), ('num', '0'))),
        ('MATH', ('subsup', ('font', 'cal', ('sym', 'P')), ('text', 'in'), ('num', '0'))),
        ('MATH', ('subsup', ('font', 'cal', ('sym', 'P')), ('text', 'in'), ('sym', 'pm'))),
        ('MATH', ('subsup', ('sym', 'P'), ('text', 'in'), ('sym', 'D'))),
        ('MATH', ('subsup', ('sym', 'S'), ('sym', 'k'), ('seq', (('op', '+'), ('op', ','), ('op', '-'), ('sym', 'e'))))),
        ('MATH', ('subsup', ('text', 'biz'), ('seq', (('text', 'in'), ('op', '|'), ('text', 'out'))), ('seq', (('sym', 'T'), ('sym', 'F'))))),
        ('MATH', ('sup', ('font', 'bf', ('sym', 'J')), ('text', 'prop'))),
        ('MATH', ('sup', ('text', 'Fold'), ('sym', 'up'))),
        ('MATH', ('sup', ('text', 'biz'), ('seq', (('sym', 'T'), ('sym', 'F'))))),
        ('MATH', ('sym', 'O')),
        ('MATH', ('seq', (('group', '(', ('seq', (('sub', ('sym', 'S'), ('sym', 'm')), ('op', ','), ('sub', ('font', 'cal', ('sym', 'P')), ('text', 'in'))))), ('op', '->'), ('cases', ((('seq', (('group', '(', ('seq', (('sub', ('sym', 'S'), ('sym', 'm')), ('op', ','), ('subsup', ('font', 'cal', ('sym', 'P')), ('text', 'ref'), ('sym', 'pm'))))), ('op', ','), ('sub', ('sym', 'AOD:SADARop'), ('sym', 'B')), ('group', '(', ('sub', ('sym', 'C'), ('accent', 'bar', ('sym', 'e')))), ('op', '='), ('op', '-'), ('sub', ('sym', 'AOD:SADARop'), ('sym', 'B')), ('group', '(', ('sub', ('sym', 'C'), ('sym', 'e'))), ('op', ','))), ('seq', (('sub', ('sym', 'sigma'), ('text', 'seat')), ('op', '='), ('subsup', ('sym', 'E'), ('num', '2'), ('sym', 'pm')), ('text', 'and'), ('group', '(', ('seq', (('subsup', ('sym', 'P'), ('text', 'in'), ('sym', 'D')), ('op', '!='), ('sym', 'Delta'), ('sup', ('sym', 'P'), ('sym', 'D')), ('text', 'or adm'), ('group', '(', ('sub', ('sym', 'S'), ('sym', 'n'))), ('op', '='), ('num', '0')))), ('op', ',')))), (('seq', (('group', '(', ('seq', (('sub', ('sym', 'S'), ('sym', 'n')), ('op', ','), ('sym', 'emptyset')))), ('op', ','), ('sup', ('sym', 'P'), ('sym', 'D')), ('group', '(', ('sub', ('sym', 'S'), ('sym', 'm'))), ('op', '+'), ('subsup', ('sym', 'P'), ('text', 'in'), ('sym', 'D')), ('op', '='), ('sup', ('sym', 'P'), ('sym', 'D')), ('group', '(', ('sub', ('sym', 'S'), ('sym', 'n'))), ('op', ','))), ('seq', (('sub', ('sym', 'sigma'), ('text', 'seat')), ('op', '='), ('subsup', ('sym', 'E'), ('num', '2'), ('sym', 'pm')), ('op', ','), ('subsup', ('sym', 'P'), ('text', 'in'), ('sym', 'D')), ('op', '='), ('sym', 'Delta'), ('sup', ('sym', 'P'), ('sym', 'D')), ('op', ','), ('text', 'adm'), ('group', '(', ('sub', ('sym', 'S'), ('sym', 'n'))), ('op', '='), ('num', '1'), ('op', ',')))), (('seq', (('group', '(', ('seq', (('sub', ('sym', 'S'), ('sup', ('sym', 'm'), ('sym', "'"))), ('op', ','), ('sub', ('sym', 'N'), ('text', 'em')), ('subsup', ('font', 'cal', ('sym', 'P')), ('text', 'out'), ('sym', 'pm'))))), ('op', ','), ('subsup', ('sym', 'P'), ('text', 'in'), ('sym', 'D')), ('op', '-'), ('sym', 'Delta'), ('sup', ('sym', 'P'), ('sym', 'D')), ('group', '(', ('seq', (('sym', 'm'), ('op', '->'), ('sup', ('sym', 'm'), ('sym', "'"))))), ('op', '='), ('sub', ('sym', 'N'), ('text', 'em')), ('subsup', ('sym', 'P'), ('text', 'out'), ('sym', 'D')), ('op', ','))), ('seq', (('sup', ('sym', 'm'), ('sym', "'")), ('op', '<'), ('sym', 'm'), ('op', ','), ('sub', ('sym', 'N'), ('text', 'em')), ('sym', 'in'), ('op', '{'), ('num', '1')))), (('seq', (('num', '2'), ('op', '}'), ('op', ','))),), (('seq', (('group', '(', ('seq', (('sub', ('sym', 'S'), ('sym', 'm')), ('op', ','), ('subsup', ('font', 'cal', ('sym', 'P')), ('text', 'pass'), ('num', '0'))))), ('op', ','), ('sup', ('sym', 'P'), ('sym', 'D')), ('group', '(', ('subsup', ('font', 'cal', ('sym', 'P')), ('text', 'pass'), ('num', '0'))), ('op', '='), ('subsup', ('sym', 'P'), ('text', 'in'), ('sym', 'D')), ('op', ','))), ('seq', (('sub', ('sym', 'sigma'), ('text', 'seat')), ('op', '='), ('subsup', ('sym', 'E'), ('num', '2'), ('num', '0')), ('text', '(unseated pass)'), ('op', '.'))))))))),
        ('MATH', ('seq', (('sub', ('font', 'bf', ('sym', 'S')), ('text', 'shell')), ('op', '='), ('num', '0')))),
        ('MATH', ('seq', (('sub', ('sym', 'R'), ('sym', 'c')), ('op', '='), ('sym', 'R'), ('sub', ('sym', 'D'), ('text', 'core')), ('group', '(', ('sub', ('font', 'cal', ('sym', 'K')), ('num', '0')))))),
        ('MATH', ('seq', (('sub', ('sym', 'R'), ('sym', 'c')), ('op', '>'), ('sub', ('sym', 'R'), ('sym', 's')), ('op', '>'), ('num', '0')))),
        ('MATH', ('seq', (('sub', ('sym', 'R'), ('sym', 's')), ('op', '='), ('sym', 'R'), ('sub', ('sym', 'D'), ('text', 'shell')), ('group', '(', ('sub', ('sym', 'S'), ('sym', 's')))))),
        ('MATH', ('seq', (('sub', ('sym', 'chi'), ('text', 'chiral')), ('group', '(', ('font', 'cal', ('sym', 'K'))), ('sym', 'in'), ('group', '{', ('seq', (('op', '-'), ('num', '1'), ('op', ','), ('num', '0'), ('op', ','), ('op', '+'), ('num', '1'))))))),
        ('MATH', ('seq', (('sub', ('sym', 'chi'), ('text', 'chiral')), ('op', '='), ('op', '+'), ('num', '1')))),
        ('MATH', ('seq', (('subsup', ('sym', 'P'), ('sub', ('sym', 'S'), ('sym', 'n')), ('sym', 'D')), ('op', '+'), ('sym', 'Delta'), ('sup', ('sym', 'P'), ('sym', 'D')), ('group', '(', ('seq', (('sym', 'n'), ('op', '->'), ('sym', 'm'), ('op', ';'), ('font', 'cal', ('sym', 'K'))))), ('op', '-'), ('subsup', ('sym', 'P'), ('sub', ('sym', 'S'), ('sym', 'm')), ('sym', 'D')), ('op', '='), ('num', '0')))),
        ('MATH', ('seq', (('sym', 'Delta'), ('sup', ('sym', 'P'), ('sym', 'D')), ('group', '(', ('seq', (('sym', 'n'), ('op', '->'), ('sym', 'm'), ('op', ';'), ('font', 'cal', ('sym', 'K'))))), ('op', '='), ('subsup', ('font', 'cal', ('sym', 'B')), ('text', 'chiral'), ('op', '+')), ('group', '(', ('font', 'cal', ('sym', 'K'))), ('group', '(', ('seq', (('num', '1'), ('op', '/'), ('sup', ('sym', 'n'), ('num', '2')), ('op', '-'), ('num', '1'), ('op', '/'), ('sup', ('sym', 'm'), ('num', '2'))))), ('op', '.')))),
        ('MATH', ('seq', (('sym', 'R'), ('sub', ('sym', 'D'), ('text', 'core')), ('group', '(', ('sub', ('font', 'cal', ('sym', 'K')), ('num', '0'))), ('op', '!='), ('sym', 'R'), ('sub', ('sym', 'D'), ('text', 'shell')), ('group', '(', ('sub', ('sym', 'S'), ('sym', 's'))), ('op', ','), ('subsup', ('font', 'cal', ('sym', 'B')), ('text', 'chiral'), ('sym', 'mp')), ('group', '(', ('font', 'cal', ('sym', 'K'))), ('op', '='), ('frac', ('sub', ('sym', 'R'), ('sym', 'c')), ('seq', (('sub', ('sym', 'R'), ('sym', 'c')), ('sym', 'mp'), ('sub', ('sym', 'R'), ('sym', 's'))))), ('op', ','), ('sub', ('sym', 'Delta'), ('text', 'beat')), ('group', '(', ('font', 'cal', ('sym', 'K'))), ('op', '='), ('sub', ('sym', 'chi'), ('text', 'chiral')), ('group', '(', ('font', 'cal', ('sym', 'K'))), ('group', '(', ('seq', (('subsup', ('font', 'cal', ('sym', 'B')), ('text', 'chiral'), ('op', '-')), ('group', '(', ('font', 'cal', ('sym', 'K'))), ('op', '-'), ('subsup', ('font', 'cal', ('sym', 'B')), ('text', 'chiral'), ('op', '+')), ('group', '(', ('font', 'cal', ('sym', 'K')))))), ('op', '.')))),
        ('MATH', ('seq', (('sym', 'n'), ('op', ','), ('sym', 'm'), ('op', '>='), ('num', '1')))),
        ('MATH', ('sub', ('font', 'bf', ('sym', 'S')), ('text', 'shell'))),
    }),
    'typst/sections/06_wave_state_relational_time.typ': frozenset({
        ('MATH', ('group', '(', ('seq', (('subsup', ('accent', 'tilde', ('sym', 'S')), ('seq', (('sym', 'B'), ('op', ','), ('sym', 'i'), ('op', ','), ('op', '<='), ('sym', 'k'))), ('sym', 'W')), ('op', ','), ('subsup', ('accent', 'tilde', ('sym', 'S')), ('seq', (('sym', 'I'), ('op', ','), ('sym', 'B'), ('op', ','), ('op', '<='), ('sym', 'k'))), ('sym', 'times')))))),
        ('MATH', ('group', '(', ('seq', (('subsup', ('sym', 'S'), ('seq', (('sym', 'B'), ('op', ','), ('sym', 'i'), ('op', ','), ('op', '<='), ('sym', 'k'))), ('sym', 'W')), ('op', ','), ('subsup', ('sym', 'S'), ('seq', (('sym', 'I'), ('op', ','), ('sym', 'B'), ('op', ','), ('op', '<='), ('sym', 'k'))), ('sym', 'times')))))),
        ('MATH', ('group', '(', ('seq', (('subsup', ('sym', 'S'), ('seq', (('sym', 'B'), ('op', ','), ('sym', 'i'), ('op', ','), ('sym', 'k'))), ('sym', 'W')), ('op', ','), ('subsup', ('sym', 'S'), ('seq', (('sym', 'I'), ('op', ','), ('sym', 'B'), ('op', ','), ('sym', 'k'))), ('sym', 'times')))))),
        ('MATH', ('seq', (('op', '<='), ('sym', 'k'), ('op', '-'), ('num', '1')))),
        ('MATH', ('seq', (('sub', ('font', 'cal', ('sym', 'P')), ('sub', ('sym', 'B'), ('sym', 'r'))), ('op', '='), ('group', '(', ('seq', (('sub', ('text', 'id'), ('font', 'cal', ('sym', 'P'))), ('op', ','), ('sym', 'r'), ('op', ','), ('sub', ('sym', 'W'), ('text', 'parent')), ('op', ','), ('sub', ('sym', 'B'), ('sym', 'r')), ('op', ','), ('sub', ('group', '{', ('sub', ('sym', 'w'), ('sym', 'a'))), ('seq', (('sym', 'a'), ('sym', 'in'), ('sub', ('sym', 'I'), ('font', 'cal', ('sym', 'P')))))), ('op', ','), ('sub', ('sym', 'sigma'), ('text', 'seat')), ('op', ','), ('sub', ('sym', 'chi'), ('sym', 'mu')), ('op', ','), ('sub', ('font', 'cal', ('sym', 'W')), ('font', 'cal', ('sym', 'P')))))), ('op', '.')))),
        ('MATH', ('seq', (('sub', ('font', 'cal', ('sym', 'T')), ('seq', (('sub', ('sym', 'B'), ('sym', 'r')), ('op', '->'), ('sub', ('sym', 'B'), ('sup', ('sym', 'r'), ('sym', "'")))))), ('op', ':'), ('sub', ('font', 'cal', ('sym', 'P')), ('sub', ('sym', 'B'), ('sym', 'r'))), ('op', '|->'), ('sub', ('font', 'cal', ('sym', 'P')), ('sub', ('sym', 'B'), ('sup', ('sym', 'r'), ('sym', "'"))))))),
        ('MATH', ('seq', (('sub', ('sym', 'B'), ('sym', 'r')), ('op', '='), ('group', '(', ('seq', (('sub', ('sym', 'partial'), ('sym', 'T')), ('sub', ('sym', 'R'), ('sym', 'r')), ('op', ','), ('sub', ('sym', 'omega'), ('sym', 'r')))))))),
        ('MATH', ('seq', (('sub', ('sym', 'K'), ('seq', (('sym', 'k'), ('op', '+'), ('num', '1')))), ('op', ':='), ('group', '(', ('seq', (('subsup', ('sym', 'S'), ('seq', (('sym', 'B'), ('op', ','), ('sym', 'i'), ('op', ','), ('sym', 'k'), ('op', '+'), ('num', '1'))), ('sym', 'W')), ('op', ','), ('subsup', ('sym', 'S'), ('seq', (('sym', 'I'), ('op', ','), ('sym', 'B'), ('op', ','), ('sym', 'k'), ('op', '+'), ('num', '1'))), ('sym', 'times')))))))),
        ('MATH', ('seq', (('sub', ('sym', 'K'), ('sym', 'k')), ('op', ':='), ('group', '(', ('seq', (('subsup', ('sym', 'S'), ('seq', (('sym', 'B'), ('op', ','), ('sym', 'i'), ('op', ','), ('sym', 'k'))), ('sym', 'W')), ('op', ','), ('subsup', ('sym', 'S'), ('seq', (('sym', 'I'), ('op', ','), ('sym', 'B'), ('op', ','), ('sym', 'k'))), ('sym', 'times')))))))),
        ('MATH', ('seq', (('sub', ('sym', 'K'), ('sym', 'k')), ('op', ':='), ('group', '(', ('seq', (('subsup', ('sym', 'S'), ('seq', (('sym', 'B'), ('op', ','), ('sym', 'i'), ('op', ','), ('sym', 'k'))), ('sym', 'W')), ('op', ','), ('subsup', ('sym', 'S'), ('seq', (('sym', 'I'), ('op', ','), ('sym', 'B'), ('op', ','), ('sym', 'k'))), ('sym', 'times'))))), ('op', ','), ('sub', ('sym', 'X'), ('sym', 'k')), ('op', '='), ('sub', ('sym', 'E'), ('sym', 'B')), ('group', '(', ('sub', ('sym', 'K'), ('sym', 'k'))), ('op', ','), ('subsup', ('sym', 'S'), ('seq', (('sym', 'B'), ('op', ','), ('sym', 'i'), ('op', ','), ('sym', 'k'), ('op', '+'), ('num', '1'))), ('sym', 'W')), ('op', '='), ('sub', ('font', 'cal', ('sym', 'U')), ('sym', 'B')), ('group', '(', ('seq', (('subsup', ('sym', 'S'), ('seq', (('sym', 'B'), ('op', ','), ('sym', 'i'), ('op', ','), ('op', '<='), ('sym', 'k'))), ('sym', 'W')), ('op', ','), ('subsup', ('sym', 'S'), ('seq', (('sym', 'I'), ('op', ','), ('sym', 'B'), ('op', ','), ('op', '<='), ('sym', 'k'))), ('sym', 'times')), ('op', ','), ('group', '(', ('seq', (('sub', ('sym', 'Y'), ('sym', 'k')), ('op', ','), ('sub', ('sym', 'beta'), ('sym', 'k')), ('op', ','), ('sub', ('sym', 'Delta'), ('seq', (('text', 'lead/lag'), ('op', ','), ('op', '<='), ('sym', 'k')))))))))), ('op', ','), ('sub', ('sym', 'K'), ('seq', (('sym', 'k'), ('op', '+'), ('num', '1')))), ('op', ':='), ('group', '(', ('seq', (('subsup', ('sym', 'S'), ('seq', (('sym', 'B'), ('op', ','), ('sym', 'i'), ('op', ','), ('sym', 'k'), ('op', '+'), ('num', '1'))), ('sym', 'W')), ('op', ','), ('subsup', ('sym', 'S'), ('seq', (('sym', 'I'), ('op', ','), ('sym', 'B'), ('op', ','), ('sym', 'k'), ('op', '+'), ('num', '1'))), ('sym', 'times'))))), ('op', ','), ('sub', ('sym', 'X'), ('seq', (('sym', 'k'), ('op', '+'), ('num', '1')))), ('op', '='), ('sub', ('sym', 'E'), ('sym', 'B')), ('group', '(', ('sub', ('sym', 'K'), ('seq', (('sym', 'k'), ('op', '+'), ('num', '1'))))), ('op', '.')))),
        ('MATH', ('seq', (('sub', ('sym', 'Pi'), ('text', 'cut')), ('group', '(', ('subsup', ('sym', 'S'), ('seq', (('sym', 'B'), ('op', ','), ('sym', 'i'), ('op', ','), ('sym', 'k'))), ('sym', 'W')))))),
        ('MATH', ('seq', (('sub', ('sym', 'Pi'), ('text', 'cut')), ('group', '(', ('subsup', ('sym', 'S'), ('seq', (('sym', 'B'), ('op', ','), ('sym', 'i'), ('op', ','), ('sym', 'k'))), ('sym', 'W'))), ('op', '='), ('sub', ('sym', 'Pi'), ('text', 'cut')), ('group', '(', ('subsup', ('accent', 'tilde', ('sym', 'S')), ('seq', (('sym', 'B'), ('op', ','), ('sym', 'i'), ('op', ','), ('sym', 'k'))), ('sym', 'W'))), ('text', 'and'), ('subsup', ('sym', 'S'), ('seq', (('sym', 'B'), ('op', ','), ('sym', 'i'), ('op', ','), ('sym', 'k'), ('op', '+'), ('num', '1'))), ('sym', 'W')), ('op', '!='), ('subsup', ('accent', 'tilde', ('sym', 'S')), ('seq', (('sym', 'B'), ('op', ','), ('sym', 'i'), ('op', ','), ('sym', 'k'), ('op', '+'), ('num', '1'))), ('sym', 'W')), ('text', 'with'), ('group', '(', ('seq', (('subsup', ('sym', 'S'), ('seq', (('sym', 'B'), ('op', ','), ('sym', 'i'), ('op', ','), ('op', '<='), ('sym', 'k'))), ('sym', 'W')), ('op', ','), ('subsup', ('sym', 'S'), ('seq', (('sym', 'I'), ('op', ','), ('sym', 'B'), ('op', ','), ('op', '<='), ('sym', 'k'))), ('sym', 'times'))))), ('op', '!='), ('group', '(', ('seq', (('subsup', ('accent', 'tilde', ('sym', 'S')), ('seq', (('sym', 'B'), ('op', ','), ('sym', 'i'), ('op', ','), ('op', '<='), ('sym', 'k'))), ('sym', 'W')), ('op', ','), ('subsup', ('accent', 'tilde', ('sym', 'S')), ('seq', (('sym', 'I'), ('op', ','), ('sym', 'B'), ('op', ','), ('op', '<='), ('sym', 'k'))), ('sym', 'times'))))), ('op', '.')))),
        ('MATH', ('seq', (('sub', ('sym', 'X'), ('sym', 'k')), ('op', '='), ('sub', ('sym', 'E'), ('sym', 'B')), ('group', '(', ('sub', ('sym', 'K'), ('sym', 'k')))))),
        ('MATH', ('seq', (('sub', ('sym', 'chi'), ('sym', 'mu')), ('sym', 'in'), ('group', '{', ('seq', (('op', '-'), ('num', '1'), ('op', ','), ('op', '+'), ('num', '1'))))))),
        ('MATH', ('seq', (('sub', ('sym', 'k'), ('sym', 's')), ('op', '<='), ('sym', 'k')))),
        ('MATH', ('seq', (('sub', ('sym', 'k'), ('sym', 's')), ('op', '>'), ('sym', 'k')))),
        ('MATH', ('seq', (('sub', ('sym', 'sigma'), ('text', 'seat')), ('op', '='), ('text', 'open_duon')))),
        ('MATH', ('seq', (('sub', ('sym', 'sigma'), ('text', 'seat')), ('op', '='), ('text', 'seated_duad')))),
        ('MATH', ('seq', (('sub', ('sym', 'sigma'), ('text', 'seat')), ('sym', 'in'), ('group', '{', ('seq', (('text', 'open_duon'), ('group', '(', ('subsup', ('sym', 'E'), ('num', '2'), ('num', '0'))), ('op', ','), ('text', 'seated_duad'), ('group', '(', ('subsup', ('sym', 'E'), ('num', '2'), ('sym', 'pm'))))))))),
        ('MATH', ('seq', (('subsup', ('sym', 'S'), ('seq', (('sym', 'B'), ('op', ','), ('sym', 'i'), ('op', ','), ('sym', 'k'), ('op', '+'), ('num', '1'))), ('sym', 'W')), ('op', '='), ('subsup', ('font', 'cal', ('sym', 'U')), ('sym', 'B'), ('text', 'M')), ('group', '(', ('seq', (('sub', ('sym', 'Pi'), ('text', 'cut')), ('group', '(', ('subsup', ('sym', 'S'), ('seq', (('sym', 'B'), ('op', ','), ('sym', 'i'), ('op', ','), ('sym', 'k'))), ('sym', 'W'))), ('op', ','), ('sub', ('text', 'input'), ('sym', 'k'))))), ('op', '.')))),
        ('MATH', ('seq', (('sup', ('font', 'bf', ('sym', 'J')), ('text', 'prop')), ('group', '(', ('sub', ('font', 'cal', ('sym', 'P')), ('sub', ('sym', 'B'), ('sym', 'r')))), ('op', '='), ('sub', ('sym', 'sum'), ('seq', (('sym', 'a'), ('sym', 'in'), ('sub', ('sym', 'I'), ('font', 'cal', ('sym', 'P')))))), ('sub', ('sym', 'phi'), ('sym', 'a')), ('group', '(', ('sub', ('sym', 'B'), ('sym', 'r'))), ('op', ','), ('sup', ('sym', 'P'), ('seq', (('sym', 'D'), ('op', ','), ('text', 'stand')))), ('group', '(', ('sub', ('font', 'cal', ('sym', 'P')), ('sub', ('sym', 'B'), ('sym', 'r')))), ('op', '='), ('sub', ('sym', 'sum'), ('seq', (('sym', 'a'), ('sym', 'in'), ('sub', ('sym', 'I'), ('font', 'cal', ('sym', 'P')))))), ('subsup', ('sym', 'p'), ('sym', 'a'), ('sym', 'D')), ('group', '(', ('sub', ('sym', 'B'), ('sym', 'r'))), ('op', '>='), ('num', '0'), ('op', '.')))),
        ('MATH', ('seq', (('sup', ('font', 'bf', ('sym', 'J')), ('text', 'prop')), ('op', '='), ('num', '0')))),
        ('MATH', ('seq', (('sup', ('sym', 'P'), ('seq', (('sym', 'D'), ('op', ','), ('text', 'stand')))), ('op', '='), ('num', '0')))),
        ('MATH', ('seq', (('sup', ('sym', 'P'), ('seq', (('sym', 'D'), ('op', ','), ('text', 'stand')))), ('op', '='), ('subsup', ('sym', 'p'), ('op', '+'), ('sym', 'D')), ('op', '+'), ('subsup', ('sym', 'p'), ('op', '-'), ('sym', 'D')), ('op', '>'), ('num', '0')))),
        ('MATH', ('seq', (('sup', ('sym', 'r'), ('sym', "'")), ('op', '<'), ('sym', 'r')))),
        ('MATH', ('seq', (('sup', ('sym', 'r'), ('sym', "'")), ('op', '>'), ('sym', 'r')))),
        ('MATH', ('seq', (('sym', 'k'), ('op', '->'), ('sym', 'k'), ('op', '+'), ('num', '1')))),
        ('MATH', ('seq', (('sym', 'k'), ('sym', 'in'), ('font', 'bb', ('sym', 'Z'))))),
        ('MATH', ('seq', (('sym', 'r'), ('op', '->'), ('sup', ('sym', 'r'), ('sym', "'"))))),
        ('MATH', ('seq', (('sym', 'r'), ('sym', 'in'), ('sub', ('font', 'bb', ('sym', 'Z')), ('seq', (('op', '>='), ('num', '0'))))))),
        ('MATH', ('sub', ('font', 'cal', ('sym', 'P')), ('op', '+'))),
        ('MATH', ('sub', ('font', 'cal', ('sym', 'P')), ('op', '-'))),
        ('MATH', ('sub', ('font', 'cal', ('sym', 'P')), ('sub', ('sym', 'B'), ('sym', 'r')))),
        ('MATH', ('sub', ('font', 'cal', ('sym', 'U')), ('sym', 'B'))),
        ('MATH', ('sub', ('num', '0'), ('sym', 'D'))),
        ('MATH', ('sub', ('num', '0'), ('sym', 'H'))),
        ('MATH', ('sub', ('sym', 'Delta'), ('seq', (('text', 'lead/lag'), ('op', ','), ('op', '<='), ('sym', 'k'))))),
        ('MATH', ('sub', ('sym', 'E'), ('sym', 'B'))),
        ('MATH', ('sub', ('sym', 'Gamma'), ('sub', ('sym', 'w'), ('sym', 'a')))),
        ('MATH', ('sub', ('sym', 'X'), ('seq', (('sym', 'k'), ('op', '+'), ('num', '1'))))),
        ('MATH', ('sub', ('sym', 'Y'), ('sym', 'k'))),
        ('MATH', ('sub', ('sym', 'beta'), ('sym', 'k'))),
        ('MATH', ('sub', ('text', 'input'), ('sym', 'k'))),
        ('MATH', ('subsup', ('font', 'cal', ('sym', 'P')), ('sub', ('sym', 'B'), ('sym', 'r')), ('num', '0'))),
        ('MATH', ('subsup', ('font', 'cal', ('sym', 'P')), ('sub', ('sym', 'B'), ('sym', 'r')), ('sym', 'pm'))),
        ('MATH', ('subsup', ('font', 'cal', ('sym', 'U')), ('sym', 'B'), ('text', 'M'))),
        ('MATH', ('subsup', ('sym', 'E'), ('num', '2'), ('num', '0'))),
        ('MATH', ('subsup', ('sym', 'E'), ('num', '2'), ('sym', 'pm'))),
        ('MATH', ('subsup', ('sym', 'S'), ('seq', (('sym', 'B'), ('op', ','), ('sym', 'i'), ('op', ','), ('sym', 'k'), ('op', '+'), ('num', '1'))), ('sym', 'W'))),
        ('MATH', ('subsup', ('sym', 'S'), ('seq', (('sym', 'I'), ('op', ','), ('sym', 'B'), ('op', ','), ('op', '<='), ('sym', 'k'))), ('sym', 'times'))),
        ('MATH', ('subsup', ('sym', 'S'), ('seq', (('sym', 'I'), ('op', ','), ('sym', 'B'), ('op', ','), ('sym', 'k'))), ('sym', 'times'))),
        ('MATH', ('subsup', ('sym', 'S'), ('seq', (('sym', 'I'), ('op', ','), ('sym', 'B'), ('op', ','), ('sym', 'k'), ('op', '+'), ('num', '1'))), ('sym', 'times'))),
        ('MATH', ('subsup', ('sym', 'e'), ('sym', 's'), ('sym', 'times'))),
        ('MATH', ('subsup', ('sym', 'psi'), ('sym', 'k'), ('text', 'bias'))),
        ('MATH', ('sup', ('sym', 'Gamma'), ('sym', 'times'))),
        ('MATH', ('sym', 'k')),
        ('MATH', ('text', 'open_duon')),
        ('MATH', ('text', 'seated_duad')),
    }),
}

POST_BASELINE_COMPACTED_MAIN_MATH_SEQ_SHA256: dict[str, str] = {
    'typst/appendices/B_curling_curls.typ': 'c9660b840d45a85ac1b60c115abcaf86f791cf44e59b81620badc78dfd32cf31',
    'typst/appendices/D_cycle_shedding_demonstration.typ': '8ca00a7e12f6e30aff2df1a3fbb46530f2244859f4a817bc449aafa8dff5207b',
    'typst/appendices/F_wave.typ': '5916ba22a6760c608d10e5a05a6f15579e01045b153054bb68eadeeea55c7367',
    'typst/sections/05_curl_closure_duon_current.typ': 'a1d8c38d04752ae41c1e80be5931ba00cfeb88175e9ffa48f8251a74ebbae435',
    'typst/sections/06_field.typ': '282454216ba5802af83ab1d53e2c9c8e055b5ef14f399ca7150337445d203909',
    'typst/sections/06_wave_state_relational_time.typ': '75ac646f4e0c346df046a18b3c55c7e6da7b2366fba03781721ba3b999353f27',
}

POST_BASELINE_COMPACTED_MAIN_QUALIFIER_COUNTS: dict[str, dict[str, int]] = {
    'typst/appendices/B_curling_curls.typ': {'no': 0, 'not': 0, 'never': 0, 'only': 0, 'without': 0, 'unless': 0, 'none': 0, 'cannot': 0, 'neither': 0, 'nor': 0, 'conditional': 0, 'scoped': 0, 'quarantined': 0, 'declared': 2, 'unresolved': 0, 'absent': 0, 'distinct': 0, 'independent': 0, 'external': 0, 'immutable': 0, 'falsification': 0, 'necessary': 0, 'sufficient': 0},
    'typst/appendices/D_cycle_shedding_demonstration.typ': {'no': 0, 'not': 0, 'never': 0, 'only': 0, 'without': 0, 'unless': 0, 'none': 0, 'cannot': 0, 'neither': 0, 'nor': 0, 'conditional': 0, 'scoped': 0, 'quarantined': 0, 'declared': 2, 'unresolved': 0, 'absent': 0, 'distinct': 0, 'independent': 0, 'external': 0, 'immutable': 0, 'falsification': 1, 'necessary': 0, 'sufficient': 0},
    'typst/appendices/F_wave.typ': {'no': 0, 'not': 0, 'never': 1, 'only': 0, 'without': 1, 'unless': 0, 'none': 0, 'cannot': 0, 'neither': 0, 'nor': 0, 'conditional': 0, 'scoped': 0, 'quarantined': 0, 'declared': 1, 'unresolved': 0, 'absent': 0, 'distinct': 0, 'independent': 0, 'external': 0, 'immutable': 0, 'falsification': 1, 'necessary': 0, 'sufficient': 0},
    'typst/sections/05_curl_closure_duon_current.typ': {'no': 2, 'not': 5, 'never': 1, 'only': 1, 'without': 0, 'unless': 0, 'none': 2, 'cannot': 2, 'neither': 1, 'nor': 1, 'conditional': 2, 'scoped': 1, 'quarantined': 0, 'declared': 9, 'unresolved': 1, 'absent': 1, 'distinct': 2, 'independent': 0, 'external': 0, 'immutable': 0, 'falsification': 0, 'necessary': 0, 'sufficient': 0},
    'typst/sections/06_field.typ': {'no': 6, 'not': 13, 'never': 1, 'only': 5, 'without': 3, 'unless': 0, 'none': 0, 'cannot': 1, 'neither': 1, 'nor': 1, 'conditional': 3, 'scoped': 2, 'quarantined': 0, 'declared': 70, 'unresolved': 4, 'absent': 0, 'distinct': 8, 'independent': 5, 'external': 3, 'immutable': 1, 'falsification': 4, 'necessary': 0, 'sufficient': 0},
    'typst/sections/06_wave_state_relational_time.typ': {'no': 3, 'not': 4, 'never': 2, 'only': 8, 'without': 6, 'unless': 0, 'none': 0, 'cannot': 0, 'neither': 3, 'nor': 1, 'conditional': 1, 'scoped': 2, 'quarantined': 0, 'declared': 17, 'unresolved': 1, 'absent': 4, 'distinct': 4, 'independent': 1, 'external': 4, 'immutable': 2, 'falsification': 5, 'necessary': 0, 'sufficient': 0},
}

# Strict 3-triple allowlist of verified benign text-wrapping AST differences between
# generated LaTeX and canonical Typst (A\Omega / \delta_3 inside display \text{...}).
# Any other 1-token difference emitted by typ2tex.py fails Gate B immediately.
GENERATED_TEX_TYPST_BENIGN_MATH_PAIRS: frozenset[tuple[str, tuple, tuple]] = frozenset({
    (
        'manual/sections/00_scope.tex',
        ('MATH', ('seq', (('text', 'A'), ('sym', 'Omega'), ('text', 'side: integers / fractions'), ('op', ','), ('text', 'external side: value'), ('sym', 'pm'), ('text', 'declared uncertainty'), ('op', '.')))),
        ('MATH', ('seq', (('text', 'AOmega side: integers / fractions'), ('op', ','), ('text', 'external side: value'), ('sym', 'pm'), ('text', 'declared uncertainty'), ('op', '.')))),
    ),
    (
        'manual/sections/01_rest_energy_prediction.tex',
        ('MATH', ('seq', (('text', 'AFC run'), ('op', '->'), ('text', 'read-only trace'), ('op', '->'), ('text', 'A'), ('sym', 'Omega'), ('text', 'route-status naming'), ('op', '.')))),
        ('MATH', ('seq', (('text', 'AFC run'), ('op', '->'), ('text', 'read-only trace'), ('op', '->'), ('text', 'AOmega route-status naming'), ('op', '.')))),
    ),
    (
        'manual/sections/06_field_dynamics_applications.tex',
        ('MATH', ('seq', (('text', 'medium setup'), ('op', '->'), ('text', 'flip/fizz classification'), ('op', '->'), ('text', 'range-prioritized SADAR'), ('op', ','), ('text', 'capacity seating'), ('op', '->'), ('text', 'orbital retention'), ('op', '->'), ('sub', ('sym', 'delta'), ('num', '3')), ('text', 'class tally'), ('op', ','), ('text', 'optional'), ('sym', 'U'), ('text', 'diagnostic'), ('op', '.')))),
        ('MATH', ('seq', (('text', 'medium setup'), ('op', '->'), ('text', 'flip/fizz classification'), ('op', '->'), ('text', 'range-prioritized SADAR'), ('op', ','), ('text', 'capacity seating'), ('op', '->'), ('text', 'orbital retention'), ('op', '->'), ('text', 'delta_3 class tally'), ('op', ','), ('text', 'optional'), ('sym', 'U'), ('text', 'diagnostic'), ('op', '.')))),
    ),
})

POST_BASELINE_COMPACTED_MANUAL_UNITS = frozenset({
    'typst/manual/appendices/A_simulation_fixtures_and_tau_prediction_context.typ',
    'typst/manual/appendices/B_quarantined_external_comparison.typ',
    'typst/manual/appendices/C_3d_coordinate_phase_cycle_delta3_fixture.typ',
    'typst/manual/sections/00_awareness_fixtures.typ',
    'typst/manual/sections/00_dec_ledger.typ',
    'typst/manual/sections/00_native_closure_wave_temporal_fixtures.typ',
    'typst/manual/sections/01_cell_measures.typ',
    'typst/manual/sections/01_rest_energy_prediction.typ',
    'typst/manual/sections/02_hydrogen_facing_shell_tests.typ',
    'typst/manual/sections/02_mapping_error.typ',
    'typst/manual/sections/03_short_window_rcd_shedding_fixtures.typ',
    'typst/manual/sections/03_temporal_observation.typ',
    'typst/manual/sections/04_boundary_current_applications.typ',
    'typst/manual/sections/05_solar_system_field_tests.typ',
    'typst/manual/sections/06_field_dynamics_applications.typ',
    'typst/manual/sections/07_galactic_lensing_plan.typ',
    'typst/manual/tables/run_tumble_trace_table.typ',
    'typst/manual/tables/swells_k0_target_tallies_table.typ',
    'typst/manual/tables/swells_k1_k2_k3_comparison_table.typ',
})

POST_BASELINE_COMPACTED_MANUAL_INLINE_MATH: dict[str, frozenset[str]] = {
    'typst/manual/appendices/A_simulation_fixtures_and_tau_prediction_context.typ': frozenset({
        '1f9e741abef86905e5fa3d619fc6320858f7dd57b63c2cb2109dbfd5c352eb52',
        '1ffd1cd2f1a15d95f1c0e7a75bef9ea4b28260838a8ed40e19a0d7b15ea3e825',
        '3efe548d86c961a3b012cc9854546e5f7501973b4a6a96bdfb4ce59ccd0f9504',
        '4076367d99aa3c08c714655f710c66b124c4067cd2dfc0d84b737ac37e164cb9',
        '4a15d7ae0cb4c31120983ae51262af123d82f0880b5bb93f72c5d24dd5b3f306',
        '4e8a366755774c580ba0253efc0b09d51197af5092b86da3980083b5b512903a',
        '4ff2adc042e64d3f65e414d55b992858397ec24e301339385cc4e53f016f2261',
        '584c8da56d2261dccdcfd23356514f5d97737dd29d64e2791709881b47eeb824',
        '611beb4dd8bd56cbd0a1f8cc943d1f66a93875949757fceeee06ba3b9cbdb369',
        '658f7941abd43c80814ede526be14256b90124a52fbd079ab25cb3c768a40f57',
        '69ce47caf1bf31c76d64d9781b252b1006765e053cb30375b009e3a7c5e44ffb',
        '6e1cda29cd3cc1ca7e722fa24ff4666e4c7316151bad18515c952e957fa58c9d',
        '74d0707c7aa842a3f6a70ed7f49323a1cbdfd19f4967f570761673fc7006bdc1',
        '95a646675208f15c6165f556d8f7f05b8d3cc85ac84e929bb80c81ad907abce0',
        'a17f8bf7dc8d040e38970cc43a4191655a09cda83f24c0f3e772570cda277002',
        'aee70d16d6b074179b4e1646ced04137d1d9cdbffbb137728b05d9f87e19f0ce',
        'b32a1ba3d46a152d40cebe3380937df26cb803e0fa00088a057702e4257053ac',
        'bdbb4f9ee02af7e8729a482efac9750d4e72d27f4b5510c8cbce384a1a598f0d',
        'be34e4b35c4362219eab2b2c418ce7f8bd8dec4dce6dc03f7b357112c03501c0',
        'c6fc4611636fa364acc52d9d4775104ac167510d4cbd958ffd71a8610c07fddd',
        'cb51be879a2c9a29fca8f4d09dfc8a4e9671bd861cef286554bb52ea587d2490',
        'cd846eb3026d9c995af4a3b3df176597bac9b067228be9e2bbd42d73ef5401a6',
        'e1ab814ae9815fa97be04c74f9b326ef3359d977bf526537bbe79ecc1a4bcce9',
        'eb4a6cd1bbeae14f8ef69d8f5ea03012a0787c9584fc3193ddd6c387126bd3cc',
        'f49593a63fb9623cd04c505b4a9dbe2cf61eb383433616deab7865b873ac2880',
        'f670d14b4445d4b4cefbfc4c695335b764be2d7ce721c1b80890c85ef1c01003',
        'fca022973a018cf58c9928b4b8304f45ddc780b2a125c01e5c2446a624d9d4d7',
    }),
    'typst/manual/appendices/B_quarantined_external_comparison.typ': frozenset({
        '01f0a926357f015039d35cd97f115f997bdf8c4f01e417d092d251f278b01c65',
        '0aa440ee9a9c7a947a5d2df5fd66606c2b9a27ca57afa6d4e5684c728d5d229f',
        '0bf9daf6113cda030822efa5c5230bc848bb036efdf5cfc0f5971b120866d8ac',
        '1952c00ff333e55f8b20851acf53ae371caa2f4b3f2bafb1ce4c0bd5150e39e7',
        '28397ef62143957e21b37e78288b0bf8405ccfc912e7085f94d09650f4d6a11f',
        '3911860d0d08b05a58a931e31cd69c9a512d1101d198351f16416dfc72a37c31',
        '3cf33844a8417c6d9b55d4075cfbed24d83c80cbdfae0cf4cc70e1c0a976d599',
        '4051d9c571ef744448fe9c052a6d278230b32e3337888307447077b77290b374',
        '40955a9b98c072d8e7a67934d5f9bd2c236c984c6569343b77c3127b7871ad4f',
        '43e7503a5a06f2e5aafe11e4da4472611a15deb0e114860df90bce3a544b70c9',
        '4a8b41d87adf059f4914759d8b434fa84fa1c00690274dedf26734162f1fff7e',
        '4ed5b4d51d7efbbec0b74ccb9fd123c0fa4d4371457fc9a22744fbc15a11df16',
        '59ceff02793f844858c59a0417777b2b911595259a440ac972943279e7a029ba',
        '61e2ea73c77059ad20d50e07f23ff552a49f635f67083b55bd3611a4debff392',
        '6bf1a82212bc5a0c25c787f565d09099f90e17624871471d00828e00694f1e6b',
        '6f597a20dd5871a3fb38f8ed94e9a1f7ea337498e20cf2cf1e958b9629a73e71',
        '757718dca5c6f2d5601465ca1a278e141ef7b48420c3688dbf6296d0e28a64d5',
        '7d7bc2e64f4a6f74814a8e613ad078cc593cc8428d5eb9dd13878638b6ed7a46',
        '8640c1fc8b529a5b7acfc51b40123fe32bb744684c63c74a9c60cceca5c53f01',
        '87bba178c22353bb2c241638a91d9fe716ab2d294b606a52f3afa7eb787a1cf6',
        '8df7b56d939eba2dc9b489ea2846820080f683f16ce21de9db9735cfbd94afeb',
        '91df2f286349f94e70b709550a4b79506a7166beaef7ba4556d194653866e2a8',
        '927dce804546f6edb2770186344c9038a661b4de3a4ba20c3f1382876232d04e',
        '9a001dfac8bf5b52aa7bee5eae36b6f85ae57f286429269285699f59ec22e1cf',
        'a0fd8ffd267663d0880b446382672521c70586aea414c2d578237307f322704c',
        'a0fffee5d00e7d58bf4b6112d0583d7a5de3ef68f54c62cb58341d9cdc139d19',
        'a7c028a18b35616caf301271d3f5e31f932fe4529082f7597afee049e4fff766',
        'a9010b39249767bb48c3c491ffd97c128c966992a3dd9c724ea7f6706491e60a',
        'ab8f262ea469b9713100a9e0edd5b0b331d4f8478ad36fafc5d44924532e9fce',
        'b1e48d9667337c5907cdcf3c15fc72aedddbc116d059991a4da78bcefc7fa565',
        'b4d484d3f8ff65ec18c1a309424547ea2cf95c54791fc7fa3d1b43858bdecca9',
        'c0990525c4b6caf9bb2c1953cb2a380b4dcdd2dd280b79f50688a1759fea47b1',
        'c0b62cea1c61d4ec522e7e706dfbd01f9faafc62a74b1e8b18f2407881bb0b4d',
        'c1e690178dab4f3df49ada1cf7f89e01027e0740fc5aede3aea129562a5dedd3',
        'c75c9fee3197967906352911f3be4c0b4fa72ba791d67f44dcba3637be12dd32',
        'cc79bf43ac20b28b110e2c5e7b921a26273650b61ef6be2092217faca167f2ee',
        'd8bde3abfc10f1a5e07c47ecaa68c2eff317cc04932c79fa65aadb0193715cb5',
        'e9630dd9c3f34cbfd0cf4103d032b9680a6df14a0f9247e5cf6958c69733db53',
        'fccbdf8083a9018e8f0516f577d388d197e0dddf74dfebe5509bffe5c4766c83',
    }),
    'typst/manual/appendices/C_3d_coordinate_phase_cycle_delta3_fixture.typ': frozenset({
        '0091df6b872cc091987efd5a9dd0f641d7925bad3df9b0ecb73b610e0062da52',
        '011261565c750cf28e575bc5d89fc271eacf6a261b7db55fe80d3ae4c943fb9f',
        '166f9aded2b718d02fc42dd4cb36e62b10f4fa537721793a27a73bd68743496f',
        '1ef5666b1a283e7a3d57f8454f5ec5a6afe1b65fc2208f20447983f0a051173e',
        '21753c6d1bdafa187b0c0f2a80ee96650f03d05817986b5e98866914430c0c67',
        '275661d74d63027acaf1cfad6e6d4b390782ce795800a270cd5c6c4f2b4bc9af',
        '2a1f413fc574dad5d8bcf8aa78abd31bf0dec9623cf28e35adca06846ab30f9f',
        '33498dac58a25b7a4941a06dc87371f0397a1f368fba95738cf4e95722309ace',
        '36ff7458b07a21587f6764cb4a298df6967b553a35436e90c979201ffc41a1cd',
        '379c05479ad8aa31985bcd20fa71d679d4676247255a9c08a950cb052e19418c',
        '3e61ac28fdc348ad15c7bf7b67e62eb7aa51ebc20eb0f76677c05a6429181d8d',
        '3f110ea5e1471f79bea9aa7fc01e6178c0796cc0a34f11f211edef885bd84c3d',
        '48603d0cdada0fd2d5041648febe98826191d26fd9aead61cd44cb74313044e6',
        '4a1d3fd00851023825f92275bf525fd557637b398318158b89eae0c55def4392',
        '4ea4d856ab38ff8256e3d7eeb2e260cad232c1f8d15f757a7ee7403312d0ff03',
        '50a9806a30ff26902e87ba86605009f44d78c2cdd5fba889a7edc087f065677c',
        '5e1196e9fddb9eee738d767fc1a784bf641a031461c610956b71bf5064fe91b1',
        '5eb7e064e6246b9c4abf59a89976873a18db9f8d36c103a7470f978fb11cfdff',
        '60b889bb9a6cbcd30c346f63e82219e549be8cdb8d9ae782a23dfc5c06d1279b',
        '62614b60e6bb1543bc928b0a721321c9bc4ad9ef76db46ed416a214e7edefc12',
        '65027a8fe78a40f6b24e0379b92b698a9aa0d7badecc3e79c0ac5de812d91fbb',
        '67d3b3462b3424857b26037fe5a6fc40e2600b7e5a3f62249f4804d8fd617057',
        '761187a1d70229e07c4b96e5ab06aaffdd7150c2b46eb6c7e6edc9ccdc828f7a',
        '7889f1209cf4d5d0f1c5f79939c606dce0c4bc7c4e4c9cfa772b23307a41cab2',
        '7d1810eb614353e89891877389971ab94ea2f5eb9defe77eb223b1b03b501ca9',
        '83606c76475a5ce75508dd7e4d381287558c48d9ccd5b68f1cf30b21d8908351',
        'aa552f6a4f3a56a3029eb582d85b707965d6f96bc13a0e2c8b215b3997b5a415',
        'ad1ff518b44ea104f1199dfb19f5b91b7ca41112f7787be2880d19a77ca7c320',
        'ae972cfd1ab5002d94e6d1212fa599e2e970103f95df949f6615b87ce1efd885',
        'af198676ba3a2b689fe80630573c86bbd41b6f203068bf8441fe00dbd15549ec',
        'b8a84d2376f9632adc35279f1c22dd67f9ce89f04746604d3f06e2841068afb9',
        'b8e5fdc387d685d0adbeebeff30f426db4e88909c6f662108fd911370469ef29',
        'be026300224baf5718ad5fd1f336fd266fd8cb995d881e4192139239b6a8567a',
        'c171e9240d8fb0afea4324b0fcc0f72051d7b369dcd6873bd7fc864eca8edd1c',
        'c2836aa84940db84c95828ed203c0865563cde5c7f3aabc4747bda701be5cc7a',
        'cc35f2369f3134fc5bf1ee65b532bfd63a87629f22afc3b0145ebbf4c2e1d731',
        'd9bcd0984fd13b626f895aca7e93ff9e525c20001cff43c951bd8da989772185',
        'e2510fe1f3b544bac96439438dec9f2d021760576f7ac061a47702cc289183fd',
        'ed97ebe33ff8449145f69dd00cadf5e22cd2dbddbfc8179fd6f2731b1ec12431',
        'f867f6db78225526ff444ce21acd1a06b78b6dc6f1d60d7ec770724037afb8c2',
        'fd1904603eede1544a52c2b1868132f38bbf39316b3252dafc07bb51f8f67697',
    }),
    'typst/manual/sections/00_awareness_fixtures.typ': frozenset({
        '024c53fc59ba316a832fdaf470882f4813999c7c66e5d069158882ffa29d528d',
        '02c15eb75da31d728474a51bf21046f730a182ca9ecd0fa7377c581c5c2bf8f9',
        '05d795c8215cf2e51b2c47327feb6bb9358a823ef30614cdf16f5b7856cf66dc',
        '0d9bbcd1431e560339c41d69dbf136afd03d6d47e94368d3be03d73df9ce4da2',
        '0ebddcb92fdd084fe85220b4b21ff7ff372c3c2f654eef0ff95fd2a9d4d29d16',
        '14931690512769d51f41114fe208d75e9beae6343e0864a4e49cf9c29036cad5',
        '17a0ec0c1671aa0c7bc3780a89a047ec62e7de2ce936aa947a842f71efd40c46',
        '196fdb30a0361be71806b225dfb15ecb02151642d8fcce755da31bfd23562f53',
        '19fb9e6a14d9f96ad4e6aca3bb26a106c63d5896bd844b183f1307b74ee57649',
        '1d7cb604bf0197513615eaac0c798c9fbe7fd868cf337ccbc978c46f94377ac1',
        '217c401ad6814365f8234ffca5ba19a85b37e6c48be8d9c49e8155861a43610d',
        '25448937263a3172de5e6ce3f640840964cc65cc8643a63bc708c9281e421d5d',
        '274fcc3cec0aa6f8ec3a2f1b9d81d1a81823fb92be82b556c5023877d35fd614',
        '294f57f3604fc832623b611b2a16b7b9cf9608d41d9ebdb425a128a8246bcfc9',
        '2ac0dd4b8a76bdfd15a1c60c665a0e891033cf2be4303aa9bb3fa45854c72fa8',
        '33f5ad116539d52d2422ecabb43a347dd8d149bb0f56c30383630b43d0e5b1ee',
        '350847076ba28eee4ce821553dec5bbfd66c866c0c66ec159df94258059c339a',
        '355acc2f198752b1137c0e514ad49300fe81c7d102ee82396b6bfbfebde0cb2c',
        '3e4177875633200099918bfac5fd1a29bebcfecf8b32f6c6fa73a7c63bde5643',
        '3fc7975c46fea108a3284323e3a4c45a7b630eda2eacc99cd6bbc8e1083b5976',
        '4160a63f8414b46cc443304f2808b6c21c45f3e01b0a5a48baed40e95cba3530',
        '41d9dcad331bc8840e8c7e69b68513264049b3695d45c05f87e7ccba0238b977',
        '433e98c29f332169c143c579a5a7e2a2f45919b4b057d05e04a26a0496fe5f63',
        '44b6a66f64b5a8b2487ed6e74beb39666d02b8515bf6b6ce39a7203222ed0a4a',
        '4ccdda7586c542cd766353c8615e8b61aff88ec606a3b9000bf976306964d436',
        '4cff5fb3141cf8cd834d837b7f0bf0e1c23bb89763d67c0918de2986a9dadbca',
        '4e05e9f60da3ab76f822652439d40ae64036e912a547cf23b8a2897aa73efc0c',
        '5054af216bd41a717b86cf17574b30f6d615e00d8f7e00fbfabb078ed3f0ab14',
        '51618ba9201185dedbcb397fb3ea6836be36e37a16ef950a7f72fd6c3ab086ad',
        '55984d6d348ae769a0de204625934b774e164b7aa824729b8d410283a4b54600',
        '5b53bab078d517d0f2628f947601fcaada4634eddb279654fbd2cb69682ed210',
        '5cd9b4b58d1614de6c4948c009e840d6bdb82560fb11d98b30c0fe8012b0c66d',
        '5d99428870aeacffae98c07e6bfda90a7ff6a51c936897651878825095c3d3b0',
        '5ed8e6f59469db11e90d0755b8749360fec2dbfb01390390ed556546b146120b',
        '60ed8d13259945bd9aacdfa4cb1e3fffb2ac62588a3f7bd207fe25bbc8ab2891',
        '6183224334777c64c40c47bb93e296c6beebf277e93e0f8a3638845b3b19718b',
        '61e678bd2e13ef8f380731e03aca91b46e03241483f2fabfca30dfc22fc25caf',
        '620509387600a10c5be442fa0b395b3eaf1a4203ddce1341638c42fe99cd783b',
        '65b2c3513c4d65104ff87be22036c91fb7ab7e7975875c4037d7735acfd3f7e3',
        '687ceb40ac2cfaa50b9c0683f78a3174692ca9f49feace1a66c4614f5aea90a0',
        '6b77d2f94225778b5955b28de90e4ae4720a7c2ab8b2a7f3b2b9e1580a339edb',
        '6c304782d17d56cec163146d2d3f6d4ddaa85b7e575666f03af569d326804811',
        '6d9c4c117dc6ddb852f41d106e4ffd25d6513a1380153321196a896850dd0cd0',
        '6dbd5543dd1a1ab31b794cef45f85c549ddd25cb618a0bb5ba233114132ce007',
        '6e4f33a8d90ae8700e62f91b3f9c6d943a4d980d50a290338892f13d346cb247',
        '7473ad38802b207920f0d02155c22b7e5dcebaef07247fb8cfae81229b32e10d',
        '7866df877bc9c64b01af7358714d74102157c758e6846603312a60f9456aa6d0',
        '7a872ca9e2cbe83043b8f210aafbf93cc853ab37bc6c1cce9c6d5bc824ba057b',
        '7abd93f6494198ca5b0ffa54f29005ce367339d5c21fac0c9a785fcb8b128f6f',
        '7cad9a5d55c405bea2375191a304850930f51ae96e3c641bf1b6c669b74c4be1',
        '8610d58fc11f34097c21bb7462f517f2a92eda4afb102731cd6871a3b4e5b182',
        '88bbf0b0608eccb05eedcbaf4cdf62fd0c4a3821f2ad8defd5070f27632801a4',
        '90992cb3eb57f6863c4707d67adb8798c28732c33b9eee586db47e6f878c66fa',
        '92dfee0fcc28c3387067fad57a03cd6b0a0b75e049295eba9d6898908c1adf1d',
        '94401a8f8c915feaa4ff3c43996e2befb7c07980ff32cad25b3eac7759ebfe10',
        '94948dd4a1746c42f65e7d5ef8fddd797a29b96c6ca8a541e5c4ef7494affda5',
        '95d3259652716dc5435f40782152a7a3f35c12c4d114669a292ca9ecdf0e8011',
        '9a676c7101c0f8140f82fa9454929f930c16fdc2aad9ed16c3ae4c68f3149c4b',
        '9f05c1e9b18b9e2c7b8740237a9fc4486033438baa8d835013e67d94c1f82e7e',
        '9fa966ecc2bc1fd5b7f4fcb1550eb4d34d821bf11aafcd21d736425f73288a5b',
        'a5be827dc485dc0505defd76f82f6f29969fbb0b9497663a77c062a5af525901',
        'a6099fe81e2ef2ca1288cb240c8dc8ae5c4874f1dfe0a176bfd40e3ed8f533d0',
        'a689d08bb14fbe3e618df5bbba96e0859727c67728d141bf952144d1698fdeae',
        'aa552f6a4f3a56a3029eb582d85b707965d6f96bc13a0e2c8b215b3997b5a415',
        'af84c1ee0cb5f6d01d554beb74c423e15d77db001aeb8433fa76f1666727f56c',
        'b1aed52b39a35bb250f25200e8f88b916a9e7f39bfc4e2fa2f9994f892440f18',
        'b3f069fc5b151040d0db3ef3fbaa9824e866c728bbef95453b13910f5dd0e0cd',
        'ba2a662f4dc9fa24373fbca7a7e7a28f10293b3e0716e1f61e15107d0dd396ca',
        'bc295393885f9a53bc01b1062b177807ae635d38611e799bd4ea021d5d77b896',
        'c171e9240d8fb0afea4324b0fcc0f72051d7b369dcd6873bd7fc864eca8edd1c',
        'c25c11828f96c34b1c4d0ff7246c2aa648660df6c201c252d188b42c9f306657',
        'c469c031552e556e6db0eb9dee8c135d1e3d5f85974d45d3a381bcef2c9bd8bc',
        'c656f67f523d031aa9598a0d94d951358dfe39699e2b3519165d6e2e64fba366',
        'c708d7c0b194552d9441049d97fadba8d7031c7d4f6879cf535dccc17056a54c',
        'c8d8cf046cf7c13ae49074759699381929ee23d06f83a65ee3d3acd45a68041a',
        'cea9f1f851c1d451e0efa28cfa222ab1b98c64625b94584caa74d08057d7d0d3',
        'd0654578b1ab649331a4d8ce4bfa85c64a74e0a1f06e9a8f6cbc73d1f9037de0',
        'd4b01867b13380be1c5a547faebe539cbd1cc90799e4e63eab9e78dbcbfdaa17',
        'd555f66e08c4284391d6c681dfc85b7849e1c5e8ec191cfd952a3e9a25777e48',
        'd671856958bb056451a471726f34049103b0d09e279c66dc39b89c6d0847d18e',
        'd8ae5fe599c167ad7734601ae807fa96c7a25a9739d920d779aaf8422355d64f',
        'd98ef7cb52eeaf1f3255dce0dddcd388b7fe50a21bae070f37900d469d459696',
        'dce0a7d007d3eec92d5de0bcfdf4696a8a1ffc4b5bef6a4648508bac6bc57412',
        'deaba3ef7302d1c739ad7272c8ead8933d77ee509b51ee8b6bd5a13bbf971dbf',
        'e05326c7f8cc2a9baae45b02f7e856a673c80c31618ca21a3277dab872a92905',
        'e204708167a20de47ba84cb0278e97f711c2b628d747ef507ed7c3665a70bb39',
        'e35c067cfe34e8847b9488f922cc0b929ca800912371500cc0bb93cca01762ec',
        'e3b576f3fc98d325165f33ae916e61fd30e82560398b4439234a6dd6d4166b9f',
        'e4337894e7f1c13a86bdbd4437412847ad3bc49c2379ca55c4663b59d383e6c2',
        'e9cd25c86b67f7c12073fee722f1d9fb092c98f558bd3a9555ffbca5e6905d94',
        'ea111cac73108862426f206b7ec71410f980325c9bb402ff04ce10028b06ee3d',
        'eca5e163ae522b5676d0711e3765f14ab02f96bb42ce4c08b10f0cd1bed5e22d',
        'ed8819fc63fb863c07fdbfbd69beb2e9ac84318dc2f57b633a620ed48a159f74',
        'ee39fe655841c9d2e9f70fd33ac508b564bca48461e7d2934b9e3db03863b0be',
        'eee5031080f85fc8d7ed109399d2bc8f8c276fecca5f3bac43bdc09ccdd4ab7c',
        'efc46756c2f86ae8eadbd8efcab47b3025c3a64a8f55cc0cb45297b39b58d456',
        'f233ce0e609fa491d5f536e3a04d28e3319bea52698d8872d4eb1706026186e2',
        'f50d128cdaa67d6907391c56f3e167547422f5e167acafd3c1b894b8d2ad3dc0',
        'f67e5a7d58d9a7c7dc4b0e7287816f7ed51afb11f8446cd8ec4f792e333045d3',
        'f99e17328d7e31f09149ab7dec73e5d269cde700a94c15998a846f1412948803',
        'fae12047a1cc91ef10c912ee69ed44f811572eeb1474b1b3bdf86cbc04b6d57f',
        'fb1bc1a2f979c55766dffaed8fbc5631ab5975904cf516198f244362c4905e4c',
        'fd9d8d3237fac207f4204396af34cb2af999908092ce8df438a91af7c5ff5daa',
        'fe1dd3adc44f54e9ee50dce1dff8618fe7c418cbb34e0fc0ea92dfcc5b4786c9',
    }),
    'typst/manual/sections/00_dec_ledger.typ': frozenset({
        '002c429ca3fef8baa976db93a0d75d102c7f4fa84b7fd29a130e8a5c672c0f0c',
        '017627aee6eefd3b485324f41c11e7833ef6f8858543718bc9de9688281ce766',
        '031a0a0eba9f3932f3595ef9ded31e98d94cd8ccc73a539e8f45a2188b926487',
        '040cb1b8a19b3bd8bfcb129bc20216bef1532f5cbca953135b27437afd8644b0',
        '04936eead3086f56a6713a1312fe564b6af9572e72a9388409d61be5dcac539a',
        '04ca342432ece0d0133d78220f33f28b4a704f08172624a82a2c3d211a6fed6f',
        '0613ae36687436d221cc06166a3cc7bc60dd524250972c026958f615029117aa',
        '072b116ab090f77e74b3bce0ede252cacfa9fb0e10996332bca6c3f80bb28180',
        '074f5db7faa407dd9137450dfe3481a0e5012c823a8504c057b8e1e71820c544',
        '0b268ae018653f3c911475757a3ae4e1d443b4736412f80091d7b027116dc1ff',
        '10bc1ade679caa220905d8c6958f759696a4e8820e672e641143ab78d37c7e09',
        '187ba12e478c9aed1ae0ddbb9743577ab288af2bb4be477657a81bdc5e8c005c',
        '18bdddf14970aeefe329ebaa05cba3ded0159d1c52003af36859fc6c420f9154',
        '1bb9936e26f69d1eae667d296f8b54bffe3607a813bea51f14a68ad6cd48af62',
        '1f1487ea3950865e7a76998180c80be8056a95e6f6fef1cdcc8d290f309b91f9',
        '1fdac62f6319bdc6ae85ed8c5989d4139ed9ae9613b706356d8e87fea4749983',
        '21a653480c7c3e08ba93d7d7f87a67aaa5479d5addee754877812a26a302b3e6',
        '295d87c00053d255c229950b83b60514294d83ddb8bd7f1b27bdca3ed78736b8',
        '2a5349cfa49c0804a4ccac9984f8a7446ec3f1bb841fa3a561fa119c8642a0f8',
        '2dd066421424d217f844d4c12d87eac83f24dec73480f09b367681033f0fd190',
        '2e2cf567f89bbeaefb6de0ba5c11a8eaff8cece94a058484b74c2a89f842f3aa',
        '2efb1c6011f960a6aadb444d36f2607f10a4ca29465cd118d662d43f322054a7',
        '2f1b4acf06d4c6b7be0b0e11b064c6dbe913f15ed032ebf3925cbd45b558972f',
        '3028428e3fe64813ae059039cce5982c39f0199a4ca07b4b6744845fd3120ba2',
        '304a13917a89942a8a409f21de903e7334278e42ebb10913add6571e8e08aa72',
        '333292bc80a1b0d444e1122bb2233f88aacaaaa53464e3c874d79fdce8d76145',
        '35f6ffe577c718be9d73dce2c5d0b790081d38574db2d831a65144cb5f645902',
        '363a58f2c226f316862cf47062d1e516df22018a38399ebc573fc8b4b439ca47',
        '36cf5bfeef0ce3483456a1059f8d09d9a5c738521fa8843107b98e1ef7428803',
        '37fd52f4bb0fc4045ea0a8d8eb7f81204bac9c2504ca96c9d02ff4b40755fc0c',
        '3973097e1d7efb0be40f1cec354839ab6decffaa6b724e5d5de8c556aea19cd4',
        '3979ddfd4eb10c55ec47eefbb659a37236a2572671b411661aa7b7fc42d42912',
        '3c77a70a352ecc4c625abb1bbd3af575c3e51cb4e1ce7b0be2fb64cd827d8d07',
        '3ef87291e8e738f5b7d3be802c2fcb72fa8cab055a0cba7d17872c178ccadb03',
        '4058b011312a998cb1a16188a9d50f5ad5aab7eed4eef0a914c43f2a78984c79',
        '40955a9b98c072d8e7a67934d5f9bd2c236c984c6569343b77c3127b7871ad4f',
        '443eb4291c452dbc6822bf101fb78777f94afc979ba861e9868779a00b71b992',
        '44eeaf4c4c7244a5f87c6cb1654a1cd13864aa3f13b6c18b631ea3f816c57150',
        '47c97f47ccffefa716ab0159eef1511171f4a87128de80c24a1fa74556df6557',
        '48bb2ae5ab0f65bf09cd483ae08936933f7f949af999bcb46a785a3b2730b88f',
        '4b44d8535ade1ecd20b9b9a9f439634924c3eee8ac5fa2ebf665ae5dedbafdb5',
        '4cd528f4c4c81bb49cfb36a214bd5c8d1a51c0b52fac07e27fdca945bf70e384',
        '51dc7d46f8e7f7450939c96b2a44ba6331fdf8c694ec1a668310298e6675a845',
        '54a6c55bdf9a1c6db44fbc7d36349d830a49c56a1a07575c132091538660dc6d',
        '57788e7162edcbc441a8a3e846c4bd570e515698bab962637d27fa4ce7aaaf6e',
        '58fad19075edcba677987ab5f756fc9fc08ab405a335f7911e3c4bddc05cd1a8',
        '59257cba7c41af156331c322aa4f97d644656158a3263769a325c60c64830b51',
        '592841ee2f7726067e31daa10926a92220867470cfe9ff914918b7ceaa0cb1ee',
        '59b9f1b256741a7efafd2db79c4acbbde5e54f4531969cba044a3f015f281056',
        '5a590b1dee53874c9745e0b78005970c08908b34ebd824d8fe427c7b185d3677',
        '5b54e6f24f8290521fda8fb10689bde08a829f1c25ac7e57940294c15d69fcb1',
        '5ca49d499bfe4328fe61407055f8dd40080ffa56d2f89e944a1ab20e817fe252',
        '5f2faa4fd30bdf0ed9172e08fb594ec8eb1e971efb0bcb019688c52150b9f9f9',
        '5fa179814c451ee3cd787f0f81443990c29d99a00722d64b0b0ea6b0e97aed25',
        '5fbccc30cbc3da292bb92bc8e483274879cc8100c683b8840beeb8dc5cbf3348',
        '6006c17d9170fff7e1dbe6fee18d9b46f4e752715ae45d7268564872ad6e66a7',
        '601085aafa8ef76366ce99eaf05f10264f780ff35e5b9ccb09226efde3dcb951',
        '60a9a236e6d9f3c6b2b9ccf3875fa9da2ec42838d22fb0153a92f8dcef168c38',
        '64559747df43dcf396d679a35f533c446d99f85a2e1ed085c837891b566daa03',
        '645d4933f6e060046e3654948ddf1f8605b5febdad4678f98b8ae43ce3164d36',
        '64e66789c0790bd9e4dd55a4b398c60ca8890556ba8357434a4b65e16b74f57a',
        '666531bc39d30797620515ab02c7ad68f113415a50ed97e365fd763a26030ca7',
        '693e97d8214f4fd911a14626b0cb2f210e67f2fec7d5466b47f66a7b32006959',
        '6aebac3cb81d60da2442a8a159d3d2211911daf3e8d1691ad7e1820bcc5d8ec5',
        '6ce06278a704c64948530bc2f8f6ea3a69aecc87449743018e52fe2b286aa23a',
        '6f597a20dd5871a3fb38f8ed94e9a1f7ea337498e20cf2cf1e958b9629a73e71',
        '6f9c00f1b48e762bd47731379ebdf3f7f9946652ae12f3f5c140dca800f5dbad',
        '73419e6f8dc4a7949bef5a25da7eee4fe68d80fac32d864d0b9f6da0e2417c44',
        '73d33db66a21d6a3785271c07b11501969831b8b9ca846618d028a54b2e48b71',
        '74563f63324c5fd2971f13f73545e7b0c13b432baf723cef55a095ec442ffaed',
        '790ad7e9d5ea6484030bd8f19bd2c1002824a1b96b987f538ff70ea3e00b516f',
        '7a9d1aa0d89a339d443e4861a066e192f14dcced08e62b6799b8ea6c664831fb',
        '7ace2fafb6449ab1a7f16dbb5b9a5d5090eff523831ba9b9422510b8923dd2e0',
        '7b35311a69f6d6817f27b2b3f4142b4696534811a39b11b7903d6b24c2ebafd4',
        '7ccd02ef7197f79dfaaa2c34e1aee25a87fc0ef2338f8f8233bd4e8349dea363',
        '7f0f3e2260ff12893f62b14128fe05ea2829873271dcde625c31ecdce4d2d1ac',
        '84ff93aa78ae37835b59f2ffe2ab658b834ae58a86a8de2b1d93347bcce885f0',
        '8652a549b7f15a7edce0de26965b251e0d4b0a637eacca09da84e5ac94d75ceb',
        '88733fae8ec2cc9bb1e5120f6073b289707d623626f7eafae00eb4b894a2f0c8',
        '898c0142180c66e255f5105aabfe2e61f611316bffa8aad01314c43afadb8030',
        '91b0d673f75ba94e5e594abd4a0a55cad7d39bc0d5d8ceceb574219f92a6cfe8',
        '9326b80225af71b04a5843657c51a5bfc706f9add467169f14367c5a989dcc8f',
        '9379da999737169a864159f444e1b1658e18e71199ca0892cdd7d6e0d95134b5',
        '943c78cd7b48f6b56709f82e6ed83d45c7434f5f59ea17d3275b7850df77ce0a',
        '948d59fbf9e0cf396177c3936e1b43938bbba01449a31d77aeb202fbc68d9b56',
        '9543b0cd51476fd373469293ff054a983d3cf85435415ab5c9ec65b653b5acfa',
        '9680f074063b729007fbb86b9bc4bd7d166e3943d9a76d7370ab160e655aba8a',
        '968d3e2717f3c0f41ac0086c6cec5caf14e0cc7731f69a3c2e98d621049b49f1',
        '971ccf57afd16655bb459555078ca9024a9aeb74790a3ae43586b35d2b029f45',
        '97d35ef25493c123267e21163cb6fed4cfe63430faa929a101001d41f6aaa3e6',
        '9abb3d236ed5eb6b32107f5742c0c09fb9e24e6f356bd3f6022a76a74a83ae1c',
        '9e09194b51707d9712aa55fd5e3f6cb351cb47fb48b3583b811a8ec5ee399679',
        '9e6c1025830cbadb3c5839af204fbdf38d445e9b1f2ead4b511eb8df5f140773',
        '9ef2cddaaf2b93ff20538cba727536c2aa3c72a3a78c48171d0134ce0c04aaab',
        '9f7a2ac0e332bed5265cb7ca1034a25ca904ef6306eb287c5a5fd132ef94f93a',
        'a1e342291cb1ebd2181b5fe3a6f2aecd096e24cc8834f3e6516ff741728f8685',
        'a67e0d70aa44ee996498b69955fa1481bda62f40b0e7133547399dba6be5241c',
        'a750a2e2cb441fbee054f61a3b71067e1813b2ca7d46ab96afce6321db019e0d',
        'aa0025ea06b76036a16a5114047b92cf4d4275d1ef84b6f9f7019bd2e0955edf',
        'ac38678d51f1ef87d8ebc74a2105f4afb4c62f0fa3ba0fd5fa7c492c4362c006',
        'adacfa4cc9deb6a54b4a1fb6774946ef9a71b798cc79969a546d2570cb97bc2f',
        'ade9bcbea1a37f36bc367ed15ab64f57684d4f9c504dbf40171bdffe5efbf43f',
        'adf3e6f32c921f33b71167ea2b833ffe30fbfe39d432f9a91a86e1ce4ae06d19',
        'aef112fe1417db2135b2199dbfce3e5d950a6bd8102ca14abab0f671c61f1871',
        'b012a036889cad1a9c8ec64074daf4edee38cf358c3de069a1d18fe62c44ccc1',
        'b02ed92f36ff48f4f230a917ac4489bfd392694a41d79ddb73195ba1df1b6360',
        'b11425b55d45748c5f3ad4890985da1794ffd09ae9501a73cefda5307603f8ca',
        'b232dd6ab5455b19ac2fb18e9147a0c09dc155d9cb7740e09e86536559920e5a',
        'b30bb14c338ffb019a2e4827234d29f242d1bb74ae27bed6323f00e678b62191',
        'b37be070a2ea14a5842e7cf46e943c7d71f12bfb691d01d9a76a37621dc37275',
        'b44b5b7b23d7eacac993f59efabc25366b3b342a22992405a4abe8abaad27936',
        'b4525a91997b274809d7f51a1728489a11698cc462a19dddf4293faea1e1cb51',
        'b4e35d007e874414a233385ba59a928cfb306073c8949b8acb0835a72651613d',
        'b70344b1bb59d18db412259eb903e9e52d1a210cbcb953110841dad659c9e1be',
        'bfd2d398a87c472e06442fa8940214e14809db1fa305471412a3aece6fea423b',
        'c171e9240d8fb0afea4324b0fcc0f72051d7b369dcd6873bd7fc864eca8edd1c',
        'c41bab5be9f88240ce1f5e6d20e28aed49b567cb3095754de87ded63986712c4',
        'c656f67f523d031aa9598a0d94d951358dfe39699e2b3519165d6e2e64fba366',
        'c90f376310b1952aecaf793ceaaa3711610397611eca05fdbc2e5ca820e34086',
        'c917eb5e8dda72c0be1f2aa050ff9ace6d05fc39c8d8c1eb89786f3df8b32974',
        'c927d4886c8d6f053c26bdf38ca6d5ab3db0afae20c6f0fdee8e5eeaa3cdbc5f',
        'cc13a0a4fccb92ba10aebb78fcd704a005c367569a8cc35c315abe5a695cf6ec',
        'cd988b79bb8c7e2a9029a99219a54c0e3ce274cd1f07c9dd0d67fba120341d47',
        'ce7f4a4dbf1ceee552f233cc335ec84667c02a6c96edd740eb694b68ed7134ba',
        'cee91163b537fdc96ea300a8458e79befd41a274dd30609fd276aab7c536544e',
        'd4e821846f87761a85dacc92de1063a8c4972e9c63cca7a95354a995731f81db',
        'd9f6fb65da7bd1fb96bef8aae76f5f99e175e43b2dd781eea7fe49934e21956a',
        'da814914f97eb3ff2f16fe2c189ce72e61af13c9d8a0b1ee6aebe232e6eb7f25',
        'dd73a25615513824678fe8c5a07de822eb17eadfa6626ea7e1a95498ce5f25a4',
        'ddc42e2c47607cf829094869ce85fe1649ed5988fe0dc77059352dab0f924abd',
        'e0e5dedd71aeccd0b9f6e4418fb113df83d267ed84a38a51771deab83fbbf5c3',
        'e1d33e02e26094cf592c11fa5bcdd4050c587077b6052afe29ac0e3af18fa435',
        'e2510fe1f3b544bac96439438dec9f2d021760576f7ac061a47702cc289183fd',
        'e5934f8806d0bb8e2dba8eb028aa302de2016f755a7758b12256d29adbbc0ccd',
        'eb66b4d805fdfcc5c4a10b4a018849b5aa817f11c39778827bce30aa6ca1b433',
        'eb9066d4664b38d795b1299e3fa581ad90c79497073ca471f3ff6c1ddaf7085c',
        'ebc34035c7e1651bdac8176c73e6fffd76dd0629d5f7dc96b62ed3b0964de33f',
        'efdc8c266af561d8a157856ab0b5a0e673174ead13bcbfb72f13d574ac29d961',
        'f0916a540523e8fe3e2ded44645c89e4b85784e40dc239a704674eaedd5c5435',
        'f255b7364c2f6eec3659b0c4e74b660774aeff43ec13fd2628566ec3abb09937',
        'f2ba7d550b8b9d9ca8d48419d2616ed2077ae8fb842b9e2a6f6e1353e71b7d71',
        'f2c92f74cb3d8f800b18fac96a53cb561e27059c541277c3b54fc808e7691c2f',
        'f75c8522461d2d26fbb64231ebb5b1e345d5aacb74927136cd3dd53d09f06f07',
        'fb6bf0e1d86fd8075d1356c97d1883f11ec030a4e09526e2ae4295aec381c821',
        'fc300fe193a8c4dae7e4b01dec987ceefa6b44282fa691f69494d8ada1a7410d',
        'fc82e6df0ee7ea14eb5b6f0847bc2d771215efe889bc3d5d5811f1434c929896',
        'fca022973a018cf58c9928b4b8304f45ddc780b2a125c01e5c2446a624d9d4d7',
        'fe3430bf97fedd6b93581583f04473690c4415d2009945641efff10a91bb5ecf',
    }),
    'typst/manual/sections/00_native_closure_wave_temporal_fixtures.typ': frozenset({
        '074abb31c59379b07f9873f7bcf06aa89bb04cef20b1984592a0acd5aaca404f',
        '1061adf0ca706820a5271b92185c4e02a5af9fb60fa1b5bb025cbe1af5745f37',
        '1b9f83c566e0b1855a84cd3d177e88c657cb6471430c2200db355bd313ec8399',
        '217c401ad6814365f8234ffca5ba19a85b37e6c48be8d9c49e8155861a43610d',
        '32f4809f11d7eea47a39085ead05d7b5191dcc965683720484930d7117ae5044',
        '38c31884e1c8f5ccb9ddbd3295439c1a6e4bd0a195f25922cd0892bae88435c2',
        '42e1159302703f51944f645cfc19aab1fbd87095faa8d4c5f7752c71c7af850f',
        '43abea9ecc84ba14a9b675862d664e2be4f279181f06fa6e022e92756d15e6e1',
        '4de6067cdfb004ebf997de5d2f3ad87b5081d04c43b718dd0bc3f9068235ad97',
        '51cf04dbe67addb0c8e4194fefffb1ea058b2ae2437e6d0b906aa39c19259555',
        '5d2c73b49d42dafe5fdb4563caf6c148cf8754db7fba0aa3f5c6a213cdb7474a',
        '60224bceec46c4987a7d025f9906916e232867ca265dc904e1ee73596249895d',
        '73d33db66a21d6a3785271c07b11501969831b8b9ca846618d028a54b2e48b71',
        '80b376167d4ecca3c168371f45592e4649c318e134464c257c8dd96f69ddb6da',
        '869350833ce63ea1d1d05135c404a50c3bb94831e31e76b61e6711fd7f8f3e64',
        '88f0c89d9a583b67d40736a4ba9ffb4ee2f97d4f2eecf55b059c5548dd28916c',
        '98df88e59379d71c71de289567d736a45be5a7fa0f421cb11b3c29303c484041',
        '9acdee0a3f6f3cf769b698dd46d1b1a06a0e7c398d4cdb3e7329379c5b3f3300',
        '9b9013ee9c30786a50de9c026d59f77bf4d74da395f463a32b4513f2df80af63',
        'a2ebfbfd35110015f913eece5d10f6c86c4501d91fb0b7663f104ddcf2aaf9d7',
        'b5b76650b0d1a79b1910c7a75353d7105cd054381b34244a15b7135507ea89af',
        'b934337bef3522a1dcd27ea65af9cf8211ea1cb6909f906e05b0053f678c3c8d',
        'bde30a664c0003078d3016da7e9bab6f237dd0ce51bf92fb86c85f9cbf593b75',
        'c171e9240d8fb0afea4324b0fcc0f72051d7b369dcd6873bd7fc864eca8edd1c',
        'c1a6466b4a7ed820a6b77ed560727b6b1f53825244afbb02755cdf032efeffa7',
        'c656f67f523d031aa9598a0d94d951358dfe39699e2b3519165d6e2e64fba366',
        'c78144ef6c6b0982bc449648a6561207a6a4c43c1634560f4e315c1621b78ca4',
        'cde6478243e5299af3f442edc527b9576df17e43d7b50bcbc5cc1e233d0ab81c',
        'ce961579dfb3e3bc5de06db2ac8723eb8013fb1f26e290ca53f67cb6b997d23b',
        'd198fb69f16ee88ca01d5f49ec28d9f7dc7631c771c60a4811370a9ed4551fda',
        'e62eda7016797a3c372a88c4bc506b994200e763db3ed0ca48ec54180e9c68f1',
        'eb068726bd7862fbc80b6d01cb34350d8e44813101c2f08d3c7d10573dbeb3af',
        'ec482a615ee87c9a25887ca70ad38cd8f542b97b430d7fd191818d163e5fd0a8',
        'f12594d9a4765875721e9128e1beedac2853cb709668f50e0ba65f24698de584',
    }),
    'typst/manual/sections/01_cell_measures.typ': frozenset({
        '033cf16bf2a7be1b82748edfc8dffa50c1b828ccb7907c5487ddd172f802a50d',
        '033d409b43d7d7ba80cf79f6944b3a85ce648c8bb3c57ad1652a122d40310656',
        '05d11baa212dc0188ca3488497780d1c615a1f5b2213abca8a20590b1681ef67',
        '062a868013c36cd6f7a85204e2461988c3587923cbe623e0458e771362d59031',
        '072ad9851e980ddccae1f3fe6cc5fb3e43f6bd07e044e5ba0e6927a52d9865f4',
        '0ab07050472c6f406082aaaf33c1fe42f462d2541de04f224747d875f2bc7c1e',
        '0b2233a4c0261d3fd1c72c43ebe0b8981fdce5a123d3bd72ce6bd6a6b4fdbc5a',
        '0bec195676b39ca316508e52436dedff407d3186db69d9010473194090f6c83e',
        '0f99288b7f84db64cd66cf28db77f321cf92652e7d2ffe86cf9e3e4422b8f7bc',
        '12bd5883794447b73a36a9e633ae19234a69a340c4cdbb526dc793b288602be1',
        '15bc2e6f918f68e1fb333ae56eba5a8acb26f5e806c1bbd7a7759c5144f4a6f1',
        '16f16186a62e24e968ea06e1ee04b7a000c68b88a6c1aebfe6fcc29f2276627c',
        '18d956047196aa10ef7ac5a222cfb1c2e5996eea9128e7315ab251d64e1f9318',
        '19a557d1c1be583303cd930c97095422b592adf7083b0e3005c63d5e404b1499',
        '1a70c96e26ae1eb551aae0978555b996c9f5d7ba937c0490a9679440d298a42c',
        '1ba3a22380e4508f3df5fcf2d31e061e2fec9ee7fb07c874f5ebd98f03622ea0',
        '1e8da9d48118ba93875057da5c57ac3c471c1365c45aa2d23a857a0c091244a9',
        '1f1259b01ad1d67c999df7481a9fcb118088de8751510e1f85e90a6fdbdd5b1b',
        '1fd5ced64cf7307ded439f65233a895a2ca276fa3bdffc37b0a447c078cfe2d4',
        '212a2ef20df8249d8b4e01a44f6f751d5a7a067083f7e6690900aa59047d638d',
        '236198f2760360314ec3932b49bce1c7da3cb5df857c2ed343423c91be4d65bf',
        '23ebcd2247b6a066952403058523d997d6b44599d54a50f9d1d9ab00f2b424c8',
        '2537d867376ab04f41870e67f3520019ec21c14f2c4cfe123eb2228c7ec72495',
        '28c4e9330eecb4213123f56e0476a9c5b9b6e4be90de28afe2d7a24489b1fe12',
        '2d784a3eb9a247fb383fbcd27eb38750831b8072ed6aa3503bc8d6a3de1e89cc',
        '2d96a10e3e4f14c24feaf40946beb69e8e81bd0c0d7418e7dcc098855b8fb1a7',
        '2e6e571cab070d3c8fc4b972ee00701537cfaac7b676ac2b89fd1ce4adf37f34',
        '301768dcd0caa09fbb44154f104f93fc144c39c8abaa3461840cb2e20d7f45fa',
        '302adab9aedad1cceb6840e30797ad335541966780ac936af98a35843b030db9',
        '373a0ae5882fa76f689380f27521b3780bc949a9da2ac61819f16e8fed54795c',
        '3784d130a699932602ae609baa466cf2c362c5ab11b024f343b0e86cd34618c2',
        '3d4f619a480605324addf8d9d9179d83d32b57caf8d2a508a2b8f24145672279',
        '3d889d2986ae5c953719b030b8ec655a454d624838341b572f36accfb8923311',
        '3e3a51552ea430fb42071d227c7eeaaf81055155e230af00cc3cb7b0f5d31110',
        '414e38e113c6a876ccc2622e3a5677bf9a050d26bc8371bc5c2a152aecd47ab7',
        '45a0976795c3bcde3ff782d46b53899798b62d6aecc1da68b0187bd6f6e1cbb8',
        '45bccb1caafe809ce21e6f1f428dd736f1f542936e6c48bb45b5a3b27059b43d',
        '48144dae5be82248e4e0840e1563eebf534800b826ff0e72db299a669d7b4b5d',
        '4bb2ab986b2acb8fd22c4bd07ae0973b139604c0f54518bd184c5eac3644c223',
        '4d75fc1f8a84f1d2e2e7ae92af90e4b503fa37ab212d4fc45de3433e4873e031',
        '55eacfd46063a01675775380950befdc2ca817cbb6fa0306757310d672c66cd3',
        '5756c40254e016102516383ddc82506afcccd613381f6669de7c2e73dd6e061f',
        '5a02058ecceed9036210e58aa79b73ce915c23e11da4058695a24901c7515e97',
        '5a591516cf0d26eb671286998611b93f6c18786802cebf92da8a20cd289c00b1',
        '60224bceec46c4987a7d025f9906916e232867ca265dc904e1ee73596249895d',
        '61e2229bfe46b4df41d73f3ed052d3f9f75010e179670bc6eda2271f9204573d',
        '6232458e32fcf690acb62cba603ee58563585ca5be50025818b675c688d6f010',
        '627f3d0c53a1bece47317aa33874ef5ec1a72426ca39dfa8cd8c316263331b40',
        '64f902624fcc45f4eaeb2428fc31b4c5be8601318e5a19ddc0e05c4a09d18ea7',
        '669db885273165def348f1d294ce5aab97c8dc5e0c9581a226123d93fe4d942d',
        '679982268b6d6e5a4f16d4adef684716863d35b1c552a4e4f63c4908542bbfb0',
        '6a52ed0113c69ee88b0d6404bcd8d0aae121c4427687163fc93b4679737129fd',
        '6bf1a82212bc5a0c25c787f565d09099f90e17624871471d00828e00694f1e6b',
        '6eb01f74d70ea66a32150c2ce6a7f89f18c6af98c17357e73712c9ad30e59874',
        '6f86238f34183a54f9b32201d0acbdb97bcabb0b26321d38c5d2475d10fc2436',
        '7051e4e43010f75f166a5761b5a8475c8a9bd722a52a7e71b30df091cd07ff93',
        '76511c494012c8f11ebe434896ffd688a6ad169e6af85337702f46e5c2947bce',
        '78c87a59ddb277347e5afbe852aeef3352ded7c647b687c470f509c04f9a6e4d',
        '79a0bee0bf3f26866930071a86d9f1d784727850e71a1dda2986a667a557c04a',
        '7c00c988a00fa34fb71e72f4209b6e6f6aa0813094d51143a200cc25a1793788',
        '7d094ccc56446914e3ffe35649b8c9554139cac9189138e96b7c41f1c3134a54',
        '80e3fda8781a39c9965cb791184af82bb7828bd36653ed544f38ed88007b9ffe',
        '816586a3ea4ab1c17a20421ce9303903af9a1cfb9075c215abbed79fa541a7dd',
        '83e80ae7027a0e1ead2381580c00e9bed812405306e7c5e30a359a1d9299c085',
        '85e902bb75b52d1c1a5e091f8e176420a2768e3e374c3295408a68101334dd72',
        '86cec3d90103a111b5097fa1575cc3694bf50e837bd39af70de811f585414a85',
        '87ff7d3c89836e488e6b6754c7fe8d12cb58ded989be039b8d109aa80b313d2d',
        '8a10b5526224820d873a770b652f0ed1f02c1273a176f96906d33ddc472072e4',
        '8b9e1103db62b28893464b39aa94930e20d321ff4d0796421e5d406806238185',
        '8bd2a1768556f11757d473724c05d4ab96851707ba03fd1a8b2b1d07cb856d41',
        '8c1637c96cb97b7c94cd11734011604e8045ded907b71491ae342efb3e7a476f',
        '8d34045d0622ad65709561420681f9f072d083df85acf002d39e728dc5f2f775',
        '8d55a9ed146d331d0de8cd3c8299961302d787a009b384c1dcb990c73dc823e4',
        '941b0f0d94daf26f5c0d08e6fa8bf80bd93bd9575e4d8fe978748261b0accfc8',
        '949972ac7d71a4e854d4224081d569ee245b1f5cd209ec2131facc6c122420be',
        '9830f06ba34ff045bc7a8d2ff900b1480b9eed299fa67e5b92920a57095dda71',
        '9a7facd8611fae62cba254647e5949eb7a445c728b701a3dcfeb7d9729c1418e',
        '9f186e10368421531990b42fe53d14f91dd3125c8e3f1636eebf1604a1b1fb6b',
        '9f9303f23de412de2b603532acda6d056c94f0264ecc8f3cfcbda2044515b394',
        'a2cedc6855870f460b14f0e7accc327de657bd0aec3670c74831880931e35984',
        'a64e68936220ce87580a0f37da538339f0f98a8d3935e3535f58f44ae95192b1',
        'a68d3b3ba19d9bb1e331da98b8be344e4e01a7406f4a45446ad7a52b5c43eba4',
        'a7431ba95d85b9a04edeef3f6eb186cca5581e971af8c1d325368538fd9880a0',
        'ae972cfd1ab5002d94e6d1212fa599e2e970103f95df949f6615b87ce1efd885',
        'affcb2040da6de1bceb8d0de266b2d26655e26e7cda862deb9d2b7e4dd7b701b',
        'b4e9d58bbb9bd8a2263a0cce349ba124c3ef0c4fb097f177cf00f1439b97d7c2',
        'b99ff5d8c5b4c518d0cd7ca8a1d342966dfc01b2b564629428afe3fe776b3e68',
        'bb8d0fbb3f4b782139c36f109425127a07c96566be53b1b778d071302504c42f',
        'bdc6f63c115957f6bce9acffd97ced88bb84a93feaae90c46ae5dc8ebc035475',
        'bf18dcbc540f7eb79d1498060bf4f2695f95fa4938b1cc04d9e74e8e1cd254f9',
        'c19b1d611103d3289931d14120fa7eff3f0b0dd1cdc5b5108a51d2e8990b8da0',
        'c3bc53b14826f84acfd4e6cda3a00965cfb3dafd099b15f061e3050d1ab5a921',
        'c3c5897b200b39a0fa373a5414710f62f9df2507d877eb298ffc9332a4ad0d57',
        'c733bcb320ce7e679674b2fc008c903da69e4bb5c3f37d7d0e7cd992733beb6c',
        'c7d8609f229a7ec64d72ff51d1fe35777621dadddde630969da4bda4b3df11d8',
        'c8b8970a615681bb7004483256be70bc76d42e1f2c1507e210ddbca621e74035',
        'cedabe145fb3e72969f4903aa5a9f6f683004d06a9995763ab5753a6e360c9b5',
        'd1e5099c97852ff8ddc3007b781ae6193abb52da4fbe1491f9a568499300c9a7',
        'd363231dde8dac6cc58c4faa959f261f6d8bdf7fa2c8865764cb5ad6ac05355b',
        'd974bedd62bc2bb9ebcdb19678e232dfb1ad0e160c7a072c383e627b2e440562',
        'db1e11fcb7c40486b2745d5a178c695b94c38540d096ad8ff94ccd82ac2c2444',
        'e08d08162a9bb9975f67bd38b5f531bccd2c087661f7e45ab987d659c6345952',
        'e1a23decd922f59acb635adda6a714b679ec836b7d208930c58f904e0010bb4a',
        'e3aa1711f28a18bd5292a973ccbdeafcd8a984a89ddf46258ee9ae592e5ece0a',
        'e609d48fbbdd19eeffcd122e4fe96130906529010352a3f5b942a9d71a48eb5a',
        'e94c68428f877d9ab6fe280c9a661a4bfc5047ba373702f4e48a30af76702d25',
        'ec1eb329d13280a48e5cbf23fd26cbddc32099260180684757931890d07a8c8d',
        'eeb298717eb785382e715ec0ccfd8ed064a19d135de75728bf1afd73190c0b44',
        'f1cc9ce76985a2ec9db1a9c10178c2f4dbe7b58763fbce5dd99466cd953132aa',
        'f2b8aa41c181230809b7cc87d9d0c8e53cd6deb109a84d4fb2c89ebad0cfcec5',
        'f5ae7404fde3690d93d8bd08e2d24779b45a5e9be5e5190e53ca11f90ebeca36',
        'f938f8758373467c25928d6c87bcbf2c2c60eae12a4a0c158e6aee3d0e696b4a',
        'fe3430bf97fedd6b93581583f04473690c4415d2009945641efff10a91bb5ecf',
        'ff6f74acb779792245879e089349281201ce34d05c8d4b6fc4ad6c89d9c44989',
    }),
    'typst/manual/sections/01_rest_energy_prediction.typ': frozenset({
        '00867b770bede8cbbfc2a5648bc7678cb84a482fdd18b7534730faafed85bb02',
        '02e1cc49f5fb1c65b69e350e53425986cb43f4e7abd6a8013b15c225a36a0823',
        '045d91d4b6fdb258fc1927832c8b96717602f4b6f4ae4ef40b980afcc0bf133b',
        '05d6440307c641eb3c865730450cb5226d0aedbe8aa5b01dff2dfc7a4b295c43',
        '06d2c39c070a6b43985bbcf458f7a2cb5b1bfd92921df2b074e30050081a2c12',
        '074f5db7faa407dd9137450dfe3481a0e5012c823a8504c057b8e1e71820c544',
        '0bec195676b39ca316508e52436dedff407d3186db69d9010473194090f6c83e',
        '0bf9daf6113cda030822efa5c5230bc848bb036efdf5cfc0f5971b120866d8ac',
        '0cfb01f657033ae3ab31fd2faa75402bb671f0135dca85efc93ea9e2c76f28ff',
        '0f130662b69d6ef364287b8e0d5fd403a86a9b1485cc8668fa87f2128760f1f8',
        '1689fc04d416162adc62f71eff95cd97d3a630c0191ce4fbf7d77f193c4a2ef4',
        '17775e1de92b0086db0fe524a1ddfbbdce6efec900eebc68a29e3df564d40896',
        '17c251d09dc694782c8a3cfc0e577a080f8b2548f75cca45ebf09324059591f4',
        '1952c00ff333e55f8b20851acf53ae371caa2f4b3f2bafb1ce4c0bd5150e39e7',
        '19c0ef5c6a71a5767effd314c0d37beee1b3843a608b77572d227c5d53ccf982',
        '1c576d71f3eb79b1ea96ae9b6e37986a5782362e97beee9bb76fa1a7e7dfb40f',
        '1dd0f0735cfc15fe42d4b5a138e4c9a4eb6f10d16f52d1b783efc757c88feb50',
        '1fea6361ef68c3b3eedf9779a7c3a363096e66cbc0dd5647bca428d8eccb8190',
        '20eea654ac9bef3fca6b15e06c7e6f5605ff1bfbc91c33e7feaf25053808c1ee',
        '20f68af669c24fa9e6cc8cf7302b22a0abee4ab63ce8784650005c66b724b616',
        '25383bcb5fb4d385bd5ff53126e5f33e7497a4860dcc66bf1decc4221ca6f1fa',
        '28148b2f34c50ec7e18f8bccf45b5be20ae3bd900658c76b82dce3e7ffd9eefd',
        '2d7ac589a92dbb930e0dfc087b99dd5e7a275e2d0b2d1655d42f2123fb41ad92',
        '2ec51e4cfa7c6812935bc6c66fa99f15628379bf001ebb3ca7d2401418bb96be',
        '2fdcec75a8998667177954460a37ba8c39f47d0f5545a71255dfb6a5362ec37d',
        '32e6b35f186c0750e8497748d209c91a5f89383474cc72cc891b570ce712df43',
        '33caba911af661640436e6288024649912a80f2a796ea2f121082abf7d76a4cf',
        '348c455618fb3006d844bf236a839b8c97fa86d0c123336b72559e826be3f343',
        '39f7b1c0cb4818895784addb167ed4ca91faa590c0daa0698d832b9303861f9d',
        '418c4a6b119c1423468a58a0d0fcd5c841be2bc8ce2bb3effae0138959d12817',
        '45dad5ffa31ee281544d414064c976470680c1394d346778ff4b1c974dab0f55',
        '48a354e4854dd8524543d769dc893336a505a2e6af2e44fbb5c254403ddd577a',
        '491d62089b2df21ea5f288f513516c4f7fce0aba97de06ceba15ae1ac73e0d15',
        '491e2cc95e2928f520e492bbd7b55f8283957fa46c85d944d1e029ddd26c2b5d',
        '4a5edd40baffdf5a71a63741003f03acac66cf0c9a5789824d72628b56cb2e7f',
        '4ad01685038523f0304041d809bf2c09e98747381074007ec48893a7962be295',
        '4af8f2f3205ae0dfa93cf51cf4f4b79b862a20b1038a880516c219dd0a91139a',
        '4c569e60d5bd74d3782547898f5b9cebcdb1f748f8cab5fb670846ff1d3de5c9',
        '4cd528f4c4c81bb49cfb36a214bd5c8d1a51c0b52fac07e27fdca945bf70e384',
        '4d1de5f71f3eaddda64a386b855bedd595cb0d2cd95eafcbeb5049bc8e12e7a4',
        '4d7dec2435d769fc8fe83489b7157ea96894e49d26408e8b57cf312e9637e4c6',
        '4e2d3671f3631180e1fa4e62810b60d4200b9fd21d265e624044514ccd54f031',
        '4e3f1c6f8c9f3eab92c3b52910c8a18ee677bb60b842e431ab7241b3d12f4fe4',
        '51d6f79663cb670ef20915c1ec976388680cbfffff3bafa968aa7f9c7e8dae6e',
        '520873372c9af2aa89ee5adb9c1259758ceea751604941953ed1d317d61bcad4',
        '5325f87c180a654d8d83bd1a157eebff8ce203ab6bff51f57e5ee7c856e0d0e9',
        '56a2d5bcb7d4aee390dd63c0783fadbfab358d5c42e1784d542101bf115c4e96',
        '5737d9129f76fe9ad9108503c744211df9202854b14ca0093909dd8e0ba7c343',
        '5bd929f89ca2fde3db531d3f6414fd447a0cbe99e334d64e5d7de5a180dbae06',
        '5d139d2909325f5c42558593f3c8d5b9407434e3c2adc2cbba5a7786b151899b',
        '5e731a98848a6525b08224c1bef33394a7beaa88cd41c7f9c32abd2ea4aecf5a',
        '6006c17d9170fff7e1dbe6fee18d9b46f4e752715ae45d7268564872ad6e66a7',
        '61b07a3fb1c9c1a21da0de5df7a067668fdf8d1c60643073ec1c21c4a804428b',
        '626d7cfaaf306b38590dc56d734384be6774bc0ab94dd9e0b2ecbf489910daf1',
        '683d123f615b7759d6e1f25ee57bc27d1196fa06576d479b3eaf60a976a087c0',
        '68fc1435aeab75b706237cba416971131461e97e4ffd5ae6b45afa796240f00b',
        '6d67bfd9fbd1d084fd613235a981a94da90204a697d900e9e1fa8425a134b1f8',
        '6d8b562d4bb52d03303a640eaf8b6c9d3103933150d207ba21ad5ed68c0f8e96',
        '6ea24a49662449294694b32434ade3dab00de46b72e179fd6b15b4e2c2e40f7c',
        '6eacfcce080bbbe946fdb27c354160f1ef1f7a2e9efd9203eca093ecda29e871',
        '6ee8e24e07dfe48e9bbaa7e3c3a6e3260e1dca82239d85f6437d55b02d018af2',
        '72b6c3054b1e6aa1bfee4a36958f68e0c4057c201379558ff02e059ebc48899f',
        '7628ec7c0f4379bdc82c203caaa4a657ae8124c843054546487c8d99947dcd6b',
        '790ad7e9d5ea6484030bd8f19bd2c1002824a1b96b987f538ff70ea3e00b516f',
        '79a1f3535643f6c85a93ee435024d93a3f4b7b71b4f022cf9430e6b893ada618',
        '7a7b7f4edb299968d599ed700ce193c9929c0b582348cc2b7f954a46349b4e03',
        '7afbe7be62461592e2d21122abc609fc29161a415dc698f03d3985d75603fe97',
        '7bfd2f6f9f18bb6c6ea668d27a4a7f850797eac19bf09a9d0bb4e3c969a765a0',
        '8359734699e2e3a72ce36c3c0a0df3f222f5501281e949d29ddafa3212ca5489',
        '8447b8b51e22675329741dd10aec16a1ded917503ac5a65302beddbfd99c338c',
        '87bba178c22353bb2c241638a91d9fe716ab2d294b606a52f3afa7eb787a1cf6',
        '87fd90829c5286541a73931ae89d9a419eb65033c0e2672af8ba87a8b1007c61',
        '8ba30dc0d2d31234db5dfb4d4ad1ad479f5482c7a9e27cb5ab703556892039b2',
        '8dadedd242a2d55a76951a507528df2497de8ca5a5e88a18ed0d6ef13bd5adc7',
        '91024fbf17159b4204b63d06835ab59a6015a806fea9cf492c531518fd8b2c3f',
        '91b0d673f75ba94e5e594abd4a0a55cad7d39bc0d5d8ceceb574219f92a6cfe8',
        '9c2a94235b4482521f49dbe5c0b1ed4f393d35727232a5027d3495980530e5b0',
        '9f533129b2d7ced8e6080b249e5982a4bd174a35d6f9f65463311eb78a305334',
        'a3ff4a2f6a7ca8ac57aaa7504c56254c2c5e28fcbf43841d4096da1a2959af7c',
        'a6a1d91fa5c0c21188725cbcb74edf97d0c86830e1330a1befc4c12d04b0c565',
        'a935abfcfc53df41f37093aed7cae39e37341851761efb6867a135721ed358b0',
        'a95d3cc31335f64c538202af686f51844b3a8406a6bc7eaa002082359f8fbbcd',
        'aa552f6a4f3a56a3029eb582d85b707965d6f96bc13a0e2c8b215b3997b5a415',
        'aaeb836e73a2ce8351a647c9a2b7a548ca13c62b259a3a6b6116f42afeedefcc',
        'ac654ea674763e17fc00c81849e8db04873c6c25df59dc14e27c97c0323854f2',
        'b2c3b84827fd89c1a13d252c1d5e0246966e2577d595623a5a30baefde0816d5',
        'b48bba83d1ca60bf50f85c7cd7a25044a43d357e4a2c1df56c0d5c8a54d4707f',
        'b4b4f23d29c894e1c944ac667cb15f6016a5ea3c02556b7527d25f5efb380028',
        'b61531f9ff3c6cdee23c8ec649229ca9532b52564e67271900d936bbda088f69',
        'b63afd75ea35bb03dcdcb2de7382b76fbac8e26a02a018d60e1a1dd977aaacbf',
        'b7f048a5f87a3a5c3ecad492d2758c83a2ef256ba1af175f1167fb89a7ab4bbf',
        'b8146d959bbfa7f4c15930b5912465a130368cf149b45d610f979324565d5182',
        'bf58a548347dddf80bce05b77c82f074de2e2d2750b4c907e347d3ab2d94e4d8',
        'bf7cdb3ce5f53152f8346441a7475ba7c63c6d93c30367b35bfa90b9c7302453',
        'c2e89d1b21abc089a439702e6689a054fe3239d257deae6c51f922c59714ed6a',
        'c3fa55011f73e2c2e00841b93c2eab1d1658b55995fdb33deaba7562c2fa2f0e',
        'c75c9fee3197967906352911f3be4c0b4fa72ba791d67f44dcba3637be12dd32',
        'ce31ccd34bef2c6845eba5b253c29915c3d7b78e43258601714a0f1489dc0fa4',
        'd782371467a5dc49145652cc9d3e71face92b3e19402db4e656646a3fbb81992',
        'd901a591709cf59f2966607a4a273fd795d1c451810daff678989b2cfc878827',
        'dbff0da43511d9b1982b67506d13ee89f7965d778ef4291f15fc7cf35d968e2e',
        'ddc42e2c47607cf829094869ce85fe1649ed5988fe0dc77059352dab0f924abd',
        'de1f810acc84b401fa538d990d6934111c3344016767a06cea570e44772fe459',
        'de8376985cb0baa4735f3e65d8977c17e6af506b05b045ef93fd2c6f9b803555',
        'df773f84558953511628163307b06163c080224795609a02dc82037a234b54f4',
        'e0f926a1983e63cec1418a4a56027af8cf5c447238346519985dc78f1ce5ad7f',
        'e2510fe1f3b544bac96439438dec9f2d021760576f7ac061a47702cc289183fd',
        'e3608f5ecbd660106589a6be381b6d71f6ee597c14ea540360721c7bef39eec4',
        'e5dffd73dbae3caa37656ef0c494c5ecc5bb753be2441c314f2734b49bd47c66',
        'e778f2e3b2b2674bde07be71ee99ce341977e16aef29b743b9275bab04439e2b',
        'ea1afc1319c035cd0ad2c537ebea05313c738c40776a6e4fcdaa91e3b244e0d5',
        'ed0a53a09740140fa23b3e625989dea42fc457051675dbd8bd7a098b4ce54930',
        'ed4065eab9e6f95d5ecf072626482850aa24c8496789ce1bf4932d46de67a71a',
        'ed5a154538564cf9d4ead26a2ec88276d9d13bb323e45790574961b52c867025',
        'ee9d0e66be4309a1820e0e41ad32e95172761d07e9477ecce1198c9e4fe23928',
        'eee670fa5bd1a9fd952e52d42bba7e7a98b2f2953b731de8c6e04fe3e8cf2145',
        'f6dd758962073414c54b6111380da3b2ebe034194a5e916680aa2e2830e64a1e',
        'f92b5a9d5cd277997f368a98eff5f8101cfd4fc9101a753d7b94f66a03dcd010',
        'fd21210ed979e0165f26a7b068a702e8285bd53671f47163b5e643d54edf4b2b',
        'ff8e14bdd30f747eed1e4a55f693bd398c0ee9d0b7d3d6ab8fea238de2a1cae2',
    }),
    'typst/manual/sections/02_hydrogen_facing_shell_tests.typ': frozenset({
        '00af502046ebe5de02e3b452b05998042d2932649f0c6920ddea1307aa3e0724',
        '01de6cac1322269cf7a3fc9573da8bee41f819c4deccf7e6fc058e28de78c6f6',
        '01f0a926357f015039d35cd97f115f997bdf8c4f01e417d092d251f278b01c65',
        '02c15eb75da31d728474a51bf21046f730a182ca9ecd0fa7377c581c5c2bf8f9',
        '036a35190cbf51a6c29dc6de3ef75e21b6cdb694afc8800a361e415c21dd7de8',
        '074f5db7faa407dd9137450dfe3481a0e5012c823a8504c057b8e1e71820c544',
        '08a00ed79e6744ca56d923597e0a0679b4fca04f9a03229fef78dd9a695f8ff8',
        '0920ca2ce455b6c70ebed3ac75192443e65f78b670160bebddeb1e9785be9619',
        '09605253c6e498c62bc98c0865874e30c2eeb893311db99a1c51548b67e25c41',
        '0a31d99df4738aa48eebdb71d45e0df47644e9ab29c5cf4d456c0adfbaefe61f',
        '0bdf589742a48cfc31b55f902fd19a504d8f2febb1d64f9ce42466987fcf7933',
        '0c6cd02dc99f8ac66ba10041c01e18a0ba3a2981b0bf853cfbd27b981d6e5dc1',
        '0c9d97c2a0e8e966cdb2dca28c0856dd26e735ba68ba3ad3144372673cbc6438',
        '0e8fe9b7af1c554a430d4c45d0c5061cdf1f559e45a3d3f4b10c868e1da1a0d6',
        '0ea0200ad6e337b1405458792b530763eabaeb40125248690f8033237c65fe9d',
        '0fe9a1cb39a612ab2bccb66db58566f748ce7c1f774a906884099568ff1821f0',
        '12bffe5abb2a1f62c94c5dacfd1789f564f7f487fb66774b1395ea1def3664e7',
        '12c8d66b3d938761ce9622e74f5dc45bb56e4f0a8f3aa22ce1a53196ce1f4f2b',
        '15ab54734ee62644a750ce6a9dc4209c1e1775a53959d06ea68cff1ce51cd9ae',
        '17c251d09dc694782c8a3cfc0e577a080f8b2548f75cca45ebf09324059591f4',
        '188663d1a557900a421958b084aeb2db2dd7712eedc9b81c76a469e53485ebae',
        '1952c00ff333e55f8b20851acf53ae371caa2f4b3f2bafb1ce4c0bd5150e39e7',
        '1a64187bae06bc02c183d10a80fc95256eb206397370fd73d8cc90dfcf7f47ee',
        '1ac8c780cbc1d57e0b391c6c750d0d709209be11d723c7b93dc2c9c3990fceda',
        '1b393f47d8b0d26edc4bc7b76a1dfedfd0a8656aa77ed1002d15fc1a92be2a7a',
        '1b41639a523a1dee20b564706ac6a92c1214117fdb3d1f7ea374754d8fa2da48',
        '1bd3450cec1c0ffdaac845acccecf85c89a779a4fee707fdaeb8c31f93aee0bb',
        '1e20afcd5160335e5e60ab666b7f5ed54d9ee5efea8b593ab4d0b0b33fac7f75',
        '1e68ed2bf5b3c7ef535778cc189de48d91a75d5b8ac5734a5d658e335ed46852',
        '1f00efec97e6035d079a8b50b73d93c70cd4bec00a2304ef8719bb4413d696ca',
        '1fe97ec1288ce25e2216aafb2d2f7530dd67c8e91610ca05b979922104b843bf',
        '226187fffbcae62aabc78dd3995b98dcb2f1a3fa23336e62d6e020cfa64293b6',
        '226fb0227b150f91dfe1f15ea18a54251514ecd203c37aec913843577cfcdbd2',
        '233f5b2bdbc0c24957e4314319494bd24da8b2e2dcb59ecb70e829da5d098a5e',
        '255f68afe94eb47d6881fa48463b1c81544bc48c17883875caf71006497373eb',
        '256e35199ffa28aa89d27df77b794465e4e3df6329336daf00099ab0d147c413',
        '26a7eaf5bed1d3aea800760e68d949deb401fdae53a1218f1ec8ab737684abdd',
        '277ab732f59ef05ea3fd0168cf368a0d3b82272ef52759cf2f6495c3d85e821e',
        '2b02d8ba472ef1ee61e9c4080b4dffdbd9667686aa1d21c80cba9359cbada7f5',
        '2b691d02464140fe11408b38270bfb4dfa1136d89effe54d3ed3806e05dba642',
        '2c3c41685c2bd1a44921241517328e27b27262bed4e140ea45053b6f09da8ee8',
        '2c891211bff0cb930aede4076f22e628ed90bf016e708b233cf4ec9697964758',
        '2d7ac589a92dbb930e0dfc087b99dd5e7a275e2d0b2d1655d42f2123fb41ad92',
        '2d8b2ee234f7c23f40d6978f541c7a6a1bb4f43177ec6ef2465c7e709069d7fa',
        '2dd066421424d217f844d4c12d87eac83f24dec73480f09b367681033f0fd190',
        '2efb1c6011f960a6aadb444d36f2607f10a4ca29465cd118d662d43f322054a7',
        '314564e803625cb86b5ccd2cc62f3308d7859cdb4c74b13c321d30d2efa9ba55',
        '324975c09310aa2e94445b281b1a17d6aede6dfc845e704b3997ed98329af947',
        '32fcf35835da4c694a25e6b80ea9b8cc9dcb6c1a35d1e02802bfea5d0cbc679f',
        '334a701d57c28c197cb4b11cca4677e2e7135dbf157eba33e9d31e921cb38f03',
        '33d6354a109f8cc6ba286b078d29f67c60411ced62ca14231468a498b9f23d00',
        '35f4dba0143a46f5453e6417e6b4d0bdcda2551876680126ff9dd96727d9fdfc',
        '36465a3ed966188a56ed820cdef3a90398ce7614dc01f93c560c066c7bf98eef',
        '365f9366d1f02b2f2739bea262d92b246cfcd1251745d3c2c488c307849f8eea',
        '384655205898b18582baf00dd67925e71bf67bf221bd29d7ae14c325fb78bdbf',
        '386eb2b7aa477e07cf8548b1a6e326d2ed4958aee471ec9e966f162af2514787',
        '3938b6496d1fef0de3a0758de698d283e8dd526da7782855f25b29aac6ff4bd3',
        '39782c82edac080fdf6ee268bc705a8586376e9817239d653e07805e7145bcc4',
        '39eb3e1b1105ebd563af3e8050911071a114d25a26d279758796d5f4f4ed0043',
        '39f7b1c0cb4818895784addb167ed4ca91faa590c0daa0698d832b9303861f9d',
        '3a8e244a1d7ff9598e2130c9fa51b1586ca60e59cf8a981ae197975726af9ba0',
        '3ae3431ebbf5cb1c73bd099b52f0ef3027db5508ffef01c8cbe0b712e3638d2b',
        '3bca784f9892e2207c0f7e5589bc8dc72704d2564405eab2871ef6ef29fb9887',
        '3c2fdf6ccc7e415ce2ee844e432c7aa4ab9b44297f293f4151939e07af9fd931',
        '3ef87291e8e738f5b7d3be802c2fcb72fa8cab055a0cba7d17872c178ccadb03',
        '40955a9b98c072d8e7a67934d5f9bd2c236c984c6569343b77c3127b7871ad4f',
        '40a430484485e28c502cc69cc9bb059c23f16d565ce89c2e57aa3f02eeadb376',
        '40c56f82d2409c8a6bdb79641e10ea9615c2caed9b20e1c5965c9c06faae41a8',
        '42724af70a8c1fea9978b50a26a5fa39ca3e8adf2b0b83f6a5d54c7450579d98',
        '43246880e9eeea1408e1c6fc0a819d2619475791d60d83504e172d8957b94042',
        '43614376a904b1eff80589b1da457d23b4801b6534127316806a846d3a170c2f',
        '44e9c27ab4cc6b9624a1d6eb29fb29f4528f8ea295fbb5c6ccecb6a47f5887b3',
        '4b3b35bde0d1022938c08bce9a2dccfc75660bdc1e7ae2da3d49d04c220a1f96',
        '4b44d8535ade1ecd20b9b9a9f439634924c3eee8ac5fa2ebf665ae5dedbafdb5',
        '4b742a1402b474e837352853db0b5ee11e8e0d32ecd58c28f6a00563b988b92a',
        '4c1b091ec80924d594f3b17b871af7394799107636fc83eb47e1ba7804551b42',
        '4e7a0f1728b94607ac3c55d92147b51bd2f64dac442571d189dfc021c9ade5b0',
        '4fb51927170ca4aed4aaccf9eb5882abad80293641975b32242ab135a8382d54',
        '504d2ca3661a2a481a0ccb7f87293019445103a467a881ed874373032bcc9785',
        '508887898dbde5cb62e16938b4bf9943ff31ac33254bf993332934c9f69f5230',
        '52aefc2c825d5adc501db7604b6afab8a1686e1a49d1607e6bb8d53c4da83691',
        '52bcf640c3b63850f3081a4928bd8c9d19aecc3b7111e7feea90d46804abc8d7',
        '53601b79d5d118b4dc875c741f66ad8aba44786c250ba2f7ab643649c6e54bcf',
        '560ead087be48e63b45ac328a7ad7e6d32cf62e53d852f531e02a69c9d135b15',
        '56baa6d7f7bc2b48a37fa7bd99cf671e82e9c9012aef88e145f47a751a6d22fa',
        '574f4f9612723672b4dd524d21083af9ddf59761df38d4edc99d27b9abb2d003',
        '584c99fd70a67dc8e65877cde7568bd61867df10f531a7ef0d6f56f74ef6ac9a',
        '5964878d2917d63b708816bbd31c060fa3b71f60d971573b691f2b7d8640e49f',
        '598992f348f1249948f25c639ab03ca8ddcf100379de3093ebcfa24b3a8b9303',
        '5a0a2a48d07551b1172e1ab5b5c7ec10bf4221f467b2d0f0eb032bf65d12bc1e',
        '5d18e5a01ba481115b500b828859316cf6ef0bd49cc9a6bb0dc836ec597deef7',
        '5f0e1c29b0575b7177d47ec7d08550adb6771dbda694add9bc7a4455bf115979',
        '6041bbd14038589d996fa5c28e28a70abceef137ef2bda1dbf1d58b70cd4b14d',
        '63a7ff79351f877c5edd8af9300769e8ad9bcb7d9b5a2198e94a798bddd5fbfa',
        '63d62aa85dc5bb877492757189073f4d3e564de154dd34b04e9eac948f3dfee7',
        '641711b1f16dcff17c4ba25e778f56d0d9906fb75da68cf21058a0a57498655e',
        '66e9aea225e2a249a1cd15ce1d1472bb3a651a3eb142ecca8d7f0a01da3af7a3',
        '687767b7584acc9a16d61532ebbed228b4d0217b3cbf8fe86ef56f780c00486f',
        '6bf1a82212bc5a0c25c787f565d09099f90e17624871471d00828e00694f1e6b',
        '6c43716f0def5943ef4d111ea1cad44ccc2b0a57ca5ed35bb94ebce63ef410ba',
        '6db7059ff2035c1c41fe64201198ff7109b2ca4d80f0d427d24980eb5df434fa',
        '6e6b70c21880a2fb45136dd8e75dc921f38d460e655fd6e66833282e90c141c0',
        '6ef161d404f5638321cb69bd374342d1c3451797885ceb469f050cc8cf4b1de7',
        '701952f3fcf46e7afba754ccf47d33e54eab5ea4aeb1f6cea3dc543fd34aaa48',
        '7097ecd0c7baa9694424f0b4b723bb20c204c4229f58619eebfb24a141b8d8f6',
        '714de1c125e742f7588864b85d4ed28013aa4a6c6d2302175caea351064c193d',
        '71c7edf01a05970c0b3e4acfb4b669b34be614a3dc29d8a1bdf810230566b61b',
        '71e4a014f62c4dae04fd656c4e6c1316d1ae4b77204e8c362f28e27817119bcb',
        '7254ae99e73fd662afb5f6e0148957840f06673c74175c33bf83658d79cdf869',
        '73d33db66a21d6a3785271c07b11501969831b8b9ca846618d028a54b2e48b71',
        '74563f63324c5fd2971f13f73545e7b0c13b432baf723cef55a095ec442ffaed',
        '7489c84dba8dadb731d62df202925b48634778f2cbc11be3393164a03b722d8b',
        '750a3664d6b6f965032e4ca299b93a3b3a086074aea60ed44efd0c59a51ac3be',
        '761187a1d70229e07c4b96e5ab06aaffdd7150c2b46eb6c7e6edc9ccdc828f7a',
        '785d78db0e1e58dbf70733e5c3eff71cd5cae318855ca964257c2150fad54420',
        '790ad7e9d5ea6484030bd8f19bd2c1002824a1b96b987f538ff70ea3e00b516f',
        '79a1f3535643f6c85a93ee435024d93a3f4b7b71b4f022cf9430e6b893ada618',
        '7da15309ec5b44a1c096f88a5488dd954ef967eab6cfb7d314a2b2306dce3bfc',
        '7e761eeccc9ba903c44394bdae76308ee7b6c559582c5abc5854e706b5052c68',
        '7f50a053d1715af21400125e169d8d0118f6275a0e0f1080668e41f7b806f479',
        '7fa29b4cc8e24cec56c8bd205970adb041f2cfd807cf2e3f0c026b9bcdcb0acf',
        '8038c26a1d42c3370ce471ade2c73263e90a131a77d15b5e5f14d2d0e860b57e',
        '81a83a32e33f5404ca0d55170524a03bb3810aefcf1d85c69d724b1c72fd2b7e',
        '825822db40f2a867d56fd554bd31bf56c3a43f77a982e58420d19336cc2d37a5',
        '82cfe11c6679e8cc50b76bb7e7fc86a11ccb558c8b23a5001b12e4699af79bd9',
        '837ccdced44cf4f19068450f24f10acef25c7a96ecae13d13eed524ff4a0ac27',
        '842091c98c758911c0f23e31d6e0520ac1f31e3f8e7a8ef3fcce26e7a9153270',
        '842de702e78f2333bbafec8d5f46b2940c8f6476737678175d200764e41b7381',
        '846403558b22ebecff704b51c5ac184706c7ef8db1383329d0a3306dc45c0810',
        '854f591b4580985aa063de83a413808f9b6f75d5a3c3bbd7e1d2c2cc890030be',
        '86f08cbb4e94d7caf568102dc3999d5bad2c3a22c9af461ae867b5efcc7b541e',
        '870699b195a2ed893184fed39d6d313d6cbf0e0f2a57456ee36093de23db3021',
        '8770477d4f422f6dd4e9e1ff4e6c959baa0515795a932fdff199024b7206538c',
        '88318501b4bdb40c0caa109ed714abe2b762f5b93ad65fd4d3571ba0bdf8cdee',
        '89c390c7492cca7f9a4a59adb9a84802b507bf97a2ad9d0d96b7312a649872cc',
        '8a1f0f0a95ed001cd638a45dd9b69fa02f1f79f2f83b821aab4f66d97db17443',
        '8a66a74e69d49e7d45e886db6d4f53b443f15218b389cbe69e1bb910c0f25d36',
        '8aadcc6691756b0cadbe45664bd0f3957591596de85dcc0cdab74927a1ccf127',
        '8ac7666e81f3d57782b182678e11624d615d4a484d7dd7bb5d08c7138264b43f',
        '8b3adcfc39bf25470110b86de9400f3d621d1105bf39fd40ffd42e40e780ef58',
        '8b553a893a1de80288b257bee8ec88fc007e30f4af49fb7c4b3e491a00333f9a',
        '8ba30dc0d2d31234db5dfb4d4ad1ad479f5482c7a9e27cb5ab703556892039b2',
        '8cb676399db0c5320d2790a1677e20ca9ed98abdccc0899d9d0c8dbd8e680b9b',
        '8f0390cc7eca0bdf9e9970325aca795118d044913f55810dae4d155da84f5015',
        '915714563cac7686e5858f8b6b38c0343fa5fb63f4b51b7e056e4338d2700485',
        '92f564d9334ccdd08cb96065f63af05146352a81791d8a482529717e6b313f8e',
        '9319552229cc6383d90d8e9dd7fc5182ef040d9c707dd7ea7a409a8398192e50',
        '9366daaec83cc62f7a4b5732ec457c5224d6d3616b3315dae31855a273f5154b',
        '95a646675208f15c6165f556d8f7f05b8d3cc85ac84e929bb80c81ad907abce0',
        '960fc9e328a81efddeb60c16a22f433074f06232ed27d635a024a9e41f19ba78',
        '9694fb660496a3afa174b8a7182489de23b604533ad0a77e7650b0a19a9de4ff',
        '969a69b460651fc576ad2be3a697a430d8c265ffaecd91c7c3aa17df8eabbb1f',
        '97622d5b27313f30ec37a73e9e81e6c830b7d75efb49996d3280a8f0b93efd33',
        '98f17ca25404f4177427b54fc8f101d0d64f7bd0af4537caac6632f6a1155c3f',
        '9b6d019cd5bec2c85ec6a9b9a58a6a010fada06d3fffb09a4876fb8b6d30ac17',
        '9b84abd63f66b1f4f4419ce9521378a7dbd0a0104d6f78a0bc3d14ff794d6ef0',
        '9bf77a4eac3589fb1909d4c288f6ecd3ce0168dbf3ef439c050a74504434448a',
        '9c2a94235b4482521f49dbe5c0b1ed4f393d35727232a5027d3495980530e5b0',
        '9cda6859794134d56ebe87d71b97605d32b26c7bc99591c045e582369881b8e5',
        '9d30d94c661a832886c64c1005267df1b1432676d65bc762652995b9bf2bde83',
        '9de056e842248dfc938a66fae2d678b55b1e5a8c81e5e40062f419fadb2dc4ca',
        '9df170f481feb1a10f8315460f261dd249a375d631b9407ff184272b97bd91e3',
        '9f533129b2d7ced8e6080b249e5982a4bd174a35d6f9f65463311eb78a305334',
        '9fd23d67fe534a27f91526ddab6f78db5b38643e10c77530d81df3008d7e6b39',
        'a0ab45f79b4a2160890efa5c3d683a6ec9f712c12120e7d82b079d05c4ef5e5d',
        'a0e225d710ed225479a3194e358bc3dcc2c22713c3b2446afd9dd931926b0aef',
        'a2d0d3ca6555f8bddf11bffdf923a90f473544fd4fb67735fdabf2c59dec4062',
        'a32b29d4c03d36f20af5e6c8e792c1ce7841760095426c26bd3a0d679e4fd3bc',
        'a4907be387e93fa83fac7ac821491a15e393f963d01f5243b17199df9b44299e',
        'a55442fdf681009a66fe75b12360fd35c7b569d056b5887d7b35dbeb0c81d4cd',
        'a5e2c36f89d522e2787501ed7b4f181dd5e910ad37c762b4ed017b9835e65e7f',
        'a63f13397c436076bfeabac99ccb28c30f39eeda238202abaf07fe6b723d917f',
        'a684e6fd2b89483c09010995275cf76a3ec86347e576e14c2ae6cb7137811ae4',
        'a6a1d91fa5c0c21188725cbcb74edf97d0c86830e1330a1befc4c12d04b0c565',
        'a849dd1edf99a755cfd7c432de77a09a821b7eb4a6defc9af92c67a1c792bafd',
        'a8812423e49e40da9053c991a6b4d6c9ccd40ae9662dc6b0d8d46abe22f96d28',
        'aa0595a5e5222e365aaa5c94e6ac71010a11d6a00980973957fc48ab2868c14d',
        'aa4718c326a1275f6ace6e95fd3d60a7337071941f3d71a5cd5139b7a801c689',
        'aa552f6a4f3a56a3029eb582d85b707965d6f96bc13a0e2c8b215b3997b5a415',
        'ac3b4273bd5201470c0916cb8ddfaa890106c0c12e6e77c1b61e0009bbf01855',
        'acd257a79d36dd4944ea8dc10c14d39ce5166d07c98ccea482205ca4f946dedc',
        'ada23d5703ba1287756a9afe85b89b0a60f6ece4b0803ecf4ebaaa5b280c79b7',
        'ae9ce2aa815e13ab348f9d67eb934a07a2d11b64a16a74e1679120f7047eb23a',
        'aeff216eeb3cedc88ad9972a5fcd442ff29f472683f3caec40f198b281eaee0d',
        'afb0231c92c6c509da4c1b8392cef95a45dbd2202dace54a7e755d3a14e1573f',
        'affbf731bf5fe0b537d8a008d8580bcade361d91468c7e9d62ba1483d07d9921',
        'b14d4424f04ecba9e6bce6495818ef947b2ea00269c7b005d63920069d189cb0',
        'b1aed52b39a35bb250f25200e8f88b916a9e7f39bfc4e2fa2f9994f892440f18',
        'b3a99e766528a4efb694de1a19d9193aa07e8a38bc1a3c5845cf8930dc21ce26',
        'b3c7c99b3542ef079e67bf98f6b99adc49ae4e54ab29a0a3bd862b55d5006598',
        'b4525a91997b274809d7f51a1728489a11698cc462a19dddf4293faea1e1cb51',
        'b5182671cbb289adba0cc3b509fd9fc1c22efee87ab82e4ce8fbeb5fdc4ace2a',
        'b5214986536d64bb58e8dc1bbfd2dd3799a82bad0a4714e7253774ba8735b61f',
        'b866ac4d2f4db05ecd2b72ff3c32a8babe6eb54d20d307477547844758792656',
        'ba1db81cd860374fa2f7f354855ddf807f6e86ce3f082f49035ba0215ed91410',
        'bcc76178c89abb97b8bce0cb323bf8fcf9bc40cfe14901e5f07dd678aa682dcd',
        'bdc00d66a37d83b6c83ed30caab602672790e19594b1ca83cc2e049792720bbb',
        'bee158d2f97a7d6058249a22151952212fd8560c9d8f187f09d95ecb7c370359',
        'bf9d00a39e87bd7cbf033375dadb0a9daf191fe460921ea078b51b5a5ab8e480',
        'c00cddf97a3e7724d1810150bf57bb9c9af886ebb7adb4a78deff8738dcbc70e',
        'c0bbc3c47c70c6945ebf145bce625deb1aa845590bc62326eeca968ace5874d5',
        'c0ef580b23357e808c39528f7cc37a1484e30c6a3d4522afbe4dbe4929ac27c2',
        'c34133ff499855f3bf02e9ec5dca6574c74169e9e052715b91d73cd87f9fc14f',
        'c3fa55011f73e2c2e00841b93c2eab1d1658b55995fdb33deaba7562c2fa2f0e',
        'c469c031552e556e6db0eb9dee8c135d1e3d5f85974d45d3a381bcef2c9bd8bc',
        'c46e0e9eab70719f7aa45a5a83b24d3abdc1d698a7af3aa4b497bf2ba1628e6d',
        'c4d79a0adbf185c68b5c16db267d523ac6ef723a351cea062b9d1da04519bd14',
        'c561daadd33275ac6260150a736bbf13e8699085c5faeae70a319c5b83b0dfaf',
        'c5906680c978de24e15f2a292dc25244e8106a87a1ae3204aa73b5fecf8a1dd5',
        'c656f67f523d031aa9598a0d94d951358dfe39699e2b3519165d6e2e64fba366',
        'c6b03154c18085324433076f89d0424457f63869835b13173d9ae8c1bde6b284',
        'c70191a166a275f362625ccae647b2a88613edcb2541d1cab8bb1b53f8e2f675',
        'c75c3cf18bf0baa8b999bb10e96085b210307f7c97671eb194ec550f847a1578',
        'c88f5393ab460f751eefc375c3ddef22da429c200f1dfbfe55d107960b047618',
        'c9d6f092f3e0ec095ded523aae68314b0db2a9ac8f6355ccb60103a1d09b1ff5',
        'cd67154c5e30a4aea7f2a107c4ebc6d9c12cf48879f060aae4dc2853dfea09b2',
        'cdb5a51507675f0b17610bb4d026d9bafe1504f36f5107651054a2df512a1b82',
        'ce31ccd34bef2c6845eba5b253c29915c3d7b78e43258601714a0f1489dc0fa4',
        'cf16106e99bf20073c05778a7863799a0240f657b3864495469498b3d5379d0e',
        'd2fc15132a37156d34825dd1ffbaf2958850ebf222e39001cf60fef057ff73fa',
        'd341386e16381b81dd35462c17726c6f9a64f23afd2f61ff108dbd8b18ec87e4',
        'd3507ed5011b61262750b1bb8ee7d4fdbde566eed0f99bced5aa148aeba2302e',
        'd4ce40e11d44e5d37263464a0d80476e935ad93687d53da5ce3b31b9408af79b',
        'd57a0fb620f6cdb5ebc2a0494f3bf0d7f65c55eec3d8cdbd43eb81eadbc17f36',
        'd5ec26a0c46fd8d462541c1f216a6918b620cea23ad85127dc57b85820681352',
        'd5f35eab1f5c1181fd87d69df84a76e9db3d7505b1b026299f5144c96ccc2b26',
        'd60df62948b2bf0d5438ba457db361f4f5f7a3201b4ce05b142725fc7b5365ad',
        'd6cd5708ff061a567d95e3cc8bcd0247d8d3920e58fe5792fd20b88999feec6c',
        'd7b7dff6b508f136656b708ebaa441e20e5db09080152812be3a709c9287d8fe',
        'd94f8abff49526be7c941d31c8193715988c7cd872518f999a8c7e783ba03732',
        'd9d68ad492fd6baa59616df0d7db65d57b9af1e21e4a3504720167ec17b9a598',
        'da46f28801147d04cef0565ded2253444d795971d59774c26f34f0d44c5773d6',
        'da586406680e774ab5349bec387699d858497d17abb5437b4d8dedd3e94d7052',
        'da5dfbf009a25a72f7648359191cc1bdca45a6e4711f1ea82ffd05a2dea3aa38',
        'da8c4095ff2a5a34adf28dec3e6e24bdcb04a208abf9c9c1d50442167e291490',
        'db3267c46bb2a3c577dec2f927383064d422d5278737f0b594e573f0c2820897',
        'db7acbb4bcfd180bde7d83c35121d1eaf43cde61f19b6ad0268e363f5797eded',
        'dbe3ed3595e82af69475528b41582592b08d919e687f9aed4ab8e249f6f9ac66',
        'dbff0da43511d9b1982b67506d13ee89f7965d778ef4291f15fc7cf35d968e2e',
        'ddc42e2c47607cf829094869ce85fe1649ed5988fe0dc77059352dab0f924abd',
        'dec9707358bc25983c95c086155119e162cca9d33e545a41e45d39564fe3ffcc',
        'dfd22e38200a678706b4e11e7647466af5254bbcaafb9625f620105b24b7202f',
        'e115d67913ebe4e6734d3905e5593af67e2c6848ad74b7f383106479afe0d9ea',
        'e1a23decd922f59acb635adda6a714b679ec836b7d208930c58f904e0010bb4a',
        'e2510fe1f3b544bac96439438dec9f2d021760576f7ac061a47702cc289183fd',
        'e279ad298acd293845345c0164554d65d83f8b6a4f8af073d3173c8762c64922',
        'e37894fbd1016a4c4ac74f4aee7b9b18e6b2cbde695c3bba49dfb2999dda5c38',
        'e3ae2d90ed1e26e30c285fbd2497f49cfb86c3f32cf5e6265b9e99b32a02c8e5',
        'e77e24aec2e54076302a3f96350c07f84948155f04cc4d9c98e8dc313d7fc354',
        'e7eb72d49d96c7c7d3a459ccc09d48c53a2a6610c312c376e4b3e1d487ecf79b',
        'e94c25dd010fdce01605991184483ec5f2efcb20d4667fd420dd06b7b182ded8',
        'e971603f0f13c6ea958ddb6fa2fc87cf887cd0ff4e87215a4d8a6b81e6f6cd66',
        'e9785f953bbadc797ca6038639824c113d9d17ab950941b1156ab62d163fbdc6',
        'eabe84386caa34455ed6271dbb46c5bea3ed203a882f0a9188e9ae8bfb514cc9',
        'ec243440ddf6a71caf56128cafdb2b607064184ceb59e5d0beb5d3bcecdada60',
        'ec6a199fd053389d072eab3bdd2447413b98ac03c8f0b38c90622000f6a82d7b',
        'ee2260796da8b7a560e0d92b78024e129caa4a7991a49bf87a1bd9a63575c1d9',
        'eecb655933532bb47554ff05abeddd4285549dce3d050bf8ebb5c6ffba3a8520',
        'eed1ef6da1a00bcd6dda6b403da4cdeb319c42218e8c089d63a54cee4411ffb7',
        'eed5bce5bb25035b59b9036ecf97d2ec4292aa786e168f8c238dfcc4cf6c4d40',
        'eef9992e3a1c2caea52353264c3131c6da2d86d4d1ad57ec32d3e25ee88919d5',
        'efac4b2cef970344f81d935b41a766762fc1ca0ecc50abb2600df9db01b4bc53',
        'f0a1b203199b6025081016a3252c926a3d55800059e4bb778a270b517ce45d83',
        'f285dae9437297349135f2808074ea134ae96959f4e43f2d07831d3d1c8cf652',
        'f475d03adb4a698c2f8bef1d266b0248ef3d07ad8b6af1313a2db714fa51766b',
        'f4ff7fc0814f01166e3f931b5acae8c7dd6969e2a1bbf9beaa7358546d033964',
        'f78dc34bfd6679db1db0f9d39f6e2443b138830f8e482a26b785a9d7ce2d25b5',
        'f7fd53ba2a7e93a7430fd8b192eb5c43deb9e23518ff0bcb907a03010e249624',
        'f90f9f6db8c7c45abc21cda1f96be1c77f12d3ea8da71fe7ad70b01766473977',
        'fa60bd4cd5751059b4b079e376d01a09876c800e4ba641ce91275fc59b178c19',
        'faef951fb48fda288cda94bddfc6cc1f3936d83e4479644f38ed5cc18b75f20d',
        'fca022973a018cf58c9928b4b8304f45ddc780b2a125c01e5c2446a624d9d4d7',
        'fd86bfd136f1604ea522c92b3fdbb9642650c41a2f11ec0c5c12907f1e080c0e',
        'fe3430bf97fedd6b93581583f04473690c4415d2009945641efff10a91bb5ecf',
        'fe681153c061b039e8b594641b4c8321927bc389ed3c766dcc47b30cde4de23b',
        'ffeaa7b36c9c30741d877d8ff08b1517ceedcafc9a3020af701c19b3f0b2c49b',
    }),
    'typst/manual/sections/02_mapping_error.typ': frozenset({
        '02c15eb75da31d728474a51bf21046f730a182ca9ecd0fa7377c581c5c2bf8f9',
        '04dd3f652d45a2d6f5c16db365e44cc7809c788716d9fb89038ba9e1aec72b3e',
        '06ed58fe710d24a66556f95582c23d3468f767f73de7678de42660570c84cd42',
        '32ae4f716d5451ee909174339bb4abb7b609267b5779f126442ab36c435ba1cc',
        '4cd528f4c4c81bb49cfb36a214bd5c8d1a51c0b52fac07e27fdca945bf70e384',
        '889e3b44d70f831be9d245d741e2194f9e60fe7a6ce3a291e5e76e0f4fa7eefe',
        '8c9148e6a2f9322f36a6b3ad796b119e219aa0d50a907e309da73679cf7a8c15',
        '9c2a94235b4482521f49dbe5c0b1ed4f393d35727232a5027d3495980530e5b0',
        'd425ea238deecd7fa217fd4b3723c4495dd78a06ffb453d5fa20c3a0454ec5bf',
        'd753c68a74d9e6b8dc3ff2995c8de3a3a2d6c04693789e20fd89547714f0b585',
        'de50c93dba94d220a3db10497bc6e20a2321c2f74489da98b510bcb0a536522e',
    }),
    'typst/manual/sections/03_short_window_rcd_shedding_fixtures.typ': frozenset({
        '074f5db7faa407dd9137450dfe3481a0e5012c823a8504c057b8e1e71820c544',
        '0dfe928ea827be46ec406e3735eca8de0ce0ecf2d38129bb9b358beeb70df130',
        '0f41d1f6a3b485e7cb0d8c1ceab5f875cef2dba77153160a147206ebb7a62cbe',
        '14694f97a5c19197d222f42551a187c48b8e1d5e64be47ef7fa9a8816b0e5728',
        '14b6143c4e18bc0dddbc6e08eb377f7616aa407459e65324eef146d21b99f995',
        '218ba31dd17c99271e1a81e6e6bbd9c481e1bc1f1f818a1832589899ee4d3a02',
        '246668d9285ecff6cc300074b8f9e1372d91347239a98cc0a0eaf96c612ef812',
        '28029b152c9f4f27df47be82e9f8cb5b1f6207035f3fb6ec44dba7490155b33c',
        '2a2b0b1b051972593711789a5a3b81edb1dde5417aeec0540edc7cbd14362870',
        '2c14e41105e4e703e3c4d8e8723e4adaf63ba3e8fadc62e8cb2e8828fe3355e0',
        '2c5459dd1beef0c36ffc3b39a9f030f5d0d56591ade121a1470b4afed486c2e6',
        '2d7ac589a92dbb930e0dfc087b99dd5e7a275e2d0b2d1655d42f2123fb41ad92',
        '316875780b6e660a2803496bdfa6b5167986bb9ea9e3c374a7486afc284d0ba3',
        '3787047d3e517984a03fe3c26f0644e3a3c042979f18fd1afd596c50fd8fb310',
        '3c543c26fd3ff756e39352de0839878b1e229b248451e902d24ca8af3283776c',
        '40955a9b98c072d8e7a67934d5f9bd2c236c984c6569343b77c3127b7871ad4f',
        '426c7520a8c3752a96471b157046d04cb66a9d35aaeacb90d8a64c32e8cd98bf',
        '476e8c4cbfc49f13d529f0b22570cc72fbf26dc18869f34befb02002bfff2f58',
        '4b44d8535ade1ecd20b9b9a9f439634924c3eee8ac5fa2ebf665ae5dedbafdb5',
        '4b77e58652399cdf314349fce2f1a409894bf1a28b6a050f64545fbc05efec71',
        '4d4e0969ab17c5077f30bc5c8fd1a9c784562537d80f786d47492aa7264a6943',
        '575bb15abb52eaa4ab7640d7a9cfdb9464c055a48fe8d942e06f392b322b396d',
        '5a590b1dee53874c9745e0b78005970c08908b34ebd824d8fe427c7b185d3677',
        '5bd929f89ca2fde3db531d3f6414fd447a0cbe99e334d64e5d7de5a180dbae06',
        '5beb0c399481e18a90fa20740c6991855419de52f5aa1ef6ed5477306461c243',
        '5bf57c9e8515640edf4ae947e82a40b16173d718f184681299d12a19a43561d8',
        '5c0a00a9b620194cb1e8e50db35b7c7e47cc1a7650ed28b3b67f7d3e1351e9fe',
        '5f31edb94a1cfb49d9125c703cad17bce37b877d53b04019f48cec18e8f42268',
        '65fd33e59ce6126e7de8e9ad81c9887fc0fbc60b4e0f9ce3a0aa1b1a996c7af1',
        '66a06a68a4867170b63dcdef5b0aa1e4faec0fd49827b18664db335a750bca5c',
        '7fd04a3f0023c373023ddb99dcae67f6065a8a32f8c27479035c4fdc7cdcb282',
        '80a216e5a5bcc7cc13d963dbd235338742334389ca9fc4fbb8f1bfc9f4292bc8',
        '8a2815385173a57d94aae52c7f3bfe5a85e09dd27681848f0c07fa58a868b2c4',
        '8ba30dc0d2d31234db5dfb4d4ad1ad479f5482c7a9e27cb5ab703556892039b2',
        '907ac973b9c5f04cd962105e04b27ac8a668e1adb05dcf0044723b0846e3ee32',
        '91b0d673f75ba94e5e594abd4a0a55cad7d39bc0d5d8ceceb574219f92a6cfe8',
        '968d3e2717f3c0f41ac0086c6cec5caf14e0cc7731f69a3c2e98d621049b49f1',
        'a1d0fd223de3023752521b0bf237ca0f317c52f6681a8ebcb25cbfeeba37e33d',
        'a7d8a6a9df8631e1dfa34ab7779b80d77e3dfa5a12afaa5a4b95a10b2f571860',
        'af6ae3f0f8e994fc3bf716e2cda7a2c22d957052bdca9fbcd89bb361f04dd655',
        'b61531f9ff3c6cdee23c8ec649229ca9532b52564e67271900d936bbda088f69',
        'bc023e67814a76f63afe596310ab36587d292e60833d777f1c225cb5faa5f6f3',
        'bc0c1f7d10f4b6717c2e3b0ae8521933c3a15d569049466c3b6e17841cf1b956',
        'bf9d450e769a65f4955627c5d8544e614834b3ec768bdc210f3e75960f87b0f7',
        'ca6b294a5003e661ee14c4c24e866f6d37c5a4df59f6dd39acb30a9da6704411',
        'd29d4127302afe9403f44878b997f22004b028de1724ad0944464b2c90c3fb9c',
        'd5f35eab1f5c1181fd87d69df84a76e9db3d7505b1b026299f5144c96ccc2b26',
        'daa86b6c5f3c1f4ecc07c37faa4f7699d2031c958154b4b4169878b7a205cefd',
        'dbff0da43511d9b1982b67506d13ee89f7965d778ef4291f15fc7cf35d968e2e',
        'de167f40c1bc4184938a46fda5d38173b17f69a2dcbf4557dddd04e520e70043',
        'e115d67913ebe4e6734d3905e5593af67e2c6848ad74b7f383106479afe0d9ea',
        'e2510fe1f3b544bac96439438dec9f2d021760576f7ac061a47702cc289183fd',
        'e26b3ef1ff1c0b84bfe8c438b3665fd387172ac99aa4f35da37721a4874a8bad',
        'ecfd0f6b3d4c77d0f75fb9ceeade496d6d638aeb5a579d1c19aa2fa9d973ecc2',
        'f1cf91ffa85f6951bd37f5becdb28c3b6b1952d231fc8d712a39cd34052b09e0',
        'f3bdf7d3741f2eba50cedf9b8e08ae0d1b63809ca80d3ac5e8eb7000aa3886d9',
        'f4ff7fc0814f01166e3f931b5acae8c7dd6969e2a1bbf9beaa7358546d033964',
        'faf770ef4fc082518f3753e4933a604f94028f033e0f6528d6731e9a1ac2e89d',
    }),
    'typst/manual/sections/03_temporal_observation.typ': frozenset({
        '00f969d962fccefd30e6ee48ae30ecd5fb22f7eee4da6513cdae2062c62266fc',
        '1807ac3b82953013cc294c56f2572db1d7c755e76a71b4ab6cb274a999061210',
        '22c6e9e35d03969de2cb4679f615f8335904612325759fe95dc6ae550e709726',
        '28da2a291b7225a88f894bc4790c0dda2f9f395ddfd36af391c29a1d6ea662e0',
        '2cd5178c5fc2caf62c17b6ea1279a5e6b8b073ed0c8bf17bea79df5df40b3f80',
        '2eb62cc74a4b8b571469ceec59e59b2ee5c1ebb4003feb84507ef092fb9ddce3',
        '3d1ecb948b5c7ae81b9725e000fd5c30d510f36dd497b81f0afd7ec6498c0a89',
        '45a02ef920b35fe31033076af8397c921c3e4d91a5947a17e38ad725501ea6ff',
        '4c7d3decc818e8da3e4a8473a3dfd8a2ba79c5014cf5ec1e79b6ffc0bea95ed2',
        '4d07224806656389130710b8f556334628f0f5a7d47fa248b3a42eee6c535105',
        '5014322e7c88f9b19da61fed340d29b8f78255ef5141e847e4a97eb485a3a544',
        '556fe53690b01f0aa519e303aa240e623d0128384f20135959eaacf0404c4182',
        '5f1ed2948a3375b590c8179f2aa890243b7217c9bf9fa2f982fcdfe78469c465',
        '6145b9f2764c4dd69ead3cc21ec3886ac36d7799a8ccb1ef2e3d8f5bcff55010',
        '61f17719b2ef6de3ced4a843bc04f62260181145f85ac9d83e65ec5cae511b87',
        '66b8393ab303fea6b6a99d55c40e0fc769dd1149f77399e6fb5e95a1ccfd52e5',
        '685d0991ab2b5a1c8c6b4f99ec83672f4bac0e34c5d1bb5080695331b0ab5c24',
        '686114c8056965611ac3c2bd4336e9a9ec26c48fff18f651eb6e1e711ad74ca3',
        '6ae91edf511295252ded459ce53bd6f696f2529924cdb61d05da36e98e73337d',
        '6c304782d17d56cec163146d2d3f6d4ddaa85b7e575666f03af569d326804811',
        '750cbbe86a906eecf6558ad27aedbbcbc053656ef7c8fb732ac99a63a62bb580',
        '7a8554deaa3032aeab234583b9044f75ce0cf4151e03432f9f82cf24903123a4',
        '7d83a3e643980831d8dc718f7620da8c9bfc529c428bf1c65cd50109947cb902',
        '82c149eddf8284eb61e6df222507cd1a3e9c7dd28ab19b927e23c5010acdcf8a',
        '84991b9aa24c9d5ec09601c10fcd456cf0e02bee035a86105b107ecbdb36bc5e',
        '86c53028db2f26625134ec9b99a0b74fda9f6d1bc76ea30256306e2ec613d310',
        '8d41ef861cfea3f55abba7fe5af2f4d27e75d06aa8176761b7e1ad636e183057',
        '953c3f2ea6c07d77bd91cba30ede80a52ae8335ef378745724b060d000ac49c7',
        '95b25adbb2a8a4471031238a434d45c21ce5e42c67b3950242a69aecc40dad40',
        '97b2ca36d4637b2728bf6a0497c2822a45db46d245bb546a6a4f128bcee96655',
        '9a4534be273d59f4c90359de530652bdeaa437b58d6785241389116701cf5ecd',
        '9d0d7662916c92c03e185417bc1e19a7b956c60d0d90d6cabc27ba14cf07488c',
        '9def5914cfc29e727607a2910e43fb2ad4ef3e7d042f1f53f5c751d7ea3f2abd',
        '9f0c34e14f79f2aded6b5af2429998938e999faa4559031eea5a09a20419cb7f',
        'a1a89f53a910e77f28d7d2931cff46cd3de139b1cd50834811b0dc3f51bc2254',
        'a8ddea3a3601e268acfbebbe34da0fd5a6c89732a09bfbd3c04f7b7024fc2c3a',
        'b0eb9717b94f0ecac7e3d1aef3fdcbf8b6087fcadfdfaa4b7c35368cc3c5cb17',
        'b58409539908be4e27e028c3a2bc59768516ee66316ae0d69baaca7da97f98ab',
        'be095b6bff247d23f0d5b3048e56d879444f30325f1d4f434877e3b9f629e458',
        'c70fa42dc99994ff5cdd9636e949d0e674e8b43055542c9af892668d48af0ca5',
        'd79d569e6d7cf9cb73706949d4f0b273c81cfea6a4f28599f9c1c756bfc5cbb7',
        'de26790e5b5b5d4aaabd145188e5456dc1dab324e34c3c710641baf98ffe7e55',
        'df4e8e01cbbe1861f30e02de436a8cf61000e5fdd6df54f9e5a33741ffae6fbe',
        'e2510fe1f3b544bac96439438dec9f2d021760576f7ac061a47702cc289183fd',
        'e9314695956d142c4356480be52e8270ee8c3b302dbe74a1bbcb01e78bbb9560',
        'ed4e69a2265314b72a5461ef4a01f96c1d4e71b73322224cf6675d1cdfb97426',
        'f0ffea7c49843cff9e9fcf7af31a3bc6a9c237bac88dd10991f1293b12ebfa74',
        'f84bb138d67eee95888ed8f8b2999779d237517b9e92576375190bbc16050a5b',
        'f8c6bc66225787d6509488bb8ee6c5c336924f102defdb5397756f2de690ed9d',
        'f98d5d1bf62ba612e6b9ea4d5f9f3080f8f7b08cb2536dfbc30592c8f4b5d508',
    }),
    'typst/manual/sections/04_boundary_current_applications.typ': frozenset({
        '05fd7d6b094b759d16643e1f27c5957c00ad108ce565218cc5fb27294192a249',
        '1f772be451b09b475295178aadc4e587a2ec50bbc1325ba9be4ef78909a563d9',
        '217c401ad6814365f8234ffca5ba19a85b37e6c48be8d9c49e8155861a43610d',
        '2224034f2f2af537067e10316cd921a3e3b1753ddb1e9352015d9fa19020225c',
        '2252751f9d51c017f50778ab195bc5c6fa13a594602addae82bee121029ad42f',
        '2cdfe4bee88fdf2b0e5b65f87fd6135ea3707f51b52aed689fa3a95cef8835bd',
        '3454f2a12a7c6bc870be407c6f07fedb9a8f8d58874b1bb4351fcbd6875dd99c',
        '3d68708e85e25a011fea3021158580435b5bbbd9b2053c0bb1c2427f7cb8487b',
        '4849abfd4a01f8edf5f58542f4c1e22ba7bc3e05b2f5c3760b5d8ff8389d8de6',
        '6567d186d438135736a232293f0cb03f05cc24182f639b06a34ab8b61e189389',
        '6bf1a82212bc5a0c25c787f565d09099f90e17624871471d00828e00694f1e6b',
        '72111cb31e19d70b9a073952ed7fdf44cfe5085481308efce38cebb6ff6dcad1',
        '7681af130c993adcce822c2cc718b4e7af078377f25e9887fb62115cc4e6dd6d',
        '78f9f7bea7ec8c28aea287ec3ffd210fb343db14d9294d7c7bc838503434e1e2',
        '8fb06aa6a31528928f8e223b80055c67d98a57b93d25c0e79f167c13efad18d9',
        '9bd4458344f3983d95c5cd81e6dd902888e7b34676f8a4a5c92cc51651bc8836',
        '9c2a94235b4482521f49dbe5c0b1ed4f393d35727232a5027d3495980530e5b0',
        'a2d0d3ca6555f8bddf11bffdf923a90f473544fd4fb67735fdabf2c59dec4062',
        'afb24d0f947e3375cacbb3d9bfba1065728cac275093c1bcafa7f2e1b66b1dcc',
        'b25568a5524fbe9c53dce7c9235f1d850c35358054c26cf790959399d2007f02',
        'c6c0a63df737abab8624c30e0b32de359bbb316fd45bbadd8eb3167c8e4d6ef9',
        'd7aa53732bb70ac9050db14030178e879343ee40381f644497724a28f71df557',
        'e2510fe1f3b544bac96439438dec9f2d021760576f7ac061a47702cc289183fd',
        'e45a38a3d57597a1a477883e674d263d90e441fbeaef248963a137ff1a42df79',
        'ee405f714719681ad8005834d887ac73e067ac872c0b7bd55bf23a3f8a3b316d',
        'fe431b23865c6cf281b1dc1e0235439ceb07c10c111c746a6b259090798288a6',
    }),
    'typst/manual/sections/05_solar_system_field_tests.typ': frozenset({
        '01f0a926357f015039d35cd97f115f997bdf8c4f01e417d092d251f278b01c65',
        '032a1c467f1fa3fb7e91d495499c2d092960ce260830a268b90cd42c6beb288a',
        '08e7a2e4a0a0c70c574af05d33646bf23dd04e7997f8e584549f143b98f1c5f1',
        '0bf9daf6113cda030822efa5c5230bc848bb036efdf5cfc0f5971b120866d8ac',
        '12465265cbc502ec924baadc1da660420450a6ffccdf9758b7e3b89eb7eface3',
        '1e257bc65879c58b4d1d87f99bbd66fdb5749b3b703539ba8a275ec63bcf9bbc',
        '2c4957fae8fc067fb5550041d68991038744a9b6a14e8415855b7d7001863ed7',
        '30b1209bbd5da8d8a5e001ed35246f6f688c900e9824ef4667c1bf334d635e8e',
        '3c17adeefecf338f48857d7a1a9baf07da0b11b220e5a04644a45df1d1f826b9',
        '5563ac3996a373b7f9daa687c7e71a1f15c4d919d4e504f3afa48596d08321b9',
        '5a28b293531c61429e34136f0bd89d40ee4a1fb5d3a9c5cd85827693b420ea25',
        '6a509e86db22635a7a70da4493d20a09048d0d7110998c5da86f85c944e23e26',
        '79ba1dfee77fa8add6223d0d6f74d69e5c048872aa083b07c9664fadb0eb3fcc',
        '7bfd2f6f9f18bb6c6ea668d27a4a7f850797eac19bf09a9d0bb4e3c969a765a0',
        '7f28081cee7297d919714647e10c2b8e62a40825935161cc8f04d552ca9e9b4d',
        '82eb7a40900687c06c2bda07e50e24379457cd365980e91090ed30a59ac6fead',
        '8817e5611a386e6b6a136f8ddf708f59d7d64d51e6218881b517d40fadd473cd',
        '89ab09d3f9965989dd4e9e287fd577588591b61eebf75cc7e3d0e68a69c63708',
        '8b4236759b9d2e03864f627f66d7ec9f2799a0cc778bf44b6c0b06883765e5fa',
        '97313f66bd58e97942d756e029a159fc0ce2b3944b2e58e2b7e9b1b3dd2c744b',
        '984ee2d744d51439c213cfa29d9e4e18acc1184474706a96c11497655dd500c5',
        'a4fff3785995fa1b2354ca7efb018813a34f8b01b751cb0b76de03c68dfcef1a',
        'b43cc81a22d45310f8bad4a5f09dc7d1e2850daa143c7684cbc806be206050ad',
        'c15aff52d50f0e58207b54e3995327b02a81cb42145b1402a969d8277fef8225',
        'c417695a619f45172756fe2466a7e3e54cf96e9e6ad801448cef93b105408a5d',
        'c464934f9407ca60eb6d119316acd4656b7770dac5b79a6937c433e2ad40e568',
        'c8c417cad8f823955636718da0d1c35aa07a6c4a730bc0ebf4ad013074bf4d51',
        'cf30de0f7fcdd9d77fe9197e43d9b844a7873700190a9ef29f059a489ce6dfbd',
        'd408ab4507e1e249bfc7b8e299e1b878de2ef0a61ea657c26914a1eb1ab4ce1a',
        'dfd4287f098854c450a3412666535b7c32291c344424c6f02e3a43fe75383b6a',
        'e2510fe1f3b544bac96439438dec9f2d021760576f7ac061a47702cc289183fd',
        'ed7c0fd762fc186b29b71de587215d91e291a64ce117093aa70427bf2245755a',
        'f723c5f3ac54d32e61d932f67fb4e8c51b398eadbcac3633da201603cf5ecbe2',
    }),
    'typst/manual/sections/06_field_dynamics_applications.typ': frozenset({
        '164f2f29c4b50c77dd5942a8b83a420605664c4bf22ce6520c441b3f322e1bf9',
        '17258353418d1041399ed34b32e16c12c8076993753fb53573371bed400afa9e',
        '1952c00ff333e55f8b20851acf53ae371caa2f4b3f2bafb1ce4c0bd5150e39e7',
        '398618f30b53f78398e6963dfb17ad8f1402f70a1a2554033ca8003fbe37ac7e',
        '39f7b1c0cb4818895784addb167ed4ca91faa590c0daa0698d832b9303861f9d',
        '3bcb3f22f0902cf99a3eee96669689fff26aed4779ecf6689da5dc8fd0667888',
        '3d62acdbc8ae8f2c0b741cf3df4da665930be1245fc4c56bbd22a81e4bd8d43c',
        '3e45e9ca645b924e496f3a7d64a3fa237b5d48c3563dd332ac9f99659f8b9467',
        '45cd25ad8dc7571a7295459bd41fd986eb5507047de365eb2c56206336420a53',
        '66b52c5a804ca6a6d5a3b573f0bba6898d18f08aafd26625f73ad46938a9434b',
        '6ae91edf511295252ded459ce53bd6f696f2529924cdb61d05da36e98e73337d',
        '6c0cafc0078c48b29ba351a9b54bc7d6f14ab1d943edaa4a6b81ebef7099c6a5',
        '7175ed4cfc2d2217aa071b46257135955a21723d8a8021713e0082aa7c605c32',
        '84b24a0e92763a5d58ee843df98708cd5d957db5da376c27a3b24565120a29ee',
        '90d728968b1d5d3cf7cbe267e635fd2b2c1ba3b6d0c367c9b01d623f97be842d',
        '91dede6d9ad0075ebb3b61dc1b3983a30f50da14c736c836789b2ae03ae164af',
        '9838d669d1501ca0839df9d723d20355a59e3d3ee6a244b251beb93f5d0bc5ce',
        '9ed234ed28e9c7919987a2dc77b363d420442704ad0978e4ece081f129aa9dd1',
        'a3f4a35760a51d63f41ea94ea7ae4493935f59e71744b3b0ba1805a1f92aa5ed',
        'bdab5919e7f92d730bb05d3c88415bf3acd25d683c2b783981e8fc0723655073',
        'cba0f6502664da32f7df620a91f247847996c42497d3d78110eeb2f3011351af',
        'd9d61ad472f3ba9f148ca3f559aaaae37186ec82aa48affea26c1d55cb45d101',
        'e2510fe1f3b544bac96439438dec9f2d021760576f7ac061a47702cc289183fd',
        'e845f4b6a166a3173bdf9a6f1355814c99e5091098111ac92659a4f6abd0597f',
        'f88ce9ff2ff2bb7d4e95acef2e4d0d375e56c7dbaa60ddd7867d8f12ffd121d4',
    }),
    'typst/manual/sections/07_galactic_lensing_plan.typ': frozenset({
        '03bce5694d48fde5f12b7810283db24ea115bf1b8eecca269b6784281085c33b',
        '074f5db7faa407dd9137450dfe3481a0e5012c823a8504c057b8e1e71820c544',
        '1598370b96ebc4afc8d0b619d190e4256d75627c33c028a0725eb8d74459a60c',
        '17b01ebf8bb959a6e5923919c837244400efbb21acba2fa10560ea36859fc86f',
        '2461c84f6fe44cade64e0f9884781867dde263ae787a6433f2ee915f913d375e',
        '258d92273efd0a56a9854495ae17081b9565efe620f0d4f1419b61782bbb9d0b',
        '30f094f8380e9aea746c4c3e357e9957a162692c37304f87e6ecd574c75a525c',
        '4324e15f5bfebfcc8c9c07f38f30b1eb870d06dab530dde8613585640cb6baab',
        '51d6f382ef49040868741f1a0e6b2db589c5995714ae3bfee9278134ef0ea104',
        '5a7d5f58715339704b7a5af016013c9282d5f128115e4c045d6c5b58a3e20093',
        '5cff36740611199270dd5c10e305c010cef1b76debfd05862d8c94b260c3c81f',
        '607e9fb85789062c6335b39d730365d3817109456359d331139e9e135d125db0',
        '64dfe857f4b66e08904913ddf5d951e9dbd7a05a6db4c1c7082e2b7e23046b92',
        '667b235f517a24d4a61b6d5be5f6c4d422dde42341aa0f83fb3eb7a8c5940060',
        '6ef22aac4a9bf73ab7e1dd3a1f01127c9f537f078a7e6d7fed585957d35c0506',
        '70d53e1d64ece86a72c6b4670aa70a30b2ae5400fe24ae5c737acbf6cd374d3e',
        '7e785a2c9f13d4514540a81071e74c00979b4dac82de13963ca094264122cf34',
        '81c2546083fc12e7e649cdee57b8c9b1392343b27d2a7047c9d9a23d43ad3506',
        '86b3f922aabb98f18cb6f0e8f6bea9b52ffa64a09d0da57e7cc3dc0ca6cc6bcd',
        '8cf02ce5a3f027b16b914bdf993e18411d58834b024fa687293eafcb2aa38065',
        '8daadd1a5c240f255c3e11e8bdfb18bb49ad0893385efcf2dc85276658c26b4c',
        '93a638624d94e6c1de9d6daffc4c02f6a233911180d52b611ffc0c46d46076af',
        '9a33d0a496a58fa8b63f58fd463fb30b3f0cb94ba8a29efb645186fc479892bd',
        'aa81cab0b46676696c3302837baa80ebf05e91d3ba53987275ef8f8e276fb266',
        'c51a32f37e831dac37475d9d44627392a8474c107eaabc8e6b6ebb5446e3e39e',
        'cca1c04e3bf3a8e951ebaf1d493933baa2aae46677d93485590c10723adad4b1',
        'd4d134cfb34af3122cc767950697df9e6110c8a90421e9498162839fae44488f',
        'd59a930e5f973064e7dcf788bf9b7f0f4d1893f2347720d9f557291fad9ce09d',
        'd7669b7834819b442971d27fc5a1981895af7a607405a9a9892c1e869770b77e',
        'd827166ebb5f266bbfca4be2940dd14c8c7722e75303fcaca0f4c248e01d3905',
        'e2510fe1f3b544bac96439438dec9f2d021760576f7ac061a47702cc289183fd',
        'e4a824c659b778745398b2369368be2e6b3276eb6380ae2e38e6eff6909f7b2d',
        'e6570fa55d34f18b78a23c89e63af1f0d484c61de302e446e1453cf9c7dd8823',
        'f4e6ed562c03c7bfd8537ebb0a1b7482388b5ff25203573aa96aecd827d3ca26',
        'f501986d774f692c51e8ee4073e43dfc9300558c14a17bd93e314895138c9387',
        'ff8ccfa8168080c68da762393a64e4b6523565b7fcdbbe6cf61cb2999b0aa219',
    }),
    'typst/manual/tables/run_tumble_trace_table.typ': frozenset({
        'e2510fe1f3b544bac96439438dec9f2d021760576f7ac061a47702cc289183fd',
    }),
    'typst/manual/tables/swells_k0_target_tallies_table.typ': frozenset(),
    'typst/manual/tables/swells_k1_k2_k3_comparison_table.typ': frozenset(),
}

POST_BASELINE_COMPACTED_MANUAL_MATH_SEQ_SHA256: dict[str, str] = {
    'typst/manual/appendices/A_simulation_fixtures_and_tau_prediction_context.typ': '513246ab1efdbdd1a7087b15845d118585402a6868ae99d6ea5e38814db8d36d',
    'typst/manual/appendices/B_quarantined_external_comparison.typ': '4c7a8505c911f6cf309130a49bfef44de155bee62f99c4f0ae2580ee779ca79b',
    'typst/manual/appendices/C_3d_coordinate_phase_cycle_delta3_fixture.typ': 'f4646cee6944809863cdcdf9e3ebdd799891a885c79cde2814bc3b0e7caff2e9',
    'typst/manual/sections/00_awareness_fixtures.typ': '6472bd85a7261c60174bac1b131b152f618df0a90fa0d8e6ec8b7dd339922b54',
    'typst/manual/sections/00_dec_ledger.typ': '1ec1dd0d87acdbb77ec956cf9f32ec150d6adb2680de44a7df505b09f908269f',
    'typst/manual/sections/00_native_closure_wave_temporal_fixtures.typ': '56b2575fcf6f342a8ba9821625a5ae63deda6cad8fc778f6537862ac8781a951',
    'typst/manual/sections/01_cell_measures.typ': '9027c16a379b96ccabd571362ec9b878d2f70894c96f572beec14619e59758d4',
    'typst/manual/sections/01_rest_energy_prediction.typ': '0a60f35fceeb90489da3cb37a15a47fbf866fbbac4f6fa7ed71b1574b5a979b4',
    'typst/manual/sections/02_hydrogen_facing_shell_tests.typ': '25bb38020e243f507efe32580cf33a95c777bb889d72009ccfb21a5c60d4e577',
    'typst/manual/sections/02_mapping_error.typ': '641322fda4c51410c95e5e6346195c4c5cdc62f81e87420a38dad6d2b266b244',
    'typst/manual/sections/03_short_window_rcd_shedding_fixtures.typ': 'e190327b0dd21400ee9f97b0e3ab3d41304bdf6d7b0e23dd2446d9d9d00e75d8',
    'typst/manual/sections/03_temporal_observation.typ': '28ca6b9f8a508bd610cd58bd207a2a6b1297e5220734ff91c5dd13120cd71533',
    'typst/manual/sections/04_boundary_current_applications.typ': '868f2fedc44091ec6a024e61d3b21953df28c613271e4ad992ecfc75d7ae0519',
    'typst/manual/sections/05_solar_system_field_tests.typ': 'eef3d5ddfb8562e7466ddf526d29db7713b80146e6a0a8be687ad8b455a61a4c',
    'typst/manual/sections/06_field_dynamics_applications.typ': '9d9077b84398e234d6112e48ef9f730cbc8fb2abd44cf2ddef24944a8c797957',
    'typst/manual/sections/07_galactic_lensing_plan.typ': '624e513eb8aa4845e0081d5cb790c7658baa6411124a0532a3aeefdded2281d4',
    'typst/manual/tables/run_tumble_trace_table.typ': '3ea368ae53852c1a92357252e2de13eb040cfad5dde6ef01b50b82c46d6b971a',
    'typst/manual/tables/swells_k0_target_tallies_table.typ': '5b74e8cce2c525eca8f23103b1b7ca7ddb549119af1653f993c238ddb0cacbcc',
    'typst/manual/tables/swells_k1_k2_k3_comparison_table.typ': 'b35a58f5c782672e2f1cafb5124dd3dca543f1d301dc3c6078585011f40feb27',
}

POST_BASELINE_COMPACTED_MANUAL_CLI_TOKENS: dict[str, tuple[str, ...]] = {
    'typst/manual/appendices/A_simulation_fixtures_and_tau_prediction_context.typ': ('--sector', '--verify-vectors', '--check-zero-float'),
    'typst/manual/appendices/B_quarantined_external_comparison.typ': (),
    'typst/manual/appendices/C_3d_coordinate_phase_cycle_delta3_fixture.typ': ('--sector', '--verify-vectors', '--check-zero-float'),
    'typst/manual/sections/00_awareness_fixtures.typ': ('dec-engine --sector awareness --check-zero-float', 'dec-engine --sector awareness_octaves_reos --check-zero-float', 'dec-engine --sector awareness_octaves_reos --check-zero-float', 'dec-engine --sector awareness_octaves_reos --check-zero-float', 'dec-engine --sector boundary_sadar --verify-vectors --check-zero-float'),
    'typst/manual/sections/00_dec_ledger.typ': ('dec-engine --sector boundary_sadar --verify-vectors --check-zero-float', 'dec-engine --sector cluster_sadar_live_tables --verify-vectors --check-zero-float'),
    'typst/manual/sections/00_native_closure_wave_temporal_fixtures.typ': ('dec-engine --sector native_closure_wave --check-zero-float', 'dec-engine --sector native_closure_wave --check-zero-float', 'dec-engine --sector wavelet_si_alignment --check-zero-float', 'dec-engine --sector boundary_sadar --verify-vectors --check-zero-float'),
    'typst/manual/sections/01_cell_measures.typ': ('--sector', '--check-zero-float', '--sector', '--verify-vectors', '--check-zero-float'),
    'typst/manual/sections/01_rest_energy_prediction.typ': ('dec-engine --sector boundary_sadar --verify-vectors --check-zero-float',),
    'typst/manual/sections/02_hydrogen_facing_shell_tests.typ': ('dec-engine --sector boundary_sadar --verify-vectors --check-zero-float',),
    'typst/manual/sections/02_mapping_error.typ': ('--sector', '--check-zero-float', 'dec-engine --sector mapping_error --check-zero-float', '--sector', '--verify-vectors', '--check-zero-float'),
    'typst/manual/sections/03_short_window_rcd_shedding_fixtures.typ': ('dec-engine --sector boundary_sadar --verify-vectors --check-zero-float', 'dec-engine --sector boundary_sadar --verify-vectors --check-zero-float'),
    'typst/manual/sections/03_temporal_observation.typ': ('dec-engine --sector boundary_sadar --verify-vectors --check-zero-float', '--consumer-root', 'dec-engine --sector temporal_observation --check-zero-float', '--consumer-root', 'dec-engine --sector temporal_anchor --check-zero-float', 'dec-engine --sector wavelet_si_alignment --check-zero-float', 'dec-engine --sector boundary_sadar --verify-vectors --check-zero-float'),
    'typst/manual/sections/04_boundary_current_applications.typ': ('dec-engine --sector boundary_sadar --verify-vectors --check-zero-float',),
    'typst/manual/sections/05_solar_system_field_tests.typ': ('dec-engine --sector boundary_sadar --verify-vectors --check-zero-float', 'dec-engine --sector cluster_sadar_live_tables --verify-vectors --check-zero-float'),
    'typst/manual/sections/06_field_dynamics_applications.typ': ('dec-engine --sector boundary_sadar --verify-vectors --check-zero-float',),
    'typst/manual/sections/07_galactic_lensing_plan.typ': ('dec-engine --sector boundary_sadar --verify-vectors --check-zero-float',),
    'typst/manual/tables/run_tumble_trace_table.typ': (),
    'typst/manual/tables/swells_k0_target_tallies_table.typ': (),
    'typst/manual/tables/swells_k1_k2_k3_comparison_table.typ': (),
}

POST_BASELINE_COMPACTED_MANUAL_QUALIFIER_COUNTS: dict[str, dict[str, int]] = {
    'typst/manual/appendices/A_simulation_fixtures_and_tau_prediction_context.typ': {'no': 2, 'not': 1, 'never': 0, 'only': 0, 'without': 1, 'unless': 0, 'none': 0, 'cannot': 0, 'neither': 1, 'nor': 1, 'conditional': 0, 'scoped': 1, 'quarantined': 0, 'declared': 6, 'unresolved': 0, 'absent': 0, 'distinct': 1, 'independent': 0, 'external': 1, 'immutable': 1, 'falsification': 1, 'necessary': 0, 'sufficient': 0},
    'typst/manual/appendices/B_quarantined_external_comparison.typ': {'no': 0, 'not': 4, 'never': 0, 'only': 5, 'without': 0, 'unless': 0, 'none': 0, 'cannot': 0, 'neither': 0, 'nor': 0, 'conditional': 0, 'scoped': 0, 'quarantined': 9, 'declared': 7, 'unresolved': 0, 'absent': 0, 'distinct': 0, 'independent': 1, 'external': 36, 'immutable': 0, 'falsification': 0, 'necessary': 0, 'sufficient': 0},
    'typst/manual/appendices/C_3d_coordinate_phase_cycle_delta3_fixture.typ': {'no': 0, 'not': 3, 'never': 0, 'only': 0, 'without': 0, 'unless': 0, 'none': 0, 'cannot': 0, 'neither': 0, 'nor': 0, 'conditional': 0, 'scoped': 0, 'quarantined': 0, 'declared': 4, 'unresolved': 0, 'absent': 0, 'distinct': 0, 'independent': 0, 'external': 2, 'immutable': 0, 'falsification': 0, 'necessary': 0, 'sufficient': 0},
    'typst/manual/sections/00_awareness_fixtures.typ': {'no': 11, 'not': 16, 'never': 4, 'only': 6, 'without': 11, 'unless': 1, 'none': 0, 'cannot': 8, 'neither': 5, 'nor': 2, 'conditional': 1, 'scoped': 0, 'quarantined': 1, 'declared': 11, 'unresolved': 0, 'absent': 1, 'distinct': 11, 'independent': 3, 'external': 1, 'immutable': 3, 'falsification': 7, 'necessary': 0, 'sufficient': 0},
    'typst/manual/sections/00_dec_ledger.typ': {'no': 2, 'not': 3, 'never': 0, 'only': 6, 'without': 5, 'unless': 2, 'none': 0, 'cannot': 0, 'neither': 0, 'nor': 0, 'conditional': 9, 'scoped': 1, 'quarantined': 0, 'declared': 19, 'unresolved': 0, 'absent': 0, 'distinct': 2, 'independent': 1, 'external': 1, 'immutable': 0, 'falsification': 3, 'necessary': 0, 'sufficient': 0},
    'typst/manual/sections/00_native_closure_wave_temporal_fixtures.typ': {'no': 2, 'not': 0, 'never': 2, 'only': 6, 'without': 6, 'unless': 0, 'none': 1, 'cannot': 1, 'neither': 2, 'nor': 1, 'conditional': 0, 'scoped': 0, 'quarantined': 0, 'declared': 8, 'unresolved': 0, 'absent': 1, 'distinct': 4, 'independent': 1, 'external': 1, 'immutable': 3, 'falsification': 2, 'necessary': 0, 'sufficient': 1},
    'typst/manual/sections/01_cell_measures.typ': {'no': 3, 'not': 2, 'never': 0, 'only': 2, 'without': 5, 'unless': 0, 'none': 0, 'cannot': 2, 'neither': 1, 'nor': 1, 'conditional': 1, 'scoped': 0, 'quarantined': 1, 'declared': 5, 'unresolved': 0, 'absent': 1, 'distinct': 3, 'independent': 4, 'external': 0, 'immutable': 0, 'falsification': 1, 'necessary': 0, 'sufficient': 0},
    'typst/manual/sections/01_rest_energy_prediction.typ': {'no': 1, 'not': 2, 'never': 0, 'only': 9, 'without': 3, 'unless': 1, 'none': 0, 'cannot': 1, 'neither': 0, 'nor': 0, 'conditional': 2, 'scoped': 2, 'quarantined': 7, 'declared': 11, 'unresolved': 1, 'absent': 0, 'distinct': 2, 'independent': 2, 'external': 18, 'immutable': 0, 'falsification': 3, 'necessary': 0, 'sufficient': 0},
    'typst/manual/sections/02_hydrogen_facing_shell_tests.typ': {'no': 1, 'not': 2, 'never': 0, 'only': 4, 'without': 5, 'unless': 0, 'none': 0, 'cannot': 0, 'neither': 0, 'nor': 0, 'conditional': 2, 'scoped': 1, 'quarantined': 16, 'declared': 13, 'unresolved': 1, 'absent': 1, 'distinct': 2, 'independent': 0, 'external': 15, 'immutable': 0, 'falsification': 1, 'necessary': 0, 'sufficient': 0},
    'typst/manual/sections/02_mapping_error.typ': {'no': 6, 'not': 3, 'never': 1, 'only': 2, 'without': 5, 'unless': 0, 'none': 0, 'cannot': 2, 'neither': 1, 'nor': 1, 'conditional': 1, 'scoped': 0, 'quarantined': 0, 'declared': 8, 'unresolved': 3, 'absent': 1, 'distinct': 3, 'independent': 3, 'external': 1, 'immutable': 0, 'falsification': 1, 'necessary': 0, 'sufficient': 0},
    'typst/manual/sections/03_short_window_rcd_shedding_fixtures.typ': {'no': 2, 'not': 1, 'never': 3, 'only': 3, 'without': 2, 'unless': 1, 'none': 1, 'cannot': 0, 'neither': 1, 'nor': 1, 'conditional': 2, 'scoped': 0, 'quarantined': 0, 'declared': 10, 'unresolved': 0, 'absent': 0, 'distinct': 4, 'independent': 5, 'external': 3, 'immutable': 0, 'falsification': 1, 'necessary': 0, 'sufficient': 0},
    'typst/manual/sections/03_temporal_observation.typ': {'no': 5, 'not': 7, 'never': 5, 'only': 3, 'without': 9, 'unless': 0, 'none': 0, 'cannot': 2, 'neither': 4, 'nor': 3, 'conditional': 9, 'scoped': 1, 'quarantined': 0, 'declared': 3, 'unresolved': 3, 'absent': 0, 'distinct': 5, 'independent': 4, 'external': 0, 'immutable': 0, 'falsification': 3, 'necessary': 0, 'sufficient': 0},
    'typst/manual/sections/04_boundary_current_applications.typ': {'no': 0, 'not': 2, 'never': 0, 'only': 1, 'without': 0, 'unless': 0, 'none': 1, 'cannot': 0, 'neither': 0, 'nor': 0, 'conditional': 1, 'scoped': 8, 'quarantined': 2, 'declared': 10, 'unresolved': 0, 'absent': 0, 'distinct': 1, 'independent': 0, 'external': 3, 'immutable': 0, 'falsification': 0, 'necessary': 0, 'sufficient': 0},
    'typst/manual/sections/05_solar_system_field_tests.typ': {'no': 0, 'not': 3, 'never': 2, 'only': 2, 'without': 2, 'unless': 0, 'none': 0, 'cannot': 0, 'neither': 0, 'nor': 0, 'conditional': 4, 'scoped': 0, 'quarantined': 2, 'declared': 9, 'unresolved': 0, 'absent': 0, 'distinct': 2, 'independent': 1, 'external': 6, 'immutable': 0, 'falsification': 1, 'necessary': 0, 'sufficient': 0},
    'typst/manual/sections/06_field_dynamics_applications.typ': {'no': 2, 'not': 12, 'never': 0, 'only': 8, 'without': 1, 'unless': 0, 'none': 0, 'cannot': 0, 'neither': 0, 'nor': 0, 'conditional': 2, 'scoped': 2, 'quarantined': 2, 'declared': 47, 'unresolved': 0, 'absent': 0, 'distinct': 1, 'independent': 1, 'external': 15, 'immutable': 0, 'falsification': 0, 'necessary': 0, 'sufficient': 0},
    'typst/manual/sections/07_galactic_lensing_plan.typ': {'no': 0, 'not': 3, 'never': 0, 'only': 0, 'without': 0, 'unless': 0, 'none': 0, 'cannot': 1, 'neither': 0, 'nor': 0, 'conditional': 0, 'scoped': 0, 'quarantined': 2, 'declared': 6, 'unresolved': 0, 'absent': 0, 'distinct': 2, 'independent': 6, 'external': 0, 'immutable': 0, 'falsification': 0, 'necessary': 0, 'sufficient': 0},
    'typst/manual/tables/run_tumble_trace_table.typ': {'no': 0, 'not': 0, 'never': 0, 'only': 0, 'without': 0, 'unless': 0, 'none': 0, 'cannot': 0, 'neither': 0, 'nor': 0, 'conditional': 0, 'scoped': 0, 'quarantined': 0, 'declared': 0, 'unresolved': 0, 'absent': 0, 'distinct': 0, 'independent': 0, 'external': 0, 'immutable': 0, 'falsification': 0, 'necessary': 0, 'sufficient': 0},
    'typst/manual/tables/swells_k0_target_tallies_table.typ': {'no': 0, 'not': 0, 'never': 0, 'only': 0, 'without': 0, 'unless': 0, 'none': 0, 'cannot': 0, 'neither': 0, 'nor': 0, 'conditional': 0, 'scoped': 0, 'quarantined': 0, 'declared': 0, 'unresolved': 0, 'absent': 0, 'distinct': 0, 'independent': 0, 'external': 0, 'immutable': 0, 'falsification': 0, 'necessary': 0, 'sufficient': 0},
    'typst/manual/tables/swells_k1_k2_k3_comparison_table.typ': {'no': 0, 'not': 0, 'never': 0, 'only': 0, 'without': 0, 'unless': 0, 'none': 0, 'cannot': 0, 'neither': 0, 'nor': 0, 'conditional': 0, 'scoped': 0, 'quarantined': 0, 'declared': 0, 'unresolved': 0, 'absent': 0, 'distinct': 0, 'independent': 0, 'external': 0, 'immutable': 0, 'falsification': 0, 'necessary': 0, 'sufficient': 0},
}

POST_BASELINE_MANUAL_LABELS = frozenset({
    "fig:manual-awareness-matched-feynman",
    "fig:manual-cell-staircase-fold",
    "fig:manual-chiral-stokes-feynman",
    "fig:manual-collision-debris-feynman",
    "fig:manual-dec-chiral-flip-walk",
    "fig:manual-field-dynamics-boundary-feynman",
    "fig:manual-five-boundary-calculation-spine",
    "fig:manual-hdt-decay-and-shell-atlas",
    "fig:manual-heavy-metals-frg-awareness",
    "fig:manual-hydrogen-shell-wavelet-atlas",
    "fig:manual-lensing-ray-boundary-feynman",
    "fig:manual-native-closure-q4-walk",
    "fig:manual-qext-quarantine-firewall",
    "fig:manual-registry-engine-coverage",
    "fig:manual-rest-energy-debris-atlas",
    "fig:manual-rings-and-star-orbits-shells",
    "fig:manual-short-window-boundary-feynman",
    "fig:manual-solar-boundary-scopes-feynman",
    "fig:manual-tau-five-boundary-sadar",
    "fig:manual-temporal-si-bridge-feynman",
    "fig:manual-typed-map-variance-feynman",
    "fig:manual-wire-moving-boundary-feynman",
    "manual:app-c:dec-lag1-walk",
    "manual:dec-ledger:chiral-flips",
    "manual:dec-ledger:packet-kick-reflection",
    "manual:field-dynamics:dec-run-tumble-stepper",
    "manual:hydrogen:dec-wavelet-transitions",
    "manual:hydrogen:fractal-shell-wavelet-atlas",
    "manual:hydrogen:hdt-maser-cluster-sadar",
    "manual:hydrogen:heavy-metals-frg-awareness",
    "manual:hydrogen:tetratrion-decay-hdt-stability",
    "manual:lensing:dec-chiral-ray-walk",
    "manual:m1:dec-closure-walk",
    "manual:m2:dec-operativity-walk",
    "manual:m3-cells:dec-staircase-fold",
    "manual:m3-maps:dec-joint-laws",
    "manual:m3-temporal:dec-si-bridge",
    "manual:qext:dec-quarantine-firewall",
    "manual:registry:engine-dec-master",
    "manual:rest:boundary-sadar-debris",
    "manual:scope:five-boundary-spine",
    "manual:short-window:dec-clipping-ledger",
    "manual:simfix:exact-rational-dec",
    "manual:solar:dec-o0-boundary-audit",
    "manual:solar:rings-and-star-orbits",
    "manual:wire:dec-moving-boundary",
    "sec:m2-octaves-reos",
    "sec:m2-single-lineage-chain",
    "tab:manual-all-scale-duon-packets",
    "tab:manual-app-a-exact-shedding-dec",
    "tab:manual-app-c-3d-dec-ledger",
    "tab:manual-awareness-dec-ledger",
    "tab:manual-cell-boundary-fold-ledger",
    "tab:manual-chapter-dec-boundary-index",
    "tab:manual-coord0-hdt-cluster-sadar",
    "tab:manual-coord0-hdt-qext-maser",
    "tab:manual-enclosure-seating-vs-yro",
    "tab:manual-engine-dec-master-registry",
    "tab:manual-field-dynamics-dec-spine",
    "tab:manual-fractal-shell-wavelet-atlas",
    "tab:manual-heavy-metals-frg-awareness",
    "tab:manual-heavy-metals-qext-observations",
    "tab:manual-hydrogen-dec-transitions",
    "tab:manual-lensing-dec-ray-walk",
    "tab:manual-native-closure-dec-walk",
    "tab:manual-packet-shell-kick-reflection",
    "tab:manual-qext-precision-ledger",
    "tab:manual-rings-and-star-orbits-shells",
    "tab:manual-short-window-dec-ledger",
    "tab:manual-solar-dec-boundary-audit",
    "tab:manual-tau-five-boundary-trace",
    "tab:manual-temporal-dec-bridge",
    "tab:manual-tetratrion-decay-hdt-shells",
    "tab:manual-typed-map-joint-laws",
    "tab:manual-wire-moving-boundary-dec",
})

TRUSTED_TEMPLATE_SHA256 = {
    "typst/lib/aod_schema.typ": "8c104f8b0b031a1a032c7db2b117e3181caf2e2dffd11176671c4c9dc1812e1b",
    "typst/lib/aod_plots.typ": "bf0aff2c8a71f5c7d707e4c007b41d2ab308c3193ebcad87533e142fc8504d33",
    "typst/preamble.typ": "7d66231710a7762a63d73409be26f56c90eb8dba574d2627af6df8f77e6fb385",
    "typst/manual/preamble.typ": "f411a1636de4f257b53608fa046cfc21922a059a34e263d9583c4e7bda729a6e",
    "typst/main.typ": "fc8d4cb59c86b59f0a6ee6fe1b0ea968edcf00f2e84d05e2cfcfb25abf57db70",
    "typst/manual/main.typ": "c3d6a18bb6a8020481259a6771611e41c50f188190e35e1c9b5ec58848d8760a",
}

# Callable -> permitted named arguments, for code / `#`-introduced calls in content files.
CONTENT_CALL_ALLOWLIST: dict[str, frozenset] = {
    "align": frozenset(), "aod-anchor": frozenset(), "aod-boxed": frozenset(),
    "aod-cite": frozenset({"supplement"}),
    "aod-csv-table": frozenset({"align", "cells", "columns", "filter-col", "filter-values", "headers", "inset", "size"}),
    "aod-definition": frozenset({"title"}), "aod-flowchart": frozenset({"height", "width"}),
    "aod-literature-note": frozenset(), "aod-noteblock": frozenset(), "aod-nowrap": frozenset(),
    "aod-panel": frozenset({"width"}),
    "aod-paragraph": frozenset(), "aod-provenance": frozenset(), "aod-raw-wrap": frozenset(),
    "aod-remark": frozenset(),
    "aod-uncaptioned-longtable": frozenset(), "appref": frozenset(), "bare-ref": frozenset(),
    "block": frozenset({"above", "below", "width"}),
    "counter": frozenset(), "counter().update": frozenset(), "emph": frozenset(), "eqnref": frozenset(),
    "eqref": frozenset(), "figref": frozenset(), "figure": frozenset({"caption", "kind"}), "image": frozenset({"width"}),
    "link": frozenset(), "mainappendix": frozenset(), "mainequation": frozenset(), "mainsection": frozenset(), "maintable": frozenset(),
    "math.equation": frozenset({"block", "numbering"}), "pad": frozenset({"left", "right"}),
    "page": frozenset({"numbering"}), "pagebreak": frozenset({"weak"}), "par": frozenset({"justify"}),
    "raw": frozenset(), "secref": frozenset(), "strong": frozenset(), "table": frozenset({"align", "columns", "inset"}),
    "table.header": frozenset(), "tabref": frozenset(), "tagged-eq": frozenset(),
    "text": frozenset({"size", "style"}), "upright": frozenset(), "v": frozenset(),
}
CONTENT_SET_ALLOWLIST: dict[str, frozenset] = {"text": frozenset({"size"}), "par": frozenset({"justify"})}
CONTENT_FORBIDDEN_KEYWORDS = frozenset({"show", "let", "context", "if", "for", "while", "return"})
# Functions that can hide, overlay, recolour, transform or synthesize evaluated content.
EVALUATION_FORBIDDEN_CALLS = frozenset({
    "hide", "place", "scale", "move", "rotate", "skew", "eval", "read", "json", "yaml", "toml", "csv",
    "xml", "cbor", "plugin", "regex", "upper", "lower", "smallcaps", "highlight", "strike", "underline",
    "state", "metadata", "query", "locate", "here", "layout", "measure", "rect", "square", "circle",
    "ellipse", "polygon", "path", "curve", "line", "stack", "columns", "repeat", "rgb", "luma", "cmyk",
    "color", "oklab", "oklch", "gradient", "tiling", "text", "box", "block", "str", "repr", "label",
    "selector", "numbering", "sys",
})
EVALUATION_FORBIDDEN_ARGS = frozenset({
    "fill", "opacity", "clip", "tracking", "spacing", "dx", "dy", "outset", "hidden", "font", "fallback",
    "top-edge", "bottom-edge", "baseline", "cover", "overhang", "costs", "features", "lang", "region",
})
CONTENT_TEXT_SIZES = frozenset({"7.0pt", "7.5pt", "7.6pt", "8.0pt", "8.5pt", "9.5pt", "10pt", "12pt", "14pt", "17pt"})
POSITIVE_LENGTH_ARGS: dict[str, frozenset] = {
    "pad": frozenset({"left", "right"}),
    "block": frozenset({"above", "below", "width"}),
    "image": frozenset({"width"}),
    "aod-panel": frozenset({"width"}),
    "aod-flowchart": frozenset({"width", "height"}),
}
FLOWCHART_NODE_KEYS = frozenset({"id", "x", "y", "w", "h", "body", "dy-in", "dy-out"})
FLOWCHART_EDGE_KEYS = frozenset({"from", "to"})
CSV_TABLE_PATH_RE = re.compile(r"^/manual/data/boundary_sadar/[a-z0-9_]+\.csv$")
CSV_TABLE_COL_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
CSV_TABLE_ALIGN_VALUES = frozenset({"left", "center", "right"})
CSV_TABLE_STACK_STYLES = frozenset({"plain", "raw-wrap", "wrap-sub-paren"})
CSV_TABLE_SINGLE_COL_KINDS = frozenset({"plain", "wrap", "raw", "raw-wrap", "minus", "signed", "rat", "vec"})

_TYP_IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_-]*(?:\.[A-Za-z_][A-Za-z0-9_-]*)*")
_TYP_KEYWORDS = frozenset({
    "show", "let", "set", "import", "include", "context", "if", "else", "for", "while", "return",
    "break", "continue", "in", "not", "and", "or", "none", "auto", "true", "false",
})


def _typ_skip_string(s: str, i: int) -> int:
    j = i + 1
    while j < len(s) and s[j] != '"':
        j += 2 if s[j] == "\\" else 1
    return j + 1


def _typ_skip_raw(s: str, i: int) -> int:
    fence = re.match(r"`+", s[i:]).group(0)
    if len(fence) == 2:
        return i + 2
    j = s.find(fence, i + len(fence))
    return len(s) if j < 0 else j + len(fence)


def _typ_balanced(s: str, i: int, op: str, cl: str, *, skip_math: bool = True) -> int:
    """Index just after the bracket matching s[i] == op (strings, raw spans, comments, and optionally $...$ honoured)."""
    depth, j, n = 0, i, len(s)
    while j < n:
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == '"' and op != "[":
            j = _typ_skip_string(s, j)
            continue
        if c == "`":
            j = _typ_skip_raw(s, j)
            continue
        if skip_math and c == "$":
            j = min(_typ_math_end(s, j + 1) + 1, n)
            continue
        if s.startswith("//", j) and (j == 0 or s[j - 1] != ":"):
            k = s.find("\n", j)
            j = n if k < 0 else k
            continue
        if s.startswith("/*", j):
            k = s.find("*/", j + 2)
            j = n if k < 0 else k + 2
            continue
        if c == op:
            depth += 1
        elif c == cl:
            depth -= 1
            if depth == 0:
                return j + 1
        j += 1
    return n


def _typ_math_end(s: str, i: int, limit: int | None = None) -> int:
    """Index of the `$` closing a math span whose body starts at s[i] (nested `#code[$..$]` honoured)."""
    limit = len(s) if limit is None else limit
    j = i
    while j < limit:
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == '"':
            j = _typ_skip_string(s, j)
            continue
        if c == "$":
            return j
        if c == "#":
            m = _TYP_IDENT.match(s, j + 1)
            k = m.end() if m else j + 1
            while k < limit and s[k] in "([{":
                op = s[k]
                k = _typ_balanced(s, k, op, {"(": ")", "[": "]", "{": "}"}[op])
            j = max(k, j + 1)
            continue
        j += 1
    return limit


def _typ_split_args(args: str) -> tuple[dict[str, str], list[str]]:
    """Top-level named arguments (name -> raw value) and positional arguments of a call."""
    parts: list[str] = []
    depth, cur, i = 0, [], 0
    while i < len(args):
        c = args[i]
        if c == '"':
            j = _typ_skip_string(args, i)
            cur.append(args[i:j])
            i = j
            continue
        if c == "$":
            j = min(_typ_math_end(args, i + 1) + 1, len(args))
            cur.append(args[i:j])
            i = j
            continue
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        if c == "," and depth == 0:
            parts.append("".join(cur))
            cur = []
            i += 1
            continue
        cur.append(c)
        i += 1
    if "".join(cur).strip():
        parts.append("".join(cur))
    named: dict[str, str] = {}
    positional: list[str] = []
    for p in parts:
        m = re.match(r"\s*([a-z][a-z0-9-]*)\s*:(?!:)", p)
        if m:
            named[m.group(1)] = p[m.end():].strip()
        else:
            positional.append(p.strip())
    return named, positional


def _parse_positive_length(val: str, units: tuple[str, ...] = ("%", "em", "pt", "cm", "mm", "in")) -> float | None:
    m = re.fullmatch(r"(\d+(?:\.\d+)?)([A-Za-z%]+)", val.strip())
    if not m or m.group(2) not in units:
        return None
    num = float(m.group(1))
    return num if num > 0.0 else None


def _validate_flowchart_policy(where: str, named: dict[str, str], pos: list[str]) -> list[str]:
    """Validate #aod-flowchart dimensions and ensure every node box stays strictly inside [0,W]x[0,H]."""
    errs: list[str] = []
    w_cm = _parse_positive_length(named.get("width", ""), ("cm",))
    h_cm = _parse_positive_length(named.get("height", ""), ("cm",))
    if w_cm is None or h_cm is None:
        errs.append(f"{where}: flowchart width/height must be positive literal cm lengths")
        return errs
    if len(pos) != 2 or not (pos[0].startswith("(") and pos[0].endswith(")")) or not (pos[1].startswith("(") and pos[1].endswith(")")):
        errs.append(f"{where}: flowchart expects (nodes, edges) literal tuples")
        return errs
    _, node_entries = _typ_split_args(pos[0][1:-1])
    _, edge_entries = _typ_split_args(pos[1][1:-1])
    node_ids: set[str] = set()
    for entry in node_entries:
        e = entry.strip()
        if not (e.startswith("(") and e.endswith(")")):
            errs.append(f"{where}: malformed flowchart node entry")
            continue
        nd, npos = _typ_split_args(e[1:-1])
        extra_k = sorted(set(nd) - FLOWCHART_NODE_KEYS)
        if npos or extra_k:
            errs.append(f"{where}: non-allowlisted flowchart node keys/args {extra_k}")
            continue
        if "id" not in nd or not nd["id"].startswith('"'):
            errs.append(f"{where}: flowchart node id must be a string literal")
            continue
        nid, _ = parse_typ_str_lit(nd["id"], 0)
        node_ids.add(nid)
        x = _parse_positive_length(nd.get("x", ""), ("cm",))
        y = _parse_positive_length(nd.get("y", ""), ("cm",))
        nw = _parse_positive_length(nd.get("w", "4.8cm"), ("cm",))
        nh = _parse_positive_length(nd.get("h", "1.05cm"), ("cm",))
        if x is None or y is None or nw is None or nh is None:
            errs.append(f"{where}: flowchart node {nid!r} geometry must use positive literal cm lengths")
            continue
        if x - nw / 2.0 < -0.05 or x + nw / 2.0 > w_cm + 0.05 or y - nh / 2.0 < -0.05 or y + nh / 2.0 > h_cm + 0.05:
            errs.append(
                f"{where}: flowchart node {nid!r} box ({x}±{nw/2:.2f}, {y}±{nh/2:.2f}) "
                f"exceeds flowchart bounds [0, {w_cm}] x [0, {h_cm}]"
            )
    for entry in edge_entries:
        e = entry.strip()
        if not (e.startswith("(") and e.endswith(")")):
            errs.append(f"{where}: malformed flowchart edge entry")
            continue
        ed, epos = _typ_split_args(e[1:-1])
        extra_k = sorted(set(ed) - FLOWCHART_EDGE_KEYS)
        if epos or extra_k or "from" not in ed or "to" not in ed:
            errs.append(f"{where}: non-allowlisted flowchart edge keys/args {extra_k}")
            continue
        if not ed["from"].startswith('"') or not ed["to"].startswith('"'):
            errs.append(f"{where}: flowchart edge endpoints must be string literals")
            continue
        src, _ = parse_typ_str_lit(ed["from"], 0)
        dst, _ = parse_typ_str_lit(ed["to"], 0)
        if src not in node_ids or dst not in node_ids:
            errs.append(f"{where}: flowchart edge references undeclared node ({src!r} -> {dst!r})")
    return errs


def _parse_exact_typ_str_lit(val: str) -> str | None:
    s = val.strip()
    if not (len(s) >= 2 and s.startswith('"') and s.endswith('"')):
        return None
    try:
        parsed, end_idx = parse_typ_str_lit(s, 0)
    except ValueError:
        return None
    return parsed if end_idx == len(s) else None


def _is_exact_typ_content_block(val: str) -> bool:
    s = val.strip()
    return len(s) >= 2 and s.startswith("[") and _typ_balanced(s, 0, "[", "]") == len(s)


def _validate_table_inset(where: str, val: str) -> list[str]:
    s = val.strip()
    pt = _parse_positive_length(s, ("pt",))
    if pt is not None:
        return [] if pt <= 12.0 else [f"{where}: table inset {val!r} exceeds 12pt"]
    if s.startswith("(") and s.endswith(")") and _typ_balanced(s, 0, "(", ")") == len(s):
        nd, npos = _typ_split_args(s[1:-1])
        if npos or not nd or not (set(nd) <= {"x", "y"}):
            return [f"{where}: table inset {val!r} must be positive literal pt <= 12pt or (x: <pt>, y: <pt>)"]
        errs: list[str] = []
        for k, v in sorted(nd.items()):
            lpt = _parse_positive_length(v, ("pt",))
            if lpt is None or lpt > 12.0:
                errs.append(f"{where}: table inset `{k}={v!r}` must be positive literal pt <= 12pt")
        return errs
    return [f"{where}: table inset {val!r} must be positive literal pt <= 12pt or (x: <pt>, y: <pt>)"]


def _validate_csv_cell_spec(where: str, raw: str, depth: int = 0) -> list[str]:
    if depth > 4:
        return [f"{where}: aod-csv-table cell spec recursion depth exceeded"]
    s = raw.strip()
    lit = _parse_exact_typ_str_lit(s)
    if lit is not None:
        if not CSV_TABLE_COL_RE.fullmatch(lit):
            return [f"{where}: aod-csv-table column name {lit!r} is invalid"]
        return []
    if not (s.startswith("(") and s.endswith(")") and _typ_balanced(s, 0, "(", ")") == len(s)):
        return [f"{where}: aod-csv-table cell spec must be a literal column string or spec dict ({s[:60]!r})"]
    nd, npos = _typ_split_args(s[1:-1])
    if npos or "kind" not in nd:
        return [f"{where}: aod-csv-table cell spec dict must contain named `kind:` and no positional args"]
    kind = _parse_exact_typ_str_lit(nd["kind"])
    if kind is None:
        return [f"{where}: aod-csv-table cell spec `kind` must be a string literal"]

    def _check_col_key(key: str) -> list[str]:
        v = _parse_exact_typ_str_lit(nd.get(key, ""))
        if v is None or not CSV_TABLE_COL_RE.fullmatch(v):
            return [f"{where}: aod-csv-table `{kind}` key `{key}` must be a literal column identifier"]
        return []

    keys = set(nd)
    if kind in CSV_TABLE_SINGLE_COL_KINDS:
        if keys != {"kind", "col"}:
            return [f"{where}: aod-csv-table `{kind}` spec must have exact keys (kind, col), got {sorted(keys)}"]
        return _check_col_key("col")
    if kind == "arrow":
        if keys != {"kind", "left", "right"}:
            return [f"{where}: aod-csv-table `arrow` spec must have exact keys (kind, left, right), got {sorted(keys)}"]
        return _check_col_key("left") + _check_col_key("right")
    if kind == "wrap-paren":
        if keys != {"kind", "col", "paren"}:
            return [f"{where}: aod-csv-table `wrap-paren` spec must have exact keys (kind, col, paren), got {sorted(keys)}"]
        return _check_col_key("col") + _check_col_key("paren")
    if kind == "stack":
        if not ({"kind", "top", "bottom"} <= keys <= {"kind", "top", "bottom", "style"}):
            return [f"{where}: aod-csv-table `stack` spec keys {sorted(keys)} not allowed"]
        errs = _check_col_key("top") + _check_col_key("bottom")
        if "style" in nd:
            st = _parse_exact_typ_str_lit(nd["style"])
            if st not in CSV_TABLE_STACK_STYLES:
                errs.append(f"{where}: aod-csv-table `stack` style {nd['style']!r} not in {sorted(CSV_TABLE_STACK_STYLES)}")
        return errs
    if kind == "tuple":
        if keys != {"kind", "cols"}:
            return [f"{where}: aod-csv-table `tuple` spec must have exact keys (kind, cols), got {sorted(keys)}"]
        ct = nd["cols"].strip()
        if not (ct.startswith("(") and ct.endswith(")") and _typ_balanced(ct, 0, "(", ")") == len(ct)):
            return [f"{where}: aod-csv-table `tuple` cols must be a literal tuple"]
        cnd, cpos = _typ_split_args(ct[1:-1])
        if cnd or not cpos:
            return [f"{where}: aod-csv-table `tuple` cols must be a non-empty positional tuple"]
        errs: list[str] = []
        for item in cpos:
            cname = _parse_exact_typ_str_lit(item)
            if cname is None or not CSV_TABLE_COL_RE.fullmatch(cname):
                errs.append(f"{where}: aod-csv-table `tuple` column {item!r} must be a literal column identifier")
        return errs
    if kind == "slot":
        if keys != {"kind", "edge", "sigma"}:
            return [f"{where}: aod-csv-table `slot` spec must have exact keys (kind, edge, sigma), got {sorted(keys)}"]
        return _check_col_key("edge") + _check_col_key("sigma")
    if kind == "sweep-shed":
        if keys != {"kind", "sweep", "shed"}:
            return [f"{where}: aod-csv-table `sweep-shed` spec must have exact keys (kind, sweep, shed), got {sorted(keys)}"]
        return _check_col_key("sweep") + _check_col_key("shed")
    if kind == "math-eq":
        if keys != {"kind", "lhs", "col"}:
            return [f"{where}: aod-csv-table `math-eq` spec must have exact keys (kind, lhs, col), got {sorted(keys)}"]
        errs = _check_col_key("col")
        if not _is_exact_typ_content_block(nd["lhs"]):
            errs.append(f"{where}: aod-csv-table `math-eq` lhs must be a literal content block [...]")
        return errs
    if kind == "union-cur":
        if not ({"kind", "union", "cur"} <= keys <= {"kind", "union", "cur", "lhs"}):
            return [f"{where}: aod-csv-table `union-cur` spec keys {sorted(keys)} not allowed"]
        errs = _check_col_key("union") + _check_col_key("cur")
        if "lhs" in nd and not _is_exact_typ_content_block(nd["lhs"]):
            errs.append(f"{where}: aod-csv-table `union-cur` lhs must be a literal content block [...]")
        return errs
    if kind == "when":
        if keys != {"kind", "col", "eq", "then", "otherwise"}:
            return [f"{where}: aod-csv-table `when` spec must have exact keys (kind, col, eq, then, otherwise), got {sorted(keys)}"]
        errs = _check_col_key("col")
        if _parse_exact_typ_str_lit(nd["eq"]) is None:
            errs.append(f"{where}: aod-csv-table `when` eq must be a string literal")
        errs.extend(_validate_csv_cell_spec(where, nd["then"], depth + 1))
        errs.extend(_validate_csv_cell_spec(where, nd["otherwise"], depth + 1))
        return errs
    return [f"{where}: unsupported aod-csv-table cell spec kind {kind!r}"]


def _validate_csv_table_policy(where: str, named: dict[str, str], pos: list[str]) -> list[str]:
    """Strictly validate #aod-csv-table path, typography, geometry, and declarative cell specs."""
    errs: list[str] = []
    if len(pos) != 1:
        return [f"{where}: aod-csv-table requires exactly 1 positional literal CSV path"]
    csv_path = _parse_exact_typ_str_lit(pos[0])
    if csv_path is None or not CSV_TABLE_PATH_RE.fullmatch(csv_path):
        errs.append(
            f"{where}: aod-csv-table path {pos[0]!r} must be a literal matching ^/manual/data/boundary_sadar/[a-z0-9_]+\\.csv$"
        )
    if "size" in named and named["size"].strip() not in CONTENT_TEXT_SIZES:
        errs.append(f"{where}: aod-csv-table size {named['size']!r} outside the reviewed sizes")
    if "inset" in named:
        errs.extend(_validate_table_inset(where, named["inset"]))

    def _split_tuple(arg_name: str, *, allow_empty: bool = False) -> list[str] | None:
        raw = named.get(arg_name, "").strip()
        if not (raw.startswith("(") and raw.endswith(")") and _typ_balanced(raw, 0, "(", ")") == len(raw)):
            errs.append(f"{where}: aod-csv-table `{arg_name}` must be a literal tuple (...)")
            return None
        nd, items = _typ_split_args(raw[1:-1])
        if nd or (not allow_empty and not items):
            errs.append(f"{where}: aod-csv-table `{arg_name}` must be a non-empty positional tuple")
            return None
        return items

    cols = _split_tuple("columns")
    aligns = _split_tuple("align")
    headers = _split_tuple("headers", allow_empty=True)
    cells = _split_tuple("cells")

    if cols is not None:
        for c in cols:
            cs = c.strip()
            if cs != "auto" and _parse_positive_length(cs, ("fr", "%", "pt", "cm", "mm", "em")) is None:
                errs.append(f"{where}: aod-csv-table column width {c!r} is not `auto` or a positive literal length")
    if aligns is not None:
        for a in aligns:
            if a.strip() not in CSV_TABLE_ALIGN_VALUES:
                errs.append(f"{where}: aod-csv-table align value {a!r} not in {sorted(CSV_TABLE_ALIGN_VALUES)}")
    if headers is not None:
        for h in headers:
            if not _is_exact_typ_content_block(h):
                errs.append(f"{where}: aod-csv-table header {h[:40]!r} must be a literal content block [...]")
    if cells is not None:
        for cell in cells:
            errs.extend(_validate_csv_cell_spec(where, cell, 0))
    if cols is not None and aligns is not None and headers is not None and cells is not None:
        if not (len(cols) == len(aligns) == len(cells) and len(headers) in (0, len(cols))):
            errs.append(
                f"{where}: aod-csv-table arity mismatch (columns={len(cols)}, align={len(aligns)}, "
                f"headers={len(headers)}, cells={len(cells)})"
            )

    has_fcol = "filter-col" in named
    has_fvals = "filter-values" in named
    if has_fcol != has_fvals:
        errs.append(f"{where}: aod-csv-table must provide both `filter-col` and `filter-values` together")
    elif has_fcol and has_fvals:
        fc = _parse_exact_typ_str_lit(named["filter-col"])
        if fc is None or not CSV_TABLE_COL_RE.fullmatch(fc):
            errs.append(f"{where}: aod-csv-table `filter-col` must be a literal column identifier")
        fvals = _split_tuple("filter-values")
        if fvals is not None:
            for fv in fvals:
                if _parse_exact_typ_str_lit(fv) is None:
                    errs.append(f"{where}: aod-csv-table `filter-values` item {fv!r} must be a string literal")
    return errs


def scan_typst_events(text: str) -> list[tuple]:
    """Mode-aware scan of Typst source: (mode, kind, name, named_args, positional_args, line).

    mode: 'markup#' / 'math#' (code introduced by '#'), 'code' (inside code arguments/blocks),
    'math' (bare math-mode function call). kind: 'call', 'ref', 'kw', 'set', or 'forbidden_expr'.
    """
    events: list[tuple] = []
    n_text = len(text)

    def line_of(i: int) -> int:
        return text.count("\n", 0, i) + 1

    def code_expr(i: int, mode: str) -> int:
        m = _TYP_IDENT.match(text, i)
        if not m:
            if i < n_text and text[i] in "{(":
                op, cl = ("{", "}") if text[i] == "{" else ("(", ")")
                j = _typ_balanced(text, i, op, cl)
                if op == "(":
                    events.append((mode, "forbidden_expr", "(", {}, [], line_of(i)))
                code_block(i + 1, j - 1)
                return j
            return i
        name = m.group(0)
        j = m.end()
        head = name.split(".")[0]
        if head in _TYP_KEYWORDS:
            k, depth = j, 0
            while k < n_text:
                c = text[k]
                if c == '"':
                    k = _typ_skip_string(text, k)
                    continue
                if c in "([{":
                    depth += 1
                elif c in ")]}":
                    if depth == 0:
                        break
                    depth -= 1
                elif depth == 0 and c in "\n;":
                    break
                k += 1
            stmt = text[j:k]
            if head == "set":
                ms = _TYP_IDENT.match(stmt.lstrip())
                named: dict[str, str] = {}
                pos: list[str] = []
                pa = stmt.find("(")
                if pa >= 0:
                    pe = _typ_balanced(stmt, pa, "(", ")")
                    named, pos = _typ_split_args(stmt[pa + 1:pe - 1])
                events.append((mode, "set", ms.group(0) if ms else "", named, pos, line_of(i)))
            elif head not in ("none", "auto", "true", "false", "in", "not", "and", "or", "else"):
                events.append((mode, "kw", head, {}, [stmt.strip()[:200]], line_of(i)))
            code_block(j, k)
            return k
        named, pos = {}, []
        called = False
        while j < n_text and text[j] in "([":
            if text[j] == "(":
                e = _typ_balanced(text, j, "(", ")")
                n2, p2 = _typ_split_args(text[j + 1:e - 1])
                named.update(n2)
                pos += p2
                code_block(j + 1, e - 1)
            else:
                e = _typ_balanced(text, j, "[", "]")
                markup(j + 1, e - 1)
            j = e
            called = True
            mm = re.match(r"\.([A-Za-z_][A-Za-z0-9_-]*)", text[j:])
            if mm and j + mm.end() < n_text and text[j + mm.end()] in "([":
                events.append((mode, "call", name, named, pos, line_of(i)))
                name = name + "()." + mm.group(1)
                named, pos = {}, []
                j += mm.end()
        events.append((mode, "call" if called else "ref", name, named, pos, line_of(i)))
        return j

    def code_block(a: int, b: int) -> None:
        i = a
        while i < b:
            c = text[i]
            if c == '"':
                i = _typ_skip_string(text, i)
                continue
            if c == "`":
                i = _typ_skip_raw(text, i)
                continue
            if text.startswith("//", i) and (i == 0 or text[i - 1] != ":"):
                k = text.find("\n", i)
                i = b if k < 0 or k > b else k
                continue
            if text.startswith("/*", i):
                k = text.find("*/", i + 2)
                i = b if k < 0 else k + 2
                continue
            if c == "(":
                e = _typ_balanced(text, i, "(", ")")
                if e < b and text[e] in "([":
                    events.append(("code", "forbidden_expr", "(", {}, [], line_of(i)))
                code_block(i + 1, min(e - 1, b))
                i = e
                continue
            if c == "[":
                e = _typ_balanced(text, i, "[", "]")
                markup(i + 1, e - 1)
                i = e
                continue
            if c == "$":
                e = _typ_math_end(text, i + 1, b)
                math(i + 1, e)
                i = e + 1
                continue
            ml = re.match(r"<[A-Za-z0-9_:.-]+>", text[i:])
            if c == "<" and ml:
                i += ml.end()
                continue
            m = _TYP_IDENT.match(text, i)
            if m and (i == 0 or not (text[i - 1].isalnum() or text[i - 1] in "_-.")):
                # Skip named-argument / dictionary keys (`key: value`, not `::`).
                k_after = m.end()
                while k_after < b and text[k_after] in " \t":
                    k_after += 1
                if k_after < b and text[k_after] == ":" and (k_after + 1 >= b or text[k_after + 1] != ":"):
                    i = k_after + 1
                    continue
                i = code_expr(i, "code")
                continue
            i += 1

    def math(a: int, b: int) -> None:
        i = a
        while i < b:
            c = text[i]
            if c == "\\":
                i += 2
                continue
            if c == '"':
                i = _typ_skip_string(text, i)
                continue
            if c == "#":
                i = code_expr(i + 1, "math#")
                continue
            m = _TYP_IDENT.match(text, i)
            if m and (i == 0 or not (text[i - 1].isalnum() or text[i - 1] == "_")):
                j = m.end()
                if j < b and text[j] == "(":
                    e = _typ_balanced(text, j, "(", ")", skip_math=False)
                    named, pos = _typ_split_args(text[j + 1:e - 1])
                    events.append(("math", "call", m.group(0), named, pos, line_of(i)))
                    math(j + 1, e - 1)
                    i = e
                    continue
                i = j
                continue
            i += 1

    def markup(a: int, b: int) -> None:
        i = a
        while i < b:
            c = text[i]
            if c == "\\":
                i += 2
                continue
            if c == "`":
                i = _typ_skip_raw(text, i)
                continue
            if text.startswith("//", i) and (i == 0 or text[i - 1] != ":"):
                k = text.find("\n", i)
                i = b if k < 0 or k > b else k
                continue
            if text.startswith("/*", i):
                k = text.find("*/", i + 2)
                i = b if k < 0 else k + 2
                continue
            if c == "$":
                e = _typ_math_end(text, i + 1, b)
                math(i + 1, e)
                i = e + 1
                continue
            if c == "#":
                i = code_expr(i + 1, "markup#")
                continue
            i += 1

    markup(0, n_text)
    return events


def _has_forbidden_segment(name: str) -> bool:
    return any(seg.rstrip("_") in EVALUATION_FORBIDDEN_CALLS for seg in name.split("."))


def _content_policy_violations(rel: str, text: str, typst_targets: set[str]) -> tuple[list[str], int]:
    violations: list[str] = []
    events = scan_typst_events(text)
    base_dir = posixpath.dirname(rel)
    for mode, kind, name, named, pos, line in events:
        where = f"{rel}:{line}"
        if kind == "forbidden_expr":
            violations.append(f"{where}: parenthesized expression/callee `{name}...` is forbidden in content files")
            continue
        if kind == "kw":
            if name in CONTENT_FORBIDDEN_KEYWORDS:
                violations.append(f"{where}: forbidden `{name}` in content file ({pos[0][:80]!r})")
            elif name == "import":
                m_imp = re.fullmatch(r'"([^"]+)"\s*:\s*\*', pos[0].strip())
                tgt = posixpath.normpath(posixpath.join(base_dir, m_imp.group(1))) if m_imp else ""
                allowed_imports = ("typst/preamble.typ", "typst/manual/preamble.typ")
                if rel == "typst/lib/diagrams/solar_system_spine.typ":
                    allowed_imports = ("typst/manual/preamble.typ",)
                elif rel.startswith("typst/lib/diagrams/"):
                    allowed_imports = ("typst/lib/aod_schema.typ",)
                if tgt not in allowed_imports:
                    violations.append(f"{where}: import other than the surface preamble ({pos[0][:80]!r})")
            elif name == "include":
                m_inc = re.fullmatch(r'"([^"]+)"', pos[0].strip())
                tgt = posixpath.normpath(posixpath.join(base_dir, m_inc.group(1))) if m_inc else ""
                if tgt not in typst_targets:
                    violations.append(f"{where}: include of a file outside the manifest ({pos[0][:80]!r})")
            else:
                violations.append(f"{where}: unexpected keyword `{name}` in content file")
            continue
        if any(p.startswith("..") for p in pos):
            violations.append(f"{where}: argument spread `..` is forbidden on `{name}` in content files")
        if kind == "set":
            allowed = CONTENT_SET_ALLOWLIST.get(name)
            if allowed is None or not set(named) <= allowed or pos:
                violations.append(f"{where}: set rule `set {name}({', '.join(sorted(named))})` is not content-neutral")
            if name == "text" and named.get("size") not in CONTENT_TEXT_SIZES:
                violations.append(f"{where}: set text size {named.get('size')!r} outside the reviewed sizes")
            continue
        bad_args = sorted(set(named) & EVALUATION_FORBIDDEN_ARGS)
        if bad_args:
            violations.append(f"{where}: forbidden styling argument(s) {bad_args} on `{name}`")
        if kind != "call":
            if _has_forbidden_segment(name):
                violations.append(f"{where}: reference to evaluation-altering function `{name}`")
            continue
        if mode == "math":
            if _has_forbidden_segment(name):
                violations.append(f"{where}: forbidden math-mode call `{name}(...)`")
            continue
        allowed = CONTENT_CALL_ALLOWLIST.get(name)
        if allowed is None:
            violations.append(f"{where}: call `{name}` is not in the content allowlist")
            continue
        extra = sorted(set(named) - allowed)
        if extra:
            violations.append(f"{where}: `{name}` with non-allowlisted argument(s) {extra}")
        if name == "text" and named.get("size") not in CONTENT_TEXT_SIZES:
            violations.append(f"{where}: text size {named.get('size')!r} outside the reviewed sizes")
        if name == "table" and "inset" in named:
            violations.extend(_validate_table_inset(where, named["inset"]))
        if name == "aod-csv-table":
            violations.extend(_validate_csv_table_policy(where, named, pos))
        if name == "aod-raw-wrap":
            if len(pos) != 1 or _parse_exact_typ_str_lit(pos[0]) is None:
                violations.append(f"{where}: `aod-raw-wrap` requires exactly 1 literal string argument")
        if name == "aod-nowrap" and pos:
            violations.append(f"{where}: `aod-nowrap` accepts only a content block [...] and no positional paren arguments")
        if name in POSITIVE_LENGTH_ARGS:
            for arg_k in POSITIVE_LENGTH_ARGS[name]:
                if arg_k in named and _parse_positive_length(named[arg_k]) is None:
                    violations.append(f"{where}: `{name}` argument `{arg_k}={named[arg_k]!r}` must be a positive literal length")
        if name == "aod-flowchart":
            violations.extend(_validate_flowchart_policy(where, named, pos))
        if name == "v" and not all(re.fullmatch(r"\d+(?:\.\d+)?(?:em|pt|fr)", p) for p in pos):
            violations.append(f"{where}: vertical spacing {pos!r} is not a non-negative literal length")
        if name in ("counter", "counter().update") and pos not in (["page"], ["1"]):
            violations.append(f"{where}: counter manipulation {pos!r} is not the reviewed page reset")
    return violations, len(events)


VECTOR_FIGURE_ALLOWED_KEYWORDS = frozenset({"import", "let", "for", "if"})
VECTOR_FIGURE_FORBIDDEN_IDENTIFIERS = frozenset({
    "eval", "regex", "read", "json", "toml", "xml", "yaml", "image", "cbor",
    "plugin", "sys", "std", "bibliography", "figure", "heading", "cite", "footnote",
    "link", "metadata", "raw", "include", "show", "set",
    "hide", "query", "state", "counter", "locate", "here", "layout", "measure", "selector",
})


def _strip_typst_comments_nested(text: str) -> str:
    """Strip Typst // line comments and nested /* ... */ block comments while preserving strings, raw spans, and line numbers."""
    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c == '"':
            j = _typ_skip_string(text, i)
            out.append(text[i:j])
            i = j
            continue
        if c == "`":
            j = _typ_skip_raw(text, i)
            out.append(text[i:j])
            i = j
            continue
        if text.startswith("//", i) and (i == 0 or text[i - 1] != ":"):
            k = text.find("\n", i)
            i = n if k < 0 else k
            continue
        if text.startswith("/*", i):
            depth = 1
            j = i + 2
            while j < n and depth > 0:
                if text.startswith("/*", j):
                    depth += 1
                    j += 2
                elif text.startswith("*/", j):
                    depth -= 1
                    j += 2
                else:
                    j += 1
            newlines = text[i:j].count("\n")
            out.append("\n" * newlines if newlines else " ")
            i = j
            continue
        out.append(c)
        i += 1
    return "".join(out)


def _vector_figure_policy_violations(rel: str, text: str, inv_entry: dict) -> list[str]:
    """Enforce strict mode-aware offline, no-show/set/include, no-aliasing, declared-literal-CSV-only policy."""
    violations: list[str] = []
    stripped = _strip_typst_comments_nested(text)
    if "@preview/" in stripped or "@local/" in stripped:
        violations.append(f"{rel}: external Typst package import is forbidden in offline vector figure")
    if re.search(r"(?<![A-Za-z0-9_-])std\.", stripped):
        violations.append(f"{rel}: `std.` module access is forbidden in vector figure component")

    declared_csvs = {
        d["path"]
        for d in inv_entry.get("data_sources", [])
        if isinstance(d, dict) and isinstance(d.get("path"), str) and d["path"].endswith(".csv")
    }

    events = scan_typst_events(stripped)
    import_count = 0
    valid_plots_import = False
    canvas_calls = 0

    for mode, kind, name, named, pos, line in events:
        where = f"{rel}:{line}"
        if kind == "forbidden_expr":
            violations.append(
                f"{where}: parenthesized/dynamic callee expression is forbidden in vector figure component"
            )
            continue
        if kind == "set":
            violations.append(f"{where}: forbidden `set` rule (`set {name}`) in vector figure component")
            continue
        if kind == "kw":
            if name == "show":
                violations.append(f"{where}: forbidden `show` rule in vector figure component")
            elif name == "include":
                violations.append(f"{where}: forbidden `include` directive in vector figure component")
            elif name == "import":
                import_count += 1
                stmt = pos[0].strip() if pos else ""
                if re.fullmatch(r'"/typst/lib/aod_plots\.typ"\s*:\s*\*', stmt):
                    valid_plots_import = True
                else:
                    violations.append(
                        f"{where}: vector figure may only contain the single `#import \"/typst/lib/aod_plots.typ\": *` "
                        f"(got `import {stmt[:80]}`)"
                    )
            elif name not in VECTOR_FIGURE_ALLOWED_KEYWORDS:
                violations.append(f"{where}: forbidden keyword `{name}` in vector figure component")
            continue

        # Check all modes including math-mode calls (e.g., `$ image(...) $` and `$ std.eval(...) $` compile in Typst!).
        segs = [seg.rstrip("()") for seg in name.split(".")]
        bad_segs = [seg for seg in segs if seg in VECTOR_FIGURE_FORBIDDEN_IDENTIFIERS]
        if bad_segs:
            violations.append(
                f"{where}: forbidden identifier/call `{name}` ({bad_segs[0]}) in vector figure component"
            )
            continue

        if "csv" in segs:
            if mode != "math" and kind == "call" and name == "csv":
                if any(a.strip().startswith("..") for a in pos) or any(k.startswith("..") for k in named):
                    violations.append(f"{where}: dynamic or non-literal csv(...) argument spread is forbidden")
                    continue
                extra_named = set(named) - {"row-type", "delimiter"}
                if extra_named:
                    violations.append(f"{where}: unexpected csv(...) named arguments {sorted(extra_named)}")
                    continue
                if len(pos) != 1:
                    violations.append(
                        f"{where}: dynamic or non-literal csv(...) call is forbidden in vector figure component (pos={pos!r})"
                    )
                    continue
                m_lit = re.fullmatch(r'"(/[^"\n]+)"', pos[0].strip())
                if m_lit is None:
                    violations.append(
                        f"{where}: dynamic or non-literal csv(...) call is forbidden in vector figure component: {pos[0]!r}"
                    )
                    continue
                raw_p = m_lit.group(1)
                rel_csv = raw_p.lstrip("/")
                if rel_csv not in declared_csvs:
                    violations.append(
                        f"{where}: unauthorized csv({raw_p!r}) outside declared figure_inventory data_sources {sorted(declared_csvs)}"
                    )
            elif mode != "math" and kind == "call" and name.startswith("csv()."):
                # Chained method on an already-validated direct csv(...) call (e.g. .filter(...).sorted(...))
                pass
            else:
                violations.append(
                    f"{where}: aliasing or non-direct reference to `csv` (`{name}`, kind={kind}) is forbidden in vector figure component"
                )
            continue

        if mode != "math" and kind == "call" and name == "aod-canvas":
            canvas_calls += 1

    if import_count != 1 or not valid_plots_import:
        msg = (
            f"{rel}: vector figure may only contain the single `#import \"/typst/lib/aod_plots.typ\": *` "
            f"(found {import_count} import directive(s))"
        )
        if not any("may only contain the single `#import" in v for v in violations):
            violations.append(msg)
    if canvas_calls != 1:
        violations.append(f"{rel}: vector figure must invoke #aod-canvas(...) exactly once (got {canvas_calls})")
    if not (
        re.search(r"#let\s+fig-width-cm\s*=\s*[0-9]+(?:\.[0-9]+)?\b", stripped)
        and re.search(r"#let\s+fig-height-cm\s*=\s*[0-9]+(?:\.[0-9]+)?\b", stripped)
    ):
        violations.append(f"{rel}: vector figure must declare literal fig-width-cm and fig-height-cm")
    return violations


def verify_typst_evaluation_policy(root: Path, manifest: dict) -> dict:
    """Gate A2: pin evaluation-defining files and constrain every Typst content and figure file."""
    targets = {e["typst_target"] for e in manifest["active_source_map"]}
    pins = _NATIVE_PINS.get(native_edition(root))
    if pins:
        require(manifest["native_additions"] == pins.units, "Native inventory mismatch")
        for unit in pins.units:
            targets.add(unit["typst_target"])
    diagram_components: dict[str, str] = manifest.get("diagram_components", {})
    diagram_files = set(diagram_components)
    vector_figure_components: dict[str, str] = manifest.get("vector_figure_components", {})
    vector_figure_files = set(vector_figure_components)
    inv_map = _load_figure_inventory_map(root)

    # 1. Every active Typst unit, shared diagram component, and native vector figure matches its manifest digest.
    for e in manifest["active_source_map"]:
        p = root / e["typst_target"]
        require(p.is_file(), f"Manifest Typst target missing: {e['typst_target']}")
        require(
            sha256_file(p) == e["typst_sha256"],
            f"Typst unit digest differs from typst/manifest.json: {e['typst_target']}",
        )
    for rel, expected_sha in sorted(diagram_components.items()):
        p = root / rel
        require(p.is_file(), f"Manifest Typst diagram component missing: {rel}")
        require(
            sha256_file(p) == expected_sha,
            f"Typst diagram component digest differs from typst/manifest.json: {rel}",
        )
    for rel, expected_sha in sorted(vector_figure_components.items()):
        p = root / rel
        require(p.is_file(), f"Manifest Typst vector figure component missing: {rel}")
        require(
            sha256_file(p) == expected_sha,
            f"Typst vector figure component digest differs from typst/manifest.json: {rel}",
        )
        require(
            rel in inv_map,
            f"Vector figure component missing from typst/figure_inventory.json: {rel}",
        )
    if vector_figure_files:
        require(
            set(inv_map) == vector_figure_files,
            f"figure_inventory.json mismatch with manifest vector_figure_components: "
            f"extra={sorted(set(inv_map) - vector_figure_files)}, missing={sorted(vector_figure_files - set(inv_map))}",
        )
        inv_sha = manifest.get("figure_inventory_sha256")
        if inv_sha:
            require(
                sha256_file(root / "typst/figure_inventory.json") == inv_sha,
                "typst/figure_inventory.json digest differs from typst/manifest.json",
            )
    # 2. Evaluation-defining template/driver files are pinned by this verifier.
    for rel, digest in sorted(TRUSTED_TEMPLATE_SHA256.items()):
        if pins and rel == "typst/main.typ":
            digest = pins.files[rel]
        p = root / rel
        require(p.is_file(), f"Trusted Typst template file missing: {rel}")
        require(
            sha256_file(p) == digest,
            f"Trusted Typst template/driver changed (evaluation semantics are pinned by the verifier): {rel}",
        )
    # 3. The Typst file set is exactly the manifest units + shared diagrams + vector figures + pinned templates.
    on_disk = {str(p.relative_to(root)).replace(os.sep, "/") for p in (root / "typst").rglob("*.typ")}
    declared = targets | set(TRUSTED_TEMPLATE_SHA256) | diagram_files | vector_figure_files
    require(
        on_disk == declared,
        f"Undeclared or missing Typst files: extra={sorted(on_disk - declared)}, missing={sorted(declared - on_disk)}",
    )
    # 4. Mode-aware allowlist over content files and shared diagram components; strict offline/CSV policy on vector figures.
    allowed_includes = targets | diagram_files | vector_figure_files
    violations: list[str] = []
    files_checked = 0
    events_checked = 0
    for rel in sorted((targets - set(TRUSTED_TEMPLATE_SHA256)) | diagram_files):
        if pins in _MANUAL10_PINS and rel in TASK10_SLICES:
            original, insertion = _manual10_split(root, rel, task13=pins in (_TASK13, _TASK14, _TASK15))
            content = original.decode("utf-8")
            events_checked += len(scan_typst_events(insertion))
        elif pins in (_TASK13, _TASK14, _TASK15) and rel.endswith("/02_hydrogen_facing_shell_tests.typ"):
            # Only the sealed IO-free computation can use local functions. Keep
            # the ordinary policy on the rest of this unit, including all CSV calls.
            raw = (root / rel).read_bytes()
            calc, = [s for s in _task13_delta(root)["units"][rel]["reverse"]
                     if not s["restore"] and s["lines"]]
            i = calc["line"] - 1
            j = i + calc["lines"]
            lines = raw.splitlines(keepends=True)
            insertion = b"".join(lines[i:j])
            require(hashlib.sha256(insertion).hexdigest() == calc["sha256"],
                    "Ordered content/math parity mismatch in native contact calculation")
            content = b"".join(lines[:i] + lines[j:]).decode("utf-8")
            events_checked += len(scan_typst_events(insertion.decode("utf-8")))
        else:
            content = (root / rel).read_text(encoding="utf-8")
        v_list, n_ev = _content_policy_violations(rel, content, allowed_includes)
        violations += v_list
        files_checked += 1
        events_checked += n_ev
    for rel in sorted(vector_figure_files):
        violations += _vector_figure_policy_violations(rel, (root / rel).read_text(encoding="utf-8"), inv_map[rel])
        files_checked += 1
    require(
        not violations,
        "Typst evaluation policy violation(s) in content files:\n  " + "\n  ".join(violations[:25]),
    )
    # A forbidden rule may introduce newlines before a peer citation. Report
    # the rule first, then enforce the complete native layer and peer order.
    if pins:
        _guard_additions(root, pins)
    if pins in (_TASK13, _TASK14, _TASK15):
        _task13_sources(root)
    if pins:
        for path, digest in pins.files.items():
            require(sha256_file(root / path) == digest, f"Pinned native input mismatch in {path}")
        require(sha256_file(root / "typst/manifest.json") == pins.manifest
                and manifest == json.loads((root / "typst/manifest.json").read_bytes()),
                "Pinned native manifest mismatch")
    return {
        "manual_csv_files": _manual10_csv(root) if pins in _MANUAL10_PINS else None,
        "trusted_template_files_pinned": len(TRUSTED_TEMPLATE_SHA256),
        "diagram_components_pinned": len(diagram_files),
        "vector_figure_components_pinned": len(vector_figure_files),
        "manifest_typst_digests_enforced": len(targets),
        "content_files_policy_checked": files_checked,
        "content_events_checked": events_checked,
        "content_policy_violations": 0,
    }


# =============================================================================
# Gate B: Ordered Source-Bound Prose, Punctuation, Code, & All-Math AST Parity
# =============================================================================

def verify_source_and_content_parity(
    root: Path,
    manifest: dict,
    baseline_root: Path | None = None,
    check_generated_latex: bool = True,
    typst_bin: str | None = None,
) -> dict:
    b_root, tmp_base = _resolve_baseline_root(root, baseline_root)
    try:
        return _verify_source_and_content_parity_impl(
            root=root,
            manifest=manifest,
            b_root=b_root,
            check_generated_latex=check_generated_latex,
            typst_bin=typst_bin,
        )
    finally:
        if tmp_base is not None:
            tmp_base.cleanup()


def _verify_source_and_content_parity_impl(
    root: Path,
    manifest: dict,
    b_root: Path,
    check_generated_latex: bool,
    typst_bin: str | None,
) -> dict:
    audit_mod = load_module(root, "aod_audit_scientific_sources", "scripts/audit_scientific_sources.py")
    active_tex_main, main_parts = audit_mod.include_graph(b_root, "main", representation="tex")
    active_tex_manual, manual_parts = audit_mod.include_graph(b_root, "manual", representation="tex")
    active_tex_all = set(active_tex_main) | set(active_tex_manual)
    require(len(active_tex_main) == 21, f"Expected 21 active Main TeX files, got {len(active_tex_main)}")
    require(len(active_tex_manual) == 27, f"Expected 27 active Manual TeX files, got {len(active_tex_manual)}")

    src_map = {entry["tex_source"]: entry for entry in manifest["active_source_map"]}
    require(set(src_map) == active_tex_all,
            f"Manifest active_source_map mismatch: missing={sorted(active_tex_all - set(src_map))}, extra={sorted(set(src_map) - active_tex_all)}")

    pins = _NATIVE_PINS.get(native_edition(root))
    typ_main_files = resolve_typst_includes(root, "typst/main.typ")
    if pins:
        for item in pins.units:
            require(typ_main_files.count(item["typst_target"]) == 1, "Missing or repeated native unit")
    typ_manual_files = resolve_typst_includes(root, "typst/manual/main.typ")
    for tex_rel in active_tex_main:
        t_rel = src_map[tex_rel]["typst_target"]
        require(t_rel in typ_main_files, f"Main Typst source unit not included by typst/main.typ: {t_rel}")
    for tex_rel in active_tex_manual:
        t_rel = src_map[tex_rel]["typst_target"]
        require(t_rel in typ_manual_files, f"Manual Typst source unit not included by typst/manual/main.typ: {t_rel}")

    # 1. Check all 7 immutable table counterparts cell-by-cell
    table_stats: dict[str, dict[str, int]] = {}
    tex_table_rows_cache: dict[str, list[list[str]]] = {}
    for tbl_tex in IMMUTABLE_MANUAL_TABLES:
        require(tbl_tex in src_map, f"Immutable table missing from manifest: {tbl_tex}")
        tbl_typ = src_map[tbl_tex]["typst_target"]
        require(tbl_typ in typ_manual_files, f"Immutable table counterpart not included by Manual: {tbl_typ}")
        tex_rows = extract_tex_table_rows(b_root / tbl_tex)
        typ_rows = extract_typst_table_rows(root / tbl_typ, root=root)
        require(
            tex_rows == typ_rows,
            f"Table cell parity mismatch for {tbl_tex} vs {tbl_typ}:\n  TeX={tex_rows[:3]}\n  Typ={typ_rows[:3]}",
        )
        tex_table_rows_cache[tbl_tex] = tex_rows
        table_stats[tbl_tex] = {"rows": len(tex_rows), "cols": len(tex_rows[0]) if tex_rows else 0}

    # 2. Check all 218 baseline + 3 post-baseline Main labeled equations with recursive-descent Math AST (preserving grouping!)
    tex_main_eqs = extract_tex_equations(main_parts)
    tex_manual_eqs = extract_tex_equations(manual_parts)
    typ_main_eqs = extract_typst_equations([root / f for f in typ_main_files])
    typ_manual_eqs = extract_typst_equations([root / f for f in typ_manual_files])
    typ_main_ext_eqs = extract_typst_equations(
        [root / f for f in sorted(POST_BASELINE_MAIN_EXTENSION_UNITS | POST_BASELINE_COMPACTED_MAIN_UNITS)]
    )

    eq_counts: dict[str, int] = {}
    base_asts_by_surface: dict[str, dict[str, tuple[tuple, str | None]]] = {"main": {}, "manual": {}}
    for surface, t_eqs, y_eqs, extra_eq_labels in (
        ("main", tex_main_eqs, typ_main_eqs, POST_BASELINE_MAIN_EQUATION_LABELS),
        ("manual", tex_manual_eqs, typ_manual_eqs, frozenset()),
    ):
        require(
            not (extra_eq_labels & set(t_eqs)),
            f"{surface} post-baseline equation label collides with baseline: {sorted(extra_eq_labels & set(t_eqs))}",
        )
        expected_eq_labels = set(t_eqs) | extra_eq_labels
        require(
            expected_eq_labels == set(y_eqs),
            f"{surface} labeled equation set mismatch: missing={sorted(expected_eq_labels - set(y_eqs))}, extra={sorted(set(y_eqs) - expected_eq_labels)}",
        )
        if extra_eq_labels:
            require(
                extra_eq_labels <= set(typ_main_ext_eqs),
                f"{surface} post-baseline equation label(s) outside declared extension units: {sorted(extra_eq_labels - set(typ_main_ext_eqs))}",
            )
        for lbl in sorted(t_eqs):
            t_body, t_tag = t_eqs[lbl]
            y_body, y_tag = y_eqs[lbl]
            require(t_tag == y_tag, f"Equation tag mismatch for {lbl}: TeX={t_tag!r} vs Typ={y_tag!r}")
            t_ast, t_unsup = parse_tex_math_ast(t_body)
            y_ast, y_unsup = parse_typst_math_ast(y_body)
            require(not t_unsup and not y_unsup, f"Unsupported math construct in {lbl}: tex={t_unsup}, typ={y_unsup}")
            require(
                t_ast == y_ast,
                f"Equation structure mismatch for {lbl}:\n  TeX AST={t_ast}\n  Typ AST={y_ast}",
            )
            base_asts_by_surface[surface][lbl] = (t_ast, t_tag)
        for lbl in sorted(extra_eq_labels):
            y_body, y_tag = y_eqs[lbl]
            y_ast, y_unsup = parse_typst_math_ast(y_body)
            require(not y_unsup, f"Unsupported math construct in post-baseline {lbl}: typ={y_unsup}")
            base_asts_by_surface[surface][lbl] = (y_ast, y_tag)
        eq_counts[surface] = len(base_asts_by_surface[surface])

    # 3. Check ALL 44 active content files (ordered words >= 1 char, case-exact, punctuation,
    #    verbatim commands/paths, references, citations, AND all ~2,897 inline+display Math ASTs!)
    ordered_files_checked = 0
    total_ordered_tokens = 0
    total_math_asts = 0
    total_code_tokens = 0
    total_image_bindings = 0
    total_flowcharts = 0
    qualifier_totals: dict[str, int] = {q: 0 for q in SCIENTIFIC_QUALIFIERS}
    prose_clauses_by_surface: dict[str, list[tuple[str, str]]] = {"main": [], "manual": []}
    cli_commands_by_surface: dict[str, list[str]] = {"main": [], "manual": []}
    active_source_vocab: set[str] = set()
    post_baseline_tex_rels: set[str] = set()
    post_baseline_token_streams: dict[str, list[list[str]]] = {"main": [], "manual": []}
    toc_heading_words: dict[str, list[str]] = {"main": [], "manual": []}

    all_post_baseline_units = (
        POST_BASELINE_MAIN_EXTENSION_UNITS
        | POST_BASELINE_MANUAL_EXTENSION_UNITS
        | POST_BASELINE_COMPACTED_MANUAL_UNITS
        | POST_BASELINE_COMPACTED_MAIN_UNITS
    )

    def _collect_math_ast_words(node, *, include_sym: bool) -> list[str]:
        words: list[str] = []
        if isinstance(node, tuple):
            if len(node) == 2 and isinstance(node[1], str):
                if node[0] == "text" or (include_sym and node[0] == "sym"):
                    parts = re.findall(r"[A-Za-z]+", node[1])
                    words.extend(parts)
                    if include_sym and len(parts) > 1:
                        words.append("".join(parts))
            else:
                child_parts: list[str] = []
                for item in node:
                    sub = _collect_math_ast_words(item, include_sym=include_sym)
                    words.extend(sub)
                    child_parts.extend(sub)
                if include_sym:
                    for k in (2, 3):
                        for idx_w in range(len(child_parts) - k + 1):
                            joined = "".join(child_parts[idx_w:idx_w + k])
                            if 4 <= len(joined) <= 24:
                                words.append(joined)
        return words

    inv_map_all = _load_figure_inventory_map(root)
    authored_pdf_rels = {
        item["target_exported_pdf"].removeprefix("latex/"): item
        for item in inv_map_all.values()
        if item.get("conversion_status") == "AUTHORED_NATIVE_VECTOR"
    }

    for tex_rel, entry in sorted(src_map.items()):
        if tex_rel in ("main.tex", "preamble.tex", "manual/main.tex", "manual/preamble.tex"):
            continue
        typ_rel = entry["typst_target"]
        tex_text = (b_root / tex_rel).read_text(encoding="utf-8")
        typ_text = _inline_typst_diagram_includes(
            root, typ_rel, _task08_inherited(root, typ_rel, pins)
        )

        t_toks, t_unsup = extract_tex_ordered(tex_text, tex_rel)
        y_toks, y_unsup = extract_typst_ordered(typ_text, typ_rel, root=root)
        require(not t_unsup, f"Unsupported TeX math constructs in {tex_rel}: {sorted(set(t_unsup))}")
        require(not y_unsup, f"Unsupported Typst math constructs in {typ_rel}: {sorted(set(y_unsup))}")

        if typ_rel in (POST_BASELINE_MANUAL_EXTENSION_UNITS | POST_BASELINE_MAIN_EXTENSION_UNITS):
            yi = 0
            yn = len(y_toks)
            missing_idx = None
            for ti, ttk in enumerate(t_toks):
                while yi < yn and y_toks[yi] != ttk:
                    yi += 1
                if yi == yn:
                    missing_idx = ti
                    break
                yi += 1
            if missing_idx is not None:
                ctx_t = t_toks[max(0, missing_idx - 2):min(len(t_toks), missing_idx + 3)]
                raise ValueError(
                    f"Ordered content/math parity mismatch in {tex_rel} vs {typ_rel} "
                    f"(baseline token missing or reordered at tex[{missing_idx}]={t_toks[missing_idx]!r}):\n"
                    f"  TeX={ctx_t}"
                )
        elif typ_rel in POST_BASELINE_COMPACTED_MAIN_UNITS:
            base_imgs = [tk for tk in t_toks if tk[0] == "IMG"]
            cand_imgs = [tk for tk in y_toks if tk[0] == "IMG" and tk[1] not in authored_pdf_rels]
            require(
                base_imgs == cand_imgs,
                f"Ordered content/math parity mismatch in {tex_rel} vs {typ_rel}: "
                f"figure sequence changed base={base_imgs} vs typ={cand_imgs}",
            )
            base_math_set = {tk for tk in t_toks if tk[0] == "MATH"}
            pinned_extra_math = POST_BASELINE_COMPACTED_MAIN_INLINE_MATH.get(typ_rel, frozenset())
            actual_extra_math: set = set()
            y_math_seq: list[str] = []
            for mtk in y_toks:
                if mtk[0] == "MATH":
                    y_math_seq.append(_math_ast_sha256(mtk))
                    if mtk not in base_math_set:
                        if mtk not in pinned_extra_math:
                            raise ValueError(
                                f"Ordered content/math parity mismatch in {tex_rel} vs {typ_rel}: "
                                f"unverified math AST in compacted Main unit: {mtk!r}"
                            )
                        actual_extra_math.add(mtk)
            require(
                actual_extra_math == pinned_extra_math,
                f"Ordered content/math parity mismatch in {tex_rel} vs {typ_rel}: "
                f"pinned compacted Main inline math AST missing "
                f"({len(pinned_extra_math - actual_extra_math)} missing)",
            )
            actual_math_seq_sha = hashlib.sha256("\n".join(y_math_seq).encode("utf-8")).hexdigest()
            require(
                actual_math_seq_sha == POST_BASELINE_COMPACTED_MAIN_MATH_SEQ_SHA256[typ_rel],
                f"Ordered content/math parity mismatch in {tex_rel} vs {typ_rel}: "
                f"math AST sequence digest changed in compacted Main unit",
            )
            cand_qual_counts = {q: 0 for q in SCIENTIFIC_QUALIFIERS}
            for tk in y_toks:
                if tk[0] == "W":
                    lw = tk[1].lower()
                    if lw in cand_qual_counts:
                        cand_qual_counts[lw] += 1
            expected_qual_counts = POST_BASELINE_COMPACTED_MAIN_QUALIFIER_COUNTS[typ_rel]
            require(
                cand_qual_counts == expected_qual_counts,
                f"Ordered content/math parity mismatch in {tex_rel} vs {typ_rel}: "
                f"scientific qualifier count mismatch expected={expected_qual_counts} vs actual={cand_qual_counts}",
            )
        elif typ_rel in POST_BASELINE_COMPACTED_MANUAL_UNITS:
            base_imgs = [tk for tk in t_toks if tk[0] == "IMG"]
            cand_imgs = [tk for tk in y_toks if tk[0] == "IMG" and tk[1] not in authored_pdf_rels]
            require(
                base_imgs == cand_imgs,
                f"Ordered content/math parity mismatch in {tex_rel} vs {typ_rel}: "
                f"figure sequence changed base={base_imgs} vs typ={cand_imgs}",
            )
            base_fcs = [tk for tk in t_toks if tk[0] == "FLOWCHART"]
            cand_fcs = [tk for tk in y_toks if tk[0] == "FLOWCHART"]
            require(
                base_fcs == cand_fcs,
                f"Ordered content/math parity mismatch in {tex_rel} vs {typ_rel}: "
                f"FLOWCHART AST changed ('FLOWCHART') base={base_fcs} vs typ={cand_fcs}",
            )
            base_math_set = {tk for tk in t_toks if tk[0] == "MATH"}
            pinned_extra_math = POST_BASELINE_COMPACTED_MANUAL_INLINE_MATH.get(typ_rel, frozenset())
            actual_extra_math: set[str] = set()
            y_math_seq: list[str] = []
            for mtk in y_toks:
                if mtk[0] == "MATH":
                    mdig = _math_ast_sha256(mtk)
                    y_math_seq.append(mdig)
                    if mtk not in base_math_set:
                        if mdig not in pinned_extra_math:
                            raise ValueError(
                                f"Ordered content/math parity mismatch in {tex_rel} vs {typ_rel}: "
                                f"unverified math AST in compacted Manual unit: {mtk!r}"
                            )
                        actual_extra_math.add(mdig)
            require(
                actual_extra_math == pinned_extra_math,
                f"Ordered content/math parity mismatch in {tex_rel} vs {typ_rel}: "
                f"pinned compacted Manual inline math AST missing "
                f"({len(pinned_extra_math - actual_extra_math)} missing)",
            )
            actual_math_seq_sha = hashlib.sha256("\n".join(y_math_seq).encode("utf-8")).hexdigest()
            require(
                actual_math_seq_sha == POST_BASELINE_COMPACTED_MANUAL_MATH_SEQ_SHA256[typ_rel],
                f"Ordered content/math parity mismatch in {tex_rel} vs {typ_rel}: "
                f"math AST sequence digest changed in compacted Manual unit",
            )
            cand_cli = tuple(tk[1] for tk in y_toks if tk[0] == "CODE" and "--" in tk[1])
            require(
                cand_cli == POST_BASELINE_COMPACTED_MANUAL_CLI_TOKENS[typ_rel],
                f"Ordered content/math parity mismatch in {tex_rel} vs {typ_rel}: "
                f"CLI code token sequence changed expected={POST_BASELINE_COMPACTED_MANUAL_CLI_TOKENS[typ_rel]!r} "
                f"vs actual={cand_cli!r}",
            )
            cand_qual_counts = {q: 0 for q in SCIENTIFIC_QUALIFIERS}
            for tk in y_toks:
                if tk[0] == "W":
                    lw = tk[1].lower()
                    if lw in cand_qual_counts:
                        cand_qual_counts[lw] += 1
            expected_qual_counts = POST_BASELINE_COMPACTED_MANUAL_QUALIFIER_COUNTS[typ_rel]
            require(
                cand_qual_counts == expected_qual_counts,
                f"Ordered content/math parity mismatch in {tex_rel} vs {typ_rel}: "
                f"scientific qualifier count mismatch expected={expected_qual_counts} vs actual={cand_qual_counts}",
            )
        elif t_toks != y_toks:
            sm = difflib.SequenceMatcher(None, t_toks, y_toks)
            first_diff = next((op for op in sm.get_opcodes() if op[0] != "equal"), None)
            tag, i1, i2, j1, j2 = first_diff
            ctx_t = t_toks[max(0, i1 - 3):min(len(t_toks), i2 + 3)]
            ctx_y = y_toks[max(0, j1 - 3):min(len(y_toks), j2 + 3)]
            raise ValueError(
                f"Ordered content/math parity mismatch in {tex_rel} vs {typ_rel} "
                f"({tag} at tex[{i1}:{i2}] vs typ[{j1}:{j2}]):\n"
                f"  TeX={ctx_t}\n  Typ={ctx_y}"
            )

        ordered_files_checked += 1
        total_ordered_tokens += len(y_toks)
        total_math_asts += sum(1 for tk in y_toks if tk[0] == "MATH")
        total_code_tokens += sum(1 for tk in y_toks if tk[0] == "CODE")
        total_flowcharts += sum(1 for tk in y_toks if tk[0] == "FLOWCHART")
        for tk in y_toks:
            if tk[0] == "IMG":
                if tk[1] in authored_pdf_rels:
                    comp_rel = authored_pdf_rels[tk[1]]["target_typst_component"]
                    require(
                        (root / comp_rel).is_file(),
                        f"Authored native vector figure component missing for {tk[1]!r} in {typ_rel}",
                    )
                else:
                    require(
                        tk[1] in manifest["baseline_protected_sha256"] and (root / tk[1]).is_file(),
                        f"Figure image binding {tk[1]!r} in {typ_rel} is not a protected baseline image",
                    )
                total_image_bindings += 1

        surf = entry["surface"]
        # Historical parity above uses the recovered parent. Rendered clauses,
        # vocabulary, CLI and binding checks below describe the active edition.
        if pins in (_TASK13, _TASK14, _TASK15) and surf == "manual" and typ_rel in _task13_delta(root)["units"]:
            active_text = (root / typ_rel).read_text(encoding="utf-8")
            if typ_rel in TASK10_SLICES:
                # Keep Task 10 computations on their original AST, ordered-token
                # and evaluated metadata checks, outside the static prose lexer.
                _, worked = _manual10_split(root, typ_rel, task13=True)
                if typ_rel.endswith("/00_scope.typ"):
                    # The contact paragraph is inserted immediately before falsification.
                    head, sep, tail = worked.partition("#aod-paragraph[Falsification.]")
                    if pins in (_TASK14, _TASK15):
                        # Check the exact inherited block before parsing the new static closing prose.
                        parent = _through14(root, typ_rel, active_text.encode()).decode()
                        require(parent.count(sep + tail) == 1, "Lost Manual 10 scope derivation")
                        parts = (head,)
                    else:
                        parts = (head, sep + tail)
                else:
                    parts = (worked,)
                for part in parts:
                    require(active_text.count(part) == 1, f"Lost Manual 10 derivation in {typ_rel}")
                    active_text = active_text.replace(part, "")
            if typ_rel.endswith("/02_hydrogen_facing_shell_tests.typ"):
                # Function definitions have no printed spelling. Check the
                # byte-bound calculation and evaluated tables separately.
                active_text = re.sub(r"(?ms)^#let [^\n]*?= \{\n.*?^\}\n", "", active_text)
                active_text = re.sub(r"(?m)^#(?:let |metadata\(|assert\().*\n", "", active_text)
                # The static lexer treats inline function calls as empty prose.
                # Mark these printed scalar boundaries. The rendered check below
                # requires both totals and the removal control in full.
                for expr in ("#independent", "#coupled", "#total((0,))"):
                    active_text = active_text.replace(expr, "#raw(\"value\")")
            typ_text = _inline_typst_diagram_includes(root, typ_rel, active_text)
            y_toks, active_errors = extract_typst_ordered(typ_text, typ_rel, root=root)
            require(not active_errors, f"Unsupported Task 13 math in {typ_rel}: {active_errors}")
        is_post_unit = typ_rel in all_post_baseline_units
        if is_post_unit:
            post_baseline_tex_rels.add(tex_rel)
        unit_stream_with_breaks: list[str] = []
        unit_stream_dense: list[str] = []
        for tk in y_toks:
            if tk[0] == "W":
                lw = tk[1].lower()
                if lw in qualifier_totals:
                    qualifier_totals[lw] += 1
                w_parts = re.findall(r"[A-Za-z]+", tk[1])
                active_source_vocab.update(w_parts)
                if is_post_unit:
                    unit_stream_with_breaks.extend(w_parts)
                    unit_stream_dense.extend(w_parts)
            elif tk[0] == "CODE":
                if "--" in tk[1]:
                    cli_commands_by_surface[surf].append(tk[1])
                c_parts = re.findall(r"[A-Za-z]+", tk[1])
                active_source_vocab.update(c_parts)
                if is_post_unit:
                    unit_stream_with_breaks.extend(c_parts)
                    unit_stream_dense.extend(c_parts)
            elif tk[0] == "FLOWCHART":
                active_source_vocab.update(re.findall(r"[A-Za-z]+", str(tk[1])))
            elif tk[0] == "MATH" and is_post_unit:
                active_source_vocab.update(_collect_math_ast_words(tk[1], include_sym=True))
                m_text_words = _collect_math_ast_words(tk[1], include_sym=False)
                if m_text_words:
                    unit_stream_with_breaks.extend(m_text_words)
                    unit_stream_dense.extend(m_text_words)
                else:
                    unit_stream_with_breaks.append("|")
            elif tk[0] == "REF" and is_post_unit:
                ref_id = str(tk[1])
                if ref_id.startswith("main:"):
                    ref_words = ["Main"]
                    if ":sec:" in ref_id or ":subsec:" in ref_id:
                        ref_words.append("Section")
                    elif ":app:" in ref_id:
                        ref_words.append("Appendix")
                    elif ":tab:" in ref_id:
                        ref_words.append("Table")
                    elif ":fig:" in ref_id:
                        ref_words.append("Figure")
                elif ref_id.startswith("tab:"):
                    ref_words = ["Table"]
                elif ref_id.startswith("fig:"):
                    ref_words = ["Figure"]
                elif ref_id.startswith(("sec:", "subsec:")):
                    ref_words = ["Section"]
                elif ref_id.startswith("app:"):
                    ref_words = ["Appendix"]
                else:
                    ref_words = []
                if ref_words:
                    unit_stream_with_breaks.extend(ref_words)
                    unit_stream_dense.extend(ref_words)
                unit_stream_with_breaks.append("|")
            elif tk[0] == "P" and is_post_unit:
                unit_stream_with_breaks.append(tk[1])
            elif is_post_unit:
                unit_stream_with_breaks.append("|")

        if is_post_unit:
            post_baseline_token_streams[surf].append(unit_stream_with_breaks)
            post_baseline_token_streams[surf].append(unit_stream_dense)

        if tex_rel not in IMMUTABLE_MANUAL_TABLES:
            for hm in re.finditer(r"^=+\s+(.+)$", strip_typst_comments(typ_text), re.M):
                h_txt = re.sub(r"<[^>]+>", " ", hm.group(1))
                h_txt = re.sub(r"\$[^$]*\$", " | ", h_txt)
                toc_heading_words[surf].extend(re.findall(r"[A-Za-z]+|\|", h_txt))
                toc_heading_words[surf].append("|")
            if is_post_unit:
                gen_p = root / "latex" / tex_rel
                if check_generated_latex and gen_p.is_file():
                    b_toks, _ = extract_tex_ordered(gen_p.read_text(encoding="utf-8"), tex_rel, emit_boundaries=True)
                else:
                    b_toks, _ = extract_typst_ordered(typ_text, typ_rel, root=root, emit_boundaries=True)
            else:
                b_toks, _ = extract_tex_ordered(tex_text, tex_rel, emit_boundaries=True)
            cur_clause: list[str] = []
            for tk in b_toks:
                if tk[0] in ("W", "P"):
                    cur_clause.append(tk[1])
                else:
                    if sum(1 for x in cur_clause if x not in ";:.,?!") >= 3:
                        prose_clauses_by_surface[surf].append((tex_rel, " ".join(cur_clause)))
                    cur_clause = []
            if sum(1 for x in cur_clause if x not in ";:.,?!") >= 3:
                prose_clauses_by_surface[surf].append((tex_rel, " ".join(cur_clause)))

    # 4. Verify zero unescaped semicolons after content calls across all typst files.
    content_call_semi = re.compile(
        r"#(?:mainequation|mainsection|mainappendix|maintable|eqref|eqnref|secref|appref|figref|tabref|bare-ref|aod-cite|raw|link|emph|strong|footnote)\([^()\n]*\);"
    )
    for typ_rel in sorted(set(typ_main_files) | set(typ_manual_files)):
        txt = strip_typst_comments((root / typ_rel).read_text(encoding="utf-8"))
        for line_no, line in enumerate(txt.splitlines(), 1):
            if re.match(r"^\s*#(set|let|show|import|include|counter)\b", line):
                continue
            m_semi = content_call_semi.search(line)
            require(
                m_semi is None,
                f"Unescaped semicolon consumed by Typst after content call in {typ_rel}:{line_no}: {m_semi.group(0) if m_semi else ''}",
            )

    # Check title/epitaph ordered tokens of manual/main.tex vs typst/manual/main.typ
    m_driver_tex, m_du_t = extract_tex_ordered((b_root / "manual/main.tex").read_text(encoding="utf-8"), "manual/main.tex")
    m_driver_typ, m_du_y = extract_typst_ordered((root / "typst/manual/main.typ").read_text(encoding="utf-8"), "typst/manual/main.typ", root=root)
    require(not m_du_t and not m_du_y, f"Unsupported math in Manual driver: tex={m_du_t}, typ={m_du_y}")
    mdt_clean = [x for x in m_driver_tex if x != ("W", "Contents")]
    mdy_clean = [x for x in m_driver_typ if x != ("W", "Contents")]
    require(
        mdt_clean == mdy_clean,
        f"Manual driver title/epitaph content mismatch:\n  TeX={mdt_clean}\n  Typ={mdy_clean}",
    )

    require(total_flowcharts == 4, f"Expected 4 verified TikZ/Typst flowcharts, got {total_flowcharts}")

    # 5. Verify generated latex/ compatibility tree (derived strictly from typst/ via typ2tex.py)
    gen_latex_report: dict[str, object] = {"performed": False}
    if check_generated_latex and (root / "latex/GENERATION_MANIFEST.json").is_file():
        latex_root = root / "latex"
        gen_main_files, gen_main_parts = audit_mod.include_graph(latex_root, "main", representation="tex")
        gen_manual_files, gen_manual_parts = audit_mod.include_graph(latex_root, "manual", representation="tex")
        require(len(gen_main_files) == 21, f"Generated latex/ expected 21 active Main files, got {len(gen_main_files)}")
        require(len(gen_manual_files) == 27, f"Generated latex/ expected 27 active Manual files, got {len(gen_manual_files)}")

        base_main_labels = set(audit_mod.label_map(b_root, "main", representation="tex"))
        base_manual_labels = set(audit_mod.label_map(b_root, "manual", representation="tex"))
        gen_main_labels = set(audit_mod.label_map(latex_root, "main", representation="tex"))
        gen_manual_labels = set(audit_mod.label_map(latex_root, "manual", representation="tex"))
        expected_gen_main_labels = base_main_labels | POST_BASELINE_MAIN_LABELS
        expected_gen_manual_labels = base_manual_labels | POST_BASELINE_MANUAL_LABELS
        require(gen_main_labels == expected_gen_main_labels,
                f"Generated latex/ Main label set mismatch: missing={sorted(expected_gen_main_labels - gen_main_labels)}, extra={sorted(gen_main_labels - expected_gen_main_labels)}")
        require(gen_manual_labels == expected_gen_manual_labels,
                f"Generated latex/ Manual label set mismatch: missing={sorted(expected_gen_manual_labels - gen_manual_labels)}, extra={sorted(gen_manual_labels - expected_gen_manual_labels)}")

        for tbl_tex, base_rows in tex_table_rows_cache.items():
            gen_rows = extract_tex_table_rows(latex_root / tbl_tex)
            require(
                gen_rows == base_rows,
                f"Generated latex/ table cell parity mismatch for latex/{tbl_tex}",
            )

        gen_eq_counts: dict[str, int] = {}
        for surface, gen_parts in (("main", gen_main_parts), ("manual", gen_manual_parts)):
            g_eqs = extract_tex_equations(gen_parts)
            expected_map = base_asts_by_surface[surface]
            require(set(g_eqs) == set(expected_map),
                    f"Generated latex/ {surface} labeled equation set mismatch")
            for lbl, (base_ast, base_tag) in sorted(expected_map.items()):
                g_body, g_tag = g_eqs[lbl]
                require(g_tag == base_tag, f"Generated latex/ equation tag mismatch for {lbl}")
                g_ast, g_unsup = parse_tex_math_ast(g_body)
                require(not g_unsup, f"Unsupported math construct in generated latex/ {lbl}: {g_unsup}")
                require(
                    g_ast == base_ast,
                    f"Generated latex/ equation AST mismatch for {lbl}:\n  Base={base_ast}\n  Gen ={g_ast}",
                )
            gen_eq_counts[surface] = len(g_eqs)

        # Direct 1:1 ordered token + Math AST parity between canonical typst/ and generated latex/ on post-baseline units
        for tex_rel, entry in sorted(src_map.items()):
            typ_rel = entry["typst_target"]
            if typ_rel not in (
                POST_BASELINE_MAIN_EXTENSION_UNITS
                | POST_BASELINE_MANUAL_EXTENSION_UNITS
                | POST_BASELINE_COMPACTED_MANUAL_UNITS
                | POST_BASELINE_COMPACTED_MAIN_UNITS
            ):
                continue
            g_tex_text = (latex_root / tex_rel).read_text(encoding="utf-8")
            y_gen_text = _inline_typst_diagram_includes(
                root, typ_rel, (root / typ_rel).read_text(encoding="utf-8"), for_generated_latex=True
            )
            g_toks, g_unsup = extract_tex_ordered(g_tex_text, tex_rel)
            yg_toks, yg_unsup = extract_typst_ordered(y_gen_text, typ_rel, root=root)
            require(not g_unsup, f"Unsupported generated TeX math constructs in latex/{tex_rel}: {sorted(set(g_unsup))}")
            require(not yg_unsup, f"Unsupported Typst math constructs in {typ_rel}: {sorted(set(yg_unsup))}")
            if g_toks != yg_toks:
                sm = difflib.SequenceMatcher(None, g_toks, yg_toks)
                for tag, i1, i2, j1, j2 in sm.get_opcodes():
                    if tag == "equal":
                        continue
                    if (
                        tag == "replace"
                        and (i2 - i1) == 1
                        and (j2 - j1) == 1
                        and (tex_rel, g_toks[i1], yg_toks[j1]) in GENERATED_TEX_TYPST_BENIGN_MATH_PAIRS
                    ):
                        continue
                    ctx_g = g_toks[max(0, i1 - 3):min(len(g_toks), i2 + 3)]
                    ctx_y = yg_toks[max(0, j1 - 3):min(len(yg_toks), j2 + 3)]
                    raise ValueError(
                        f"Generated LaTeX vs Typst ordered content/math parity mismatch in latex/{tex_rel} vs {typ_rel} "
                        f"({tag} at gen[{i1}:{i2}] vs typ[{j1}:{j2}]):\n"
                        f"  GenTeX={ctx_g}\n  Typst ={ctx_y}"
                    )

        total_exported_figures = 0
        exported_by_comp: dict[str, dict] = {}
        for surf_name, fig_rel_dir, expected_count in (
            ("main", "figures/generated", 13),
            ("manual", "manual/figures/generated", 53),
        ):
            fig_dir = latex_root / fig_rel_dir
            fig_manifest_p = fig_dir / "FIGURE_MANIFEST.json"
            require(fig_manifest_p.is_file(), f"Missing latex/{fig_rel_dir}/FIGURE_MANIFEST.json")
            fig_manifest = json.loads(fig_manifest_p.read_text(encoding="utf-8"))
            # R4: committed figure manifest must remain deterministic (no extractor/compiler runtime drift)
            require(
                "typst_version" not in fig_manifest and "removed_outputs" not in fig_manifest,
                f"Committed {fig_rel_dir}/FIGURE_MANIFEST.json must not contain runtime typst_version or removed_outputs",
            )
            require(
                fig_manifest.get("background") == "white" and isinstance(fig_manifest.get("font_families"), dict),
                f"Committed {fig_rel_dir}/FIGURE_MANIFEST.json must declare deterministic background and font_families",
            )
            diagrams = fig_manifest.get("figures", [])
            require(
                len(diagrams) == expected_count,
                f"Expected {expected_count} exported {surf_name} figures in {fig_rel_dir}/FIGURE_MANIFEST.json, got {len(diagrams)}",
            )
            for d in diagrams:
                require(
                    "extracted_text_chars" not in d,
                    f"Committed FIGURE_MANIFEST.json entry {d.get('slug')} must not pin extractor-dependent extracted_text_chars",
                )
                require(
                    d.get("has_extractable_text") is True
                    and d.get("page_count") == 1
                    and d.get("raster_image_xobjects") == 0
                    and d.get("inline_raster_images") == 0
                    and d.get("total_raster_images") == 0,
                    f"Exported figure manifest invariant failed for {d.get('slug')}",
                )
                asset = fig_dir / d["output_filename"]
                require(
                    asset.is_file() and sha256_file(asset) == d["output_sha256"],
                    f"Exported figure digest mismatch: {asset.relative_to(root)}",
                )
                exported_by_comp[d["diagram_component"]] = d
                total_exported_figures += 1

        # Verify typst/figure_inventory.json binds all 67 vector figures (34 converted historical rasters + 33 authored native vectors).
        inv_map = _load_figure_inventory_map(root)
        expected_figures = 70 if pins in (_TASK13, _TASK14, _TASK15) else 67
        require(len(inv_map) == expected_figures, f"Expected {expected_figures} audited figures, got {len(inv_map)}")
        converted_cnt = authored_cnt = 0
        for comp_rel, item in sorted(inv_map.items()):
            cstatus = item.get("conversion_status")
            require(
                cstatus in ("CONVERTED_VECTOR", "AUTHORED_NATIVE_VECTOR"),
                f"Unexpected conversion_status for {comp_rel}: {cstatus!r}",
            )
            if cstatus == "CONVERTED_VECTOR":
                converted_cnt += 1
                raster_p = root / item["raster_path"]
                require(
                    raster_p.is_file() and sha256_file(raster_p) == item["raster_sha256"],
                    f"Retained historical raster altered or missing: {item['raster_path']}",
                )
            else:
                authored_cnt += 1
                require(
                    item.get("raster_path") is None and item.get("raster_sha256") is None,
                    f"Authored native vector figure must not claim a historical raster_path: {comp_rel}",
                )
            comp_p = root / comp_rel
            require(
                comp_p.is_file() and sha256_file(comp_p) == item["typst_component_sha256"],
                f"Figure inventory component hash mismatch: {comp_rel}",
            )
            require(comp_rel in exported_by_comp, f"Inventory component missing from exported manifests: {comp_rel}")
            require(
                exported_by_comp[comp_rel]["output_sha256"] == item["exported_pdf_sha256"],
                f"Figure inventory exported PDF hash mismatch: {comp_rel}",
            )
        require(
            converted_cnt == 34 and authored_cnt == expected_figures - 34,
            f"Unexpected converted/authored figure split: converted={converted_cnt}, authored={authored_cnt}",
        )

        # R2: bounded source checks for the four demonstrated spacing/unit boundaries
        for rel_tex, required_sub, forbidden_sub in REQUIRED_GENERATED_TEX_BOUNDARIES:
            tex_body = (latex_root / rel_tex).read_text(encoding="utf-8")
            require(
                required_sub in tex_body and forbidden_sub not in tex_body,
                f"Generated LaTeX boundary regression in latex/{rel_tex}: "
                f"expected {required_sub!r}, forbidden {forbidden_sub!r}",
            )

        # R3: bounded source checks for the six restored mathematical bookmark headings
        for rel_tex, required_sub, forbidden_sub in REQUIRED_GENERATED_TEX_BOOKMARKS:
            tex_body = (latex_root / rel_tex).read_text(encoding="utf-8")
            require(
                required_sub in tex_body and forbidden_sub not in tex_body,
                f"Generated LaTeX bookmark regression in latex/{rel_tex}: "
                f"expected {required_sub!r}, forbidden {forbidden_sub!r}",
            )

        typ2tex_check_passed = False
        if (root / "scripts/typ2tex.py").is_file():
            builder = load_module(root, "aod_build_typst", "scripts/build_typst.py")
            tbin = typst_bin
            if tbin is None:
                try:
                    tbin = builder.find_typst(None)
                except FileNotFoundError:
                    tbin = None
            if tbin is not None:
                t2t = load_module(root, "aod_typ2tex_parity_check", "scripts/typ2tex.py")
                t2t.generate_latex_tree(root, latex_root, check_only=True, typst_bin=tbin)
                typ2tex_check_passed = True

        gen_latex_report = {
            "performed": True,
            "active_main_tex_files": len(gen_main_files),
            "active_manual_tex_files": len(gen_manual_files),
            "main_labels_verified": len(gen_main_labels),
            "manual_labels_verified": len(gen_manual_labels),
            "labeled_equations_verified_structurally": gen_eq_counts,
            "immutable_tables_verified_cell_by_cell": len(tex_table_rows_cache),
            "exported_diagrams_verified": total_exported_figures,
            "spacing_unit_boundaries_verified": len(REQUIRED_GENERATED_TEX_BOUNDARIES),
            "math_bookmark_headings_verified": len(REQUIRED_GENERATED_TEX_BOOKMARKS),
            "typ2tex_check_passed": typ2tex_check_passed,
        }

    return {
        "task15": _task15_sources(root) if pins is _TASK15 else {},
        "task14": _task14_sources(root) if pins in (_TASK14, _TASK15) else {},
        "task13": _task13_sources(root) if pins in (_TASK13, _TASK14, _TASK15) else {},
        "manual_derivations": _manual10_sources(root) if pins in _MANUAL10_PINS else {},
        "native_additions": _native_sources(root, prose_clauses_by_surface["main"], pins) if pins else {},
        "active_main_tex_files": len(active_tex_main),
        "active_manual_tex_files": len(active_tex_manual),
        "active_files_mapped": len(src_map),
        "ordered_content_files_verified": ordered_files_checked,
        "ordered_tokens_verified": total_ordered_tokens,
        "all_math_asts_verified": total_math_asts,
        "literal_code_tokens_verified": total_code_tokens,
        "labeled_equations_verified_structurally": eq_counts,
        "immutable_tables_verified_cell_by_cell": table_stats,
        "flowcharts_verified": total_flowcharts,
        "unsupported_math_constructs": 0,
        "figure_image_bindings_verified": total_image_bindings + (3 if pins in (_TASK13, _TASK14, _TASK15) else 0),
        "qualifier_token_totals": qualifier_totals,
        "generated_latex_parity": gen_latex_report,
        "_prose_clauses": prose_clauses_by_surface,
        "_cli_commands": cli_commands_by_surface,
        "_post_baseline_tex_rels": frozenset(post_baseline_tex_rels),
        "_active_source_vocab": active_source_vocab,
        "_post_baseline_token_streams": post_baseline_token_streams,
        "_toc_heading_words": toc_heading_words,
    }


def extract_tex_equation_numbers(parts: list[tuple[str, str]]) -> tuple[dict[str, str], int]:
    """Compute exact sequential LaTeX equation numbers / explicit \\tag labels and numbered count."""
    env_pat = re.compile(r"\\begin\{(equation\*?|align\*?|gather\*?)\}(.*?)\\end\{\1\}", re.S)
    counter = 0
    mapping: dict[str, str] = {}
    for _, raw in parts:
        cleaned = strip_tex_comments(raw)
        for m in env_pat.finditer(cleaned):
            env, body = m.group(1), m.group(2)
            if env.endswith("*"):
                tag_m = re.search(r"\\tag\{([^}]+)\}", body)
                if tag_m:
                    for lbl in re.findall(r"\\label\{([^}]+)\}", body):
                        mapping[lbl] = tag_m.group(1)
                continue
            if env == "equation":
                tag_m = re.search(r"\\tag\{([^}]+)\}", body)
                if tag_m:
                    num = tag_m.group(1)
                else:
                    counter += 1
                    num = str(counter)
                for lbl in re.findall(r"\\label\{([^}]+)\}", body):
                    mapping[lbl] = num
            else:
                for row in re.split(r"\\\\(?:\[[^\]]*\])?", body):
                    if not row.strip() or re.search(r"\\(?:nonumber|notag)\b", row):
                        continue
                    tag_m = re.search(r"\\tag\{([^}]+)\}", row)
                    if tag_m:
                        num = tag_m.group(1)
                    else:
                        counter += 1
                        num = str(counter)
                    for lbl in re.findall(r"\\label\{([^}]+)\}", row):
                        mapping[lbl] = num
    return mapping, counter


# =============================================================================
# Gate C: Evaluated & Rendered Publication Parity
# =============================================================================

_PDFTOTEXT_CACHE: dict[tuple[str, bool], str] = {}


def _pdftotext(pdf_path: Path, raw: bool = False) -> str:
    key = (sha256_file(pdf_path), bool(raw))
    cached = _PDFTOTEXT_CACHE.get(key)
    if cached is not None:
        return cached
    cmd = ["pdftotext"] + (["-raw"] if raw else []) + [str(pdf_path), "-"]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    _PDFTOTEXT_CACHE[key] = proc.stdout
    return proc.stdout


_LATIN_LIGATURES = str.maketrans({
    "\ufb00": "ff", "\ufb01": "fi", "\ufb02": "fl", "\ufb03": "ffi",
    "\ufb04": "ffl", "\ufb05": "st", "\ufb06": "st",
})


def _norm_rendered_text_tokens(raw_pdf_text: str, is_typst: bool, vocab: set[str] | None = None) -> str:
    """Normalize extracted PDF text for ordered clause comparison.

    Preserves ALL words (including 1- and 2-letter words like 'No', 'no', 'a', 'if'),
    exact case, and punctuation. Only removes standalone page numbers/formfeeds and
    unwraps PDF line-break hyphenation without merging real hyphenated compounds.
    """
    # A wrapped table value can occupy a line by itself. Only a positive
    # integer at the page boundary is eligible for removal as a folio.
    raw_pdf_text = re.sub(r"(?m)^[ \t]*[1-9][0-9]*[ \t]*\r?\n?(?=\f)", "", raw_pdf_text)
    lines = [ln.strip() for ln in raw_pdf_text.splitlines() if ln.strip()]
    t = "\n".join(lines)
    # Latin typographic ligatures (U+FB00..U+FB06) are a font/extractor artefact on either
    # side ('Adm\ufb01b' vs 'Admfib'); decompose them explicitly rather than via NFKC so
    # mathematical alphanumerics are left to the shared typography normalizer.
    t = t.translate(_LATIN_LIGATURES)
    # Typst uses U+00AD soft hyphen exclusively for automatic line-wrap hyphenation;
    # real compound hyphens remain ASCII '-' and split cleanly into words.
    t = t.replace("\u00ad\n", "").replace("\u00ad ", "").replace("\u00ad", "")
    if not is_typst:
        if vocab is not None:
            t = _dehyphenate_with_vocab(t, vocab)
        else:
            t = re.sub(r"([A-Za-z])-\n([a-z])", r"\1\2", t)
    else:
        # \SADARop renders as Fraktur U+1D516 in Typst; pdftotext reads the XeLaTeX glyph as 'S'.
        t = t.replace("\U0001d516", "S")
    t = norm_prose_typography(t)
    t = t.replace("\u2032", "'")
    toks = [m.group(0) for m in re.finditer(r"[A-Za-z0-9]+(?:['][A-Za-z]+)?|[;:.,?!]", t)]
    return " ".join(toks)


_MATH_ALNUM_CLASS = "\U0001d400-\U0001d7ff"


def _typst_math_word_counts(raw_pdf_text: str) -> Counter:
    """Count alphabetic words of the rendered Typst text that contain at least one Unicode
    mathematical alphanumeric (U+1D400..U+1D7FF), normalized as in the rendered token stream.
    Typst emits these codepoints only for math letters, never for prose words."""
    t = re.sub(r"\u00ad(?:\s*\d+\s*\x0c\s*|\s*)", "", raw_pdf_text.translate(_LATIN_LIGATURES))
    out: Counter = Counter()
    for m in re.finditer(rf"[A-Za-z0-9{_MATH_ALNUM_CLASS}]+", t):
        tok = m.group(0)
        if not re.search(rf"[{_MATH_ALNUM_CLASS}]", tok):
            continue
        for w in re.findall(r"[A-Za-z0-9]+", unicodedata.normalize("NFKC", tok)):
            if w.isalpha():
                out[w] += 1
    return out


def _extract_rendered_bib_entries(raw_pdf_text: str) -> dict[int, str]:
    m = re.search(r"(?:^|\n|\x0c)References\s*\n", raw_pdf_text)
    require(m is not None, "References section not found in rendered PDF")
    tail = raw_pdf_text[m.end():]
    lines = []
    for ln in tail.splitlines():
        s = ln.replace("\x0c", "").strip()
        if re.fullmatch(r"\d+", s) or not s:
            continue
        lines.append(s)
    joined = "\n".join(lines)
    parts = re.split(r"(?:^|\n)\[(\d+)\]\s*", joined)
    out: dict[int, str] = {}
    for i in range(1, len(parts), 2):
        out[int(parts[i])] = re.sub(r"\s+", " ", parts[i + 1]).strip()
    return out


def _canon_bib_for_pdf_wrap(s: str) -> str:
    """Compare rendered bibliography entries case-sensitively while tolerating only
    PDF line-wrap soft-hyphens, URL wrap whitespace, NFKC math italics, and √ baseline shift."""
    t = unicodedata.normalize("NFKC", s)
    t = t.replace("\u00ad ", "").replace("\u00ad", "")
    t = t.replace("\u2019", "'").replace("\u2018", "'")
    t = t.replace("\u221a", "")
    t = re.sub(r"[\s-]+", "", t)
    return t


def _norm_pdf_dest_name(raw) -> str:
    """Normalize a PDF named destination object (TextString, ByteString, or NameObject) to str."""
    if raw is None:
        return ""
    if hasattr(raw, "get_object"):
        raw = raw.get_object()
    if isinstance(raw, bytes):
        try:
            s = raw.decode("utf-8")
        except UnicodeDecodeError:
            s = raw.decode("latin-1")
    else:
        s = str(raw)
    # NameObject stringifies with a leading '/' in pypdf
    if type(raw).__name__ == "NameObject" and s.startswith("/"):
        s = s[1:]
    return s


def _extract_pdf_named_destinations(reader) -> dict[str, int]:
    """Return mapping of normalized named destination -> 1-based page number."""
    dests: dict[str, int] = {}
    raw_map = reader.named_destinations or {}
    n_pages = len(reader.pages)
    for raw_k, dest_obj in raw_map.items():
        key = _norm_pdf_dest_name(raw_k)
        if not key:
            continue
        try:
            pg0 = reader.get_destination_page_number(dest_obj)
        except Exception:
            pg0 = None
        if pg0 is not None and 0 <= pg0 < n_pages:
            dests[key] = pg0 + 1
            if key.startswith("/"):
                dests[key[1:]] = pg0 + 1
    return dests


def _extract_pdf_named_destination_tops(reader) -> dict[str, float]:
    """Return mapping of normalized named destination -> PDF top y-coordinate (higher = earlier on page)."""
    tops: dict[str, float] = {}
    raw_map = reader.named_destinations or {}
    for raw_k, dest_obj in raw_map.items():
        key = _norm_pdf_dest_name(raw_k)
        if not key:
            continue
        top_val = getattr(dest_obj, "top", None)
        if top_val is not None:
            try:
                y_val = float(top_val)
            except (TypeError, ValueError):
                y_val = None
            if y_val is not None:
                tops[key] = y_val
                if key.startswith("/"):
                    tops[key[1:]] = y_val
    return tops


def _parse_aux_ams_bindings(aux_path: Path) -> dict[str, str]:
    """Parse XeLaTeX/hyperref \\newlabel entries mapping AMS.<n> destinations to exact parenthesized tags."""
    bindings: dict[str, str] = {}
    text = aux_path.read_text(encoding="utf-8", errors="replace")
    # hyperref emits: \newlabel{<label>}{{<tag>}{<page>}{<title>}{<dest>}{<url>}}
    for m in re.finditer(r"\\newlabel\{([^}]+)\}\{", text):
        pos = m.end() - 1
        try:
            outer, _ = read_balanced_group(text, pos, "{", "}")
        except Exception:
            continue
        fields: list[str] = []
        i = 0
        while i < len(outer) and len(fields) < 5:
            while i < len(outer) and outer[i].isspace():
                i += 1
            if i < len(outer) and outer[i] == "{":
                fld, i = read_balanced_group(outer, i, "{", "}")
                fields.append(fld.strip())
            else:
                break
        if len(fields) < 4:
            continue
        raw_tag, dest = fields[0], fields[3]
        if not dest.startswith("AMS."):
            continue
        cleaned_tag = re.sub(r"\\(?:text|mathrm|operatorname|mathsf)\{([^}]*)\}", r"\1", raw_tag)
        cleaned_tag = re.sub(r"[{}]", "", cleaned_tag).strip()
        if not cleaned_tag:
            continue
        norm_tag = cleaned_tag if (cleaned_tag.startswith("(") and cleaned_tag.endswith(")")) else f"({cleaned_tag})"
        prev = bindings.get(dest)
        require(
            prev is None or prev == norm_tag,
            f"Conflicting AMS destination binding in {aux_path.name} for {dest!r}: {prev!r} vs {norm_tag!r}",
        )
        bindings[dest] = norm_tag
    return bindings


def _extract_pdf_outlines(pdf_path: Path) -> list[tuple[int, str, int | None]]:
    """Extract full PDF bookmark hierarchy as (depth, normalized_title, target_page_1based)."""
    from pypdf import PdfReader

    reader = PdfReader(str(pdf_path))
    n_pages = len(reader.pages)
    entries: list[tuple[int, str, int | None]] = []

    def _walk(items, depth: int) -> None:
        for item in items:
            if isinstance(item, list):
                _walk(item, depth + 1)
            else:
                title = re.sub(r"\s+", " ", str(getattr(item, "title", "") or "")).strip()
                try:
                    pg0 = reader.get_destination_page_number(item)
                except Exception:
                    pg0 = None
                pg1 = (pg0 + 1) if (pg0 is not None and 0 <= pg0 < n_pages) else None
                entries.append((depth, title, pg1))

    _walk(reader.outline or [], 0)
    return entries


def _inspect_pdf_links(pdf_path: Path, expected_peer_pdf: str | None = None) -> dict:
    from pypdf import PdfReader

    reader = PdfReader(str(pdf_path))
    n_pages = len(reader.pages)
    named_dests = _extract_pdf_named_destinations(reader)
    named_dest_tops = _extract_pdf_named_destination_tops(reader)
    page_id_to_num = {id(p): idx for idx, p in enumerate(reader.pages, 1)}
    page_ind_to_num = {
        getattr(p, "indirect_reference", None): idx
        for idx, p in enumerate(reader.pages, 1)
        if getattr(p, "indirect_reference", None) is not None
    }

    def _check_local_dest(src_page: int, dest_obj) -> None:
        if dest_obj is None:
            broken_local_destinations.append((src_page, "<empty-dest>"))
            return
        d = dest_obj.get_object() if hasattr(dest_obj, "get_object") else dest_obj
        if isinstance(d, list):
            if not d:
                broken_local_destinations.append((src_page, "<empty-dest-array>"))
                return
            first = d[0]
            if isinstance(first, int):
                if not (0 <= first < n_pages):
                    broken_local_destinations.append((src_page, f"page-index:{first}"))
                return
            if first in page_ind_to_num:
                return
            try:
                pg_obj = first.get_object() if hasattr(first, "get_object") else first
                if id(pg_obj) in page_id_to_num:
                    return
                if pg_obj in reader.pages:
                    return
            except Exception:
                pass
            broken_local_destinations.append((src_page, f"unresolved-page-ref:{first!r}"))
            return
        d_name = _norm_pdf_dest_name(d)
        if not d_name or d_name not in named_dests:
            broken_local_destinations.append((src_page, f"missing-local-dest:{d_name!r}"))

    internal_links = 0
    broken_local_destinations: list[tuple[int, str]] = []
    peer_pdf_links: list[tuple[int, str, int]] = []
    gotor_peer_links: list[tuple[int, str, str]] = []
    stale_main_pdf_links: list[tuple[int, str]] = []
    uri_links = 0
    external_uris: set[str] = set()
    for page_idx, page in enumerate(reader.pages, 1):
        annots = page.get("/Annots") or []
        for annot_ref in annots:
            annot = annot_ref.get_object()
            if annot.get("/Subtype") != "/Link":
                continue
            if "/Dest" in annot:
                internal_links += 1
                _check_local_dest(page_idx, annot.get("/Dest"))
                continue
            action = annot.get("/A")
            if not action:
                continue
            act_obj = action.get_object() if hasattr(action, "get_object") else action
            if "/URI" in act_obj:
                uri = str(act_obj["/URI"])
                if uri.startswith(("http://", "https://", "mailto:")):
                    uri_links += 1
                    external_uris.add(uri)
                elif expected_peer_pdf and uri.startswith(f"{expected_peer_pdf}#page="):
                    m = re.fullmatch(re.escape(expected_peer_pdf) + r"#page=(\d+)", uri)
                    require(m is not None, f"Malformed peer link URI on page {page_idx}: {uri}")
                    peer_pdf_links.append((page_idx, uri, int(m.group(1))))
                elif ".pdf#" in uri:
                    stale_main_pdf_links.append((page_idx, uri))
                else:
                    uri_links += 1
                    external_uris.add(uri)
            elif act_obj.get("/S") == "/GoTo":
                internal_links += 1
                _check_local_dest(page_idx, act_obj.get("/D"))
            elif act_obj.get("/S") == "/GoToR":
                f_obj = act_obj.get("/F")
                if hasattr(f_obj, "get_object"):
                    f_obj = f_obj.get_object()
                if isinstance(f_obj, dict):
                    target_file = str(f_obj.get("/UF") or f_obj.get("/F") or "")
                else:
                    target_file = str(f_obj or "")
                dest_raw = act_obj.get("/D")
                dest = _norm_pdf_dest_name(dest_raw)
                if expected_peer_pdf and target_file == expected_peer_pdf:
                    gotor_peer_links.append((page_idx, target_file, dest))
                else:
                    stale_main_pdf_links.append((page_idx, f"GoToR:{target_file}#{dest}"))
    return {
        "pages": n_pages,
        "internal_links": internal_links,
        "named_destinations": named_dests,
        "named_destination_tops": named_dest_tops,
        "broken_local_destinations": broken_local_destinations,
        "peer_pdf_links": peer_pdf_links,
        "gotor_peer_links": gotor_peer_links,
        "stale_main_pdf_links": stale_main_pdf_links,
        "uri_links": uri_links,
        "unique_external_uris": sorted(external_uris),
    }


def _mainref_to_gotor_semkey(item: dict) -> tuple[str, str]:
    """Map an evaluated Typst <aod-mainref-use> entry to its canonical peer-link semantic key."""
    v = item["value"] if "value" in item else item
    kind = str(v["resolved_kind"])
    num = str(v["resolved_number"])
    if kind == "equation":
        return ("eq", num) if num.isdigit() else ("ams", f"({num})")
    if kind == "rg-equation":
        return ("ams", f"({num})")
    if kind in ("section", "subsection", "subsubsection", "appendix", "table", "figure"):
        return (kind, num)
    if kind == "appendix-subsection":
        return ("subsection", num)
    if kind == "appendix-subsubsection":
        return ("subsubsection", num)
    return (kind, num)


def _ams_dest_sort_key(dest_name: str, dest_tops: dict[str, float]) -> tuple[int, float, int, str]:
    """Order AMS.<n> destinations on one page independently of annotation order.

    Higher PDF top y-coordinate appears earlier on the page; when unavailable,
    hyperref assigns strictly increasing AMS.<n> counters in document order.
    """
    m_num = re.fullmatch(r"AMS\.(\d+)", dest_name)
    num = int(m_num.group(1)) if m_num else 0
    if dest_name in dest_tops:
        return (0, -dest_tops[dest_name], num, dest_name)
    return (1, 0.0, num, dest_name)


def _ordered_unique_rg_tags(text: str) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for tag in re.findall(r"\(RG\d+\)", text):
        if tag not in seen:
            seen.add(tag)
            ordered.append(tag)
    return ordered


def _resolve_ams_dest_bindings(
    ams_dests_to_resolve: set[str],
    main_dests: dict[str, int],
    main_pages_txt: list[str],
    *,
    ams_dest_bindings: dict[str, str] | None = None,
    dest_tops: dict[str, float] | None = None,
    expected_ams_tags: set[str] | None = None,
) -> tuple[dict[str, str], str]:
    """Independently bind each referenced AMS.<n> destination to a single exact semantic tag.

    Prefers explicit main.aux \\newlabel bindings when supplied (verifying each bound tag
    renders on the target page window). Otherwise binds each page's referenced AMS.<n>
    destinations strictly by target-PDF document/vertical order against that page's
    reading-order (RGn) tags — completely independent of manual.pdf annotation order.
    """
    def _page_window_text(pg1: int) -> str:
        raw = main_pages_txt[pg1 - 1]
        return re.sub(r"\s+", " ", raw.replace("\xa0", " "))

    resolved: dict[str, str] = {}
    tops = dest_tops or {}
    if ams_dest_bindings:
        for d in sorted(ams_dests_to_resolve):
            if d in ams_dest_bindings:
                tag = ams_dest_bindings[d]
                pg1 = main_dests[d]
                pg_txt = _page_window_text(pg1)
                nxt_txt = _page_window_text(pg1 + 1) if pg1 < len(main_pages_txt) else ""
                require(
                    tag in pg_txt or tag in nxt_txt,
                    f"Bound AMS destination {d!r} -> {tag!r} absent from target page {pg1} window in main.pdf",
                )
                resolved[d] = tag
        if len(resolved) == len(ams_dests_to_resolve):
            return resolved, "aux_newlabel"

    unresolved = ams_dests_to_resolve - set(resolved)
    by_page: dict[int, list[str]] = {}
    for d in unresolved:
        by_page.setdefault(main_dests[d], []).append(d)
    for pg1, page_dests in sorted(by_page.items()):
        ordered_dests = sorted(page_dests, key=lambda d: _ams_dest_sort_key(d, tops))
        pg_txt = _page_window_text(pg1)
        nxt_txt = _page_window_text(pg1 + 1) if pg1 < len(main_pages_txt) else ""
        page_tags = _ordered_unique_rg_tags(pg_txt)
        if len(page_tags) < len(ordered_dests) and nxt_txt:
            for t in _ordered_unique_rg_tags(nxt_txt):
                if t not in page_tags:
                    page_tags.append(t)
        if expected_ams_tags is not None and len(page_tags) > len(ordered_dests):
            filtered = [t for t in page_tags if t in expected_ams_tags]
            if len(filtered) == len(ordered_dests):
                page_tags = filtered
        require(
            len(ordered_dests) == len(page_tags),
            f"Ambiguous AMS destination identity on main.pdf page {pg1}: "
            f"destinations={ordered_dests} vs page tags={page_tags} "
            f"(provide main.aux bindings or 1-to-1 page tags)",
        )
        for d, tag in zip(ordered_dests, page_tags):
            resolved[d] = tag

    source = "aux_newlabel+pdf_page_order" if (ams_dest_bindings and unresolved) else "pdf_page_order"
    return resolved, source


def _gotor_dest_to_semkey(
    dest_name: str,
    pg_txt: str,
    nxt_txt: str = "",
    *,
    ams_dest_map: dict[str, str] | None = None,
) -> tuple[str, str]:
    """Map a resolved hyperref /GoToR /D destination in main.pdf to its canonical semantic key."""
    m_eq = re.fullmatch(r"equation\.(?:\d+\.)*(\d+)", dest_name)
    if m_eq:
        return ("eq", m_eq.group(1))
    if dest_name.startswith("AMS."):
        if ams_dest_map is not None and dest_name in ams_dest_map:
            return ("ams", ams_dest_map[dest_name])
        tags = _ordered_unique_rg_tags(pg_txt) or _ordered_unique_rg_tags(nxt_txt)
        if len(tags) == 1:
            return ("ams", tags[0])
        raise ValueError(
            f"Ambiguous AMS destination {dest_name!r} without independent binding (page tags={tags!r})"
        )
    m_sec = re.fullmatch(r"(section|subsection|subsubsection|appendix)\.(.+)", dest_name)
    if m_sec:
        return (m_sec.group(1), m_sec.group(2))
    m_tf = re.fullmatch(r"(table|figure)\.(?:caption\.)?(?:\d+\.)*(\d+)", dest_name)
    if m_tf:
        return (m_tf.group(1), m_tf.group(2))
    return ("other", dest_name)


def _verify_gotor_peer_destinations(
    manual_links: dict,
    main_links: dict,
    main_pages_txt: list[str],
    *,
    baseline_manual_links: dict | None = None,
    baseline_main_links: dict | None = None,
    baseline_main_pages_txt: list[str] | None = None,
    expected_added_non_ams: frozenset[str] | None = None,
    expected_added_ams_tags: frozenset[str] | None = None,
    expected_mainrefs: list[dict] | None = None,
    ams_dest_bindings: dict[str, str] | None = None,
    baseline_ams_dest_bindings: dict[str, str] | None = None,
) -> dict:
    """Verify every sibling /GoToR /D destination exists in main.pdf and lands on its semantic target.

    Explicitly accepts legitimate internal destination renames (e.g. hyperref AMS.63 -> AMS.61)
    provided the destination exists in sibling main.pdf and independently binds to the same exact
    semantic tag. When baseline links are supplied, requires both retained shifted baseline targets
    and all declared post-baseline additions (preventing count-preserving redirection of added
    targets to duplicates of retained targets). When expected_mainrefs is supplied, enforces 1-to-1
    ordered per-reference landing against independently bound destinations (preventing redirection,
    numeric swaps, and same-page AMS permutations).
    """
    main_dests: dict[str, int] = main_links["named_destinations"]
    main_dest_tops: dict[str, float] = main_links.get("named_destination_tops", {})
    gotor_links: list[tuple[int, str, str]] = manual_links["gotor_peer_links"]
    missing_dests: list[tuple[int, str]] = []
    landing_mismatches: list[tuple[int, str, int, str]] = []
    resolved_pages: dict[str, int] = {}

    def _page_window_text(pages: list[str], pg1: int) -> str:
        raw = pages[pg1 - 1]
        return re.sub(r"\s+", " ", raw.replace("\xa0", " "))

    for src_page, target_file, dest_name in gotor_links:
        if not dest_name or dest_name not in main_dests:
            missing_dests.append((src_page, dest_name))
            continue
        pg1 = main_dests[dest_name]
        if not (1 <= pg1 <= len(main_pages_txt)):
            missing_dests.append((src_page, f"{dest_name}->invalid-page:{pg1}"))
            continue
        resolved_pages[dest_name] = pg1
        pg_txt = _page_window_text(main_pages_txt, pg1)
        # Semantic landing checks by hyperref destination prefix
        m_eq = re.fullmatch(r"equation\.(?:\d+\.)*(\d+)", dest_name)
        m_sec = re.fullmatch(r"(?:section|subsection|subsubsection|paragraph)\.([A-Z]|\d+(?:\.\d+)*)", dest_name)
        m_app = re.fullmatch(r"appendix\.([A-Z](?:\.\d+)*)", dest_name)
        m_tbl = re.fullmatch(r"table\.(?:caption\.)?(?:\d+\.)*(\d+)", dest_name)
        m_fig = re.fullmatch(r"figure\.(?:caption\.)?(?:\d+\.)*(\d+)", dest_name)
        if m_eq:
            needle = f"({m_eq.group(1)})"
            nxt_txt = _page_window_text(main_pages_txt, pg1 + 1) if pg1 < len(main_pages_txt) else ""
            if needle not in pg_txt and needle not in nxt_txt:
                landing_mismatches.append((src_page, dest_name, pg1, f"expected equation tag {needle!r}"))
        elif dest_name.startswith("AMS."):
            nxt_txt = _page_window_text(main_pages_txt, pg1 + 1) if pg1 < len(main_pages_txt) else ""
            if not re.search(r"\([A-Za-z0-9.\-]+\)", pg_txt) and not re.search(r"\([A-Za-z0-9.\-]+\)", nxt_txt):
                landing_mismatches.append((src_page, dest_name, pg1, "expected tagged AMS equation on target page"))
        elif m_sec:
            needle = m_sec.group(1)
            if needle not in pg_txt:
                landing_mismatches.append((src_page, dest_name, pg1, f"expected section number {needle!r}"))
        elif m_app:
            needle = m_app.group(1)
            if needle not in pg_txt:
                landing_mismatches.append((src_page, dest_name, pg1, f"expected appendix identifier {needle!r}"))
        elif m_tbl:
            if "Table" not in pg_txt:
                landing_mismatches.append((src_page, dest_name, pg1, "expected Table on target page"))
        elif m_fig:
            if "Figure" not in pg_txt:
                landing_mismatches.append((src_page, dest_name, pg1, "expected Figure on target page"))

    require(
        not missing_dests,
        f"Generated LaTeX manual.pdf has missing sibling peer /GoToR /D destination(s) in main.pdf: "
        f"{missing_dests[:10]}",
    )
    require(
        not landing_mismatches,
        f"Generated LaTeX manual.pdf sibling peer /GoToR /D landing mismatch(es): {landing_mismatches[:10]}",
    )

    gen_ams_set = {d for _, _, d in gotor_links if d.startswith("AMS.")}
    expected_keys = [_mainref_to_gotor_semkey(it) for it in expected_mainrefs] if expected_mainrefs is not None else None
    expected_ams_tags_set = (
        {k[1] for k in expected_keys if k[0] == "ams"} if expected_keys is not None else None
    )

    ams_dest_map: dict[str, str] = {}
    ams_binding_source = "none"
    if gen_ams_set and (expected_keys is not None or ams_dest_bindings is not None):
        ams_dest_map, ams_binding_source = _resolve_ams_dest_bindings(
            gen_ams_set,
            main_dests,
            main_pages_txt,
            ams_dest_bindings=ams_dest_bindings,
            dest_tops=main_dest_tops,
            expected_ams_tags=expected_ams_tags_set,
        )

    # Exact 1-to-1 ordered source-reference-to-annotation landing check when expected_mainrefs is supplied
    ordered_mainrefs_verified = 0
    if expected_keys is not None:
        require(
            len(gotor_links) == len(expected_keys),
            f"Generated LaTeX sibling peer /GoToR link count mismatch vs expected mainrefs: "
            f"got {len(gotor_links)}, expected {len(expected_keys)}",
        )
        ams_tag_to_dest: dict[str, str] = {}
        ams_dest_to_tag: dict[str, str] = {}
        for idx, ((src_page, _, dest_name), exp_key) in enumerate(zip(gotor_links, expected_keys)):
            pg1 = main_dests[dest_name]
            pg_txt = _page_window_text(main_pages_txt, pg1)
            nxt_txt = _page_window_text(main_pages_txt, pg1 + 1) if pg1 < len(main_pages_txt) else ""
            got_key = _gotor_dest_to_semkey(dest_name, pg_txt, nxt_txt, ams_dest_map=ams_dest_map)
            if exp_key[0] == "ams":
                require(
                    got_key == exp_key,
                    f"Generated LaTeX sibling peer /GoToR ordered reference mismatch at index {idx} "
                    f"(page {src_page}): expected AMS tag {exp_key[1]!r}, got {dest_name!r} -> {got_key!r}",
                )
                prev_dest = ams_tag_to_dest.get(exp_key[1])
                if prev_dest is not None:
                    require(
                        prev_dest == dest_name,
                        f"Generated LaTeX sibling peer /GoToR AMS tag {exp_key[1]!r} split across "
                        f"inconsistent destinations {prev_dest!r} and {dest_name!r} at index {idx}",
                    )
                else:
                    prev_tag = ams_dest_to_tag.get(dest_name)
                    require(
                        prev_tag is None,
                        f"Generated LaTeX sibling peer /GoToR AMS destination {dest_name!r} aliased "
                        f"between distinct expected tags {prev_tag!r} and {exp_key[1]!r} at index {idx}",
                    )
                    ams_tag_to_dest[exp_key[1]] = dest_name
                    ams_dest_to_tag[dest_name] = exp_key[1]
            else:
                require(
                    got_key == exp_key,
                    f"Generated LaTeX sibling peer /GoToR ordered reference mismatch at index {idx} "
                    f"(page {src_page}): expected {exp_key!r}, got {dest_name!r} -> {got_key!r}",
                )
            ordered_mainrefs_verified += 1

    # Compare unique semantic targets against baseline peer links + required additions when baseline PDFs are supplied
    renamed_internal_destinations: list[dict] = []
    if baseline_manual_links is not None and baseline_main_links is not None and baseline_main_pages_txt is not None:
        req_added_non_ams = (
            POST_BASELINE_GOTOR_ADDED_NON_AMS if expected_added_non_ams is None else frozenset(expected_added_non_ams)
        )
        req_added_ams_tags = (
            POST_BASELINE_GOTOR_ADDED_AMS_TAGS if expected_added_ams_tags is None else frozenset(expected_added_ams_tags)
        )
        base_dests = baseline_main_links["named_destinations"]
        base_gotor_set = {d for _, _, d in baseline_manual_links["gotor_peer_links"] if d}
        gen_gotor_set = {d for _, _, d in gotor_links if d}
        # Account for declared +3 Main equation numbering shift at >=168 and required post-baseline additions
        base_non_ams = {d for d in base_gotor_set if not d.startswith("AMS.")}
        gen_non_ams = {d for d in gen_gotor_set if not d.startswith("AMS.")}

        def _shift_base_gotor(dest: str) -> str:
            m_eq_s = re.fullmatch(r"(equation\.(?:\d+\.)*)(\d+)", dest)
            if m_eq_s:
                eq_num = int(m_eq_s.group(2))
                if eq_num >= POST_BASELINE_MAIN_EQ_SHIFT_START:
                    return f"{m_eq_s.group(1)}{eq_num + POST_BASELINE_MAIN_EQ_SHIFT_DELTA}"
            return dest

        shifted_base_non_ams = {_shift_base_gotor(d) for d in base_non_ams}
        expected_non_ams = shifted_base_non_ams | set(req_added_non_ams)
        missing_non_ams = sorted(expected_non_ams - gen_non_ams)
        unexpected_extra_non_ams = sorted(gen_non_ams - expected_non_ams)
        require(
            not missing_non_ams and not unexpected_extra_non_ams,
            f"Generated LaTeX sibling peer non-AMS destination set mismatch vs baseline+additions: "
            f"missing={missing_non_ams[:10]}, extra={unexpected_extra_non_ams[:10]}",
        )
        base_ams = sorted(d for d in base_gotor_set if d.startswith("AMS."))
        gen_ams = sorted(d for d in gen_gotor_set if d.startswith("AMS."))
        require(
            len(gen_ams) == len(base_ams) + len(req_added_ams_tags),
            f"Generated LaTeX sibling peer AMS destination count mismatch: base={base_ams}, gen={gen_ams}, "
            f"expected_added_tags={sorted(req_added_ams_tags)}",
        )
        for b_d in base_ams:
            require(base_dests.get(b_d) is not None, f"Unresolved baseline AMS peer destination: base={b_d}")
        for g_d in gen_ams:
            require(main_dests.get(g_d) is not None, f"Unresolved generated AMS peer destination: gen={g_d}")
        if not ams_dest_map and gen_ams:
            ams_dest_map, ams_binding_source = _resolve_ams_dest_bindings(
                set(gen_ams),
                main_dests,
                main_pages_txt,
                ams_dest_bindings=ams_dest_bindings,
                dest_tops=main_dest_tops,
                expected_ams_tags=expected_ams_tags_set,
            )
        base_ams_map: dict[str, str] = {}
        if base_ams:
            base_ams_map, _ = _resolve_ams_dest_bindings(
                set(base_ams),
                base_dests,
                baseline_main_pages_txt,
                ams_dest_bindings=baseline_ams_dest_bindings,
                dest_tops=baseline_main_links.get("named_destination_tops", {}),
            )
        remaining_gen_ams = list(gen_ams)
        for b_d in base_ams:
            b_tag = base_ams_map[b_d]
            matched_g: str | None = None
            if b_d in remaining_gen_ams and ams_dest_map[b_d] == b_tag:
                matched_g = b_d
            else:
                for cand_g in remaining_gen_ams:
                    if ams_dest_map[cand_g] == b_tag:
                        matched_g = cand_g
                        break
            require(
                matched_g is not None,
                f"AMS peer destination semantic target mismatch: baseline {b_d} -> {b_tag!r}, "
                f"generated candidates -> {[(g_d, ams_dest_map[g_d]) for g_d in remaining_gen_ams]}",
            )
            remaining_gen_ams.remove(matched_g)
            if b_d != matched_g:
                renamed_internal_destinations.append({
                    "baseline_dest": b_d,
                    "generated_dest": matched_g,
                    "shared_semantic_tags": [b_tag],
                })
        covered_added_tags: set[str] = set()
        for extra_g in remaining_gen_ams:
            extra_tag = ams_dest_map[extra_g]
            require(
                extra_tag in req_added_ams_tags,
                f"Unexpected post-baseline AMS peer destination {extra_g} -> {[extra_tag]} "
                f"(expected added tags: {sorted(req_added_ams_tags)})",
            )
            covered_added_tags.add(extra_tag)
        missing_added_ams_tags = sorted(set(req_added_ams_tags) - covered_added_tags)
        require(
            not missing_added_ams_tags,
            f"Missing required post-baseline AMS peer destination tag(s): {missing_added_ams_tags}",
        )

    return {
        "gotor_peer_links_checked": len(gotor_links),
        "unique_peer_destinations_resolved": len(resolved_pages),
        "ordered_mainrefs_verified": ordered_mainrefs_verified,
        "ams_binding_source": ams_binding_source,
        "missing_peer_destinations": 0,
        "landing_mismatches": 0,
        "accepted_internal_destination_renames": renamed_internal_destinations,
    }


def _extract_pdf_bbox_lines(pdf_path: Path) -> list[tuple[int, list[tuple[float, float, float, float, str]]]]:
    """Extract per-line word bounding boxes (xMin, yMin, xMax, yMax, text) via pdftotext -bbox-layout."""
    proc = subprocess.run(
        ["pdftotext", "-bbox-layout", str(pdf_path), "-"],
        capture_output=True, text=True, errors="replace", check=True,
    )
    xml_clean = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", proc.stdout)
    root = ET.fromstring(xml_clean)
    ns = {"x": "http://www.w3.org/1999/xhtml"}
    lines_out: list[tuple[int, list[tuple[float, float, float, float, str]]]] = []
    for p_idx, page in enumerate(root.findall(".//x:page", ns), 1):
        for line in page.findall(".//x:line", ns):
            words = [
                (
                    float(w.attrib["xMin"]),
                    float(w.attrib["yMin"]),
                    float(w.attrib["xMax"]),
                    float(w.attrib["yMax"]),
                    w.text or "",
                )
                for w in line.findall("x:word", ns)
            ]
            if words:
                lines_out.append((p_idx, words))
    return lines_out


def _verify_rendered_pdf_boundaries(surf: str, gen_pdf: Path, gen_raw: str) -> dict[str, float]:
    """Verify rendered glyph-position spacing/unit boundaries (R2) via text and pdftotext -bbox-layout."""
    flat = re.sub(r"\s+", " ", gen_raw.replace("\xa0", " "))
    bbox_lines = _extract_pdf_bbox_lines(gen_pdf)
    measured_gaps: dict[str, float] = {}

    if surf == "main":
        require("Duonhas" not in flat, "Generated LaTeX main.pdf boundary regression: glued 'Duonhas'")
        duon_dx: float | None = None
        for _, words in bbox_lines:
            txts = [w[4] for w in words]
            if "Duon" in txts and "support" in txts:
                for i in range(len(words) - 1):
                    if words[i][4] == "Duon" and words[i + 1][4] == "has":
                        duon_dx = round(words[i + 1][0] - words[i][2], 2)
                        break
            if duon_dx is not None:
                break
        require(
            duon_dx is not None and duon_dx >= 2.0,
            f"Generated LaTeX main.pdf rendered glyph boundary regression for 'Duon has': dx={duon_dx!r} pt (expected >= 2.0 pt)",
        )
        measured_gaps["Duon_has"] = duon_dx

        require("Reis valid" not in flat, "Generated LaTeX main.pdf boundary regression: glued 'Reis valid'")
        re_dx: float | None = None
        for _, words in bbox_lines:
            txts = [w[4] for w in words]
            if "is" in txts and "valid" in txts:
                for i in range(len(words) - 2):
                    if (
                        i + 3 < len(words)
                        and words[i][4] == "R"
                        and words[i + 1][4] == "e"
                        and words[i + 2][4] == "is"
                        and words[i + 3][4] == "valid"
                    ):
                        re_dx = round(words[i + 2][0] - words[i + 1][2], 2)
                        break
                    if (
                        words[i][4] == "Re"
                        and words[i + 1][4] == "is"
                        and words[i + 2][4] == "valid"
                    ):
                        re_dx = round(words[i + 1][0] - words[i][2], 2)
                        break
            if re_dx is not None:
                break
        require(
            re_dx is not None and re_dx >= 2.0,
            f"Generated LaTeX main.pdf rendered glyph boundary regression for 'R_e is valid': dx={re_dx!r} pt (expected >= 2.0 pt)",
        )
        measured_gaps["Re_is_valid"] = re_dx

        require("tetronis" not in flat, "Generated LaTeX main.pdf boundary regression: glued 'tetronis'")
        tetron_dx: float | None = None
        for _, words in bbox_lines:
            txts = [w[4] for w in words]
            if "enclosure" in txts and any("5.7.4" in t for t in txts):
                for i in range(len(words) - 1):
                    if words[i][4] == "tetron" and words[i + 1][4] == "is":
                        tetron_dx = round(words[i + 1][0] - words[i][2], 2)
                        break
            if tetron_dx is not None:
                break
        require(
            tetron_dx is not None and tetron_dx >= 2.0,
            f"Generated LaTeX main.pdf rendered glyph boundary regression for 'tetron is': dx={tetron_dx!r} pt (expected >= 2.0 pt)",
        )
        measured_gaps["tetron_is"] = tetron_dx
    else:
        require(
            not re.search(r"10[\u2212\-]10J\b", flat),
            "Generated LaTeX manual.pdf boundary regression: glued '10^-10J'",
        )
        joule_dx: float | None = None
        for _, words in bbox_lines:
            txts = [w[4] for w in words]
            if "2.84684357388924" in txts:
                for i in range(len(words) - 1):
                    if words[i][4] in ("\u221210", "-10") and words[i + 1][4] in ("J.", "J"):
                        joule_dx = round(words[i + 1][0] - words[i][2], 2)
                        break
            if joule_dx is not None:
                break
        require(
            joule_dx is not None and joule_dx >= 1.5,
            f"Generated LaTeX manual.pdf rendered glyph boundary regression for '10^-10 J': dx={joule_dx!r} pt (expected >= 1.5 pt)",
        )
        measured_gaps["10_minus10_J"] = joule_dx

    return measured_gaps


def _normalize_outline_for_parity(
    outline: list[tuple[int, str, int | None]] | list[tuple[int, str]] | tuple,
) -> list[tuple[int, str]]:
    """Normalize PDF bookmark hierarchy to relative depth (min_depth -> 0) and engine-neutral titles."""
    raw_seq: list[tuple[int, str]] = [(int(item[0]), str(item[1])) for item in outline]
    if not raw_seq:
        return []
    min_depth = min(d for d, _ in raw_seq)
    norm_seq: list[tuple[int, str]] = []
    for d, title in raw_seq:
        s = re.sub(r"^(?:[A-Z]|\d+)(?:\.\d+)*\.?\s+", "", title.strip())
        s = s.replace("\u2194\ufe0e", "<->").replace("\u2194", "<->")
        s = s.replace("\u03a9", "Omega").replace("\u03b4", "delta")
        s = s.replace("\u2212", "-").replace("\u2013", "-").replace("\u2014", "-").replace("--", "-")
        s = s.replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'")
        s = re.sub(r"0\|\s*-\s*", "0|- ", s)
        s = re.sub(r"A\s*<->\s*Omega", "A<->Omega", s)
        s = re.sub(r"\s+", " ", s).strip()
        norm_seq.append((d - min_depth, s))
    if norm_seq and norm_seq[-1] == (0, "References"):
        norm_seq = norm_seq[:-1]
    return norm_seq


def _verify_outline_hierarchy_against_baseline(
    surf: str,
    base_seq: list[tuple[int, str]] | tuple,
    gen_seq: list[tuple[int, str]] | tuple,
    *,
    typ_seq: list[tuple[int, str]] | tuple | None = None,
) -> dict[str, int]:
    """Compare PDF outline hierarchy/titles vs historical 98ddfa0 baseline and optional peer Typst outline."""
    base_rel = _normalize_outline_for_parity(base_seq)
    gen_rel = _normalize_outline_for_parity(gen_seq)
    require(bool(base_rel) and bool(gen_rel), f"Empty normalized outline sequence for {surf}")

    base_top = [x for x in base_rel if x[0] == 0]
    gen_top = [x for x in gen_rel if x[0] == 0]
    require(
        gen_top == base_top,
        f"Generated LaTeX {surf}.pdf top-level outline mismatch vs baseline: "
        f"base={base_top} vs gen={gen_top}",
    )

    if surf == "main":
        unexpected_removed = sorted(set(base_rel) - set(gen_rel) - POST_BASELINE_MAIN_OUTLINE_REMOVED)
        unexpected_added = sorted(set(gen_rel) - set(base_rel) - POST_BASELINE_MAIN_OUTLINE_ADDED)
        require(
            not unexpected_removed and not unexpected_added,
            f"Generated LaTeX main.pdf outline heading set mismatch vs declared post-baseline delta: "
            f"unexpected_removed={unexpected_removed[:10]}, unexpected_added={unexpected_added[:10]}",
        )
        base_filtered = [x for x in base_rel if x not in POST_BASELINE_MAIN_OUTLINE_REMOVED]
        gen_filtered = [x for x in gen_rel if x not in POST_BASELINE_MAIN_OUTLINE_ADDED]
        require(
            base_filtered == gen_filtered,
            f"Generated LaTeX main.pdf filtered outline hierarchy/order mismatch vs baseline "
            f"(base_filtered={len(base_filtered)}, gen_filtered={len(gen_filtered)})",
        )
    else:
        it = iter(gen_rel)
        missing_outline = [item for item in base_rel if not any(cand == item for cand in it)]
        require(
            not missing_outline,
            f"Generated LaTeX {surf}.pdf outline hierarchy/title order mismatch vs baseline "
            f"(base={len(base_rel)}, gen={len(gen_rel)}): missing_or_reordered={missing_outline[:10]}",
        )

    typ_matched = 0
    if typ_seq is not None:
        typ_rel = _normalize_outline_for_parity(typ_seq)
        require(
            typ_rel == gen_rel,
            f"Typst vs generated LaTeX {surf}.pdf normalized outline mismatch: "
            f"typst={len(typ_rel)} vs gen={len(gen_rel)}, "
            f"typ_only={sorted(set(typ_rel) - set(gen_rel))[:8]}, "
            f"gen_only={sorted(set(gen_rel) - set(typ_rel))[:8]}",
        )
        typ_matched = len(typ_rel)

    return {
        "baseline_entries": len(base_rel),
        "generated_entries": len(gen_rel),
        "typst_peer_entries_matched": typ_matched,
    }


def _verify_pdf_outlines_and_boundaries(
    surf: str,
    gen_pdf: Path,
    gen_raw: str,
    baseline_pdf: Path | None = None,
    *,
    typst_pdf: Path | None = None,
) -> dict:
    """Verify full PDF outline hierarchy/titles (R3) and rendered glyph-position spacing/unit boundaries (R2)."""
    gen_outline = _extract_pdf_outlines(gen_pdf)
    require(len(gen_outline) > 0, f"Generated LaTeX {surf}.pdf has empty PDF outline")
    broken_outline_targets = [
        (idx, title) for idx, (_, title, pg) in enumerate(gen_outline) if pg is None
    ]
    require(
        not broken_outline_targets,
        f"Generated LaTeX {surf}.pdf has outline entries with invalid targets: {broken_outline_targets[:10]}",
    )

    gen_titles = [title for _, title, _ in gen_outline]
    gen_title_set = set(gen_titles)
    for required_title, forbidden_variants in REQUIRED_PDF_BOOKMARK_TITLES[surf]:
        require(
            required_title in gen_title_set,
            f"Generated LaTeX {surf}.pdf missing required mathematical bookmark title: {required_title!r}",
        )
        for forbidden_stripped in forbidden_variants:
            require(
                forbidden_stripped not in gen_title_set,
                f"Generated LaTeX {surf}.pdf contains symbol-stripped bookmark title: {forbidden_stripped!r}",
            )

    typ_seq: list[tuple[int, str]] | None = None
    if typst_pdf is not None:
        typ_outline = _extract_pdf_outlines(typst_pdf)
        typ_seq = [(d, t) for d, t, _ in typ_outline]

    baseline_outline_matched = False
    typst_outline_matched = False
    gen_seq = [(d, t) for d, t, _ in gen_outline]
    if baseline_pdf is not None:
        base_outline = _extract_pdf_outlines(baseline_pdf)
        base_seq = [(d, t) for d, t, _ in base_outline]
        _verify_outline_hierarchy_against_baseline(surf, base_seq, gen_seq, typ_seq=typ_seq)
        baseline_outline_matched = True
        typst_outline_matched = typ_seq is not None
    elif typ_seq is not None:
        typ_rel = _normalize_outline_for_parity(typ_seq)
        gen_rel = _normalize_outline_for_parity(gen_seq)
        require(
            typ_rel == gen_rel,
            f"Typst vs generated LaTeX {surf}.pdf normalized outline mismatch: "
            f"typst={len(typ_rel)} vs gen={len(gen_rel)}",
        )
        typst_outline_matched = True

    measured_gaps = _verify_rendered_pdf_boundaries(surf, gen_pdf, gen_raw)

    return {
        "outline_entries": len(gen_outline),
        "broken_outline_targets": 0,
        "required_math_bookmarks_verified": len(REQUIRED_PDF_BOOKMARK_TITLES[surf]),
        "baseline_outline_hierarchy_matched": baseline_outline_matched,
        "typst_outline_hierarchy_matched": typst_outline_matched,
        "rendered_boundaries_verified": True,
        "rendered_boundary_gaps_pt": measured_gaps,
    }


def verify_delivered_peer_links(
    outdir: Path,
    build_report: dict,
    main_reg: dict,
    manual_mainrefs: list[dict],
) -> dict:
    """C2: Verify the actual delivered canonical artifact pair (main.pdf + manual.pdf)
    and confirm every cross-document link resolves to the delivered peer file and actual target page."""
    expected_peer = main_reg.get("main_pdf_filename", "")
    require(expected_peer == "main.pdf",
            f"Main registry peer filename must be 'main.pdf', got {expected_peer!r}")
    peer_path = outdir / expected_peer
    manual_path = outdir / "manual.pdf"
    require(peer_path.is_file(), f"Delivered native peer PDF missing in {outdir}: {expected_peer}")
    require(manual_path.is_file(), f"Delivered native Manual PDF missing in {outdir}: manual.pdf")
    require(
        sha256_file(peer_path) == build_report["main_pdf_sha256"],
        f"Delivered peer PDF {expected_peer} SHA-256 does not match built Main artifact",
    )
    require(
        sha256_file(manual_path) == build_report["manual_pdf_sha256"],
        "Delivered manual.pdf SHA-256 does not match built Manual artifact",
    )

    main_links = _inspect_pdf_links(peer_path, expected_peer_pdf=None)
    manual_links = _inspect_pdf_links(manual_path, expected_peer_pdf=expected_peer)

    require(
        len(manual_links["stale_main_pdf_links"]) == 0,
        f"Manual contains cross-document links targeting wrong/stale companion filename: {manual_links['stale_main_pdf_links'][:5]}",
    )
    require(
        len(manual_links["peer_pdf_links"]) >= len(manual_mainrefs),
        f"Expected at least {len(manual_mainrefs)} links targeting {expected_peer}#page=N, got {len(manual_links['peer_pdf_links'])}",
    )
    for src_pg, uri, tgt_pg in manual_links["peer_pdf_links"]:
        require(
            1 <= tgt_pg <= main_links["pages"],
            f"Out-of-range peer destination on Manual page {src_pg}: {uri} (Main pages={main_links['pages']})",
        )

    main_pages_txt = _pdftotext(peer_path).split("\x0c")
    require(len(main_pages_txt) >= main_links["pages"], "Failed to extract per-page text of main.pdf")
    witness_eq33 = None
    for item in manual_mainrefs:
        v = item["value"]
        require(v.get("peer_pdf") == expected_peer,
                f"Main ref {v['ref_id']} has wrong peer_pdf={v.get('peer_pdf')!r}")
        require(v["pdf_destination"] == f"{expected_peer}#page={v['target_page']}",
                f"Main ref {v['ref_id']} has unexpected pdf_destination={v['pdf_destination']!r}")
        pg = v["target_page"]
        kind = v["resolved_kind"]
        num = v["resolved_number"]
        pg_txt = re.sub(r"\s+", " ", main_pages_txt[pg - 1].replace("\xa0", " "))
        if kind in ("equation", "rg-equation"):
            needle = f"({num})"
        elif kind == "table":
            needle = f"Table {num}:"
        elif kind == "figure":
            needle = f"Figure {num}:"
        else:
            needle = num
        require(
            needle in pg_txt,
            f"Peer-PDF landing mismatch for {v['ref_id']} ({v['resolved_display']}): "
            f"expected {needle!r} on {expected_peer} physical page {pg}",
        )
        if v["ref_id"] == "main:eq:duad-same-current":
            witness_eq33 = {
                "ref_id": v["ref_id"],
                "resolved_display": v["resolved_display"],
                "pdf_destination": v["pdf_destination"],
                "verified_anchor_on_target_page": needle,
            }

    require(witness_eq33 is not None, "Missing concrete witness main:eq:duad-same-current (Main (33))")

    return {
        "delivered_peer_pdf": expected_peer,
        "peer_pdf_sha256_verified": True,
        "stale_peer_pdf_links": 0,
        "stale_main_pdf_links": 0,
        "peer_pdf_links_count": len(manual_links["peer_pdf_links"]),
        "all_target_page_anchors_verified": len(manual_mainrefs),
        "witness_main_eq33": witness_eq33,
        "main_stats": {
            "pages": main_links["pages"],
            "internal_links": main_links["internal_links"],
            "uri_links": main_links["uri_links"],
        },
        "manual_stats": {
            "pages": manual_links["pages"],
            "internal_links": manual_links["internal_links"],
            "peer_pdf_links": len(manual_links["peer_pdf_links"]),
            "uri_links": manual_links["uri_links"],
        },
    }


def _split_sentence_clauses(clause: str) -> list[str]:
    """Split a contiguous prose run on sentence-ending periods so clauses never straddle
    a multi-page table-row break, while preserving all short words and internal punctuation."""
    stripped = re.sub(r"^[.;:,?!]\s+", "", clause).strip()
    parts = [p.strip() for p in re.split(r"(?<=\.)\s+", stripped) if p.strip()]
    out = []
    for p in parts:
        words = [w for w in p.split() if w not in ";:.,?!"]
        if len(words) >= 3:
            out.append(p)
    return out


# --- R02: vocabulary-bound de-hyphenation, insertion detection, glyph parity, paint scan ---

# Rendered math/relation glyphs whose occurrence counts agree exactly between the retained
# XeLaTeX PDF and the native Typst PDF on the clean candidate. '−', '=', '∈', '·', '∂', '∑'
# are linearised differently by the two engines and are covered by the source math AST
# (Gate B) plus the evaluation policy (Gate A2) instead.
RENDERED_GLYPH_PARITY_SET = (
    "+", "<", ">", "\u2264", "\u2265", "\u2194", "\u00d7", "\u221e", "\u2261", "\u2205", "\u2300",
)
INSERTION_NGRAM = 4
# Exact Typst 4-grams that are absent from the baseline only because pdftotext linearises
# table cells / side notes in a different order. Every other novel 4-gram fails the gate.
RENDERED_LAYOUT_NGRAM_ALLOWLIST: dict[str, frozenset] = {
    "main": frozenset({
        "open seat seated duad", "and its exact character", "in this note Fixed",
        "this note Fixed boundary", "note Fixed boundary window", "in this note Duonic",
        "this note Duonic pressure", "note Duonic pressure Clipped",
        "in this note Independent", "this note Independent gate", "note Independent gate sum",
        "in this note Motion", "this note Motion Realized", "note Motion Realized later",
    }),
    "manual": frozenset({
        "signed residual tally Status", "proxy required momentum fields",
        "required momentum fields angular", "quarantined target required Input",
        "target required Input group", "Source status Gate audit", "status Gate audit controls",
        "Gate audit controls null",
        "CODATA Record Target MeV", "MeV NIST CODATA Record", "NIST CODATA Record Target",
        "external target declared Record", "input gate table Record",
        "SI STIPULATED GAIN Stage", "STIPULATED GAIN Stage Boundary",
        "collision shedding debris RD", "duration interface stores RD",
        "independent flux yields re", "neither structural support RD",
        "reflection duration ladder RD", "reflection duration ratios RD",
        "structural support RD nor", "using support scalar RD",
        "while leaving RD and",
    }),
}
# Out-of-source-vocabulary words (>= 4 letters) may not occur more often in the Typst body than
# in the retained baseline body, except for these exact excesses (math/table-header linearisation
# and the Typst table-of-contents 'References' entry), measured on the clean candidate.
OOV_WORD_MIN_LEN = 4
RENDERED_OOV_EXCESS_ALLOWLIST: dict[str, dict[str, int]] = {
    "main": {"Anchor": 1, "Category": 1, "Entries": 1, "References": 1, "asym": 6, "decl": 1, "prop": 1},
    "manual": {
        "Artifact": 1, "Class": 1, "Jobs": 2, "Mass": 1, "Purpose": 1, "Quantity": 1,
        "References": 1, "Sheet": 1, "Unit": 1, "Value": 1, "bench": 1,
        "bend": 1, "neuro": 4, "peri": 1, "spike": 2,
    },
}
# OpenType Latin Modern Math scriptScriptPercentScaleDown = 50%: allowlisted 7.0pt/7.5pt tables
# legitimately emit nested math script-scripts at 3.5pt/3.75pt, while microscopic attacks stay < 3.5pt.
MIN_RENDERED_TEXT_SIZE = 3.5

# --- P7 / B6: post-baseline Gate C constants and pure XeLaTeX-free verification helpers ---

# Main added 3 numbered equations in 08_awareness_learning_mindfulness.typ at (168), (169), (170),
# shifting all 20 subsequent pre-baseline Main equations (168..187 -> 171..190) by +3.
POST_BASELINE_MAIN_EQ_SHIFT_START = 168
POST_BASELINE_MAIN_EQ_SHIFT_DELTA = 3

# Exact pinned candidate rendered body glyph counts (computed deterministically on clean Typst PDFs).
POST_BASELINE_CANDIDATE_GLYPH_COUNTS: dict[str, dict[str, int]] = {
    "main": {
        "+": 241, "<": 22, ">": 58, "\u2264": 73, "\u2265": 59,
        "\u2194": 61, "\u00d7": 75, "\u221e": 5, "\u2261": 6, "\u2205": 12, "\u2300": 0,
    },
    "manual": {
        "+": 650, "<": 31, ">": 134, "\u2264": 46, "\u2265": 40,
        "\u2194": 98, "\u00d7": 137, "\u221e": 5, "\u2261": 4, "\u2205": 5, "\u2300": 0,
    },
}
POST_BASELINE_GLYPH_COMPACTION_SLACK: dict[str, dict[str, int]] = {
    "main": {"\u2194": 5},
    "manual": {},
}
# Compacted Manual prose reduced two section-number citations (§1.3: 8->7 in 00_scope,
# §9.6: 3->2 in 01_rest_energy_prediction) matched by the \d+\.\d+ decimal regex; zero numeric decimal slack.
POST_BASELINE_COMPACTED_SECTION_REF_SLACK: dict[str, dict[str, int]] = {
    "main": {},
    "manual": {"1.3": 1, "9.6": 1},
}

# Uncaptioned longtable slots that advance LaTeX's table counter without printing "Table N:":
# Manual has 2 uncaptioned longtables (00_native_closure_wave_temporal_fixtures, 00_awareness_fixtures),
# which shifted from table counter slots (2, 3) in 98ddfa0 to (3, 5) after inserting new Chapter 1 tables.
POST_BASELINE_UNCAPTIONED_TABLE_SLOTS: dict[str, tuple[tuple[int, ...], tuple[int, ...]]] = {
    "main": ((), ()),
    "manual": ((2, 3), (3, 5)),
}

# Exact 5 added non-AMS hyperref /GoToR destinations (Section 5: 126, 134; Section 6: 168, 169, 170)
# + 1 added AMS (RG9) tag in Manual->Main links.
POST_BASELINE_GOTOR_ADDED_NON_AMS: frozenset[str] = frozenset({
    "equation.5.126",
    "equation.5.134",
    "equation.6.168",
    "equation.6.169",
    "equation.6.170",
})
POST_BASELINE_GOTOR_ADDED_AMS_TAGS: frozenset[str] = frozenset({"(RG9)"})

# Exact 6 new unique Manual->Main ref_ids added post-baseline (83 baseline -> 89 current unique targets).
POST_BASELINE_MANUAL_ADDED_MAINREF_IDS: frozenset[str] = frozenset({
    "main:eq:awareness-cell-density",
    "main:eq:awareness-iterated-carriage",
    "main:eq:awareness-reos-response",
    "main:eq:cluster-chiral-parity-split",
    "main:eq:cluster-core-shell-chiral-beat",
    "main:eq:cluster-sadar-balance",
    "main:eq:duon-wavelet-packet",
    "main:eq:exoshedding-lift",
    "main:eq:frg-identity-two-gate",
    "main:eq:frg-return-relation",
    "main:eq:packet-rank-transport",
    "main:eq:packet-recipient-three-outcomes",
    "main:eq:packet-shedding-conservation",
    "main:eq:packet-standing-propagating-split",
    "main:eq:scale-invariant-cadence-shell-law",
    "main:subsec:all-scale-duon-wavelet-packets",
    "main:subsec:cluster-sadar-scale-invariant",
    "main:subsec:coord-zero-support-enclosure-grouping",
    "main:subsec:packet-shell-kick-reflection",
    "main:tab:main-enclosure-shedding-ladder",
})

# Exact post-baseline bracketed-number additions in rendered body text:
# Main added 1 inline citation [7, 8] in 08_awareness_learning_mindfulness;
# Manual kept all 36 \cite calls identical and added 9 non-citation numeric intervals/lists.
POST_BASELINE_MAIN_CITE_ADDED = "[7, 8]"
POST_BASELINE_MANUAL_BRACKET_ADDED: dict[str, int] = {
    "[900027, 900028]": 1,
    "[77, 88]": 1,
    "[0, 1]": 5,
    "[1, 2]": 1,
    "[0, 30]": 1,
}

# Exact declared Main PDF outline heading delta vs 98ddfa0 (Main compaction + Phase 1 scale-invariant SADAR + 08_awareness additions).
POST_BASELINE_MAIN_OUTLINE_REMOVED: frozenset[tuple[int, str]] = frozenset({
    (2, "Self-return and cross-return"),
    (2, "Boundary-relative simultaneity"),
    (2, "Sheddic route reference"),
    (2, "Component projection"),
    (2, "Even sequence"),
    (2, "E2 duon"),
    (2, "Outer enclosures"),
    (2, "E4 tetron"),
    (2, "Hexon"),
    (2, "Octon"),
    (2, "Decon"),
    (2, "Higher even enclosures"),
    (2, "Filled shared enclosure"),
    (1, "Shell paths"),
    (2, "Shell-path closure references"),
    (2, "Definition and normalization"),
    (2, "Orthogonality"),
    (2, "Inversion and uniqueness"),
    (2, "Linearity"),
    (2, "Shift and modulation"),
    (2, "Convolution and product"),
    (2, "Correlation and power"),
    (2, "Parseval"),
    (2, "Real traces and standing coordinates"),
    (2, "Recurrence subgroup"),
    (2, "Direct products"),
    (2, "Spine audit"),
    (2, "Boundary audit"),
    (2, "SADAR audit"),
    (2, "Seat/enclosure routing audit"),
    (2, "Sheddic path audit"),
    (2, "Symbol audit"),
    (2, "Cycle and polyrhythm audit"),
    (2, "Fusion closure audit"),
    (2, "Fractal field ring-gate audit"),
    (2, "Naming audit"),
    (2, "Wave audit"),
    (2, "Hinge triad"),
    (2, "Curl"),
    (2, "Nested curl"),
    (2, "Pin-curl"),
    (2, "Curling curls"),
    (2, "Monon"),
    (2, "Dion"),
    (2, "Duon"),
    (2, "Duad"),
    (1, "Scope"),
    (1, "Setup"),
    (1, "Cycle and wave identity"),
    (1, "Continuation and direction"),
    (1, "Flux and window current"),
})
POST_BASELINE_MAIN_OUTLINE_ADDED: frozenset[tuple[int, str]] = frozenset({
    (2, "All-scale duon wavelet packets and standing/propagating decomposition"),
    (2, "Scale-invariant single-field and cluster SADAR"),
    (2, "Even sequence and outer enclosures"),
    (2, "All-scale shed packets, shell seating, recipient kick/reflection, and chiral beats"),
    (2, "Transform, orthogonality, and inversion"),
    (2, "Algebraic, convolution, correlation, and Parseval identities"),
    (2, "Real symmetry, recurrence subgroup, and product factorization"),
    (2, "Spine, boundary, SADAR, and routing audits"),
    (2, "Cycle, fusion, ring-gate, naming, and wave audits"),
    (1, "Iterated octave carriage and top-down exposure"),
    (1, "Finite cell densities and boundary-control response"),
    (1, "Scope and setup"),
    (1, "Scope and presentation audit"),
})


def _expected_post_baseline_float_delta(surf: str, prefix: str) -> int:
    labels = POST_BASELINE_MAIN_LABELS if surf == "main" else POST_BASELINE_MANUAL_LABELS
    lbl_prefix = "tab:" if prefix == "Table" else "fig:"
    return sum(1 for lbl in labels if lbl.startswith(lbl_prefix))


def _verify_baseline_float_number_sets(
    surf: str,
    prefix: str,
    b_nums: list[int],
    cand_nums: list[int],
    *,
    cand_label: str = "typst",
    peer_cand_nums: list[int] | None = None,
    expected_delta: int | None = None,
    base_uncaptioned_slots: tuple[int, ...] = (),
    cand_uncaptioned_slots: tuple[int, ...] = (),
) -> None:
    """Verify Table/Figure rendered numbering vs historical baseline + peer candidate strict equality."""
    delta = _expected_post_baseline_float_delta(surf, prefix) if expected_delta is None else expected_delta
    b_sorted = sorted(set(b_nums))
    c_sorted = sorted(set(cand_nums))
    require(
        len(c_sorted) == len(b_sorted) + delta,
        f"{surf} rendered {prefix} count delta mismatch ({cand_label}): "
        f"base={len(b_sorted)}, cand={len(c_sorted)}, expected_delta={delta}",
    )
    b_unc = set(base_uncaptioned_slots)
    c_unc = set(cand_uncaptioned_slots)
    require(
        not (set(b_sorted) & b_unc),
        f"{surf} baseline {prefix} uncaptioned slots unexpectedly captioned: {sorted(set(b_sorted) & b_unc)}",
    )
    require(
        not (set(c_sorted) & c_unc),
        f"{surf} candidate {prefix} uncaptioned slots unexpectedly captioned ({cand_label}): "
        f"{sorted(set(c_sorted) & c_unc)}",
    )
    b_full = sorted(set(b_sorted) | b_unc)
    c_full = sorted(set(c_sorted) | c_unc)
    require(
        b_full == list(range(1, len(b_full) + 1)),
        f"{surf} baseline {prefix} numbering non-contiguous: {b_full}",
    )
    require(
        c_full == list(range(1, len(c_full) + 1)),
        f"{surf} candidate {prefix} numbering non-contiguous ({cand_label}): {c_full}",
    )
    require(
        set(b_full) <= set(c_full),
        f"{surf} rendered {prefix} numbering regression ({cand_label}): "
        f"missing={sorted(set(b_full) - set(c_full))}",
    )
    if not b_unc and not c_unc:
        require(
            set(b_sorted) <= set(c_sorted),
            f"{surf} rendered {prefix} numbering drift vs historical LaTeX PDF ({cand_label}): "
            f"base={b_sorted} vs cand={c_sorted}",
        )
    if peer_cand_nums is not None:
        peer_sorted = sorted(set(peer_cand_nums))
        require(
            c_sorted == peer_sorted,
            f"{surf} rendered {prefix} numbering mismatch between Typst and generated LaTeX ({cand_label}): "
            f"cand={c_sorted} vs peer={peer_sorted}",
        )


def _expand_tex_document_body(tex_root: Path, surf: str) -> str:
    """Recursively expand \\input{...} in TeX document order and return text after \\begin{document}."""
    main_rel = "main.tex" if surf == "main" else "manual/main.tex"
    base_dir = tex_root if surf == "main" else tex_root / "manual"
    seen: set[Path] = set()

    def _expand(p: Path) -> str:
        resolved = p.resolve()
        if resolved in seen or not resolved.is_file():
            return ""
        seen.add(resolved)
        txt = strip_tex_comments(resolved.read_text(encoding="utf-8"))

        def _rep(m: re.Match) -> str:
            rel = m.group(1).strip()
            rel_tex = rel if rel.endswith(".tex") else f"{rel}.tex"
            cand = base_dir / rel_tex
            if not cand.is_file():
                cand = resolved.parent / rel_tex
            return _expand(cand)

        return re.sub(r"\\input\{([^}]+)\}", _rep, txt)

    full = _expand(tex_root / main_rel)
    m_doc = re.search(r"\\begin\{document\}", full)
    return full[m_doc.end():] if m_doc else full


def _extract_tex_baseline_anchor_numbers(
    tex_root: Path,
    surf: str,
    audit_mod=None,
) -> dict[str, tuple[str, str]]:
    """Compute exact (kind, number) for every label in a TeX document tree in true document order."""
    if audit_mod is None:
        audit_mod = load_module(ROOT, "aod_audit_scientific_sources", "scripts/audit_scientific_sources.py")
    _, parts = audit_mod.include_graph(tex_root, surf, representation="tex")
    eq_nums, _ = extract_tex_equation_numbers(parts)
    out: dict[str, tuple[str, str]] = {}
    for lbl, num in eq_nums.items():
        kind = "rg-equation" if str(num).startswith("RG") else "equation"
        out[lbl] = (kind, str(num))

    full = _expand_tex_document_body(tex_root, surf)
    sec = sub = ssub = 0
    in_app = False
    app_idx = 0
    tbl = fig = 0
    pat = re.compile(
        r"(\\appendix\b)"
        r"|\\(section|subsection|subsubsection)(\*?)(?:\[[^\]]*\])?\{"
        r"|\\begin\{(table\*?|longtable|figure\*?)\}"
        r"|\\end\{(table\*?|longtable|figure\*?)\}"
        r"|\\label\{([^}]+)\}"
    )
    cur_kind: str | None = None
    cur_num: str | None = None
    env_stack: list[tuple[str, int]] = []
    for m in pat.finditer(full):
        if m.group(1):
            in_app = True
            sec = sub = ssub = 0
        elif m.group(2):
            cmd, star = m.group(2), m.group(3)
            if star:
                cur_kind, cur_num = None, None
                continue
            if not in_app:
                if cmd == "section":
                    sec += 1
                    sub = 0
                    ssub = 0
                    cur_kind, cur_num = "section", f"{sec}"
                elif cmd == "subsection":
                    sub += 1
                    ssub = 0
                    cur_kind, cur_num = "subsection", f"{sec}.{sub}"
                else:
                    ssub += 1
                    cur_kind, cur_num = "subsubsection", f"{sec}.{sub}.{ssub}"
            else:
                if cmd == "section":
                    app_idx += 1
                    sub = 0
                    ssub = 0
                    cur_kind, cur_num = "appendix", chr(ord("A") + app_idx - 1)
                elif cmd == "subsection":
                    sub += 1
                    ssub = 0
                    cur_kind, cur_num = "appendix-subsection", f"{chr(ord('A') + app_idx - 1)}.{sub}"
                else:
                    ssub += 1
                    cur_kind, cur_num = "appendix-subsubsection", f"{chr(ord('A') + app_idx - 1)}.{sub}.{ssub}"
        elif m.group(4):
            if m.group(4).startswith("figure"):
                fig += 1
                env_stack.append(("figure", fig))
            else:
                tbl += 1
                env_stack.append(("table", tbl))
        elif m.group(5):
            if env_stack:
                env_stack.pop()
        elif m.group(6):
            lbl = m.group(6)
            if lbl in out:
                continue
            if env_stack:
                out[lbl] = (env_stack[-1][0], str(env_stack[-1][1]))
            elif cur_kind is not None and cur_num is not None:
                out[lbl] = (cur_kind, cur_num)
    return out


def _anchor_needle(kind: str, num: str) -> str:
    if kind == "table":
        return f"Table {num}:"
    if kind == "figure":
        return f"Figure {num}:"
    if kind in ("equation", "rg-equation"):
        return f"({num})"
    return f"{num} "


def _verify_resolved_anchor_presence(
    surf: str,
    entries_map: dict[str, dict],
    cand_flat: str,
    *,
    cand_label: str = "typst",
    base_flat: str | None = None,
    base_anchor_numbers: dict[str, tuple[str, str]] | None = None,
) -> dict[str, int]:
    """Verify all candidate resolved anchors in cand_flat, and pre-baseline anchors (with 98ddfa0 numbers) in base_flat."""
    post_labels = POST_BASELINE_MAIN_LABELS if surf == "main" else POST_BASELINE_MANUAL_LABELS
    cand_checked = 0
    base_checked = 0
    for lbl, e in sorted(entries_map.items()):
        k, num = str(e["kind"]), str(e["number"])
        needle = _anchor_needle(k, num)
        require(
            needle in cand_flat,
            f"{surf} resolved anchor {lbl} ({k} {num}) absent from {cand_label} PDF: {needle!r}",
        )
        cand_checked += 1
        if base_flat is not None and lbl not in post_labels:
            if base_anchor_numbers is not None:
                require(
                    lbl in base_anchor_numbers,
                    f"{surf} pre-baseline label {lbl} missing from extracted 98ddfa0 baseline anchor map",
                )
                bk, bnum = base_anchor_numbers[lbl]
            else:
                bk, bnum = k, num
                if surf == "main" and k == "equation" and bnum.isdigit():
                    n_int = int(bnum)
                    if n_int >= POST_BASELINE_MAIN_EQ_SHIFT_START + POST_BASELINE_MAIN_EQ_SHIFT_DELTA:
                        bnum = str(n_int - POST_BASELINE_MAIN_EQ_SHIFT_DELTA)
            b_needle = _anchor_needle(bk, bnum)
            require(
                b_needle in base_flat,
                f"{surf} pre-baseline anchor {lbl} ({bk} {bnum}) absent from historical baseline PDF: {b_needle!r}",
            )
            base_checked += 1
    return {
        "candidate_anchors_verified": cand_checked,
        "baseline_anchors_verified": base_checked,
    }


def _verify_rendered_glyph_parity(
    surf: str,
    b_body_s: str,
    t_body_s: str,
    *,
    g_body_s: str | None = None,
    expected_candidate_counts: dict[str, int] | None = None,
    compaction_slack: dict[str, int] | None = None,
) -> dict[str, int]:
    """Verify rendered operator/relation glyph counts against pinned candidate counts, baseline floors, and peer LaTeX."""
    exp_map = POST_BASELINE_CANDIDATE_GLYPH_COUNTS[surf] if expected_candidate_counts is None else expected_candidate_counts
    slack_map = POST_BASELINE_GLYPH_COMPACTION_SLACK[surf] if compaction_slack is None else compaction_slack
    glyphs: dict[str, int] = {}
    for g in RENDERED_GLYPH_PARITY_SET:
        bcount = b_body_s.count(g)
        tcount = t_body_s.count(g)
        slack = slack_map.get(g, 0)
        if g in exp_map:
            exp_c = exp_map[g]
            require(
                tcount == exp_c,
                f"Rendered glyph {g!r} count differs in {surf}.pdf: "
                f"expected={exp_c} vs typst={tcount} (base={bcount})",
            )
        require(
            bcount <= tcount + slack,
            f"Rendered glyph {g!r} count differs in {surf}.pdf: "
            f"base={bcount} exceeds typst={tcount} + slack={slack}",
        )
        if g_body_s is not None:
            gcount = g_body_s.count(g)
            require(
                gcount == tcount,
                f"Rendered glyph {g!r} count differs in latex/{surf}.pdf vs {surf}.pdf: "
                f"gen={gcount} vs typst={tcount}",
            )
        glyphs[g] = tcount
    return glyphs


def _norm_bracket_cite(tok: str) -> str:
    return re.sub(r"\s*,\s*", ", ", tok.strip())


def _verify_rendered_citation_sequence(
    surf: str,
    b_body_s: str,
    cand_body_s: str,
    *,
    cand_label: str = "typst",
    peer_body_s: str | None = None,
    expected_added: dict[str, int] | None = None,
) -> list[str]:
    """Verify baseline bracketed citations remain an ordered subsequence, only declared additions occur, and peers match."""
    b_cites = [_norm_bracket_cite(x) for x in re.findall(r"\[\d+(?:,\s*\d+)*\]", b_body_s)]
    c_cites = [_norm_bracket_cite(x) for x in re.findall(r"\[\d+(?:,\s*\d+)*\]", cand_body_s)]
    if expected_added is None:
        exp_added_counter = (
            Counter({POST_BASELINE_MAIN_CITE_ADDED: 1})
            if surf == "main"
            else Counter(POST_BASELINE_MANUAL_BRACKET_ADDED)
        )
    else:
        exp_added_counter = Counter({_norm_bracket_cite(k): v for k, v in expected_added.items()})

    added_cites: list[str] = []
    bi = 0
    for tok in c_cites:
        if bi < len(b_cites) and tok == b_cites[bi]:
            bi += 1
        else:
            added_cites.append(tok)
    first_missing = b_cites[bi] if bi < len(b_cites) else None
    require(
        bi == len(b_cites),
        f"{surf} rendered inline citation subsequence mismatch vs baseline PDF ({cand_label}): "
        f"matched={bi}/{len(b_cites)}, first_missing={first_missing!r}",
    )
    require(
        Counter(added_cites) == exp_added_counter,
        f"{surf} rendered inline citation post-baseline delta mismatch ({cand_label}): "
        f"expected_added={dict(exp_added_counter)} vs actual_added={dict(Counter(added_cites))}",
    )
    if peer_body_s is not None:
        peer_cites = [_norm_bracket_cite(x) for x in re.findall(r"\[\d+(?:,\s*\d+)*\]", peer_body_s)]
        require(
            c_cites == peer_cites,
            f"{surf} rendered inline citation sequence mismatch between {cand_label} and peer PDF: "
            f"cand={len(c_cites)} vs peer={len(peer_cites)}",
        )
    return c_cites


def _verify_manual_mainref_displays(
    manual_mainrefs_raw: list[dict],
    cand_manual_flat: str,
    *,
    base_manual_flat: str | None = None,
    gen_manual_flat: str | None = None,
    base_main_anchors: dict[str, tuple[str, str]] | None = None,
) -> dict[str, int]:
    """Verify all 188 Manual->Main displays in candidate/gen Manual PDFs and pre-baseline displays in 98ddfa0 Manual PDF."""
    cand_matched = 0
    gen_matched = 0
    base_matched = 0
    for item in manual_mainrefs_raw:
        v = item["value"]
        disp = str(v["resolved_display"])
        ref_id = str(v["ref_id"])
        raw_id = str(v.get("raw_id") or ref_id.removeprefix("main:"))
        require(
            disp in cand_manual_flat,
            f"Resolved Manual->Main reference {disp!r} ({ref_id}) not found in candidate Manual PDF",
        )
        cand_matched += 1
        if gen_manual_flat is not None:
            require(
                disp in gen_manual_flat,
                f"Resolved Manual->Main reference {disp!r} ({ref_id}) not found in generated LaTeX Manual PDF",
            )
            gen_matched += 1
        if base_manual_flat is not None and ref_id not in POST_BASELINE_MANUAL_ADDED_MAINREF_IDS:
            cur_num = str(v.get("resolved_number", ""))
            kind = str(v.get("resolved_kind", ""))
            base_disp = disp
            if base_main_anchors is not None and raw_id in base_main_anchors:
                _, b_num = base_main_anchors[raw_id]
                if cur_num and b_num != cur_num:
                    base_disp = disp.replace(f"({cur_num})", f"({b_num})", 1) if f"({cur_num})" in disp else disp.replace(cur_num, b_num, 1)
            elif kind == "equation" and cur_num.isdigit():
                n_int = int(cur_num)
                if n_int >= POST_BASELINE_MAIN_EQ_SHIFT_START + POST_BASELINE_MAIN_EQ_SHIFT_DELTA:
                    b_num = str(n_int - POST_BASELINE_MAIN_EQ_SHIFT_DELTA)
                    base_disp = disp.replace(f"({cur_num})", f"({b_num})", 1) if f"({cur_num})" in disp else disp.replace(cur_num, b_num, 1)
            require(
                base_disp in base_manual_flat,
                f"Resolved pre-baseline Manual->Main reference {base_disp!r} (current {disp!r}, {ref_id}) "
                f"not found in baseline Manual PDF",
            )
            base_matched += 1
    return {
        "candidate_displays_matched": cand_matched,
        "generated_latex_displays_matched": gen_matched,
        "baseline_displays_matched": base_matched,
    }


def _check_rendered_prose_clauses(
    prose_clauses: list[tuple[str, str]],
    cand_norm: str,
    cand_label: str,
    b_norm: str | None,
    *,
    cap_repeated_headers: bool = False,
    post_baseline_tex_rels: frozenset[str] = frozenset(),
) -> dict:
    """Verify source prose clauses against baseline PDF (count parity) or post-baseline candidate rendering."""
    def _clause_variants(sent: str) -> list[str]:
        out_v = [" " + sent + " "]
        if " SADAR " in out_v[0]:
            out_v.append(out_v[0].replace(" SADAR ", " S "))
        return out_v

    all_sents = [
        (src_rel, sent)
        for src_rel, clause in prose_clauses
        for sent in _split_sentence_clauses(clause)
    ]
    sent_src_counts = Counter(sent for _, sent in all_sents)
    total = anchored = post_verified = typst_only = 0
    unverified: list[str] = []
    for src_rel, sent in all_sents:
        total += 1
        variants = _clause_variants(sent)
        hit = None
        if b_norm is not None:
            hit = next((v for v in variants if b_norm.count(v) >= 1), None)
        if hit is not None:
            bc, tc = b_norm.count(hit), cand_norm.count(hit)
            expected_min = min(bc, sent_src_counts[sent]) if cap_repeated_headers else bc
            require(
                tc >= expected_min,
                f"Rendered prose mismatch in {cand_label} (from {src_rel}): "
                f"clause {sent!r} count base={bc} (expected>={expected_min}) vs candidate={tc}",
            )
            anchored += 1
            continue
        if b_norm is not None and src_rel in post_baseline_tex_rels:
            if any(v in cand_norm for v in variants):
                post_verified += 1
            else:
                if any(w.lower() in SCIENTIFIC_QUALIFIERS for w in sent.split()):
                    require(
                        False,
                        f"Rendered prose clause missing in {cand_label} (possible #show rule mutation, "
                        f"from {src_rel}): {sent!r}",
                    )
                unverified.append(f"{src_rel}: {sent[:120]}")
            continue
        if b_norm is None and any(w.lower() in SCIENTIFIC_QUALIFIERS for w in sent.split()):
            require(
                any(v in cand_norm for v in variants),
                f"Rendered prose clause missing in {cand_label} (possible #show rule mutation, "
                f"from {src_rel}): {sent!r}",
            )
        if any(v in cand_norm for v in variants):
            typst_only += 1
        else:
            unverified.append(f"{src_rel}: {sent[:120]}")
    return {
        "source_clauses_total": total,
        "baseline_anchored": anchored,
        "post_baseline_verified": post_verified,
        "typst_rendering_verified_only": typst_only,
        "unverified": len(unverified),
        "unverified_samples": unverified[:10],
    }


def _source_prose_vocab(gate_b_info: dict) -> set[str]:
    vocab: set[str] = set()
    for surf in ("main", "manual"):
        for _, clause in gate_b_info["_prose_clauses"][surf]:
            vocab.update(w for w in clause.split() if w.isalpha())
    return vocab


def _dehyphenate_with_vocab(t: str, vocab: set[str]) -> str:
    """Undo XeLaTeX line-break hyphenation, bound to the source prose vocabulary."""
    def rep(m: re.Match) -> str:
        a, b = m.group(1), m.group(2)
        if (a + b) in vocab or not (a in vocab and b in vocab):
            return a + b
        return a + " " + b
    return re.sub(r"([A-Za-z]+)-\n([a-z]+)", rep, t)


def _rendered_body(raw_pdf_text: str) -> str:
    """Text before the LAST 'References' heading (the first match is the table of contents)."""
    ms = list(re.finditer(r"(?:^|\n|\x0c)References\s*\n", raw_pdf_text))
    return raw_pdf_text[:ms[-1].start()] if ms else raw_pdf_text


def _vocab_runs(tokens: list[str], vocab: set[str]) -> list[list[str]]:
    runs: list[list[str]] = []
    cur: list[str] = []
    for x in tokens:
        if x.isalpha() and len(x) >= 2 and x in vocab:
            cur.append(x)
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    return runs


def _run_ngrams(runs: list[list[str]], n: int = INSERTION_NGRAM) -> list[str]:
    out: list[str] = []
    for r in runs:
        for i in range(len(r) - n + 1):
            out.append(" ".join(r[i:i + n]))
    return out


_PDF_TOK = re.compile(
    rb"\((?:\\.|[^\\)])*\)|<[0-9A-Fa-f\s]*>|\[|\]|/[^\s/\[\]()<>]+|[-+]?\d*\.?\d+|[A-Za-z'\"*]+"
)
_PDF_NUM = re.compile(rb"[-+]?\d*\.?\d+")


def _extract_extgstate_ca(resources) -> dict[str, float]:
    out: dict[str, float] = {}
    if not resources:
        return out
    res_obj = resources.get_object() if hasattr(resources, "get_object") else resources
    egs = res_obj.get("/ExtGState")
    if not egs:
        return out
    egs_obj = egs.get_object() if hasattr(egs, "get_object") else egs
    for k, v in egs_obj.items():
        vo = v.get_object() if hasattr(v, "get_object") else v
        if isinstance(vo, dict) and "/ca" in vo:
            out[str(k)] = float(vo["/ca"])
    return out


_SHARED_FIGURE_EXPORTER = None


def _shared_figure_exporter():
    """Load the single shared scripts/export_typst_figures.py module so raster inspection cannot diverge."""
    global _SHARED_FIGURE_EXPORTER
    if _SHARED_FIGURE_EXPORTER is None:
        exp_path = Path(__file__).resolve().parent / "export_typst_figures.py"
        _SHARED_FIGURE_EXPORTER = load_module(exp_path.parents[1], "aod_shared_export_typst_figures", "scripts/export_typst_figures.py")
    return _SHARED_FIGURE_EXPORTER


def _inspect_pdf_rasters(pdf_path: Path) -> dict:
    """Shared recursive PDF raster census covering /Image XObjects and inline BI/ID/EI images."""
    return _shared_figure_exporter().inspect_pdf_rasters(pdf_path)


def _require_zero_pdf_rasters(pdf_path: Path, label: str) -> dict:
    """Shared fail-closed pure-vector check rejecting any /Image XObject, inline image, or malformed stream."""
    return _shared_figure_exporter().require_zero_pdf_rasters(pdf_path, label)


def _count_pdf_raster_xobjects(pdf_path: Path) -> int:
    """Return total raster count (Image XObjects + inline images) via the shared PDF raster inspector."""
    return int(_inspect_pdf_rasters(pdf_path)["total_raster_images"])


def _require_zero_pdf_raster_xobjects(pdf_path: Path, label: str) -> int:
    """Backward-compatible wrapper enforcing zero XObject and inline raster images via the shared guard."""
    return int(_require_zero_pdf_rasters(pdf_path, label)["total_raster_images"])


def _pure_vector_surfaces(root: Path, vf_manifest: dict) -> set[str]:
    """Return surfaces where all active figures in typst/figure_inventory.json are CONVERTED_VECTOR."""
    vf_comps = vf_manifest.get("vector_figure_components", {})
    if not vf_comps:
        return set()
    inv_map = _load_figure_inventory_map(root)
    inv_figures = list(inv_map.values())
    require(
        bool(inv_figures),
        "typst/figure_inventory.json contains no figures despite declared vector_figure_components",
    )
    out: set[str] = set()
    for surf in ("main", "manual"):
        surf_comps = [k for k in vf_comps if k.startswith(f"typst/lib/figures/{surf}/")]
        surf_inv = [f for f in inv_figures if f.get("surface") == surf]
        if surf_comps and surf_inv and all(f.get("conversion_status") in ("CONVERTED_VECTOR", "AUTHORED_NATIVE_VECTOR") for f in surf_inv):
            out.add(surf)
    return out


def _verify_figure9_math_attachment(
    typst_bin: str,
    root: Path,
    comp_rel: str = "typst/lib/figures/main/cycle_disturbance_shedding.typ",
) -> dict:
    """Verify compiled Typst math AST of Main Figure 9: P_W^S (partial F, omega) = ... has top=S alone and baseline args."""
    comp_path = root / comp_rel
    require(comp_path.is_file(), f"Missing Main Figure 9 component: {comp_rel}")
    proc = subprocess.run(
        [typst_bin, "query", "--root", str(root), str(comp_path), "math.equation"],
        capture_output=True,
        text=True,
        check=True,
    )
    eqs = json.loads(proc.stdout)

    def _non_space_leaves(node) -> list[str]:
        if isinstance(node, dict):
            fn = node.get("func")
            if fn in ("symbol", "text"):
                return [str(node.get("text", ""))]
            if fn == "space":
                return []
            out_toks: list[str] = []
            for key in ("body", "child", "children"):
                if key in node:
                    out_toks.extend(_non_space_leaves(node[key]))
            return out_toks
        if isinstance(node, list):
            out_toks = []
            for it in node:
                out_toks.extend(_non_space_leaves(it))
            return out_toks
        return []

    matched_p_eqs = 0
    for eq in eqs:
        body = eq.get("body")
        if not isinstance(body, dict) or body.get("func") != "sequence":
            continue
        children = [c for c in body.get("children", []) if not (isinstance(c, dict) and c.get("func") == "space")]
        eq_idx = next(
            (i for i, c in enumerate(children) if isinstance(c, dict) and c.get("func") == "symbol" and c.get("text") == "="),
            None,
        )
        if eq_idx is None or eq_idx == 0:
            continue
        lhs = children[:eq_idx]
        first = lhs[0]
        if not (isinstance(first, dict) and first.get("func") == "attach" and first.get("base") == {"func": "symbol", "text": "P"}):
            continue
        matched_p_eqs += 1
        require(
            first.get("b") == {"func": "symbol", "text": "W"},
            f"Figure 9 formula bottom attachment mismatch: expected W, got {first.get('b')!r}",
        )
        t_node = first.get("t")
        t_is_s = t_node == {"func": "symbol", "text": "S"} or (
            isinstance(t_node, dict)
            and t_node.get("func") == "styled"
            and t_node.get("child") == {"func": "symbol", "text": "S"}
        )
        require(
            t_is_s,
            f"Figure 9 formula superscript attachment defect: top attachment must be S/frak(S) alone (not arguments), got {t_node!r}",
        )
        require(
            len(lhs) == 2 and isinstance(lhs[1], dict) and lhs[1].get("func") == "lr",
            f"Figure 9 formula missing baseline parenthesized argument group after P_W^(frak(S)): lhs={lhs!r}",
        )
        arg_tokens = _non_space_leaves(lhs[1])
        require(
            arg_tokens == ["(", "∂", "F", ",", "ω", ")"],
            f"Figure 9 formula baseline arguments mismatch: expected ['(', '∂', 'F', ',', 'ω', ')'], got {arg_tokens!r}",
        )
    require(
        matched_p_eqs == 1,
        f"Expected exactly 1 compiled P_W^(frak(S)) (∂F, ω) = ... equation in {comp_rel}, found {matched_p_eqs}",
    )
    return {
        "component": comp_rel,
        "base": "P",
        "bottom": "W",
        "top": "frak(S)",
        "baseline_args": ["(", "∂", "F", ",", "ω", ")"],
        "verified": True,
    }


_SCAN_PDF_TEXT_PAINT_CACHE: dict[str, dict] = {}


def _scan_pdf_text_paint(pdf_path: Path) -> dict:
    """Every text-showing operator must paint opaque black fill (ca == 1), no zero-area clip,
    render mode 0, and font size >= 4pt."""
    pdf_sha = sha256_file(pdf_path)
    cached = _SCAN_PDF_TEXT_PAINT_CACHE.get(pdf_sha)
    if cached is not None:
        return dict(cached)
    from pypdf import PdfReader

    black = {("g", (0.0,)), ("sc", (0.0,)), ("scn", (0.0,)), ("rg", (0.0, 0.0, 0.0)), ("k", (0.0, 0.0, 0.0, 1.0))}
    reader = PdfReader(str(pdf_path))
    text_ops = 0
    bad: list[str] = []
    min_size: float | None = None

    def scan_stream(
        raw: bytes,
        resources,
        init_state: tuple = (("g", (0.0,)), 0, None, 1.0, False),
        depth: int = 0,
    ) -> None:
        nonlocal text_ops, min_size
        if depth > 6:
            return
        ext_ca = _extract_extgstate_ca(resources)
        res_obj = resources.get_object() if (resources and hasattr(resources, "get_object")) else (resources or {})
        xobjs_raw = res_obj.get("/XObject") if isinstance(res_obj, dict) else None
        xobjs = xobjs_raw.get_object() if (xobjs_raw and hasattr(xobjs_raw, "get_object")) else (xobjs_raw or {})

        fill, tr, size, ca, zero_clip = init_state
        gs: list[tuple] = []
        operands: list[bytes] = []
        path_pts: list[tuple[float, float]] = []
        pending_zero_clip = False

        for t in _PDF_TOK.findall(raw):
            if t[:1] in b"(<[]/" or _PDF_NUM.fullmatch(t):
                operands.append(t)
                continue
            op = t.decode("latin1")
            nums: list[float] = []
            for x in reversed(operands):
                if not _PDF_NUM.fullmatch(x):
                    break
                nums.insert(0, float(x))
            if op == "q":
                gs.append((fill, tr, size, ca, zero_clip))
            elif op == "Q" and gs:
                fill, tr, size, ca, zero_clip = gs.pop()
            elif op == "gs" and operands and operands[-1].startswith(b"/"):
                gs_name = operands[-1].decode("latin1")
                if gs_name in ext_ca:
                    ca = ext_ca[gs_name]
            elif op in ("m", "l") and len(nums) >= 2:
                path_pts.append((nums[-2], nums[-1]))
            elif op == "c" and len(nums) >= 6:
                path_pts.extend([(nums[-6], nums[-5]), (nums[-4], nums[-3]), (nums[-2], nums[-1])])
            elif op in ("v", "y") and len(nums) >= 4:
                path_pts.extend([(nums[-4], nums[-3]), (nums[-2], nums[-1])])
            elif op == "re" and len(nums) >= 4:
                rx, ry, rw, rh = nums[-4], nums[-3], nums[-2], nums[-1]
                path_pts.extend([(rx, ry), (rx + rw, ry), (rx + rw, ry + rh), (rx, ry + rh)])
            elif op in ("W", "W*"):
                if path_pts:
                    xs = [pt[0] for pt in path_pts]
                    ys = [pt[1] for pt in path_pts]
                    if (max(xs) - min(xs)) < 1e-4 or (max(ys) - min(ys)) < 1e-4:
                        pending_zero_clip = True
            elif op in ("n", "S", "s", "f", "F", "f*", "B", "B*", "b", "b*"):
                if pending_zero_clip:
                    zero_clip = True
                    pending_zero_clip = False
                path_pts.clear()
            elif op in ("g", "rg", "k"):
                fill = (op, tuple(nums[-{"g": 1, "rg": 3, "k": 4}[op]:]))
            elif op in ("sc", "scn"):
                fill = (op, tuple(nums))
            elif op == "Tr" and nums:
                tr = int(nums[-1])
            elif op == "Tf" and nums:
                size = nums[-1]
            elif op == "Do" and operands and operands[-1].startswith(b"/"):
                xname = operands[-1].decode("latin1")
                if isinstance(xobjs, dict) and xname in xobjs:
                    xo = xobjs[xname].get_object()
                    if xo.get("/Subtype") == "/Form":
                        scan_stream(
                            xo.get_data(),
                            xo.get("/Resources") or resources,
                            (fill, tr, size, ca, zero_clip),
                            depth + 1,
                        )
            elif op in ("Tj", "TJ", "'", '"'):
                text_ops += 1
                if size is not None:
                    min_size = size if min_size is None else min(min_size, size)
                if (
                    fill not in black
                    or tr != 0
                    or ca < 0.999
                    or zero_clip
                    or (size is not None and size < MIN_RENDERED_TEXT_SIZE)
                ):
                    if len(bad) < 10:
                        bad.append(f"fill={fill} ca={ca} clip0={zero_clip} Tr={tr} size={size}")
            operands = []

    for page in reader.pages:
        contents = page.get_contents()
        if contents is None:
            continue
        scan_stream(contents.get_data(), page.get("/Resources"))

    require(text_ops > 0, f"No text-showing operators found in {pdf_path.name}")
    require(
        not bad,
        f"Rendered text in {pdf_path.name} is not opaque black/visible (hidden or recoloured text): {bad}",
    )
    res = {
        "text_show_operators": text_ops,
        "non_black_or_invisible": 0,
        "min_font_size": min_size,
        "alpha_and_clip_checked": True,
    }
    _SCAN_PDF_TEXT_PAINT_CACHE[pdf_sha] = res
    return dict(res)


def _typst_unit_to_eq_stub_tex(typ_text: str) -> str:
    """Extract ordered numbered and tagged block equations from a canonical Typst unit as minimal TeX stubs."""
    cleaned = strip_typst_comments(typ_text)
    stubs: list[str] = []
    # 1. Remove unnumbered #math.equation(..., numbering: none, ...) blocks so they are never counted
    pos = 0
    out_parts: list[str] = []
    marker = "#math.equation("
    while True:
        idx = cleaned.find(marker, pos)
        if idx < 0:
            out_parts.append(cleaned[pos:])
            break
        out_parts.append(cleaned[pos:idx])
        body, end_idx = read_balanced_group(cleaned, idx + len(marker) - 1, "(", ")")
        if "numbering: none" not in body:
            out_parts.append(cleaned[idx:end_idx])
        pos = end_idx
    visible = "".join(out_parts)
    # 2. Emit tagged and numbered block equations in source order
    pat = re.compile(
        r'#tagged-eq\(\s*"([^"]+)"\s*,\s*\$(?:[^$]|\\\$)*?\$\s*,\s*<([A-Za-z0-9:_-]+)>\s*\)'
        r'|\$\s+(?:[^$]|\\\$)+?\s+\$\s*<([A-Za-z0-9:_-]+)>',
        re.S,
    )
    for m in pat.finditer(visible):
        if m.group(1) is not None:
            stubs.append(f"\\begin{{equation*}}\\tag{{{m.group(1)}}}\\label{{{m.group(2)}}}\\end{{equation*}}")
        else:
            stubs.append(f"\\begin{{equation}}\\label{{{m.group(3)}}}\\end{{equation}}")
    return "\n".join(stubs)


def verify_evaluated_and_rendered(
    root: Path,
    typst_bin: str,
    outdir: Path,
    gate_b_info: dict | None = None,
    baseline_main_pdf: Path | None = None,
    baseline_manual_pdf: Path | None = None,
    baseline_root: Path | None = None,
    generated_latex_main_pdf: Path | None = None,
    generated_latex_manual_pdf: Path | None = None,
    *,
    check_generated_latex: bool = True,
) -> dict:
    b_root, tmp_base = _resolve_baseline_root(root, baseline_root)
    try:
        return _verify_evaluated_and_rendered_impl(
            root=root,
            typst_bin=typst_bin,
            outdir=outdir,
            gate_b_info=gate_b_info,
            baseline_main_pdf=baseline_main_pdf,
            baseline_manual_pdf=baseline_manual_pdf,
            b_root=b_root,
            generated_latex_main_pdf=generated_latex_main_pdf,
            generated_latex_manual_pdf=generated_latex_manual_pdf,
            check_generated_latex=check_generated_latex,
        )
    finally:
        if tmp_base is not None:
            tmp_base.cleanup()


def _verify_evaluated_and_rendered_impl(
    root: Path,
    typst_bin: str,
    outdir: Path,
    gate_b_info: dict | None,
    baseline_main_pdf: Path | None,
    baseline_manual_pdf: Path | None,
    b_root: Path,
    generated_latex_main_pdf: Path | None,
    generated_latex_manual_pdf: Path | None,
    check_generated_latex: bool = True,
) -> dict:
    if gate_b_info is None:
        manifest = json.loads((root / "typst/manifest.json").read_text(encoding="utf-8"))
        gate_b_info = verify_source_and_content_parity(
            root, manifest, baseline_root=b_root, typst_bin=typst_bin,
            check_generated_latex=check_generated_latex,
        )
    builder = load_module(root, "aod_build_typst", "scripts/build_typst.py")
    audit_mod = load_module(root, "aod_audit_scientific_sources", "scripts/audit_scientific_sources.py")

    build_report = builder.build_all(
        root=root,
        outdir=outdir,
        typst_bin=typst_bin,
        write_registry=False,
        check_registry_only=True,
    )
    main_digest = build_report["main_sources_sha256"]
    manual_digest = build_report["manual_sources_sha256"]

    main_src = root / "typst" / "main.typ"
    manual_src = root / "typst" / "manual" / "main.typ"
    manual_inputs = {
        "expected_main_digest": main_digest,
        "expected_main_pdf_filename": "main.pdf",
    }

    from concurrent.futures import ThreadPoolExecutor

    def _run_multi_query(doc_path: Path, selectors: dict[str, str], inputs: dict[str, str] | None = None) -> dict[str, list[dict]]:
        expr = "(" + ", ".join(f"{k}: query({sel})" + (
            ".map(m => (value: m.value, at: m.location().position()))" if k == "mainrefs" else "")
            for k, sel in selectors.items()) + ")"
        cmd = [typst_bin, "eval", "--root", str(root), expr, "--in", str(doc_path)]
        for k, v in (inputs or {}).items():
            cmd.extend(["--input", f"{k}={v}"])
        proc = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"typst eval failed ({doc_path}):\n{proc.stderr}")
        return json.loads(proc.stdout)

    main_selectors = {
        "refs": "<aod-ref-entry>",
        "bib": "<aod-bib-entry>",
        "eqs": "math.equation.where(block: true)",
    }
    manual_selectors = {
        "refs": "<aod-ref-entry>",
        "mainrefs": "<aod-mainref-use>",
        "bib": "<aod-bib-entry>",
        "eqs": "math.equation.where(block: true)",
    }
    if native_edition(root) in _MANUAL10_EDITIONS:
        manual_selectors["worked"] = "metadata"
    with ThreadPoolExecutor(max_workers=2) as pool:
        f_main = pool.submit(_run_multi_query, main_src, main_selectors, None)
        f_manual = pool.submit(_run_multi_query, manual_src, manual_selectors, manual_inputs)
        main_q = f_main.result()
        manual_q = f_manual.result()
    main_entries_raw = main_q["refs"]
    main_bib_raw = main_q["bib"]
    main_block_eqs_raw = main_q["eqs"]
    manual_entries_raw = manual_q["refs"]
    manual_mainrefs_raw = manual_q["mainrefs"]
    manual_bib_raw = manual_q["bib"]
    manual_block_eqs_raw = manual_q["eqs"]

    _, main_parts = audit_mod.include_graph(b_root, "main", representation="tex")
    _, manual_parts = audit_mod.include_graph(b_root, "manual", representation="tex")
    base_main_eq_nums, base_main_numbered = extract_tex_equation_numbers(main_parts)
    manifest_data = json.loads((root / "typst/manifest.json").read_text(encoding="utf-8"))
    ext_main_tex_to_typ = {
        e["tex_source"]: e["typst_target"]
        for e in manifest_data["active_source_map"]
        if e["typst_target"] in (POST_BASELINE_MAIN_EXTENSION_UNITS | POST_BASELINE_COMPACTED_MAIN_UNITS)
    }
    ext_main_parts: list[tuple[str, str]] = []
    for rel, txt in main_parts:
        if rel in ext_main_tex_to_typ:
            if check_generated_latex and (root / "latex/GENERATION_MANIFEST.json").is_file():
                gen_p = root / "latex" / rel
                require(
                    gen_p.is_file(),
                    f"Missing generated LaTeX counterpart for post-baseline Main extension unit: latex/{rel}",
                )
                ext_main_parts.append((rel, gen_p.read_text(encoding="utf-8")))
            else:
                typ_p = root / ext_main_tex_to_typ[rel]
                require(typ_p.is_file(), f"Missing canonical Typst Main extension unit: {typ_p}")
                ext_main_parts.append((rel, _typst_unit_to_eq_stub_tex(typ_p.read_text(encoding="utf-8"))))
        else:
            ext_main_parts.append((rel, txt))
    tex_main_eq_nums, exp_main_numbered = extract_tex_equation_numbers(ext_main_parts)
    require(
        exp_main_numbered == base_main_numbered + len(POST_BASELINE_MAIN_EQUATION_LABELS),
        f"Main post-baseline numbered equation delta mismatch: "
        f"base={base_main_numbered}, extended={exp_main_numbered}, expected_delta={len(POST_BASELINE_MAIN_EQUATION_LABELS)}",
    )
    require(
        set(tex_main_eq_nums) == set(base_main_eq_nums) | POST_BASELINE_MAIN_EQUATION_LABELS,
        f"Main post-baseline equation label delta mismatch: "
        f"missing={sorted((set(base_main_eq_nums) | POST_BASELINE_MAIN_EQUATION_LABELS) - set(tex_main_eq_nums))}, "
        f"extra={sorted(set(tex_main_eq_nums) - (set(base_main_eq_nums) | POST_BASELINE_MAIN_EQUATION_LABELS))}",
    )
    tex_manual_eq_nums, exp_manual_numbered = extract_tex_equation_numbers(manual_parts)

    tex_main_labels = set(audit_mod.label_map(b_root, "main", representation="tex"))
    tex_manual_labels = set(audit_mod.label_map(b_root, "manual", representation="tex"))

    pins = _NATIVE_PINS.get(native_edition(root))
    # A stray numbered block also shifts later identities. Diagnose the causal fault first.
    checked_blocks = {}
    for surf, block_eqs, exp_cnt in (
        ("main", main_block_eqs_raw, exp_main_numbered),
        ("manual", manual_block_eqs_raw, exp_manual_numbered),
    ):
        numbered_blocks = [e for e in block_eqs if e.get("numbering") is not None]
        unlabeled_numbered = [e for e in numbered_blocks if not e.get("label")]
        require(
            len(unlabeled_numbered) == 0,
            f"{surf} contains {len(unlabeled_numbered)} unintended unlabeled numbered block equation(s) "
            f"(numbered={len(numbered_blocks)}, expected={exp_cnt})",
        )
        require(
            len(numbered_blocks) == exp_cnt,
            f"{surf} numbered block equation count mismatch: typst={len(numbered_blocks)} vs latex={exp_cnt}",
        )
        checked_blocks[surf] = numbered_blocks

    _check_raw_labels(main_entries_raw, pins.identities if pins else RETAINED_IDENTITIES, "Main")
    _check_raw_labels(manual_entries_raw, MANUAL_IDENTITIES, "Manual")
    typ_main_map = {item["value"]["id"]: item["value"] for item in main_entries_raw}
    typ_manual_map = {item["value"]["id"]: item["value"] for item in manual_entries_raw}
    expected_main_labels = tex_main_labels | POST_BASELINE_MAIN_LABELS
    if pins:
        require(expected_main_labels.isdisjoint(pins.headings), "Native anchor collision")
        expected_main_labels = expected_main_labels | set(pins.headings)
    expected_manual_labels = tex_manual_labels | POST_BASELINE_MANUAL_LABELS
    require(set(typ_main_map) == expected_main_labels,
            f"Main label set mismatch: missing={sorted(expected_main_labels - set(typ_main_map))}, extra={sorted(set(typ_main_map) - expected_main_labels)}")
    require(set(typ_manual_map) == expected_manual_labels,
            f"Manual label set mismatch: missing={sorted(expected_manual_labels - set(typ_manual_map))}, extra={sorted(set(typ_manual_map) - expected_manual_labels)}")

    eq_numbering_report: dict[str, dict[str, int]] = {}
    for surf, block_eqs, exp_cnt, tex_eq_nums, typ_map in (
        ("main", main_block_eqs_raw, exp_main_numbered, tex_main_eq_nums, typ_main_map),
        ("manual", manual_block_eqs_raw, exp_manual_numbered, tex_manual_eq_nums, typ_manual_map),
    ):
        numbered_blocks = checked_blocks[surf]
        for lbl, exp_num in sorted(tex_eq_nums.items()):
            got = typ_map.get(lbl, {}).get("number")
            require(
                got == exp_num,
                f"{surf} equation numbering mismatch for {lbl}: typst={got!r} vs latex={exp_num!r}",
            )
        eq_numbering_report[surf] = {
            "block_equations_total": len(block_eqs),
            "numbered_block_equations": len(numbered_blocks),
            "unlabeled_numbered_equations": 0,
            "labeled_equation_numbers_exact": len(tex_eq_nums),
        }

    main_reg = json.loads((root / "typst/lib/main_registry.json").read_text(encoding="utf-8"))
    require(main_reg["main_sources_sha256"] == main_digest, "Committed Main registry digest mismatch")
    require(sha256_file(root / "typst/lib/main_registry.json") == manifest_data["main_registry_sha256"],
            "Main registry file digest mismatch")
    require(main_reg["entry_count"] == len(main_reg["entries"]) == (pins.main_labels if pins else 479)
            and "app:cc-compact-shorthand" in main_reg["entries"], "Main registry anchor set changed")
    ledger = json.loads((root / "typst/representation_change_ledger.json").read_text(encoding="utf-8"))
    owners = ledger["manual_i_anchor_owners"]
    require(len(owners) == 10, "Manual I relocation count changed")
    manual_ids = [entry["value"]["id"] for entry in manual_entries_raw]
    active_manual = {item["typst_target"] for item in manifest_data["active_source_map"]
                     if item["typst_target"].startswith("typst/manual/")}
    for key, owner in owners.items():
        require(owner in active_manual and key not in main_reg["entries"] and manual_ids.count(key) == 1,
                f"Expected one active Manual I owner and no Main owner for {key}")
        source = (root / owner).read_text(encoding="utf-8")
        require(_strip_typst_comments_nested(source).count(f"<{key}>") == 1,
                f"Manual I anchor {key} missing or duplicated in {owner}")
    for item in manual_mainrefs_raw:
        v = item["value"]
        require(v["registry_digest"] == main_digest, f"Stale registry digest in {v['ref_id']}")
        raw_id = v["raw_id"]
        require(raw_id in main_reg["entries"], f"Manual Main-ref target absent from Main registry: {raw_id}")
        entry = main_reg["entries"][raw_id]
        require(v["resolved_kind"] == entry["kind"], f"Kind mismatch on {v['ref_id']}")
        require(v["resolved_number"] == entry["number"], f"Number mismatch on {v['ref_id']}")
        require(v["target_page"] == entry["page"], f"Page mismatch on {v['ref_id']}")

    require(len(main_bib_raw) == 10, f"Expected 10 Main bibliography entries, got {len(main_bib_raw)}")
    require(len(manual_bib_raw) == 43, f"Expected 43 Manual bibliography entries, got {len(manual_bib_raw)}")

    # C2: Verify delivered canonical peer PDF pair (main.pdf + manual.pdf) & 172/172 target landings
    delivery = verify_delivered_peer_links(outdir, build_report, main_reg, manual_mainrefs_raw)
    if pins:
        require(sha256_file(root / "typst/lib/main_registry.json") == pins.files["typst/lib/main_registry.json"],
                "Pinned registry bytes mismatch")
        delivery["ordered"] = _task08_controls(root, outdir, build_report, main_reg,
                                               main_entries_raw, manual_mainrefs_raw, pins.identities)

    typ_main_pdf = outdir / "main.pdf"
    typ_manual_pdf = outdir / "manual.pdf"
    typ_main_raw = _pdftotext(typ_main_pdf, raw=False)
    typ_manual_raw = _pdftotext(typ_manual_pdf, raw=False)
    typ_main_stream = _pdftotext(typ_main_pdf, raw=True)
    if pins:
        _guard_main_name(typ_main_stream)
        regions = _score_regions(typ_main_stream, main_reg["entries"])
        delivery["local_winding_glyphs"] = _guard_scores(regions)
    typ_manual_stream = _pdftotext(typ_manual_pdf, raw=True)
    if pins in _MANUAL10_PINS:
        worked = [m["value"] for m in manual_q["worked"]
                  if isinstance(m.get("value"), dict) and "task10" in m["value"]]
        delivery["manual_derivations"] = _manual10_rendered(typ_manual_stream, worked)

    if pins in (_TASK13, _TASK14, _TASK15):
        values = [m["value"] for m in manual_q["worked"]
                  if isinstance(m.get("value"), dict) and "task13" in m["value"]]
        delivery["task13"] = _task13_rendered(typ_main_stream, typ_manual_stream, values)

    # C1.1 & C1.2: Rendered hygiene, literal CLI commands, and restored semicolons
    for name, txt in (("main.pdf", typ_main_raw), ("manual.pdf", typ_manual_raw)):
        require(len(txt.strip()) > 20000, f"Rendered PDF text unexpectedly short in {name}")
        for forbidden in ("columns: (", "table.header(", "aod-definition", "aod-provenance", "aod-flowchart", "??"):
            require(forbidden not in txt, f"Leaked raw syntax or unresolved marker {forbidden!r} in {name}")

    cli_checked = 0
    for surf, raw_txt, stream_txt in (
        ("main", typ_main_raw, typ_main_stream),
        ("manual", typ_manual_raw, typ_manual_stream),
    ):
        flat_raw = re.sub(r"\s+", " ", raw_txt.replace("/\n", "/"))
        flat_stream = re.sub(r"\s+", " ", stream_txt.replace("/\n", "/").replace("-\n", "-"))
        for cmd in sorted(set(gate_b_info["_cli_commands"][surf])):
            require(
                cmd in flat_raw or cmd in flat_stream,
                f"Literal CLI command corrupted or missing in rendered {surf}.pdf: {cmd!r}",
            )
            cli_checked += 1
    require("–check-data" not in typ_manual_raw, "En-dash corruption '–check-data' detected in manual.pdf")
    require("§2; model values follow their admitted support." in re.sub(r"\s+", " ", typ_main_stream),
            "Missing literal semicolon in opening Main paragraph (§2; model values...)")
    require("(32); the unit hinge is an extra hypothesis" in re.sub(r"\s+", " ", typ_main_stream),
            "Missing literal semicolon in Appendix H.5 ((32); the unit hinge...)")

    vocab = _source_prose_vocab(gate_b_info)
    typ_norm_by_surf = {
        "main": " " + _norm_rendered_text_tokens(typ_main_stream, is_typst=True) + " ",
        "manual": " " + _norm_rendered_text_tokens(typ_manual_stream, is_typst=True) + " ",
    }

    # C3: rendered text paint (hidden / recoloured / microscopic text is rejected).
    paint = {
        "main": _scan_pdf_text_paint(typ_main_pdf),
        "manual": _scan_pdf_text_paint(typ_manual_pdf),
    }

    # C3b: shared pure-vector PDF verification (0 /Image XObjects and 0 inline BI/ID/EI images).
    vf_manifest = json.loads((root / "typst/manifest.json").read_text(encoding="utf-8"))
    pure_vector_surfs = _pure_vector_surfaces(root, vf_manifest)
    typ_rasters = {
        "main": _require_zero_pdf_rasters(typ_main_pdf, "main.pdf")
        if "main" in pure_vector_surfs else _inspect_pdf_rasters(typ_main_pdf),
        "manual": _require_zero_pdf_rasters(typ_manual_pdf, "manual.pdf")
        if "manual" in pure_vector_surfs else _inspect_pdf_rasters(typ_manual_pdf),
    }
    fig9_ast_report = (
        _verify_figure9_math_attachment(typst_bin, root)
        if (root / "typst/lib/figures/main/cycle_disturbance_shedding.typ").is_file()
        else None
    )

    post_baseline_tex_rels = gate_b_info.get("_post_baseline_tex_rels", frozenset())
    oov_vocab = vocab | gate_b_info.get("_active_source_vocab", set())

    def check_clauses_for(
        surf: str, cand_norm: str, cand_label: str, b_norm: str | None, *, cap_repeated_headers: bool = False
    ) -> dict:
        """Every source prose clause is verified against the baseline PDF (count parity) or,
        for declared post-baseline units, against the candidate rendering; others are reported."""
        return _check_rendered_prose_clauses(
            gate_b_info["_prose_clauses"][surf],
            cand_norm,
            cand_label,
            b_norm,
            cap_repeated_headers=cap_repeated_headers,
            post_baseline_tex_rels=post_baseline_tex_rels,
        )

    typ_stream_by_surf = {"main": typ_main_stream, "manual": typ_manual_stream}
    typ_flat_by_surf = {
        "main": re.sub(r"\s+", " ", typ_main_raw.replace("\xa0", " ")),
        "manual": re.sub(r"\s+", " ", typ_manual_raw.replace("\xa0", " ")),
    }
    typ_float_nums: dict[str, dict[str, list[int]]] = {
        surf: {
            prefix: sorted({int(x) for x in re.findall(rf"\b{prefix}\s+(\d+)\s*:", typ_flat_by_surf[surf])})
            for prefix in ("Table", "Figure")
        }
        for surf in ("main", "manual")
    }
    entries_map_by_surf = {"main": typ_main_map, "manual": typ_manual_map}

    baseline_pdf_report: dict[str, object] = {"performed": False}
    base_norm_by_surf: dict[str, str] | None = None
    base_raw_by_surf: dict[str, str] = {}
    base_stream_by_surf: dict[str, str] = {}
    if baseline_main_pdf is not None and baseline_manual_pdf is not None:
        require(baseline_main_pdf.is_file(), f"Baseline Main PDF not found: {baseline_main_pdf}")
        require(baseline_manual_pdf.is_file(), f"Baseline Manual PDF not found: {baseline_manual_pdf}")
        require(
            not os.path.samefile(baseline_main_pdf, typ_main_pdf),
            "Baseline Main PDF and candidate Typst main.pdf point to the same file",
        )
        require(
            not os.path.samefile(baseline_manual_pdf, typ_manual_pdf),
            "Baseline Manual PDF and candidate Typst manual.pdf point to the same file",
        )
        base_main_raw = _pdftotext(baseline_main_pdf, raw=False)
        base_manual_raw = _pdftotext(baseline_manual_pdf, raw=False)
        base_main_stream = _pdftotext(baseline_main_pdf, raw=True)
        base_manual_stream = _pdftotext(baseline_manual_pdf, raw=True)
        base_raw_by_surf = {"main": base_main_raw, "manual": base_manual_raw}
        base_stream_by_surf = {"main": base_main_stream, "manual": base_manual_stream}

        base_norm_by_surf = {
            "main": " " + _norm_rendered_text_tokens(base_main_stream, is_typst=False, vocab=vocab) + " ",
            "manual": " " + _norm_rendered_text_tokens(base_manual_stream, is_typst=False, vocab=vocab) + " ",
        }
        base_anchor_numbers = {
            s: _extract_tex_baseline_anchor_numbers(b_root, s, audit_mod=audit_mod)
            for s in ("main", "manual")
        }

        per_doc: dict[str, dict] = {}
        for surf, b_pdf, t_pdf, b_raw, t_raw, b_stream, t_stream, entries_map in (
            ("main", baseline_main_pdf, typ_main_pdf, base_main_raw, typ_main_raw, base_main_stream, typ_main_stream, typ_main_map),
            ("manual", baseline_manual_pdf, typ_manual_pdf, base_manual_raw, typ_manual_raw, base_manual_stream, typ_manual_stream, typ_manual_map),
        ):
            # (a) Post-baseline-aware Table & Figure number sets & resolved anchor presence vs 98ddfa0 PDF
            b_flat = re.sub(r"\s+", " ", b_raw.replace("\xa0", " "))
            t_flat = typ_flat_by_surf[surf]
            for prefix in ("Table", "Figure"):
                b_nums = sorted({int(x) for x in re.findall(rf"\b{prefix}\s+(\d+)\s*:", b_flat)})
                t_nums = typ_float_nums[surf][prefix]
                b_uncap, c_uncap = (
                    POST_BASELINE_UNCAPTIONED_TABLE_SLOTS[surf] if prefix == "Table" else ((), ())
                )
                _verify_baseline_float_number_sets(
                    surf,
                    prefix,
                    b_nums,
                    t_nums,
                    cand_label=f"{surf}.pdf",
                    base_uncaptioned_slots=b_uncap,
                    cand_uncaptioned_slots=c_uncap,
                )
            anchor_report = _verify_resolved_anchor_presence(
                surf,
                entries_map,
                t_flat,
                cand_label=f"{surf}.pdf",
                base_flat=b_flat,
                base_anchor_numbers=base_anchor_numbers[surf],
            )

            # (b) Complete case-sensitive rendered bibliography entry-by-entry comparison!
            b_bib = _extract_rendered_bib_entries(b_stream)
            t_bib = _extract_rendered_bib_entries(t_stream)
            require(
                set(b_bib) == set(t_bib),
                f"{surf} rendered bibliography key-index mismatch: base={len(b_bib)} vs typst={len(t_bib)}",
            )
            for idx in sorted(b_bib):
                b_can = _canon_bib_for_pdf_wrap(b_bib[idx])
                t_can = _canon_bib_for_pdf_wrap(t_bib[idx])
                require(
                    b_can == t_can,
                    f"{surf} rendered bibliography [{idx}] text mismatch vs historical LaTeX:\n"
                    f"  BASE: {b_bib[idx]}\n  TYP : {t_bib[idx]}",
                )

            # (c) Source clause -> rendered prose, in order-free count parity against the historical
            #     XeLaTeX PDF (vocabulary-bound de-hyphenation), with post-baseline unit verification.
            clause_report = check_clauses_for(
                surf, typ_norm_by_surf[surf], f"{surf}.pdf", base_norm_by_surf[surf], cap_repeated_headers=True
            )

            # (c2) Bidirectional: every 4-gram of source-vocabulary words in the rendered Typst
            #      body must occur in the historical baseline body or in active content sources, so
            #      evaluation-time insertions (show/figure/caption rules) are rejected.
            #      For S1b native vector figures (which replaced textless historical rasters),
            #      each pinned standalone exported vector figure PDF token sequence must occur
            #      verbatim-contiguously in the rendered Typst body and is stripped cleanly
            #      with a non-word boundary before 4-gram and OOV checks.
            src_words = [w for _, c in gate_b_info["_prose_clauses"][surf] for w in c.split()]
            src_grams = set(_run_ngrams(_vocab_runs(src_words, vocab)))
            for p_stream in gate_b_info.get("_post_baseline_token_streams", {}).get(surf, []):
                src_grams.update(_run_ngrams(_vocab_runs(p_stream, vocab)))
            toc_words = gate_b_info.get("_toc_heading_words", {}).get(surf, [])
            if toc_words:
                src_grams.update(_run_ngrams(_vocab_runs(toc_words, vocab)))
                src_grams.update(_run_ngrams(_vocab_runs([w for w in toc_words if w != "|"], vocab)))

            b_body_s, t_body_s = _rendered_body(b_stream), _rendered_body(t_stream)
            b_tokens = _norm_rendered_text_tokens(b_body_s, is_typst=False, vocab=vocab).split()
            t_tokens = _norm_rendered_text_tokens(t_body_s, is_typst=True).split()

            fig_gen_dir = root / ("latex/figures/generated" if surf == "main" else "latex/manual/figures/generated")
            fig_manifest_path = fig_gen_dir / "FIGURE_MANIFEST.json"
            expected_vf_prefix = f"typst/lib/figures/{surf}/"
            expected_vf_count = sum(
                1 for k in vf_manifest.get("vector_figure_components", {}) if k.startswith(expected_vf_prefix)
            )
            fig_streams: list[str] = []
            t_tokens_non_fig = list(t_tokens)
            vector_figures_verbatim_matched = 0
            if expected_vf_count > 0:
                require(
                    fig_manifest_path.is_file(),
                    f"Missing required {fig_manifest_path.relative_to(root)} for {expected_vf_count} declared {surf} vector figure(s)",
                )
            if fig_manifest_path.is_file():
                fm_data = json.loads(fig_manifest_path.read_text(encoding="utf-8"))
                for f_entry in fm_data.get("figures", []):
                    if f_entry.get("component_kind") != "vector_figure":
                        continue
                    f_pdf = fig_gen_dir / f_entry["output_filename"]
                    require(
                        f_pdf.is_file() and sha256_file(f_pdf) == f_entry["output_sha256"],
                        f"Pinned exported vector figure PDF missing or modified: {f_pdf}",
                    )
                    _require_zero_pdf_raster_xobjects(f_pdf, str(f_pdf.relative_to(root)))
                    f_stream = _pdftotext(f_pdf, raw=True)
                    fig_streams.append(f_stream)
                    f_toks = _norm_rendered_text_tokens(f_stream, is_typst=True).split()
                    require(bool(f_toks), f"Exported vector figure {f_entry['slug']} yielded empty normalized text")
                    flen = len(f_toks)
                    matched_idx = None
                    for idx in range(len(t_tokens_non_fig) - flen + 1):
                        if t_tokens_non_fig[idx:idx + flen] == f_toks:
                            matched_idx = idx
                            break
                    require(
                        matched_idx is not None,
                        f"Pinned exported vector figure {f_entry['slug']} text missing from rendered {surf}.pdf",
                    )
                    t_tokens_non_fig = (
                        t_tokens_non_fig[:matched_idx] + ["|"] + t_tokens_non_fig[matched_idx + flen:]
                    )
                    vector_figures_verbatim_matched += 1
            require(
                vector_figures_verbatim_matched == expected_vf_count,
                f"Vector figure verbatim match count mismatch in {surf}.pdf: "
                f"matched={vector_figures_verbatim_matched} vs declared={expected_vf_count}",
            )

            base_grams = set(_run_ngrams(_vocab_runs(b_tokens, vocab)))
            t_grams = _run_ngrams(_vocab_runs(t_tokens_non_fig, vocab))
            layout_allow = RENDERED_LAYOUT_NGRAM_ALLOWLIST[surf]
            novel = [g for g in t_grams if g not in base_grams and g not in src_grams and g not in layout_allow]
            # Words outside the active content vocabulary (>= 4 letters) must not exceed their baseline count.
            b_alpha = Counter(x for x in b_tokens if x.isalpha())
            for k in (2, 3):
                for i in range(len(b_tokens) - k + 1):
                    win = b_tokens[i:i + k]
                    if all(x.isalpha() for x in win):
                        b_alpha["".join(win)] += 1
            t_alpha = Counter(x for x in t_tokens_non_fig if x.isalpha())
            t_math = _typst_math_word_counts(t_body_s)
            for fs in fig_streams:
                fm_words = _typst_math_word_counts(fs)
                for mw, mc in fm_words.items():
                    t_math[mw] = max(0, t_math.get(mw, 0) - mc)
            oov_allow = RENDERED_OOV_EXCESS_ALLOWLIST[surf]
            cand = {
                w: t_alpha[w] - t_math.get(w, 0)
                for w in t_alpha
                if len(w) >= OOV_WORD_MIN_LEN and w not in oov_vocab
            }
            cand = {w: n for w, n in cand.items() if n - b_alpha[w] > oov_allow.get(w, 0)}
            if cand:
                b_oov_tokens = [x for x in b_tokens if x.isalpha() and x not in oov_vocab]
                for w in cand:
                    b_alpha[w] += sum(x.count(w) for x in b_oov_tokens if x != w)
            oov_excess = sorted(
                f"{w}(+{n - b_alpha[w]})"
                for w, n in cand.items()
                if n - b_alpha[w] > oov_allow.get(w, 0)
            )
            require(
                not novel and not oov_excess,
                f"Rendered insertion in {surf}.pdf: out-of-source words exceeding the baseline "
                f"{oov_excess[:8]}; {len(novel)} word 4-gram(s) absent from the historical baseline and "
                f"the source, e.g. {sorted(set(novel))[:6]}",
            )
            layout_hits = sorted({g for g in t_grams if g in layout_allow and g not in base_grams and g not in src_grams})

            # (c3) Exact rendered relation/operator glyph parity against pinned candidate counts & baseline floors.
            glyphs = _verify_rendered_glyph_parity(surf, b_body_s, t_body_s)

            # (d) Rendered body decimal check (References already verified char-for-char in step (b))
            m_bref = re.search(r"(?:^|\n|\x0c)References\s*\n", b_raw)
            m_tref = re.search(r"(?:^|\n|\x0c)References\s*\n", t_raw)
            b_body = b_raw[:m_bref.start()] if m_bref else b_raw
            t_body = t_raw[:m_tref.start()] if m_tref else t_raw
            b_decs = sorted(re.findall(r"(?<![A-Za-z0-9_.])\d+\.\d+(?![A-Za-z0-9_.])", b_body))
            t_decs = sorted(re.findall(r"(?<![A-Za-z0-9_.])\d+\.\d+(?![A-Za-z0-9_.])", t_body))
            sec_slack = POST_BASELINE_COMPACTED_SECTION_REF_SLACK[surf]
            missing_decs = [d for d in sorted(set(b_decs)) if b_decs.count(d) - t_decs.count(d) > sec_slack.get(d, 0)]
            require(not missing_decs, f"{surf} rendered decimals missing vs baseline PDF: {missing_decs[:15]}")

            # (d2) Clickable external /URI destination set parity vs historical baseline PDF
            b_uris = _inspect_pdf_links(b_pdf, expected_peer_pdf=None)["unique_external_uris"]
            t_uris = _inspect_pdf_links(
                t_pdf, expected_peer_pdf="main.pdf" if surf == "manual" else None
            )["unique_external_uris"]
            require(
                b_uris == t_uris,
                f"{surf} clickable external /URI destination mismatch vs baseline PDF: "
                f"missing={sorted(set(b_uris) - set(t_uris))}, extra={sorted(set(t_uris) - set(b_uris))}",
            )

            # (d3) Post-baseline-aware inline citation bracket sequence parity vs historical baseline PDF
            t_cites = _verify_rendered_citation_sequence(surf, b_body_s, t_body_s, cand_label=f"{surf}.pdf")

            per_doc[surf] = {
                "rendered_tables_matched": len(re.findall(r"\bTable\s+\d+\s*:", t_flat)),
                "rendered_figures_matched": len(re.findall(r"\bFigure\s+\d+\s*:", t_flat)),
                "resolved_anchors_verified": anchor_report,
                "rendered_bib_entries_exact": len(t_bib),
                "rendered_inline_citations_exact": len(t_cites),
                "rendered_external_uris_exact": len(t_uris),
                "rendered_prose_clauses": clause_report,
                "rendered_insertion_ngrams_checked": len(t_grams),
                "rendered_insertion_novel_ngrams": 0,
                "rendered_oov_words_checked": sum(1 for w in t_alpha if len(w) >= OOV_WORD_MIN_LEN and w not in oov_vocab),
                "rendered_oov_excess_beyond_allowlist": 0,
                "rendered_layout_allowlisted_ngrams": layout_hits,
                "rendered_glyph_parity": glyphs,
                "rendered_decimals_matched": len(b_decs),
                "vector_figures_verbatim_matched": vector_figures_verbatim_matched,
            }

        # (e) Verify all 188 Manual->Main displays in candidate Manual PDF & pre-baseline displays in 98ddfa0 Manual PDF
        base_manual_flat = re.sub(r"\s+", " ", base_manual_raw.replace("\xa0", " "))
        mainref_display_report = _verify_manual_mainref_displays(
            manual_mainrefs_raw,
            typ_flat_by_surf["manual"],
            base_manual_flat=base_manual_flat,
            base_main_anchors=base_anchor_numbers["main"],
        )

        baseline_pdf_report = {
            "performed": True,
            "baseline_main_pdf_sha256": sha256_file(baseline_main_pdf),
            "baseline_manual_pdf_sha256": sha256_file(baseline_manual_pdf),
            "results": {
                **per_doc,
                "manual_mainref_displays_matched_in_baseline_pdf": mainref_display_report["baseline_displays_matched"],
                "manual_mainref_displays_matched_in_candidate_pdf": mainref_display_report["candidate_displays_matched"],
            },
        }
    else:
        baseline_pdf_report = {
            "performed": False,
            "rendered_prose_clauses_typst_only": {
                s: check_clauses_for(s, typ_norm_by_surf[s], f"{s}.pdf", None)
                for s in ("main", "manual")
            },
        }

    # Verify generated LaTeX compatibility PDFs (local destinations, sibling /GoToR /D landings,
    # complete outlines, rendered spacing/unit boundaries, and baseline + peer Typst parity).
    generated_latex_pdf_report: dict[str, object] = {"performed": False}
    require(
        (generated_latex_main_pdf is None) == (generated_latex_manual_pdf is None),
        "Both --generated-latex-main-pdf and --generated-latex-manual-pdf must be supplied together",
    )
    if generated_latex_main_pdf is not None and generated_latex_manual_pdf is not None:
        require(generated_latex_main_pdf.is_file(), f"Generated LaTeX Main PDF not found: {generated_latex_main_pdf}")
        require(generated_latex_manual_pdf.is_file(), f"Generated LaTeX Manual PDF not found: {generated_latex_manual_pdf}")
        require(
            not os.path.samefile(generated_latex_main_pdf, typ_main_pdf),
            "Generated LaTeX Main PDF and native Typst main.pdf point to the same file",
        )
        require(
            not os.path.samefile(generated_latex_manual_pdf, typ_manual_pdf),
            "Generated LaTeX Manual PDF and native Typst manual.pdf point to the same file",
        )
        if baseline_main_pdf is not None:
            require(
                not os.path.samefile(generated_latex_main_pdf, baseline_main_pdf),
                "Generated LaTeX Main PDF and historical baseline Main PDF point to the same file",
            )
        if baseline_manual_pdf is not None:
            require(
                not os.path.samefile(generated_latex_manual_pdf, baseline_manual_pdf),
                "Generated LaTeX Manual PDF and historical baseline Manual PDF point to the same file",
            )

        gen_main_links = _inspect_pdf_links(generated_latex_main_pdf, expected_peer_pdf=None)
        gen_manual_links = _inspect_pdf_links(generated_latex_manual_pdf, expected_peer_pdf="main.pdf")
        require(
            not gen_main_links["broken_local_destinations"],
            f"Generated LaTeX main.pdf has broken local link destination(s): "
            f"{gen_main_links['broken_local_destinations'][:10]}",
        )
        require(
            not gen_manual_links["broken_local_destinations"],
            f"Generated LaTeX manual.pdf has broken local link destination(s): "
            f"{gen_manual_links['broken_local_destinations'][:10]}",
        )
        gen_peer_total = len(gen_manual_links["peer_pdf_links"]) + len(gen_manual_links["gotor_peer_links"])
        require(
            len(gen_manual_links["stale_main_pdf_links"]) == 0,
            f"Generated LaTeX manual.pdf has wrong/stale peer links: {gen_manual_links['stale_main_pdf_links'][:5]}",
        )
        require(
            gen_peer_total >= len(manual_mainrefs_raw),
            f"Generated LaTeX manual.pdf expected >= {len(manual_mainrefs_raw)} peer links to sibling main.pdf, got {gen_peer_total}",
        )

        # Extract per-page text of generated main.pdf for sibling /GoToR /D landing checks
        gen_main_raw = _pdftotext(generated_latex_main_pdf, raw=False)
        gen_main_pages_txt = gen_main_raw.split("\x0c")
        if gen_main_pages_txt and gen_main_pages_txt[-1] == "":
            gen_main_pages_txt = gen_main_pages_txt[:-1]
        base_main_links = None
        base_manual_links = None
        base_main_pages_txt = None
        if baseline_main_pdf is not None and baseline_manual_pdf is not None:
            base_main_links = _inspect_pdf_links(baseline_main_pdf, expected_peer_pdf=None)
            base_manual_links = _inspect_pdf_links(baseline_manual_pdf, expected_peer_pdf="main.pdf")
            base_main_pages_txt = base_raw_by_surf["main"].split("\x0c")
            if base_main_pages_txt and base_main_pages_txt[-1] == "":
                base_main_pages_txt = base_main_pages_txt[:-1]

        gen_aux = generated_latex_main_pdf.with_suffix(".aux")
        gen_ams_bindings = _parse_aux_ams_bindings(gen_aux) if gen_aux.is_file() else None
        base_ams_bindings = None
        if baseline_main_pdf is not None:
            base_aux = baseline_main_pdf.with_suffix(".aux")
            if base_aux.is_file():
                base_ams_bindings = _parse_aux_ams_bindings(base_aux)

        peer_dest_report = _verify_gotor_peer_destinations(
            gen_manual_links,
            gen_main_links,
            gen_main_pages_txt,
            baseline_manual_links=base_manual_links,
            baseline_main_links=base_main_links,
            baseline_main_pages_txt=base_main_pages_txt,
            expected_added_non_ams=POST_BASELINE_GOTOR_ADDED_NON_AMS,
            expected_added_ams_tags=POST_BASELINE_GOTOR_ADDED_AMS_TAGS,
            expected_mainrefs=manual_mainrefs_raw,
            ams_dest_bindings=gen_ams_bindings,
            baseline_ams_dest_bindings=base_ams_bindings,
        )

        gen_per_doc: dict[str, dict] = {}
        for surf, g_pdf, b_pdf, t_pdf in (
            ("main", generated_latex_main_pdf, baseline_main_pdf, typ_main_pdf),
            ("manual", generated_latex_manual_pdf, baseline_manual_pdf, typ_manual_pdf),
        ):
            g_raw = gen_main_raw if surf == "main" else _pdftotext(g_pdf, raw=False)
            g_stream = _pdftotext(g_pdf, raw=True)
            require(len(g_raw.strip()) > 20000, f"Generated LaTeX {surf}.pdf text unexpectedly short")
            for forbidden in ("columns: (", "table.header(", "aod-definition", "aod-provenance", "aod-flowchart", "??"):
                require(forbidden not in g_raw, f"Leaked marker {forbidden!r} in generated LaTeX {surf}.pdf")
            g_flat_cli = re.sub(r"\s+", " ", g_raw.replace("/\n", "/").replace("_\n", "_"))
            g_stream_cli = re.sub(r"\s+", " ", g_stream.replace("/\n", "/").replace("_\n", "_").replace("-\n", "-"))
            for cmd in sorted(set(gate_b_info["_cli_commands"][surf])):
                require(
                    cmd in g_flat_cli or cmd in g_stream_cli,
                    f"CLI command missing in generated LaTeX {surf}.pdf: {cmd!r}",
                )

            outline_boundary_report = _verify_pdf_outlines_and_boundaries(
                surf, g_pdf, g_raw, baseline_pdf=b_pdf, typst_pdf=t_pdf
            )
            g_rasters = (
                _require_zero_pdf_rasters(g_pdf, f"latex/{surf}.pdf")
                if surf in pure_vector_surfs else _inspect_pdf_rasters(g_pdf)
            )

            g_norm = " " + _norm_rendered_text_tokens(g_stream, is_typst=False, vocab=vocab) + " "
            g_flat = re.sub(r"\s+", " ", g_raw.replace("\xa0", " "))
            g_links = gen_main_links if surf == "main" else gen_manual_links
            g_anchor_report = _verify_resolved_anchor_presence(
                surf, entries_map_by_surf[surf], g_flat, cand_label=f"latex/{surf}.pdf"
            )
            if surf == "manual":
                _verify_manual_mainref_displays(
                    manual_mainrefs_raw, typ_flat_by_surf["manual"], gen_manual_flat=g_flat
                )
            entry: dict[str, object] = {
                "pages": g_links["pages"],
                "pdf_sha256": sha256_file(g_pdf),
                "pdf_bytes": g_pdf.stat().st_size,
                "raster_image_xobjects": g_rasters["raster_image_xobjects"],
                "inline_raster_images": g_rasters["inline_raster_images"],
                "total_raster_images": g_rasters["total_raster_images"],
                "local_links_checked": g_links["internal_links"],
                "broken_local_destinations": 0,
                "named_destinations_count": len(g_links["named_destinations"]),
                "resolved_anchors_verified": g_anchor_report,
                "outlines_and_boundaries": outline_boundary_report,
            }
            if b_pdf is not None and base_norm_by_surf is not None:
                b_raw = base_raw_by_surf[surf]
                b_stream = base_stream_by_surf[surf]
                b_flat = re.sub(r"\s+", " ", b_raw.replace("\xa0", " "))
                for prefix in ("Table", "Figure"):
                    b_nums = sorted({int(x) for x in re.findall(rf"\b{prefix}\s+(\d+)\s*:", b_flat)})
                    g_nums = sorted({int(x) for x in re.findall(rf"\b{prefix}\s+(\d+)\s*:", g_flat)})
                    b_uncap, c_uncap = (
                        POST_BASELINE_UNCAPTIONED_TABLE_SLOTS[surf] if prefix == "Table" else ((), ())
                    )
                    _verify_baseline_float_number_sets(
                        surf,
                        prefix,
                        b_nums,
                        g_nums,
                        cand_label=f"latex/{surf}.pdf",
                        peer_cand_nums=typ_float_nums[surf][prefix],
                        base_uncaptioned_slots=b_uncap,
                        cand_uncaptioned_slots=c_uncap,
                    )
                b_bib = _extract_rendered_bib_entries(b_stream)
                g_bib = _extract_rendered_bib_entries(g_stream)
                require(
                    set(b_bib) == set(g_bib),
                    f"Generated LaTeX {surf} bibliography count mismatch: base={len(b_bib)} vs gen={len(g_bib)}",
                )
                for idx in sorted(b_bib):
                    require(
                        _canon_bib_for_pdf_wrap(b_bib[idx]) == _canon_bib_for_pdf_wrap(g_bib[idx]),
                        f"Generated LaTeX {surf} bibliography [{idx}] mismatch vs baseline:\n"
                        f"  BASE: {b_bib[idx]}\n  GEN : {g_bib[idx]}",
                    )
                b_uris = (base_main_links if surf == "main" else base_manual_links)["unique_external_uris"]
                g_uris = g_links["unique_external_uris"]
                require(
                    b_uris == g_uris,
                    f"Generated LaTeX {surf} external /URI mismatch vs baseline: "
                    f"missing={sorted(set(b_uris) - set(g_uris))}, extra={sorted(set(g_uris) - set(b_uris))}",
                )
                g_glyphs = _verify_rendered_glyph_parity(
                    surf,
                    _rendered_body(b_stream),
                    _rendered_body(typ_stream_by_surf[surf]),
                    g_body_s=_rendered_body(g_stream),
                )
                g_cites = _verify_rendered_citation_sequence(
                    surf,
                    _rendered_body(b_stream),
                    _rendered_body(g_stream),
                    cand_label=f"latex/{surf}.pdf",
                    peer_body_s=_rendered_body(typ_stream_by_surf[surf]),
                )
                m_bref = re.search(r"(?:^|\n|\x0c)References\s*\n", b_raw)
                m_gref = re.search(r"(?:^|\n|\x0c)References\s*\n", g_raw)
                b_decs = sorted(re.findall(r"(?<![A-Za-z0-9_.])\d+\.\d+(?![A-Za-z0-9_.])", b_raw[:m_bref.start()] if m_bref else b_raw))
                g_decs = sorted(re.findall(r"(?<![A-Za-z0-9_.])\d+\.\d+(?![A-Za-z0-9_.])", g_raw[:m_gref.start()] if m_gref else g_raw))
                sec_slack = POST_BASELINE_COMPACTED_SECTION_REF_SLACK[surf]
                missing_decs = [d for d in sorted(set(b_decs)) if b_decs.count(d) - g_decs.count(d) > sec_slack.get(d, 0)]
                require(not missing_decs, f"Generated LaTeX {surf} rendered decimals missing vs baseline: {missing_decs[:15]}")
                g_clause_report = check_clauses_for(
                    surf, g_norm, f"latex/{surf}.pdf", base_norm_by_surf[surf], cap_repeated_headers=True
                )
                entry.update({
                    "rendered_tables_matched": len(re.findall(r"\bTable\s+\d+\s*:", g_flat)),
                    "rendered_figures_matched": len(re.findall(r"\bFigure\s+\d+\s*:", g_flat)),
                    "rendered_bib_entries_exact": len(g_bib),
                    "rendered_inline_citations_exact": len(g_cites),
                    "rendered_external_uris_exact": len(g_uris),
                    "rendered_glyph_parity": g_glyphs,
                    "rendered_decimals_matched": len(b_decs),
                    "rendered_prose_clauses": g_clause_report,
                })
            gen_per_doc[surf] = entry

        generated_latex_pdf_report = {
            "performed": True,
            "manual_sibling_peer_links": gen_peer_total,
            "manual_stale_peer_links": 0,
            "peer_destination_verification": peer_dest_report,
            "results": gen_per_doc,
        }

    return {
        "typst_version": build_report["typst_version"],
        "creation_timestamp": build_report["creation_timestamp"],
        "main_sources_sha256": main_digest,
        "manual_sources_sha256": manual_digest,
        "candidate_pdfs": {
            "main_pdf_sha256": build_report["main_pdf_sha256"],
            "main_pdf_bytes": build_report["main_pdf_bytes"],
            "main_raster_image_xobjects": typ_rasters["main"]["raster_image_xobjects"],
            "main_inline_raster_images": typ_rasters["main"]["inline_raster_images"],
            "main_total_raster_images": typ_rasters["main"]["total_raster_images"],
            "manual_pdf_sha256": build_report["manual_pdf_sha256"],
            "manual_pdf_bytes": build_report["manual_pdf_bytes"],
            "manual_raster_image_xobjects": typ_rasters["manual"]["raster_image_xobjects"],
            "manual_inline_raster_images": typ_rasters["manual"]["inline_raster_images"],
            "manual_total_raster_images": typ_rasters["manual"]["total_raster_images"],
            "pure_vector_surfaces_enforced": sorted(pure_vector_surfs),
        },
        "figure9_formula_attachment": fig9_ast_report,
        "main_labels_verified": len(typ_main_map),
        "manual_labels_verified": len(typ_manual_map),
        "equation_numbering": eq_numbering_report,
        "manual_mainrefs_verified": len(manual_mainrefs_raw),
        "main_bib_entries": len(main_bib_raw),
        "manual_bib_entries": len(manual_bib_raw),
        "cli_commands_verified_verbatim": cli_checked,
        "delivered_peer_pdf_verification": delivery,
        "pdf_stats": {
            "main": delivery["main_stats"],
            "manual": delivery["manual_stats"],
        },
        "rendered_text_paint": paint,
        "baseline_pdf_comparison": baseline_pdf_report,
        "generated_latex_pdf_comparison": generated_latex_pdf_report,
    }


# =============================================================================
# Gate D: Mandatory Negative Controls (Original 6 + 4 Review Mutations + Peer PDF)
# =============================================================================

# Intended diagnostic of each original / R01 control (a rejection by any other check fails Gate D).
CONTROL_EXPECTED_DIAGNOSTICS = {
    "1a_changed_table_value": "Table cell parity mismatch for manual/data/derived/sparc_summary_table.tex",
    "1b_changed_equation_exponent": "Equation structure mismatch for eq:hinge-reflection-involution",
    "2_removed_qualification": "Ordered content/math parity mismatch in sections/04_cut_running_fractal_tesseract.tex",
    "3_omitted_active_table": "not included by typst/manual/main.typ: typst/manual/tables/sparc_summary_table.typ",
    "4_wrong_reference_target_type": "Wrong Main reference type for mainequation(main:sec:m3-maps)",
    "5_stale_main_registry": "Stale Main registry",
    "6_removed_short_negation": "Ordered content/math parity mismatch in manual/sections/02_mapping_error.tex",
    "7_changed_inline_integer": "Ordered content/math parity mismatch in manual/sections/02_mapping_error.tex",
    "8_changed_equation_grouping": "Equation structure mismatch for eq:manual-m3-original-interval",
    "9_show_rule_rendered_mutation": "with no physical uncertainty model",
    "10_wrong_peer_pdf_filename": "Main companion filename mismatch",
}


def run_negative_controls(
    root: Path,
    typst_bin: str,
    baseline_main_pdf: Path | None = None,
    baseline_manual_pdf: Path | None = None,
    baseline_root: Path | None = None,
    generated_latex_main_pdf: Path | None = None,
    generated_latex_manual_pdf: Path | None = None,
    *,
    check_generated_latex: bool = True,
) -> dict:
    manifest = json.loads((root / "typst/manifest.json").read_text(encoding="utf-8"))
    results: dict[str, dict] = {}
    b_root, tmp_base = _resolve_baseline_root(root, baseline_root)
    try:
        return _run_negative_controls_impl(
            root, typst_bin, manifest, results, b_root,
            baseline_main_pdf, baseline_manual_pdf,
            generated_latex_main_pdf, generated_latex_manual_pdf,
            check_generated_latex=check_generated_latex,
        )
    finally:
        if tmp_base is not None:
            tmp_base.cleanup()


def _run_negative_controls_impl(
    root: Path,
    typst_bin: str,
    manifest: dict,
    results: dict[str, dict],
    b_root: Path,
    baseline_main_pdf: Path | None,
    baseline_manual_pdf: Path | None,
    generated_latex_main_pdf: Path | None = None,
    generated_latex_manual_pdf: Path | None = None,
    *,
    check_generated_latex: bool = True,
) -> dict:

    def make_sandbox(tmp: Path, include_figures: bool = True) -> Path:
        sb = tmp / "repo"
        sb.mkdir()
        for d in ("typst", "scripts", "contracts"):
            shutil.copytree(root / d, sb / d, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy2(root / "refs.bib", sb / "refs.bib")
        (sb / "manual").mkdir()
        shutil.copy2(root / "manual" / "refs.bib", sb / "manual" / "refs.bib")
        if include_figures:
            shutil.copytree(root / "figures_jpg", sb / "figures_jpg")
            shutil.copytree(root / "manual" / "figures", sb / "manual" / "figures")
            if (root / "wavelet_shedding_simulation.csv").is_file():
                shutil.copy2(root / "wavelet_shedding_simulation.csv", sb / "wavelet_shedding_simulation.csv")
            if (root / "manual" / "data").is_dir():
                shutil.copytree(
                    root / "manual" / "data",
                    sb / "manual" / "data",
                    ignore=shutil.ignore_patterns("*.gz"),
                )
            if check_generated_latex:
                for gen_rel in (
                    "latex/figures/generated",
                    "latex/manual/figures/generated",
                    "latex/sections",
                    "latex/appendices",
                    "latex/manual/sections",
                    "latex/manual/appendices",
                ):
                    if (root / gen_rel).is_dir():
                        shutil.copytree(root / gen_rel, sb / gen_rel, dirs_exist_ok=True)
        return sb

    def expect_rejection(name: str, fn, expect: str = "") -> None:
        """The mutation must be rejected, and by the intended gate (diagnostic contains `expect`)."""
        expect = expect or CONTROL_EXPECTED_DIAGNOSTICS[name]
        try:
            fn()
        except Exception as exc:
            msg = str(exc)
            if expect not in msg:
                raise ValueError(
                    f"Negative control {name} was rejected by an unintended check "
                    f"(expected diagnostic containing {expect!r}): {msg.splitlines()[0][:300] if msg else type(exc).__name__}"
                ) from exc
            m_panic = re.search(r"error: panicked with: [^\n]+", msg)
            lines = msg.splitlines()
            summary = m_panic.group(0) if m_panic else lines[0]
            if not m_panic and summary.endswith(":") and len(lines) > 1:
                summary += " " + lines[1].strip()
            summary = re.sub(r"/tmp/[^\s:\"']+", "<sandbox>", summary)
            results[name] = {"rejected": True, "expected_diagnostic": expect, "error": summary[:180]}
            return
        raise ValueError(f"Negative control FAILED to reject mutation: {name}")

    has_baselines = baseline_main_pdf is not None and baseline_manual_pdf is not None

    def repin(sb: Path, rel: str) -> dict:
        """Sandbox manifest whose digest for `rel` matches the mutated file, so the policy gate
        (not the digest pin) is the check that must reject a content-file mutation."""
        m2 = json.loads(json.dumps(manifest))
        hits = 0
        for e in m2["active_source_map"]:
            if e["typst_target"] == rel:
                e["typst_sha256"] = sha256_file(sb / rel)
                hits += 1
        if rel in m2.get("diagram_components", {}):
            m2["diagram_components"][rel] = sha256_file(sb / rel)
            hits += 1
        if rel in m2.get("vector_figure_components", {}):
            m2["vector_figure_components"][rel] = sha256_file(sb / rel)
            hits += 1
        require(hits == 1, f"Control re-pin target not in manifest: {rel}")
        return m2

    def mutate(sb: Path, rel: str, old: str, new: str) -> None:
        p = sb / rel
        txt = p.read_text(encoding="utf-8")
        require(txt.count(old) == 1, f"Control preimage not unique in {rel}: {old!r}")
        p.write_text(txt.replace(old, new, 1), encoding="utf-8")

    def source_check(sb: Path) -> dict:
        return verify_source_and_content_parity(
            sb, manifest, baseline_root=b_root, check_generated_latex=False
        )

    def rendered(sb: Path, out: Path, gate_b_sb: dict) -> None:
        verify_evaluated_and_rendered(
            sb, typst_bin, out, gate_b_sb,
            baseline_main_pdf=baseline_main_pdf,
            baseline_manual_pdf=baseline_manual_pdf,
            baseline_root=b_root,
            check_generated_latex=check_generated_latex,
        )

    # 1a. Changed exact table value (live CSV bound by sparc_summary_table.typ)
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td))
        p = sb / "manual/data/boundary_sadar/sparc_five_galaxy_summary_live.csv"
        orig = p.read_text(encoding="utf-8")
        require("10893.83" in orig, "Control 1a preimage missing")
        p.write_text(orig.replace("10893.83", "10893.84", 1), encoding="utf-8")
        expect_rejection("1a_changed_table_value", lambda: source_check(sb))

    # 1b. Changed labeled-equation exponent
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td))
        p = sb / "typst/sections/03_afc_basis.typ"
        orig = p.read_text(encoding="utf-8")
        require("iota^2" in orig, "Control 1b preimage missing")
        p.write_text(orig.replace("iota^2", "iota^3", 1), encoding="utf-8")
        expect_rejection("1b_changed_equation_exponent", lambda: source_check(sb))

    # 2. Removed scientific qualification ('never')
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td))
        p = sb / "typst/sections/04_cut_running_fractal_tesseract.typ"
        orig = p.read_text(encoding="utf-8")
        require("never" in orig, "Control 2 preimage missing")
        p.write_text(orig.replace("never", "", 1), encoding="utf-8")
        expect_rejection("2_removed_qualification", lambda: source_check(sb))

    # 3. Omitted active immutable table
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td))
        p = sb / "typst/manual/sections/06_field_dynamics_applications.typ"
        orig = p.read_text(encoding="utf-8")
        require('#include "../tables/sparc_summary_table.typ"' in orig, "Control 3 preimage missing")
        p.write_text(
            orig.replace('#include "../tables/sparc_summary_table.typ"', "", 1),
            encoding="utf-8",
        )
        expect_rejection("3_omitted_active_table", lambda: source_check(sb))

    # 4. Wrong Main reference target type (mainequation pointing to a section)
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td), include_figures=True)
        p = sb / "typst/manual/sections/02_mapping_error.typ"
        orig = p.read_text(encoding="utf-8")
        require('#mainsection("main:sec:m3-maps")' in orig, "Control 4 preimage missing")
        p.write_text(
            orig.replace(
                '#mainsection("main:sec:m3-maps")',
                '#mainequation("main:sec:m3-maps")',
                1,
            ),
            encoding="utf-8",
        )
        builder = load_module(root, "aod_build_typst", "scripts/build_typst.py")
        main_digest, _ = builder.compute_main_sources_digest(sb)
        expect_rejection(
            "4_wrong_reference_target_type",
            lambda: builder.compile_doc(
                typst_bin, sb, sb / "typst/manual/main.typ", Path(td) / "bad.pdf",
                inputs={"expected_main_digest": main_digest, "expected_main_pdf_filename": "main.pdf"},
            ),
        )

    # 5. Stale Main registry consumed by Manual
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td), include_figures=True)
        p = sb / "typst/sections/01_abstract.typ"
        p.write_text(p.read_text(encoding="utf-8") + "\n// stale-registry-control\n", encoding="utf-8")
        builder = load_module(root, "aod_build_typst", "scripts/build_typst.py")
        live_digest, _ = builder.compute_main_sources_digest(sb)
        expect_rejection(
            "5_stale_main_registry",
            lambda: builder.compile_doc(
                typst_bin, sb, sb / "typst/manual/main.typ", Path(td) / "stale.pdf",
                inputs={"expected_main_digest": live_digest, "expected_main_pdf_filename": "main.pdf"},
            ),
        )

    # 6. Review Counterexample #1: Removed short negation ('no' -> 'a')
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td))
        p = sb / "typst/manual/sections/02_mapping_error.typ"
        orig = p.read_text(encoding="utf-8")
        require("because these examples supply no physical\ndiscrepancy model" in orig, "Control 6 preimage missing")
        p.write_text(orig.replace("because these examples supply no physical\ndiscrepancy model",
                                  "because these examples supply a physical\ndiscrepancy model", 1), encoding="utf-8")
        expect_rejection("6_removed_short_negation", lambda: source_check(sb))

    # 7. Review Counterexample #2: Changed inline integer (f(x)=2x -> f(x)=3x)
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td))
        p = sb / "typst/manual/sections/02_mapping_error.typ"
        orig = p.read_text(encoding="utf-8")
        require("$f(x) = 2 x$" in orig, "Control 7 preimage missing")
        p.write_text(orig.replace("$f(x) = 2 x$", "$f(x) = 3 x$", 1), encoding="utf-8")
        expect_rejection("7_changed_inline_integer", lambda: source_check(sb))

    # 8. Review Counterexample #3: Changed equation grouping (1/(1-a^2) -> 1/(1-a)^2)
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td))
        p = sb / "typst/manual/sections/02_mapping_error.typ"
        orig = p.read_text(encoding="utf-8")
        require("bb(E)[U] = frac(1, 1 - a^2)" in orig, "Control 8 preimage missing")
        p.write_text(orig.replace("bb(E)[U] = frac(1, 1 - a^2)",
                                  "bb(E)[U] = frac(1, (1 - a)^2)", 1), encoding="utf-8")
        expect_rejection("8_changed_equation_grouping", lambda: source_check(sb))

    # 9. Review Counterexample #4: Driver #show rule changing evaluated/rendered text
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td), include_figures=True)
        drv = sb / "typst/manual/main.typ"
        orig = drv.read_text(encoding="utf-8")
        require("#show: aod-manual-doc\n" in orig, "Control 9 preimage missing")
        drv.write_text(
            orig.replace(
                "#show: aod-manual-doc\n",
                '#show: aod-manual-doc\n#show "no physical uncertainty model": "a physical uncertainty model"\n',
                1,
            ),
            encoding="utf-8",
        )
        gate_b_sb = source_check(sb)
        expect_rejection(
            "9_show_rule_rendered_mutation",
            lambda: rendered(sb, Path(td) / "out_show", gate_b_sb),
        )

    # 10. Review Finding #2: Wrong companion filename (wrong_main.pdf instead of main.pdf)
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td), include_figures=True)
        reg_p = sb / "typst/lib/main_registry.json"
        reg_data = json.loads(reg_p.read_text(encoding="utf-8"))
        reg_data["main_pdf_filename"] = "wrong_main.pdf"
        reg_p.write_text(json.dumps(reg_data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        builder = load_module(root, "aod_build_typst", "scripts/build_typst.py")
        main_digest, _ = builder.compute_main_sources_digest(sb)
        expect_rejection(
            "10_wrong_peer_pdf_filename",
            lambda: builder.compile_doc(
                typst_bin, sb, sb / "typst/manual/main.typ", Path(td) / "wrong_peer.pdf",
                inputs={"expected_main_digest": main_digest, "expected_main_pdf_filename": "main.pdf"},
            ),
        )

    # --- R02 review mutations: each must be rejected by its intended gate. ---
    gate_b_clean = verify_source_and_content_parity(
        root, manifest, baseline_root=b_root, check_generated_latex=False
    )
    man_pre = "typst/manual/preamble.typ"
    man_drv = "typst/manual/main.typ"
    fixtures = "typst/manual/sections/00_awareness_fixtures.typ"

    def needs_baselines(name: str) -> None:
        results[name] = {"rejected": None, "skipped": "requires historical baseline PDFs"}

    # 11. R1c: template show rule appends an unsupported claim to every image figure without shifting table breaks.
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td), include_figures=True)
        mutate(sb, man_pre, "  body,\n)", "  { show figure.where(kind: image): it => { it; "
               "place(bottom + left, [This figure establishes a physical fifth force.]) }; body },\n)")
        expect_rejection("11a_R1c_template_pin", lambda: verify_typst_evaluation_policy(sb, repin(sb, man_pre)),
                         "Trusted Typst template/driver changed")
        if has_baselines:
            expect_rejection("11b_R1c_rendered_insertion", lambda: rendered(sb, Path(td) / "o", gate_b_clean),
                             "'fifth(+")
        else:
            needs_baselines("11b_R1c_rendered_insertion")

    # 12. R2b: template show rule flips the rendered minus sign in display math.
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td), include_figures=True)
        mutate(sb, man_pre, "  body,\n)", '  { show math.equation.where(block: true): it => '
               '{ show "\u2212": "+"; it }; body },\n)')
        expect_rejection("12a_R2b_template_pin", lambda: verify_typst_evaluation_policy(sb, repin(sb, man_pre)),
                         "Trusted Typst template/driver changed")
        if has_baselines:
            expect_rejection("12b_R2b_rendered_glyph_parity", lambda: rendered(sb, Path(td) / "o", gate_b_clean),
                             "Rendered glyph '+'")
        else:
            needs_baselines("12b_R2b_rendered_glyph_parity")

    # 13. R3: show rule inside an immutable table changes a rendered integer (digest re-pinned).
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td))
        tbl = "typst/manual/tables/swells_k0_target_tallies_table.typ"
        mutate(sb, tbl, '#import "../preamble.typ": *\n', '#import "../preamble.typ": *\n#show "19": "91"\n')
        expect_rejection("13_R3_table_show_rule_policy",
                         lambda: verify_typst_evaluation_policy(sb, repin(sb, tbl)), "forbidden `show`")

    # 14. R4: two Higgs figure bindings swapped (captions unchanged).
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td))
        rel = "typst/manual/sections/01_rest_energy_prediction.typ"
        a_img = "../../lib/figures/manual/higgs_yro_saddle_signature.typ"
        b_img = "../../lib/figures/manual/higgs_tritrioseptyro_trace_flow.typ"
        p = sb / rel
        txt = p.read_text(encoding="utf-8")
        require(txt.count(a_img) == 1 and txt.count(b_img) == 1, "Control 14 preimage missing")
        p.write_text(txt.replace(a_img, "@@A@@").replace(b_img, a_img).replace("@@A@@", b_img), encoding="utf-8")
        expect_rejection("14_R4_figure_image_swap", lambda: source_check(sb),
                         "('IMG', 'manual/figures/higgs/")

    # 15. R5: negation painted white (content-file policy; driver variant via PDF paint scan).
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td))
        mutate(sb, fixtures, "with no physical uncertainty model.",
               "with #text(fill: white)[no] physical uncertainty model.")
        expect_rejection("15a_R5_white_text_policy",
                         lambda: verify_typst_evaluation_policy(sb, repin(sb, fixtures)),
                         "forbidden styling argument(s) ['fill']")
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td), include_figures=True)
        mutate(sb, man_drv, "#show: aod-manual-doc\n",
               '#show: aod-manual-doc\n#show "no physical uncertainty model": it => text(fill: white, it)\n')
        expect_rejection("15b_R5_white_text_paint_scan", lambda: rendered(sb, Path(td) / "o", gate_b_clean),
                         "is not opaque black/visible")

    # 16. R6: show rule negates a clause (content-file policy; driver variant via rendered clauses).
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td))
        mutate(sb, fixtures, "with no physical uncertainty model.",
               '#show "no physical uncertainty model": "a physical uncertainty model"\n'
               "with no physical uncertainty model.")
        expect_rejection("16a_R6_content_show_policy",
                         lambda: verify_typst_evaluation_policy(sb, repin(sb, fixtures)), "forbidden `show`")
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td), include_figures=True)
        mutate(sb, man_drv, "#show: aod-manual-doc\n",
               '#show: aod-manual-doc\n#show "invalidates replay": "validates replay"\n')
        if has_baselines:
            expect_rejection("16b_R6_rendered_clause", lambda: rendered(sb, Path(td) / "o", gate_b_clean),
                             "Rendered prose clause missing")
        else:
            needs_baselines("16b_R6_rendered_clause")

    # 17. R03 F1: nested display equation inside boxed math creates a spurious equation number.
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td), include_figures=True)
        shed = "typst/manual/sections/03_short_window_rcd_shedding_fixtures.typ"
        mutate(
            sb, shed,
            '#aod-boxed($ display(T^(times)_k - T^0_k = C^(times)_k .) $)',
            '#math.equation(block: true, numbering: none, $ #box(stroke: 0.5pt + black, inset: 4pt)[$ T^(times)_k - T^0_k = C^(times)_k . $] $)',
        )
        expect_rejection(
            "17_spurious_boxed_eq_number",
            lambda: rendered(sb, Path(td) / "o", gate_b_clean),
            "unintended unlabeled numbered block equation(s)",
        )

    # 18. Symbol fidelity: empty set ∅ replaced by diameter sign ⌀ (`diameter`).
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td))
        aware = "typst/sections/08_awareness_learning_mindfulness.typ"
        p = sb / aware
        orig = p.read_text(encoding="utf-8")
        require("emptyset" in orig, "Control 18 preimage missing")
        p.write_text(orig.replace("emptyset", "diameter", 1), encoding="utf-8")
        expect_rejection(
            "18_symbol_emptyset_to_diameter",
            lambda: source_check(sb),
            "typ=['diameter']",
        )

    # 19. Matrix fidelity: removal of vertical augment bar (`augment: #1`) in Appendix A array.
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td))
        appa = "typst/manual/appendices/A_simulation_fixtures_and_tau_prediction_context.typ"
        mutate(sb, appa, "mat(delim: #none, augment: #1, align: #left,", "mat(delim: #none, align: #left,")
        expect_rejection(
            "19_matrix_augment_removed",
            lambda: source_check(sb),
            "Ordered content/math parity mismatch",
        )

    # 20. Flowchart fidelity & bounds (R03 F2): edge reversal, node math edit, out-of-bounds overlay
    #     applied directly to the shared diagram component typst/lib/diagrams/hydrogen_shell_setup.typ.
    h2 = "typst/lib/diagrams/hydrogen_shell_setup.typ"
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td))
        mutate(sb, h2, '(from: "scope", to: "shells")', '(from: "shells", to: "scope")')
        expect_rejection(
            "20a_flowchart_edge_reversed",
            lambda: source_check(sb),
            "'FLOWCHART'",
        )
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td))
        mutate(sb, h2, "-1 slash n^2", "-2 slash n^2")
        expect_rejection(
            "20b_flowchart_math_mutated",
            lambda: source_check(sb),
            "'FLOWCHART'",
        )
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td))
        mutate(sb, h2, '(id: "scope", x: 7.1cm, y: 0.7cm,', '(id: "scope", x: 7.1cm, y: 12.0cm,')
        expect_rejection(
            "20c_flowchart_out_of_bounds_overlay",
            lambda: verify_typst_evaluation_policy(sb, repin(sb, h2)),
            "exceeds flowchart bounds",
        )

    # 21. R03 F3: argument spread bypass (Gate A2) & transparent black luma(0, 0%) /ca=0 (Gate C).
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td))
        mutate(
            sb, fixtures,
            "with no physical uncertainty model.",
            "with #block(..(clip: true, height: 0pt))[no] physical uncertainty model.",
        )
        expect_rejection(
            "21a_spread_hidden_block_policy",
            lambda: verify_typst_evaluation_policy(sb, repin(sb, fixtures)),
            "argument spread `..`",
        )
    with tempfile.TemporaryDirectory() as td:
        sb = make_sandbox(Path(td), include_figures=True)
        mutate(
            sb, man_drv,
            "#show: aod-manual-doc\n",
            '#show: aod-manual-doc\n#show "no physical uncertainty model": it => text(fill: luma(0, 0%), it)\n',
        )
        expect_rejection(
            "21b_transparent_luma_paint_scan",
            lambda: rendered(sb, Path(td) / "o", gate_b_clean),
            "ca=0.0",
        )

    # --- Phase 2 bounded repair controls (R1, R2, R3, R5, R6) ---
    def make_gate_a_sandbox(tmp: Path) -> Path:
        sb = tmp / "ga_repo"
        shutil.copytree(
            root,
            sb,
            ignore=shutil.ignore_patterns(".git", "dist_typst", "_build", "__pycache__", "latex"),
        )
        return sb

    # 22a. R1: actual historical 98ddfa0 old_sha256 in representation ledger for build_release_bundle.py
    hist_release_builder_sha = "571fd0aa967e6835005ae5681ffd01e1aadd3fb5edcb30abe243c4775822fe7b"
    if (root / ".git").exists():
        chk_hist = subprocess.run(
            ["git", "rev-parse", "--verify", f"{SCIENTIFIC_BASELINE_COMMIT}^{{commit}}"],
            cwd=root, capture_output=True, text=True,
        )
        if chk_hist.returncode == 0:
            raw_hist = subprocess.run(
                ["git", "show", f"{SCIENTIFIC_BASELINE_COMMIT}:scripts/build_release_bundle.py"],
                cwd=root, capture_output=True, check=True,
            ).stdout
            require(
                hashlib.sha256(raw_hist).hexdigest() == hist_release_builder_sha,
                "Control 22a fixture literal no longer matches 98ddfa0 scripts/build_release_bundle.py",
            )
    with tempfile.TemporaryDirectory() as td:
        sb = make_gate_a_sandbox(Path(td))
        lp = sb / "typst/representation_change_ledger.json"
        ldata = json.loads(lp.read_text(encoding="utf-8"))
        for rec in ldata["frozen_sha256_amendments"]:
            if rec["path"] == "scripts/build_release_bundle.py":
                rec["old_sha256"] = hist_release_builder_sha
        lp.write_text(json.dumps(ldata, indent=2) + "\n", encoding="utf-8")
        expect_rejection(
            "22a_R1_ledger_historical_old_hash",
            lambda: verify_baseline_immutability(sb, manifest, baseline_root=b_root),
            "disagrees with accepted Phase 1",
        )

    # 22b. R1: duplicate entry in representation ledger
    with tempfile.TemporaryDirectory() as td:
        sb = make_gate_a_sandbox(Path(td))
        lp = sb / "typst/representation_change_ledger.json"
        ldata = json.loads(lp.read_text(encoding="utf-8"))
        ldata["frozen_sha256_amendments"].append(dict(ldata["frozen_sha256_amendments"][0]))
        lp.write_text(json.dumps(ldata, indent=2) + "\n", encoding="utf-8")
        expect_rejection(
            "22b_R1_ledger_duplicate_entry",
            lambda: verify_baseline_immutability(sb, manifest, baseline_root=b_root),
            "Duplicate entry in representation ledger",
        )

    # 22c. R1: substituted declared Phase 1 origin commit
    with tempfile.TemporaryDirectory() as td:
        sb = make_gate_a_sandbox(Path(td))
        lp = sb / "typst/representation_change_ledger.json"
        ldata = json.loads(lp.read_text(encoding="utf-8"))
        ldata["phase1_accepted_commit"] = SCIENTIFIC_BASELINE_COMMIT
        lp.write_text(json.dumps(ldata, indent=2) + "\n", encoding="utf-8")
        expect_rejection(
            "22c_R1_ledger_substituted_origin",
            lambda: verify_baseline_immutability(sb, manifest, baseline_root=b_root),
            "phase1_accepted_commit mismatch",
        )

    # 22d. R1: undeclared transition of an untouched scientific contract
    with tempfile.TemporaryDirectory() as td:
        sb = make_gate_a_sandbox(Path(td))
        cp = sb / "contracts/scientific/ERROR_BUDGET.json"
        cp.write_text(cp.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        expect_rejection(
            "22d_R1_undeclared_contract_transition",
            lambda: verify_baseline_immutability(sb, manifest, baseline_root=b_root),
            "Undeclared contract transition outside representation ledger",
        )

    # 23a & 23b. R2 & R3: generated LaTeX spacing boundary glue & stripped bookmark heading
    if check_generated_latex and (root / "latex/GENERATION_MANIFEST.json").is_file():
        with tempfile.TemporaryDirectory() as td:
            sb = make_sandbox(Path(td), include_figures=True)
            shutil.copytree(root / "latex", sb / "latex", dirs_exist_ok=True)
            mutate(
                sb, "latex/sections/05_curl_closure_duon_current.tex",
                r"\mathrm{Duon}\ \text{has the support of }",
                r"\mathrm{Duon}\text{has the support of }",
            )
            expect_rejection(
                "23a_R2_generated_boundary_glued",
                lambda: verify_source_and_content_parity(
                    sb, manifest, baseline_root=b_root, check_generated_latex=True, typst_bin=typst_bin
                ),
                "Generated LaTeX boundary regression",
            )
        with tempfile.TemporaryDirectory() as td:
            sb = make_sandbox(Path(td), include_figures=True)
            shutil.copytree(root / "latex", sb / "latex", dirs_exist_ok=True)
            mutate(
                sb, "latex/sections/06_field.tex",
                r"\subsubsection{E2\texorpdfstring{$^{\pm}$}{±} duad}",
                r"\subsubsection{E2$^{\pm}$ duad}",
            )
            expect_rejection(
                "23b_R3_generated_bookmark_stripped",
                lambda: verify_source_and_content_parity(
                    sb, manifest, baseline_root=b_root, check_generated_latex=True, typst_bin=typst_bin
                ),
                "Generated LaTeX bookmark regression",
            )
    elif not check_generated_latex:
        results["23a_R2_generated_boundary_glued"] = {
            "rejected": None,
            "skipped": "canonical_only (generated latex/ checks disabled)",
        }
        results["23b_R3_generated_bookmark_stripped"] = {
            "rejected": None,
            "skipped": "canonical_only (generated latex/ checks disabled)",
        }

    # 24a & 24b. S1b: forbidden show rule or unauthorized CSV read inside native vector figure component.
    vf = "typst/lib/figures/manual/higgs_mass_comparison.typ"
    if (root / vf).is_file():
        with tempfile.TemporaryDirectory() as td:
            sb = make_sandbox(Path(td), include_figures=False)
            mutate(sb, vf, "#aod-canvas(", '#show "124.928": "125.000"\n#aod-canvas(')
            expect_rejection(
                "24a_S1b_vector_figure_show_rule",
                lambda: verify_typst_evaluation_policy(sb, repin(sb, vf)),
                "forbidden `show` rule in vector figure component",
            )
        with tempfile.TemporaryDirectory() as td:
            sb = make_sandbox(Path(td), include_figures=False)
            mutate(
                sb, vf,
                'csv("/manual/data/higgs/higgs_external_lhc_mass_comparison_after_freeze.csv"',
                'csv("/manual/data/derived/tau_ring_diagnostic.csv"',
            )
            expect_rejection(
                "24b_S1b_vector_figure_unauthorized_csv",
                lambda: verify_typst_evaluation_policy(sb, repin(sb, vf)),
                "unauthorized csv(",
            )
        with tempfile.TemporaryDirectory() as td:
            sb = make_sandbox(Path(td), include_figures=False)
            mutate(
                sb, vf,
                '#let rows = csv("/manual/data/higgs/higgs_external_lhc_mass_comparison_after_freeze.csv", row-type: dictionary)',
                '#let p = "/manual/data/derived/tau_ring_diagnostic.csv"\n#let rows = csv(p, row-type: dictionary)',
            )
            expect_rejection(
                "24c_S1b_vector_figure_dynamic_csv",
                lambda: verify_typst_evaluation_policy(sb, repin(sb, vf)),
                "dynamic or non-literal csv(",
            )
        with tempfile.TemporaryDirectory() as td:
            sb = make_sandbox(Path(td), include_figures=False)
            mutate(
                sb, vf,
                '#import "/typst/lib/aod_plots.typ": *',
                '#import "/typst/lib/aod_plots.typ": *\n#import "/typst/lib/aod_schema.typ": aod-boxed',
            )
            expect_rejection(
                "24d_S1b_vector_figure_nonwildcard_import",
                lambda: verify_typst_evaluation_policy(sb, repin(sb, vf)),
                "may only contain the single `#import",
            )
        with tempfile.TemporaryDirectory() as td:
            sb = make_sandbox(Path(td), include_figures=False)
            mutate(
                sb, vf,
                '#let rows = csv("/manual/data/higgs/higgs_external_lhc_mass_comparison_after_freeze.csv", row-type: dictionary)',
                '#let r = csv\n#let rows = r("/manual/data/derived/tau_ring_diagnostic.csv", row-type: dictionary)',
            )
            expect_rejection(
                "24e_S1b_vector_figure_alias_csv_and_read",
                lambda: verify_typst_evaluation_policy(sb, repin(sb, vf)),
                "aliasing or non-direct reference to `csv`",
            )
        with tempfile.TemporaryDirectory() as td:
            sb = make_sandbox(Path(td), include_figures=False)
            mutate(
                sb, vf,
                "#aod-canvas(",
                "#[ok]#set text(fill: white)\n#aod-canvas(",
            )
            expect_rejection(
                "24f_S1b_vector_figure_bracket_import_and_set",
                lambda: verify_typst_evaluation_policy(sb, repin(sb, vf)),
                "forbidden `set` rule",
            )
        with tempfile.TemporaryDirectory() as td:
            from pypdf import PdfWriter
            from pypdf.generic import DictionaryObject, NameObject, NumberObject, StreamObject

            require(
                _pure_vector_surfaces(root, manifest) == {"main", "manual"},
                f"Expected pure-vector raster enforcement on both main and manual, got {_pure_vector_surfaces(root, manifest)!r}",
            )
            bad_pdf = Path(td) / "synthetic_raster.pdf"
            w_ras = PdfWriter()
            pg = w_ras.add_blank_page(width=100, height=100)
            img = StreamObject()
            img[NameObject("/Type")] = NameObject("/XObject")
            img[NameObject("/Subtype")] = NameObject("/Image")
            img[NameObject("/Width")] = NumberObject(1)
            img[NameObject("/Height")] = NumberObject(1)
            img[NameObject("/ColorSpace")] = NameObject("/DeviceGray")
            img[NameObject("/BitsPerComponent")] = NumberObject(8)
            img._data = b"\x00"
            img_ref = w_ras._add_object(img)
            pg[NameObject("/Resources")] = DictionaryObject({
                NameObject("/XObject"): DictionaryObject({NameObject("/Im0"): img_ref}),
            })
            with bad_pdf.open("wb") as fh:
                w_ras.write(fh)
            expect_rejection(
                "24g_S1b_pdf_raster_xobject_injection",
                lambda: _require_zero_pdf_rasters(bad_pdf, "synthetic_raster.pdf"),
                "raster_image_xobjects=1",
            )
        with tempfile.TemporaryDirectory() as td:
            from pypdf import PdfReader, PdfWriter
            from pypdf.generic import ArrayObject, DecodedStreamObject, DictionaryObject, NameObject

            inline_payload = (
                b"\nq\n18 0 0 18 72 36 cm\nBI\n/W 2 /H 2 /CS /RGB /BPC 8\nID\n"
                + b"\xff\x00\x00\x00\xff\x00\x00\x00\xff\xff\xff\x00"
                + b"\nEI\nQ\n"
            )
            # Clone a real exported vector figure PDF (when checking generated LaTeX and present) and append a visible 2x2 RGB inline bitmap
            fig_src = root / "latex/figures/generated/cycle-disturbance-shedding.pdf"
            bad_inline_pdf = Path(td) / "inline_raster_figure.pdf"
            w_inl = PdfWriter()
            if check_generated_latex and fig_src.is_file():
                w_inl.clone_document_from_reader(PdfReader(str(fig_src)))
                pg_i = w_inl.pages[0]
                inl_stream = DecodedStreamObject()
                inl_stream.set_data(inline_payload)
                inl_ref = w_inl._add_object(inl_stream)
                existing_c = pg_i.get("/Contents")
                if existing_c is None:
                    pg_i[NameObject("/Contents")] = inl_ref
                elif isinstance(existing_c.get_object(), ArrayObject):
                    existing_c.get_object().append(inl_ref)
                else:
                    pg_i[NameObject("/Contents")] = ArrayObject([existing_c, inl_ref])
            else:
                pg_i = w_inl.add_blank_page(width=200, height=200)
                inl_stream = DecodedStreamObject()
                inl_stream.set_data(inline_payload)
                pg_i[NameObject("/Contents")] = w_inl._add_object(inl_stream)
            with bad_inline_pdf.open("wb") as fh:
                w_inl.write(fh)
            # Also verify a nested /Form XObject containing an inline BI/ID/EI bitmap fails closed
            nested_inline_pdf = Path(td) / "nested_form_inline_raster.pdf"
            w_nf = PdfWriter()
            pg_nf = w_nf.add_blank_page(width=200, height=200)
            fm_inl = DecodedStreamObject()
            fm_inl[NameObject("/Type")] = NameObject("/XObject")
            fm_inl[NameObject("/Subtype")] = NameObject("/Form")
            fm_inl.set_data(inline_payload)
            pg_nf[NameObject("/Resources")] = DictionaryObject({
                NameObject("/XObject"): DictionaryObject({NameObject("/FmInl"): w_nf._add_object(fm_inl)}),
            })
            with nested_inline_pdf.open("wb") as fh:
                w_nf.write(fh)
            nested_rejected = False
            try:
                _require_zero_pdf_rasters(nested_inline_pdf, "nested_form_inline_raster.pdf")
            except ValueError as exc:
                nested_rejected = "inline_raster_images=1" in str(exc)
            require(nested_rejected, "Control 24h precheck failed: nested Form inline image was not rejected")
            expect_rejection(
                "24h_S1b_pdf_inline_raster_image_injection",
                lambda: _require_zero_pdf_rasters(bad_inline_pdf, "inline_raster_figure.pdf"),
                "inline_raster_images=1",
            )
        with tempfile.TemporaryDirectory() as td:
            from pypdf import PdfWriter
            from pypdf.generic import DecodedStreamObject, NameObject

            malformed_pdf = Path(td) / "malformed_stream.pdf"
            w_mal = PdfWriter()
            pg_m = w_mal.add_blank_page(width=100, height=100)
            bad_s = DecodedStreamObject()
            bad_s.set_data(b"q BI /W 2 /H 2 /CS /RGB /BPC 8 ID \xff\x00\x00")
            pg_m[NameObject("/Contents")] = w_mal._add_object(bad_s)
            with malformed_pdf.open("wb") as fh:
                w_mal.write(fh)
            expect_rejection(
                "24i_S1b_pdf_malformed_content_stream",
                lambda: _require_zero_pdf_rasters(malformed_pdf, "malformed_stream.pdf"),
                "Uninspectable or malformed PDF content stream",
            )
        fig9_rel = "typst/lib/figures/main/cycle_disturbance_shedding.typ"
        if (root / fig9_rel).is_file():
            with tempfile.TemporaryDirectory() as td:
                sb = make_sandbox(Path(td), include_figures=False)
                mutate(sb, fig9_rel, "P_W^(frak(S)) (partial F, omega)", "P_W^(frak(S) (partial F, omega))")
                expect_rejection(
                    "24j_S1b_figure9_superscript_attachment",
                    lambda: _verify_figure9_math_attachment(typst_bin, sb, fig9_rel),
                    "Figure 9 formula superscript attachment defect",
                )

    # 24. R5: missing sibling peer /GoToR /D destination (__AOD_REVIEW_MISSING_DESTINATION__)
    with tempfile.TemporaryDirectory() as td:
        from pypdf import PdfReader, PdfWriter
        from pypdf.generic import ArrayObject, DictionaryObject, NameObject, NumberObject, TextStringObject

        td_p = Path(td)
        pair_main = generated_latex_main_pdf or baseline_main_pdf
        pair_manual = generated_latex_manual_pdf or baseline_manual_pdf
        if pair_main is not None and pair_manual is not None and pair_main.is_file() and pair_manual.is_file():
            w = PdfWriter()
            w.clone_document_from_reader(PdfReader(str(pair_manual)))
            mutated_dest = False
            for pg in w.pages:
                for an in (pg.get("/Annots") or []):
                    ao = an.get_object().get("/A")
                    if ao:
                        ao = ao.get_object()
                        if str(ao.get("/S") or "") == "/GoToR" and "/D" in ao:
                            ao[NameObject("/D")] = TextStringObject("__AOD_REVIEW_MISSING_DESTINATION__")
                            mutated_dest = True
                            break
                if mutated_dest:
                    break
            require(mutated_dest, "Control 24 preimage missing: no /GoToR /D link found")
            bad_manual = td_p / "manual.pdf"
            with bad_manual.open("wb") as fh:
                w.write(fh)
            m_links = _inspect_pdf_links(pair_main, expected_peer_pdf=None)
            man_links = _inspect_pdf_links(bad_manual, expected_peer_pdf="main.pdf")
            m_pages = _pdftotext(pair_main).split("\x0c")
            if m_pages and m_pages[-1] == "":
                m_pages = m_pages[:-1]
        else:
            syn_main = td_p / "main.pdf"
            syn_manual = td_p / "manual.pdf"
            wm = PdfWriter()
            wm.add_blank_page(width=612, height=792)
            with syn_main.open("wb") as fh:
                wm.write(fh)
            wman = PdfWriter()
            pg = wman.add_blank_page(width=612, height=792)
            annot = DictionaryObject({
                NameObject("/Type"): NameObject("/Annot"),
                NameObject("/Subtype"): NameObject("/Link"),
                NameObject("/Rect"): ArrayObject([NumberObject(10), NumberObject(10), NumberObject(50), NumberObject(20)]),
                NameObject("/A"): DictionaryObject({
                    NameObject("/S"): NameObject("/GoToR"),
                    NameObject("/F"): TextStringObject("main.pdf"),
                    NameObject("/D"): TextStringObject("__AOD_REVIEW_MISSING_DESTINATION__"),
                }),
            })
            pg[NameObject("/Annots")] = ArrayObject([annot])
            with syn_manual.open("wb") as fh:
                wman.write(fh)
            m_links = _inspect_pdf_links(syn_main, expected_peer_pdf=None)
            man_links = _inspect_pdf_links(syn_manual, expected_peer_pdf="main.pdf")
            m_pages = [""]
        expect_rejection(
            "24_R5_missing_gotor_peer_destination",
            lambda: _verify_gotor_peer_destinations(man_links, m_links, m_pages),
            "missing sibling peer /GoToR /D destination",
        )

    # 25. R6: unsupported Typst syntax reports real source file:line (not :1)
    if check_generated_latex:
        with tempfile.TemporaryDirectory() as td:
            sb = make_sandbox(Path(td), include_figures=True)
            t_rel = "typst/sections/03_afc_basis.typ"
            t_path = sb / t_rel
            orig_txt = t_path.read_text(encoding="utf-8")
            expected_line = orig_txt.count("\n") + 2
            t_path.write_text(orig_txt + "\n#unsupported-phase2-widget(1)\n", encoding="utf-8")
            t2t = load_module(root, "aod_typ2tex_ctrl25", "scripts/typ2tex.py")
            expect_rejection(
                "25_R6_unsupported_syntax_line_number",
                lambda: t2t.generate_latex_tree(sb, Path(td) / "gen_latex", check_only=False, typst_bin=typst_bin),
                f"{t_rel}:{expected_line}",
            )
    else:
        results["25_R6_unsupported_syntax_line_number"] = {
            "rejected": None,
            "skipped": "canonical_only (typ2tex checks disabled)",
        }

    # Task 12 ports. Exercise the guard itself before immutable byte pins can mask its diagnostic.
    pins = _NATIVE_PINS.get(native_edition(root))
    if pins:
        sources = _score_sources(root)
        _guard_scores(sources)
        for key, unit, glyph in (("26d_local_B7_score", "B.7", "♯"),
                                 ("26d_local_K1_score", "K.1", "×")):
            other = "outside"
            moved = dict(sources)
            moved[unit] = moved[unit].replace(glyph, "", 1)
            moved[other] = glyph
            expect_rejection(key, lambda: _guard_scores(moved), f"Local winding glyph mismatch in {unit}")

        main_text = (root / "typst/sections/08_ao_dynamics.typ").read_text(encoding="utf-8")
        _guard_main_name(main_text)
        expect_rejection("26g_retired_inline_name",
                         lambda: _guard_main_name(main_text + "\nAn *Eye* of\nSauron appears."),
                         "Retired Main name in inline prose")

        data = (root / "typst/sections/06_field.typ").read_bytes()
        _guard_splice(root, data, pins)
        mutated = data.replace(b"[Same visible bank", b"[$x = Null$ Same visible bank", 1)
        require(mutated != data, "No Table 4 mutation target")
        expect_rejection("26f_competing_signature", lambda: _guard_splice(root, mutated, pins),
                         "Competing signature in Table 4 splice: eq:null-axiom")

    return results


# =============================================================================
# CLI Entry Point
# =============================================================================

def main() -> int:
    ap = argparse.ArgumentParser(description="Verify AOD M4 Phase 2 Typst primary & generated LaTeX parity.")
    ap.add_argument("--root", default=str(ROOT), help="Repository root directory")
    ap.add_argument("--outdir", default="_build/typst_parity", help="Output directory for build & parity report")
    ap.add_argument("--typst-bin", default=None, help="Explicit path to typst binary")
    ap.add_argument("--baseline-root", default=None, help="Optional materialized 98ddfa0 historical baseline directory")
    ap.add_argument("--baseline-main-pdf", default=None, help="Historical 98ddfa0 LaTeX baseline main.pdf for direct comparison")
    ap.add_argument("--baseline-manual-pdf", default=None, help="Historical 98ddfa0 LaTeX baseline manual.pdf for direct comparison")
    ap.add_argument("--generated-latex-main-pdf", default=None, help="Generated latex/main.pdf built from typ2tex output")
    ap.add_argument("--generated-latex-manual-pdf", default=None, help="Generated latex/manual.pdf built from typ2tex output")
    ap.add_argument("--canonical-only", action="store_true", help="Verify canonical Typst sources, policies, evaluated outputs, and native PDFs without reading latex/ or invoking typ2tex")
    ap.add_argument("--skip-negative-controls", action="store_true", help="Skip Gate D negative controls (yields non-acceptance partial verdict)")
    args = ap.parse_args()

    require(
        not (args.canonical_only and (args.generated_latex_main_pdf or args.generated_latex_manual_pdf)),
        "--canonical-only cannot be combined with --generated-latex-main-pdf or --generated-latex-manual-pdf",
    )
    check_gen_latex = not args.canonical_only

    root = Path(args.root).resolve()
    outdir = Path(args.outdir)
    if not outdir.is_absolute():
        outdir = (root / outdir).resolve()
    outdir.mkdir(parents=True, exist_ok=True)

    builder = load_module(root, "aod_build_typst", "scripts/build_typst.py")
    typst_bin = builder.find_typst(args.typst_bin)

    manifest_path = root / "typst/manifest.json"
    require(manifest_path.is_file(), f"Missing Typst migration manifest: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    base_root_arg = Path(args.baseline_root).resolve() if args.baseline_root else None
    base_main = Path(args.baseline_main_pdf).resolve() if args.baseline_main_pdf else None
    base_manual = Path(args.baseline_manual_pdf).resolve() if args.baseline_manual_pdf else None
    gen_main = Path(args.generated_latex_main_pdf).resolve() if args.generated_latex_main_pdf else None
    gen_manual = Path(args.generated_latex_manual_pdf).resolve() if args.generated_latex_manual_pdf else None

    b_root, tmp_base = _resolve_baseline_root(root, base_root_arg)
    try:
        gate_a = verify_baseline_immutability(root, manifest, baseline_root=b_root)
        gate_a2 = verify_typst_evaluation_policy(root, manifest)
        gate_b_raw = verify_source_and_content_parity(
            root, manifest, baseline_root=b_root, typst_bin=typst_bin,
            check_generated_latex=check_gen_latex,
        )
        gate_c = verify_evaluated_and_rendered(
            root, typst_bin, outdir, gate_b_raw,
            baseline_main_pdf=base_main,
            baseline_manual_pdf=base_manual,
            baseline_root=b_root,
            generated_latex_main_pdf=gen_main,
            generated_latex_manual_pdf=gen_manual,
            check_generated_latex=check_gen_latex,
        )
        gate_d = (
            {"skipped": True}
            if args.skip_negative_controls
            else run_negative_controls(
                root, typst_bin, base_main, base_manual,
                baseline_root=b_root,
                generated_latex_main_pdf=gen_main,
                generated_latex_manual_pdf=gen_manual,
                check_generated_latex=check_gen_latex,
            )
        )
    finally:
        if tmp_base is not None:
            tmp_base.cleanup()

    # Strip internal scratch keys from gate_b before serializing deterministic report
    gate_b = {k: v for k, v in gate_b_raw.items() if not k.startswith("_")}

    has_baselines = bool(base_main and base_manual)
    has_gen_latex = bool(gen_main and gen_manual)
    gen_src_info = gate_b.get("generated_latex_parity", {})
    gen_src_checked = bool(gen_src_info.get("performed"))
    gen_fresh_checked = bool(gen_src_info.get("typ2tex_check_passed"))
    transition_checked = bool(gate_a.get("phase1_transition_verified"))
    all_controls_ran = not args.skip_negative_controls
    unverified_clauses = 0
    typst_only_clauses = 0
    gen_unverified_clauses = 0
    if has_baselines:
        for surf in ("main", "manual"):
            cr = gate_c["baseline_pdf_comparison"]["results"][surf]["rendered_prose_clauses"]
            unverified_clauses += cr["unverified"]
            typst_only_clauses += cr["typst_rendering_verified_only"]
        if has_gen_latex:
            for surf in ("main", "manual"):
                gcr = gate_c["generated_latex_pdf_comparison"]["results"][surf]["rendered_prose_clauses"]
                gen_unverified_clauses += gcr["unverified"] + gcr["typst_rendering_verified_only"]

    missing_acceptance_requirements: list[str] = []
    if not transition_checked:
        missing_acceptance_requirements.append("phase1_transition_verification")
    if not gen_src_checked:
        missing_acceptance_requirements.append("generated_latex_source_parity")
    if not gen_fresh_checked:
        missing_acceptance_requirements.append("generated_latex_freshness_check")
    if not has_baselines:
        missing_acceptance_requirements.append("baseline_pdfs")
    if not has_gen_latex:
        missing_acceptance_requirements.append("generated_latex_pdfs")
    if not all_controls_ran:
        missing_acceptance_requirements.append("negative_controls")
    if unverified_clauses or typst_only_clauses or gen_unverified_clauses:
        missing_acceptance_requirements.append("rendered_prose_clauses")

    if not transition_checked:
        verdict = "PARTIAL_NON_ACCEPTANCE_MISSING_TRANSITION_CHECK"
    elif args.canonical_only:
        verdict = "PARTIAL_NON_ACCEPTANCE_CANONICAL_ONLY"
    elif not gen_src_checked or not gen_fresh_checked:
        verdict = "PARTIAL_NON_ACCEPTANCE_MISSING_GENERATED_SOURCE_FRESHNESS"
    elif not has_baselines:
        verdict = "PARTIAL_NON_ACCEPTANCE_MISSING_BASELINE_PDFS"
    elif not has_gen_latex:
        verdict = "PARTIAL_NON_ACCEPTANCE_MISSING_GENERATED_LATEX_PDFS"
    elif not all_controls_ran:
        verdict = "PARTIAL_NON_ACCEPTANCE_SKIPPED_CONTROLS"
    elif unverified_clauses or typst_only_clauses or gen_unverified_clauses:
        verdict = "PARTIAL_NON_ACCEPTANCE_UNVERIFIED_CLAUSES"
    else:
        verdict = "PASS"

    if verdict == "PASS":
        typ2tex_status = "VERIFIED_COMPLETE_PHASE_2"
    elif has_gen_latex and gen_src_checked and gen_fresh_checked:
        typ2tex_status = "PARTIAL_GENERATED_PDFS_CHECKED_INCOMPLETE_ACCEPTANCE"
    elif gen_src_checked:
        typ2tex_status = "PARTIAL_SOURCE_ONLY_GENERATED_PDFS_NOT_VERIFIED"
    else:
        typ2tex_status = "UNVERIFIED"

    controls_executed = 0 if args.skip_negative_controls else sum(
        1 for v in gate_d.values() if v.get("rejected") is True
    )

    report = {
        "schema": "aod.typst.parity-report.v2",
        "scientific_baseline_commit": SCIENTIFIC_BASELINE_COMMIT,
        "phase1_accepted_commit": PHASE1_ACCEPTED_COMMIT,
        "verifier_sha256": sha256_file(Path(__file__).resolve()),
        "gate_a_baseline_immutability": gate_a,
        "gate_a2_typst_evaluation_policy": gate_a2,
        "gate_b_scientific_content_parity": gate_b,
        "gate_c_evaluated_and_rendered": gate_c,
        "gate_d_negative_controls": gate_d,
        "coverage": {
            "native": {
                "ordered_prose_and_short_words": True,
                "all_inline_and_display_math_ast": True,
                "matrix_delimiters_and_augment_bars": True,
                "bar_vs_overline_and_upright_bold": True,
                "flowcharts_nodes_and_edges_verified": gate_b["flowcharts_verified"],
                "exact_equation_numbering_and_block_count": True,
                "unsupported_math_constructs": gate_b["unsupported_math_constructs"],
                "immutable_tables_cell_by_cell": True,
                "delivered_peer_pdf_links_and_landings": True,
                "clickable_external_uris_vs_baseline_pdf": has_baselines,
                "inline_citation_sequence_vs_baseline_pdf": has_baselines,
                "rendered_bib_case_sensitive": has_baselines,
                "rendered_prose_clauses_vs_baseline_pdf": has_baselines,
                "rendered_prose_clauses_unverified": (
                    unverified_clauses + typst_only_clauses
                ) if has_baselines else "NOT_ASSESSED_WITHOUT_BASELINE",
                "rendered_insertion_ngrams_vs_baseline_pdf": has_baselines,
                "rendered_relation_glyph_parity_vs_baseline_pdf": has_baselines,
                "rendered_minus_equals_membership_glyphs": "SOURCE_MATH_AST_AND_EVALUATION_POLICY_ONLY",
                "rendered_text_paint_scan_alpha_and_clip": True,
                "typst_evaluation_policy_and_template_pins": True,
                "figure_image_bindings_to_protected_digests": gate_b["figure_image_bindings_verified"],
                "figure_pixels_visual_comparison": "NOT_PERFORMED_BOUND_BY_PROTECTED_DIGEST",
                "overlay_primitives": "FORBIDDEN_BY_POLICY_NOT_DETECTED_IN_PDF",
            },
            "generated_latex": {
                "source_tree_verified": gen_src_checked,
                "source_freshness_check_passed": gen_fresh_checked,
                "spacing_unit_boundaries_source_verified": bool(gen_src_info.get("spacing_unit_boundaries_verified")),
                "pdfs_supplied_and_verified": has_gen_latex,
                "pdfs_verified_vs_baseline": has_baselines and has_gen_latex,
                "local_destinations_verified": has_gen_latex,
                "sibling_peer_gotor_destinations_and_landings_verified": has_gen_latex,
                "pdf_outlines_and_math_bookmarks_verified": has_gen_latex,
                "rendered_spacing_unit_boundaries_verified": has_gen_latex,
                "rendered_prose_clauses_unverified": (
                    gen_unverified_clauses
                    if (has_baselines and has_gen_latex)
                    else "NOT_ASSESSED_WITHOUT_BASELINE_AND_GENERATED_PDFS"
                ),
            },
            "provenance_and_controls": {
                "historical_baseline_preservation_verified": bool(gate_a.get("historical_baseline_preservation_verified")),
                "phase1_transition_verified": transition_checked,
                "negative_controls_executed": controls_executed,
                "human_visual_layout_review": "SEPARATE_RECORDED_OUTSIDE_AUTOMATED_SCRIPT",
            },
            "missing_acceptance_requirements": missing_acceptance_requirements,
        },
        "typ2tex_compatibility_status": typ2tex_status,
        "canonical_source_promotion": (
            "TYPST_PRIMARY_LATEX_GENERATED_COMPATIBILITY_ACCEPTED"
            if verdict == "PASS"
            else "PARTIAL_NOT_ACCEPTED"
        ),
        "verdict": verdict,
    }
    report_path = outdir / "parity_report.json"
    report_text = json.dumps(report, indent=2, sort_keys=True) + "\n"
    report_path.write_text(report_text, encoding="utf-8")
    print(report_text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
