// src/component/ui/NavbarMenuItemListPage.jsx
import ModelListPageWithSearch from "../../components/common/ModelListPageWithSearch";

export default function NavbarMenuItemListPage() {
  return (
    <ModelListPageWithSearch
      metaUrl="/api/ui/navbarmenuitems/list/meta"
      dataUrl="/api/ui/navbarmenuitems/list"
      title="Navbar Menu Items"
    />
  );
}