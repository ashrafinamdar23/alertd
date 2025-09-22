import React from "react";
import Navbar from "./Navbar";

function Layout({ children }) {
  return (
    <>
      <Navbar />
      <main className="container-fluid px-3 py-3">{children}</main>
      <footer />
    </>
  );
}

export default Layout;