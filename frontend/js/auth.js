// ============================================================
// AUTH.JS
// Handles login and registration on the index page.
// After successful login/register we save the token and
// redirect to the chat page.
// ============================================================

const API = "http://127.0.0.1:8000";

// ============================================================
// switchTab
// Switches between Login and Register forms
// ============================================================
window.switchTab = function(tab) {
  const loginForm = document.getElementById("form-login");
  const registerForm = document.getElementById("form-register");
  const loginTab = document.getElementById("tab-login");
  const registerTab = document.getElementById("tab-register");

  if (tab === "login") {
    loginForm.style.display = "block";
    registerForm.style.display = "none";
    loginTab.className = "flex-1 pb-3 text-sm font-medium tab-active";
    registerTab.className = "flex-1 pb-3 text-sm font-medium tab-inactive";
  } else {
    loginForm.style.display = "none";
    registerForm.style.display = "block";
    loginTab.className = "flex-1 pb-3 text-sm font-medium tab-inactive";
    registerTab.className = "flex-1 pb-3 text-sm font-medium tab-active";
  }
}

// ============================================================
// showMessage
// Shows error or success messages below the form
// ============================================================
function showMessage(elementId, message, type) {
  const el = document.getElementById(elementId);
  el.textContent = message;
  el.className = type === "error" ? "msg-error" : "msg-success";
}

// ============================================================
// saveUserData
// Saves user data to localStorage after login/register
// localStorage is like a small storage in the browser
// ============================================================
function saveUserData(data) {
  localStorage.setItem("token", data.access_token);
  localStorage.setItem("user_id", data.username);
  localStorage.setItem("is_premium", data.is_premium);
  localStorage.setItem("cohort", data.cohort || "");
}

// ============================================================
// LOGIN button click handler
// Sends username and password to the backend
// If correct — saves token and goes to chat page
// ============================================================
document.getElementById("login-btn").addEventListener("click", async function() {
  const username = document.getElementById("login-username").value.trim();
  const password = document.getElementById("login-password").value.trim();

  if (!username || !password) {
    showMessage("login-message", "Please enter username and password.", "error");
    return;
  }

  try {
    const response = await fetch(`${API}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password })
    });

    const data = await response.json();

    if (!response.ok) {
      showMessage("login-message", data.detail || "Login failed.", "error");
      return;
    }

    // Save user data and go to chat
    saveUserData(data);
    window.location.href = "/chat.html";

  } catch (error) {
    showMessage("login-message", "Could not connect to server.", "error");
  }
});

// ============================================================
// REGISTER button click handler
// Sends username, password and cohort to the backend
// If successful — saves token and goes to chat page
// ============================================================
document.getElementById("register-btn").addEventListener("click", async function() {
  const username = document.getElementById("reg-username").value.trim();
  const password = document.getElementById("reg-password").value.trim();
  const cohort = document.getElementById("reg-cohort").value.trim();

  if (!username || !password) {
    showMessage("register-message", "Please enter username and password.", "error");
    return;
  }

  try {
    const response = await fetch(`${API}/auth/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password, cohort })
    });

    const data = await response.json();

    if (!response.ok) {
      showMessage("register-message", data.detail || "Registration failed.", "error");
      return;
    }

    // Save user data and go to chat
    saveUserData(data);
    window.location.href = "/chat.html";

  } catch (error) {
    showMessage("register-message", "Could not connect to server.", "error");
  }
});

// Enter key support
document.addEventListener("keydown", function(e) {
  if (e.key === "Enter") {
    const loginVisible = document.getElementById("form-login").style.display !== "none";
    if (loginVisible) {
      document.getElementById("login-btn").click();
    } else {
      document.getElementById("register-btn").click();
    }
  }
});