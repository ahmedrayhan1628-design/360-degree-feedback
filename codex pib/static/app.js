async function callEndpoint(path, button) {
    const originalText = button.textContent;
    button.disabled = true;
    button.textContent = "Working...";

    try {
        const response = await fetch(path, {
            method: "POST",
            headers: {
                "Accept": "application/json"
            }
        });

        const result = await response.json();
        alert(result.message || "Action completed.");
        window.location.reload();
    } catch (error) {
        console.error("Request failed:", error);
        alert("Something went wrong while talking to the Flask server.");
    } finally {
        button.disabled = false;
        button.textContent = originalText;
    }
}

document.addEventListener("DOMContentLoaded", () => {
    const refreshButton = document.getElementById("refreshButton");
    const analyzeButton = document.getElementById("analyzeButton");

    if (refreshButton) {
        refreshButton.addEventListener("click", () => {
            callEndpoint("/scrape", refreshButton);
        });
    }

    if (analyzeButton) {
        analyzeButton.addEventListener("click", () => {
            callEndpoint("/analyze", analyzeButton);
        });
    }
});
