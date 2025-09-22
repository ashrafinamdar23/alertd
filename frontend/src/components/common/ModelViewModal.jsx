import React, { useEffect, useState } from "react";
import { apiRequest } from "../../services/api";

function ModelViewModal({ show, onClose, metaUrl, title = "Details" }) {
  const [fields, setFields] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (show) {
      setLoading(true);
      apiRequest({ url: metaUrl })
        .then((res) => {
          setFields(res.data?.data?.fields || []);
        })
        .finally(() => setLoading(false));
    }
  }, [metaUrl, show]);

  // Close on ESC
  useEffect(() => {
    if (!show) return;
    const handleKeyDown = (e) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [show, onClose]);

  const handleBackdropClick = (e) => {
    if (e.target === e.currentTarget) onClose();
  };

  if (!show) return null;

  return (
    <div
      className="modal fade show d-block"
      tabIndex="-1"
      style={{ background: "rgba(0,0,0,0.25)" }}
      onClick={handleBackdropClick}
    >
      <div className="modal-dialog modal-lg" style={{ pointerEvents: "auto" }}>
        <div className="modal-content">
          <div className="modal-header">
            <h5 className="modal-title">{title}</h5>
            <button type="button" className="btn-close" onClick={onClose}></button>
          </div>
          <div className="modal-body">
            {loading ? (
              <div>Loading...</div>
            ) : (
              <table className="table table-bordered table-sm">
                <tbody>
                  {fields.map((field) => (
                    <tr key={field.name}>
                      <th style={{ width: "30%" }}>{field.label}</th>
                      <td>{field.value || "-"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default ModelViewModal;
