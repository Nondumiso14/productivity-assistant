// ============================================================
// API.JS
// Handles all communication with the backend.
// Now sends the token with every request so the backend
// knows who is logged in.
// ============================================================

const API_URL = "http://127.0.0.1:8000";

// ============================================================
// sendToBackend
// Sends a message to the backend and returns the response.
// Includes the token in the Authorization header.
// ============================================================
export async function sendToBackend(message) {
  // Get the token from localStorage
  const token = localStorage.getItem("token");

  if (!token) {
    window.location.href = "/";
    return;
  }

  const response = await fetch(`${API_URL}/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      // Send token as Bearer token
      // This is like showing your wristband at the door
      "Authorization": `Bearer ${token}`
    },
    body: JSON.stringify({ message })
  });

  // If token expired or invalid — redirect to login
  if (response.status === 401) {
    localStorage.clear();
    window.location.href = "/";
    return;
  }

  const data = await response.json();
  return data.response;
}