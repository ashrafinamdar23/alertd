// src/componrnts/common/ModelViewDrawer.jsx
import React, { useEffect, useState } from "react";
import Offcanvas from "react-bootstrap/Offcanvas";
import { apiRequest } from "../../services/api";

const ModelViewDrawer = ({ viewUrl, onClose }) => {
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState(null);
  const [fields, setFields] = useState([]);

  useEffect(() => {
    if (!viewUrl) return;

    setLoading(true);
    apiRequest({ url: viewUrl })
      .then((res) => {
        const result = res.data?.data || {};
        setData(result);

        // If fields are defined in metadata
        if (res.data?.meta?.view_fields) {
          setFields(res.data.meta.view_fields);
        } else {
          // Fallback to show all keys in order
          setFields(
            Object.keys(result).map((k) => ({
              key: k,
              label: k.replace(/_/g, " ").replace(/\b\w/g, (l) => l.toUpperCase()),
            }))
          );
        }
      })
      .catch(() => {
        setData(null);
        setFields([]);
      })
      .finally(() => setLoading(false));
  }, [viewUrl]);

  return (
    <Offcanvas show={!!viewUrl} onHide={onClose} placement="end" className="offcanvas-halfwidth" >
      <Offcanvas.Header closeButton>
        <Offcanvas.Title>View Details</Offcanvas.Title>
      </Offcanvas.Header>
      <Offcanvas.Body>
        {loading ? (
          <div className="text-center text-muted">Loading…</div>
        ) : data ? (
          <table className="table table-sm table-hover table-striped">
            <tbody>
              {fields.map((field) => (
                <tr key={field.key}>
                  <th className="text-muted" style={{ width: "35%" }}>
                    {field.label}
                  </th>
                  <td>{data?.[field.key] ?? <span className="text-muted">—</span>}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <div className="text-danger text-center">Failed to load details.</div>
        )}
      </Offcanvas.Body>
    </Offcanvas>
  );
};

export default ModelViewDrawer;
