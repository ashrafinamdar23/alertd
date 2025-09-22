// src/components/TableCardWithSearch.jsx
import React, { useState } from "react";
import { Card, Button, Table, Pagination, InputGroup, FormControl } from "react-bootstrap";

export default function TableCardWithSearch({
  title,
  columns,
  data,
  onAdd,
  pagination,
  actions,
  searchPlaceholder = "Search...",
  onSearch,
  searchValue,
  loading = false,
  ...props
}) {
  // For uncontrolled usage (if parent doesn't provide searchValue/onSearch)
  const [internalSearch, setInternalSearch] = useState("");

  const handleSearchChange = (e) => {
    const value = e.target.value;
    if (onSearch) {
      onSearch(value);
    }
    setInternalSearch(value);
  };

  return (
    <Card className="mb-4 shadow-sm rounded-4">
      <Card.Header>
        <div className="d-flex flex-wrap gap-2 align-items-center justify-content-between">
          <h5 className="mb-0">{title}</h5>
          <div className="d-flex gap-2 align-items-center ms-auto">
            <InputGroup>
              <FormControl
                placeholder={searchPlaceholder}
                value={searchValue !== undefined ? searchValue : internalSearch}
                onChange={handleSearchChange}
                style={{ minWidth: 180 }}
              />
              {loading && (
                <InputGroup.Text>
                  <span className="spinner-border spinner-border-sm" role="status" aria-hidden="true" />
                </InputGroup.Text>
              )}
            </InputGroup>
            {onAdd && (
              <Button variant="primary" onClick={onAdd}>
                Add
              </Button>
            )}
          </div>
        </div>
      </Card.Header>
      <Card.Body className="p-0">
        <Table hover responsive className="mb-0 mt-0">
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
                  {columns.map((col) => {
                    const value = row[col.key];
                    return (
                      <td key={col.key}>
                        {(() => {
                          if (col.type === "boolean") {
                            if (value === true) return <span className="text-success">Active</span>;
                            if (value === false) return <span className="text-danger">Inactive</span>;
                            return "";
                          }
                          if (col.type === "datetime") {
                            return value ? new Date(value).toLocaleString() : "";
                          }
                          if (col.key === "options" && Array.isArray(row.options)) {
                            return (
                              <div style={{ whiteSpace: "pre-line" }}>
                                {row.options.map(opt => (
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
                          if (
                            value &&
                            typeof value === "object" &&
                            value !== null &&
                            value.label
                          ) {
                            return (
                              <>
                                {value.icon && <i className={`bi bi-${value.icon} me-1`}></i>}
                                {value.label}
                                {value.url && (
                                  <span className="text-muted" style={{ fontSize: "0.95em" }}>
                                    {" "}({value.url})
                                  </span>
                                )}
                              </>
                            );
                          }
                          return value ?? "";
                        })()}
                      </td>
                    );
                  })}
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
}
