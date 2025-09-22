// src/components/catchtower/AlertListPage.jsx
import ModelListPageWithSearch from "../../components/common/ModelListPageWithSearch";

export default function AlertListPage() {
  return (
    <ModelListPageWithSearch
      metaUrl="/api/catchtower/alerts/list/meta"
      dataUrl="/api/catchtower/alerts/list"
      title="Alerts"
      viewUrlTemplate="/api/catchtower/alerts/view/{id}"
    />
  );
}
