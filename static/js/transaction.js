const sender = document.getElementById("sender");
const receiver = document.getElementById("receiver");
const amount = document.getElementById("amount");

const sendBtn =
    document.getElementById("sendTransaction");

const history =
    document.getElementById("history");


// ==================================================
// LOAD CURRENT QUANTUM WALLET
// ==================================================

async function loadCurrentWallet() {

    try {

        const response =
            await fetch("/current-wallet");

        const data =
            await response.json();


        if (data.success) {

            sender.value =
                data.wallet_address;

            sender.placeholder =
                "Quantum wallet address";

        }

        else {

            sender.value = "";

            sender.placeholder =
                "Generate a quantum wallet first";

        }

    }

    catch (error) {

        console.error(
            "Wallet loading error:",
            error
        );

        sender.value = "";

        sender.placeholder =
            "Generate a quantum wallet first";

    }

}


// ==================================================
// LOAD PENDING TRANSACTIONS
// ==================================================

async function loadTransactions() {

    try {

        const response =
            await fetch("/transactions");

        const data =
            await response.json();


        if (!Array.isArray(data)) {

            history.innerHTML =
                "Unable to load transactions.";

            return;

        }


        if (data.length === 0) {

            history.innerHTML =
                "No Transactions Yet";

            return;

        }


        history.innerHTML = "";


        [...data].reverse().forEach(
            transaction => {

                const signatureStatus =
                    transaction.signature_verified
                        ? "✓ Verified"
                        : "Unsigned";


                history.innerHTML += `

                    <div class="transaction-item">

                        <p>
                            <strong>Sender:</strong>
                            ${transaction.sender}
                        </p>

                        <p>
                            <strong>Receiver:</strong>
                            ${transaction.receiver}
                        </p>

                        <p>
                            <strong>Amount:</strong>
                            ${transaction.amount}
                        </p>

                        <p>
                            <strong>Time:</strong>
                            ${transaction.timestamp}
                        </p>

                        <p>
                            <strong>Signature:</strong>
                            ${signatureStatus}
                        </p>

                        <hr>

                    </div>

                `;

            }
        );

    }

    catch (error) {

        console.error(
            "Transaction loading error:",
            error
        );

        history.innerHTML =
            "Unable to load transactions.";

    }

}


// ==================================================
// SEND TRANSACTION
// ==================================================

sendBtn.addEventListener(
    "click",
    async () => {

        const senderValue =
            sender.value.trim();

        const receiverValue =
            receiver.value.trim();

        const amountValue =
            amount.value.trim();


        // ------------------------------------------
        // Wallet check
        // ------------------------------------------

        if (senderValue === "") {

            alert(
                "Please generate a quantum wallet first."
            );

            return;

        }


        // ------------------------------------------
        // Receiver check
        // ------------------------------------------

        if (receiverValue === "") {

            alert(
                "Please enter receiver wallet address."
            );

            return;

        }


        // ------------------------------------------
        // Amount check
        // ------------------------------------------

        if (
            amountValue === "" ||
            Number(amountValue) <= 0
        ) {

            alert(
                "Please enter a valid amount."
            );

            return;

        }


        // ------------------------------------------
        // Button state
        // ------------------------------------------

        sendBtn.disabled = true;

        sendBtn.innerText =
            "Signing Transaction...";


        try {

            const response =
                await fetch(
                    "/transactions",
                    {

                        method: "POST",

                        headers: {

                            "Content-Type":
                                "application/json"

                        },

                        body: JSON.stringify({

                            receiver:
                                receiverValue,

                            amount:
                                Number(
                                    amountValue
                                )

                        })

                    }
                );


            const data =
                await response.json();


            // --------------------------------------
            // Error
            // --------------------------------------

            if (
                !response.ok ||
                data.success === false
            ) {

                alert(
                    data.message ||
                    "Transaction failed."
                );

                return;

            }


            // --------------------------------------
            // Success
            // --------------------------------------

            alert(
                "✓ Transaction signed and verified successfully!"
            );


            receiver.value = "";

            amount.value = "";


            await loadCurrentWallet();

            await loadTransactions();

        }

        catch (error) {

            console.error(
                "Transaction error:",
                error
            );

            alert(
                "Unable to connect to Flask server."
            );

        }

        finally {

            sendBtn.disabled = false;

            sendBtn.innerText =
                "Send Transaction";

        }

    }
);


// ==================================================
// INITIAL LOAD
// ==================================================

loadCurrentWallet();

loadTransactions();