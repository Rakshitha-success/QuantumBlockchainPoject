from flask import Flask, render_template, jsonify, request
from datetime import datetime
import hashlib

from real_blockchain import SepoliaBlockchain
from web3 import Web3
from blockchain import blockchain
from wallet_storage import save_wallet, load_wallet


# ============================================================
# SEPOLIA CONNECTION
# ============================================================

sepolia = None

try:
    sepolia = SepoliaBlockchain()
    print("Sepolia connection established.")

except Exception as e:
    print("Sepolia connection unavailable:", e)


# ============================================================
# QUANTUM MODULE
# ============================================================

try:
    from quantum import generate_quantum_key, generate_quantum_bits

except ImportError:
    from quantum_module import generate_quantum_key, generate_quantum_bits


# ============================================================
# FLASK APPLICATION
# ============================================================

app = Flask(__name__)


# ============================================================
# CURRENT WALLET
# ============================================================

current_wallet = load_wallet()

if current_wallet:

    print("=" * 60)
    print("SAVED QUANTUM WALLET LOADED")
    print("Wallet Address:", current_wallet["wallet_address"])
    print("=" * 60)

else:

    print("No saved quantum wallet found.")


# ============================================================
# SECP256K1 CONSTANT
# ============================================================

SECP256K1_ORDER = int(
    "FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141",
    16
)


# ============================================================
# CREATE ETHEREUM WALLET FROM QUANTUM KEY
# ============================================================

def create_wallet_from_quantum_key(quantum_key):

    """
    Converts the 256-bit quantum-generated key
    into a secp256k1 Ethereum-style wallet.
    """

    # --------------------------------------------------------
    # Remove optional 0x
    # --------------------------------------------------------

    private_key_hex = quantum_key.lower().replace("0x", "")

    # Ensure 64 hexadecimal characters
    private_key_hex = private_key_hex.zfill(64)

    if len(private_key_hex) != 64:

        raise ValueError(
            "Quantum key must be exactly 256 bits."
        )

    try:

        private_key_bytes = bytes.fromhex(
            private_key_hex
        )

    except ValueError:

        raise ValueError(
            "Quantum key contains invalid hexadecimal characters."
        )

    private_key_int = int(
        private_key_hex,
        16
    )

    # --------------------------------------------------------
    # Validate secp256k1 range
    # --------------------------------------------------------

    if not (
        1 <= private_key_int < SECP256K1_ORDER
    ):

        raise ValueError(
            "Generated private key is outside the valid secp256k1 range."
        )

    # --------------------------------------------------------
    # ECDSA
    # --------------------------------------------------------

    from ecdsa import SigningKey, SECP256k1

    signing_key = SigningKey.from_string(
        private_key_bytes,
        curve=SECP256k1
    )

    verifying_key = signing_key.get_verifying_key()

    # Ethereum uncompressed public key:
    # 04 + X + Y

    public_key_bytes = (
        b"\x04" +
        verifying_key.to_string()
    )

    public_key_hex = (
        "0x" +
        public_key_bytes.hex()
    )

    # --------------------------------------------------------
    # Ethereum address
    # --------------------------------------------------------

    from eth_hash.auto import keccak

    # Remove 04 prefix
    public_key_without_prefix = (
        public_key_bytes[1:]
    )

    address_hash = keccak(
        public_key_without_prefix
    )

    wallet_address = (
        "0x" +
        address_hash[-20:].hex()
    )

    # --------------------------------------------------------
    # Return wallet
    # --------------------------------------------------------

    return {

        "private_key":
            private_key_hex,

        "public_key":
            public_key_hex,

        "wallet_address":
            wallet_address

    }


# ============================================================
# DIGITAL SIGNATURE
# ============================================================

def sign_transaction(
    private_key_hex,
    message
):

    from ecdsa import SigningKey, SECP256k1

    private_key_bytes = bytes.fromhex(
        private_key_hex
    )

    signing_key = SigningKey.from_string(
        private_key_bytes,
        curve=SECP256k1
    )

    signature = signing_key.sign_deterministic(
        message.encode(),
        hashfunc=hashlib.sha256
    )

    return signature.hex()


# ============================================================
# VERIFY DIGITAL SIGNATURE
# ============================================================

