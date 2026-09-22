import os
import time

from dotenv import load_dotenv
from web3 import Web3
from eth_account import Account

load_dotenv()


class SepoliaBlockchain:

    def __init__(self):

        self.rpc_url = os.getenv("SEPOLIA_RPC_URL")

        if not self.rpc_url:
            raise ValueError(
                "SEPOLIA_RPC_URL is not configured in .env"
            )

        self.w3 = Web3(
            Web3.HTTPProvider(
                self.rpc_url,
                request_kwargs={"timeout": 30}
            )
        )

        if not self.w3.is_connected():
            raise ConnectionError(
                "Unable to connect to Sepolia RPC."
            )

    # --------------------------------------------------
    # NETWORK INFORMATION
    # --------------------------------------------------

    def network_info(self):

        return {
            "connected": self.w3.is_connected(),
            "chain_id": self.w3.eth.chain_id,
            "latest_block": self.w3.eth.block_number
        }

    # --------------------------------------------------
    # WALLET BALANCE
    # --------------------------------------------------

    def get_balance(self, address):

        checksum_address = self.w3.to_checksum_address(
            address
        )

        balance = self.w3.eth.get_balance(
            checksum_address
        )

        return self.w3.from_wei(
            balance,
            "ether"
        )

    # --------------------------------------------------
    # SEND TRANSACTION
    # --------------------------------------------------

    def send_transaction(
        self,
        private_key,
        receiver,
        amount_eth
    ):

        account = Account.from_key(private_key)

        sender = account.address

        receiver = self.w3.to_checksum_address(
            receiver
        )

        amount_wei = self.w3.to_wei(
            amount_eth,
            "ether"
        )

        balance = self.w3.eth.get_balance(
            sender
        )

        # Estimate gas
        gas_limit = 21000

        gas_price = self.w3.eth.gas_price

        gas_cost = gas_limit * gas_price

        required_balance = amount_wei + gas_cost

        if balance < required_balance:

            raise ValueError(
                "Insufficient Sepolia ETH. "
                f"Required: "
                f"{self.w3.from_wei(required_balance, 'ether')} ETH, "
                f"Available: "
                f"{self.w3.from_wei(balance, 'ether')} ETH"
            )

        # Get pending nonce
        nonce = self.w3.eth.get_transaction_count(
            sender,
            "pending"
        )

        transaction = {
            "chainId": self.w3.eth.chain_id,
            "nonce": nonce,
            "to": receiver,
            "value": amount_wei,
            "gas": gas_limit,
            "gasPrice": gas_price
        }

        # Sign locally
        signed_transaction = (
            self.w3.eth.account.sign_transaction(
                transaction,
                private_key
            )
        )

        # Broadcast
        tx_hash = self.w3.eth.send_raw_transaction(
            signed_transaction.raw_transaction
        )

        return {
            "transaction_hash": tx_hash.hex(),
            "sender": sender,
            "receiver": receiver,
            "amount_eth": str(amount_eth),
            "nonce": nonce,
            "chain_id": self.w3.eth.chain_id
        }

    # --------------------------------------------------
    # WAIT FOR CONFIRMATION
    # --------------------------------------------------

    def wait_for_confirmation(
        self,
        transaction_hash,
        timeout=120
    ):

        start_time = time.time()

        while True:

            try:

                receipt = (
                    self.w3.eth.get_transaction_receipt(
                        transaction_hash
                    )
                )

                if receipt is not None:

                    return {
                        "transaction_hash": transaction_hash,
                        "block_number": receipt.blockNumber,
                        "status": receipt.status,
                        "gas_used": receipt.gasUsed
                    }

            except Exception as e:

                print(
                    "Receipt check temporarily failed:",
                    repr(e)
                )

            if time.time() - start_time > timeout:

                raise TimeoutError(
                    "Transaction was broadcast, "
                    "but confirmation was not received "
                    "within the timeout period."
                )

            time.sleep(3)

    # --------------------------------------------------
    # GET TRANSACTION
    # --------------------------------------------------

    def get_transaction(
        self,
        transaction_hash
    ):

        tx = self.w3.eth.get_transaction(
            transaction_hash
        )

        return {

            "hash": tx.hash.hex(),

            "from": tx["from"],

            "to": tx["to"],

            "value": str(
                self.w3.from_wei(
                    tx["value"],
                    "ether"
                )
            ),

            "block": tx["blockNumber"]
        }