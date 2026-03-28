/**
 * Sidebar navigation with role-based menu items.
 */

import React from "react";
import { useSelector } from "react-redux";
import { NavLink } from "react-router-dom";

const menuItems = [
  {
    label: "Dashboard",
    path: "/",
    icon: "dashboard",
    roles: ["ADMIN", "DOCTOR", "NURSE", "RECEPTIONIST", "LAB_TECH", "PHARMACIST"],
  },
  {
    label: "Patients",
    path: "/patients",
    icon: "people",
    roles: ["ADMIN", "DOCTOR", "NURSE", "RECEPTIONIST"],
  },
  {
    label: "Doctors",
    path: "/doctors",
    icon: "medical",
    roles: ["ADMIN", "RECEPTIONIST", "NURSE"],
  },
  {
    label: "Appointments",
    path: "/appointments",
    icon: "calendar",
    roles: ["ADMIN", "DOCTOR", "NURSE", "RECEPTIONIST"],
  },
  {
    label: "Medical Records",
    path: "/records",
    icon: "folder",
    roles: ["ADMIN", "DOCTOR", "NURSE"],
  },
  {
    label: "Departments",
    path: "/departments",
    icon: "building",
    roles: ["ADMIN", "DOCTOR", "NURSE"],
  },
  {
    label: "Pharmacy",
    path: "/pharmacy",
    icon: "pill",
    roles: ["ADMIN", "PHARMACIST", "DOCTOR"],
  },
  {
    label: "Laboratory",
    path: "/laboratory",
    icon: "flask",
    roles: ["ADMIN", "LAB_TECH", "DOCTOR"],
  },
  {
    label: "Billing",
    path: "/billing",
    icon: "receipt",
    roles: ["ADMIN", "RECEPTIONIST"],
  },
];

const Sidebar = ({ isCollapsed, onToggle }) => {
  const { user } = useSelector((state) => state.auth);
  const userRole = user?.role || "";

  const visibleItems = menuItems.filter((item) =>
    item.roles.includes(userRole)
  );

  return (
    <aside className={`sidebar ${isCollapsed ? "sidebar--collapsed" : ""}`}>
      <div className="sidebar-header">
        <button className="sidebar-toggle" onClick={onToggle}>
          {isCollapsed ? ">>" : "<<"}
        </button>
      </div>

      <nav className="sidebar-nav">
        <ul className="sidebar-menu">
          {visibleItems.map((item) => (
            <li key={item.path} className="sidebar-menu-item">
              <NavLink
                to={item.path}
                className={({ isActive }) =>
                  `sidebar-link ${isActive ? "sidebar-link--active" : ""}`
                }
                end={item.path === "/"}
              >
                <span className="sidebar-icon">{item.icon}</span>
                {!isCollapsed && (
                  <span className="sidebar-label">{item.label}</span>
                )}
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>

      {!isCollapsed && (
        <div className="sidebar-footer">
          <div className="sidebar-user">
            <span className="sidebar-user-role">
              {user?.role_display || user?.role}
            </span>
            <span className="sidebar-version">MediCore v1.0</span>
          </div>
        </div>
      )}
    </aside>
  );
};

export default Sidebar;
