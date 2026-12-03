import React, { createContext, useContext, useState, useEffect } from 'react';
import type { User } from '../types/scan';
import { api, UNAUTHORIZED_EVENT, type SessionUser } from '../services/api';
import { signInWithGooglePopup } from '../firebase';

interface AuthContextType {
  user: User | null;
  loading: boolean;
  loginWithEmail: (email: string, password: string) => Promise<void>;
  verifyEmailOTP: (email: string, otp: string) => Promise<void>;
  /** Real Google account via Firebase; `demo` uses the dev-only shared account when the server allows it. */
  loginWithGoogle: (mode?: 'firebase' | 'demo') => Promise<void>;
  loginWithFirebase: (idToken: string, provider: string, displayName?: string) => Promise<void>;
  logout: () => Promise<void>;
  showAuthModal: boolean;
  setShowAuthModal: (show: boolean) => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

// The backend is the authority on roles (it applies ADMIN_EMAILS); the UI only reflects what it reports.
const toUser = (data: SessionUser, provider: string): User => ({
  id: data.user_id,
  display_name: data.display_name,
  phone_or_email: data.phone_or_email,
  auth_provider: provider,
  user_role: data.user_role || 'analyst',
});

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [showAuthModal, setShowAuthModal] = useState<boolean>(false);

  // Restore the session from the HttpOnly cookie (the server renews it while the user is active)
  useEffect(() => {
    api.getMe()
      .then((userData) => setUser({ ...userData, user_role: userData.user_role || 'analyst' }))
      .catch(() => setUser(null))
      .finally(() => setLoading(false));
  }, []);

  // Session expired mid-use: sign out and offer sign-in instead of showing empty data
  useEffect(() => {
    const onUnauthorized = () => {
      setUser(null);
      setShowAuthModal(true);
    };
    window.addEventListener(UNAUTHORIZED_EVENT, onUnauthorized);
    return () => window.removeEventListener(UNAUTHORIZED_EVENT, onUnauthorized);
  }, []);

  const signedIn = (data: SessionUser, provider: string) => {
    setUser(toUser(data, provider));
    setShowAuthModal(false);
  };

  const loginWithEmail = async (email: string, password: string) => signedIn(await api.loginEmail(email, password), 'email');

  const verifyEmailOTP = async (email: string, otp: string) => signedIn(await api.verifyEmailOTP(email, otp), 'email');

  const loginWithFirebase = async (idToken: string, provider: string, displayName?: string) =>
    signedIn(await api.firebaseAuth(idToken, provider, displayName), provider);

  const loginWithGoogle = async (mode: 'firebase' | 'demo' = 'firebase') => {
    if (mode === 'demo') return signedIn(await api.googleDemo(), 'google');
    const { idToken, displayName } = await signInWithGooglePopup();
    await loginWithFirebase(idToken, 'google', displayName);
  };

  const logout = async () => {
    // Server revokes the token and clears the cookie; the UI signs out even if that request fails
    await api.logout().catch(() => undefined);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{
      user, loading,
      loginWithEmail, verifyEmailOTP,
      loginWithGoogle, loginWithFirebase,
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
