# ============================================================
# classical_module.py
# Classical Cryptographically Secure Key Generation
# ============================================================

import secrets

from key_module import SECP256K1_ORDER
from ecc_module import create_wallet


# ============================================================
# GENERATE CLASSICAL RANDOM BITS
# ============================================================

def generate_classical_bits(n_bits=2048):
    """
    Generate cryptographically secure classical random bits.

    Python's secrets module uses the operating system's
    cryptographically secure random source.

    This is used as the classical baseline for comparison
    with the quantum-circuit-generated sequence.
    """

    if not isinstance(n_bits, int) or n_bits <= 0:
        raise ValueError(
            "n_bits must be a positive integer."
        )

    return "".join(
        str(secrets.randbits(1))
        for _ in range(n_bits)
    )


# ============================================================
# GENERATE CLASSICAL PRIVATE KEY
# ============================================================

def generate_classical_private_key():
    """
    Generate a valid 256-bit secp256k1 private key.

    The randomness source is Python's cryptographically
    secure secrets module.
    """

    while True:

        private_key_int = (
            secrets.randbelow(
                SECP256K1_ORDER - 1
            ) + 1
        )

        if 1 <= private_key_int < SECP256K1_ORDER:

            return format(
                private_key_int,
                "064x"
            )


# ============================================================
# GENERATE CLASSICAL WALLET
# ============================================================

def generate_classical_wallet():
    """
    Generate an Ethereum-compatible wallet using
    classical cryptographically secure randomness.
    """

    private_key = (
        generate_classical_private_key()
    )

    wallet = create_wallet(
        private_key
    )

    wallet["generation_method"] = (
        "Classical Cryptographically Secure Randomness"
    )

    wallet["key_size"] = 256

    return wallet