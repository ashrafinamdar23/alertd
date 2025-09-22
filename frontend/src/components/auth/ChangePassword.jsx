import React, { useEffect, useState } from "react";
import Form from "../common/Form";
import { useAlertStore } from "../../store/useAlertStore";
import { apiRequest } from "../../services/api";  // <-- use your axios wrapper

function ChangePassword() {
  const [formMeta, setFormMeta] = useState(null);
  const showAlert = useAlertStore(state => state.showAlert);

  useEffect(() => {
    async function fetchMeta() {
      try {
        const res = await apiRequest({
          url: "/api/auth/change-password/meta",
          method: "GET",
        });

        if (res.data.status !== "success") {
          throw new Error(res.data.msg || "Failed to load form metadata");
        }
        setFormMeta(res.data.data);
      } catch (err) {
        showAlert("danger", err.message || "Error loading form");
      }
    }
    fetchMeta();
  }, [showAlert]);

  if (!formMeta) {
    return <div>Loading form...</div>;
  }

  return (
    <div className="container mt-4" style={{ maxWidth: 480 }}>
      <h3 className="mb-3">Change Password</h3>
      <Form
        fields={formMeta.fields}
        submitUrl={formMeta.submit_url}
        method={formMeta.method || "POST"}
        submitLabel={formMeta.submit_label || "Submit"}
        onSuccess={() => showAlert("success", "Password changed successfully")}
      />
    </div>
  );
}

export default ChangePassword;
