async function loadDashboard() {

    try {

        // --------------------------------
        // LOAD DASHBOARD DATA
        // --------------------------------

        const response = await fetch("/dashboard-data");

        const data = await response.json();

        console.log("Dashboard data:", data);

        if (!data.success) {
            console.error(data.message);
            return;
        }

        // --------------------------------
        // UPDATE CARDS
        // --------------------------------

        const keysCount =
            document.getElementById("keysCount");

        const walletCount =
            document.getElementById("walletCount");

        const blockCount =
            document.getElementById("blockCount");

        const entropyValue =
            document.getElementById("entropyValue");

        if (keysCount) {
            keysCount.innerText =
                data.keys_generated ?? 0;
        }

        if (walletCount) {
            walletCount.innerText =
                data.wallets_created ?? 0;
        }

        if (blockCount) {
            blockCount.innerText =
                data.blocks_created ?? 0;
        }

        if (entropyValue) {
            entropyValue.innerText =
                data.quantum_entropy ?? "-";
        }

        // --------------------------------
        // ACTIVITY
        // --------------------------------

        const activity =
            document.getElementById("activity");

        if (activity) {

            if (
                data.activity &&
                data.activity.length > 0
            ) {

                activity.innerHTML = "";

                data.activity.forEach(item => {

                    const div =
                        document.createElement("div");

                    div.className =
                        "activity-item";

                    div.innerText = item;

                    activity.appendChild(div);
                });

            } else {

                activity.innerText =
                    "No activity yet.";
            }
        }

    } catch (error) {

        console.error(
            "Dashboard loading error:",
            error
        );
    }
}


// --------------------------------
// LOAD WHEN PAGE OPENS
// --------------------------------

loadDashboard();


// --------------------------------
// REFRESH EVERY 5 SECONDS
// --------------------------------

setInterval(
    loadDashboard,
    5000
);