def verify_transaction_signature(
    public_key_hex,
    message,
    signature_hex
):

    try:

        from ecdsa import VerifyingKey, SECP256k1

        public_key_hex = (
            public_key_hex.replace("0x", "")
        )

        # Remove uncompressed public key prefix
        if public_key_hex.startswith("04"):

            public_key_hex = public_key_hex[2:]

        public_key_bytes = bytes.fromhex(
            public_key_hex
        )

        verifying_key = VerifyingKey.from_string(
            public_key_bytes,
            curve=SECP256k1
        )

        signature_bytes = bytes.fromhex(
            signature_hex
        )

        return verifying_key.verify(
            signature_bytes,
            message.encode(),
            hashfunc=hashlib.sha256
        )

    except Exception:

        return False


# ============================================================
# CREATE TRANSACTION MESSAGE
# ============================================================

def create_transaction_message(
    sender,
    receiver,
    amount,
    timestamp
):

    return (
        f"{sender}|"
        f"{receiver}|"
        f"{amount}|"
        f"{timestamp}"
    )


# ============================================================
# HOME
# ============================================================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )


# ============================================================
# DASHBOARD
# ============================================================

@app.route("/dashboard")
def dashboard():

    return render_template(
        "dashboard.html"
    )


# ============================================================
# TRANSACTIONS PAGE
# ============================================================

@app.route("/transactions-page")
def transactions_page():

    return render_template(
        "transaction.html"
    )


# ============================================================
# BLOCKCHAIN PAGE
# ============================================================

@app.route("/blockchain-page")
def blockchain_page():

    return render_template(
        "blockchain.html"
    )


# ============================================================
# MINING PAGE
# ============================================================

@app.route("/mining")
def mining_page():

    return render_template(
        "mining.html"
    )


# ============================================================
# ANALYSIS PAGE
# ============================================================

@app.route("/analysis")
def analysis_page():

    return render_template(
        "analysis.html"
    )


# ============================================================
# ABOUT PAGE
# ============================================================

@app.route("/about")
def about_page():

    return render_template(
        "about.html"
    )


# ============================================================
# GENERATE QUANTUM KEY + WALLET
# ============================================================
@app.route("/generate-key")
def generate_key():

    global current_wallet

    try:

        # ====================================================
        # EXISTING SAVED WALLET
        # ====================================================

        if current_wallet is not None:

            return jsonify({

                "success": True,

                "message":
                    "Existing quantum wallet loaded.",

                "length":
                    256,

                "status":
                    "Wallet Ready",

                "wallet_address":
                    current_wallet[
                        "wallet_address"
                    ],

                "public_key":
                    current_wallet[
                        "public_key"
                    ]

            })


        # ====================================================
        # GENERATE NEW QUANTUM KEY
        # ====================================================

        quantum_key = generate_quantum_key()


        # ====================================================
        # CREATE WALLET
        # ====================================================

        current_wallet = (
            create_wallet_from_quantum_key(
                quantum_key
            )
        )


        # ====================================================
        # SAVE WALLET
        # ====================================================

        save_wallet(
            current_wallet
        )


        print("=" * 60)
        print("NEW QUANTUM WALLET CREATED")
        print(
            "Wallet Address:",
            current_wallet["wallet_address"]
        )
        print("Wallet saved successfully.")
        print("=" * 60)


        # ====================================================
        # RESPONSE
        # ====================================================

        return jsonify({

            "success":
                True,

            "message":
                "New quantum wallet generated and saved.",

            "length":
                256,

            "status":
                "Success",

            "wallet_address":
                current_wallet[
                    "wallet_address"
                ],

            "public_key":
                current_wallet[
                    "public_key"
                ]

        })


    except Exception as e:

        print(
            "WALLET GENERATION ERROR:",
            repr(e)
        )

        return jsonify({

            "success":
                False,

            "message":
                str(e)

        }), 500
        
        

# ============================================================
# CURRENT WALLET
# ============================================================

@app.route("/current-wallet")
def get_current_wallet():

    global current_wallet

    if current_wallet is None:

        return jsonify({

            "success": False,

            "message":
                "No quantum wallet generated yet."

        })

    return jsonify({

        "success": True,

        "wallet_address":
            current_wallet[
                "wallet_address"
            ],

        "public_key":
            current_wallet[
                "public_key"
            ]

    })


# ============================================================
# LOCAL BLOCKCHAIN TRANSACTIONS
# ============================================================

