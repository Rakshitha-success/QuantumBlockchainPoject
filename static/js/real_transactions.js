// ============================================================
// REAL ETHEREUM SEPOLIA TRANSACTION
// ============================================================

const realReceiver = document.getElementById("realReceiver");
const realAmount = document.getElementById("realAmount");
const realSendButton = document.getElementById("realSendButton");
const realResult = document.getElementById("realResult");


// ------------------------------------------------------------
// Send Real Sepolia Transaction
// ------------------------------------------------------------

async function sendRealTransaction() {

    const receiver = realReceiver.value.trim();
    const amount = realAmount.value.trim();

    // Check receiver address
    if (!receiver) {
        alert("Enter a Sepolia receiver address.");
        return;
    }

    // Check amount
    if (!amount || Number(amount) <= 0) {
        alert("Enter a valid ETH amount.");
        return;
    }

    // Disable button while transaction is processing
    realSendButton.disabled = true;
    realSendButton.innerText = "Broadcasting...";

    realResult.innerText =
        "Signing and broadcasting transaction. Please wait...";

    try {

        // Send request to Flask backend
        const response = await fetch("/real-transaction", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                receiver: receiver,
                amount: Number(amount)
            })
        });


        // Convert response to JSON
        const data = await response.json();


        console.log("Server response:", data);


        // Check for backend error
        if (!response.ok || data.success === false) {

            throw new Error(
                data.message || "Transaction failed."
            );
        }


        // ----------------------------------------------------
        // Transaction successful
        // ----------------------------------------------------

        const explorerUrl =
            `https://sepolia.etherscan.io/tx/${data.transaction_hash}`;


        realResult.innerHTML = `

            <div class="transaction-success">

                <h3>✓ Transaction Confirmed</h3>

                <p>
                    <strong>Transaction Hash:</strong><br>
                    ${data.transaction_hash}
                </p>

                <p>
                    <strong>Block Number:</strong>
                    ${data.block_number}
                </p>

                <p>
                    <strong>Status:</strong>
                    ${data.status === 1 ? "Success" : "Failed"}
                </p>

                <p>
                    <strong>Gas Used:</strong>
                    ${data.gas_used}
                </p>

                <p>
                    <strong>Sender:</strong><br>
                    ${data.sender}
                </p>

                <p>
                    <strong>Receiver:</strong><br>
                    ${data.receiver}
                </p>

                <p>
                    <strong>Amount:</strong>
                    ${data.amount_eth} ETH
                </p>

                <p>
                    <strong>Network:</strong>
                    Ethereum Sepolia
                </p>

                <br>

                <a
                    href="${explorerUrl}"
                    target="_blank"
                    rel="noopener noreferrer"
                >
                    🔎 View Transaction on Sepolia Etherscan
                </a>

            </div>
        `;


    } catch (error) {

        // ----------------------------------------------------
        // Transaction failed
        // ----------------------------------------------------

        console.error(
            "Real transaction error:",
            error
        );


        realResult.innerHTML = `

            <div class="transaction-error">

                <h3>❌ Transaction Failed</h3>

                <p>
                    ${error.message}
                </p>

            </div>
        `;


    } finally {

        // Enable button again
        realSendButton.disabled = false;

        realSendButton.innerText =
            "Send Real Sepolia Transaction";
    }
}


// ------------------------------------------------------------
// IMPORTANT: Connect button to function
// ------------------------------------------------------------

if (realSendButton) {

    realSendButton.addEventListener(
        "click",
        sendRealTransaction
    );

} else {

    console.error(
        "Send button with ID 'realSendButton' was not found."
    );
}