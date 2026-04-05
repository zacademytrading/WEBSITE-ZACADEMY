/**
 * Main Layout Component
 * Navigation, Sidebar, dan Main Content Area
 */

import React, { useEffect, useState } from "react";
import { useAuthStore, useUIStore, useSignalStore } from "../store";
import { useNavigate, useLocation, Outlet } from "react-router-dom";
import {
  FiMenu,
  FiX,
  FiTrendingUp,
  FiBarChart2,
  FiSettings,
  FiLogOut,
  FiBell,
} from "react-icons/fi";

interface NavItem {
  name: string;
  path: string;
  icon: React.ReactNode;
}

const navItems: NavItem[] = [
  {
    name: "Dashboard",
    path: "/dashboard",
    icon: <FiBarChart2 size={20} />,
  },
  {
    name: "Signals",
    path: "/signals",
    icon: <FiTrendingUp size={20} />,
  },
  {
    name: "Market",
    path: "/market",
    icon: <FiBarChart2 size={20} />,
  },
  {
    name: "Settings",
    path: "/settings",
    icon: <FiSettings size={20} />,
  },
];

export const MainLayout: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const { user, logout } = useAuthStore();
  const { sidebarOpen, toggleSidebar, notifications } = useUIStore();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
    // Redirect to login if not authenticated
    if (!user) {
      navigate("/login");
    }
  }, [user, navigate]);

  if (!mounted || !user) {
    return null;
  }

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div className="flex h-screen bg-[#0a0e27] text-white">
      {/* Sidebar */}
      <aside
        className={`${
          sidebarOpen ? "w-64" : "w-20"
        } bg-[#0f1419] border-r border-[#1e2329] transition-all duration-300 flex flex-col`}
      >
        {/* Logo */}
        <div className="h-20 flex items-center justify-center border-b border-[#1e2329] px-4">
          {sidebarOpen ? (
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 bg-gradient-to-r from-purple-500 to-pink-500 rounded flex items-center justify-center">
                <span className="text-white font-bold text-sm">ZA</span>
              </div>
              <span className="font-bold text-lg">ZAcademy</span>
            </div>
          ) : (
            <div className="w-8 h-8 bg-gradient-to-r from-purple-500 to-pink-500 rounded flex items-center justify-center">
              <span className="text-white font-bold text-sm">ZA</span>
            </div>
          )}
        </div>

        {/* Navigation */}
        <nav className="flex-1 px-2 py-4 space-y-2 overflow-y-auto">
          {navItems.map((item) => {
            const isActive = location.pathname === item.path;
            return (
              <button
                key={item.path}
                onClick={() => navigate(item.path)}
                className={`w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
                  isActive
                    ? "bg-gradient-to-r from-purple-500 to-pink-500 text-white"
                    : "text-gray-400 hover:text-white hover:bg-[#1e2329]"
                }`}
              >
                {item.icon}
                {sidebarOpen && <span className="text-sm font-medium">{item.name}</span>}
              </button>
            );
          })}
        </nav>

        {/* User Section */}
        <div className="p-4 border-t border-[#1e2329]">
          {sidebarOpen ? (
            <div className="space-y-3">
              <div className="px-3 py-2 bg-[#1e2329] rounded-lg">
                <p className="text-xs text-gray-500">Plan</p>
                <p className="font-semibold text-sm">{user.plan}</p>
              </div>
              <button
                onClick={handleLogout}
                className="w-full flex items-center gap-2 px-3 py-2 text-red-400 hover:bg-red-500/10 rounded-lg transition-colors"
              >
                <FiLogOut size={16} />
                <span className="text-sm">Logout</span>
              </button>
            </div>
          ) : (
            <button
              onClick={handleLogout}
              className="w-full flex items-center justify-center p-2 text-red-400 hover:bg-red-500/10 rounded-lg transition-colors"
            >
              <FiLogOut size={16} />
            </button>
          )}
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Header */}
        <header className="h-20 bg-[#0f1419] border-b border-[#1e2329] flex items-center justify-between px-6">
          <button
            onClick={toggleSidebar}
            className="p-2 hover:bg-[#1e2329] rounded-lg transition-colors"
          >
            {sidebarOpen ? (
              <FiX size={24} />
            ) : (
              <FiMenu size={24} />
            )}
          </button>

          <div className="flex items-center gap-4">
            {/* Notifications */}
            <button className="p-2 hover:bg-[#1e2329] rounded-lg transition-colors relative">
              <FiBell size={20} />
              {notifications.length > 0 && (
                <span className="absolute top-0 right-0 w-2 h-2 bg-red-500 rounded-full" />
              )}
            </button>

            {/* User Info */}
            <div className="flex items-center gap-3">
              <div className="text-right">
                <p className="text-sm font-semibold">{user.username}</p>
                <p className="text-xs text-gray-500">{user.plan} Plan</p>
              </div>
              <div className="w-10 h-10 bg-gradient-to-r from-purple-500 to-pink-500 rounded-full flex items-center justify-center">
                <span className="text-sm font-bold">
                  {user.username.substring(0, 1).toUpperCase()}
                </span>
              </div>
            </div>
          </div>
        </header>

        {/* Content Area */}
        <main className="flex-1 overflow-auto">
          <div className="p-6">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
};
