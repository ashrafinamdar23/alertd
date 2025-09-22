import React, { useState } from "react";
import { useAuthStore } from "../store/useAuthStore";
import { useAlertStore } from "../store/useAlertStore";
import { apiRequest } from "../services/api";

function LoginForm() {
  const setToken = useAuthStore(state => state.setToken);
  const setUser = useAuthStore(state => state.setUser);
  const showAlert = useAlertStore(state => state.showAlert);

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();

    if (!email || !password) {
      showAlert("danger", "Please enter both email and password.");
      return;
    }

    setLoading(true);
    try {
      const res = await apiRequest({
        url: "/api/auth/login",
        method: "POST",
        data: new URLSearchParams({ username: email, password }),
      });

      // Standardized response handling
      if (res.data.status === "success") {
        const token = res.data.data?.access_token;
        setToken(token);

        // (optional) Fetch user profile
        const userRes = await apiRequest({ url: "/api/auth/me", method: "GET" });
        setUser(userRes.data);

        showAlert("success", res.data.msg || `Welcome, ${userRes.data.full_name || userRes.data.email}!`);
      } else {
        showAlert("danger", res.data.msg || "Login failed, please try again.");
      }
    } catch (err) {
      // Handles network or non-API errors
      showAlert(
        "danger",
        err?.response?.data?.msg ||
        err?.response?.data?.detail ||
        "Login failed, please try again."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="d-flex justify-content-center align-items-center min-vh-100 bg-light">
      <div>
        <div className="card shadow" style={{ minWidth: 340, maxWidth: 400 }}>
          <div className="card-header text-center fw-bold" style={{ fontSize: "1.13rem" }}>
            MS CoE Event Ops Login
          </div>
          <div className="card-body">
            <form onSubmit={handleSubmit}>
              <div className="mb-3">
                <label>Email</label>
                <input
                  type="email"
                  className="form-control"
                  value={email}
                  required
                  autoFocus
                  onChange={e => setEmail(e.target.value)}
                />
              </div>
              <div className="mb-3">
                <label>Password</label>
                <input
                  type="password"
                  className="form-control"
                  value={password}
                  required
                  onChange={e => setPassword(e.target.value)}
                />
              </div>
              <button type="submit" className="btn btn-primary w-100" disabled={loading}>
                {loading ? "Logging in..." : "Login"}
              </button>
            </form>
          </div>
        </div>
        <div className="text-center mb-2" style={{ fontSize: "0.95rem", color: "#888" }}>
          MS CoE Internal Tools
        </div>
      </div>
    </div>
  );
}

export default LoginForm;
