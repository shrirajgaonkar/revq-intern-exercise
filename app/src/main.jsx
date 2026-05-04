import React from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";
import { ProductPage } from "./pages/ProductPage.jsx";

const rootElement = document.getElementById("root");

if (!rootElement) {
  throw new Error("Root element #root was not found.");
}

createRoot(rootElement).render(
  <React.StrictMode>
    <ProductPage />
  </React.StrictMode>
);
