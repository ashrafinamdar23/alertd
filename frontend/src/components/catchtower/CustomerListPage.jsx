// src/components/catchtower/CustomerListPage.jsx
import React from "react";
import ModelListPage from "../common/ModelListPage";

export default function CustomerListPage() {
  return (
    <ModelListPage
      metaUrl="/api/catchtower/customers/list/meta"
      dataUrl="/api/catchtower/customers/list"
      title="Customers"
    />
  );
}
