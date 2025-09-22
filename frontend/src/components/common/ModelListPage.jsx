import React, { useEffect, useState, useCallback } from "react";
import TableCard from "./TableCard";
import ModelFormModal from "./ModelFormModal";
import ConfirmModal from "./ConfirmModal";
import { apiRequest } from "../../services/api";
import { useAlertStore } from "../../store/useAlertStore";

const ModelListPage = ({ metaUrl, dataUrl, title }) => {
  const [meta, setMeta] = useState(null);
  const [items, setItems] = useState([]);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(false);

  // For modals and confirmations
  const [modalAction, setModalAction] = useState(null);      // { action, item }
  const [confirmAction, setConfirmAction] = useState(null);  // { action, item }
  const [actionLoading, setActionLoading] = useState(false);

  // Always call hooks at the top-level
  const showAlert = useAlertStore(state => state.showAlert);

  // Fetch meta on mount or metaUrl change
  useEffect(() => {
    apiRequest({ url: metaUrl })
      .then(res => setMeta(res.data.data))
      .catch(() => setMeta(null));
  }, [metaUrl]);

  // Fetch items with pagination
  const fetchItems = useCallback((pageNum = 1) => {
    if (!meta) return;
    setLoading(true);
    apiRequest({
      url: dataUrl,
      params: {
        limit: meta.pagination?.default_page_size || 10,
        page: pageNum,
      }
    })
      .then(res => {
        const result = res.data.data || {};
        setItems(result.data || []);
        setTotalPages(result.total_pages || 1);
        setPage(result.pageno || 1);
      })
      .catch(() => {
        setItems([]);
        setTotalPages(1);
      })
      .finally(() => setLoading(false));
  }, [meta, dataUrl]);

  useEffect(() => {
    if (meta) {
      fetchItems(1);
    }
  }, [meta, fetchItems]);

  const handlePageChange = (nextPage) => {
    if (nextPage !== page) {
      fetchItems(nextPage);
    }
  };

  // Handle add (special-case for "add" action)
  const handleAdd = () => {
    if (!meta?.add_url) return;
    setModalAction({
      action: {
        name: "add",
        label: meta.add_label || "Add",
        url_template: meta.add_url,
        type: "modal",
      },
      item: null,
    });
  };

  // Dynamic row actions based on meta.actions
  const actions = (item) => (
    <div className="btn-group">
      {meta?.actions?.map(action => {
        let btnClass = "primary";
        if (action.name === "delete") btnClass = "danger";
        else if (action.name === "reset_password") btnClass = "warning";
        else if (action.name === "edit") btnClass = "primary";
        // Optionally: let backend send a btn_class or variant property!

        return (
          <button
            key={action.name}
            className={`btn btn-sm btn-outline-${btnClass}`}
            onClick={() => {
              if (action.type === "modal") {
                setModalAction({ action, item });
              } else if (action.type === "confirm") {
                setConfirmAction({ action, item });
              }
            }}
            disabled={action.disabled && (
              typeof action.disabled === "function"
                ? action.disabled(item)
                : !!action.disabled
            )}
          >
            <i className={`bi bi-${action.icon || "question"}`} /> {action.label}
          </button>
        );
      })}
    </div>
  );

  // Confirm action handler (e.g., delete, reset_password via confirm)
  const handleConfirmAction = ({ action, item }) => {
    setActionLoading(true);

    const url = action.url_template.replace("{id}", item.id);
    const method = action.method || "POST"; // DELETE for delete, POST for reset, etc.

    apiRequest({
      url,
      method,
      // If needed, pass extra data (for some actions)
    })
      .then(res => {
        const msg = res.data?.msg || (action.success_msg || "Action completed");
        if (res.data?.status === "success") {
          showAlert("success", msg);
          fetchItems(page);
        } else {
          showAlert("danger", res.data?.msg || "Action failed");
        }
      })
      .catch(err => {
        const msg =
          err?.response?.data?.msg ||
          action.error_msg ||
          "Action failed";
        showAlert("danger", msg);
      })
      .finally(() => {
        setActionLoading(false);
        setConfirmAction(null);
      });
  };

  if (!meta) return <div className="p-5 text-center">Loading...</div>;

  // Build meta URLs for add (for modal)
  const addMetaUrl =
    meta.add_url?.endsWith("/meta")
      ? meta.add_url
      : `${meta.add_url}/meta`;
  const addSubmitUrl = meta.add_url || "";

  // Modal logic
  const modalItem = modalAction?.item;
  const modalActionMeta = modalAction?.action;
  let modalMetaUrl = "";
  let modalSubmitUrl = "";

  if (modalActionMeta) {
    if (modalActionMeta.name === "add") {
      modalMetaUrl = addMetaUrl;
      modalSubmitUrl = addSubmitUrl;
    } else {
      // For other actions, build from url_template and append /meta for modal GET
      modalMetaUrl = modalActionMeta.url_template.replace("{id}", modalItem?.id || "") + "/meta";
      modalSubmitUrl = modalActionMeta.url_template.replace("{id}", modalItem?.id || "");
    }
  }

  return (
    <div className="container mt-4">
      <TableCard
        title={title || meta.title}
        columns={meta.table_columns}
        data={items}
        onAdd={handleAdd}
        pagination={{
          page,
          totalPages,
          onPageChange: handlePageChange,
        }}
        actions={actions}
        loading={loading}
      />

      {/* Modal for add/edit/reset_password etc. */}
      {modalAction && (
        <ModelFormModal
          show={!!modalAction}
          onClose={() => setModalAction(null)}
          metaUrl={modalMetaUrl}
          submitUrl={modalSubmitUrl}
          title={modalActionMeta.label}
          submitLabel={modalActionMeta.label}
          onSuccess={(msg) => {
            fetchItems(page);
            setModalAction(null);
            if (msg) showAlert("success", msg);
          }}
        />
      )}

      {/* Confirm modal for delete or any confirm-type action */}
      {confirmAction && (
        <ConfirmModal
          show={!!confirmAction}
          onHide={() => setConfirmAction(null)}
          title={confirmAction.action.label}
          message={
            confirmAction.action.confirm_message
              ? confirmAction.action.confirm_message.replace(
                  "{email}",
                  confirmAction.item.email || ""
                )
              : `Are you sure you want to ${confirmAction.action.label.toLowerCase()} ${
                  confirmAction.item.email || confirmAction.item.id
                }?`
          }
          confirmLabel={confirmAction.action.label}
          confirmVariant={confirmAction.action.name === "delete" ? "danger" : "warning"}
          loading={actionLoading}
          onConfirm={() => handleConfirmAction(confirmAction)}
        />
      )}
    </div>
  );
};

export default ModelListPage;
