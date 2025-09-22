import React from "react";
import { Routes, Route, Navigate } from "react-router-dom";

import LoginForm from "./components/LoginForm";
import Layout from "./components/Layout";
import Home from "./components/Home";
import ChangePassword from "./components/auth/ChangePassword";
import UserListPage from "./components/user/UserListPage"; // <--- Add this line
import { useAuthStore } from "./store/useAuthStore";
import GlobalAlert from "./components/GlobalAlert";
import MenuUnitListPage from "./components/ui/MenuUnitListPage";
import MenuDropdownListPage from "./components/ui/MenuDropdownListPage";
import NavbarMenuItemListPage from "./components/ui/NavbarMenuItemListPage";
import CustomerListPage from "./components/catchtower/CustomerListPage";
import ClusterListPage from "./components/catchtower/ClusterListPage";
import AlertListPage from "./components/catchtower/AlertListPage";
import "./App.css";

function App() {
  const token = useAuthStore(state => state.token);

  if (!token) {
    return (
      <>
        <GlobalAlert />
        <LoginForm />
      </>
    );
  }

  return (
    <>
      <GlobalAlert />
      <Layout>
        <Routes>
          <Route path="/app" element={<Home />} />
          <Route path="/app/auth/change-password" element={<ChangePassword />} />
          <Route path="/app/users" element={<UserListPage />} /> {/* <-- Added route */}
          <Route path="/app/ui/menuunits" element={<MenuUnitListPage />} />
          <Route path="/app/ui/menudropdowns" element={<MenuDropdownListPage />} />
          <Route path="/app/ui/navbarmenuitems" element={<NavbarMenuItemListPage  />} />
          {/* Catchtower Routes */}
          <Route path="/app/catchtower/customers" element={<CustomerListPage />} />
          <Route path="/app/catchtower/clusters" element={<ClusterListPage />} />
          <Route path="/app/catchtower/alerts" element={<AlertListPage />} />
          {/* Add more routes here as needed */}
          <Route path="*" element={<Navigate to="/app" replace />} />
        </Routes>
      </Layout>
    </>
  );
}

export default App;
