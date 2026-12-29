'use client';

import React, { createContext, useContext, useState, useEffect } from 'react';
import { api, UserResponse, setSessionExpiredHandler } from './api';

interface AuthContextType {
  user: UserResponse | null;
  loading: boolean;
  sessionExpired: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, fullName: string) => Promise<void>;
  logout: () => void;
  handleSessionExpired: () => void;
  clearSessionExpiredMessage: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<UserResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [sessionExpired, setSessionExpired] = useState(false);

  const handleSessionExpired = () => {
    api.logout();
    setUser(null);
    setSessionExpired(true);
  };

  useEffect(() => {
    // Register the global session expired handler
    setSessionExpiredHandler(handleSessionExpired);

    // Check if user is logged in on mount
    const token = localStorage.getItem('access_token');
    if (token) {
      api.getCurrentUser()
        .then(setUser)
        .catch(() => {
          // Token invalid, clear it
          localStorage.removeItem('access_token');
        })
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  const login = async (email: string, password: string) => {
    await api.login({ email, password });
    const user = await api.getCurrentUser();
    setUser(user);
    setSessionExpired(false); // Clear session expired flag on successful login
  };

  const register = async (email: string, password: string, fullName: string) => {
    await api.register({ email, password, full_name: fullName });
    // Auto-login after registration
    await login(email, password);
  };

  const logout = () => {
    api.logout();
    setUser(null);
    setSessionExpired(false);
  };

  const clearSessionExpiredMessage = () => {
    setSessionExpired(false);
  };

  return (
    <AuthContext.Provider value={{ 
      user, 
      loading, 
      sessionExpired,
      login, 
      register, 
      logout,
      handleSessionExpired,
      clearSessionExpiredMessage
    }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
