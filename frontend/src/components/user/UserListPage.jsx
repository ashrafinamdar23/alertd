import React from "react";
import ModelListPage from "../common/ModelListPage";

export default function UserListPage() {
  return (
    <ModelListPage
      metaUrl="/api/users/list/meta"
      dataUrl="/api/users"
      title="Users"
    />
  );
}