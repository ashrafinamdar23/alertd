import ModelListPageWithSearch from "../../components/common/ModelListPageWithSearch";

export default function ClusterListPage() {
  return (
    <ModelListPageWithSearch
      metaUrl="/api/catchtower/clusters/list/meta"
      dataUrl="/api/catchtower/clusters/list"
      title="Clusters"
    />
  );
}