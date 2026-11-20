import React, { createContext, useContext, useState, useEffect } from 'react';
import { api } from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = api.getToken();
    const storedUser = api.getUser();
    if (token && storedUser) {
      setUser(storedUser);
      // Verify token
      api.getMe()
        .then((freshUser) => {
          setUser(freshUser);
          api.setUser(freshUser);
        })
        .catch(() => {
          api.clearToken();
          setUser(null);
        })
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  const login = async (username, password) => {
    const res = await api.login(username, password);
    api.setToken(res.access_token);
    api.setUser(res.user);
    setUser(res.user);
    return res.user;
  };

  const logout = () => {
    api.clearToken();
    localStorage.removeItem('user');
    setUser(null);
  };

  const role = (user?.role?.value || user?.role || 'viewer').toString().toLowerCase();
  const isAdmin = role === 'admin';
  const isPlanner = role === 'admin' || role === 'planner';

  return (
    <AuthContext.Provider value={{ user, role, isAdmin, isPlanner, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
