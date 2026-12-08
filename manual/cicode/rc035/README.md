# Exposed perimeter of a folded pair

`example.ci` is the input to the CICode compiler. The active manual displays that file, the canonical `example.dec` and the checked native output in `expected.stdout`. The generated program imports `manual_one_view.dec`. Inspect that adapter for the actual preparation and observable.

## Native `cicode` & Self-Hosted `dec` Replay (No Python Required)

From this repository root on Linux x86-64 with `cicode` and self-hosted `dec` available:

```sh
workdir="$(mktemp -d)"
cicode compile manual/cicode/rc035/example.ci --compact --target dec-native-manual \
  --expanded-out "$workdir/expanded.ci" --source-map "$workdir/source-map.json" -o "$workdir/example.dec"
cmp manual/cicode/rc035/expanded.ci "$workdir/expanded.ci"
cmp manual/cicode/rc035/example.dec "$workdir/example.dec"
cicode run --backend ci-dag -I "$PWD" manual/cicode/rc035/example.ci | cmp - manual/cicode/rc035/expected.stdout
cicode run --backend dec-aot -I "$PWD" manual/cicode/rc035/example.ci | cmp - manual/cicode/rc035/expected.stdout
cicode jit --target dec-native-manual -I "$PWD" --evidence "$workdir/jit_events.jsonl" \
  manual/cicode/rc035/example.ci | cmp - manual/cicode/rc035/expected.stdout
```

## Standalone Self-Hosted `dec` Build & Seam-Projection Control

Directly compiling the checked-in `example.dec` via self-hosted `dec` reproduces `expected.stdout` without invoking external runners:

```sh
workdir="$(mktemp -d)"
dec run dec/tools/dec_fmt.dec -- check manual/cicode/rc035/example.dec manual/cicode/rc035/manual_one_view.dec
dec run dec/tools/dec_audit.dec -- manual/cicode/rc035/example.dec strict_num
dec build -I "$PWD" manual/cicode/rc035/example.dec -o "$workdir/rc035_example"
"$workdir/rc035_example" | cmp - manual/cicode/rc035/expected.stdout
```

`tests/test_r08_cicode_and_main_declaration.py` additionally exercises the wrong-projection seam control that counts only surviving images of the original outside boundary (`3` surviving outside edges instead of `4` exposed image edges) and verifies that it fails comparison against `expected.stdout`.
