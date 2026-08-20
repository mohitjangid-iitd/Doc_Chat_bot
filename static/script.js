async function askQuestion(userQuery) {
    const payload = {
        query: userQuery
    };
    const response = await fetch("/query", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(payload)
    });
    const data = await response.json();
    return data.answer;
}

const questionBox = document.getElementById("question");
const askButton = document.getElementById("askButton");
const messages = document.getElementById("messages");

askButton.addEventListener("click", () => {
    const question = questionBox.value;
    const userMessage = document.createElement("div");
    userMessage.textContent = question;
    messages.appendChild(userMessage);
})