@app.route(
    "/transactions",
    methods=["GET", "POST"]
)
def transactions():

    global current_wallet

    # --------------------------------------------------------
    # GET TRANSACTIONS
    # --------------------------------------------------------

    if request.method == "GET":

        return jsonify(
            blockchain.get_pending_transactions()
        )

    # --------------------------------------------------------
    # CHECK WALLET
    # --------------------------------------------------------

    if current_wallet is None:

        return jsonify({

            "success": False,

            "message":
                "Please generate a quantum wallet first."

        }), 400

    # --------------------------------------------------------
    # READ REQUEST
    # --------------------------------------------------------

    data = request.get_json()

    if not data:

        return jsonify({

            "success": False,

            "message":
                "Invalid transaction data."

        }), 400

    receiver = str(
        data.get(
            "receiver",
            ""
        )
    ).strip()

    amount = data.get(
        "amount"
    )

    # --------------------------------------------------------
    # VALIDATE AMOUNT
    # --------------------------------------------------------

    if receiver == "":

        return jsonify({

            "success": False,

            "message":
                "Receiver address is required."

        }), 400

    try:

        amount = float(amount)

    except (
        TypeError,
        ValueError
    ):

        return jsonify({

            "success": False,

            "message":
                "Amount must be a valid number."

        }), 400

    if amount <= 0:

        return jsonify({

            "success": False,

            "message":
                "Amount must be greater than zero."

        }), 400

    # --------------------------------------------------------
    # SENDER
    # --------------------------------------------------------

    sender = current_wallet[
        "wallet_address"
    ]

    # --------------------------------------------------------
    # TIMESTAMP
    # --------------------------------------------------------

    timestamp = str(
        datetime.now()
    )

    # --------------------------------------------------------
    # CREATE MESSAGE
    # --------------------------------------------------------

    message = create_transaction_message(

        sender,

        receiver,

        amount,

        timestamp

    )

    # --------------------------------------------------------
    # SIGN
    # --------------------------------------------------------

    signature = sign_transaction(

        current_wallet[
            "private_key"
        ],

        message

    )

    # --------------------------------------------------------
    # VERIFY
    # --------------------------------------------------------

    verified = verify_transaction_signature(

        current_wallet[
            "public_key"
        ],

        message,

        signature

    )

    if not verified:

        return jsonify({

            "success": False,

            "message":
                "Digital signature verification failed."

        }), 400

    # --------------------------------------------------------
    # CREATE TRANSACTION
    # --------------------------------------------------------

    transaction = {

        "sender":
            sender,

        "receiver":
            receiver,

        "amount":
            amount,

        "timestamp":
            timestamp,

        "public_key":
            current_wallet[
                "public_key"
            ],

        "signature":
            signature,

        "signature_verified":
            True

    }

    # --------------------------------------------------------
    # ADD TO LOCAL BLOCKCHAIN
    # --------------------------------------------------------

    blockchain.pending_transactions.append(
        transaction
    )

    return jsonify({

        "success": True,

        "message":
            "Transaction signed and added successfully.",

        "transaction":
            transaction

    })


# ============================================================
# MINE LOCAL BLOCK
# ============================================================

@app.route(
    "/mine",
    methods=["POST"]
)
def mine():

    data = request.get_json() or {}

    miner = str(
        data.get(
            "miner",
            ""
        )
    ).strip()

    if miner == "":

        return jsonify({

            "success": False,

            "message":
                "Miner address is required."

        }), 400

    result = (
        blockchain
        .mine_pending_transactions(
            miner
        )
    )

    if result is None:

        return jsonify({

            "success": False,

            "message":
                "No Pending Transactions"

        }), 400

    return jsonify({

        "success": True,

        "message":
            "Block Mined Successfully",

        "mining_time":
            result[
                "mining_time"
            ],

        "block":
            result[
                "block"
            ].index

    })


# ============================================================
# LOCAL BLOCKCHAIN
# ============================================================

@app.route("/blockchain")
def get_blockchain():

    return jsonify(
        blockchain.get_chain()
    )


# ============================================================
# VALIDATE LOCAL BLOCKCHAIN
# ============================================================

@app.route("/validate")
def validate():

    return jsonify({

        "valid":
            blockchain.is_chain_valid()

    })


# ============================================================
# RANDOMNESS ANALYSIS
# ============================================================

