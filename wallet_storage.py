import json
import os

WALLET_FILE = "wallet.json"


def save_wallet(wallet):
    """
    Save the current wallet locally.
    This file contains the private key, so NEVER upload it to GitHub
    or share it publicly.
    """

    with open(WALLET_FILE, "w") as file:
        json.dump(wallet, file, indent=4)

    print("Wallet saved successfully.")


def load_wallet():
    """
    Load the previously saved wallet.
    Returns None if no wallet exists.
    """

    if not os.path.exists(WALLET_FILE):
        return None

    try:
        with open(WALLET_FILE, "r") as file:
            wallet = json.load(file)

        required_fields = [
            "private_key",
            "public_key",
            "wallet_address"
        ]

        if not all(field in wallet for field in required_fields):
            print("Invalid wallet file.")
            return None

        return wallet

    except Exception as e:
        print("Wallet loading error:", e)
        return None