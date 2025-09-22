import React from "react";
import ModelListPage from "../common/ModelListPage";

export default function MenuDropdownListPage() {
  return (
    <ModelListPage
      metaUrl="/api/ui/menudropdowns/list/meta"
      dataUrl="/api/ui/menudropdowns/list"
      title="Menu Dropdowns"
    />
  );
}
