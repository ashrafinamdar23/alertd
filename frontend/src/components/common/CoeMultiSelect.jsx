import React, { useMemo, useState } from "react";

/**
 * CoeMultiSelect (dual-list transfer)
 *
 * Props:
 * - name: string
 * - label?: string
 * - options: Array<{ value: string|number, label: string }>
 * - value: Array<string|number>  // selected values
 * - onChange: (newValues: Array<string|number>) => void
 * - disabled?: boolean
 * - required?: boolean
 * - leftTitle?: string
 * - rightTitle?: string
 * - className?: string
 */
export default function CoeMultiSelect({
  name,
  label,
  options = [],
  value = [],
  onChange,
  disabled = false,
  required = false,
  leftTitle = "Available",
  rightTitle = "Selected",
  className = "",
}) {
  const selectedSet = useMemo(() => new Set(value.map(v => String(v))), [value]);

  const available = useMemo(
    () => options.filter(o => !selectedSet.has(String(o.value))),
    [options, selectedSet]
  );
  const chosen = useMemo(
    () => options.filter(o => selectedSet.has(String(o.value))),
    [options, selectedSet]
  );

  const [leftQuery, setLeftQuery] = useState("");
  const [rightQuery, setRightQuery] = useState("");
  const [leftChecked, setLeftChecked] = useState(new Set());
  const [rightChecked, setRightChecked] = useState(new Set());

  const leftFiltered = useMemo(() => {
    const q = leftQuery.toLowerCase().trim();
    if (!q) return available;
    return available.filter(o =>
      o.label.toLowerCase().includes(q) || String(o.value).toLowerCase().includes(q)
    );
  }, [available, leftQuery]);

  const rightFiltered = useMemo(() => {
    const q = rightQuery.toLowerCase().trim();
    if (!q) return chosen;
    return chosen.filter(o =>
      o.label.toLowerCase().includes(q) || String(o.value).toLowerCase().includes(q)
    );
  }, [chosen, rightQuery]);

  function toggle(setter, set, key) {
    const k = String(key);
    const next = new Set(set);
    if (next.has(k)) next.delete(k); else next.add(k);
    setter(next);
  }

  function moveRight() {
    if (disabled || leftChecked.size === 0) return;
    const toAdd = Array.from(leftChecked);
    const merged = Array.from(new Set([...value.map(String), ...toAdd])).map(s => {
      // keep original type if present in options
      const opt = options.find(o => String(o.value) === s);
      return opt ? opt.value : s;
    });
    onChange?.(merged);
    setLeftChecked(new Set());
  }

  function moveLeft() {
    if (disabled || rightChecked.size === 0) return;
    const remove = new Set(rightChecked);
    const next = value.filter(v => !remove.has(String(v)));
    onChange?.(next);
    setRightChecked(new Set());
  }

  function moveAllRight() {
    if (disabled || available.length === 0) return;
    const all = Array.from(new Set([...value.map(String), ...available.map(o => String(o.value))])).map(s => {
      const opt = options.find(o => String(o.value) === s);
      return opt ? opt.value : s;
    });
    onChange?.(all);
    setLeftChecked(new Set());
  }

  function moveAllLeft() {
    if (disabled || chosen.length === 0) return;
    onChange?.([]);
    setRightChecked(new Set());
  }

  return (
    <div className={`mb-3 ${className}`}>
      {label && (
        <label className="form-label">
          {label}{required ? " *" : ""}
        </label>
      )}

      <div className="row g-2 align-items-center">
        {/* Left: Available */}
        <div className="col-12 col-md-5">
          <div className="card h-100">
            <div className="card-header py-2 d-flex justify-content-between align-items-center">
              <span className="small text-muted">{leftTitle}</span>
              <span className="badge bg-light text-dark">{available.length}</span>
            </div>
            <div className="card-body p-2">
              <input
                type="text"
                className="form-control form-control-sm mb-2"
                placeholder="Search…"
                value={leftQuery}
                onChange={e => setLeftQuery(e.target.value)}
                disabled={disabled}
              />
              <div className="list-group" style={{ maxHeight: 240, overflowY: "auto" }}>
                {leftFiltered.map(o => {
                  const key = String(o.value);
                  const checked = leftChecked.has(key);
                  return (
                    <button
                      type="button"
                      key={key}
                      className={
                        "list-group-item list-group-item-action d-flex align-items-center " +
                        (checked ? "active" : "")
                      }
                      onClick={() => toggle(setLeftChecked, leftChecked, key)}
                      disabled={disabled}
                    >
                      <input
                        type="checkbox"
                        className="form-check-input me-2"
                        checked={checked}
                        readOnly
                      />
                      
                      <span style={{ whiteSpace: "normal", wordBreak: "break-word" }}>{o.label}</span>
                    </button>
                  );
                })}
                {leftFiltered.length === 0 && (
                  <div className="text-muted small px-2 py-1">No results</div>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Middle buttons */}
        <div className="col-12 col-md-2 d-flex flex-column align-items-center justify-content-center gap-2 py-2">
          <button type="button" className="btn btn-outline-secondary btn-sm w-100" onClick={moveRight} disabled={disabled || leftChecked.size === 0}>
            Add <span className="d-none d-md-inline">→</span>
          </button>
          <button type="button" className="btn btn-outline-secondary btn-sm w-100" onClick={moveAllRight} disabled={disabled || available.length === 0}>
            Add all <span className="d-none d-md-inline">≫</span>
          </button>
          <button type="button" className="btn btn-outline-secondary btn-sm w-100" onClick={moveLeft} disabled={disabled || rightChecked.size === 0}>
            Remove <span className="d-none d-md-inline">←</span>
          </button>
          <button type="button" className="btn btn-outline-secondary btn-sm w-100" onClick={moveAllLeft} disabled={disabled || chosen.length === 0}>
            Remove all <span className="d-none d-md-inline">≪</span>
          </button>
        </div>

        {/* Right: Selected */}
        <div className="col-12 col-md-5">
          <div className="card h-100">
            <div className="card-header py-2 d-flex justify-content-between align-items-center">
              <span className="small text-muted">{rightTitle}</span>
              <span className="badge bg-light text-dark">{chosen.length}</span>
            </div>
            <div className="card-body p-2">
              <input
                type="text"
                className="form-control form-control-sm mb-2"
                placeholder="Search…"
                value={rightQuery}
                onChange={e => setRightQuery(e.target.value)}
                disabled={disabled}
              />
              <div className="list-group" style={{ maxHeight: 240, overflowY: "auto" }}>
                {rightFiltered.map(o => {
                  const key = String(o.value);
                  const checked = rightChecked.has(key);
                  return (
                    <button
                      type="button"
                      key={key}
                      className={
                        "list-group-item list-group-item-action d-flex align-items-center " +
                        (checked ? "active" : "")
                      }
                      onClick={() => toggle(setRightChecked, rightChecked, key)}
                      disabled={disabled}
                    >
                      <input
                        type="checkbox"
                        className="form-check-input me-2"
                        checked={checked}
                        readOnly
                      />
                      <span style={{ whiteSpace: "normal", wordBreak: "break-word" }}>{o.label}</span>
                    </button>
                  );
                })}
                {rightFiltered.length === 0 && (
                  <div className="text-muted small px-2 py-1">No results</div>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* hidden input (optional) */}
      <input type="hidden" name={name} value={JSON.stringify(value ?? [])} />
    </div>
  );
}
