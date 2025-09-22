import React, { useEffect, useState } from "react";
import { apiRequest } from "../services/api";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAlertStore } from "../store/useAlertStore";
import { useAuthStore } from "../store/useAuthStore";

// Make sure you import bootstrap-icons CSS somewhere in your app:
// import "bootstrap-icons/font/bootstrap-icons.css";

function Navbar() {
  const [config, setConfig] = useState(null);
  const location = useLocation();
  const navigate = useNavigate();
  const showAlert = useAlertStore(state => state.showAlert);
  const user = useAuthStore(state => state.user);
  const clearAuth = useAuthStore(state => state.clearAuth);

  useEffect(() => {
    async function fetchNavbar() {
      try {
        const res = await apiRequest({ url: "/api/ui/navbar", method: "GET" });
        if (res.data.status === "success") {
          setConfig(res.data.data);
        } else {
          showAlert("danger", res.data.msg || "Failed to load navbar");
          setConfig({ app_title: "App", menu: [] });
        }
      } catch (err) {
        showAlert("danger", "Error fetching navbar");
        setConfig({ app_title: "App", menu: [] });
      }
    }
    fetchNavbar();
  }, [showAlert]);

  if (!config) return null; // or loading spinner

  const handleLogout = () => {
    clearAuth();
    showAlert("success", "Logged out successfully");
    navigate("/login");  // Or wherever your login page is
  };

  return (
    <nav className="navbar navbar-expand-lg navbar-light bg-light border-bottom">
      <div className="container-fluid">
        <span className="navbar-brand fw-bold">{config.app_title}</span>
        <button
          className="navbar-toggler"
          type="button"
          data-bs-toggle="collapse"
          data-bs-target="#navMain"
          aria-controls="navMain"
          aria-expanded="false"
          aria-label="Toggle navigation"
        >
          <span className="navbar-toggler-icon"></span>
        </button>

        <div className="collapse navbar-collapse" id="navMain">
          <ul className="navbar-nav me-auto mb-2 mb-lg-0">
            {config.menu.map((item, idx) =>
              item.type === "link" ? (
                <li className="nav-item" key={idx}>
                  <Link
                    className={`nav-link${location.pathname === item.url ? " active" : ""}`}
                    to={item.url}
                  >
                    {item.icon && (
                      <i className={`bi bi-${item.icon} me-1`} />
                    )}
                    {item.value}
                  </Link>
                </li>
              ) : item.type === "dropdown" ? (
                <li className="nav-item dropdown" key={idx}>
                  <a
                    className="nav-link dropdown-toggle"
                    href={item.url}
                    role="button"
                    data-bs-toggle="dropdown"
                    aria-expanded="false"
                  >
                    {item.icon && (
                      <i className={`bi bi-${item.icon} me-1`} />
                    )}
                    {item.value}
                  </a>
                  <ul className="dropdown-menu">
                    {item.options &&
                      item.options.map((opt, j) => (
                        <li key={j}>
                          <Link className="dropdown-item" to={opt.url}>
                            {opt.icon && (
                              <i className={`bi bi-${opt.icon} me-1`} />
                            )}
                            {opt.value}
                          </Link>
                        </li>
                      ))}
                  </ul>
                </li>
              ) : null
            )}
          </ul>

          {/* User dropdown on right */}
          {user && (
            <ul className="navbar-nav ms-auto">
              <li className="nav-item dropdown">
                <a
                  className="nav-link dropdown-toggle"
                  href="#"
                  role="button"
                  data-bs-toggle="dropdown"
                  aria-expanded="false"
                >
                  {user.full_name || user.email}
                </a>
                <ul className="dropdown-menu dropdown-menu-end">
                  <li>
                    <Link className="dropdown-item" to="/app/auth/change-password">
                      Change Password
                    </Link>
                  </li>
                  <li>
                    <button className="dropdown-item" onClick={handleLogout}>
                      Logout
                    </button>
                  </li>
                </ul>
              </li>
            </ul>
          )}
        </div>
      </div>
    </nav>
  );
}

export default Navbar;
