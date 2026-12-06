# Exposed perimeter of a folded pair

`example.ci` is the input to the CICode compiler. The active manual displays that file, the canonical `example.dec` and the checked native output in `expected.stdout`. The generated program imports `manual_one_view.dec`. Inspect that adapter for the actual preparation and observable.

## Production Native Rust `cicode` Replay (No Python Required)

From this repository root on Linux x86-64 with `cicode` and self-hosted `dec` available:

```sh
workdir="$(mktemp -d)"
cicode compile manual/cicode/rc035/example.ci --compact --target dec-native-manual \
  --expanded-out "$workdir/expanded.ci" --source-map "$workdir/source-map.json" -o "$workdir/example.dec"
cmp manual/cicode/rc035/expanded.ci "$workdir/expanded.ci"
cmp manual/cicode/rc035/example.dec "$workdir/example.dec"
cicode run --backend dec-aot -I "$PWD" manual/cicode/rc035/example.ci | cmp - manual/cicode/rc035/expected.stdout
cicode jit --target dec-native-manual -I "$PWD" --evidence "$workdir/jit_events.jsonl" \
  manual/cicode/rc035/example.ci | cmp - manual/cicode/rc035/expected.stdout
```

## Reference Specification Replay

From this repository root, set `REQUEST_ROOT` to the extracted specification. Run with Python 3.11 or later on Linux x86-64.

```sh
workdir="$(mktemp -d)"
python3 "$REQUEST_ROOT/cicode/replay.py" manual-i --example-dir "$PWD/manual/cicode/rc035" --controls --keep "$workdir/replay"
```

The replay checks that the compact source reproduces the explicit `expanded.ci` graph and the exact `example.dec` bytes. It invokes the pinned D.E.C. compiler, runs the resulting static program, compares all labelled output and exercises the alternate observable that would give a different answer (`3` surviving outside edges instead of `4` exposed image edges). Inspect the generated files and source map under `$workdir/replay/manual-i/`.
