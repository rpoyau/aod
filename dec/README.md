# `dec/` — Pure Self-Hosted Declared Edge Computation (`dec`) Compiler, Manual, & $\mathrm{A}\Omega\mathrm{D}$ Reference Engine

`dec/` owns the **pure self-hosted `num`-only Declared Edge Computation (`dec`) compiler, language manual (`dec.pdf`), standard library, and single canonical $\mathrm{A}\Omega\mathrm{D}$ Reference Engine** inside `rpoyau/aod` — with **zero Rust and zero Python**.

## Architecture

1. **Sole Scalar Primitive `num` (`dec/src/dec.dec`):**
   - `dec` exposes **one sole scalar primitive `num`** structured exclusively via `[T]`, `struct`, and `enum`:
     - Tag `00`: inline 31-trit barrier-free exact integer (`den == 1`).
     - Tag `01`: inline 31-trit structural `0_H` hinge word (`0_H != 0_D`, fail-closed on arithmetic, ordering, and indexing).
     - Tag `10`: heap 16-byte canonical 31-trit reduced rational `[p31, q31]`.
     - Tag `11`: heap 24-byte arbitrary-precision `BigNum` reduced rational `[sign, p_mag, q_mag]` with automatic unboxing.
   - IEEE-754 floats and `bool` do not exist in the language or runtime.

2. **Cold-Start Bootstrap Without Rust in `dec/` (`dec/BOOTSTRAP_SEED.json` & `dec/bootstrap.sh`):**
   - Zero Rust exists in `dec/` or the active `manual/` engine (standalone `markov/` houses the R06/R08 blinded reference Markov verifier). Cold-start Stage-0 (`stage0_bootstrap`) lives strictly outside `rpoyau/aod` in the frozen repository [`rpoyau/aod-dec`](https://github.com/rpoyau/aod-dec), emitting `dec-seed-linux-x86_64` (`24521063f6fb419df52ae6f80c5cd07de86b9658361ef5c4ae344a1849e2a9c4`).
   - `./dec/bootstrap.sh <dec-seed-elf64> <out-dec-bin>` verifies `SHA256(dec-seed)`, compiles `dec/src/dec.dec -> stage1 -> stage2 -> stage3`, verifies `SHA256(stage2) == SHA256(stage3)` and static libc-free ELF64 linkage, and emits `dec`.

3. **CLI & Reference Engine Entrypoints:**
   ```sh
   # Bootstrap self-hosted `dec` from cold-start seed
   ./dec/bootstrap.sh /path/to/dec-seed-linux-x86_64 _build/bin/dec

   # Compiler, runner, & JIT CLI
   _build/bin/dec version
   _build/bin/dec build dec/engine/cli.dec -o _build/bin/dec-engine
   _build/bin/dec run dec/examples/manual/12_cluster_sadar_packets_shells.dec
   _build/bin/dec jit -I . dec/jit/q4_5bin_witness.dec

   # Verify all 18 Manual I sectors (166 data/trace files) and all 60 golden vectors (RC-001..RC-052 + SD-001..SD-008)
   _build/bin/dec-engine --verify-all --verify-vectors --check-zero-float --report _build/dec_engine_report.json
   ```
