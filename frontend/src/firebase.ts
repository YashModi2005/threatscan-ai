// ─────────────────────────────────────────────────────────────
// Firebase Configuration
// STEP 1: Go to https://console.firebase.google.com
// STEP 2: Create project → Add Web App → Copy config below
// STEP 3: Enable Authentication → Sign-in methods → enable:
//         • Phone (for SMS OTP)
//         • Google (for Google Sign-In)
// STEP 4: Add localhost to Authorized Domains in Firebase console
// ─────────────────────────────────────────────────────────────

import { initializeApp } from 'firebase/app';
import { getAuth, RecaptchaVerifier, signInWithPhoneNumber, GoogleAuthProvider, signInWithPopup } from 'firebase/auth';

// 👇 Replace with YOUR Firebase config from console.firebase.google.com
const firebaseConfig = {
  apiKey:            import.meta.env.VITE_FIREBASE_API_KEY            || "",
  authDomain:        import.meta.env.VITE_FIREBASE_AUTH_DOMAIN        || "",
  projectId:         import.meta.env.VITE_FIREBASE_PROJECT_ID         || "",
  storageBucket:     import.meta.env.VITE_FIREBASE_STORAGE_BUCKET     || "",
  messagingSenderId: import.meta.env.VITE_FIREBASE_MESSAGING_SENDER_ID || "",
  appId:             import.meta.env.VITE_FIREBASE_APP_ID             || "",
};

// Check if Firebase is configured
export const isFirebaseConfigured = (): boolean => {
  return !!(firebaseConfig.apiKey && firebaseConfig.authDomain && firebaseConfig.projectId);
};

// Initialize Firebase (only if configured)
let app: any = null;
let auth: any = null;
let googleProvider: any = null;

if (isFirebaseConfigured()) {
  app = initializeApp(firebaseConfig);
  auth = getAuth(app);
  googleProvider = new GoogleAuthProvider();
  googleProvider.addScope('email');
  googleProvider.addScope('profile');
}

export { auth, RecaptchaVerifier, signInWithPhoneNumber, googleProvider, signInWithPopup };
export type { ConfirmationResult } from 'firebase/auth';
