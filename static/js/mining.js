const mineBtn = document.getElementById("mineBtn");
const miner = document.getElementById("miner");
const result = document.getElementById("result");

mineBtn.addEventListener("click", async () => {

    if (miner.value.trim() === "") {

        alert("Enter Miner Wallet Address");

        return;

    }

    mineBtn.disabled = true;

    mineBtn.innerHTML = "⛏ Mining...";

    result.innerHTML = `
        <h3>Mining Started...</h3>
        <p>Please wait while finding a valid hash.</p>
    `;

    try {

        const response = await fetch("/mine", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                miner: miner.value

            })

        });

        const data = await response.json();

        if (data.message === "No Pending Transactions") {

            result.innerHTML = `
                <h3 style="color:orange;">⚠ No Pending Transactions</h3>
                <p>Create a transaction first.</p>
            `;

        } else {

            result.innerHTML = `
                <h2 style="color:#00ff88;">✅ Block Successfully Mined</h2>

                <br>

                <b>Block Number :</b> ${data.block}

                <br><br>

                <b>Mining Time :</b> ${data.mining_time} seconds

                <br><br>

                <b>Status :</b> Added to Blockchain
            `;

        }

    }

    catch (err) {

        console.log(err);

        result.innerHTML = `
            <h3 style="color:red;">Mining Failed</h3>
        `;

    }

    mineBtn.disabled = false;

    mineBtn.innerHTML = "Mine Block";

});