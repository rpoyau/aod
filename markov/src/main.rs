#![forbid(unsafe_code)]
//! CLI entry point for standalone zero-dependency Rust reference `markov_ref`.

#[allow(dead_code, unused_imports)]
#[path = "lib.rs"]
mod markov_lib;

use std::env;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;

use markov_lib::{
    compare_exact_records, dumps_pretty, estimate_from_bytes, evaluate_exact_bytes,
    evaluate_ternary_boundary, solve_first_passage_bytes, validate_empirical_bytes, write_atomic,
    CONTRACT_V1,
};

fn emit_output(output_path: Option<&Path>, payload_str: &str) -> Result<(), String> {
    match output_path {
        Some(path) => write_atomic(path, payload_str.as_bytes()),
        None => {
            print!("{payload_str}");
            Ok(())
        }
    }
}

fn require_arg_val(args: &[String], idx: &mut usize, flag: &str) -> Result<String, String> {
    if *idx + 1 >= args.len() {
        return Err(format!("missing value for argument {flag}"));
    }
    *idx += 1;
    let v = &args[*idx];
    if v.is_empty() {
        return Err(format!("empty value for argument {flag}"));
    }
    Ok(v.clone())
}

fn cmd_exact(args: &[String]) -> Result<ExitCode, String> {
    let mut setup_path: Option<PathBuf> = None;
    let mut output_path: Option<PathBuf> = None;
    let mut contract = CONTRACT_V1.to_string();
    let mut include_full_states = false;

    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--setup" => {
                if setup_path.is_some() {
                    return Err("duplicate --setup argument".to_string());
                }
                setup_path = Some(PathBuf::from(require_arg_val(args, &mut i, "--setup")?));
            }
            "--output" => {
                if output_path.is_some() {
                    return Err("duplicate --output argument".to_string());
                }
                output_path = Some(PathBuf::from(require_arg_val(args, &mut i, "--output")?));
            }
            "--contract" => {
                contract = require_arg_val(args, &mut i, "--contract")?;
            }
            "--include-full-states" => {
                include_full_states = true;
            }
            other => return Err(format!("unknown exact flag: {other:?}")),
        }
        i += 1;
    }

    let setup = setup_path.ok_or_else(|| "exact requires --setup <FILE>".to_string())?;
    let raw_bytes =
        fs::read(&setup).map_err(|e| format!("failed to read {}: {e}", setup.display()))?;
    let payload = evaluate_exact_bytes(&raw_bytes, &contract, include_full_states)?;
    let rendered = dumps_pretty(&payload);
    emit_output(output_path.as_deref(), &rendered)?;
    Ok(ExitCode::SUCCESS)
}

fn cmd_compare(args: &[String]) -> Result<ExitCode, String> {
    let mut left_path: Option<PathBuf> = None;
    let mut right_path: Option<PathBuf> = None;
    let mut output_path: Option<PathBuf> = None;
    let mut require_full_states = false;

    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--left" => {
                if left_path.is_some() {
                    return Err("duplicate --left argument".to_string());
                }
                left_path = Some(PathBuf::from(require_arg_val(args, &mut i, "--left")?));
            }
            "--right" => {
                if right_path.is_some() {
                    return Err("duplicate --right argument".to_string());
                }
                right_path = Some(PathBuf::from(require_arg_val(args, &mut i, "--right")?));
            }
            "--output" => {
                if output_path.is_some() {
                    return Err("duplicate --output argument".to_string());
                }
                output_path = Some(PathBuf::from(require_arg_val(args, &mut i, "--output")?));
            }
            "--require-full-states" => {
                require_full_states = true;
            }
            other => return Err(format!("unknown compare flag: {other:?}")),
        }
        i += 1;
    }

    let left = left_path.ok_or_else(|| "compare requires --left <FILE>".to_string())?;
    let right = right_path.ok_or_else(|| "compare requires --right <FILE>".to_string())?;
    let left_bytes =
        fs::read(&left).map_err(|e| format!("failed to read {}: {e}", left.display()))?;
    let right_bytes =
        fs::read(&right).map_err(|e| format!("failed to read {}: {e}", right.display()))?;

    let (ok, report) = compare_exact_records(&left_bytes, &right_bytes, require_full_states)?;
    let rendered = dumps_pretty(&report);
    emit_output(output_path.as_deref(), &rendered)?;
    if ok {
        Ok(ExitCode::SUCCESS)
    } else {
        if let Some(diff) = report.obj_get("first_difference") {
            eprintln!("markov_ref compare mismatch: {}", dumps_pretty(diff).trim());
        } else {
            eprintln!("markov_ref compare mismatch");
        }
        Ok(ExitCode::from(1))
    }
}

