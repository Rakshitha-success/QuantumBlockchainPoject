# ============================================================
# analysis.py
# Quantum vs Classical Randomness Analysis
# ============================================================

import math
import secrets


# ============================================================
# 1. SHANNON ENTROPY
# ============================================================

def calculate_entropy(bits):
    """
    Calculate Shannon entropy for a binary sequence.

    Maximum entropy for a binary source is 1 bit per bit
    when the probability of 0 and 1 is approximately equal.
    """

    if not bits:
        return 0.0

    zeros = bits.count("0")
    ones = bits.count("1")

    total = len(bits)

    p0 = zeros / total
    p1 = ones / total

    entropy = 0.0

    if p0 > 0:
        entropy -= p0 * math.log2(p0)

    if p1 > 0:
        entropy -= p1 * math.log2(p1)

    return entropy


# ============================================================
# 2. BIT DISTRIBUTION
# ============================================================

def bit_distribution(bits):
    """
    Return the number of 0s and 1s in the sequence.
    """

    zeros = bits.count("0")
    ones = bits.count("1")

    return zeros, ones


# ============================================================
# 3. CLASSICAL RANDOMNESS
# ============================================================

def classical_bits(n=2048):
    """
    Generate a classical cryptographically secure random
    binary sequence using Python's secrets module.

    This is used as the classical baseline.
    """

    bits = ""

    for _ in range(n):
        bits += str(secrets.randbits(1))

    return bits


# ============================================================
# 4. FREQUENCY MONOBIT TEST
# ============================================================

def frequency_test(bits):
    """
    Frequency Monobit Test.

    Checks whether the number of 0s and 1s is approximately
    equal.

    Returns:
        p-value
    """

    n = len(bits)

    if n == 0:
        return 0.0

    # Convert bits:
    # 1 -> +1
    # 0 -> -1

    total = 0

    for bit in bits:

        if bit == "1":
            total += 1

        else:
            total -= 1

    # Normalized test statistic

    s_obs = abs(total) / math.sqrt(n)

    # P-value

    p_value = math.erfc(
        s_obs / math.sqrt(2)
    )

    return p_value


# ============================================================
# 5. RUNS TEST
# ============================================================

def runs_test(bits):
    """
    Runs Test.

    Checks whether transitions between 0 and 1 occur
    at an expected rate.

    Returns:
        p-value
    """

    n = len(bits)

    if n < 2:
        return 0.0

    # Proportion of ones

    ones = bits.count("1")

    pi = ones / n

    # Required condition for the runs test

    if abs(pi - 0.5) >= (2 / math.sqrt(n)):
        return 0.0

    # Count runs

    runs = 1

    for i in range(1, n):

        if bits[i] != bits[i - 1]:
            runs += 1

    # Expected number of runs

    expected_runs = (
        2 * n * pi * (1 - pi)
    )

    # Variance

    variance = (
        2
        * n
        * pi
        * (1 - pi)
        * (
            2
            * n
            * pi
            * (1 - pi)
            - 1
        )
        / (n - 1)
    )

    # Protect against numerical problems

    if variance <= 0:
        return 0.0

    # Z statistic

    z = abs(
        runs - expected_runs
    ) / math.sqrt(variance)

    # P-value

    p_value = math.erfc(
        z / math.sqrt(2)
    )

    return p_value


# ============================================================
# 6. TEST STATUS
# ============================================================

def test_status(p_value, alpha=0.01):
    """
    Determine whether a statistical test passes.

    Convention:
        p-value >= 0.01 -> PASS
        p-value < 0.01  -> FAIL
    """

    if p_value >= alpha:
        return "PASS"

    return "FAIL"


# ============================================================
# 7. COMPLETE ANALYSIS
# ============================================================

def analyze_randomness(bits):
    """
    Perform complete randomness analysis on a bit sequence.

    Returns a dictionary containing:

    - entropy
    - number of zeros
    - number of ones
    - frequency test p-value
    - runs test p-value
    - test status
    """

    zeros, ones = bit_distribution(bits)

    entropy = calculate_entropy(bits)

    frequency_p_value = frequency_test(bits)

    runs_p_value = runs_test(bits)

    return {

        "entropy":
            round(entropy, 6),

        "zeros":
            zeros,

        "ones":
            ones,

        "frequency_p_value":
            round(
                frequency_p_value,
                6
            ),

        "runs_p_value":
            round(
                runs_p_value,
                6
            ),

        "frequency_status":
            test_status(
                frequency_p_value
            ),

        "runs_status":
            test_status(
                runs_p_value
            )

    }


# ============================================================
# 8. QUANTUM VS CLASSICAL COMPARISON
# ============================================================

def compare_randomness(
    quantum_bits,
    classical_random_bits
):
    """
    Compare quantum-generated bits with classical
    cryptographically secure random bits.
    """

    quantum_result = analyze_randomness(
        quantum_bits
    )

    classical_result = analyze_randomness(
        classical_random_bits
    )

    entropy_difference = (
        quantum_result["entropy"]
        -
        classical_result["entropy"]
    )

    return {

        "quantum":
            quantum_result,

        "classical":
            classical_result,

        "entropy_difference":
            round(
                entropy_difference,
                6
            )

    }


# ============================================================
# 9. COMMAND-LINE TEST
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("QUANTUM VS CLASSICAL RANDOMNESS ANALYSIS")
    print("=" * 60)

    # Generate classical random sequence

    classical = classical_bits(2048)

    print("\nClassical Randomness")
    print("-" * 30)

    classical_result = analyze_randomness(
        classical
    )

    print(
        "Entropy:",
        classical_result["entropy"]
    )

    print(
        "0 Bits:",
        classical_result["zeros"]
    )

    print(
        "1 Bits:",
        classical_result["ones"]
    )

    print(
        "Frequency Test:",
        classical_result["frequency_status"],
        "(p =",
        classical_result["frequency_p_value"],
        ")"
    )

    print(
        "Runs Test:",
        classical_result["runs_status"],
        "(p =",
        classical_result["runs_p_value"],
        ")"
    )

    print("\n" + "=" * 60)

    print(
        "analysis.py loaded successfully."
    )