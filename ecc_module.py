# ============================================================
# ecc_module.py
# secp256k1 wallet + signing + verification
# ============================================================

from ecdsa import (
    SigningKey,
    VerifyingKey,
    SECP256k1
)

import hashlib

from eth_hash.auto import keccak


def normalize_private_key(private_key):

    private_key = (
        private_key
        .replace("0x", "")
        .strip()
        .lower()
    )

    if len(private_key) != 64:
        raise ValueError(
            "Private key must be 64 hexadecimal characters."
        )

    return private_key


def private_key_to_public_key(private_key):

    private_key = normalize_private_key(
        private_key
    )

    private_bytes = bytes.fromhex(
        private_key
    )

    signing_key = SigningKey.from_string(
        private_bytes,
        curve=SECP256k1
    )

    verifying_key = (
        signing_key.get_verifying_key()
    )

    # Ethereum-compatible uncompressed public key:
    # 04 + X + Y
    public_key = (
        b"\x04" +
        verifying_key.to_string()
    )

    return "0x" + public_key.hex()


def public_key_to_address(public_key):

    public_key = (
        public_key
        .replace("0x", "")
    )

    public_bytes = bytes.fromhex(
        public_key
    )

    # Remove 04 prefix
    if public_bytes[0] == 4:
        public_bytes = public_bytes[1:]

    digest = keccak(
        public_bytes
    )

    address = (
        "0x" +
        digest[-20:].hex()
    )

    return address


def create_wallet(private_key):

    private_key = normalize_private_key(
        private_key
    )

    public_key = (
        private_key_to_public_key(
            private_key
        )
    )

    address = (
        public_key_to_address(
            public_key
        )
    )

    return {

        "private_key":
            private_key,

        "public_key":
            public_key,

        "wallet_address":
            address

    }


def sign_message(
    private_key,
    message
):

    private_key = normalize_private_key(
        private_key
    )

    signing_key = SigningKey.from_string(
        bytes.fromhex(private_key),
        curve=SECP256k1
    )

    signature = signing_key.sign_deterministic(
        message.encode(),
        hashfunc=hashlib.sha256
    )

    return signature.hex()


def verify_message(
    public_key,
    message,
    signature
):

    try:

        public_key = (
            public_key
            .replace("0x", "")
        )

        # Remove 04 prefix
        if public_key.startswith("04"):
            public_key = public_key[2:]

        verifying_key = (
            VerifyingKey.from_string(
                bytes.fromhex(public_key),
                curve=SECP256k1
            )
        )

        return verifying_key.verify(
            bytes.fromhex(signature),
            message.encode(),
            hashfunc=hashlib.sha256
        )

    except Exception:

        return False