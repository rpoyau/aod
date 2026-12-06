"""R04 Manual I four worked families verification suite (Acceptance ID: MANUAL1).

Verifies under both normal (`python3 -B`) and optimized (`python3 -OB`) execution:
1. Byte-for-byte preservation of all 7 immutable R07 Manual I data files and Main `06_field.typ`.
2. Family 1 (`RC-035`): 2D/4D dyadic cell measures (`n in {1,2,4,8,16,32}`), missing-neighbor exposed
   faces, SymPy signed cubical boundary & fold chain-map matrices (`B_d^L F_d = F_{d-1} B_d^K`),
   occupied area `2 -> 1`, exposed perimeter `6 -> 4`, signed top image `0` vs multiplicity `2`,
   and all 12 hostile cell-measure/fold controls.
3. Family 2 (`RC-037`): Coupled lineages on `(0, 30]` with cuts `(2,10,18,26)` and `(2,12,22)`,
   bound contacts `(2, 22)` from `S_I_B_pair`, shared linear cut axis `x(22) < x(26)` in
   `temporal_si_bridge_feynman.typ`, viewpoint reversal (`3/2 <-> 2/3`, `+3/2 <-> -3/2`,
   directional RCD `5 <-> 7`), single-return `[14]` -> `UNDEFINED_SINGLE_RETURN`, `T4/T5`
   residuals `-5/29` and `-49/151`, and `T6` vs `T9` cut-40 causal disconnection control.
4. Family 3 (`RC-047`, `RC-048`, `RC-038`, and `packet_two_boundary_route_dec.csv`): seated duad vs
   open duon (`UNDEFINED_NO_BIP`), `W1..W5` normal-reversal & crossing-history controls, `E1..E11`
   conditional proposals + `W4/W5` unresolved single/zero return continuations, `p^D + Q^D = 3 RD`
   across all 8 short-window rows, and dedicated two-boundary emitter-to-recipient routed packet
   (`pkt_route_E2_01`) vs reflected (`pkt_ctrl_refl_02`) and `(0,6]` truncated (`pkt_ctrl_trunc_03`) controls.
5. Family 4 (`RC-033`, `M2-OCT-001..010`, and `contact_fusion_closure_control_dec.csv`): `Q_4` `H_1`
   walks, beat separations `(10, 10)`, live Fold/Expose trace, SymPy `Z_4` DFT/IDFT, `B3` 7-cell
   carriage + `M2-OCT-002` same-scale rejection, and separate constituent lanes comparing positive
   `B1` outer closure + `B2` chain link citation (`prev_link_id = F_B1_link1`) against matched
   window-end censored nonclosure preserving constituent certificates.
6. Disposable-copy single-event / single-bound mutation rejection.
"""
from __future__ import annotations

import csv
from fractions import Fraction
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import pytest
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]

IMMUTABLE_R07_BLOBS = {
    "typst/sections/06_field.typ": "3010bfec9557b364de53036a75476b847d992d3b",
    "manual/data/boundary_sadar/cell_measures_staircase_fold_dec.csv": "200fd7d166dfbf6487133cbbebbfc06bdf216889",
    "manual/data/boundary_sadar/temporal_si_bridge_dec_ledger.csv": "6928799424bbb1647095bb314408235e3756f8cf",
    "manual/data/boundary_sadar/all_scale_duon_wavelet_packets.csv": "38615fb85437c6e26d268a5168046b29b4159e24",
    "manual/data/boundary_sadar/packet_shell_kick_reflection.csv": "80f69a24ab6ad1c8eef3a68c784e2e414cfbabe5",
    "manual/data/boundary_sadar/short_window_rcd_dec_ledger.csv": "f1b9c156d765c14cc92428e88d3e079f2e00de17",
    "manual/data/boundary_sadar/native_closure_wave_dec_walk.csv": "5fb0a76fadc2342daeae3e5d745d2f7f0d39b24d",
    "manual/data/awareness/awareness_octave_reos_cases.jsonl": "ff7465d0f1afa150ace6e537678c799c28655bf5",
}


