import React, { useEffect, useRef } from "react";

function ConfirmModal({
  show,
  onHide,
  title,
  message,
  onConfirm,
  confirmLabel = "Delete",
  confirmVariant = "danger",
  loading
}) {
  const dialogRef = useRef(null);

  // ESC key closes modal
  useEffect(() => {
    if (!show) return;
    const handleKey = (e) => {
      if (e.key === "Escape" && !loading) onHide();
    };
    window.addEventListener("keydown", handleKey);
    return () => window.removeEventListener("keydown", handleKey);
  }, [show, onHide, loading]);

  // Click outside dialog closes modal (but not if clicking inside dialog)
  const handleBackdropClick = (e) => {
    // Only close if backdrop itself was clicked, not dialog
    if (e.target === e.currentTarget && !loading) {
      onHide();
    }
  };

  if (!show) return null;

  return (
    <div
      className="modal fade show d-block"
      tabIndex="-1"
      style={{ background: "rgba(0,0,0,0.25)" }}
      onClick={handleBackdropClick}
      aria-modal="true"
      role="dialog"
    >
      <div className="modal-dialog" ref={dialogRef} style={{ pointerEvents: "auto" }}>
        <div className="modal-content">
          <div className="modal-header">
            <h5 className="modal-title">{title || "Are you sure?"}</h5>
            <button
              type="button"
              className="btn-close"
              onClick={onHide}
              disabled={loading}
              aria-label="Close"
            />
          </div>
          <div className="modal-body">
            <div>{message || "This action cannot be undone."}</div>
          </div>
          <div className="modal-footer">
            <button
              className="btn btn-secondary"
              onClick={onHide}
              disabled={loading}
              type="button"
            >
              Cancel
            </button>
            <button
              className={`btn btn-${confirmVariant}`}
              onClick={onConfirm}
              disabled={loading}
              type="button"
            >
              {loading ? "Deleting..." : confirmLabel}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default ConfirmModal;
