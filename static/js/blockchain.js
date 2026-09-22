async function loadBlockchain() {

    try {

        const response =
            await fetch("/blockchain");

        const data =
            await response.json();

        console.log(
            "Blockchain data:",
            data
        );

        if (!data.success) {

            console.error(
                data.message
            );

            return;
        }

        // --------------------------------
        // NETWORK INFORMATION
        // --------------------------------

        const networkStatus =
            document.getElementById(
                "networkStatus"
            );

        const chainId =
            document.getElementById(
                "chainId"
            );

        const latestBlock =
            document.getElementById(
                "latestBlock"
            );

        if (networkStatus) {

            networkStatus.innerText =
                data.network ||
                "Ethereum Sepolia";
        }

        if (chainId) {

            chainId.innerText =
                data.chain_id ??
                "11155111";
        }

        if (latestBlock) {

            latestBlock.innerText =
                data.latest_block ??
                "-";
        }

        // --------------------------------
        // LOCAL BLOCKCHAIN
        // --------------------------------

        const blocksContainer =
            document.getElementById(
                "blocksContainer"
            );

        if (
            blocksContainer &&
            Array.isArray(data.chain)
        ) {

            blocksContainer.innerHTML = "";

            data.chain.forEach(block => {

                const div =
                    document.createElement("div");

                div.className =
                    "block-card";

                div.innerHTML = `
                    <h3>
                        Block #${block.index}
                    </h3>

                    <p>
                        <strong>Timestamp:</strong>
                        ${block.timestamp}
                    </p>

                    <p>
                        <strong>Transactions:</strong>
                        ${
                            block.transactions
                                ? block.transactions.length
                                : 0
                        }
                    </p>

                    <p>
                        <strong>Previous Hash:</strong>
                        ${block.previous_hash}
                    </p>

                    <p>
                        <strong>Hash:</strong>
                        ${block.hash}
                    </p>
                `;

                blocksContainer.appendChild(div);
            });
        }

    } catch (error) {

        console.error(
            "Blockchain loading error:",
            error
        );
    }
}


// Load immediately
loadBlockchain();


// Refresh
setInterval(
    loadBlockchain,
    5000
);