// ============================================================
// CHAT.JS
// Handles the chat page — sending messages, showing responses,
// updating the sidebar, and loading chat history.
// ============================================================

import { sendToBackend } from "./api.js";

// Get user info from localStorage
const userId = localStorage.getItem("user_id");
const isPremium = localStorage.getItem("is_premium") === "true";
const cohort = localStorage.getItem("cohort") || "";

// If not logged in — go back to login page
if (!userId) {
  window.location.href = "/";
}

// ============================================================
// Set sidebar user info on page load
// ============================================================
document.getElementById("sidebar-name").textContent = userId;
document.getElementById("sidebar-cohort").textContent = cohort || "No cohort set";
document.getElementById("sidebar-badge").textContent = isPremium
  ? "Premium Member"
  : "Free Member";
if (!isPremium) {
  document.getElementById("sidebar-badge").classList.add("free");
}

// ============================================================
// loadPreferences
// Loads saved preferences from localStorage and shows them
// in the Study Profile sidebar
// ============================================================
function loadPreferences() {
  const saved = localStorage.getItem("preferences");
  const preferences = saved ? JSON.parse(saved) : {};
  updateSidebar(preferences);
}

// ============================================================
// updateSidebar
// Dynamically renders preference cards in the sidebar
// Called every time a new preference is detected
// ============================================================
function updateSidebar(preferences) {
  const prefSection = document.getElementById("pref-section");
  prefSection.innerHTML = "";

  if (Object.keys(preferences).length === 0) {
    prefSection.innerHTML = `
      <p style="color:#4b5563; font-size:12px;">
        Nothing saved yet — tell me about your studies!
      </p>`;
    return;
  }

  Object.entries(preferences).forEach(([key, value]) => {
    const item = document.createElement("div");
    item.className = "pref-item";
    item.innerHTML = `
      <div class="pref-dot"></div>
      <div>
        <p class="pref-label">${key}</p>
        <p class="pref-value">${value}</p>
      </div>
    `;
    prefSection.appendChild(item);
  });
}

// ============================================================
// updatePreferencesFromMessage
// Detects keywords in the user message and saves them
// This runs on the frontend for instant sidebar updates
// The backend also saves via the save_preference tool
// ============================================================
function updatePreferencesFromMessage(message) {
  const lower = message.toLowerCase();
  const saved = localStorage.getItem("preferences");
  const preferences = saved ? JSON.parse(saved) : {};

  // Name
  const nameMatch = message.match(/my name is (\w+)/i);
  if (nameMatch) preferences["name"] = nameMatch[1];

  // Programming language
  if (lower.includes("python")) preferences["programming language"] = "Python";
  if (lower.includes("javascript")) preferences["programming language"] = "JavaScript";
  if (lower.includes("java")) preferences["programming language"] = "Java";
  if (lower.includes("c#")) preferences["programming language"] = "C#";
  if (lower.includes("typescript")) preferences["programming language"] = "TypeScript";

  const langMatch = message.match(
    /(?:i use|i prefer|my language is|i code in)\s+([A-Za-z]+)/i
  );
  if (langMatch) preferences["programming language"] = langMatch[1];

  // Learning goals
  const goalMatch = message.match(
    /(?:my goal is|i want to|i am learning|i want to become)\s+([A-Za-z\s]+?)(?:\.|,|$)/i
  );
  if (goalMatch) preferences["learning goal"] = goalMatch[1].trim();

  // Weaknesses
  const weakMatch = message.match(
    /(?:i struggle with|my weakness is|i find.*hard|i am bad at)\s+([A-Za-z\s]+?)(?:\.|,|$)/i
  );
  if (weakMatch) preferences["weakness"] = weakMatch[1].trim();

  // Study interests
  const interestMatch = message.match(
    /(?:i am interested in|i love|i enjoy studying)\s+([A-Za-z\s]+?)(?:\.|,|$)/i
  );
  if (interestMatch) preferences["study interest"] = interestMatch[1].trim();

  // University
  const uniMatch = message.match(/(?:at|from)\s+([A-Z]{2,})/);
  if (uniMatch) preferences["university"] = uniMatch[1];

  // Year of study
  const yearMatch = message.match(
    /(?:in my|in)\s+(first|second|third|fourth|\d+(?:st|nd|rd|th))\s+year/i
  );
  if (yearMatch) preferences["year of study"] = yearMatch[1];

  localStorage.setItem("preferences", JSON.stringify(preferences));
  updateSidebar(preferences);
}

// ============================================================
// sendMessage
// Sends the user message to the backend and shows response
// ============================================================
async function sendMessage() {
  const input = document.getElementById("user-input");
  const message = input.value.trim();
  if (!message) return;

  appendMessage(message, "user");
  input.value = "";
  appendTyping();

  try {
    const response = await sendToBackend(message);
    removeTyping();
    appendMessage(response, "agent");
    updatePreferencesFromMessage(message);
  } catch (error) {
    removeTyping();
    appendMessage(
      "Sorry, something went wrong. Please try again.",
      "agent"
    );
  }
}

// ============================================================
// appendMessage
// Adds a message bubble to the chat box
// type = "user" for green bubbles on the right
// type = "agent" for dark bubbles on the left
// ============================================================
function appendMessage(text, type) {
  const chatBox = document.getElementById("chat-box");

  if (type === "user") {
    const bubble = document.createElement("div");
    bubble.className = "bubble-user";
    bubble.textContent = text;
    chatBox.appendChild(bubble);
  } else {
    const row = document.createElement("div");
    row.className = "bubble-agent-wrap";

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.textContent = "AI";

    const bubble = document.createElement("div");
    bubble.className = "bubble-agent";
    // Use innerHTML for formatted study plans
    bubble.innerText = text;

    row.appendChild(avatar);
    row.appendChild(bubble);
    chatBox.appendChild(row);
  }

  chatBox.scrollTop = chatBox.scrollHeight;
}

// ============================================================
// appendTyping
// Shows "Assistant is typing..." while waiting for response
// ============================================================
function appendTyping() {
  const chatBox = document.getElementById("chat-box");
  const row = document.createElement("div");
  row.id = "typing";
  row.className = "bubble-agent-wrap";
  row.innerHTML = `
    <div class="avatar">AI</div>
    <div class="bubble-agent typing">Assistant is typing...</div>
  `;
  chatBox.appendChild(row);
  chatBox.scrollTop = chatBox.scrollHeight;
}

function removeTyping() {
  const typing = document.getElementById("typing");
  if (typing) typing.remove();
}

// ============================================================
// Event Listeners
// All button clicks and keyboard shortcuts
// ============================================================
document.getElementById("send-btn").addEventListener("click", sendMessage);

document.getElementById("user-input").addEventListener("keydown", function(e) {
  if (e.key === "Enter") sendMessage();
});

document.getElementById("new-chat-btn").addEventListener("click", function() {
  document.getElementById("chat-box").innerHTML = "";
});

document.getElementById("logout-btn").addEventListener("click", function() {
  localStorage.clear();
  window.location.href = "/";
});

// Load preferences on page load
loadPreferences();