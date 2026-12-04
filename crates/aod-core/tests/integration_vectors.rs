#![forbid(unsafe_code)]

//! Integration tests for `crates/aod-core/`:
//! - All 40 S4 golden vectors (`RC-001`..`RC-032` + `SD-001`..`SD-008`)
//! - Beyond-`i128` 100-digit arbitrary-precision stress tests
//! - Exact 90-tick cycle shedding against `wavelet_shedding_simulation.csv`
//! - FIPS 180-4 SHA-256 verification
//! - Adversarial policy mutation probes and false-positive immunity
//! - CLI determinism and unsafe `--report` path rejection

use std::collections::BTreeMap;
use std::env;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

use aod_core::bigint::BigInt;
use aod_core::bigrat::BigRat;
use aod_core::json::{parse_json, to_canonical_json_pretty, JsonValue};
use aod_core::numeric::{
    exact_isclose, format_fixed, parse_canonical_rational_pair, parse_printed_rational,
};
use aod_core::ops::{
    cycle_shedding_step_exact, cycle_shedding_trace, eval_operation, CycleSheddingTickInput,
};
use aod_core::policy::audit_crate_tree;
use aod_core::report::validate_portable_report;
use aod_core::sha256::sha256_hex;
use aod_core::vectors::{
    load_vector_file, validate_source_binding, verify_all_vectors, verify_single_vector,
    verify_single_vector_with_root, RATIONAL_CORE_REL, SYMBOLIC_DISPLAY_REL,
};
use aod_core::CoreError;

fn repo_root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .parent()
        .expect("crates dir")
        .parent()
        .expect("repo root")
        .to_path_buf()
}

fn crate_root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
}

struct TempDirGuard {
    path: PathBuf,
}

impl TempDirGuard {
    fn new(tag: &str) -> Self {
        let pid = std::process::id();
        let mut idx = 0u64;
        loop {
            let candidate = env::temp_dir().join(format!("aod_core_itest_{}_{}_{}", tag, pid, idx));
            if !candidate.exists() {
                fs::create_dir_all(&candidate).expect("create temp dir");
                return Self { path: candidate };
            }
            idx += 1;
        }
    }

    fn path(&self) -> &Path {
        &self.path
    }
}

impl Drop for TempDirGuard {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.path);
    }
}

fn copy_crate_sources(src: &Path, dst: &Path) {
    fs::create_dir_all(dst).expect("mkdir dst");
    for entry in fs::read_dir(src).expect("read_dir src") {
        let entry = entry.expect("entry");
        let name = entry.file_name();
        if name == "target" {
            continue;
        }
        let from = entry.path();
        let to = dst.join(&name);
        if from.is_dir() {
            copy_crate_sources(&from, &to);
        } else if from.is_file() {
            fs::copy(&from, &to).expect("copy file");
        }
    }
}

#[test]
fn test_all_40_golden_vectors_pass() {
    let root = repo_root();
    let res = verify_all_vectors(&root).expect("verify_all_vectors");
    assert_eq!(res.status, "PASS", "failures: {:?}", res.failures);
    assert_eq!(res.rational_core_count, 52);
    assert_eq!(res.symbolic_and_display_count, 8);
    assert_eq!(res.total_vectors, 60);
    assert_eq!(res.passed_vectors, 60);
    assert_eq!(res.failed_vectors, 0);
    assert!(res.failures.is_empty());

    let rc_bytes = fs::read(root.join(RATIONAL_CORE_REL)).expect("read rc jsonl");
    let sd_bytes = fs::read(root.join(SYMBOLIC_DISPLAY_REL)).expect("read sd jsonl");
    assert_eq!(
        res.file_digests.get(RATIONAL_CORE_REL).map(String::as_str),
        Some(sha256_hex(&rc_bytes).as_str())
    );
    assert_eq!(
        res.file_digests.get(SYMBOLIC_DISPLAY_REL).map(String::as_str),
        Some(sha256_hex(&sd_bytes).as_str())
    );
}

