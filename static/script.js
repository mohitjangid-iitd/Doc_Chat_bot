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

askButton.addEventListener("click", async () => {

    askButton.disabled = true;

    const question = questionBox.value;

    const userMessage = document.createElement("div");
    userMessage.classList.add("user-message");
    userMessage.textContent = question;
    messages.appendChild(userMessage);

    const answer = await askQuestion(question);

    const botMessage = document.createElement("div");
    botMessage.classList.add("bot-message");
    botMessage.textContent = answer;
    messages.appendChild(botMessage);

    askButton.disabled = false;
});