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

    const question = questionBox.value.trim();

    if (!question) {
        return;
    }

    askButton.disabled = true;

    questionBox.value = "";

    const userMessage = document.createElement("div");
    userMessage.classList.add("user-message");
    userMessage.textContent = question;

    messages.appendChild(userMessage);
    messages.scrollTop = messages.scrollHeight;


    const botMessage = document.createElement("div");
    botMessage.classList.add("bot-message");
    botMessage.textContent = "Thinking...";

    messages.appendChild(botMessage);
    messages.scrollTop = messages.scrollHeight;


    try {
        const answer = await askQuestion(question);

        botMessage.textContent = answer;

    } catch (error) {
        botMessage.textContent = "Sorry, something went wrong.";
        console.error(error);

    } finally {
        askButton.disabled = false;
    }

});

questionBox.addEventListener("keydown", (event) => {

    if (event.key === "Enter") {
        askButton.click();
    }

});