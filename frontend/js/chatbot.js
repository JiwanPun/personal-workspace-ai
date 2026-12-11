// ==========================================
// PERSONAL WORKSPACE AI - CHATBOT
// ==========================================

const API_URL = "http://127.0.0.1:5000/chat";

const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const chatMessages = document.getElementById("chatMessages");
const typingIndicator = document.getElementById("typingIndicator");
const welcome = document.getElementById("welcome");
const clearChat = document.getElementById("clearChat");


// ==========================================
// LOAD SAVED CHAT HISTORY
// ==========================================

let chatHistory = [];

try {
    chatHistory = JSON.parse(
        localStorage.getItem("workspaceChatHistory")
    ) || [];
} catch (error) {
    chatHistory = [];
}


// ==========================================
// MARKDOWN CONFIGURATION
// ==========================================

if (typeof marked !== "undefined") {

    marked.setOptions({
        gfm: true,
        breaks: true
    });

}


// ==========================================
// FORMAT AI RESPONSE
// ==========================================

function formatAIResponse(content) {

    // Fallback if Markdown library is unavailable
    if (
        typeof marked === "undefined" ||
        typeof DOMPurify === "undefined"
    ) {
        return null;
    }

    try {

        const html = marked.parse(content);

        return DOMPurify.sanitize(html, {
            USE_PROFILES: {
                html: true
            }
        });

    } catch (error) {

        console.error("Markdown Error:", error);

        return null;
    }
}


// ==========================================
// DISPLAY MESSAGE
// ==========================================

function displayMessage(role, content) {

    if (welcome) {
        welcome.style.display = "none";
    }

    const message = document.createElement("div");

    message.classList.add("message");

    if (role === "user") {

        message.classList.add("user-message");

        // User messages are displayed as plain text
        message.textContent = content;

    } else {

        message.classList.add("bot-message");

        const messageContent = document.createElement("div");

        messageContent.classList.add("message-content");

        const formattedContent = formatAIResponse(content);

        if (formattedContent !== null) {

            messageContent.innerHTML = formattedContent;

        } else {

            // Safe fallback
            messageContent.textContent = content;

        }

        message.appendChild(messageContent);
    }

    chatMessages.appendChild(message);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// ==========================================
// SAVE CHAT HISTORY
// ==========================================

function saveHistory() {

    try {

        localStorage.setItem(
            "workspaceChatHistory",
            JSON.stringify(chatHistory)
        );

    } catch (error) {

        console.error("Unable to save chat history:", error);

    }
}


// ==========================================
// LOAD PREVIOUS CHAT
// ==========================================

function loadChat() {

    // Remove old messages without removing welcome or typing indicator
    chatMessages.querySelectorAll(".message").forEach(message => {
        message.remove();
    });

    if (chatHistory.length === 0) {

        if (welcome) {
            welcome.style.display = "block";
        }

        return;
    }

    if (welcome) {
        welcome.style.display = "none";
    }

    chatHistory.forEach(message => {

        if (
            message &&
            ["user", "assistant"].includes(message.role) &&
            typeof message.content === "string"
        ) {

            displayMessage(
                message.role,
                message.content
            );

        }

    });

}


// ==========================================
// SEND MESSAGE
// ==========================================

async function sendMessage() {

    const message = userInput.value.trim();

    if (!message || sendBtn.disabled) {
        return;
    }

    // Previous conversation for AI context
    const previousHistory = chatHistory.slice(-20);

    chatHistory.push({
        role: "user",
        content: message
    });

    displayMessage("user", message);

    userInput.value = "";

    saveHistory();

    sendBtn.disabled = true;

    if (typingIndicator) {
        typingIndicator.style.display = "block";
    }

    chatMessages.scrollTop = chatMessages.scrollHeight;

    try {

        const response = await fetch(API_URL, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                message: message,

                history: previousHistory

            })

        });

        const data = await response.json();

        if (!response.ok || !data.success) {

            throw new Error(
                data.message || "Unable to get a response."
            );

        }

        // Save AI response
        chatHistory.push({

            role: "assistant",

            content: data.reply

        });

        displayMessage("assistant", data.reply);

        saveHistory();

    } catch (error) {

        console.error("Chatbot Error:", error);

        displayMessage(
            "assistant",
            "Sorry, I couldn't connect to the AI. Please check that your Flask backend is running and try again."
        );

    } finally {

        if (typingIndicator) {
            typingIndicator.style.display = "none";
        }

        sendBtn.disabled = false;

        userInput.focus();

    }

}


// ==========================================
// SEND BUTTON
// ==========================================

sendBtn.addEventListener("click", sendMessage);


// ==========================================
// ENTER KEY
// ==========================================

userInput.addEventListener("keydown", function(event) {

    if (event.key === "Enter" && !event.shiftKey) {

        event.preventDefault();

        sendMessage();

    }

});


// ==========================================
// SUGGESTED QUESTIONS
// ==========================================

document.querySelectorAll(".suggestion").forEach(button => {

    button.addEventListener("click", function() {

        userInput.value = this.textContent.trim();

        sendMessage();

    });

});


// ==========================================
// CLEAR CHAT
// ==========================================

clearChat.addEventListener("click", function() {

    if (!confirm("Are you sure you want to clear your chat history?")) {
        return;
    }

    chatHistory = [];

    localStorage.removeItem("workspaceChatHistory");

    chatMessages.querySelectorAll(".message").forEach(message => {
        message.remove();
    });

    if (welcome) {
        welcome.style.display = "block";
    }

});


// ==========================================
// INITIALIZE CHATBOT
// ==========================================

loadChat();
