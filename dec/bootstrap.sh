#!/bin/sh
# Pure POSIX sh cold-start bootstrap verifier for `dec/src/dec.dec`.
# Zero Rust and zero Python execute inside `rpoyau/aod`:
#   1. Verifies the cold-start `dec-seed-linux-x86_64` ELF64 against `dec/BOOTSTRAP_SEED.json`.
#   2. Compiles `dec/src/dec.dec` -> `stage1` -> `stage2` -> `stage3`.
#   3. Asserts static libc-free ELF64 linkage and `SHA256(stage2) == SHA256(stage3)`.
#   4. Emits the verified `dec` binary to the requested output path.
set -eu

if [ "$#" -lt 2 ] || [ "$#" -gt 3 ]; then
    echo "usage: $0 <dec-seed-elf64> <output-dec-bin> [work-dir]" >&2
    exit 2
fi

SEED_BIN="$1"
OUT_BIN="$2"
REPO_ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
EXPECTED_SEED_SHA="24521063f6fb419df52ae6f80c5cd07de86b9658361ef5c4ae344a1849e2a9c4"

if [ ! -f "$SEED_BIN" ]; then
    echo "dec/bootstrap.sh: missing seed binary: $SEED_BIN" >&2
    exit 1
fi

ACTUAL_SEED_SHA=$(sha256sum "$SEED_BIN" | awk '{print $1}')
if [ "$ACTUAL_SEED_SHA" != "$EXPECTED_SEED_SHA" ]; then
    echo "dec/bootstrap.sh: seed SHA-256 mismatch: expected $EXPECTED_SEED_SHA, got $ACTUAL_SEED_SHA" >&2
    exit 1
fi

chmod +x "$SEED_BIN"
WORK_DIR="${3:-$(mktemp -d "${TMPDIR:-/tmp}/aod_dec_boot.XXXXXX")}"
CLEANUP_WORK=0
if [ "$#" -lt 3 ]; then
    CLEANUP_WORK=1
fi
mkdir -p "$WORK_DIR"

COMPILER_SRC="$REPO_ROOT/dec/src/dec.dec"
STAGE1="$WORK_DIR/dec_stage1"
STAGE2="$WORK_DIR/dec_stage2"
STAGE3="$WORK_DIR/dec_stage3"

"$SEED_BIN" "$COMPILER_SRC" "$STAGE1"
chmod +x "$STAGE1"
"$STAGE1" "$COMPILER_SRC" "$STAGE2"
chmod +x "$STAGE2"
"$STAGE2" "$COMPILER_SRC" "$STAGE3"
chmod +x "$STAGE3"

SHA2=$(sha256sum "$STAGE2" | awk '{print $1}')
SHA3=$(sha256sum "$STAGE3" | awk '{print $1}')
if [ "$SHA2" != "$SHA3" ]; then
    echo "dec/bootstrap.sh: fixed-point FAILED: stage2=$SHA2 != stage3=$SHA3" >&2
    exit 1
fi

LDD_OUT=$(ldd "$STAGE2" 2>&1 || true)
case "$LDD_OUT" in
    *"not a dynamic executable"*|*"statically linked"*) ;;
    *)
        echo "dec/bootstrap.sh: expected static libc-free ELF64, got: $LDD_OUT" >&2
        exit 1
        ;;
esac

mkdir -p "$(dirname -- "$OUT_BIN")"
cp "$STAGE2" "$OUT_BIN"
chmod 0755 "$OUT_BIN"

if [ "$CLEANUP_WORK" -eq 1 ]; then
    rm -rf "$WORK_DIR"
fi

echo "dec bootstrap PASS: stage2==stage3 ($SHA2) -> $OUT_BIN"
