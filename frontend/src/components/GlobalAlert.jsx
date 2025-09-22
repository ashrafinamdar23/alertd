import React from "react";
import { useAlertStore } from "../store/useAlertStore";

function GlobalAlert() {
  const alert = useAlertStore(state => state.alert);
  const hideAlert = useAlertStore(state => state.hideAlert);

  if (!alert) return null;
  return (
    <div
      className={`alert alert-${alert.type} alert-dismissible fade show position-fixed`}
      style={{
        top: 20,
        left: "50%",
        transform: "translateX(-50%)",
        zIndex: 1080,
        minWidth: 300,
        maxWidth: 500
      }}
      role="alert"
    >
      {alert.message}
      <button
        type="button"
        className="btn-close"
        aria-label="Close"
        onClick={hideAlert}
        style={{ right: 10, top: 10, position: "absolute" }}
      ></button>
    </div>
  );
}

export default GlobalAlert;