@app.route("/analysis-data")
def analysis_data():

    try:

        from analysis import (
            calculate_entropy,
            bit_distribution,
            classical_bits,
            frequency_test,
            runs_test
        )

        # ----------------------------------------------------
        # Quantum randomness
        # ----------------------------------------------------

        quantum_bits = generate_quantum_bits(
            2048,
            batch_size=28
        )

        # ----------------------------------------------------
        # Classical randomness
        # ----------------------------------------------------

        classical = classical_bits(
            2048
        )

        # ----------------------------------------------------
        # Distribution
        # ----------------------------------------------------

        q0, q1 = bit_distribution(
            quantum_bits
        )

        c0, c1 = bit_distribution(
            classical
        )

        # ----------------------------------------------------
        # Entropy
        # ----------------------------------------------------

        q_entropy = calculate_entropy(
            quantum_bits
        )

        c_entropy = calculate_entropy(
            classical
        )

        # ----------------------------------------------------
        # Frequency test
        # ----------------------------------------------------

        q_frequency = frequency_test(
            quantum_bits
        )

        c_frequency = frequency_test(
            classical
        )

        # ----------------------------------------------------
        # Runs test
        # ----------------------------------------------------

        q_runs = runs_test(
            quantum_bits
        )

        c_runs = runs_test(
            classical
        )

        # ----------------------------------------------------
        # Return
        # ----------------------------------------------------

        return jsonify({

            "success": True,

            "quantum": {

                "entropy":
                    round(
                        q_entropy,
                        6
                    ),

                "zeros":
                    q0,

                "ones":
                    q1,

                "frequency_p_value":
                    round(
                        q_frequency,
                        6
                    ),

                "runs_p_value":
                    round(
                        q_runs,
                        6
                    ),

                "frequency_status":
                    "PASS"
                    if q_frequency >= 0.01
                    else "FAIL",

                "runs_status":
                    "PASS"
                    if q_runs >= 0.01
                    else "FAIL"

            },

            "classical": {

                "entropy":
                    round(
                        c_entropy,
                        6
                    ),

                "zeros":
                    c0,

                "ones":
                    c1,

                "frequency_p_value":
                    round(
                        c_frequency,
                        6
                    ),

                "runs_p_value":
                    round(
                        c_runs,
                        6
                    ),

                "frequency_status":
                    "PASS"
                    if c_frequency >= 0.01
                    else "FAIL",

                "runs_status":
                    "PASS"
                    if c_runs >= 0.01
                    else "FAIL"

            }

        })

    except Exception as e:

        print(
            "ANALYSIS ERROR:",
            repr(e)
        )

        return jsonify({

            "success": False,

            "message":
                str(e)

        }), 500


# ============================================================
# SEPOLIA NETWORK STATUS
# ============================================================

@app.route("/network-status")
def network_status():

    if sepolia is None:

        return jsonify({

            "success": False,

            "message":
                "Sepolia is not configured."

        })

    try:

        return jsonify({

            "success": True,

            **sepolia.network_info()

        })

    except Exception as e:

        return jsonify({

            "success": False,

            "message":
                str(e)

        }), 500


# ============================================================
# SEPOLIA WALLET BALANCE
# ============================================================

@app.route("/real-balance")
def real_balance():

    global current_wallet

    if current_wallet is None:

        return jsonify({

            "success": False,

            "message":
                "Generate a quantum wallet first."

        }), 400

    if sepolia is None:

        return jsonify({

            "success": False,

            "message":
                "Sepolia is not configured."

        }), 400

    try:

        balance = sepolia.get_balance(

            current_wallet[
                "wallet_address"
            ]

        )

        return jsonify({

            "success": True,

            "address":
                current_wallet[
                    "wallet_address"
                ],

            "balance_eth":
                str(balance)

        })

    except Exception as e:

        return jsonify({

            "success": False,

            "message":
                str(e)

        }), 500


