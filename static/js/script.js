const generateBtn = document.getElementById("generateBtn");
const generatedKey = document.getElementById("generatedKey");
const copyBtn = document.getElementById("copyBtn");

const length = document.getElementById("length");
const status = document.getElementById("status");

const privateKey = document.getElementById("privateKey");
const publicKey = document.getElementById("publicKey");
const walletAddress = document.getElementById("walletAddress");

// Blockchain elements
const blockNumber = document.getElementById("blockNumber");
const timestamp = document.getElementById("timestamp");
const previousHash = document.getElementById("previousHash");
const currentHash = document.getElementById("currentHash");
const nonce = document.getElementById("nonce");
const transactions = document.getElementById("transactions");
const blockStatus = document.getElementById("blockStatus");


generateBtn.addEventListener("click", async () => {

    generateBtn.disabled = true;
    generateBtn.innerHTML = "⏳ Loading...";
    status.innerHTML = "Generating / loading quantum wallet...";

    try {

        const response = await fetch("/generate-key");

        const data = await response.json();

        console.log("Generate wallet response:", data);

        // ====================================================
        // CHECK SERVER RESPONSE
        // ====================================================

        if (!response.ok || data.success === false) {

            throw new Error(
                data.message || "Wallet generation failed."
            );
        }

        // ====================================================
        // KEY INFORMATION
        // ====================================================

        /*
         * The backend may not return the private key for security.
         * Therefore, we don't assume data.key exists.
         */

        if (data.key) {

            let formattedKey = "";

            for (
                let i = 0;
                i < data.key.length;
                i += 16
            ) {

                formattedKey +=
                    data.key.substring(i, i + 16) +
                    "<br>";

            }

            generatedKey.innerHTML = formattedKey;

        } else {

            generatedKey.innerHTML =
                "Quantum key generated successfully.";

        }


        // ====================================================
        // KEY LENGTH
        // ====================================================

        if (data.length) {

            length.innerHTML =
                data.length;

        } else {

            length.innerHTML =
                "256 bits";

        }


        // ====================================================
        // STATUS
        // ====================================================

        status.innerHTML =
            "✅ " +
            (data.message || "Quantum wallet ready.");


        // ====================================================
        // WALLET INFORMATION
        // ====================================================

        if (privateKey) {

            if (data.key) {

                privateKey.innerHTML =
                    data.key;

            } else {

                privateKey.innerHTML =
                    "🔒 Private key stored securely.";

            }

        }


        if (publicKey) {

            publicKey.innerHTML =
                data.public_key || "-";

        }


        if (walletAddress) {

            walletAddress.innerHTML =
                data.wallet_address || "-";

        }


        // ====================================================
        // SUCCESS MESSAGE
        // ====================================================

        console.log(
            "Quantum wallet ready:",
            data.wallet_address
        );

    }

    catch (error) {

        console.error(
            "Wallet generation error:",
            error
        );

        status.innerHTML =
            "❌ " + error.message;

        generatedKey.innerHTML =
            "Unable to generate/load quantum wallet.";

    }

    finally {

        generateBtn.disabled = false;

        generateBtn.innerHTML =
            "⚡ Generate Quantum Key";

    }

});


// ============================================================
// COPY BUTTON
// ============================================================

copyBtn.addEventListener("click", async () => {

    const keyText =
        generatedKey.innerText.trim();

    if (
        !keyText ||
        keyText === "Quantum key generated successfully."
    ) {

        alert(
            "The private key is not displayed."
        );

        return;

    }

    try {

        await navigator.clipboard.writeText(
            keyText
        );

        copyBtn.innerHTML =
            "✅ Copied!";

        setTimeout(() => {

            copyBtn.innerHTML =
                "📋 Copy Key";

        }, 2000);

    }

    catch (error) {

        console.error(
            "Copy error:",
            error
        );

        alert(
            "Unable to copy the key."
        );

    }

});