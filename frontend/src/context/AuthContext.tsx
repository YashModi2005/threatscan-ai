import React, { createContext, useContext, useState, useEffect } from 'react';
import type { User } from '../types/scan';
import { api, setAuthToken, removeAuthToken } from '../services/api';

interface AuthContextType {
  user: User | null;
  loading: boolean;
  loginWithEmail: (email: string, password: string) => Promise<void>;
  registerWithEmail: (name: string, email: string, password: string) => Promise<void>;
  verifyEmailOTP: (email: string, otp: string) => Promise<void>;
  loginWithPhone: (phone: string, otp: string) => Promise<void>;
  loginWithGoogle: (token?: string, userId?: string, displayName?: string, phoneOrEmail?: string) => Promise<void>;
  logout: () => void;
  showAuthModal: boolean;
  setShowAuthModal: (show: boolean) => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

const resolveRole = (emailOrPhone?: string, role?: string): string => {
  if (role === 'admin') return 'admin';
  const e = (emailOrPhone || '').toLowerCase().trim();
  if (e === 'admin@threatscan.ai' || e === 'admin@example.com') {
    return 'admin';
  }
  return role || 'analyst';
};

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [showAuthModal, setShowAuthModal] = useState<boolean>(false);

  useEffect(() => {
    api.getMe()
      .then((userData) => {
        setUser({
          ...userData,
          user_role: resolveRole(userData.phone_or_email, userData.user_role),
        });
      })
      .catch(() => {
        removeAuthToken();
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, []);

  const loginWithEmail = async (email: string, password: string) => {
    const data = await api.loginEmail(email, password);
    setUser({
      id: data.user_id,
      display_name: data.display_name,
      phone_or_email: data.phone_or_email,
      auth_provider: 'email',
      user_role: resolveRole(data.phone_or_email, data.user_role),
    });
    setShowAuthModal(false);
  };

  const registerWithEmail = async (name: string, email: string, password: string) => {
    const data = await api.registerEmail(name, email, password);
    setUser({
      id: data.user_id,
      display_name: data.display_name,
      phone_or_email: data.phone_or_email,
      auth_provider: 'email',
      user_role: resolveRole(data.phone_or_email, data.user_role),
    });
    setShowAuthModal(false);
  };

  const verifyEmailOTP = async (email: string, otp: string) => {
    const data = await api.verifyEmailOTP(email, otp);
    setUser({
      id: data.user_id,
      display_name: data.display_name,
      phone_or_email: data.phone_or_email,
      auth_provider: 'email',
      user_role: resolveRole(data.phone_or_email, data.user_role),
    });
    setShowAuthModal(false);
  };

  const loginWithPhone = async (phone: string, otp: string) => {
    const data = await api.verifyOTP(phone, otp);
    setUser({
      id: data.user_id,
      display_name: data.display_name,
      phone_or_email: data.phone_or_email,
      auth_provider: 'phone',
      user_role: resolveRole(data.phone_or_email, data.user_role),
    });
    setShowAuthModal(false);
  };

  const loginWithGoogle = async (token?: string, userId?: string, displayName?: string, phoneOrEmail?: string) => {
    if (token && userId) {
      setAuthToken(token);
      setUser({
        id: userId,
        display_name: displayName || 'Google User',
        phone_or_email: phoneOrEmail || '',
        auth_provider: 'google',
        user_role: resolveRole(phoneOrEmail, 'analyst'),
      });
    } else {
      const data = await api.googleAuth();
      setUser({
        id: data.user_id,
        display_name: data.display_name,
        phone_or_email: data.phone_or_email,
        auth_provider: 'google',
        user_role: resolveRole(data.phone_or_email, data.user_role),
      });
    }
    setShowAuthModal(false);
  };

  const logout = () => {
    removeAuthToken();
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{
      user, loading,
      loginWithEmail, registerWithEmail, verifyEmailOTP,
      loginWithPhone, loginWithGoogle,
      logout, showAuthModal, setShowAuthModal
    }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth must be used within an AuthProvider');
  return context;
};