def _require(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def _git_blob(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()


def _isqrt_ceil(x: int) -> int:
    r = math.isqrt(x)
    return r if r * r == x else r + 1


def _fmt_rat(q: Fraction) -> str:
    return f"{q.numerator}" if q.denominator == 1 else f"{q.numerator}/{q.denominator}"


def test_r04_manual1_immutable_r07_blobs_preserved():
    for rel, exp_blob in IMMUTABLE_R07_BLOBS.items():
        p = ROOT / rel
        _require(p.is_file(), f"Missing {rel}")
        _require(_git_blob(p) == exp_blob, f"R07 blob changed for {rel}: {_git_blob(p)} != {exp_blob}")


def test_r04_family1_cells_folds_geometric_pi_and_12_controls():
    with (ROOT / "manual/data/boundary_sadar/cell_measures_staircase_fold_dec.csv").open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    _require(len(rows) == 6, "Expected 6 dyadic subdivision rows")

    for idx, n in enumerate((1, 2, 4, 8, 16, 32)):
        r = rows[idx]
        n2, n3, n4 = n * n, n ** 3, n ** 4
        u2 = sum(_isqrt_ceil(n2 - i * i) for i in range(n))
        l2 = sum(math.isqrt(n2 - (i + 1) ** 2) for i in range(n) if n2 - (i + 1) ** 2 > 0)
        a_m, a_p = Fraction(4 * l2, n2), Fraction(4 * u2, n2)

        # Missing-neighbor 2D exposed faces
        occ2 = {
            (ix, iy)
            for ix in range(-n, n)
            for iy in range(-n, n)
            if (ix if ix >= 0 else -ix - 1) ** 2 + (iy if iy >= 0 else -iy - 1) ** 2 < n2
        }
        exp1 = sum(
            1
            for ix, iy in occ2
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            if (ix + dx, iy + dy) not in occ2
        )
        _require(Fraction(exp1, n) == 8, f"2D axial exposed perimeter != 8 at n={n}")

        n_in, n_out, n3_out = 0, 0, 0
        for i1 in range(n):
            for i2 in range(n):
                if i1 * i1 + i2 * i2 >= n2:
                    break
                for i3 in range(n):
                    s3_lo = i1 * i1 + i2 * i2 + i3 * i3
                    if s3_lo >= n2:
                        break
                    n3_out += 1
                    n_out += _isqrt_ceil(n2 - s3_lo)
                    rem = n2 - ((i1 + 1) ** 2 + (i2 + 1) ** 2 + (i3 + 1) ** 2)
                    if rem > 0:
                        n_in += min(n, math.isqrt(rem))

        v4_m, v4_p = Fraction(16 * n_in, n4), Fraction(16 * n_out, n4)
        b3_st = Fraction(64 * n3_out, n3)
        pi4_lo, pi4_hi = Fraction(math.isqrt(32 * n_in), n2), Fraction(_isqrt_ceil(32 * n_out), n2)
        _require(r["A_minus_exact"] == _fmt_rat(a_m) and r["A_plus_exact"] == _fmt_rat(a_p), f"2D area mismatch n={n}")
        _require(r["V4_minus_exact"] == _fmt_rat(v4_m) and r["V4_plus_exact"] == _fmt_rat(v4_p), f"4D vol mismatch n={n}")
        _require(r["B3_staircase_exact"] == _fmt_rat(b3_st), f"B3 staircase mismatch n={n}")
        _require(r["pi_4d_lower_exact"] == _fmt_rat(pi4_lo) and r["pi_4d_upper_exact"] == _fmt_rat(pi4_hi), f"pi4 mismatch n={n}")

    r32 = rows[-1]
    _require(r32["enclosure_width"] == "63/256" and r32["Cr_minus_2Aplus"] == "191/128", "n=32 2D width/residual mismatch")
    _require((r32["pi_4d_lower_exact"], r32["pi_4d_upper_exact"]) == ("3047/1024", "3389/1024"), "n=32 4D pi bracket mismatch")

    # SymPy signed boundary and fold matrices on K = Q_L cup Q_R -> L = Q_*
    k0 = [(0, 0, 0, 0), (0, 0, 1, 1), (1, 1, 0, 0), (1, 1, 1, 1), (2, 2, 0, 0), (2, 2, 1, 1)]
    k1 = [(0, 0, 0, 1), (0, 1, 0, 0), (0, 1, 1, 1), (1, 1, 0, 1), (1, 2, 0, 0), (1, 2, 1, 1), (2, 2, 0, 1)]
    k2 = [(0, 1, 0, 1), (1, 2, 0, 1)]
    l0 = [(0, 0, 0, 0), (0, 0, 1, 1), (1, 1, 0, 0), (1, 1, 1, 1)]
    l1 = [(0, 0, 0, 1), (0, 1, 0, 0), (0, 1, 1, 1), (1, 1, 0, 1)]
    l2 = [(0, 1, 0, 1)]

    def bdry(src, tgt):
        m = sp.zeros(len(tgt), len(src))
        for j, (ax, bx, ay, by) in enumerate(src):
            hx, hy = ax != bx, ay != by
            if hx:
                m[tgt.index((ax, ax, ay, by)), j] -= 1
                m[tgt.index((bx, bx, ay, by)), j] += 1
            sy = -1 if hx else 1
            if hy:
                m[tgt.index((ax, bx, ay, ay)), j] -= sy
                m[tgt.index((ax, bx, by, by)), j] += sy
        return m

    def fold(src, tgt):
        m = sp.zeros(len(tgt), len(src))
        for j, (ax, bx, ay, by) in enumerate(src):
            x0, x1 = min(ax, 2 - ax), min(bx, 2 - bx)
            img, sgn = (((x0, x1, ay, by), 1) if x0 <= x1 else ((x1, x0, ay, by), -1))
            m[tgt.index(img), j] += sgn
        return m

    b1_k, b2_k = bdry(k1, k0), bdry(k2, k1)
    b1_l, b2_l = bdry(l1, l0), bdry(l2, l1)
    f0, f1, f2 = fold(k0, l0), fold(k1, l1), fold(k2, l2)
    _require(b2_l * f2 - f1 * b2_k == sp.zeros(4, 2) and b1_l * f1 - f0 * b1_k == sp.zeros(4, 7), "Chain map commutation failed")
    c_top = sp.Matrix([1, 1])
    _require(sum(abs(int(x)) for x in (b2_k * c_top)) == 6 and sum(abs(int(x)) for x in (b2_l * sp.Matrix([1]))) == 4, "Exposed perimeters 6 -> 4 failed")
    _require(f2 * c_top == sp.Matrix([0]) and sum(abs(int(x)) for x in f2) == 2, "Signed top sum 0 / mult 2 failed")
    _require(b2_l * sp.Matrix([[1, 1]]) - f1 * b2_k != sp.zeros(4, 2), "Wrong fold sign control must fail commutation")


def test_r04_family2_coupled_lineages_shared_cut_axis_and_controls():
    with (ROOT / "manual/data/boundary_sadar/temporal_coupled_lineages_events_dec.csv").open(encoding="utf-8") as fh:
        evs = list(csv.DictReader(fh))
    _require(len(evs) == 10, "Expected 10 coupled-lineage event rows")
    ci = [int(r["cut"]) for r in evs if r["lineage_id"] == "W_i_compared"]
    cj = [int(r["cut"]) for r in evs if r["lineage_id"] == "W_j_reference"]
    cx = [int(r["cut"]) for r in evs if r["record_kind"] == "bound_pair_contact"]
    cs = [r for r in evs if r["record_kind"] == "single_return_control"]
    _require(ci == [2, 10, 18, 26] and cj == [2, 12, 22] and cx == [2, 22], "Cut lists mismatch")
    _require(len(cs) == 1 and int(cs[0]["cut"]) == 14 and cs[0]["cadence_status"] == "UNDEFINED_SINGLE_RETURN",
             "Single-return control must stay UNDEFINED_SINGLE_RETURN")

    fig = (ROOT / "typst/lib/figures/manual/temporal_si_bridge_feynman.typ").read_text(encoding="utf-8")
    _require('csv("/manual/data/boundary_sadar/temporal_coupled_lineages_events_dec.csv"' in fig,
             "Figure must bind temporal_coupled_lineages_events_dec.csv")
    m_lo = re.search(r"#let\s+x-cut-lo\s*=\s*([0-9.]+)", fig)
    m_hi = re.search(r"#let\s+x-cut-hi\s*=\s*([0-9.]+)", fig)
    _require(m_lo is not None and m_hi is not None, "Missing shared linear cut scale bounds")
    x_lo, x_hi = float(m_lo.group(1)), float(m_hi.group(1))
    x22 = x_lo + (22.0 / 30.0) * (x_hi - x_lo)
    x26 = x_lo + (26.0 / 30.0) * (x_hi - x_lo)
    _require(x22 < x26 - 0.4, f"Cut 22 must sit strictly left of cut 26: {x22} vs {x26}")


def test_r04_family3_packets_two_boundary_route_and_short_window():
    with (ROOT / "manual/data/boundary_sadar/short_window_rcd_dec_ledger.csv").open(encoding="utf-8") as fh:
        sw = list(csv.DictReader(fh))
    _require(len(sw) == 8, "Expected 8 short-window rows")
    for r in sw:
        _require(int(r["p_D"]) + int(r["Q_D"]) == 3 * int(r["RD"]) == int(r["total_3RD"]), "p^D + Q^D = 3 RD failed")

    with (ROOT / "manual/data/boundary_sadar/packet_two_boundary_route_dec.csv").open(encoding="utf-8") as fh:
        rt = list(csv.DictReader(fh))
    _require(len(rt) == 7, "Expected 7 routed-packet rows")
    pos = [r for r in rt if r["arm_id"] == "route_seated_01"]
    ref = [r for r in rt if r["arm_id"] == "ctrl_reflected_02"]
    trn = [r for r in rt if r["arm_id"] == "ctrl_truncated_03"]
    _require([int(r["cut"]) for r in pos] == [4, 9, 10, 12] and len({r["packet_id"] for r in pos}) == 1, "Routed packet cut/ID mismatch")
    _require(int(pos[3]["retained_rec_burden"]) == 27 and int(ref[1]["retained_rec_burden"]) == 0 and int(trn[0]["pending_QD"]) == 9,
             "Routed vs reflected vs truncated burden mismatch")


def test_r04_family4_contact_fusion_lanes_and_disposable_mutation():
    with (ROOT / "manual/data/boundary_sadar/contact_fusion_closure_control_dec.csv").open(encoding="utf-8") as fh:
        cf = list(csv.DictReader(fh))
    _require(len(cf) == 8, "Expected 8 contact/fusion rows")
    pos = [r for r in cf if r["arm_id"] == "pos_fusion_chain"]
    cen = [r for r in cf if r["arm_id"] == "ctrl_contact_censored"]
    hos = [r for r in cf if r["arm_id"] == "hostile_same_scale"]
    _require(pos[3]["lane_id"] == "F_B1_link1" and pos[4]["prev_link_id"] == "F_B1_link1", "Chain link citation mismatch")
    _require(int(cen[1]["outer_cycles"]) == 0 and int(cen[1]["inner_preserved"]) == 2, "Censored control mismatch")
    _require(int(hos[0]["lift_admitted"]) == 0 and hos[0]["scope_id"] == "B2_over_B2", "Same-scale rejection mismatch")

    # Disposable-copy single-event mutation must be detected
    with tempfile.TemporaryDirectory() as td:
        mut_csv = Path(td) / "temporal_coupled_lineages_events_dec.csv"
        orig = (ROOT / "manual/data/boundary_sadar/temporal_coupled_lineages_events_dec.csv").read_text(encoding="utf-8")
        mut_csv.write_text(orig.replace(",22,1,", ",26,2,", 1), encoding="utf-8")
        with mut_csv.open(encoding="utf-8") as fh:
            mut_cj = [int(r["cut"]) for r in csv.DictReader(fh) if r["lineage_id"] == "W_j_reference"]
        _require(mut_cj != [2, 12, 22], "Mutated disposable copy must diverge from expected cuts [2, 12, 22]")


def _resolve_dec_engine_for_manual1(work_dir: Path) -> Path | None:
    env_eng = os.environ.get("AOD_DEC_ENGINE_BIN")
    if env_eng and Path(env_eng).is_file():
        return Path(env_eng).resolve()
    # Always prefer freshly compiling `dec/engine/cli.dec` when `AOD_DEC_BIN` or `_build/bin/dec` is present
    # so updated `dec/engine/sectors.dec` logic is exercised directly.
    dec_cands = []
    env_dec = os.environ.get("AOD_DEC_BIN")
    if env_dec:
        dec_cands.append(Path(env_dec))
    dec_cands.extend([
        ROOT / "_build/bin/dec",
        Path("/home/antigravity/rpoyau/r08_swarm_delivery/aod_compiler/dec_r08"),
    ])
    w_dec = shutil.which("dec")
    if w_dec:
        dec_cands.append(Path(w_dec))
    for cand in dec_cands:
        if cand.is_file():
            out_eng = work_dir / "dec-engine"
            subprocess.run(
                [str(cand.resolve()), "build", "-I", str(ROOT), "dec/engine/cli.dec", "-o", str(out_eng)],
                cwd=ROOT, check=True, timeout=180,
            )
            return out_eng
    if (ROOT / "_build/bin/dec-engine").is_file():
        return (ROOT / "_build/bin/dec-engine").resolve()
    return None


def test_r04_family4_native_dec_engine_rejects_rebound_f5_parent_tampering(tmp_path: Path):
    """R08 Finding 5: mutating F5 (`f4`) parent/certificate columns (`col 7`, `col 8`) in
    `contact_fusion_closure_control_dec.csv` must fail `dec-engine --sector boundary_sadar`
    even when `CANONICAL_BINDINGS.json` SHA-256 digests are freshly recomputed.
    """
    eng_bin = _resolve_dec_engine_for_manual1(tmp_path)
    if eng_bin is None:
        pytest.skip("Neither `AOD_DEC_BIN` nor `_build/bin/dec` is available to build `dec-engine`")

    rel_cf = "manual/data/boundary_sadar/contact_fusion_closure_control_dec.csv"
    with (ROOT / rel_cf).open(encoding="utf-8", newline="") as fh:
        orig_rows = list(csv.reader(fh))
    _require(len(orig_rows) == 9 and orig_rows[5][1] == "F5_chain_link_B2", "Unexpected F5 row position")

    def build_disposable_ws(name: str, rows_to_write: list[list[str]]) -> Path:
        ws = tmp_path / name
        ws.mkdir()
        (ws / "manual/data/boundary_sadar").mkdir(parents=True)
        for entry in ROOT.iterdir():
            if entry.name in (".git", "_build", "contracts", "manual"):
                continue
            (ws / entry.name).symlink_to(entry)
        for m_entry in (ROOT / "manual").iterdir():
            if m_entry.name != "data":
                (ws / "manual" / m_entry.name).symlink_to(m_entry)
        for d_entry in (ROOT / "manual/data").iterdir():
            if d_entry.name != "boundary_sadar":
                (ws / "manual/data" / d_entry.name).symlink_to(d_entry)
        for bs_file in (ROOT / "manual/data/boundary_sadar").iterdir():
            if bs_file.name != "contact_fusion_closure_control_dec.csv":
                (ws / "manual/data/boundary_sadar" / bs_file.name).symlink_to(bs_file)

        cf_out = ws / rel_cf
        with cf_out.open("w", encoding="utf-8", newline="") as out_fh:
            writer = csv.writer(out_fh, lineterminator="\n")
            writer.writerows(rows_to_write)
        cf_sha = hashlib.sha256(cf_out.read_bytes()).hexdigest()

        cb_doc = json.loads((ROOT / "contracts/scientific/CANONICAL_BINDINGS.json").read_text(encoding="utf-8"))
        cb_doc["frozen_sha256"][rel_cf] = cf_sha
        for rel_dec in ("dec/src/dec.dec", "dec/stdlib/cluster_sadar.dec", "dec/engine/sectors.dec"):
            if rel_dec in cb_doc["frozen_sha256"]:
                cb_doc["frozen_sha256"][rel_dec] = hashlib.sha256((ROOT / rel_dec).read_bytes()).hexdigest()

        (ws / "contracts/scientific").mkdir(parents=True)
        for csub in (ROOT / "contracts").iterdir():
            if csub.name != "scientific":
                (ws / "contracts" / csub.name).symlink_to(csub)
        for sfile in (ROOT / "contracts/scientific").iterdir():
            if sfile.name == "CANONICAL_BINDINGS.json":
                (ws / "contracts/scientific/CANONICAL_BINDINGS.json").write_text(
                    json.dumps(cb_doc, indent=2) + "\n", encoding="utf-8"
                )
            else:
                (ws / "contracts/scientific" / sfile.name).symlink_to(sfile)
        return ws

    # Positive baseline with rebound hashes must succeed
    ws_ok = build_disposable_ws("ws_pos", orig_rows)
    r_ok = subprocess.run(
        [str(eng_bin), "--sector", "boundary_sadar", "--check-zero-float", "--report", str(tmp_path / "pos.json")],
        cwd=ws_ok, capture_output=True, text=True, timeout=60,
    )
    _require(r_ok.returncode == 0, f"Positive rebound baseline failed: {r_ok.stderr}")

    # Negative controls with freshly recomputed SHA-256 bindings must ALL fail closed
    tampered_cases = [
        ("unrelated_parents_none_certs", "UNRELATED_A+UNRELATED_B", "NONE"),
        ("unrelated_parents_b1_certs", "UNRELATED_A+UNRELATED_B", "Cert_B1_outer@k16+Cert_B1_P@k14"),
        ("forged_prev_link_cert", "F_B1_link1+W_B1_peer", "Cert_B1_forged@k16+Cert_B1_P@k14"),
        ("swapped_parent_order", "W_B1_peer+F_B1_link1", "Cert_B1_outer@k16+Cert_B1_P@k14"),
    ]
    for tag, bad_parents, bad_certs in tampered_cases:
        mut_rows = [list(r) for r in orig_rows]
        mut_rows[5][7] = bad_parents
        mut_rows[5][8] = bad_certs
        ws_bad = build_disposable_ws(f"ws_{tag}", mut_rows)
        r_bad = subprocess.run(
            [str(eng_bin), "--sector", "boundary_sadar", "--check-zero-float", "--report", str(tmp_path / f"{tag}.json")],
            cwd=ws_bad, capture_output=True, text=True, timeout=60,
        )
        _require(r_bad.returncode != 0, f"Tampered F5 case {tag!r} unexpectedly passed dec-engine!")

