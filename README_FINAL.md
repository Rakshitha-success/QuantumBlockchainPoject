# Quantum Randomness-Based Secure Key Generation Framework for Blockchain Transactions

## Final demonstration version

### Important
- Keep `.env` and `wallet.json` private.
- Do not include `venv/`, `__pycache__/`, or `*.pyc` in submissions.
- The current quantum source uses Qiskit Aer simulation. Do not describe it as physical quantum hardware randomness.
- The local blockchain is an educational Proof-of-Work demonstration. Ethereum Sepolia is used for the real public testnet transaction.

## Setup
1. Copy `.env.example` to `.env` and put your Sepolia RPC URL in it.
2. Install dependencies:
   `pip install -r requirements.txt`
3. Run:
   `python main.py`
4. Open `http://127.0.0.1:5000`

The first Home-page load creates and saves a quantum-derived wallet if `wallet.json` does not exist. Existing wallets are reused.

## Demo order
Home → Dashboard → Analysis → Transactions (local) → Mining → Blockchain → Transactions (real Sepolia)
