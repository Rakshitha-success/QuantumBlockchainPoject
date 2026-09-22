# ============================================================
# key_module.py
# Quantum bit -> 256-bit blockchain private key
# ============================================================

SECP256K1_ORDER = int(
    "FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141",
    16
)


def bits_to_integer(bits):
    """
    Convert binary string to integer.
    """

    if not bits:
        raise ValueError("Bit sequence is empty.")

    if any(bit not in "01" for bit in bits):
        raise ValueError("Bit sequence must contain only 0 and 1.")

    return int(bits, 2)


def bits_to_private_key(bits):
    """
    Convert exactly 256 random bits into a valid
    secp256k1 private key.

    Returns 64 hexadecimal characters.
    """

    if len(bits) != 256:
        raise ValueError(
            "Blockchain private key generation requires exactly 256 bits."
        )

    private_key_int = bits_to_integer(bits)

    # secp256k1 private key range:
    # 1 <= private key < curve order
    if not (
        1 <= private_key_int < SECP256K1_ORDER
    ):
        raise ValueError(
            "Generated value is outside the valid secp256k1 range."
        )

    return format(
        private_key_int,
        "064x"
    )


def private_key_to_bytes(private_key_hex):
    """
    Convert hexadecimal private key to 32 bytes.
    """

    private_key_hex = (
        private_key_hex
        .replace("0x", "")
        .strip()
    )

    if len(private_key_hex) != 64:
        raise ValueError(
            "Private key must contain exactly 64 hexadecimal characters."
        )

    return bytes.fromhex(private_key_hex)


def generate_quantum_key(generate_quantum_bits):
    """
    Generate exactly 256 quantum bits and convert them
    into a valid secp256k1 private key.
    """

    while True:

        bits = generate_quantum_bits(256)

        try:

            private_key = bits_to_private_key(
                bits
            )

            return private_key

        except ValueError:

            # Extremely unlikely case where the
            # generated integer is invalid.
            continue