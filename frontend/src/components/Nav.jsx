import React from "react";
import { NavLink } from "react-router-dom";

const links = [
  { to: "/dashboard", label: "Dashboard" },
  { to: "/module-1", label: "Module 1" },
  { to: "/module-2", label: "Module 2" },
  { to: "/module-3", label: "Module 3" },
  { to: "/module-4", label: "Module 4" },
  { to: "/module-5", label: "Module 5" }
];

export default function Nav() {
  return (
    <aside className="nav">
      <div className="logo">Smart Campus</div>
      <nav>
        {links.map((link) => (
          <NavLink key={link.to} to={link.to} className="nav-link">
            {link.label}
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}