#[test]
fn test_boundary_sadar_tau_and_higgs_invariants() {
    let tau_in = parse_json(r#"{"lead_lag":8,"window_duons":3}"#).expect("parse tau_in");
    let tau_out = eval_operation("sadar_pp_tau_five_boundary", tau_in.as_object().unwrap())
        .expect("eval sadar_pp_tau_five_boundary");
    let tobj = tau_out.as_object().unwrap();
    assert_eq!(tobj["selected_tau_candidate"].as_str(), Some("1:2:9_yro"));
    assert_eq!(
        tobj["miss_tau_conditional_exo"],
        JsonValue::Array(vec![
            JsonValue::Str("31".to_string()),
            JsonValue::Str("50".to_string())
        ])
    );

    let higgs_in = parse_json(r#"{"parent_p":3,"parent_q":3,"C3_channel":3}"#).expect("parse higgs");
    let higgs_out = eval_operation(
        "sadar_hadron_debris_and_higgs_saddle",
        higgs_in.as_object().unwrap(),
    )
    .expect("eval sadar_hadron_debris_and_higgs_saddle");
    let hobj = higgs_out.as_object().unwrap();
    assert_eq!(
        hobj["selected_higgs_candidate"].as_str(),
        Some("3:3:7_yro")
    );
    assert_eq!(hobj["frozen_map_MeV"], JsonValue::Int(BigInt::from_i64(124_928)));
}

#[test]
fn test_live_crate_policy_audit_passes() {
    let audit = audit_crate_tree(&crate_root()).expect("audit_crate_tree");
    assert_eq!(audit.status, "PASS", "violations: {:?}", audit.violations);
    assert_eq!(audit.violation_count, 0);
    assert_eq!(audit.json_files_under_crate, 0);
    assert_eq!(audit.cargo_lock_packages, 1);
    assert!(audit.audited_rust_files >= 12);
    assert!(audit
        .forbid_unsafe_checked_files
        .contains(&"src/lib.rs".to_string()));
    assert!(audit
        .forbid_unsafe_checked_files
        .contains(&"src/main.rs".to_string()));
    assert!(audit
        .forbid_unsafe_checked_files
        .contains(&"tests/integration_vectors.rs".to_string()));
}

#[test]
fn test_beyond_i128_100_digit_exact_arithmetic() {
    // 100-digit prime-like numerators & denominators far beyond i128::MAX (~1.7e38)
    let big_a = format!("1{}", "0".repeat(99)); // 10^99
    let big_b = format!("3{}", "7".repeat(99));
    let mut inputs = BTreeMap::new();
    inputs.insert(
        "table_iv_hz".to_string(),
        JsonValue::Array(vec![JsonValue::Str(big_b.clone()), JsonValue::Str("1".to_string())]),
    );
    inputs.insert(
        "table_vi_hz".to_string(),
        JsonValue::Array(vec![JsonValue::Str(big_a.clone()), JsonValue::Str("1".to_string())]),
    );
    let res = eval_operation("temporal_metrology_hellwig_mean", &inputs).expect("hellwig");
    let obj = res.as_object().expect("obj");
    let mean_arr = obj["published_mean_hz"].as_array().expect("pair");
    let diff_arr = obj["difference_hz"].as_array().expect("pair");
    let mean = parse_canonical_rational_pair(
        mean_arr[0].as_str().unwrap(),
        mean_arr[1].as_str().unwrap(),
    )
    .unwrap();
    let diff = parse_canonical_rational_pair(
        diff_arr[0].as_str().unwrap(),
        diff_arr[1].as_str().unwrap(),
    )
    .unwrap();
    let qa = BigRat::from_int(BigInt::from_ascii_digits(&big_a, false).unwrap());
    let qb = BigRat::from_int(BigInt::from_ascii_digits(&big_b, false).unwrap());
    assert_eq!(
        &mean + &diff.checked_div(&BigRat::from_i64(2)).unwrap(),
        qb
    );
    assert_eq!(
        &mean - &diff.checked_div(&BigRat::from_i64(2)).unwrap(),
        qa
    );

    // MAP-21 with y = +/- 10^-40 => variance denominator ~ 10^160 (far beyond i128!)
    let scale40 = BigInt::pow10(40).to_dec_string();
    let raw_map21 = format!(
        "{{\"support\":[{{\"p\":[\"1\",\"2\"],\"y\":[\"-1\",\"{}\"],\"d\":[\"-1\",\"{}\"]}},{{\"p\":[\"1\",\"2\"],\"y\":[\"1\",\"{}\"],\"d\":[\"1\",\"{}\"]}}]}}",
        scale40, scale40, scale40, scale40
    );
    let map_in = parse_json(&raw_map21).unwrap();
    let map_out = eval_operation(
        "map21_nonlinear_finite_law_variance",
        map_in.as_object().unwrap(),
    )
    .unwrap();
    let map_obj = map_out.as_object().unwrap();
    let var_pair = map_obj["output_variance"].as_array().unwrap();
    let var_den = var_pair[1].as_str().unwrap();
    assert!(
        var_den.len() > 120,
        "expected >120-digit denominator beyond i128, got {} digits",
        var_den.len()
    );
    assert_eq!(
        map_obj["linearized_variance_diagnostic"],
        JsonValue::Array(vec![
            JsonValue::Str("0".to_string()),
            JsonValue::Str("1".to_string()),
        ])
    );
}

#[test]
fn test_90_tick_exact_cycle_shedding_against_retained_csv() {
    let csv_path = repo_root().join("wavelet_shedding_simulation.csv");
    let raw = fs::read_to_string(&csv_path).expect("read wavelet_shedding_simulation.csv");
    let mut lines = raw.lines();
    let header = lines.next().expect("header").trim_end_matches('\r');
    assert_eq!(
        header,
        "tick,lead,lag,span,compatibility,padar_burden,shed_excess,outward_shedding,local_reclosure,state"
    );

    let eta = BigRat::from_i64_pair(41, 50).unwrap();
    let gamma = BigRat::from_i64_pair(11, 20).unwrap();
    let lam = BigRat::from_i64_pair(19, 50).unwrap();
    let tol = BigRat::new(BigInt::one(), BigInt::pow10(12)).unwrap();

    let mut tick_inputs: Vec<CycleSheddingTickInput> = Vec::with_capacity(90);
    let mut csv_prev = BigRat::zero();
    let mut max_span = BigRat::zero();
    let mut max_burden = BigRat::zero();
    let mut max_excess = BigRat::zero();
    let mut total_outward = BigRat::zero();
    let mut total_local = BigRat::zero();

    for (idx, line) in lines.enumerate() {
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        let cols: Vec<&str> = trimmed.split(',').collect();
        assert_eq!(cols.len(), 10, "row {} column count", idx);
        assert_eq!(cols[0], idx.to_string());
        assert_eq!(cols[9], "open");

        let lead = parse_printed_rational(cols[1], false, false).unwrap();
        let lag = parse_printed_rational(cols[2], false, false).unwrap();
        let rec_span = parse_printed_rational(cols[3], false, false).unwrap();
        let comp = parse_printed_rational(cols[4], false, false).unwrap();
        let rec_burden = parse_printed_rational(cols[5], false, false).unwrap();
        let rec_excess = parse_printed_rational(cols[6], false, false).unwrap();
        let rec_out = parse_printed_rational(cols[7], false, false).unwrap();
        let rec_loc = parse_printed_rational(cols[8], false, false).unwrap();

        let step = cycle_shedding_step_exact(&csv_prev, &lead, &lag, &comp, &eta, &gamma, &lam);
        assert!(exact_isclose(&rec_span, &step.span, &tol, None).unwrap());
        assert!(exact_isclose(&rec_burden, &step.padar_burden, &tol, None).unwrap());
        assert!(exact_isclose(&rec_excess, &step.shed_excess, &tol, None).unwrap());
        assert!(exact_isclose(&rec_out, &step.outward_shedding, &tol, None).unwrap());
        assert!(exact_isclose(&rec_loc, &step.local_reclosure, &tol, None).unwrap());

        if rec_span > max_span {
            max_span = rec_span;
        }
        if rec_burden > max_burden {
            max_burden = rec_burden.clone();
        }
        if rec_excess > max_excess {
            max_excess = rec_excess;
        }
        total_outward = &total_outward + &rec_out;
        total_local = &total_local + &rec_loc;
        csv_prev = rec_burden;

        tick_inputs.push(CycleSheddingTickInput {
            lead,
            lag,
            compatibility: comp,
        });
    }
    assert_eq!(tick_inputs.len(), 90);

    // Verify full 90-tick chained exact BigRat trace without rounding intermediate padar_burden.
    let trace = cycle_shedding_trace(&BigRat::zero(), &tick_inputs, &eta, &gamma, &lam);
    assert_eq!(trace.len(), 90);
    let max_den_digits = trace
        .iter()
        .map(|s| s.padar_burden.den().to_dec_string().len())
        .max()
        .unwrap_or(0);
    assert!(
        max_den_digits > 40,
        "chained 90-tick exact BigRat denominators must grow beyond i128, got {} digits",
        max_den_digits
    );
    // Chained exact trace remains consistent with retained summary fixed displays at 3dp.
    let chained_out: BigRat = trace
        .iter()
        .fold(BigRat::zero(), |acc, s| &acc + &s.outward_shedding);
    let chained_loc: BigRat = trace
        .iter()
        .fold(BigRat::zero(), |acc, s| &acc + &s.local_reclosure);
    assert_eq!(
        format_fixed(&chained_out, 3).unwrap(),
        format_fixed(&total_outward, 3).unwrap()
    );
    assert_eq!(
        format_fixed(&chained_loc, 3).unwrap(),
        format_fixed(&total_local, 3).unwrap()
    );
}

#[test]
fn test_policy_negative_controls_in_isolated_copy() {
    let tmp = TempDirGuard::new("policy_neg");
    copy_crate_sources(&crate_root(), tmp.path());
    assert_eq!(audit_crate_tree(tmp.path()).unwrap().status, "PASS");

    // 1. Inject float literal
    let probe = tmp.path().join("src/probe.rs");
    fs::write(&probe, "pub fn bad() { let _x = 0.5; }\n").unwrap();
    let a = audit_crate_tree(tmp.path()).unwrap();
    assert_eq!(a.status, "FAIL");
    assert!(a.violations.iter().any(|v| v.rule == "forbidden_float_literal"));
    fs::remove_file(&probe).unwrap();

    // 2. Inject unsafe block
    fs::write(&probe, "pub fn bad() { unsafe {} }\n").unwrap();
    let a = audit_crate_tree(tmp.path()).unwrap();
    assert_eq!(a.status, "FAIL");
    assert!(a.violations.iter().any(|v| v.rule == "forbidden_unsafe"));
    fs::remove_file(&probe).unwrap();

    // 3. Inject forbidden .json file
    let bad_json = tmp.path().join("stray.json");
    fs::write(&bad_json, "{}\n").unwrap();
    let a = audit_crate_tree(tmp.path()).unwrap();
    assert_eq!(a.status, "FAIL");
    assert_eq!(a.json_files_under_crate, 1);
    fs::remove_file(&bad_json).unwrap();

    // 4. Inject experimental token dynamically
    let exp_tok = format!("{}-{}", "aod", "dec");
    fs::write(&probe, format!("// {}\n", exp_tok)).unwrap();
    let a = audit_crate_tree(tmp.path()).unwrap();
    assert_eq!(a.status, "FAIL");
    assert!(a
        .violations
        .iter()
        .any(|v| v.rule == "forbidden_experimental_token"));
    fs::remove_file(&probe).unwrap();

    // 5. Inject external dependency into Cargo.toml
    let manifest_path = tmp.path().join("Cargo.toml");
    let orig_manifest = fs::read_to_string(&manifest_path).unwrap();
    fs::write(&manifest_path, format!("{}\nserde = \"1\"\n", orig_manifest)).unwrap();
    let a = audit_crate_tree(tmp.path()).unwrap();
    assert_eq!(a.status, "FAIL");
    assert!(a.violations.iter().any(|v| v.rule == "forbidden_dependency"));
    fs::write(&manifest_path, orig_manifest).unwrap();

    // Restored clean copy passes again
    assert_eq!(audit_crate_tree(tmp.path()).unwrap().status, "PASS");
}

#[test]
fn test_cli_report_and_unsafe_path_rejection() {
    let bin = env!("CARGO_BIN_EXE_aod-core");
    let root = repo_root();
    let tmp = TempDirGuard::new("cli");
    let out_report = tmp.path().join("report.json");

    let ok = Command::new(bin)
        .args([
            "--verify-vectors",
            "--check-zero-float",
            "--repo-root",
            root.to_str().unwrap(),
            "--report",
            out_report.to_str().unwrap(),
        ])
        .output()
        .expect("run aod-core");
    assert_eq!(
        ok.status.code(),
        Some(0),
        "stderr: {}",
        String::from_utf8_lossy(&ok.stderr)
    );
    let body = fs::read_to_string(&out_report).expect("read report");
    let parsed = parse_json(&body).expect("zero-float parse report");
    let obj = parsed.as_object().unwrap();
    assert_eq!(obj["schema"], JsonValue::Str("aod.s4.rust.report.v1".to_string()));
    assert_eq!(obj["overall_status"], JsonValue::Str("PASS".to_string()));

    // Unsafe --report inside distributable repo source dir must exit 2 and NOT create file.
    let unsafe_target = root.join("manual/illegal_s4_report.json");
    let bad = Command::new(bin)
        .args([
            "--verify-vectors",
            "--repo-root",
            root.to_str().unwrap(),
            "--report",
            unsafe_target.to_str().unwrap(),
        ])
        .output()
        .expect("run aod-core unsafe");
    assert_eq!(bad.status.code(), Some(2));
    assert!(!unsafe_target.exists());

    // Reject trailing `/.`, `/`, and normalized symlink targets with exit 2 without touching target.
    #[cfg(unix)]
    {
        use std::os::unix::fs::symlink;
        let real_outside = tmp.path().join("real_outside.json");
        let sym_target = tmp.path().join("sym_target");
        symlink(&real_outside, &sym_target).expect("create symlink");
        let sub_dir = tmp.path().join("sub");
        fs::create_dir_all(&sub_dir).expect("mkdir sub");

        let bypass_probes = [
            format!("{}/.", sym_target.to_str().unwrap()),
            format!("{}/", sym_target.to_str().unwrap()),
            format!("{}/../sym_target", sub_dir.to_str().unwrap()),
        ];
        for probe in &bypass_probes {
            let res = Command::new(bin)
                .args([
                    "--verify-vectors",
                    "--repo-root",
                    root.to_str().unwrap(),
                    "--report",
                    probe.as_str(),
                ])
                .output()
                .expect("run aod-core symlink probe");
            assert_eq!(res.status.code(), Some(2), "expected exit 2 for {}", probe);
        }
        assert!(!real_outside.exists(), "symlink target must remain untouched");

        // Symlinked crate_root must be rejected cleanly by audit_crate_tree.
        let sym_crate = tmp.path().join("sym_crate");
        symlink(crate_root(), &sym_crate).expect("symlink crate_root");
        assert!(matches!(
            audit_crate_tree(&sym_crate),
            Err(CoreError::UnsafePath(_))
        ));
    }

    // CLI rejects invalid JSON float via --eval-op with exit 1
    let bad_float = Command::new(bin)
        .args([
            "--eval-op",
            "closure_wave_rd_rcd",
            "--input-json",
            "{\"p\": 1.5}",
        ])
        .output()
        .expect("run aod-core float");
    assert_eq!(bad_float.status.code(), Some(1));
    let _ = CoreError::FloatLiteral(String::new());
}

fn populate_bound_repo_copy(src_root: &Path, dst_root: &Path, include_crate: bool) {
    let (_, rc_rows) = load_vector_file(src_root, RATIONAL_CORE_REL).expect("load rc");
    let (_, sd_rows) = load_vector_file(src_root, SYMBOLIC_DISPLAY_REL).expect("load sd");
    for rel in [RATIONAL_CORE_REL, SYMBOLIC_DISPLAY_REL, "typst/main.typ"] {
        let from = src_root.join(rel);
        let to = dst_root.join(rel);
        if let Some(p) = to.parent() {
            fs::create_dir_all(p).expect("mkdir parent");
        }
        fs::copy(&from, &to).expect("copy core file");
    }
    for rec in rc_rows.iter().chain(sd_rows.iter()) {
        let binding = rec["source_binding"].as_str().expect("source_binding");
        for comp in binding.split(';') {
            let rel_path = comp.split('#').next().unwrap_or(comp);
            let from = src_root.join(rel_path);
            let to = dst_root.join(rel_path);
            if let Some(p) = to.parent() {
                fs::create_dir_all(p).expect("mkdir bound parent");
            }
            if !to.exists() {
                fs::copy(&from, &to).expect("copy bound source file");
            }
        }
    }
    if include_crate {
        copy_crate_sources(
            &src_root.join("crates/aod-core"),
            &dst_root.join("crates/aod-core"),
        );
    }
}

fn write_jsonl_records(path: &Path, records: &[BTreeMap<String, JsonValue>]) {
    let mut out = String::new();
    for rec in records {
        let single_line = to_canonical_json_pretty(&JsonValue::Object(rec.clone()))
            .lines()
            .map(str::trim)
            .collect::<Vec<_>>()
            .join("");
        out.push_str(&single_line);
        out.push('\n');
    }
    fs::write(path, out).expect("write jsonl");
}

#[test]
fn test_s4_f1_external_hardlink_leaves_protected_source_untouched_and_overwrite_works() {
    let bin = env!("CARGO_BIN_EXE_aod-core");
    let tmp = TempDirGuard::new("s4_f1_hardlink");
    let detached_repo = tmp.path().join("detached_repo");
    populate_bound_repo_copy(&repo_root(), &detached_repo, true);

    let protected_main = detached_repo.join("typst/main.typ");
    let orig_bytes = fs::read(&protected_main).expect("read typst/main.typ");
    let orig_sha = sha256_hex(&orig_bytes);

    let ext_dir = tmp.path().join("external_out");
    fs::create_dir_all(&ext_dir).expect("mkdir ext");
    let ext_report = ext_dir.join("report.json");
    fs::hard_link(&protected_main, &ext_report).expect("create external hard link");

    #[cfg(unix)]
    let orig_ino = {
        use std::os::unix::fs::MetadataExt;
        let meta_src = fs::symlink_metadata(&protected_main).expect("stat src");
        let meta_ext = fs::symlink_metadata(&ext_report).expect("stat ext");
        assert_eq!(meta_src.ino(), meta_ext.ino());
        assert_eq!(meta_src.nlink(), 2);
        meta_src.ino()
    };

    let run1 = Command::new(bin)
        .args([
            "--verify-vectors",
            "--check-zero-float",
            "--repo-root",
            detached_repo.to_str().unwrap(),
            "--report",
            ext_report.to_str().unwrap(),
        ])
        .output()
        .expect("run aod-core hardlink");
    assert_eq!(
        run1.status.code(),
        Some(0),
        "stderr: {}",
        String::from_utf8_lossy(&run1.stderr)
    );

    // Protected source file must be 100% untouched on original inode with nlink == 1
    let after_bytes = fs::read(&protected_main).expect("read typst/main.typ after");
    assert_eq!(after_bytes, orig_bytes);
    assert_eq!(sha256_hex(&after_bytes), orig_sha);

    let rep1_bytes = fs::read(&ext_report).expect("read report 1");
    let rep1_parsed = parse_json(&String::from_utf8(rep1_bytes.clone()).expect("utf8"))
        .expect("parse report 1");
    assert_eq!(
        rep1_parsed.as_object().unwrap()["overall_status"],
        JsonValue::Str("PASS".to_string())
    );

    #[cfg(unix)]
    {
        use std::os::unix::fs::MetadataExt;
        let meta_src = fs::symlink_metadata(&protected_main).expect("stat src after");
        let meta_ext = fs::symlink_metadata(&ext_report).expect("stat ext after");
        assert_eq!(meta_src.ino(), orig_ino, "protected source inode changed");
        assert_eq!(meta_src.nlink(), 1, "protected source link count must drop back to 1");
        assert_ne!(meta_ext.ino(), orig_ino, "report must be installed on a new inode");
        assert_eq!(meta_ext.nlink(), 1);
    }

    // No stray temporary files left behind in external_out
    let leftovers: Vec<String> = fs::read_dir(&ext_dir)
        .expect("read ext_dir")
        .map(|e| e.unwrap().file_name().to_string_lossy().into_owned())
        .filter(|name| name.starts_with(".aod-core-tmp-"))
        .collect();
    assert!(leftovers.is_empty(), "leftover tmp files: {:?}", leftovers);

    // Ordinary repeated overwrite to the same report path succeeds with byte-identical output
    let run2 = Command::new(bin)
        .args([
            "--verify-vectors",
            "--check-zero-float",
            "--repo-root",
            detached_repo.to_str().unwrap(),
            "--report",
            ext_report.to_str().unwrap(),
        ])
        .output()
        .expect("run aod-core overwrite");
    assert_eq!(
        run2.status.code(),
        Some(0),
        "stderr: {}",
        String::from_utf8_lossy(&run2.stderr)
    );
    assert_eq!(fs::read(&ext_report).expect("read report 2"), rep1_bytes);
}

#[test]
fn test_s2_f3_source_binding_negative_regressions_and_sanitized_hostile_report() {
    let root = repo_root();

    // Live repo negative controls covering all 5 selector forms
    let bad_live_bindings = [
        "manual/data/does_not_exist.csv",
        "typst/sections/04_cut_running_fractal_tesseract.typ#eq:atomic-h1",
        "typst/sections/05_curl_closure_duon_current.typ#eq:afc-stokes-used",
        "typst/sections/06_field.typ#eq:nonexistent-label",
        "manual/data/derived/sparc_five_galaxy_per_bin.csv#row00",
        "manual/data/derived/sparc_five_galaxy_per_bin.csv#row078_NGC3198",
        "manual/data/derived/sparc_five_galaxy_per_bin.csv#row99999",
        "manual/data/derived/sparc_five_galaxy_per_bin.csv#NONEXISTENT_GALAXY",
        "manual/scripts/aod_awareness.py#nonexistent_func",
        "manual/scripts/generate_cycle_shedding_fixture.py#L1-999999",
        "manual/scripts/generate_cycle_shedding_fixture.py#L01-10",
        "manual/data/mapping_error/mapping_error.json#original_historical_laws.cases.MISSING",
        "manual/data/higgs/higgs_trace_score_formula.md#sec1",
        "manual/data/dec/dec_one_node_ledger_example.csv#",
        "manual/data/dec/dec_one_node_ledger_example.csv;",
        "/etc/passwd",
        "../typst/main.typ",
        "typst\\main.typ",
    ];
    for binding in bad_live_bindings {
        assert!(
            validate_source_binding(&root, binding).is_err(),
            "expected validate_source_binding to reject {:?}",
            binding
        );
    }

    // Synthetic Typst traps (inline raw, fenced raw, #ref, #link, symlinked bound file)
    let tmp = TempDirGuard::new("s2_f3_traps");
    let fake_root = tmp.path().join("repo");
    fs::create_dir_all(fake_root.join("typst")).expect("mkdir typst");
    fs::write(
        fake_root.join("typst/traps.typ"),
        "// <eq:comment>\n\
         /* nested /* <eq:block> */ */\n\
         inline `<eq:inline-raw>` text\n\
         ```typ\n<eq:fenced-raw>\n```\n\
         #ref(<eq:ref-only>)\n\
         #link(<eq:link-only>)\n\
         #cite(<eq:cite-only>)\n\
         #query(<eq:query-only>)\n\
         #selector(<eq:selector-only>)\n\
         $ x = 1 $ <eq:real-anchor>\n",
    )
    .expect("write traps.typ");

    assert!(validate_source_binding(&fake_root, "typst/traps.typ#eq:real-anchor").is_ok());
    for trap in [
        "typst/traps.typ#eq:comment",
        "typst/traps.typ#eq:block",
        "typst/traps.typ#eq:inline-raw",
        "typst/traps.typ#eq:fenced-raw",
        "typst/traps.typ#eq:ref-only",
        "typst/traps.typ#eq:link-only",
        "typst/traps.typ#eq:cite-only",
        "typst/traps.typ#eq:query-only",
        "typst/traps.typ#eq:selector-only",
    ] {
        assert!(
            validate_source_binding(&fake_root, trap).is_err(),
            "Typst trap {:?} should be rejected",
            trap
        );
    }

    #[cfg(unix)]
    {
        use std::os::unix::fs::symlink;
        let outside_file = tmp.path().join("outside.csv");
        fs::write(&outside_file, "a,b\n1,2\n").expect("write outside");
        symlink(&outside_file, fake_root.join("sym.csv")).expect("symlink bound file");
        assert!(matches!(
            validate_source_binding(&fake_root, "sym.csv"),
            Err(CoreError::UnsafePath(_))
        ));
    }

    // End-to-end CLI test: hostile "/etc/passwd" source_binding produces sanitized portable FAIL report
    let hostile_repo = tmp.path().join("hostile_repo");
    populate_bound_repo_copy(&root, &hostile_repo, false);
    let (_, mut rc_rows) = load_vector_file(&hostile_repo, RATIONAL_CORE_REL).expect("load rc");
    rc_rows[0].insert(
        "source_binding".to_string(),
        JsonValue::Str("/etc/passwd".to_string()),
    );
    write_jsonl_records(&hostile_repo.join(RATIONAL_CORE_REL), &rc_rows);

    let fail_report = tmp.path().join("hostile_fail.json");
    let bin = env!("CARGO_BIN_EXE_aod-core");
    let out = Command::new(bin)
        .args([
            "--verify-vectors",
            "--repo-root",
            hostile_repo.to_str().unwrap(),
            "--report",
            fail_report.to_str().unwrap(),
        ])
        .output()
        .expect("run aod-core hostile");
    assert_eq!(out.status.code(), Some(1));
    let body = fs::read_to_string(&fail_report).expect("read hostile fail report");
    assert!(
        !body.contains("/etc/passwd"),
        "hostile absolute path leaked in report: {}",
        body
    );
    let parsed = parse_json(&body).expect("parse hostile report");
    validate_portable_report(&parsed, "$").expect("portable report guard");
    let vv = parsed.as_object().unwrap()["vectors_verification"]
        .as_object()
        .unwrap();
    assert_eq!(vv["status"], JsonValue::Str("FAIL".to_string()));
    assert_eq!(vv["failed_vectors"], JsonValue::Int(BigInt::from_usize(1)));
}

#[test]
fn test_s2_f2_boolean_int_type_substitutions_rejected() {
    let root = repo_root();
    let (_, rc_rows) = load_vector_file(&root, RATIONAL_CORE_REL).expect("load rc");

    // 1. RC-005: hamming_distance 1 -> true
    let mut rc005 = rc_rows[4].clone();
    assert_eq!(rc005["case_id"], JsonValue::Str("RC-005".to_string()));
    if let Some(JsonValue::Object(exp)) = rc005.get_mut("expected_outcome") {
        if let Some(JsonValue::Object(ev)) = exp.get_mut("exact_value") {
            ev.insert("hamming_distance".to_string(), JsonValue::Bool(true));
        }
    }
    assert!(verify_single_vector(&rc005).is_err());
    assert!(verify_single_vector_with_root(&rc005, &root).is_err());

    // 2. RC-009: selected_slot 0 -> false
    let mut rc009 = rc_rows[8].clone();
    assert_eq!(rc009["case_id"], JsonValue::Str("RC-009".to_string()));
    if let Some(JsonValue::Object(exp)) = rc009.get_mut("expected_outcome") {
        if let Some(JsonValue::Object(ev)) = exp.get_mut("exact_value") {
            ev.insert("selected_slot".to_string(), JsonValue::Bool(false));
        }
    }
    assert!(verify_single_vector(&rc009).is_err());
    assert!(verify_single_vector_with_root(&rc009, &root).is_err());

    // 3. RC-010: no_delay_stable_at_one true -> 1
    let mut rc010 = rc_rows[9].clone();
    assert_eq!(rc010["case_id"], JsonValue::Str("RC-010".to_string()));
    if let Some(JsonValue::Object(exp)) = rc010.get_mut("expected_outcome") {
        if let Some(JsonValue::Object(ev)) = exp.get_mut("exact_value") {
            ev.insert(
                "no_delay_stable_at_one".to_string(),
                JsonValue::Int(BigInt::one()),
            );
        }
    }
    assert!(verify_single_vector(&rc010).is_err());
    assert!(verify_single_vector_with_root(&rc010, &root).is_err());

    // End-to-end verify_all_vectors rejects all 3 in detached copy
    let tmp = TempDirGuard::new("s2_f2_bool_int");
    let detached = tmp.path().join("repo");
    populate_bound_repo_copy(&root, &detached, false);
    let mut mutated = rc_rows;
    mutated[4] = rc005;
    mutated[8] = rc009;
    mutated[9] = rc010;
    write_jsonl_records(&detached.join(RATIONAL_CORE_REL), &mutated);

    let res = verify_all_vectors(&detached).expect("verify_all_vectors");
    assert_eq!(res.status, "FAIL");
    assert_eq!(res.failed_vectors, 3);
    let failed_ids: Vec<&str> = res.failures.iter().map(|f| f.case_id.as_str()).collect();
    assert_eq!(failed_ids, vec!["RC-005", "RC-009", "RC-010"]);
}

#[test]
fn test_rc045_ternary_swar_and_trit_ratio_integration() {
    let root = repo_root();
    let (_, rc_rows) = load_vector_file(&root, RATIONAL_CORE_REL).expect("load rc");
    assert_eq!(rc_rows.len(), 52);
    let rc045 = &rc_rows[44];
    assert_eq!(rc045["case_id"], JsonValue::Str("RC-045".to_string()));
    assert_eq!(
        rc045["operation"],
        JsonValue::Str("ternary_swar_and_trit_ratio".to_string())
    );
    verify_single_vector_with_root(rc045, &root).expect("RC-045 must verify cleanly");

    let inputs = rc045["inputs"].as_object().expect("RC-045 inputs");
    let out = eval_operation("ternary_swar_and_trit_ratio", inputs).expect("eval RC-045");
    let obj = out.as_object().expect("RC-045 output object");
    let swar = obj["swar"].as_object().expect("swar object");
    assert_eq!(swar["neg_symbols"], JsonValue::Str("H-0+000H+-".to_string()));
    assert_eq!(swar["hinge_preserved_under_neg"], JsonValue::Bool(true));
    assert_eq!(
        swar["burned_keep_single_symbols"],
        JsonValue::Str("H+0-0H-+".to_string())
    );

    let barrier = obj["barrier_add"].as_object().expect("barrier_add object");
    assert_eq!(
        barrier["result_symbols"],
        JsonValue::Str("+-H+0H0-".to_string())
    );
    assert_eq!(barrier["had_blocked_carry"], JsonValue::Bool(true));

    let big_w = obj["big_word"].as_object().expect("big_word object");
    assert_eq!(big_w["gcd"], JsonValue::Str("297".to_string()));
    assert_eq!(big_w["divmod_q"], JsonValue::Str("-10".to_string()));
    assert_eq!(big_w["divmod_r"], JsonValue::Str("-5643".to_string()));

    let tr = obj["trit_ratio"].as_object().expect("trit_ratio object");
    assert_eq!(
        tr["add_pair"],
        JsonValue::Array(vec![
            JsonValue::Str("17".to_string()),
            JsonValue::Str("42".to_string())
        ])
    );
    assert_eq!(
        tr["div_pair"],
        JsonValue::Array(vec![
            JsonValue::Str("-28".to_string()),
            JsonValue::Str("45".to_string())
        ])
    );
    assert_eq!(tr["value_eq_cleared"], JsonValue::Bool(true));
    assert_eq!(tr["structural_eq_cleared"], JsonValue::Bool(false));
}

#[test]
fn test_rc046_dec_fractal_shell_wavelet_atlas_integration() {
    let root = repo_root();
    let (_, rc_rows) = load_vector_file(&root, RATIONAL_CORE_REL).expect("load rc");
    assert_eq!(rc_rows.len(), 52);
    let rc046 = &rc_rows[45];
    assert_eq!(rc046["case_id"], JsonValue::Str("RC-046".to_string()));
    assert_eq!(
        rc046["operation"],
        JsonValue::Str("dec_fractal_shell_wavelet_atlas".to_string())
    );
    verify_single_vector_with_root(rc046, &root).expect("RC-046 must verify cleanly");

    let inputs = rc046["inputs"].as_object().expect("RC-046 inputs");
    let out = eval_operation("dec_fractal_shell_wavelet_atlas", inputs).expect("eval RC-046");
    let obj = out.as_object().expect("RC-046 output object");
    assert_eq!(
        obj["q4_antipode_arrival"],
        JsonValue::Array(vec![JsonValue::Str("2".to_string()), JsonValue::Str("9".to_string())])
    );
    assert_eq!(
        obj["deuterium_counter_chiral_beat"],
        JsonValue::Array(vec![JsonValue::Str("137".to_string()), JsonValue::Str("76".to_string())])
    );
    assert_eq!(obj["invalid_1_1_1_rejected"], JsonValue::Bool(true));
    assert_eq!(
        obj["coord0_hold_gate"],
        JsonValue::Str("HOLD_UNCALIBRATED_Q4_SPIN_MULTIPLET_MAP".to_string())
    );

    // Lawful Dimon-bearing Main App. B count-basis form `1:0:1::6` is accepted.
    let mut dimon_inputs = inputs.clone();
    dimon_inputs.insert(
        "invalid_support_spec".to_string(),
        JsonValue::Str("1:0:1::6".to_string()),
    );
    assert!(eval_operation("dec_fractal_shell_wavelet_atlas", &dimon_inputs).is_ok());

    // Malformed / unlawful support strings fail closed.
    for bad in ["1:1:1", "0:0:0::6", "1:1:0::5", "-1:0:0::6"] {
        let mut bad_inputs = inputs.clone();
        bad_inputs.insert(
            "invalid_support_spec".to_string(),
            JsonValue::Str(bad.to_string()),
        );
        assert!(
            eval_operation("dec_fractal_shell_wavelet_atlas", &bad_inputs).is_err(),
            "expected support spec {bad:?} to fail closed"
        );
    }
}

#[test]
fn test_derived_tau_rotor_and_conflicting_slot_rejection() {
    let tau_in = parse_json(r#"{"lead_lag":8,"window_duons":3}"#).expect("parse tau_in");
    let tau_out = eval_operation("sadar_pp_tau_five_boundary", tau_in.as_object().unwrap())
        .expect("eval sadar_pp_tau_five_boundary");
    let tobj = tau_out.as_object().unwrap();

    let sterile = tobj["sterile_control"].as_object().unwrap();
    assert_eq!(sterile["coupled"], JsonValue::Bool(false));

    let live = tobj["live_cavity"].as_object().unwrap();
    assert_eq!(live["coupled"], JsonValue::Bool(true));
    assert_eq!(live["raw_cuts"], JsonValue::Int(BigInt::from_i64(28)));
    assert_eq!(live["quotient_cuts"], JsonValue::Int(BigInt::from_i64(11)));
    assert_eq!(live["dwell_burned"], JsonValue::Int(BigInt::from_i64(17)));
    assert_eq!(live["readonly_sensor_invariant"], JsonValue::Bool(true));

    assert_eq!(
        tobj["partition_2500_numerators"],
        JsonValue::Array(vec![
            JsonValue::Int(BigInt::from_i64(650)),
            JsonValue::Int(BigInt::from_i64(703)),
            JsonValue::Int(BigInt::from_i64(1147)),
        ])
    );
    assert_eq!(
        tobj["endo_retained_fraction"],
        JsonValue::Array(vec![
            JsonValue::Str("13".to_string()),
            JsonValue::Str("50".to_string()),
        ])
    );
    assert_eq!(
        tobj["exo_outward_fraction"],
        JsonValue::Array(vec![
            JsonValue::Str("37".to_string()),
            JsonValue::Str("50".to_string()),
        ])
    );
    assert_eq!(
        tobj["visible_conditional_exo"],
        JsonValue::Array(vec![
            JsonValue::Str("19".to_string()),
            JsonValue::Str("50".to_string()),
        ])
    );
    assert_eq!(
        tobj["miss_tau_conditional_exo"],
        JsonValue::Array(vec![
            JsonValue::Str("31".to_string()),
            JsonValue::Str("50".to_string()),
        ])
    );

    // Negative control: conflicting legacy slot override must be rejected with ValueError
    let bad_endo = parse_json(r#"{"lead_lag":8,"window_duons":3,"shed_endo_slots":12}"#)
        .expect("parse bad_endo");
    let err_endo = eval_operation("sadar_pp_tau_five_boundary", bad_endo.as_object().unwrap());
    assert!(
        matches!(err_endo, Err(CoreError::ValueError(_))),
        "expected CoreError::ValueError for conflicting shed_endo_slots=12, got {:?}",
        err_endo
    );

    let bad_miss = parse_json(r#"{"lead_lag":8,"window_duons":3,"sensor_missing_slots":30}"#)
        .expect("parse bad_miss");
    let err_miss = eval_operation("sadar_pp_tau_five_boundary", bad_miss.as_object().unwrap());
    assert!(
        matches!(err_miss, Err(CoreError::ValueError(_))),
        "expected CoreError::ValueError for conflicting sensor_missing_slots=30, got {:?}",
        err_miss
    );
}

#[test]
fn test_rc030_genuine_c6_double_slit_enumerator() {
    let inputs = parse_json(
        r#"{"screen_half_span":5,"hexon_cap":6,"comparator_O":[8,11,19,59,79,95,80,58,21,10,8]}"#,
    )
    .expect("parse RC-030 inputs");
    let out = eval_operation(
        "frg_dimonhexon_double_slit_ring",
        inputs.as_object().unwrap(),
    )
    .expect("eval RC-030");
    let obj = out.as_object().unwrap();

    let to_i64_arr = |vals: &[i64]| -> JsonValue {
        JsonValue::Array(
            vals.iter()
                .map(|&v| JsonValue::Int(BigInt::from_i64(v)))
                .collect(),
        )
    };

    assert_eq!(
        obj["S_k"],
        to_i64_arr(&[4, 9, 16, 25, 31, 35, 31, 25, 16, 9, 4])
    );
    assert_eq!(
        obj["T0_k"],
        to_i64_arr(&[8, 18, 32, 50, 62, 70, 62, 50, 32, 18, 8])
    );
    assert_eq!(
        obj["C_cross_k"],
        to_i64_arr(&[0, -8, -12, 8, 18, 26, 18, 8, -12, -8, 0])
    );
    assert_eq!(
        obj["T_cross_k"],
        to_i64_arr(&[8, 10, 20, 58, 80, 96, 80, 58, 20, 10, 8])
    );
    assert_eq!(
        obj["Delta_Z_k"],
        to_i64_arr(&[0, -1, 1, -1, 1, 1, 0, 0, -1, 0, 0])
    );
    assert_eq!(obj["sum_T0"], JsonValue::Int(BigInt::from_i64(410)));
    assert_eq!(obj["sum_C_cross"], JsonValue::Int(BigInt::from_i64(38)));
    assert_eq!(obj["sum_T_cross"], JsonValue::Int(BigInt::from_i64(448)));
    assert_eq!(obj["sum_Delta_Z"], JsonValue::Int(BigInt::from_i64(0)));
    assert_eq!(obj["sum_m_k"], JsonValue::Int(BigInt::from_i64(6)));

    // Static check: no hardcoded lookup tables in sadar_sim.rs
    let sim_src =
        fs::read_to_string(crate_root().join("src/sadar_sim.rs")).expect("read sadar_sim.rs");
    assert!(
        !sim_src.contains("cross_map"),
        "sadar_sim.rs must not contain hardcoded cross_map"
    );
    assert!(
        !sim_src.contains("sat_clip"),
        "sadar_sim.rs must not contain hardcoded sat_clip"
    );
}

#[test]
fn test_sd008_declared_g0_sparc_exact() {
    // 1. Synthetic declared G0 bins: negative V_gas uses |V_gas| and V_gas^2, zero V_obs is skipped.
    // Bin 1: r=2, V_obs=10, V_gas=-3, V_disk=4, V_bul=0 => U_obs=100, U_bar=17, U_AO=129, err=29/100
    // Bin 2: V_obs=0 => skipped
    // Bin 3: r=1, V_obs=10, V_gas=0, V_disk=0, V_bul=10 => U_obs=100, U_bar=70, U_AO=150, err=50/100
    // MAPE = 100 * ((29/100 + 50/100) / 2) = 79/2 = 39.50000000
    let syn_neg = parse_json(
        r#"{"bins":[
            {"r_kpc":"2","V_obs":"10","V_gas":"-3","V_disk":"4","V_bul":"0"},
            {"r_kpc":"5","V_obs":"0","V_gas":"-5","V_disk":"2","V_bul":"10"},
            {"r_kpc":"1","V_obs":"10","V_gas":"0","V_disk":"0","V_bul":"10"}
        ]}"#,
    )
    .expect("parse syn_neg");
    let out_neg = eval_operation("sparc_pooled_primary_exact", syn_neg.as_object().unwrap())
        .expect("eval syn_neg");
    let obj_neg = out_neg.as_object().unwrap();
    assert_eq!(obj_neg["N_total"], JsonValue::Int(BigInt::from_i64(3)));
    assert_eq!(obj_neg["N_scored"], JsonValue::Int(BigInt::from_i64(2)));
    assert_eq!(
        obj_neg["MAPE_U_exact"],
        JsonValue::Array(vec![
            JsonValue::Str("79".to_string()),
            JsonValue::Str("2".to_string()),
        ])
    );
    assert_eq!(
        obj_neg["MAPE_U_8dp"],
        JsonValue::Str("39.50000000".to_string())
    );

    // Flipping V_gas sign (-3 -> +3) yields identical exact MAPE_U
    let syn_pos = parse_json(
        r#"{"bins":[
            {"r_kpc":"2","V_obs":"10","V_gas":"3","V_disk":"4","V_bul":"0"},
            {"r_kpc":"5","V_obs":"0","V_gas":"5","V_disk":"2","V_bul":"10"},
            {"r_kpc":"1","V_obs":"10","V_gas":"0","V_disk":"0","V_bul":"10"}
        ]}"#,
    )
    .expect("parse syn_pos");
    let out_pos = eval_operation("sparc_pooled_primary_exact", syn_pos.as_object().unwrap())
        .expect("eval syn_pos");
    assert_eq!(out_pos, out_neg);

    // All-zero V_obs bins must fail with ValueError
    let all_zero = parse_json(
        r#"{"bins":[{"r_kpc":"1","V_obs":"0","V_gas":"3","V_disk":"4","V_bul":"0"}]}"#,
    )
    .expect("parse all_zero");
    let err_zero = eval_operation("sparc_pooled_primary_exact", all_zero.as_object().unwrap());
    assert!(matches!(err_zero, Err(CoreError::ValueError(_))));

    // 2. Full 209-bin SD-008 golden vector check
    let root = repo_root();
    let (_, sd_rows) = load_vector_file(&root, SYMBOLIC_DISPLAY_REL).expect("load sd");
    let sd008 = sd_rows
        .iter()
        .find(|r| r.get("case_id") == Some(&JsonValue::Str("SD-008".to_string())))
        .expect("SD-008 present");
    verify_single_vector_with_root(sd008, &root).expect("SD-008 must verify cleanly");

    let out = eval_operation(
        "sparc_pooled_primary_exact",
        sd008["inputs"].as_object().unwrap(),
    )
    .expect("eval SD-008");
    let obj = out.as_object().unwrap();
    assert_eq!(obj["N_total"], JsonValue::Int(BigInt::from_i64(209)));
    assert_eq!(obj["N_scored"], JsonValue::Int(BigInt::from_i64(209)));
    assert_eq!(
        obj["MAPE_U_8dp"],
        JsonValue::Str("26.57055342".to_string())
    );
    let exact_pair = obj["MAPE_U_exact"].as_array().unwrap();
    assert_eq!(exact_pair.len(), 2);
    assert_eq!(exact_pair[0].as_str().unwrap().len(), 230);
    assert_eq!(exact_pair[1].as_str().unwrap().len(), 228);
    assert_eq!(
        obj["MAPE_U_exact"],
        sd008["expected_outcome"].as_object().unwrap()["exact_value"]
            .as_object()
            .unwrap()["MAPE_U_exact"]
    );
}

#[test]
fn test_rc035_4d_tesseract_pi_and_cellular_fold_chain_map() {
    use aod_core::manual_dec_ops::{
        eval_cellular_fold_chain_map, isqrt_ceil_bigint, isqrt_floor_bigint,
        tesseract_4d_orthant_counts, verify_q4_unit_cube, CellularFoldMetrics,
    };

    // 1. Q4 unit cube 81-cell enumeration & d^2 = 0 verification
    let (q4_counts, bsq_zero) = verify_q4_unit_cube().expect("verify_q4_unit_cube");
    assert_eq!(q4_counts, vec![16, 32, 24, 8, 1]);
    assert_eq!(bsq_zero, 1);

    // 2. Arbitrary-precision BigInt isqrt_floor / isqrt_ceil (including >u128 100-digit square)
    let ten50 = BigInt::pow10(50);
    let ten100 = &ten50 * &ten50;
    assert_eq!(isqrt_floor_bigint(&ten100).unwrap(), ten50);
    assert_eq!(isqrt_ceil_bigint(&ten100).unwrap(), ten50);
    let ten100_plus1 = &ten100 + &BigInt::one();
    assert_eq!(isqrt_floor_bigint(&ten100_plus1).unwrap(), ten50);
    assert_eq!(
        isqrt_ceil_bigint(&ten100_plus1).unwrap(),
        &ten50 + &BigInt::one()
    );
    assert!(isqrt_floor_bigint(&BigInt::from_i64(-1)).is_err());

    // 3. Cross-checked Route A == Route B orthant counts across all 6 dyadic levels
    let expected_counts: [(i64, (i64, i64, i64)); 6] = [
        (1, (0, 1, 1)),
        (2, (1, 15, 8)),
        (4, (32, 160, 51)),
        (8, (804, 1862, 341)),
        (16, (16_254, 24_804, 2_443)),
        (32, (290_244, 358_804, 18_358)),
    ];
    for &(n, exp) in &expected_counts {
        assert_eq!(tesseract_4d_orthant_counts(n).unwrap(), exp);
    }

    // 4. Genuine matrix-derived cellular fold chain-map evaluation + sign-flip negative control
    let fold = eval_cellular_fold_chain_map(false, true).expect("valid cellular fold chain map");
    assert_eq!(
        fold,
        CellularFoldMetrics {
            fold_occupied_area: 2,
            fold_image_area: 1,
            fold_retained_multiplicity: 2,
            fold_oriented_top_sum: 0,
            fold_seam_cancelled: 1,
            fold_surviving_boundary_edges: 3,
            chain_map_commutes: 1,
        }
    );
    assert!(matches!(
        eval_cellular_fold_chain_map(true, true),
        Err(CoreError::ValueError(_))
    ));
    let neg_fold = eval_cellular_fold_chain_map(true, false).expect("diagnostic sign-flip fold");
    assert_eq!(neg_fold.chain_map_commutes, 0);
    assert_eq!(neg_fold.fold_oriented_top_sum, 2);

    // 5. RC-035 golden vector verification & 4D B3_staircase (51) vs B3_tesseract_box (64)
    let root = repo_root();
    let (_, rc_rows) = load_vector_file(&root, RATIONAL_CORE_REL).expect("load rc");
    let rc035 = rc_rows
        .iter()
        .find(|r| r.get("case_id") == Some(&JsonValue::Str("RC-035".to_string())))
        .expect("RC-035 present");
    verify_single_vector_with_root(rc035, &root).expect("RC-035 must verify cleanly");

    let out = eval_operation(
        "dec_cell_measures_staircase_fold",
        rc035["inputs"].as_object().unwrap(),
    )
    .expect("eval RC-035");
    let obj = out.as_object().unwrap();
    assert_eq!(obj["axial_gap_positive"], JsonValue::Int(BigInt::one()));
    assert_eq!(obj["axial_4d_gap_positive"], JsonValue::Int(BigInt::one()));
    assert_eq!(obj["chain_map_commutes"], JsonValue::Int(BigInt::one()));
    assert_eq!(
        obj["fold_seam_cancelled"],
        JsonValue::Int(BigInt::from_i64(1))
    );
    assert_eq!(
        obj["fold_surviving_boundary_edges"],
        JsonValue::Int(BigInt::from_i64(3))
    );

    let t4 = obj["tesseract_4d"].as_array().unwrap();
    assert_eq!(t4.len(), 6);
    let r1 = t4[0].as_object().unwrap();
    assert_eq!(r1["pi_cross_lower"], JsonValue::Null);
    assert_eq!(r1["pi_cross_upper"], JsonValue::Null);
    let r4 = t4[2].as_object().unwrap();
    assert_eq!(
        r4["B3_staircase"],
        JsonValue::Array(vec![
            JsonValue::Str("51".to_string()),
            JsonValue::Str("1".to_string()),
        ])
    );
    assert_eq!(
        r4["B3_tesseract_box"],
        JsonValue::Int(BigInt::from_i64(64))
    );
    let r32 = t4[5].as_object().unwrap();
    assert_eq!(
        r32["pi_4d_lower"],
        JsonValue::Array(vec![
            JsonValue::Str("3047".to_string()),
            JsonValue::Str("1024".to_string()),
        ])
    );
    assert_eq!(
        r32["pi_4d_upper"],
        JsonValue::Array(vec![
            JsonValue::Str("3389".to_string()),
            JsonValue::Str("1024".to_string()),
        ])
    );

    // Static check: no hardcoded fold integer literals in manual_dec_ops.rs
    let dec_src = fs::read_to_string(crate_root().join("src/manual_dec_ops.rs"))
        .expect("read manual_dec_ops.rs");
    assert!(
        !dec_src.contains("out.insert(\"fold_occupied_area\".to_string(), int_json(2))"),
        "manual_dec_ops.rs must not hardcode fold_occupied_area literal 2"
    );
    assert!(
        !dec_src.contains("out.insert(\"fold_oriented_top_sum\".to_string(), int_json(0))"),
        "manual_dec_ops.rs must not hardcode fold_oriented_top_sum literal 0"
    );
}

#[test]
fn test_rc037_relational_time_trit_ratio_and_causal_intervention() {
    use aod_core::manual_dec_ops::{
        parse_trit_pair, step_cut40_causal_intervention, validate_causal_capacity_trace,
    };
    use aod_core::ternary::TritRatio;

    // 1. Golden vector RC-037 verification & all 28 output keys
    let root = repo_root();
    let (_, rc_rows) = load_vector_file(&root, RATIONAL_CORE_REL).expect("load rc");
    let rc037 = rc_rows
        .iter()
        .find(|r| r.get("case_id") == Some(&JsonValue::Str("RC-037".to_string())))
        .expect("RC-037 present");
    verify_single_vector_with_root(rc037, &root).expect("RC-037 must verify cleanly");

    let out = eval_operation(
        "dec_temporal_si_bridge_bounds",
        rc037["inputs"].as_object().unwrap(),
    )
    .expect("eval RC-037");
    let obj = out.as_object().unwrap();
    assert_eq!(obj.len(), 28);
    assert_eq!(obj["delta_bip_compared"], JsonValue::Int(BigInt::from_i64(3)));
    assert_eq!(obj["delta_bip_ref"], JsonValue::Int(BigInt::from_i64(2)));
    assert_eq!(obj["rcd_c_given_r"], JsonValue::Int(BigInt::from_i64(5)));
    assert_eq!(obj["rcd_r_given_c"], JsonValue::Int(BigInt::from_i64(7)));
    assert_eq!(
        obj["intervention_common_prefix_through"],
        JsonValue::Int(BigInt::from_i64(39))
    );
    assert_eq!(
        obj["intervention_first_divergent_cut"],
        JsonValue::Int(BigInt::from_i64(41))
    );
    assert_eq!(obj["intervention_disconnect_rejected"], JsonValue::Bool(true));
    assert_eq!(
        obj["intervention_ratio_before"],
        JsonValue::Array(vec![
            JsonValue::Str("6".to_string()),
            JsonValue::Str("5".to_string()),
        ])
    );
    assert_eq!(
        obj["intervention_ratio_after"],
        JsonValue::Array(vec![
            JsonValue::Str("2".to_string()),
            JsonValue::Str("5".to_string()),
        ])
    );
    assert_eq!(
        obj["observed_advance_ratio"],
        JsonValue::Array(vec![
            JsonValue::Str("7".to_string()),
            JsonValue::Str("17".to_string()),
        ])
    );
    assert_eq!(
        obj["observed_advance_clipped"],
        JsonValue::Array(vec![
            JsonValue::Str("0".to_string()),
            JsonValue::Str("1".to_string()),
        ])
    );
    assert_eq!(
        obj["observed_advance_signed"],
        JsonValue::Array(vec![
            JsonValue::Str("-1".to_string()),
            JsonValue::Str("2".to_string()),
        ])
    );

    // 2. Direct parse_trit_pair validation (canonical str & int pairs; reject mixed/bool/nonpos)
    let p_str = parse_json(r#"["2","4"]"#).unwrap();
    let p_int = parse_json(r#"[1,2]"#).unwrap();
    assert_eq!(
        parse_trit_pair(&p_str, "p").unwrap(),
        parse_trit_pair(&p_int, "p").unwrap()
    );
    for bad_ty in [r#"["1",4]"#, r#"[true,1]"#, r#""1/4""#] {
        let j = parse_json(bad_ty).unwrap();
        assert!(matches!(parse_trit_pair(&j, "p"), Err(CoreError::TypeError(_))));
    }
    for bad_val in [r#"["01","4"]"#, r#"["+1","4"]"#, r#"["1","0"]"#, r#"[1,-2]"#, r#"[1]"#] {
        let j = parse_json(bad_val).unwrap();
        assert!(matches!(parse_trit_pair(&j, "p"), Err(CoreError::ValueError(_))));
    }

    // 3. Direct cut-by-cut causal simulation & hostile disconnect rejection
    let outer_plus = [16i64, 32, 48, 64, 80, 96];
    let outer_minus = [15i64, 30, 45, 60, 75];
    let base = step_cut40_causal_intervention((0, 100), &outer_plus, &outer_minus, 40, false, false)
        .expect("baseline trace");
    let inter = step_cut40_causal_intervention((0, 100), &outer_plus, &outer_minus, 40, true, false)
        .expect("intervention trace");
    let disc = step_cut40_causal_intervention((0, 100), &outer_plus, &outer_minus, 40, true, true)
        .expect("disconnected trace");

    assert_eq!(base.records.len(), 101);
    assert_eq!(base.counts, (6, 5));
    assert_eq!(inter.counts, (2, 5));
    assert_eq!(disc.counts, (6, 5));
    assert_eq!(base.ratio, TritRatio::from_i64_pair(6, 5).unwrap());
    assert_eq!(inter.ratio, TritRatio::from_i64_pair(2, 5).unwrap());
    assert_eq!(disc.ratio, base.ratio);
    assert_eq!(base.records[..40], inter.records[..40]);
    assert_eq!(base.records[..40], disc.records[..40]);
    assert!(inter.records[40].intervention_queued);
    assert!(inter.records[40].outer_plus_retained);
    assert!(!inter.records[41].outer_plus_retained);
    assert_eq!(inter.records[41].effective_capacity, 1);

    validate_causal_capacity_trace(&base, (0, 100), &outer_plus, &outer_minus, 40, false)
        .expect("baseline replay valid");
    validate_causal_capacity_trace(&inter, (0, 100), &outer_plus, &outer_minus, 40, true)
        .expect("intervention replay valid");
    assert!(matches!(
        validate_causal_capacity_trace(&disc, (0, 100), &outer_plus, &outer_minus, 40, true),
        Err(CoreError::ValueError(_))
    ));

    // 4. Perturbed evaluation (shifted intervention_cut=60, half-open window, custom biases/RCD/gains/observed_advance)
    let perturbed = parse_json(
        r#"{
            "compared_cuts":[2,10,18,26],
            "ref_cuts":[2,12,22],
            "f_cs_hz":9192631770,
            "cal_ref":32,
            "field_a":[58,48],
            "field_b":[151,102],
            "window":[10,30],
            "compared_bias":[1,3],
            "ref_bias":[-1,6],
            "rcd_rd":5,
            "rcd_c_reflections":[2,1,1],
            "rcd_r_reflections":[3],
            "a_c":["3","2"],
            "a_r":["5","4"],
            "intervention_cut":60,
            "observed_advance":{
                "compared":{"winding":3,"phase_start":["1","5"],"phase_end":["4","5"]},
                "reference":{"winding":5,"phase_start":["1","10"],"phase_end":["3","5"]},
                "split_left":{"winding":1,"phase_start":["1","5"],"phase_end":["2","5"]},
                "split_right":{"winding":2,"phase_start":["2","5"],"phase_end":["4","5"]},
                "signed_control":{"winding":0,"phase_start":["1","4"],"phase_end":["3","4"]}
            }
        }"#,
    )
    .expect("parse perturbed");
    let p_out = eval_operation(
        "dec_temporal_si_bridge_bounds",
        perturbed.as_object().unwrap(),
    )
    .expect("eval perturbed RC-037");
    let pobj = p_out.as_object().unwrap();
    assert_eq!(pobj["delta_bip_compared"], JsonValue::Int(BigInt::from_i64(2)));
    assert_eq!(pobj["delta_bip_ref"], JsonValue::Int(BigInt::from_i64(2)));
    assert_eq!(
        pobj["intervention_common_prefix_through"],
        JsonValue::Int(BigInt::from_i64(59))
    );
    assert_eq!(
        pobj["intervention_first_divergent_cut"],
        JsonValue::Int(BigInt::from_i64(61))
    );
    assert_eq!(
        pobj["intervention_ratio_after"],
        JsonValue::Array(vec![
            JsonValue::Str("3".to_string()),
            JsonValue::Str("5".to_string()),
        ])
    );
    assert_eq!(
        pobj["observed_advance_ratio"],
        JsonValue::Array(vec![
            JsonValue::Str("36".to_string()),
            JsonValue::Str("55".to_string()),
        ])
    );
    assert_eq!(
        pobj["observed_advance_clipped"],
        JsonValue::Array(vec![
            JsonValue::Str("1".to_string()),
            JsonValue::Str("2".to_string()),
        ])
    );

    // Negative controls: non-monotonic cuts, <2 in-window cuts, broken observed_advance split
    for bad_json in [
        r#"{"compared_cuts":[2,10,10,26],"ref_cuts":[2,12,22],"f_cs_hz":9192631770,"cal_ref":32,"field_a":[58,48],"field_b":[151,102]}"#,
        r#"{"compared_cuts":[2,10,18,26],"ref_cuts":[2,12,22],"f_cs_hz":9192631770,"cal_ref":32,"field_a":[58,48],"field_b":[151,102],"window":[18,30]}"#,
        r#"{"compared_cuts":[2,10,18,26],"ref_cuts":[2,12,22],"f_cs_hz":9192631770,"cal_ref":32,"field_a":[58,48],"field_b":[151,102],"observed_advance":{"split_right":{"winding":1,"phase_start":["5","6"],"phase_end":["1","6"]}}}"#,
    ] {
        let j = parse_json(bad_json).unwrap();
        assert!(matches!(
            eval_operation("dec_temporal_si_bridge_bounds", j.as_object().unwrap()),
            Err(CoreError::ValueError(_))
        ));
    }

    // TypeError parity controls: explicit null observed_advance and non-monotonic cuts with bad element type
    for bad_type_json in [
        r#"{"compared_cuts":[2,10,18,26],"ref_cuts":[2,12,22],"f_cs_hz":9192631770,"cal_ref":32,"field_a":[58,48],"field_b":[151,102],"observed_advance":null}"#,
        r#"{"compared_cuts":[10,5,"bad"],"ref_cuts":[2,12,22],"f_cs_hz":9192631770,"cal_ref":32,"field_a":[58,48],"field_b":[151,102]}"#,
        r#"{"compared_cuts":[2,10,18,26],"ref_cuts":[2,12,22],"f_cs_hz":9192631770,"cal_ref":32,"field_a":[58,48],"field_b":[151,102],"causal_outer_plus":[32,16,"bad"]}"#,
    ] {
        let j = parse_json(bad_type_json).unwrap();
        assert!(matches!(
            eval_operation("dec_temporal_si_bridge_bounds", j.as_object().unwrap()),
            Err(CoreError::TypeError(_))
        ));
    }

    // 5. Static check: zero BigRat and zero hardcoded (6,5)/(2,5) ratios in RC-037 section of manual_dec_ops.rs
    let dec_src = fs::read_to_string(crate_root().join("src/manual_dec_ops.rs"))
        .expect("read manual_dec_ops.rs");
    let start_idx = dec_src
        .find("// RC-037:")
        .expect("RC-037 section header present");
    let end_idx = dec_src[start_idx..]
        .find("// RC-038:")
        .map(|off| start_idx + off)
        .expect("RC-038 section header present");
    let rc037_src = &dec_src[start_idx..end_idx];
    assert!(
        !rc037_src.contains("BigRat"),
        "op_dec_temporal_si_bridge_bounds and its helpers must not reference BigRat"
    );
    assert!(
        !rc037_src.contains("(6, 5)") && !rc037_src.contains("(2, 5)"),
        "op_dec_temporal_si_bridge_bounds must not hardcode (6, 5) or (2, 5) ratios"
    );
}

#[test]
fn test_rc044_coordinate_phase_3d_walk_trit_ratio_and_bit_order_parity() {
    let root = repo_root();
    let (_, rc_rows) = load_vector_file(&root, RATIONAL_CORE_REL).expect("load rc");

    let rc012 = rc_rows
        .iter()
        .find(|r| r.get("case_id") == Some(&JsonValue::Str("RC-012".to_string())))
        .expect("RC-012 present");
    let rc013 = rc_rows
        .iter()
        .find(|r| r.get("case_id") == Some(&JsonValue::Str("RC-013".to_string())))
        .expect("RC-013 present");
    let rc044 = rc_rows
        .iter()
        .find(|r| r.get("case_id") == Some(&JsonValue::Str("RC-044".to_string())))
        .expect("RC-044 present");

    verify_single_vector_with_root(rc012, &root).expect("RC-012 must verify cleanly");
    verify_single_vector_with_root(rc013, &root).expect("RC-013 must verify cleanly");
    verify_single_vector_with_root(rc044, &root).expect("RC-044 must verify cleanly");

    let to_i64_arr = |vals: &[i64]| -> JsonValue {
        JsonValue::Array(
            vals.iter()
                .map(|&v| JsonValue::Int(BigInt::from_i64(v)))
                .collect(),
        )
    };
    let to_pair = |n: &str, d: &str| -> JsonValue {
        JsonValue::Array(vec![
            JsonValue::Str(n.to_string()),
            JsonValue::Str(d.to_string()),
        ])
    };

    // 1. Canonical 9-point track: omitted octant_bit_order == explicit "msb_x" == RC-012
    let rc012_out = eval_operation(
        "brownian_3d_delta3_msb_x",
        rc012["inputs"].as_object().unwrap(),
    )
    .expect("eval RC-012");
    let rc012_obj = rc012_out.as_object().unwrap();

    let omitted_in = parse_json(
        r#"{"points":[[0,0,0],[1,1,0],[2,1,1],[3,2,1],[2,3,2],[3,4,3],[4,3,4],[5,4,4],[6,5,5]],"beta_a":5}"#,
    )
    .expect("parse omitted_in");
    let explicit_msb_in = parse_json(
        r#"{"points":[[0,0,0],[1,1,0],[2,1,1],[3,2,1],[2,3,2],[3,4,3],[4,3,4],[5,4,4],[6,5,5]],"beta_a":5,"octant_bit_order":"msb_x"}"#,
    )
    .expect("parse explicit_msb_in");

    let out_default = eval_operation(
        "dec_coordinate_phase_3d_walk",
        omitted_in.as_object().unwrap(),
    )
    .expect("eval RC-044 default");
    let out_msb = eval_operation(
        "dec_coordinate_phase_3d_walk",
        explicit_msb_in.as_object().unwrap(),
    )
    .expect("eval RC-044 msb_x");
    assert_eq!(out_default, out_msb);

    let obj = out_msb.as_object().unwrap();
    assert_eq!(obj.len(), 14);
    assert_eq!(obj["step_count"], JsonValue::Int(BigInt::from_i64(8)));
    assert_eq!(obj["Q_values"], rc012_obj["Q"]);
    assert_eq!(obj["sum_Q"], JsonValue::Int(BigInt::from_i64(20)));
    assert_eq!(obj["R_Q_ratio"], rc012_obj["R_Q"]);
    assert_eq!(obj["R_x_ratio"], rc012_obj["R_x"]);
    assert_eq!(obj["R_y_ratio"], rc012_obj["R_y"]);
    assert_eq!(obj["R_z_ratio"], rc012_obj["R_z"]);
    assert_eq!(obj["R_Q_ratio"], to_pair("5", "2"));
    assert_eq!(obj["R_x_ratio"], to_pair("2", "5"));
    assert_eq!(obj["R_y_ratio"], to_pair("7", "20"));
    assert_eq!(obj["R_z_ratio"], to_pair("1", "4"));
    assert_eq!(obj["phase_counts"], to_i64_arr(&[0, 0, 4, 4, 0]));
    assert_eq!(obj["phase_DeltaZ"], rc012_obj["phase_DeltaZ"]);
    assert_eq!(obj["phase_delta3_M"], rc012_obj["sum_phase_m"]);
    assert_eq!(obj["phase_delta3_M"], JsonValue::Int(BigInt::from_i64(10)));
    assert_eq!(
        obj["octant_bit_order"],
        JsonValue::Str("msb_x".to_string())
    );
    assert_eq!(obj["octant_counts"], to_i64_arr(&[6, 0, 1, 0, 1, 0, 0, 0]));
    assert_eq!(obj["octant_DeltaZ"], rc012_obj["octant_DeltaZ"]);
    assert_eq!(obj["octant_delta3_M"], rc012_obj["sum_octant_m"]);
    assert_eq!(obj["octant_delta3_M"], JsonValue::Int(BigInt::from_i64(10)));

    // 2. Explicit "lsb_x" contrast matching RC-013 LSB-x rule
    let explicit_lsb_in = parse_json(
        r#"{"points":[[0,0,0],[1,1,0],[2,1,1],[3,2,1],[2,3,2],[3,4,3],[4,3,4],[5,4,4],[6,5,5]],"beta_a":5,"octant_bit_order":"lsb_x"}"#,
    )
    .expect("parse explicit_lsb_in");
    let out_lsb = eval_operation(
        "dec_coordinate_phase_3d_walk",
        explicit_lsb_in.as_object().unwrap(),
    )
    .expect("eval RC-044 lsb_x");
    let lsb_obj = out_lsb.as_object().unwrap();
    assert_eq!(
        lsb_obj["octant_bit_order"],
        JsonValue::Str("lsb_x".to_string())
    );
    assert_eq!(
        lsb_obj["octant_counts"],
        to_i64_arr(&[6, 1, 1, 0, 0, 0, 0, 0])
    );
    assert_eq!(
        lsb_obj["octant_DeltaZ"],
        to_i64_arr(&[-5, 0, 0, 1, 1, 1, 1, 1])
    );
    assert_eq!(
        lsb_obj["octant_delta3_M"],
        JsonValue::Int(BigInt::from_i64(10))
    );
    assert_eq!(lsb_obj["phase_counts"], obj["phase_counts"]);
    assert_eq!(lsb_obj["phase_DeltaZ"], obj["phase_DeltaZ"]);
    assert_eq!(lsb_obj["R_Q_ratio"], obj["R_Q_ratio"]);

    // Cross-check RC-013 z_vectors [[2,2,-1],[-1,2,2],[1,-1,1],[-1,-1,-1]] as cumulative path
    let rc013_out = eval_operation(
        "run_tumble_3d_delta3_lsb_x",
        rc013["inputs"].as_object().unwrap(),
    )
    .expect("eval RC-013");
    let rc013_obj = rc013_out.as_object().unwrap();
    let rc013_path_lsb = parse_json(
        r#"{"points":[[0,0,0],[2,2,-1],[1,4,1],[2,3,2],[1,2,1]],"beta_a":5,"octant_bit_order":"lsb_x"}"#,
    )
    .expect("parse rc013_path_lsb");
    let rc013_walk_lsb_val = eval_operation(
        "dec_coordinate_phase_3d_walk",
        rc013_path_lsb.as_object().unwrap(),
    )
    .expect("eval rc013 walk lsb_x");
    let rc013_walk_lsb = rc013_walk_lsb_val.as_object().unwrap();
    let rc013_path_msb = parse_json(
        r#"{"points":[[0,0,0],[2,2,-1],[1,4,1],[2,3,2],[1,2,1]],"beta_a":5,"octant_bit_order":"msb_x"}"#,
    )
    .expect("parse rc013_path_msb");
    let rc013_walk_msb_val = eval_operation(
        "dec_coordinate_phase_3d_walk",
        rc013_path_msb.as_object().unwrap(),
    )
    .expect("eval rc013 walk msb_x");
    let rc013_walk_msb = rc013_walk_msb_val.as_object().unwrap();
    assert_eq!(rc013_walk_lsb["Q_values"], rc013_obj["Q3"]);
    assert_eq!(
        rc013_walk_lsb["octant_counts"],
        to_i64_arr(&[0, 1, 1, 0, 1, 0, 0, 1])
    );
    assert_eq!(
        rc013_walk_msb["octant_counts"],
        to_i64_arr(&[0, 1, 1, 0, 1, 0, 0, 1])
    );
    // Single-step discriminator on (-1, 1, 1): msb_x -> octant 4, lsb_x -> octant 1
    let step4_msb = parse_json(
        r#"{"points":[[3,2,1],[2,3,2]],"beta_a":5,"octant_bit_order":"msb_x"}"#,
    )
    .expect("parse step4_msb");
    let step4_lsb = parse_json(
        r#"{"points":[[3,2,1],[2,3,2]],"beta_a":5,"octant_bit_order":"lsb_x"}"#,
    )
    .expect("parse step4_lsb");
    let step4_msb_out =
        eval_operation("dec_coordinate_phase_3d_walk", step4_msb.as_object().unwrap()).unwrap();
    let step4_lsb_out =
        eval_operation("dec_coordinate_phase_3d_walk", step4_lsb.as_object().unwrap()).unwrap();
    assert_eq!(
        step4_msb_out.as_object().unwrap()["octant_counts"],
        to_i64_arr(&[0, 0, 0, 0, 1, 0, 0, 0])
    );
    assert_eq!(
        step4_lsb_out.as_object().unwrap()["octant_counts"],
        to_i64_arr(&[0, 1, 0, 0, 0, 0, 0, 0])
    );

    // 3. Strict TypeError parity controls
    for bad_type_json in [
        r#"{"points":[[0,0,0],[1,1,0]],"beta_a":5,"octant_bit_order":null}"#,
        r#"{"points":[[0,0,0],[1,1,0]],"beta_a":5,"octant_bit_order":0}"#,
        r#"{"points":[[0,0,0],[1,1,0]],"beta_a":5,"octant_bit_order":true}"#,
        r#"{"points":[[0,0,0],[1,1,0]],"beta_a":5,"octant_bit_order":["msb_x"]}"#,
        r#"{"points":"not_a_list","beta_a":5}"#,
        r#"{"points":null,"beta_a":5}"#,
        r#"{"points":[[0,0,0],"bad_point"],"beta_a":5}"#,
        r#"{"points":[[0,0,0],null],"beta_a":5}"#,
        r#"{"points":[[0,0,0],[1,true,0]],"beta_a":5}"#,
        r#"{"points":[[0,0,0],[1,"1",0]],"beta_a":5}"#,
        r#"{"points":[[0,0,0],[1,null,0]],"beta_a":5}"#,
        r#"{"points":[[0,0,0],[1,1,0]],"beta_a":null}"#,
        r#"{"points":[[0,0,0],[1,1,0]],"beta_a":true}"#,
        r#"{"points":[[0,0,0],[1,1,0]],"beta_a":"5"}"#,
    ] {
        let j = parse_json(bad_type_json).expect("parse bad_type_json");
        let res = eval_operation("dec_coordinate_phase_3d_walk", j.as_object().unwrap());
        assert!(
            matches!(res, Err(CoreError::TypeError(_))),
            "expected TypeError for {}, got {:?}",
            bad_type_json,
            res
        );
    }

    // Strict ValueError parity controls
    for bad_val_json in [
        r#"{"points":[[0,0,0],[1,1,0]],"beta_a":5,"octant_bit_order":"unknown"}"#,
        r#"{"points":[[0,0,0],[1,1,0]],"beta_a":5,"octant_bit_order":"MSB_X"}"#,
        r#"{"beta_a":5}"#,
        r#"{"points":[[0,0,0],[1,1,0]]}"#,
        r#"{"points":[],"beta_a":5}"#,
        r#"{"points":[[0,0,0]],"beta_a":5}"#,
        r#"{"points":[[0,0,0],[1,1]],"beta_a":5}"#,
        r#"{"points":[[0,0,0],[1,1,0,0]],"beta_a":5}"#,
        r#"{"points":[[0,0,0],[1,1,0]],"beta_a":0}"#,
        r#"{"points":[[0,0,0],[1,1,0]],"beta_a":-5}"#,
        r#"{"points":[[0,0,0],[1,1,0]],"beta_a":10001}"#,
        r#"{"points":[[0,0,0],[1,1,0]],"beta_a":9223372036854775808}"#,
        r#"{"points":[[0,0,0],[1,1,0]],"beta_a":9223372036854775808,"octant_bit_order":null}"#,
        r#"{"points":[[0,0,0]],"beta_a":9223372036854775808}"#,
        r#"{"points":[[1,2,3],[1,2,3]],"beta_a":5}"#,
    ] {
        let j = parse_json(bad_val_json).expect("parse bad_val_json");
        let res = eval_operation("dec_coordinate_phase_3d_walk", j.as_object().unwrap());
        assert!(
            matches!(res, Err(CoreError::ValueError(_))),
            "expected ValueError for {}, got {:?}",
            bad_val_json,
            res
        );
    }

    // Confirm validation order: pts_arr.len() < 2 triggers before beta_a bounds check,
    // and beta_a bounds check triggers before octant_bit_order type validation.
    let short_pts_big_beta =
        parse_json(r#"{"points":[[0,0,0]],"beta_a":9223372036854775808}"#).unwrap();
    match eval_operation(
        "dec_coordinate_phase_3d_walk",
        short_pts_big_beta.as_object().unwrap(),
    ) {
        Err(CoreError::ValueError(msg)) => assert!(
            msg.contains("at least 2 points"),
            "expected pts_arr.len() < 2 error first, got: {}",
            msg
        ),
        other => panic!("expected ValueError for short points + big beta_a, got {:?}", other),
    }
    let big_beta_null_order =
        parse_json(r#"{"points":[[0,0,0],[1,1,0]],"beta_a":9223372036854775808,"octant_bit_order":null}"#)
            .unwrap();
    match eval_operation(
        "dec_coordinate_phase_3d_walk",
        big_beta_null_order.as_object().unwrap(),
    ) {
        Err(CoreError::ValueError(msg)) => assert!(
            msg.contains("1..=10000"),
            "expected beta_a bounds error before octant_bit_order, got: {}",
            msg
        ),
        other => panic!(
            "expected ValueError for big beta_a + null octant_bit_order, got {:?}",
            other
        ),
    }

    // 4. Static source-text check: pure TritWord/TritRatio and zero BigRat / pair_json in RC-044
    let dec_src = fs::read_to_string(crate_root().join("src/manual_dec_ops.rs"))
        .expect("read manual_dec_ops.rs");
    let start_idx = dec_src
        .find("fn op_dec_coordinate_phase_3d_walk")
        .expect("op_dec_coordinate_phase_3d_walk present");
    let rc044_src = &dec_src[start_idx..];
    assert!(
        rc044_src.contains("TritWord") && rc044_src.contains("TritRatio"),
        "op_dec_coordinate_phase_3d_walk must use TritWord and TritRatio"
    );
    assert!(
        rc044_src.contains("trit_pair_json"),
        "op_dec_coordinate_phase_3d_walk must serialize ratios via trit_pair_json"
    );
    assert!(
        !rc044_src.contains("BigRat"),
        "op_dec_coordinate_phase_3d_walk must not reference BigRat"
    );
    assert!(
        !rc044_src.replace("trit_pair_json", "").contains("pair_json"),
        "op_dec_coordinate_phase_3d_walk must not call BigRat pair_json"
    );
}

#[test]
fn test_p7_rc035_bounds_checked_i64_overflow_and_no_exponent() {
    use aod_core::manual_dec_ops::{tesseract_4d_orthant_counts, RC035_MAX_TESSERACT_N};

    // 1. RC-035 tesseract refinement level upper bound (n > RC035_MAX_TESSERACT_N) rejected cleanly
    assert_eq!(RC035_MAX_TESSERACT_N, 64);
    assert!(matches!(
        tesseract_4d_orthant_counts(RC035_MAX_TESSERACT_N + 1),
        Err(CoreError::ValueError(_))
    ));
    assert!(matches!(
        tesseract_4d_orthant_counts(i64::MAX),
        Err(CoreError::ValueError(_))
    ));
    for bad_rc035 in [
        r#"{"edge_num":3,"edge_den":2,"levels":[65],"machin_terms":8}"#,
        r#"{"edge_num":3,"edge_den":2,"levels":[1,2,1000000000],"machin_terms":8}"#,
        r#"{"edge_num":3,"edge_den":2,"levels":[0],"machin_terms":8}"#,
    ] {
        let j = parse_json(bad_rc035).expect("parse bad_rc035");
        let res = eval_operation("dec_cell_measures_staircase_fold", j.as_object().unwrap());
        assert!(
            matches!(res, Err(CoreError::ValueError(_))),
            "expected RC-035 level bound ValueError for {}, got {:?}",
            bad_rc035,
            res
        );
    }

    // 2. Checked i64 overflow rejections across RC-033, RC-034, RC-036, RC-038, RC-039, RC-042
    let overflow_cases: [(&str, &str); 13] = [
        // RC-033 cadence_span overflow and Z4 DFT overflow
        (
            "dec_native_closure_wave_fold",
            r#"{"dwell_m":2,"beat_separations":[9223372036854775807,2],"harmonic_signal":[1,0,-1,0]}"#,
        ),
        (
            "dec_native_closure_wave_fold",
            r#"{"dwell_m":2,"beat_separations":[10,10],"harmonic_signal":[9223372036854775807,9223372036854775807,0,0]}"#,
        ),
        // RC-034 target_seps, peer_seps, retained_rebalancing_r, gain*r_e, and active_query+gain*r_e overflow
        (
            "dec_awareness_matched_operativity",
            r#"{"target_seps":[9223372036854775807,1,1],"peer_seps":[7,7,7],"recurrent_flux":3,"independent_flux":2,"gain":1,"pressures":[1],"active_query":1}"#,
        ),
        (
            "dec_awareness_matched_operativity",
            r#"{"target_seps":[10,10,10],"peer_seps":[9223372036854775807,1,1],"recurrent_flux":3,"independent_flux":2,"gain":1,"pressures":[1],"active_query":1}"#,
        ),
        (
            "dec_awareness_matched_operativity",
            r#"{"target_seps":[10,10,10],"peer_seps":[7,7,7],"recurrent_flux":9223372036854775807,"independent_flux":-1,"gain":1,"pressures":[1],"active_query":1}"#,
        ),
        (
            "dec_awareness_matched_operativity",
            r#"{"target_seps":[10,10,10],"peer_seps":[7,7,7],"recurrent_flux":4,"independent_flux":2,"gain":9223372036854775807,"pressures":[1],"active_query":1}"#,
        ),
        (
            "dec_awareness_matched_operativity",
            r#"{"target_seps":[10,10,10],"peer_seps":[7,7,7],"recurrent_flux":3,"independent_flux":2,"gain":9223372036854775807,"pressures":[1],"active_query":1}"#,
        ),
        // RC-036 composed_fg = 4 * x_in overflow
        (
            "dec_typed_maps_exact_laws",
            r#"{"x_in":9223372036854775807,"delta_small_den":100,"a_orig_den":1000,"eps_den":1000,"del_orig_den":1000000}"#,
        ),
        // RC-038 c3 * RD overflow
        (
            "dec_short_window_rcd_clipping",
            r#"{"windows":[6],"c3":9223372036854775807,"c_close":18}"#,
        ),
        // RC-039 n*n overflow
        (
            "dec_hydrogen_shell_wavelet_step",
            r#"{"transitions":[[4000000000,2]]}"#,
        ),
        // RC-042 t0 + c_x, tx - comp, and i64::MIN abs overflow
        (
            "dec_lensing_ray_chiral_delta3",
            r#"{"shells":[{"k":1,"s_base":9223372036854775807,"c_cross":1,"chiral_flip":0,"comparator":0}]}"#,
        ),
        (
            "dec_lensing_ray_chiral_delta3",
            r#"{"shells":[{"k":1,"s_base":0,"c_cross":0,"chiral_flip":0,"comparator":-9223372036854775808}]}"#,
        ),
        (
            "dec_lensing_ray_chiral_delta3",
            r#"{"shells":[{"k":1,"s_base":5000000000000000000,"c_cross":0,"chiral_flip":0,"comparator":0},{"k":2,"s_base":5000000000000000000,"c_cross":0,"chiral_flip":0,"comparator":0}]}"#,
        ),
    ];
    for (op, payload) in overflow_cases {
        let j = parse_json(payload).expect("parse overflow case");
        let res = eval_operation(op, j.as_object().unwrap());
        assert!(
            matches!(res, Err(CoreError::ValueError(_))),
            "expected checked i64 overflow ValueError for {} ({}), got {:?}",
            op,
            payload,
            res
        );
    }

    // 3. Checked i64 overflow rejections in sadar_sim.rs
    let sadar_overflow_cases: [(&str, &str); 4] = [
        (
            "sadar_pp_tau_five_boundary",
            r#"{"lead_lag":9223372036854775807,"window_duons":3}"#,
        ),
        (
            "frg_dimonhexon_double_slit_ring",
            r#"{"screen_half_span":5,"hexon_cap":6,"comparator_O":[-9223372036854775808,0,0,0,0,0,0,0,0,0,0]}"#,
        ),
        (
            "frg_dimonhexon_double_slit_ring",
            r#"{"screen_half_span":5,"hexon_cap":6,"comparator_O":[5000000000000000000,5000000000000000000,0,0,0,0,0,0,0,0,0]}"#,
        ),
        (
            "hydrogen_shell_series_exact",
            r#"{"dest_shell_m":2,"upper_shells":[4000000000]}"#,
        ),
    ];
    for (op, payload) in sadar_overflow_cases {
        let j = parse_json(payload).expect("parse sadar overflow case");
        let res = eval_operation(op, j.as_object().unwrap());
        assert!(
            matches!(res, Err(CoreError::ValueError(_))),
            "expected sadar_sim checked i64 overflow ValueError for {} ({}), got {:?}",
            op,
            payload,
            res
        );
    }

    // 4. Scientific-notation rejection (allow_exponent = false) matching Python boundary_sadar.py
    let sparc_sci_cases = [
        r#"{"bins":[{"V_obs":"2.45e1","V_gas":"0.0","V_disk":"23.21","V_bul":"0.0","r_kpc":"0.16"}]}"#,
        r#"{"bins":[{"V_obs":"24.5","V_gas":"1e-2","V_disk":"23.21","V_bul":"0.0","r_kpc":"0.16"}]}"#,
        r#"{"bins":[{"V_obs":"24.5","V_gas":"0.0","V_disk":"2.321e1","V_bul":"0.0","r_kpc":"0.16"}]}"#,
        r#"{"bins":[{"V_obs":"24.5","V_gas":"0.0","V_disk":"23.21","V_bul":"1e0","r_kpc":"0.16"}]}"#,
        r#"{"bins":[{"V_obs":"24.5","V_gas":"0.0","V_disk":"23.21","V_bul":"0.0","r_kpc":"1.6e-1"}]}"#,
    ];
    for payload in sparc_sci_cases {
        let j = parse_json(payload).expect("parse sparc sci");
        let res = eval_operation("sparc_pooled_primary_exact", j.as_object().unwrap());
        assert!(
            matches!(res, Err(CoreError::ValueError(_))),
            "expected scientific-notation rejection in sparc_pooled_primary_exact for {}, got {:?}",
            payload,
            res
        );
    }

    let make_qext_payload = |t_val: &str, s_val: &str| -> String {
        let mut items = Vec::with_capacity(9);
        items.push(format!(
            r#"{{"species":"e_minus","target_MeV":"{}","sigma_MeV":"{}"}}"#,
            t_val, s_val
        ));
        for idx in 1..9 {
            items.push(format!(
                r#"{{"species":"sp_{}","target_MeV":"100.0","sigma_MeV":"0.1"}}"#,
                idx
            ));
        }
        format!(r#"{{"targets":[{}]}}"#, items.join(","))
    };
    for (t_val, s_val) in [("5.11e-1", "0.001"), ("0.511", "1e-3")] {
        let payload = make_qext_payload(t_val, s_val);
        let j = parse_json(&payload).expect("parse qext sci");
        let res = eval_operation("sadar_rest_energy_qext", j.as_object().unwrap());
        assert!(
            matches!(res, Err(CoreError::ValueError(_))),
            "expected scientific-notation rejection in sadar_rest_energy_qext for ({}, {}), got {:?}",
            t_val,
            s_val,
            res
        );
    }
}

#[test]
fn test_rc047_to_rc051_cluster_sadar_and_rings_orbits_integration() {
    let root = repo_root();
    let (_, rc_rows) = load_vector_file(&root, RATIONAL_CORE_REL).expect("load rc");
    assert_eq!(rc_rows.len(), 52);

    let expected_cases = [
        (46usize, "RC-047", "dec_all_scale_duon_wavelet_packets"),
        (47usize, "RC-048", "dec_packet_shell_kick_reflection"),
        (48usize, "RC-049", "dec_coord0_hdt_maser_cluster_sadar"),
        (49usize, "RC-050", "dec_tetratrion_decay_and_hdt_stability"),
        (50usize, "RC-051", "dec_scale_invariant_rings_and_star_orbits"),
        (51usize, "RC-052", "dec_heavy_metals_frg_and_awareness_shells"),
    ];

    for (idx, cid, op) in expected_cases {
        let row = &rc_rows[idx];
        assert_eq!(row["case_id"], JsonValue::Str(cid.to_string()));
        assert_eq!(row["operation"], JsonValue::Str(op.to_string()));
        verify_single_vector_with_root(row, &root)
            .unwrap_or_else(|e| panic!("{cid} ({op}) must verify cleanly: {e}"));
    }

    // Check key invariants across RC-047..RC-052
    let rc047_out = eval_operation(
        "dec_all_scale_duon_wavelet_packets",
        rc_rows[46]["inputs"].as_object().unwrap(),
    )
    .expect("eval RC-047");
    let rc047_obj = rc047_out.as_object().unwrap();
    assert_eq!(rc047_obj["packet_count"], JsonValue::Int(BigInt::from_i64(4)));
    assert_eq!(rc047_obj["seated_duad_count"], JsonValue::Int(BigInt::from_i64(2)));
    assert_eq!(rc047_obj["open_duon_count"], JsonValue::Int(BigInt::from_i64(2)));
    assert_eq!(rc047_obj["all_hinges_preserved"], JsonValue::Int(BigInt::from_i64(1)));
    assert_eq!(rc047_obj["all_rank_ratios_invariant"], JsonValue::Int(BigInt::from_i64(1)));
    assert_eq!(
        rc047_obj["same_trits_distinguished_by_crossing_history"],
        JsonValue::Int(BigInt::from_i64(1))
    );
    assert_eq!(
        rc047_obj["convention_vs_hinge_flip_distinguished"],
        JsonValue::Int(BigInt::from_i64(1))
    );
    let win_audit = rc047_obj["boundary_window_audit"].as_array().unwrap();
    assert_eq!(win_audit.len(), 5);
    assert_eq!(
        win_audit[2].as_object().unwrap()["signed_net_crossings"],
        JsonValue::Int(BigInt::from_i64(-1))
    );
    assert_eq!(
        win_audit[3].as_object().unwrap()["signed_net_crossings"],
        JsonValue::Int(BigInt::from_i64(1))
    );
    assert_eq!(
        win_audit[4].as_object().unwrap()["final_hinge_presentation"],
        JsonValue::Str("OA".to_string())
    );
    assert_eq!(win_audit[4].as_object().unwrap()["trits_per_bip"], JsonValue::Null);

    let rc048_out = eval_operation(
        "dec_packet_shell_kick_reflection",
        rc_rows[47]["inputs"].as_object().unwrap(),
    )
    .expect("eval RC-048");
    let rc048_obj = rc048_out.as_object().unwrap();
    assert_eq!(rc048_obj["boundary_normal"], JsonValue::Str("outward".to_string()));
    assert_eq!(rc048_obj["event_count"], JsonValue::Int(BigInt::from_i64(11)));
    assert_eq!(rc048_obj["all_conserved"], JsonValue::Int(BigInt::from_i64(1)));
    assert_eq!(rc048_obj["all_sadar_balanced"], JsonValue::Int(BigInt::from_i64(1)));
    assert_eq!(
        rc048_obj["matched_walk_operativity_Op"],
        JsonValue::Int(BigInt::from_i64(1))
    );
    let e_spont = rc048_obj["events"].as_array().unwrap()[9].as_object().unwrap();
    assert_eq!(
        e_spont["outcome"],
        JsonValue::Str("chiral_flip_spont_emit_0H".to_string())
    );
    assert_eq!(
        e_spont["sadar_in"],
        JsonValue::Array(vec![JsonValue::Str("0".to_string()), JsonValue::Str("1".to_string())])
    );
    assert_eq!(
        e_spont["sadar_out"],
        JsonValue::Array(vec![JsonValue::Str("4".to_string()), JsonValue::Str("1".to_string())])
    );

    let rc049_out = eval_operation(
        "dec_coord0_hdt_maser_cluster_sadar",
        rc_rows[48]["inputs"].as_object().unwrap(),
    )
    .expect("eval RC-049");
    let rc049_obj = rc049_out.as_object().unwrap();
    assert_eq!(rc049_obj["enclosure_L"], JsonValue::Int(BigInt::from_i64(6)));
    assert_eq!(rc049_obj["carrier_RD"], JsonValue::Int(BigInt::from_i64(9)));
    assert_eq!(
        rc049_obj["all_intra_isotope_balmer_27_20"],
        JsonValue::Int(BigInt::from_i64(1))
    );
    assert_eq!(
        rc049_obj["passivity_audit"].as_object().unwrap()["byte_for_byte_identical"],
        JsonValue::Int(BigInt::from_i64(1))
    );
    let qext_audit = rc049_obj["qext_maser_audit"].as_object().unwrap();
    assert_eq!(
        qext_audit["tritium_gate"],
        JsonValue::Str("HOLD_PRIMARY_SOURCE_TRANSCRIPTION".to_string())
    );
    assert_eq!(
        qext_audit["spin_multiplet_gate"],
        JsonValue::Str("HOLD_UNCALIBRATED_Q4_SPIN_MULTIPLET_MAP".to_string())
    );

    let rc050_out = eval_operation(
        "dec_tetratrion_decay_and_hdt_stability",
        rc_rows[49]["inputs"].as_object().unwrap(),
    )
    .expect("eval RC-050");
    let rc050_obj = rc050_out.as_object().unwrap();
    assert_eq!(rc050_obj["chiral_charge_conserved"], JsonValue::Int(BigInt::from_i64(1)));
    assert_eq!(rc050_obj["delta_Pi_core"], JsonValue::Int(BigInt::from_i64(38)));
    assert_eq!(rc050_obj["open_duon_Pi_budget"], JsonValue::Int(BigInt::from_i64(34)));
    assert_eq!(rc050_obj["rotor_endo_slots"], JsonValue::Int(BigInt::from_i64(19)));
    assert_eq!(rc050_obj["rotor_exo_slots"], JsonValue::Int(BigInt::from_i64(31)));
    assert_eq!(
        rc050_obj["matches_tau_rc027_partition"],
        JsonValue::Int(BigInt::from_i64(1))
    );

    let rc051_out = eval_operation(
        "dec_scale_invariant_rings_and_star_orbits",
        rc_rows[50]["inputs"].as_object().unwrap(),
    )
    .expect("eval RC-051");
    let rc051_obj = rc051_out.as_object().unwrap();
    assert_eq!(rc051_obj["even_enclosures_all_seated"], JsonValue::Int(BigInt::from_i64(1)));
    assert_eq!(rc051_obj["odd_enclosures_all_yro_clearing"], JsonValue::Int(BigInt::from_i64(1)));
    assert_eq!(rc051_obj["all_radical_free_exact"], JsonValue::Int(BigInt::from_i64(1)));
    assert_eq!(
        rc051_obj["o0_solar_gate"],
        JsonValue::Str("PRESERVED_SEPARATE_IN_RC040".to_string())
    );

    let rc052_out = eval_operation(
        "dec_heavy_metals_frg_and_awareness_shells",
        rc_rows[51]["inputs"].as_object().unwrap(),
    )
    .expect("eval RC-052");
    let rc052_obj = rc052_out.as_object().unwrap();
    assert_eq!(rc052_obj["isotope_count"], JsonValue::Int(BigInt::from_i64(8)));
    assert_eq!(rc052_obj["frg_stabilized_count"], JsonValue::Int(BigInt::from_i64(7)));
    assert_eq!(rc052_obj["expose_top_shedding_count"], JsonValue::Int(BigInt::from_i64(1)));
    assert_eq!(rc052_obj["core_34_overload_open_count"], JsonValue::Int(BigInt::from_i64(0)));
    assert_eq!(rc052_obj["all_rg8_identities_exact"], JsonValue::Int(BigInt::from_i64(1)));
    assert_eq!(rc052_obj["all_frg_operativity_active"], JsonValue::Int(BigInt::from_i64(1)));
    assert_eq!(
        rc052_obj["isotopes"].as_array().unwrap()[0].as_object().unwrap()["T_val_recurrent"],
        JsonValue::Array(vec![JsonValue::Str("1404".to_string()), JsonValue::Str("25".to_string())])
    );
    assert_eq!(
        rc052_obj["passivity_audit"].as_object().unwrap()["byte_for_byte_identical"],
        JsonValue::Int(BigInt::from_i64(1))
    );

    // Phase 8 controls: open-valence 3:4 overload must not report ceiling saturation
    let open_overload = parse_json(
        r#"{"c3":3,"max_group_m":9,"isotopes":[{"id":"synthetic_open","coord0_seat_decl":"0|-::82:231:0:18<16:0:16::18>","n_33":82,"n_34":149,"n_12":82}]}"#,
    )
    .expect("parse open_overload");
    let open_out = eval_operation(
        "dec_heavy_metals_frg_and_awareness_shells",
        open_overload.as_object().unwrap(),
    )
    .expect("eval open_overload");
    let open_iso = open_out.as_object().unwrap()["isotopes"].as_array().unwrap()[0]
        .as_object()
        .unwrap();
    assert_eq!(open_iso["expose_top_triggered"], JsonValue::Int(BigInt::from_i64(0)));
    assert_eq!(
        open_iso["regime"],
        JsonValue::Str("CORE_34_EXCESS_OVERLOAD_OPEN_VALENCE".to_string())
    );

    // Negative controls: off-resonant chiral_flip packet_in, unrestricted (S_3, 5/36) reflect, odd L, etc.
    let bad_chiral = parse_json(
        r#"{"events":[{"event_id":"bad","seat_mode":"seated_duad","kind":"chiral_flip","shell_m":1,"target_shell_n":1,"packet_in":["1","2"],"target_seat_open":1,"sadar_step":["4","1"],"chi_before":1,"core_rd":61,"carrier_rd":9}]}"#,
    )
    .expect("parse bad_chiral");
    assert!(
        eval_operation("dec_packet_shell_kick_reflection", bad_chiral.as_object().unwrap()).is_err(),
        "off-resonant chiral_flip packet_in must fail closed"
    );

    let bad_s3_reflect = parse_json(
        r#"{"events":[{"event_id":"s3_ref","seat_mode":"seated_duad","kind":"reflect","shell_m":3,"target_shell_n":2,"packet_in":["5","36"],"target_seat_open":1,"sadar_step":["5","1"],"chi_before":1,"core_rd":61,"carrier_rd":9}]}"#,
    )
    .expect("parse bad_s3_reflect");
    assert!(
        eval_operation("dec_packet_shell_kick_reflection", bad_s3_reflect.as_object().unwrap()).is_err(),
        "unrestricted reflect on resonant (S_3, 5/36) must fail closed"
    );

    let explicit_proposal_s3_reflect = parse_json(
        r#"{"events":[{"event_id":"s3_ref_prop","seat_mode":"seated_duad","kind":"reflect","branch_mode":"partial_kernel_proposal","shell_m":3,"target_shell_n":2,"packet_in":["5","36"],"target_seat_open":1,"sadar_step":["5","1"],"chi_before":1,"core_rd":61,"carrier_rd":9}]}"#,
    )
    .expect("parse explicit_proposal_s3_reflect");
    assert!(
        eval_operation("dec_packet_shell_kick_reflection", explicit_proposal_s3_reflect.as_object().unwrap()).is_ok(),
        "explicit partial_kernel_proposal on (S_3, 5/36) must evaluate as conditional branch"
    );

    let deficit_rc051 = parse_json(
        r#"{"c3":3,"carrier_rd":9,"enclosure_sweep":[11],"resonances":[{"id":"r","rank":1,"domain":"planetary_ring","p":2,"q":1,"comparison_kind":"gap_locator"}]}"#,
    )
    .expect("parse deficit_rc051");
    let def_out = eval_operation(
        "dec_scale_invariant_rings_and_star_orbits",
        deficit_rc051.as_object().unwrap(),
    )
    .expect("eval deficit_rc051");
    let def_obj = def_out.as_object().unwrap();
    assert_eq!(def_obj["odd_enclosures_all_yro_clearing"], JsonValue::Int(BigInt::from_i64(0)));
    let sw0 = def_obj["enclosure_sweep"].as_array().unwrap()[0].as_object().unwrap();
    assert_eq!(sw0["regime"], JsonValue::Str("DEFICIT_UNSEATED".to_string()));

    let bad_comp_kind = parse_json(
        r#"{"c3":3,"carrier_rd":21,"enclosure_sweep":[6],"resonances":[{"id":"r","rank":1,"domain":"planetary_ring","p":2,"q":1,"comparison_kind":"arbitrary_echo"}]}"#,
    )
    .expect("parse bad_comp_kind");
    assert!(
        eval_operation("dec_scale_invariant_rings_and_star_orbits", bad_comp_kind.as_object().unwrap()).is_err(),
        "invalid comparison_kind must fail closed"
    );

    let bad_rc049 = parse_json(
        r#"{"enclosure_L":5,"isotopes":[],"qext_maser_hz":{"protium":["1","1"],"deuterium":["1","1"],"tritium_gate":"HOLD_PRIMARY_SOURCE_TRANSCRIPTION"}}"#,
    )
    .expect("parse bad_rc049");
    assert!(
        eval_operation("dec_coord0_hdt_maser_cluster_sadar", bad_rc049.as_object().unwrap()).is_err(),
        "odd L=5 enclosure must fail closed"
    );

    let bad_rc050 = parse_json(
        r#"{"enclosure_L":5,"parent_pq":[3,4],"daughter_core_pq":[3,3],"shell_carrier_pq":[1,2],"systems":[],"qext_rest_targets_MeV":{}}"#,
    )
    .expect("parse bad_rc050");
    assert!(
        eval_operation("dec_tetratrion_decay_and_hdt_stability", bad_rc050.as_object().unwrap()).is_err(),
        "odd L=5 decay enclosure must fail closed"
    );

    // Phase 9 controls: Xe-only missing-preparation provenance, swapped crossing direction, and period-4 cut=25 rejection
    let xe_only = parse_json(
        r#"{"c3":3,"max_group_m":9,"isotopes":[{"id":"Xe_132","coord0_seat_decl":"0|-::54:132:0:16<4:0:4::16>","n_33":54,"n_34":78,"n_12":54}]}"#,
    )
    .expect("parse xe_only");
    let xe_only_out = eval_operation(
        "dec_heavy_metals_frg_and_awareness_shells",
        xe_only.as_object().unwrap(),
    )
    .expect("eval xe_only");
    let xe_obj = xe_only_out.as_object().unwrap();
    assert_eq!(xe_obj["po210_boundary_decay_audit"], JsonValue::Null);
    for qobs in xe_obj["qext_heavy_isotope_observations"].as_array().unwrap() {
        let qm = qobs.as_object().unwrap();
        assert_eq!(
            qm["native_d0_candidate"],
            JsonValue::Str("UNCOMPUTED_MISSING_PREPARATION".to_string())
        );
        assert_eq!(
            qm["observation_map_status"],
            JsonValue::Str("MISSING_NATIVE_PREPARATION_IN_RUN".to_string())
        );
    }

    let mut swapped_rc047 = rc_rows[46]["inputs"].clone();
    if let JsonValue::Object(ref mut root_m) = swapped_rc047 {
        if let Some(JsonValue::Array(ref mut wins)) = root_m.get_mut("boundary_windows") {
            if let JsonValue::Object(ref mut w2) = wins[1] {
                if let Some(JsonValue::Array(ref mut crs)) = w2.get_mut("crossings") {
                    if let JsonValue::Object(ref mut c0) = crs[0] {
                        c0.insert("crossing_dir".to_string(), JsonValue::Str("outward".to_string()));
                    }
                    if let JsonValue::Object(ref mut c1) = crs[1] {
                        c1.insert("crossing_dir".to_string(), JsonValue::Str("inward".to_string()));
                    }
                }
            }
        }
    }
    assert!(
        eval_operation(
            "dec_all_scale_duon_wavelet_packets",
            swapped_rc047.as_object().unwrap()
        )
        .is_err(),
        "swapped inward/outward crossing directions at unchanged cuts must fail closed"
    );

    let mut cramped_rc048 = rc_rows[47]["inputs"].clone();
    if let JsonValue::Object(ref mut root_m) = cramped_rc048 {
        if let Some(JsonValue::Array(ref mut walks)) = root_m.get_mut("walk_witnesses") {
            if let JsonValue::Object(ref mut w0) = walks[0] {
                if let Some(JsonValue::Array(ref mut bips)) = w0.get_mut("post_contact_bips") {
                    if let JsonValue::Object(ref mut b1) = bips[1] {
                        b1.insert("close_cut".to_string(), JsonValue::Int(BigInt::from_i64(25)));
                    }
                }
            }
        }
    }
    assert!(
        eval_operation(
            "dec_packet_shell_kick_reflection",
            cramped_rc048.as_object().unwrap()
        )
        .is_err(),
        "period-4 returns at cuts 24 and 25 must fail closed"
    );

    // Phase 10 controls: RC-047 disjoint packet window (fail-closed stale cert & undefined rate when cleared) and RC-052 isotope identity join
    let mut disj_bad_rc047 = rc_rows[46]["inputs"].clone();
    if let JsonValue::Object(ref mut root_m) = disj_bad_rc047 {
        if let Some(JsonValue::Array(ref mut pkts)) = root_m.get_mut("packets") {
            if let JsonValue::Object(ref mut p0) = pkts[0] {
                p0.insert(
                    "tick_intervals".to_string(),
                    parse_json("[[102,105],[104,107],[108,110]]").unwrap(),
                );
            }
        }
    }
    assert!(
        eval_operation(
            "dec_all_scale_duon_wavelet_packets",
            disj_bad_rc047.as_object().unwrap()
        )
        .is_err(),
        "disjoint packet window with out-of-window crossings/cert must fail closed"
    );

    let mut disj_ok_rc047 = disj_bad_rc047.clone();
    if let JsonValue::Object(ref mut root_m) = disj_ok_rc047 {
        if let Some(JsonValue::Array(ref mut pkts)) = root_m.get_mut("packets") {
            if let JsonValue::Object(ref mut p0) = pkts[0] {
                p0.insert("crossings".to_string(), JsonValue::Array(Vec::new()));
                p0.insert(
                    "certified_return_ids".to_string(),
                    JsonValue::Array(Vec::new()),
                );
            }
        }
    }
    let disj_ok_out = eval_operation(
        "dec_all_scale_duon_wavelet_packets",
        disj_ok_rc047.as_object().unwrap(),
    )
    .expect("eval honest disjoint packet window");
    let disj_p0 = disj_ok_out.as_object().unwrap()["packets"].as_array().unwrap()[0]
        .as_object()
        .unwrap();
    assert_eq!(disj_p0["certified_bip_count"], JsonValue::Int(BigInt::from_i64(0)));
    assert_eq!(disj_p0["trits_per_bip"], JsonValue::Null);

    let spoofed_rc052 = parse_json(
        r#"{"c3":3,"max_group_m":9,"isotopes":[{"id":"Pb_206","coord0_seat_decl":"0|-::82:208:0:18<16:0:16::18>","n_33":82,"n_34":126,"n_12":82},{"id":"Po_210","coord0_seat_decl":"0|-::84:212:0:18<18:0:18::18>","n_33":84,"n_34":128,"n_12":84}]}"#,
    )
    .expect("parse spoofed_rc052");
    assert!(
        eval_operation(
            "dec_heavy_metals_frg_and_awareness_shells",
            spoofed_rc052.as_object().unwrap()
        )
        .is_err(),
        "Po-212 and Pb-208 inventories supplied under Po_210 and Pb_206 must fail closed"
    );

    // Phase 11 controls: out-of-window chi_mu flip isolation, non-contiguous tick_intervals cycle gap, and Z=97..118 IUPAC bounds
    let mut p11_pres = disj_ok_rc047.clone();
    if let JsonValue::Object(ref mut root_m) = p11_pres {
        if let Some(JsonValue::Array(ref mut pkts)) = root_m.get_mut("packets") {
            if let JsonValue::Object(ref mut p0) = pkts[0] {
                if let Some(JsonValue::Array(ref mut wsteps)) = p0.get_mut("walk_steps") {
                    let mut seen_h = false;
                    for sv in wsteps.iter_mut() {
                        if let JsonValue::Object(ref mut sm) = sv {
                            if sm.get("role") == Some(&JsonValue::Str("0_H".to_string())) {
                                seen_h = true;
                            }
                            if seen_h {
                                sm.insert("chi_mu".to_string(), JsonValue::Int(BigInt::from_i64(-1)));
                            }
                        }
                    }
                }
            }
        }
    }
    let p11_pres_out = eval_operation(
        "dec_all_scale_duon_wavelet_packets",
        p11_pres.as_object().unwrap(),
    )
    .expect("eval out-of-window chi_mu flip");
    let p11_p0 = p11_pres_out.as_object().unwrap()["packets"].as_array().unwrap()[0]
        .as_object()
        .unwrap();
    assert_eq!(p11_p0["hinge_flip_count"], JsonValue::Int(BigInt::from_i64(0)));
    assert_eq!(
        p11_p0["final_hinge_presentation"],
        JsonValue::Str("AO".to_string())
    );

    let mut p11_gap = rc_rows[46]["inputs"].clone();
    if let JsonValue::Object(ref mut root_m) = p11_gap {
        if let Some(JsonValue::Array(ref mut pkts)) = root_m.get_mut("packets") {
            if let JsonValue::Object(ref mut p0) = pkts[0] {
                p0.insert(
                    "tick_intervals".to_string(),
                    parse_json("[[2,4],[107,110]]").unwrap(),
                );
                if let Some(JsonValue::Array(ref mut wsteps)) = p0.get_mut("walk_steps") {
                    for sv in wsteps.iter_mut().skip(2) {
                        if let JsonValue::Object(ref mut sm) = sv {
                            if let Some(JsonValue::Int(c)) = sm.get("cut") {
                                let nc = c.to_i64().unwrap() + 100;
                                sm.insert("cut".to_string(), JsonValue::Int(BigInt::from_i64(nc)));
                            }
                        }
                    }
                }
                if let Some(JsonValue::Array(ref mut crs)) = p0.get_mut("crossings") {
                    for cv in crs.iter_mut() {
                        if let JsonValue::Object(ref mut cm) = cv {
                            if let Some(JsonValue::Int(c)) = cm.get("cut") {
                                let ci = c.to_i64().unwrap();
                                if ci >= 7 {
                                    cm.insert(
                                        "cut".to_string(),
                                        JsonValue::Int(BigInt::from_i64(ci + 100)),
                                    );
                                }
                            }
                        }
                    }
                }
                p0.insert(
                    "certified_return_ids".to_string(),
                    parse_json(r#"["cert@k110:v00:legs3:AO"]"#).unwrap(),
                );
            }
        }
    }
    assert!(
        eval_operation(
            "dec_all_scale_duon_wavelet_packets",
            p11_gap.as_object().unwrap()
        )
        .is_err(),
        "cycle spanning a non-contiguous tick_intervals gap must fail closed"
    );

    let bk_ok = parse_json(
        r#"{"c3":3,"max_group_m":10,"isotopes":[{"id":"Bk_247","coord0_seat_decl":"0|-::97:247:0:20<13:0:13::20>","n_33":97,"n_34":150,"n_12":97}]}"#,
    )
    .expect("parse bk_ok");
    let bk_res = eval_operation(
        "dec_heavy_metals_frg_and_awareness_shells",
        bk_ok.as_object().unwrap(),
    )
    .expect("eval valid Bk_247");
    assert_eq!(
        bk_res.as_object().unwrap()["isotopes"].as_array().unwrap()[0].as_object().unwrap()["Z"],
        JsonValue::Int(BigInt::from_i64(97))
    );
    let bk_bad = parse_json(
        r#"{"c3":3,"max_group_m":10,"isotopes":[{"id":"Bk_248","coord0_seat_decl":"0|-::97:247:0:20<13:0:13::20>","n_33":97,"n_34":150,"n_12":97}]}"#,
    )
    .expect("parse bk_bad");
    assert!(
        eval_operation(
            "dec_heavy_metals_frg_and_awareness_shells",
            bk_bad.as_object().unwrap()
        )
        .is_err(),
        "mismatched Bk_248 mass must fail closed"
    );

    for bad_roles in [
        ["+1", "0_H", "+1", "+1"],
        ["+1", "-1", "+1", "0_H"],
    ] {
        let mut p12_roles = rc_rows[46]["inputs"].clone();
        if let JsonValue::Object(ref mut root_m) = p12_roles {
            if let Some(JsonValue::Array(ref mut wins)) = root_m.get_mut("boundary_windows") {
                if let JsonValue::Object(ref mut w0) = wins[0] {
                    if let Some(JsonValue::Array(ref mut steps)) = w0.get_mut("walk_steps") {
                        for (st, rl) in steps.iter_mut().zip(bad_roles.iter()) {
                            if let JsonValue::Object(ref mut sm) = st {
                                sm.insert("role".to_string(), JsonValue::Str((*rl).to_string()));
                            }
                        }
                    }
                }
            }
        }
        assert!(
            eval_operation(
                "dec_all_scale_duon_wavelet_packets",
                p12_roles.as_object().unwrap()
            )
            .is_err(),
            "disordered/missing reflected leg {:?} must fail closed",
            bad_roles
        );
    }

    let mut p12_mem = rc_rows[46]["inputs"].clone();
    if let JsonValue::Object(ref mut root_m) = p12_mem {
        if let Some(JsonValue::Array(ref mut wins)) = root_m.get_mut("boundary_windows") {
            if let JsonValue::Object(ref mut w1) = wins[1] {
                if let Some(JsonValue::Array(ref mut steps)) = w1.get_mut("walk_steps") {
                    if let Some(JsonValue::Object(ref mut last_s)) = steps.last_mut() {
                        last_s.insert("was_inside".to_string(), JsonValue::Int(BigInt::from_i64(0)));
                    }
                }
            }
        }
    }
    assert!(
        eval_operation(
            "dec_all_scale_duon_wavelet_packets",
            p12_mem.as_object().unwrap()
        )
        .is_err(),
        "broken was_inside continuity must fail closed"
    );

    let mut p12_rev = rc_rows[46]["inputs"].clone();
    if let JsonValue::Object(ref mut root_m) = p12_rev {
        if let Some(JsonValue::Array(ref mut wins)) = root_m.get_mut("boundary_windows") {
            wins.reverse();
        }
    }
    let p12_rev_out = eval_operation(
        "dec_all_scale_duon_wavelet_packets",
        p12_rev.as_object().unwrap(),
    )
    .expect("eval reversed boundary_windows");
    assert_eq!(
        p12_rev_out.as_object().unwrap()["same_trits_distinguished_by_crossing_history"],
        JsonValue::Int(BigInt::from_i64(1))
    );

    let mut p12_orig = rc_rows[46]["inputs"].clone();
    if let JsonValue::Object(ref mut root_m) = p12_orig {
        if let Some(JsonValue::Array(ref mut wins)) = root_m.get_mut("boundary_windows") {
            if let JsonValue::Object(ref mut w0) = wins[0] {
                w0.insert(
                    "prior_origin_established".to_string(),
                    JsonValue::Int(BigInt::from_i64(0)),
                );
            }
        }
    }
    let p12_orig_out = eval_operation(
        "dec_all_scale_duon_wavelet_packets",
        p12_orig.as_object().unwrap(),
    )
    .expect("eval prior_origin_established=0");
    let p12_w0 = p12_orig_out.as_object().unwrap()["boundary_window_audit"]
        .as_array()
        .unwrap()[0]
        .as_object()
        .unwrap();
    assert_eq!(p12_w0["certified_bip_count"], JsonValue::Int(BigInt::from_i64(0)));
    assert_eq!(p12_w0["trits_per_bip"], JsonValue::Null);
}
