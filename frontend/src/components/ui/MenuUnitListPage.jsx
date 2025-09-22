// src/components/ui/MenuUnitListPage.jsx
import React from "react";
import ModelListPage from "../common/ModelListPage";

export default function MenuUnitListPage() {
  return (
    <ModelListPage
      metaUrl="/api/ui/menuunits/list/meta"
      dataUrl="/api/ui/menuunits/list"
      title="Menu Units"
    />
  );
}
