import React from "react";
import { Container } from "react-bootstrap";

const Footer = () => (
  <footer className="bg-dark text-white mt-auto py-3">
    <Container className="text-center">
      © {new Date().getFullYear()} ceventops. All rights reserved.
    </Container>
  </footer>
);

export default Footer;
