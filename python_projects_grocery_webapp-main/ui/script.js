const API_URL = "http://127.0.0.1:5001"; // Define API URL

// ✅ Signup Function
async function signup() {
    const username = document.getElementById("signup-username").value;
    const email = document.getElementById("signup-email").value;
    const password = document.getElementById("signup-password").value;

    try {
        const response = await fetch(`${API_URL}/signup`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ username, email, password })
        });

        const data = await response.json();
        console.log(data); // Debugging response

        if (response.ok) {
            alert("✅ Signup Successful! Please login.");
            toggleForm(); // Switch to login form
        } else {
            alert("❌ " + (data.error || "Signup failed!"));
        }
    } catch (error) {
        console.error("Error:", error);
        alert("❌ An error occurred. Please try again.");
    }
}

// ✅ Login Function
async function login() {
    const email = document.getElementById("login-email").value;
    const password = document.getElementById("login-password").value;

    try {
        const response = await fetch(`${API_URL}/login`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email, password })
        });

        const data = await response.json();
        console.log(data); // Debugging response

        if (response.ok) {
            alert("✅ Login Successful!");
            if (data.user) {
                localStorage.setItem("username", data.user); // Store username
            }
            window.location.href = "index.html"; // Redirect to Dashboard
        } else {
            alert("❌ " + (data.error || "Login failed!"));
        }
    } catch (error) {
        console.error("Error:", error);
        alert("❌ An error occurred. Please try again.");
    }
}

// ✅ Logout Function
function logout() {
    localStorage.removeItem("username"); // Clear user session
    window.location.href = "index.html"; // Redirect to Login page
}

// ✅ Toggle Between Login & Signup Form
function toggleForm() {
    const loginForm = document.getElementById("login-form");
    const signupForm = document.getElementById("signup-form");

    if (loginForm.style.display === "none") {
        loginForm.style.display = "block";
        signupForm.style.display = "none";
    } else {
        loginForm.style.display = "none";
        signupForm.style.display = "block";
    }
}

// ✅ Check if User is Logged In (on Dashboard)
function checkLogin() {
    const username = localStorage.getItem("username");
    if (!username) {
        window.location.href = "index.html"; // Redirect to Login if not logged in
    }
}
