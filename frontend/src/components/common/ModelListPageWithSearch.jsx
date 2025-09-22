import React, { useEffect, useState, useCallback } from "react";
import TableCardWithSearch from "./TableCardWithSearch";
import ModelFormModal from "./ModelFormModal";
import ConfirmModal from "./ConfirmModal";
import ModelViewDrawer from "./ModelViewDrawer";
import { apiRequest } from "../../services/api";
import { useAlertStore } from "../../store/useAlertStore";

const ModelListPageWithSearch = ({ metaUrl, dataUrl, title, viewUrlTemplate }) => {
  const [meta, setMeta] = useState(null);
  const [items, setItems] = useState([]);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(false);
  const [selectedItemId, setSelectedItemId] = useState(null);

  const [search, setSearch] = useState("");
  const [searchInput, setSearchInput] = useState("");

  const [modalAction, setModalAction] = useState(null);
  const [confirmAction, setConfirmAction] = useState(null);
  const [actionLoading, setActionLoading] = useState(false);

  const showAlert = useAlertStore((state) => state.showAlert);

  useEffect(() => {
    apiRequest({ url: metaUrl })
      .then((res) => setMeta(res.data.data))
      .catch(() => setMeta(null));
  }, [metaUrl]);

  useEffect(() => {
    const t = setTimeout(() => {
      setSearch(searchInput.trim());
      setPage(1);
    }, 300);
    return () => clearTimeout(t);
  }, [searchInput]);

  const fetchItems = useCallback(
    (pageNum = 1, searchStr = search) => {
      if (!meta) return;
      setLoading(true);
      apiRequest({
        url: dataUrl,
        params: {
          limit: meta.pagination?.default_page_size || 10,
          page: pageNum,
          search: searchStr || undefined,
        },
      })
        .then((res) => {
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
    },
    [meta, dataUrl, search]
  );

  useEffect(() => {
    if (meta) fetchItems(page, search);
  }, [meta, page, search, fetchItems]);

  const handlePageChange = (nextPage) => {
    if (nextPage !== page) {
      setPage(nextPage);
    }
  };

  const handleSearch = (val) => setSearchInput(val);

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

  const actions = (item) => (
    <div className="btn-group">
      {meta?.actions?.map((action) => {
        let btnClass = "primary";
        if (action.name === "delete") btnClass = "danger";
        else if (action.name === "reset_password") btnClass = "warning";
        else if (action.name === "edit") btnClass = "primary";

        return (
          <button
            key={action.name}
            className={`btn btn-sm btn-outline-${btnClass}`}
            onClick={() => {
              if (action.type === "modal") {
                setModalAction({ action, item });
              } else if (action.type === "confirm") {
                setConfirmAction({ action, item });
              } else if (action.type === "drawer") {
                setSelectedItemId(item.id);
              }
            }}
            disabled={
              action.disabled &&
              (typeof action.disabled === "function"
                ? action.disabled(item)
                : !!action.disabled)
            }
          >
            <i className={`bi bi-${action.icon || "question"}`} /> {action.label}
          </button>
        );
      })}
    </div>
  );

  const handleConfirmAction = ({ action, item }) => {
    setActionLoading(true);
    const url = action.url_template.replace("{id}", item.id);
    const method = action.method || "POST";
    apiRequest({ url, method })
      .then((res) => {
        const msg = res.data?.msg || action.success_msg || "Action completed";
        if (res.data?.status === "success") {
          showAlert("success", msg);
          fetchItems(page, search);
        } else {
          showAlert("danger", res.data?.msg || "Action failed");
        }
      })
      .catch((err) => {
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

  const addMetaUrl = meta.add_url?.endsWith("/meta")
    ? meta.add_url
    : `${meta.add_url}/meta`;
  const addSubmitUrl = meta.add_url || "";

  const modalItem = modalAction?.item;
  const modalActionMeta = modalAction?.action;
  let modalMetaUrl = "";
  let modalSubmitUrl = "";

  if (modalActionMeta) {
    if (modalActionMeta.name === "add") {
      modalMetaUrl = addMetaUrl;
      modalSubmitUrl = addSubmitUrl;
    } else {
      modalMetaUrl =
        modalActionMeta.url_template.replace("{id}", modalItem?.id || "") + "/meta";
      modalSubmitUrl =
        modalActionMeta.url_template.replace("{id}", modalItem?.id || "");
    }
  }

  return (
    <div className="container mt-4">
      <TableCardWithSearch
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
        searchPlaceholder={meta.search_placeholder || "Search…"}
        onSearch={handleSearch}
        searchValue={searchInput}
      />

      {modalAction && (
        <ModelFormModal
          show={!!modalAction}
          onClose={() => setModalAction(null)}
          metaUrl={modalMetaUrl}
          submitUrl={modalSubmitUrl}
          title={modalActionMeta.label}
          submitLabel={modalActionMeta.label}
          onSuccess={(msg) => {
            fetchItems(page, search);
            setModalAction(null);
            if (msg) showAlert("success", msg);
          }}
        />
      )}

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
              : `Are you sure you want to ${confirmAction.action.label.toLowerCase()} ${confirmAction.item.email || confirmAction.item.id}?`
          }
          confirmLabel={confirmAction.action.label}
          confirmVariant={
            confirmAction.action.name === "delete" ? "danger" : "warning"
          }
          loading={actionLoading}
          onConfirm={() => handleConfirmAction(confirmAction)}
        />
      )}

      {selectedItemId && viewUrlTemplate && (
        <ModelViewDrawer
          viewUrl={viewUrlTemplate.replace("{id}", selectedItemId)}
          onClose={() => setSelectedItemId(null)}
        />
      )}
    </div>
  );
};

export default ModelListPageWithSearch;
