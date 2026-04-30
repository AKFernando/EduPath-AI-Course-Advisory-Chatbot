const chatWindow = document.getElementById("chatWindow");
const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const typingIndicator = document.getElementById("typingIndicator");
const toastEl = document.getElementById("toast");

const emotionIcons = {
    happy: "😊",
    helpful: "🤝",
    confused: "🤔",
    alert: "⚠️",
    apologetic: "🙏"
};

function escapeHtml(value) {
    return value
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");
}

function formatBotHtml(text, emotion) {
    const raw = String(text ?? "");
    const escaped = escapeHtml(raw);
    const lines = escaped.split(/\n/);

    const htmlLines = lines.map((line) => {
        const trimmed = line.trim();
        if (!trimmed) return `<div class="bot-line"></div>`;

        // Titles like "📘 Course Description:" or "💰 Course Fee:"
        if (trimmed.endsWith(":") && /[\u2192\u2600-\u27BF\uD83C-\uDBFF\uDC00-\uDFFF]/.test(trimmed)) {
            return `<div class="bot-line bot-title">${trimmed}</div>`;
        }

        // Bullet points
        if (trimmed.startsWith("•")) {
            return `<div class="bot-line bot-bullet">${trimmed}</div>`;
        }

        // Numbered items
        if (/^\d+\.\s/.test(trimmed)) {
            return `<div class="bot-line">${trimmed}</div>`;
        }

        return `<div class="bot-line">${trimmed}</div>`;
    });

    const icon = emotionIcons[emotion] || "🤖";
    return `<div class="bot-content"><div class="bot-line"><strong>${icon}</strong></div>${htmlLines.join("")}</div>`;
}

function addMessage(text, sender, emotion = "helpful") {
    const row = document.createElement("div");
    row.className = `message ${sender}`;

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.textContent = sender === "bot" ? "🎓" : "🧑";

    const bubble = document.createElement("div");
    bubble.className = "bubble";
    if (sender === "bot") bubble.innerHTML = formatBotHtml(text, emotion);
    else bubble.innerHTML = escapeHtml(String(text)).replace(/\n/g, "<br>");

    row.appendChild(avatar);
    row.appendChild(bubble);
    row.classList.add("enter");
    chatWindow.appendChild(row);
    chatWindow.scrollTo({ top: chatWindow.scrollHeight, behavior: "smooth" });
}

function setLoading(isLoading) {
    sendBtn.disabled = isLoading;
    messageInput.disabled = isLoading;
}

let toastTimer = null;
function showToast(message) {
    if (!toastEl) return;
    toastEl.textContent = message;
    toastEl.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove("show"), 2500);
}

async function sendMessage(textFromButton = null) {
    const message = (textFromButton || messageInput.value).trim();
    if (!message) return;

    addMessage(message, "user");
    messageInput.value = "";
    typingIndicator.classList.remove("hidden");
    setLoading(true);

    try {
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message })
        });
        if (!response.ok) throw new Error("Bad response");
        const data = await response.json();
        addMessage(data.response, "bot", data.emotion);
    } catch (error) {
        addMessage("I could not connect to the server. Please try again.", "bot", "alert");
        showToast("Server error — please try again.");
    } finally {
        typingIndicator.classList.add("hidden");
        setLoading(false);
        messageInput.focus();
    }
}

sendBtn.addEventListener("click", () => sendMessage());
messageInput.addEventListener("keypress", (event) => {
    if (event.key === "Enter") sendMessage();
});

document.querySelectorAll(".suggest-btn").forEach((button) => {
    button.addEventListener("click", () => sendMessage(button.textContent));
});
