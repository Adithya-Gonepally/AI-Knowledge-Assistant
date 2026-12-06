import { useEffect, useState } from "react";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import { loginUser, registerUser, getCurrentUser } from "./services/api";

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("token"));
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(Boolean(token));
  const [authLoading, setAuthLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!token) {
      setLoading(false);
      return;
    }

    getCurrentUser()
      .then(setUser)
      .catch(() => {
        localStorage.removeItem("token");
        setToken(null);
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, [token]);

  const handleLogin = async (email, password) => {
    setAuthLoading(true);
    setError("");

    try {
      const result = await loginUser(email, password);

      localStorage.setItem("token", result.access_token);
      setToken(result.access_token);
    } catch (err) {
      setError(
        err.response?.data?.detail || "Login failed. Check your credentials.",
      );
    } finally {
      setAuthLoading(false);
    }
  };

  const handleRegister = async (username, email, password) => {
    setAuthLoading(true);
    setError("");

    try {
      await registerUser(username, email, password);
      await handleLogin(email, password);
    } catch (err) {
      setError(
        err.response?.data?.detail || "Registration failed. Please try again.",
      );
      setAuthLoading(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    setToken(null);
    setUser(null);
    setError("");
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-[#0D0F15] text-gray-400 flex items-center justify-center">
        Loading your workspace...
      </div>
    );
  }

  if (!token || !user) {
    return (
      <Login
        onLogin={handleLogin}
        onRegister={handleRegister}
        loading={authLoading}
        error={error}
      />
    );
  }

  return <Dashboard user={user} onLogout={handleLogout} />;
}
