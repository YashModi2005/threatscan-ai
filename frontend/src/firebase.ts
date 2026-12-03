// ─────────────────────────────────────────────────────────────
// Firebase (Google popup + phone SMS sign-in)
// Configure with VITE_FIREBASE_* in frontend/.env, and FIREBASE_PROJECT_ID in backend/.env so the
// server can verify the ID tokens. In the Firebase console enable the Google and Phone providers and
// add your site's domain to Authorized Domains.
//
// The SDK is loaded on demand (dynamic import) the first time a Firebase sign-in method is used,
// so it is not part of the initial bundle.
// ─────────────────────────────────────────────────────────────
import type { Auth, ConfirmationResult, RecaptchaVerifier } from 'firebase/auth';

const firebaseConfig = {
  apiKey:            import.meta.env.VITE_FIREBASE_API_KEY            || '',
  authDomain:        import.meta.env.VITE_FIREBASE_AUTH_DOMAIN        || '',
  projectId:         import.meta.env.VITE_FIREBASE_PROJECT_ID         || '',
  storageBucket:     import.meta.env.VITE_FIREBASE_STORAGE_BUCKET     || '',
  messagingSenderId: import.meta.env.VITE_FIREBASE_MESSAGING_SENDER_ID || '',
  appId:             import.meta.env.VITE_FIREBASE_APP_ID             || '',
};

/** Reads env only; does not load the SDK. */
export const isFirebaseConfigured = (): boolean =>
  !!(firebaseConfig.apiKey && firebaseConfig.authDomain && firebaseConfig.projectId);

let loading: Promise<{ auth: Auth; sdk: typeof import('firebase/auth') }> | null = null;

/** Loads and initialises Firebase Auth once. Rejects with a readable error if it can't. */
export const loadFirebaseAuth = () => {
  if (!isFirebaseConfigured()) return Promise.reject(new Error('Firebase sign-in is not configured for this site.'));
  loading ??= Promise.all([import('firebase/app'), import('firebase/auth')])
    .then(([app, sdk]) => ({ auth: sdk.getAuth(app.initializeApp(firebaseConfig)), sdk }))
    .catch((err) => {
      loading = null; // allow a retry, e.g. after a network blip
      throw new Error(`Couldn't load the sign-in service. Check your connection and try again. (${err?.message ?? err})`);
    });
  return loading;
};

/** Google account popup → Firebase ID token (verified by the backend at /auth/firebase). */
export const signInWithGooglePopup = async () => {
  const { auth, sdk } = await loadFirebaseAuth();
  const provider = new sdk.GoogleAuthProvider();
  provider.addScope('email');
  provider.addScope('profile');
  const cred = await sdk.signInWithPopup(auth, provider);
  return { idToken: await cred.user.getIdToken(), displayName: cred.user.displayName ?? undefined };
};

export const sendPhoneCode = async (phone: string, containerId: string, verifier: { current: RecaptchaVerifier | null }) => {
  const { auth, sdk } = await loadFirebaseAuth();
  verifier.current ??= new sdk.RecaptchaVerifier(auth, containerId, { size: 'invisible' });
  return sdk.signInWithPhoneNumber(auth, phone, verifier.current);
};

export type { ConfirmationResult, RecaptchaVerifier };