fn cmd_estimate(args: &[String]) -> Result<ExitCode, String> {
    let mut input_path: Option<PathBuf> = None;
    let mut output_path: Option<PathBuf> = None;

    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--input" | "--setup" => {
                if input_path.is_some() {
                    return Err("duplicate --input/--setup argument".to_string());
                }
                let flag = args[i].clone();
                input_path = Some(PathBuf::from(require_arg_val(args, &mut i, &flag)?));
            }
            "--output" => {
                if output_path.is_some() {
                    return Err("duplicate --output argument".to_string());
                }
                output_path = Some(PathBuf::from(require_arg_val(args, &mut i, "--output")?));
            }
            other => return Err(format!("unknown estimate flag: {other:?}")),
        }
        i += 1;
    }

    let input = input_path.ok_or_else(|| "estimate requires --input <FILE>".to_string())?;
    let raw = fs::read(&input).map_err(|e| format!("failed to read {}: {e}", input.display()))?;
    let record = estimate_from_bytes(&raw)?;
    let rendered = dumps_pretty(&record);
    emit_output(output_path.as_deref(), &rendered)?;
    Ok(ExitCode::SUCCESS)
}

fn cmd_validate_empirical(args: &[String]) -> Result<ExitCode, String> {
    let mut input_path: Option<PathBuf> = None;
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--input" => {
                if input_path.is_some() {
                    return Err("duplicate --input argument".to_string());
                }
                input_path = Some(PathBuf::from(require_arg_val(args, &mut i, "--input")?));
            }
            s if !s.starts_with('-') => {
                if input_path.is_some() {
                    return Err(format!("unexpected extra positional argument {s:?}"));
                }
                input_path = Some(PathBuf::from(s));
            }
            other => return Err(format!("unknown validate-empirical flag: {other:?}")),
        }
        i += 1;
    }

    let input =
        input_path.ok_or_else(|| "validate-empirical requires <FILE> or --input <FILE>".to_string())?;
    let raw = fs::read(&input).map_err(|e| format!("failed to read {}: {e}", input.display()))?;
    validate_empirical_bytes(&raw)?;
    println!("PASS: empirical kernel record validated ({})", input.display());
    Ok(ExitCode::SUCCESS)
}

fn cmd_first_passage(args: &[String]) -> Result<ExitCode, String> {
    let mut input_path: Option<PathBuf> = None;
    let mut output_path: Option<PathBuf> = None;

    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--input" | "--setup" => {
                if input_path.is_some() {
                    return Err("duplicate --input argument".to_string());
                }
                let flag = args[i].clone();
                input_path = Some(PathBuf::from(require_arg_val(args, &mut i, &flag)?));
            }
            "--output" => {
                if output_path.is_some() {
                    return Err("duplicate --output argument".to_string());
                }
                output_path = Some(PathBuf::from(require_arg_val(args, &mut i, "--output")?));
            }
            other => return Err(format!("unknown first-passage flag: {other:?}")),
        }
        i += 1;
    }

    let input = input_path.ok_or_else(|| "first-passage requires --input <FILE>".to_string())?;
    let raw = fs::read(&input).map_err(|e| format!("failed to read {}: {e}", input.display()))?;
    let payload = solve_first_passage_bytes(&raw)?;
    let rendered = dumps_pretty(&payload);
    emit_output(output_path.as_deref(), &rendered)?;
    Ok(ExitCode::SUCCESS)
}

fn cmd_ternary_boundary(args: &[String]) -> Result<ExitCode, String> {
    let mut trace_path: Option<PathBuf> = None;
    let mut output_path: Option<PathBuf> = None;

    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--trace-file" => {
                if trace_path.is_some() {
                    return Err("duplicate --trace-file argument".to_string());
                }
                trace_path = Some(PathBuf::from(require_arg_val(
                    args,
                    &mut i,
                    "--trace-file",
                )?));
            }
            "--output" => {
                if output_path.is_some() {
                    return Err("duplicate --output argument".to_string());
                }
                output_path = Some(PathBuf::from(require_arg_val(args, &mut i, "--output")?));
            }
            other => return Err(format!("unknown ternary-boundary flag: {other:?}")),
        }
        i += 1;
    }

    let payload = evaluate_ternary_boundary(trace_path.as_deref())?;
    let rendered = dumps_pretty(&payload);
    emit_output(output_path.as_deref(), &rendered)?;
    Ok(ExitCode::SUCCESS)
}

fn usage() -> &'static str {
    "usage: markov_ref <exact|compare|estimate|validate-empirical|first-passage|ternary-boundary> [options]"
}

fn run() -> Result<ExitCode, String> {
    let argv: Vec<String> = env::args().skip(1).collect();
    if argv.is_empty() {
        return Err(usage().to_string());
    }
    match argv[0].as_str() {
        "exact" => cmd_exact(&argv[1..]),
        "compare" => cmd_compare(&argv[1..]),
        "estimate" => cmd_estimate(&argv[1..]),
        "validate-empirical" => cmd_validate_empirical(&argv[1..]),
        "first-passage" => cmd_first_passage(&argv[1..]),
        "ternary-boundary" => cmd_ternary_boundary(&argv[1..]),
        "-h" | "--help" | "help" => {
            println!("{}", usage());
            Ok(ExitCode::SUCCESS)
        }
        other => Err(format!("unknown subcommand {other:?}; {}", usage())),
    }
}

fn main() -> ExitCode {
    match run() {
        Ok(code) => code,
        Err(err) => {
            eprintln!("markov_ref error: {err}");
            ExitCode::from(1)
        }
    }
}
