// src/components/TableCard.jsx
import React from "react";
import { Card, Button, Table, Pagination } from "react-bootstrap";

const TableCard = ({
  title,
  columns,
  data,
  onAdd,
  pagination,
  actions,
}) => {
  // Helper for rendering menuunit/menudropdown object
  const renderMenuObj = (obj) => {
    if (!obj) return "";
    return (
      <span>
        {obj.icon && <i className={`bi bi-${obj.icon} me-1`}></i>}
        {obj.label}
        {obj.url && (
          <span className="text-muted ms-2" style={{ fontSize: "0.95em" }}>
            ({obj.url})
          </span>
        )}
      </span>
    );
  };

  return (
    <Card className="mb-4 shadow-sm rounded-4">
      <Card.Header className="d-flex justify-content-between align-items-center">
        <h5 className="mb-0">{title}</h5>
        {onAdd && (
          <Button variant="primary" onClick={onAdd}>
            Add
          </Button>
        )}
      </Card.Header>
      <Card.Body className="p-0">
        <Table hover responsive className="mb-0">
          <thead>
            <tr>
              {columns.map((col) => (
                <th key={col.key}>{col.label}</th>
              ))}
              {actions && <th>Actions</th>}
            </tr>
          </thead>
          <tbody>
            {data.length === 0 ? (
              <tr>
                <td colSpan={columns.length + (actions ? 1 : 0)} className="text-center text-muted">
                  No data found.
                </td>
              </tr>
            ) : (
              data.map((row, idx) => (
                <tr key={row.id || idx}>
                  {columns.map((col) => (
                    <td key={col.key}>
                      {(() => {
                        const cell = row[col.key];
                        // Boolean type: show Active/Inactive
                        if (col.type === "boolean") {
                          if (cell === true) return <span className="text-success">Active</span>;
                          if (cell === false) return <span className="text-danger">Inactive</span>;
                          return "";
                        }
                        // Datetime
                        if (col.type === "datetime") {
                          return cell ? new Date(cell).toLocaleString() : "";
                        }
                        // Dropdown options array
                        if (col.key === "options" && Array.isArray(cell)) {
                          return (
                            <div style={{ whiteSpace: "pre-line" }}>
                              {cell.map(opt => (
                                <div key={opt.id || opt.value}>
                                  {opt.icon && <i className={`bi bi-${opt.icon} me-1`}></i>}
                                  <span>{opt.label}</span>
                                  {opt.url && (
                                    <span className="text-muted" style={{ fontSize: "0.95em" }}>
                                      {" "}({opt.url})
                                    </span>
                                  )}
                                </div>
                              ))}
                            </div>
                          );
                        }
                        // Render menuunit or menudropdown as label+icon+url
                        if (
                          (col.key === "menuunit" || col.key === "menudropdown") &&
                          cell && typeof cell === "object"
                        ) {
                          return renderMenuObj(cell);
                        }
                        // General fallback: if object with label, render as label (for future-proofing)
                        if (cell && typeof cell === "object" && cell.label) {
                          return renderMenuObj(cell);
                        }
                        // Default for strings, numbers, etc.
                        return cell ?? "";
                      })()}
                    </td>
                  ))}
                  {actions && <td>{actions(row)}</td>}
                </tr>
              ))
            )}
          </tbody>
        </Table>
      </Card.Body>
      <Card.Footer className="d-flex justify-content-end">
        <Pagination>
          <Pagination.Prev
            onClick={() => pagination.onPageChange(pagination.page - 1)}
            disabled={pagination.page === 1}
          />
          {[...Array(pagination.totalPages)].map((_, idx) => (
            <Pagination.Item
              key={idx + 1}
              active={pagination.page === idx + 1}
              onClick={() => pagination.onPageChange(idx + 1)}
            >
              {idx + 1}
            </Pagination.Item>
          ))}
          <Pagination.Next
            onClick={() => pagination.onPageChange(pagination.page + 1)}
            disabled={pagination.page === pagination.totalPages}
          />
        </Pagination>
      </Card.Footer>
    </Card>
  );
};

export default TableCard;
