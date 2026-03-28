/**
 * Application footer shown at the bottom of the main layout.
 */

import React from "react";

const Footer = () => {
  const currentYear = new Date().getFullYear();

  return (
    <footer className="app-footer">
      <div className="footer-content">
        <div className="footer-left">
          <span className="footer-brand">MediCore HMS</span>
          <span className="footer-separator">|</span>
          <span className="footer-copy">
            &copy; {currentYear} MediCore Hospital Management System. All rights
            reserved.
          </span>
        </div>
        <div className="footer-right">
          <span className="footer-version">Version 1.0.0</span>
          <span className="footer-separator">|</span>
          <a href="/help" className="footer-link">
            Help & Support
          </a>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
