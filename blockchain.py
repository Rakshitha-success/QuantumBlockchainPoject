import hashlib
import json
import time
from datetime import datetime

from wallet import verify_signature


class Block:

    def __init__(
        self,
        index,
        transactions,
        timestamp,
        previous_hash,
        nonce=0
    ):

        self.index = index
        self.transactions = transactions
        self.timestamp = timestamp
        self.previous_hash = previous_hash
        self.nonce = nonce

        self.hash = self.calculate_hash()

    # --------------------------------
    # Calculate Block Hash
    # --------------------------------

    def calculate_hash(self):

        block_string = json.dumps(
            {
                "index": self.index,
                "transactions": self.transactions,
                "timestamp": self.timestamp,
                "previous_hash": self.previous_hash,
                "nonce": self.nonce
            },
            sort_keys=True
        )

        return hashlib.sha256(
            block_string.encode()
        ).hexdigest()


class Blockchain:

    difficulty = 4

    mining_reward = 6.25

    def __init__(self):

        self.chain = []

        self.pending_transactions = []

        self.create_genesis_block()

    # --------------------------------
    # Genesis Block
    # --------------------------------

    def create_genesis_block(self):

        genesis = Block(
            0,
            [],
            str(datetime.now()),
            "0"
        )

        self.chain.append(genesis)

    # --------------------------------
    # Latest Block
    # --------------------------------

    def get_latest_block(self):

        return self.chain[-1]

    # --------------------------------
    # Add Signed Transaction
    # --------------------------------

    def add_transaction(
        self,
        sender,
        receiver,
        amount,
        signature=None,
        public_key=None
    ):

        transaction = {

            "sender": sender,

            "receiver": receiver,

            "amount": amount,

            "timestamp": str(datetime.now()),

            "signature": signature,

            "public_key": public_key

        }

        # If this is a normal demo/system transaction,
        # allow it without signature.
        if sender != "SYSTEM":

            if not signature or not public_key:

                return {
                    "success": False,
                    "message": "Transaction requires a digital signature."
                }

            # Data that was signed
            message = (
                f"{sender}|"
                f"{receiver}|"
                f"{amount}|"
                f"{transaction['timestamp']}"
            )

            valid = verify_signature(
                public_key,
                message,
                signature
            )

            if not valid:

                return {
                    "success": False,
                    "message": "Invalid digital signature."
                }

        self.pending_transactions.append(transaction)

        return {
            "success": True,
            "message": "Transaction added successfully.",
            "transaction": transaction
        }

    # --------------------------------
    # Proof of Work
    # --------------------------------

    def proof_of_work(self, block):

        block.nonce = 0

        calculated_hash = block.calculate_hash()

        while not calculated_hash.startswith(
            "0" * Blockchain.difficulty
        ):

            block.nonce += 1

            calculated_hash = block.calculate_hash()

        block.hash = calculated_hash

        return calculated_hash

    # --------------------------------
    # Mine Pending Transactions
    # --------------------------------

    def mine_pending_transactions(self, miner_address):

        if len(self.pending_transactions) == 0:

            return None

        reward_transaction = {

            "sender": "SYSTEM",

            "receiver": miner_address,

            "amount": Blockchain.mining_reward,

            "timestamp": str(datetime.now()),

            "signature": None,

            "public_key": None

        }

        transactions_for_block = (
            self.pending_transactions.copy()
        )

        transactions_for_block.append(
            reward_transaction
        )

        new_block = Block(

            len(self.chain),

            transactions_for_block,

            str(datetime.now()),

            self.get_latest_block().hash

        )

        start_time = time.time()

        self.proof_of_work(new_block)

        mining_time = round(
            time.time() - start_time,
            2
        )

        self.chain.append(new_block)

        self.pending_transactions = []

        return {

            "block": new_block,

            "mining_time": mining_time

        }

    # --------------------------------
    # Validate Blockchain
    # --------------------------------

    def is_chain_valid(self):

        for i in range(1, len(self.chain)):

            current = self.chain[i]

            previous = self.chain[i - 1]

            # Verify block hash
            if current.hash != current.calculate_hash():

                return False

            # Verify previous hash
            if current.previous_hash != previous.hash:

                return False

            # Verify signed transactions
            for transaction in current.transactions:

                if transaction["sender"] == "SYSTEM":

                    continue

                signature = transaction.get("signature")

                public_key = transaction.get("public_key")

                if not signature or not public_key:

                    return False

                message = (
                    f"{transaction['sender']}|"
                    f"{transaction['receiver']}|"
                    f"{transaction['amount']}|"
                    f"{transaction['timestamp']}"
                )

                if not verify_signature(
                    public_key,
                    message,
                    signature
                ):

                    return False

        return True

    # --------------------------------
    # Blockchain Explorer Data
    # --------------------------------

    def get_chain(self):

        result = []

        for block in self.chain:

            result.append({

                "index": block.index,

                "timestamp": block.timestamp,

                "transactions": block.transactions,

                "previous_hash": block.previous_hash,

                "hash": block.hash,

                "nonce": block.nonce

            })

        return result

    # --------------------------------
    # Pending Transactions
    # --------------------------------

    def get_pending_transactions(self):

        return self.pending_transactions


blockchain = Blockchain()