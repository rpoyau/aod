#![forbid(unsafe_code)]
//! Standalone zero-dependency Rust exact rational and empirical stochastic reference
//! for AOD (`rpoyau/aod/markov`).
//!
//! Enforces `#![forbid(unsafe_code)]`, zero external crates, and zero floating-point types.

#[path = "empirical.rs"]
pub mod empirical;
#[path = "exact.rs"]
pub mod exact;
#[path = "first_passage.rs"]
pub mod first_passage;
#[path = "json.rs"]
pub mod json;
#[path = "rational.rs"]
pub mod rational;
#[path = "sha256.rs"]
pub mod sha256;
#[path = "ternary.rs"]
pub mod ternary;

pub use empirical::{estimate_from_bytes, validate_empirical_bytes, validate_empirical_value};
pub use exact::{compare_exact_records, evaluate_exact_bytes, CONTRACT_FULL_STATE_V1, CONTRACT_V1};
pub use first_passage::{solve_first_passage_bytes, FIRST_PASSAGE_CONTRACT_V1};
pub use json::{dumps_compact, dumps_pretty, parse_strict_json_bytes, write_atomic, JsonValue};
pub use rational::{solve_linear_system, BigInt, BigRational, BigUint};
pub use sha256::sha256_hex;
pub use ternary::{evaluate_ternary_boundary, TERNARY_BOUNDARY_CONTRACT_V1};

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn sha256_matches_nist_vectors() {
        assert_eq!(
            sha256_hex(b""),
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        );
        assert_eq!(
            sha256_hex(b"abc"),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        );
    }

    #[test]
    fn big_rational_large_comparison_never_overflows() {
        // 200-digit denominators that would overflow 128-bit fixed integers.
        let d_base = "100000000000000000000000000000000000000000000000001";
        let d1 = BigUint::from_dec_str(d_base).unwrap();
        let d2 = d1.add_u32(2);
        let r1 = BigRational::new(BigInt::one(), d1).unwrap();
        let r2 = BigRational::new(BigInt::one(), d2).unwrap();
        assert!(r1 > r2);
        let diff = r1.sub_ref(&r2);
        assert!(diff.is_positive());
    }

    #[test]
    fn linear_solve_gamblers_ruin() {
        // Simple symmetric walk on {0, 1, 2, 3} with targets {0, 3}, transient {1, 2}.
        let input = br#"{
            "state_space": [0, 1, 2, 3],
            "target_states": [0, 3],
            "transitions": {
                "0": {"0": "1"},
                "1": {"0": "1/2", "2": "1/2"},
                "2": {"1": "1/2", "3": "1/2"},
                "3": {"3": "1"}
            }
        }"#;
        let out = solve_first_passage_bytes(input).unwrap();
        let ht = out.obj_req("$", "expected_hitting_times").unwrap();
        assert_eq!(ht.obj_req("ht", "1").unwrap().as_str("ht.1").unwrap(), "2");
        assert_eq!(ht.obj_req("ht", "2").unwrap().as_str("ht.2").unwrap(), "2");
        let hp = out.obj_req("$", "hitting_probabilities").unwrap();
        let hp1 = hp.obj_req("hp", "1").unwrap();
        assert_eq!(hp1.obj_req("hp1", "0").unwrap().as_str("hp1.0").unwrap(), "2/3");
        assert_eq!(hp1.obj_req("hp1", "3").unwrap().as_str("hp1.3").unwrap(), "1/3");
    }
}
