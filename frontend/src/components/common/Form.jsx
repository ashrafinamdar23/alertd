import { apiRequest } from "../../services/api";
import React, { useState, useEffect } from "react";

import { fetchOptions } from "../../services/options";
import CoeSelect from "./CoeSelect";
import CoeMultiSelect from "./CoeMultiSelect";


function Form({
  fields = [],
  submitUrl = "",
  method = "POST",
  onSuccess = () => {},
  onError = () => {},
  submitLabel = "Submit"
}) {
  // Initialize form state with field names
  const initialFormState = fields.reduce((acc, field) => {
    if (field.type === "checkbox") {
      acc[field.name] = field.value || false;
    } else if (field.type === "radio") {
      acc[field.name] = field.options?.[0]?.value || "";
    } else if (field.type === "multiselect") {
      acc[field.name] = Array.isArray(field.value) ? field.value : (field.value ? [field.value] : []);
    } else {
      acc[field.name] = field.value || "";
    }
    return acc;
  }, {});

  const [formData, setFormData] = useState(initialFormState);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [optionsMap, setOptionsMap] = useState({});   // fieldName -> [{value,label}]
  const [optsLoading, setOptsLoading] = useState(false);


  // Fetch async options for fields that declare options_url
  useEffect(() => {
    const withUrl = fields
      .filter(f => (f.type === "select" || f.type === "multiselect") && !!f.options_url);
    if (withUrl.length === 0) return;
    let cancelled = false;
    (async () => {
      try {
        setOptsLoading(true);
        const entries = await Promise.all(
          withUrl.map(async f => {
            const opts = await fetchOptions(f.options_url);
            return [f.name, opts];
          })
        );
        if (!cancelled) setOptionsMap(Object.fromEntries(entries));
      } catch (e) {
        console.error("Failed to load async options", e);
      } finally {
        if (!cancelled) setOptsLoading(false);
      }
    })();
    return () => { cancelled = true; };
  }, [fields]);

  function handleChange(e) {
    const { name, type, value, checked, multiple, options } = e.target;
    if (type === "checkbox") {
      setFormData(prev => ({
        ...prev,
        [name]: checked,
      }));
    } else if (multiple) {
      const selected = Array.from(options)
        .filter(option => option.selected)
        .map(option => option.value);
      setFormData(prev => ({
        ...prev,
        [name]: selected,
      }));
    } else {
      setFormData(prev => ({
        ...prev,
        [name]: value,
      }));
    }
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      let dataToSend = formData;

      const res = await apiRequest({
        url: submitUrl,
        method,
        data: dataToSend,
      });

      setLoading(false);
      // Only close modal if API returns status: "success"
      if (res.data && res.data.status === "success") {
        onSuccess(res.data.msg || "Success");
      } else {
        setError(res.data?.msg || "Submission failed");
        onError();
      }
    } catch (err) {
      setLoading(false);

      let message = "Submission failed";
      const responseData = err?.response?.data;

      if (responseData) {
        if (responseData.msg) message = responseData.msg;
        if (Array.isArray(responseData.data)) {
          const details = responseData.data
            .map(e => {
              const locPath = e.loc?.slice(1).join(".") || e.loc.join(".");
              return `${locPath}: ${e.msg}`;
            })
            .join("; ");
          if (details) message += ` - ${details}`;
        }
      }

      setError(message);
      onError();
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      {fields.map((field) => {
        switch (field.type) {
          case "text":
          case "email":
          case "password":
          case "number":
          case "date":
            return (
              <div className="mb-3" key={field.name}>
                <label htmlFor={field.name} className="form-label">{field.label}</label>
                <input
                  id={field.name}
                  type={field.type}
                  name={field.name}
                  className="form-control"
                  value={formData[field.name]}
                  placeholder={field.placeholder || ""}
                  required={field.required || false}
                  autoComplete={field.autocomplete || undefined}
                  min={field.min}
                  max={field.max}
                  step={field.step}
                  onChange={handleChange}
                />
              </div>
            );

          case "textarea":
            return (
              <div className="mb-3" key={field.name}>
                <label htmlFor={field.name} className="form-label">{field.label}</label>
                <textarea
                  id={field.name}
                  name={field.name}
                  className="form-control"
                  value={formData[field.name]}
                  placeholder={field.placeholder || ""}
                  required={field.required || false}
                  onChange={handleChange}
                />
              </div>
            );

           case "select_search": {
          const opts = optionsMap[field.name] || field.options || [];
          return (
            <CoeSelect
              key={field.name}
              name={field.name}
              label={field.label}
              value={formData[field.name]}
              options={opts}
              required={field.required || false}
              disabled={field.options_url && optsLoading}
              onChange={(val) => setFormData(prev => ({ ...prev, [field.name]: val }))}
            />
          );
        }

          case "checkbox":
            return (
              <div className="form-check mb-3" key={field.name}>
                <input
                  id={field.name}
                  type="checkbox"
                  name={field.name}
                  className="form-check-input"
                  checked={formData[field.name]}
                  onChange={handleChange}
                />
                <label htmlFor={field.name} className="form-check-label">{field.label}</label>
              </div>
            );

          case "radio":
            return (
              <fieldset className="mb-3" key={field.name}>
                <legend>{field.label}</legend>
                {field.options && field.options.map((opt) => (
                  <div className="form-check" key={opt.value}>
                    <input
                      className="form-check-input"
                      type="radio"
                      name={field.name}
                      id={`${field.name}-${opt.value}`}
                      value={opt.value}
                      checked={formData[field.name] === opt.value}
                      onChange={handleChange}
                      required={field.required || false}
                    />
                    <label className="form-check-label" htmlFor={`${field.name}-${opt.value}`}>
                      {opt.label}
                    </label>
                  </div>
                ))}
              </fieldset>
            );

          case "select":  
          if (field.searchable) {
            const opts = optionsMap[field.name] || field.options || [];
            return (
              <CoeSelect
                key={field.name}
                name={field.name}
                label={field.label}
                value={formData[field.name]}
                options={opts}
                required={field.required || false}
                disabled={field.options_url && optsLoading}
                onChange={(val) => setFormData(prev => ({ ...prev, [field.name]: val }))}
              />
            );
          }
          return (
            <div className="mb-3" key={field.name}>
              <label htmlFor={field.name} className="form-label">{field.label}</label>
              <select
                id={field.name}
                name={field.name}
                className="form-select"
                value={formData[field.name]}
                required={field.required || false}
                onChange={handleChange}
                disabled={field.options_url && optsLoading}
              >
                <option value="">Select an option</option>
                {(optionsMap[field.name] || field.options || []).map((opt) => (
                  <option key={opt.value} value={opt.value}>{opt.label}</option>
                ))}
              </select>
            </div>
          );

          case "multiselect":
            if (field.widget === "transfer") {
              const opts = optionsMap[field.name] || field.options || [];
              return (
                <CoeMultiSelect
                  key={field.name}
                  name={field.name}
                  label={field.label}
                  options={opts}
                  value={formData[field.name] || []}
                  onChange={(vals) => setFormData(prev => ({ ...prev, [field.name]: vals }))}
                  disabled={field.options_url && optsLoading}
                  required={field.required || false}
                />
              );
            }
            return (
              <div className="mb-3" key={field.name}>
                <label htmlFor={field.name} className="form-label">{field.label}</label>
                <select
                  id={field.name}
                  name={field.name}
                  className="form-select"
                  multiple
                  value={formData[field.name] || []}
                  required={field.required || false}
                  onChange={handleChange}
                  style={{ minHeight: 120 }}
                  disabled={field.options_url && optsLoading}
                >
                  {(optionsMap[field.name] || field.options || []).map(opt => (
                    <option key={opt.value} value={opt.value}>
                      {opt.label}
                    </option>
                  ))}
                </select>
              </div>
            );

          case "time":
            return (
              <div className="mb-3" key={field.name}>
                <label htmlFor={field.name} className="form-label">{field.label}</label>
                <input
                  id={field.name}
                  type="time"
                  name={field.name}
                  className="form-control"
                  value={formData[field.name]}
                  required={field.required || false}
                  onChange={handleChange}
                  step={field.step}
                />
              </div>
            );

          case "hidden":
            return (
              <input
                key={field.name}
                type="hidden"
                name={field.name}
                value={formData[field.name]}
              />
            );

          default:
            return null;
        }
      })}

      {error && <div className="alert alert-danger">{error}</div>}

      <button type="submit" className="btn btn-primary" disabled={loading}>
        {loading ? "Please wait..." : submitLabel}
      </button>
    </form>
  );
}

export default Form;
