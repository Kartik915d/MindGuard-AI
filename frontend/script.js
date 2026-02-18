let answers = {};

function dropdown(id) {
    return `
    <select onchange="setAnswer('${id}', this.value)">
        <option value="0">Not at all</option>
        <option value="1">Several days</option>
        <option value="2">More than half the days</option>
        <option value="3">Nearly every day</option>
    </select>
    `;
}

function setAnswer(key, value) {
    answers[key] = parseInt(value);
}

function loadQuestions() {

    const container = document.getElementById("questions");

    container.innerHTML = `
        <p>Little interest or pleasure in doing things?</p>
        ${dropdown("little_interest")}

        <p>Feeling down, depressed, or hopeless?</p>
        ${dropdown("feeling_down")}

        <p>Sleep problems?</p>
        ${dropdown("sleep_issues")}

        <p>Low energy or fatigue?</p>
        ${dropdown("low_energy")}

        <p>Feeling bad about yourself?</p>
        ${dropdown("low_self_worth")}

        <p>Thoughts of self-harm?</p>
        ${dropdown("self_harm")}

        <button onclick="submitAssessment()">Submit</button>
    `;
}

async function submitAssessment() {

    const response = await fetch("http://127.0.0.1:8000/assess/", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ answers: answers })
    });

    const data = await response.json();

    let severityClass = data.severity.toLowerCase().includes("minimal") ? "minimal"
                      : data.severity.toLowerCase().includes("mild") ? "mild"
                      : data.severity.toLowerCase().includes("moderate") ? "moderate"
                      : "severe";

    document.getElementById("result").className = `result-box ${severityClass}`;

    document.getElementById("result").innerHTML = `
        <h2>Severity: ${data.severity}</h2>
        <h3>Risk Level: ${data.risk_percentage}%</h3>
        <ul>${data.suggestions.map(s => `<li>${s}</li>`).join("")}</ul>
    `;

    if (data.crisis) {
        document.getElementById("result").innerHTML += `
            <p style="margin-top:15px; color:#ffcccc;">
                If you are in immediate danger, please contact local emergency services.
            </p>
        `;
    }
}

loadQuestions();
