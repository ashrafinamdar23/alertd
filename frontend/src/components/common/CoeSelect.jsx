import React, { useEffect, useMemo, useRef, useState } from "react";

/**
 * CoeSelect: searchable single-select dropdown (Bootstrap-styled)
 *
 * Props:
 * - name: string (required)
 * - label?: string
 * - value: string | number | null
 * - options: Array<{ value: string|number, label: string }>
 * - onChange: (newValue) => void
 * - placeholder?: string
 * - disabled?: boolean
 * - required?: boolean
 * - className?: string  // applied on outer wrapper
 */
export default function CoeSelect({
  name,
  label,
  value,
  options = [],
  onChange,
  placeholder = "Select an option",
  disabled = false,
  required = false,
  className = "",
}) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [activeIdx, setActiveIdx] = useState(-1);

  const wrapRef = useRef(null);
  const inputRef = useRef(null);
  const listRef = useRef(null);

  const selected = useMemo(
    () => options.find(o => String(o.value) === String(value)) || null,
    [options, value]
  );

  const filtered = useMemo(() => {
    if (!query.trim()) return options;
    const q = query.toLowerCase();
    return options.filter(
      o =>
        o.label.toLowerCase().includes(q) ||
        String(o.value).toLowerCase().includes(q)
    );
  }, [options, query]);

  // Close when clicking outside
  useEffect(() => {
    function onDocClick(e) {
      if (!wrapRef.current) return;
      if (!wrapRef.current.contains(e.target)) setOpen(false);
    }
    document.addEventListener("mousedown", onDocClick);
    return () => document.removeEventListener("mousedown", onDocClick);
  }, []);

  // Reset active index and focus search when opening
  useEffect(() => {
    if (open) {
      setActiveIdx(filtered.length ? 0 : -1);
      // focus the search box
      setTimeout(() => inputRef.current?.focus(), 0);
    } else {
      setQuery("");
    }
  }, [open, filtered.length]);

  function handleToggle() {
    if (disabled) return;
    setOpen(o => !o);
    // ensure list scroll reset
    setTimeout(() => {
      if (listRef.current) listRef.current.scrollTop = 0;
    }, 0);
  }

  function handleSelect(val) {
    onChange?.(val);
    setOpen(false);
  }

  function onKeyDown(e) {
    // open with keyboard
    if (!open && (e.key === "ArrowDown" || e.key === "Enter" || e.key === " ")) {
      e.preventDefault();
      setOpen(true);
      return;
    }
    if (!open) return;

    if (e.key === "Escape") {
      e.preventDefault();
      setOpen(false);
    } else if (e.key === "ArrowDown") {
      e.preventDefault();
      setActiveIdx(i => Math.min(i + 1, filtered.length - 1));
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setActiveIdx(i => Math.max(i - 1, 0));
    } else if (e.key === "Enter") {
      e.preventDefault();
      if (filtered[activeIdx]) handleSelect(filtered[activeIdx].value);
    }
  }

  return (
    <div className={`mb-3 position-relative ${className}`} ref={wrapRef}>
      {label && (
        <label htmlFor={`${name}-button`} className="form-label">
          {label}
          {required ? " *" : ""}
        </label>
      )}

      {/* trigger styled like a select */}
      <button
        id={`${name}-button`}
        type="button"
        className="form-select text-start d-flex align-items-center justify-content-between"
        onClick={handleToggle}
        onKeyDown={onKeyDown}
        aria-haspopup="listbox"
        aria-expanded={open}
        disabled={disabled}
      >
        <span className={selected ? "" : "text-muted"}>
          {selected ? selected.label : placeholder}
        </span>
        <span className="ms-2 bi bi-caret-down-fill" aria-hidden="true" />
      </button>

      {/* dropdown */}
      {open && (
        <div
          className="dropdown-menu show w-100 p-2 shadow"
          style={{
            maxHeight: 320,
            position: "absolute",
            top: "100%",
            left: 0,
            right: 0,
            zIndex: 1060, // above Bootstrap modals if used inside one
          }}
        >
          <input
            ref={inputRef}
            type="text"
            className="form-control form-control-sm mb-2"
            placeholder="Search…"
            value={query}
            onChange={e => setQuery(e.target.value)}
            onKeyDown={onKeyDown}
          />
          <div
            ref={listRef}
            role="listbox"
            aria-labelledby={`${name}-button`}
            className="list-group"
            style={{ maxHeight: 240, overflowY: "auto" }}
          >
            {filtered.length === 0 && (
              <div className="text-muted small px-2 py-1">No results</div>
            )}
            {filtered.map((opt, idx) => {
              const isSelected = String(opt.value) === String(value);
              const isActive = idx === activeIdx;
              return (
                <button
                  type="button"
                  key={opt.value}
                  className={
                    "list-group-item list-group-item-action d-flex justify-content-between align-items-center" +
                    (isActive ? " active" : "") +
                    (isSelected && !isActive ? " fw-semibold" : "")
                  }
                  role="option"
                  aria-selected={isSelected}
                  onMouseEnter={() => setActiveIdx(idx)}
                  onClick={() => handleSelect(opt.value)}
                >
                  <span>{opt.label}</span>
                  {isSelected && <i className="bi bi-check2" />}
                </button>
              );
            })}
          </div>
        </div>
      )}

      {/* hidden input for plain HTML forms / libs */}
      <input type="hidden" name={name} value={value ?? ""} />
    </div>
  );
}
