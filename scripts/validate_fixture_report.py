#!/usr/bin/env python3
"""Validate a fresh awareness run via self-hosted dec-engine against canonical inputs.

A run report is transient output, never a scientific specification. This check
uses only this source tree and the self-hosted `dec-engine` binary; no Python
reference engine, Git, or network access is needed.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
RUNNER = 'dec/engine/sectors.dec'
HISTORICAL_PROVENANCE_RUNNER = 'manual/scripts/aod_awareness.py'
HISTORICAL_PROVENANCE_SHA256 = 'd480397d0948513cd7a9f8fc9a1f2c1a0ef82d160f3306a892a7642cc0069a15'
FIXTURES = 'manual/data/awareness/awareness_cases.jsonl'
SCHEMA = 'aod.fixture-run-report.v1'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def _find_dec_engine(root: Path) -> Path:
    env_eng = os.environ.get('AOD_DEC_ENGINE_BIN')
    if env_eng and Path(env_eng).is_file():
        return Path(env_eng).resolve()
    for rel in ('_build/bin/dec-engine',):
        cand = root / rel
        if cand.is_file():
            return cand.resolve()
    for abs_cand in ('/tmp/dec_engine',):
        if Path(abs_cand).is_file():
            return Path(abs_cand).resolve()
    which_eng = shutil.which('dec-engine')
    if which_eng:
        return Path(which_eng).resolve()
    # Fall back to compiling dec/engine/cli.dec with dec if available
    dec_bin = None
    for cand in (root / '_build/bin/dec', Path('/tmp/dec_bin')):
        if cand.is_file():
            dec_bin = cand.resolve()
            break
    if dec_bin is None:
        w = shutil.which('dec')
        if w:
            dec_bin = Path(w).resolve()
    require(dec_bin is not None, 'dec-engine binary not found; build via `dec build dec/engine/cli.dec -o _build/bin/dec-engine`')
    out_eng = root / '_build/bin/dec-engine'
    out_eng.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(dec_bin), 'build', 'dec/engine/cli.dec', '-o', str(out_eng)], cwd=root, check=True, timeout=60)
    return out_eng.resolve()


def run_report(root=ROOT):
    root = Path(root).resolve()
    eng = _find_dec_engine(root)
    with tempfile.TemporaryDirectory() as td:
        rep_path = Path(td) / 'awareness_report.json'
        subprocess.run(
            [str(eng), '--sector', 'awareness', '--check-zero-float', '--report', str(rep_path)],
            cwd=root, capture_output=True, text=True, check=True, timeout=60,
        )
        eng_report = json.loads(rep_path.read_text(encoding='utf-8'))
    source_hash = hashlib.sha256((root / RUNNER).read_bytes()).hexdigest()
    return {
        'schema': SCHEMA,
        'runner': RUNNER,
        'runner_output': {
            'source_sha256': source_hash,
            'engine_report': eng_report,
        },
    }


def validate_report(report, root=ROOT):
    root = Path(root).resolve()
    require(isinstance(report, dict) and set(report) == {'schema', 'runner', 'runner_output'},
            'Run report envelope required')
    require(report['schema'] == SCHEMA, 'Run report schema mismatch')
    require(report['runner'] == RUNNER, 'Run report runner path mismatch')
    output = report['runner_output']
    require(isinstance(output, dict) and set(output) == {'source_sha256', 'engine_report'},
            'Raw runner output fields mismatch')
    source_hash = hashlib.sha256((root / RUNNER).read_bytes()).hexdigest()
    require(output['source_sha256'] == source_hash, 'Run report engine hash is stale')
    fixtures = [json.loads(line) for line in (root / FIXTURES).read_text().splitlines() if line.strip()]
    require(len(fixtures) == 47, 'Canonical awareness dataset must contain 47 rows')
    ids = [row['fixture_id'] for row in fixtures]
    require(len(set(ids)) == 47, 'Duplicate canonical fixture identity')
    for fixture in fixtures:
        require(
            fixture['source'] == HISTORICAL_PROVENANCE_RUNNER
            and fixture['source_sha256'] == HISTORICAL_PROVENANCE_SHA256,
            'Historical fixture provenance mismatch: ' + fixture['fixture_id'],
        )
    eng_rep = output['engine_report']
    require(eng_rep.get('outcomes_summary', {}).get('FAIL') == 0 and eng_rep.get('outcomes_summary', {}).get('PASS') == 1,
            'Self-hosted dec-engine awareness sector did not PASS')
    sectors = eng_rep.get('sectors', [])
    require(len(sectors) == 1 and sectors[0].get('sector_id') == 'awareness' and sectors[0].get('check_outcome') == 'PASS',
            'Self-hosted dec-engine report missing PASS for sector awareness')
    fresh = run_report(root)['runner_output']
    require(json.dumps(output, sort_keys=True) == json.dumps(fresh, sort_keys=True),
            'Run report differs from fresh dec-engine output')
    return {'status': 'PASS', 'results': len(fixtures), 'engine_sha256': source_hash}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--report', type=Path, help='Validate an existing transient report instead of generating one')
    args = parser.parse_args(argv)
    try:
        report = json.loads(args.report.read_text()) if args.report else run_report(args.root)
        result = validate_report(report, args.root)
    except (ValueError, OSError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        print(json.dumps({'status': 'FAIL', 'error': str(exc)}, indent=2))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