# ============================================================
# REAL SEPOLIA TRANSACTION
# ============================================================
@app.route("/real-transaction", methods=["POST"])
def real_transaction():

    global current_wallet

    if current_wallet is None:

        return jsonify({
            "success": False,
            "message": "Generate a quantum wallet first."
        }), 400

    if sepolia is None:

        return jsonify({
            "success": False,
            "message": "Sepolia is not configured."
        }), 400

    try:

        data = request.get_json()

        receiver = str(
            data.get("receiver", "")
        ).strip()

        amount = float(
            data.get("amount", 0)
        )

        # -----------------------------
        # VALIDATE RECEIVER
        # -----------------------------

        if not receiver:

            return jsonify({
                "success": False,
                "message": "Receiver address is required."
            }), 400

        if not Web3.is_address(receiver):

            return jsonify({
                "success": False,
                "message": "Invalid Ethereum address."
            }), 400

        # -----------------------------
        # VALIDATE AMOUNT
        # -----------------------------

        if amount <= 0:

            return jsonify({
                "success": False,
                "message": "Amount must be greater than zero."
            }), 400

        print("=" * 60)
        print("REAL SEPOLIA TRANSACTION")
        print("=" * 60)

        print("Sender:")
        print(current_wallet["wallet_address"])

        print("Receiver:")
        print(receiver)

        print("Amount:")
        print(amount, "ETH")

        # -----------------------------
        # BROADCAST TRANSACTION
        # -----------------------------

        result = sepolia.send_transaction(
            current_wallet["private_key"],
            receiver,
            amount
        )

        transaction_hash = result[
            "transaction_hash"
        ]

        print("Transaction broadcast successfully.")
        print("Transaction Hash:")
        print(transaction_hash)

        # -----------------------------
        # WAIT FOR BLOCKCHAIN RECEIPT
        # -----------------------------

        confirmation = sepolia.wait_for_confirmation(
            transaction_hash,
            timeout=120
        )

        print("Transaction receipt received.")
        print("Block:", confirmation["block_number"])
        print("Status:", confirmation["status"])
        print("Gas Used:", confirmation["gas_used"])

        # -----------------------------
        # CHECK ON-CHAIN STATUS
        # -----------------------------

        if confirmation["status"] == 1:

            return jsonify({

                "success": True,

                "message":
                    "Real Sepolia transaction confirmed.",

                **result,

                **confirmation
            })

        else:

            return jsonify({

                "success": False,

                "message":
                    "Transaction was included in a block "
                    "but failed on-chain.",

                **result,

                **confirmation
            }), 400

    except Exception as e:

        print("=" * 60)
        print("REAL TRANSACTION ERROR")
        print("=" * 60)

        print(repr(e))

        return jsonify({

            "success": False,

            "message": str(e)

        }), 500
# ============================================================
# DASHBOARD DATA
# ============================================================

@app.route("/dashboard-data")
def dashboard_data():

    global current_wallet

    try:

        # ----------------------------------------------------
        # BASIC COUNTERS
        # ----------------------------------------------------

        keys_generated = (
            1 if current_wallet else 0
        )

        wallets_created = (
            1 if current_wallet else 0
        )

        blocks_created = len(
            blockchain.chain
        )

        pending_transactions = len(
            blockchain.pending_transactions
        )

        # ----------------------------------------------------
        # QUANTUM ENTROPY
        # ----------------------------------------------------

        quantum_entropy = None

        if current_wallet:

            from analysis import (
                calculate_entropy
            )

            quantum_bits = (
                generate_quantum_bits(
                    2048
                )
            )

            quantum_entropy = round(
                calculate_entropy(
                    quantum_bits
                ),
                6
            )

        # ----------------------------------------------------
        # ACTIVITY
        # ----------------------------------------------------

        activity = []

        if current_wallet:

            activity.append(
                "✓ Quantum wallet generated"
            )

        if pending_transactions > 0:

            activity.append(
                f"✓ {pending_transactions} "
                f"transaction(s) waiting for mining"
            )

        # ----------------------------------------------------
        # COUNT LOCAL BLOCKCHAIN TRANSACTIONS
        # ----------------------------------------------------

        total_transactions = 0

        for block in blockchain.chain:

            if hasattr(
                block,
                "transactions"
            ):

                total_transactions += len(
                    block.transactions
                )

            elif hasattr(
                block,
                "data"
            ):

                data = block.data

                if isinstance(
                    data,
                    list
                ):

                    total_transactions += len(
                        data
                    )

        if total_transactions > 0:

            activity.append(
                "✓ Transaction included in blockchain"
            )

        if blocks_created > 1:

            activity.append(
                "✓ Block mined successfully"
            )

        if not activity:

            activity.append(
                "No activity yet."
            )

        # ----------------------------------------------------
        # SECURITY
        # ----------------------------------------------------

        security = (
            "HIGH"
            if current_wallet
            else "WAITING"
        )

        # ----------------------------------------------------
        # RETURN
        # ----------------------------------------------------

        return jsonify({

            "success": True,

            "keys_generated":
                keys_generated,

            "wallets_created":
                wallets_created,

            "blocks_created":
                blocks_created,

            "pending_transactions":
                pending_transactions,

            "network":
                "ONLINE",

            "security":
                security,

            "quantum_entropy":
                quantum_entropy,

            "activity":
                activity

        })

    except Exception as e:

        print(
            "DASHBOARD ERROR:",
            repr(e)
        )

        return jsonify({

            "success": False,

            "message":
                str(e)

        }), 500


# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )