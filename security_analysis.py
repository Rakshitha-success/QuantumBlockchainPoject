import math


# =========================================
# Key Space Calculation
# =========================================

def calculate_key_space(key_bits=256):

    return 2 ** key_bits


# =========================================
# Approximate Brute Force Difficulty
# =========================================

def estimate_brute_force_attempts(key_bits=256):

    return 2 ** key_bits


# =========================================
# Security Summary
# =========================================

def security_summary(
    entropy,
    frequency_status,
    runs_status,
    key_bits=256,
    signature_valid=False,
    blockchain_valid=False
):

    key_space = calculate_key_space(
        key_bits
    )

    return {

        "key_size": key_bits,

        "entropy": entropy,

        "frequency_test": frequency_status,

        "runs_test": runs_status,

        "signature_valid": signature_valid,

        "blockchain_valid": blockchain_valid,

        "key_space": key_space,

        "randomness_tests_pass":

            frequency_status == "PASS"
            and runs_status == "PASS",

        "overall_status":

            "SECURE DEMONSTRATION"
            if (
                entropy >= 0.99
                and frequency_status == "PASS"
                and runs_status == "PASS"
                and signature_valid
                and blockchain_valid
            )
            else "REQUIRES REVIEW"

    }


# =========================================
# Human-readable Key Space
# =========================================

def key_space_description(key_bits=256):

    value = 2 ** key_bits

    digits = len(
        str(value)
    )

    return {

        "key_bits": key_bits,

        "possible_keys": value,

        "decimal_digits": digits,

        "description":
            f"A {key_bits}-bit key has "
            f"2^{key_bits} possible values."

    }