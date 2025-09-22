import React, { useEffect, useState } from "react";
import { apiRequest } from "../../services/api";
import Form from "./Form"; // Adjust path as needed

function ModelFormModal({
  show,
  onClose,
  metaUrl,
  submitUrl,
  title = "Form",
  submitLabel = "Submit",
  onSuccess = () => {},
  // NEW props (all optional)
  centered = true,
  scrollable = true,
  size = "xl",          // "sm" | "lg" | "xl" | "fullscreen" | null
  widthPct = 80,        // only used when not fullscreen; set to 80 for 80vw
}) {
  const [fields, setFields] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (show) {
      setLoading(true);
      apiRequest({ url: metaUrl })
        .then(res => {
          setFields(res.data?.data?.fields || res.data?.data || []);
        })
        .finally(() => setLoading(false));
    }
  }, [metaUrl, show]);

  useEffect(() => {
    if (!show) return;
    const handleKeyDown = (e) => { if (e.key === "Escape") onClose(); };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [show, onClose]);

  const handleBackdropClick = (e) => {
    if (e.target === e.currentTarget) onClose();
  };

  if (!show) return null;

  const dialogClasses = ["modal-dialog"];
  if (centered) dialogClasses.push("modal-dialog-centered");
  if (scrollable) dialogClasses.push("modal-dialog-scrollable");

  // Bootstrap width helpers
  if (size === "sm") dialogClasses.push("modal-sm");
  else if (size === "lg") dialogClasses.push("modal-lg");
  else if (size === "xl") dialogClasses.push("modal-xl");
  else if (size === "fullscreen") dialogClasses.push("modal-fullscreen");

  // Inline width for custom % (ignored when fullscreen)
  const dialogStyle =
    size === "fullscreen"
      ? undefined
      : { maxWidth: `${widthPct}vw`, width: `${widthPct}vw`, pointerEvents: "auto" };

  return (
    <div
      className="modal fade show d-block"
      tabIndex="-1"
      style={{ background: "rgba(0,0,0,0.25)" }}
      onClick={handleBackdropClick}
    >
      <div className={dialogClasses.join(" ")} style={dialogStyle}>
        <div
          className="modal-content"
          style={{
            maxHeight: "90vh",
            display: "flex",
            flexDirection: "column",
          }}
        >
          <div className="modal-header">
            <h5 className="modal-title">{title}</h5>
            <button type="button" className="btn-close" onClick={onClose}></button>
          </div>

          <div className="modal-body" style={{ overflowY: "auto" }}>
            {loading ? (
              <div>Loading...</div>
            ) : (
              <Form
                fields={fields}
                submitUrl={submitUrl}
                method="POST"
                submitLabel={submitLabel}
                onSuccess={(msg) => { onSuccess(msg); onClose(); }}
                onError={() => {}}
              />
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default ModelFormModal;
