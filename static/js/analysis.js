async function loadAnalysis() {

    try {

        const response =
            await fetch("/analysis-data");

        const data =
            await response.json();

        console.log(
            "Analysis data:",
            data
        );

        if (!data.success) {

            console.error(
                data.message
            );

            return;
        }

        const quantum =
            data.quantum;

        const classical =
            data.classical;

        // --------------------------------
        // QUANTUM
        // --------------------------------

        if (quantum) {

            document.getElementById(
                "quantumEntropy"
            ).innerText =
                quantum.entropy ?? "-";

            document.getElementById(
                "quantumZeros"
            ).innerText =
                quantum.zeros ?? "-";

            document.getElementById(
                "quantumOnes"
            ).innerText =
                quantum.ones ?? "-";

            document.getElementById(
                "quantumFrequency"
            ).innerText =
                quantum.frequency_status ?? "-";

            document.getElementById(
                "quantumRuns"
            ).innerText =
                quantum.runs_status ?? "-";
        }

        // --------------------------------
        // CLASSICAL
        // --------------------------------

        if (classical) {

            document.getElementById(
                "classicalEntropy"
            ).innerText =
                classical.entropy ?? "-";

            document.getElementById(
                "classicalZeros"
            ).innerText =
                classical.zeros ?? "-";

            document.getElementById(
                "classicalOnes"
            ).innerText =
                classical.ones ?? "-";

            document.getElementById(
                "classicalFrequency"
            ).innerText =
                classical.frequency_status ?? "-";

            document.getElementById(
                "classicalRuns"
            ).innerText =
                classical.runs_status ?? "-";
        }

    } catch (error) {

        console.error(
            "Analysis loading error:",
            error
        );
    }
}


// Load when page opens
loadAnalysis();