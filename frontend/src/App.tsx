/**
 * Main App Component
 */

import React, { useEffect } from "react";
import { BrowserRouter as Router, Routes, Route, Navigate } from "react-router-dom";
import { useAuthStore } from "./store";
import { MainLayout } from "./components/MainLayout";
import { Dashboard } from "./pages/Dashboard";

import "./styles/globals.css";

export const App: React.FC = () => {
  const { user, fetchMe, token } = useAuthStore();

  useEffect(() => {
    if (token && !user) {
      fetchMe();
    }
  }, [token, user, fetchMe]);

  return (
    <Router>
      <Routes>
        {/* Protected Routes */}
        {user ? (
          <Route element={<MainLayout />}>
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
          </Route>
        ) : (
          <Route path="*" element={<Navigate to="/" replace />} />
        )}
      </Routes>
    </Router>
  );
};

export default App;
