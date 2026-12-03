import React, { useEffect, useRef, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { ArrowLeft, ArrowRight, KeyRound, Lock, Mail, MailCheck, Smartphone, User } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { api } from '../services/api';
import { isFirebaseConfigured, loadFirebaseAuth, sendPhoneCode, type ConfirmationResult, type RecaptchaVerifier } from '../firebase';
import type { AuthProviders } from '../types/scan';
import { errorMessage } from '../lib/ui';
import { Modal } from './ui/Modal';
import { Button } from './ui/Button';
import { InputField } from './ui/InputField';
import { OtpInput } from './ui/OtpInput';
import { SegmentedTabs } from './ui/SegmentedTabs';
import { AlertSlot } from './ui/States';
import { LogoMark } from './ui/Logo';

export type AuthTab = 'signin' | 'register';
type SigninMethod = 'password' | 'email-otp' | 'phone';
type Step = 'form' | 'otp';

interface AuthModalProps {
  open: boolean;
  onClose: () => void;
  /** Tab shown each time the dialog opens. */
  initialTab?: AuthTab;
}

const isEmail = (v: string) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v);
const isPhone = (v: string) => /^\+\d{8,15}$/.test(v);

const GoogleIcon = () => (
  <svg className="size-4" viewBox="0 0 24 24" aria-hidden>
    <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" />
    <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" />
    <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.06H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.94l2.85-2.22.81-.63z" />
    <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.06l3.66 2.84c.87-2.6 3.3-4.52 6.16-4.52z" />
  </svg>
);

export const AuthModal: React.FC<AuthModalProps> = ({ open, onClose, initialTab = 'signin' }) => {
  const { loginWithGoogle, loginWithEmail, verifyEmailOTP, loginWithFirebase } = useAuth();

  const [tab, setTab] = useState<AuthTab>(initialTab);
  const [method, setMethod] = useState<SigninMethod>('password');
  const [step, setStep] = useState<Step>('form');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const [regName, setRegName] = useState('');
  const [regEmail, setRegEmail] = useState('');
  const [regPassword, setRegPassword] = useState('');
  const [regConfirm, setRegConfirm] = useState('');
  const [signinEmail, setSigninEmail] = useState('');
  const [signinPassword, setSigninPassword] = useState('');
  const [phone, setPhone] = useState('');

  const [activeEmail, setActiveEmail] = useState('');
  const [otp, setOtp] = useState('');
  const [cooldown, setCooldown] = useState(0);
  const phoneConfirmation = useRef<ConfirmationResult | null>(null);
  const recaptcha = useRef<RecaptchaVerifier | null>(null);

  const resetAlerts = () => { setError(null); setSuccess(null); };
  const isPhoneFlow = tab === 'signin' && method === 'phone';

  // Which sign-in methods the server can actually verify (Firebase needs config on both sides)
  const [providers, setProviders] = useState<AuthProviders | null>(null);
  useEffect(() => {
    if (open && !providers) api.getAuthProviders().then(setProviders).catch(() => undefined);
  }, [open, providers]);
  const firebaseReady = isFirebaseConfigured() && !!providers?.firebase;

  // Start fetching the Firebase SDK as soon as the Phone tab is chosen, so "Text me a code" is instant
  useEffect(() => {
    if (open && isPhoneFlow && firebaseReady) loadFirebaseAuth().catch(() => undefined);
  }, [open, isPhoneFlow, firebaseReady]);

  // Fresh form each time the dialog opens; reset during render so the first frame already shows the right tab
  const [wasOpen, setWasOpen] = useState(open);
  if (open !== wasOpen) {
    setWasOpen(open);
    if (open) { setTab(initialTab); setStep('form'); setOtp(''); resetAlerts(); }
  }

  useEffect(() => {
    if (cooldown <= 0) return;
    const t = setTimeout(() => setCooldown((c) => c - 1), 1000);
    return () => clearTimeout(t);
  }, [cooldown]);

  useEffect(() => () => { recaptcha.current?.clear(); }, []);

  const run = async (fn: () => Promise<void>, fallback: string) => {
    resetAlerts();
    setLoading(true);
    try { await fn(); } catch (err) { setError(errorMessage(err, fallback)); } finally { setLoading(false); }
  };

  const goToOtp = (target: string, message: string) => {
    setActiveEmail(target);
    setSuccess(message);
    setOtp('');
    setStep('otp');
    setCooldown(30);
  };

  const handlePasswordLogin = (e: React.FormEvent) => {
    e.preventDefault();
    const email = signinEmail.trim().toLowerCase();
    if (!isEmail(email)) return setError('Enter a valid email address.');
    if (!signinPassword) return setError('Enter your password.');
    run(async () => { await loginWithEmail(email, signinPassword); onClose(); }, 'Login failed. Invalid email or password.');
  };

  const handleEmailOtpRequest = (e: React.FormEvent) => {
    e.preventDefault();
    const email = signinEmail.trim().toLowerCase();
    if (!isEmail(email)) return setError('Enter a valid email address.');
    run(async () => { await api.sendEmailOTP(email); goToOtp(email, `We sent a 6-digit code to ${email}.`); }, 'Failed to send the code to your email.');
  };

  const handleRegister = (e: React.FormEvent) => {
    e.preventDefault();
    const email = regEmail.trim().toLowerCase();
    const name = regName.trim();
    if (!name) return setError('Enter your full name.');
    if (!isEmail(email)) return setError('Enter a valid email address.');
    if (regPassword.length < 8) return setError('Password must be at least 8 characters.');
    if (new TextEncoder().encode(regPassword).length > 72) return setError('Password is too long (maximum 72 bytes).');
    if (regPassword !== regConfirm) return setError('Passwords do not match.');
    run(async () => { await api.sendEmailOTP(email, name, regPassword); goToOtp(email, `Verification code sent to ${email}.`); }, 'Failed to send verification email. Please try again.');
  };

  const handlePhoneRequest = (e: React.FormEvent) => {
    e.preventDefault();
    const number = phone.replace(/[\s-]/g, '');
    if (!isPhone(number)) return setError('Use international format, e.g. +919876543210.');
    run(async () => {
      phoneConfirmation.current = await sendPhoneCode(number, 'phone-recaptcha', recaptcha);
      goToOtp(number, `We sent a 6-digit code by SMS to ${number}.`);
    }, 'Could not send the SMS code.');
  };

  const verify = (code: string) => {
    if (code.length !== 6 || loading) return;
    run(async () => {
      if (isPhoneFlow) {
        if (!phoneConfirmation.current) throw new Error('Request a new code first.');
        const cred = await phoneConfirmation.current.confirm(code);
        const idToken = await cred.user.getIdToken();
        await loginWithFirebase(idToken, 'phone', cred.user.displayName || activeEmail);
      } else {
        await verifyEmailOTP(activeEmail, code);
      }
      setSuccess('Verified — signing you in.');
      setTimeout(onClose, 400);
    }, 'Invalid or expired verification code.');
  };

  const resend = () => {
    if (cooldown > 0 || loading) return;
    if (isPhoneFlow) { setStep('form'); resetAlerts(); return; } // Firebase needs a fresh reCAPTCHA round-trip
    run(async () => {
      await api.sendEmailOTP(activeEmail, tab === 'register' ? regName.trim() : undefined, tab === 'register' ? regPassword : undefined);
      setOtp('');
      setCooldown(30);
      setSuccess(`New code sent to ${activeEmail}.`);
    }, 'Failed to resend the code.');
  };

  const handleGoogle = (mode: 'firebase' | 'demo') =>
    run(async () => { await loginWithGoogle(mode); onClose(); }, 'Google sign-in failed.');

  const switchTab = (t: AuthTab) => { setTab(t); setStep('form'); resetAlerts(); };
  const panelKey = step === 'otp' ? 'otp' : `${tab}-${method}`;

  return (
    <Modal open={open} onClose={onClose} labelledBy="auth-title" className="sm:max-w-[440px]">
      <div className="relative overflow-hidden">
        <div aria-hidden className="pointer-events-none absolute -top-32 left-1/2 size-80 -translate-x-1/2 bg-[radial-gradient(closest-side,rgb(14_165_233/0.22),transparent)]" />

        <div className="relative space-y-6 p-6 sm:p-8">
          <div className="space-y-4 text-center">
            <LogoMark className="mx-auto size-11" />
            <div>
              <h2 id="auth-title" className="text-xl font-semibold">
                {step === 'otp' ? 'Check your inbox' : tab === 'signin' ? 'Welcome back' : 'Create your account'}
              </h2>
              <p className="mt-1 text-sm text-slate-400">
                {step === 'otp'
                  ? <>Enter the code sent to <span className="font-medium text-sky-300">{activeEmail}</span></>
                  : tab === 'signin' ? 'Sign in to continue to ThreatScan AI' : 'Start analyzing suspicious messages in minutes'}
              </p>
            </div>
          </div>

          {step === 'form' && (
            <SegmentedTabs
              className="flex w-full [&>button]:flex-1 [&>button]:justify-center"
              value={tab}
              onChange={switchTab}
              ariaLabel="Authentication mode"
              options={[{ value: 'signin', label: 'Sign in', icon: Lock }, { value: 'register', label: 'Create account', icon: User }]}
            />
          )}

          <div className="space-y-3">
            <AlertSlot tone="error" message={error} onDismiss={() => setError(null)} />
            <AlertSlot tone="success" message={success} />
          </div>

          <AnimatePresence mode="wait" initial={false}>
            <motion.div
              key={panelKey}
              initial={{ opacity: 0, x: 16 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -16 }}
              transition={{ duration: 0.2 }}
              className="space-y-4"
            >
              {step === 'otp' ? (
                <>
                  <OtpInput value={otp} onChange={setOtp} onComplete={verify} disabled={loading} autoFocus />
                  <Button className="w-full" loading={loading} disabled={otp.length !== 6} onClick={() => verify(otp)}>Verify & continue</Button>
                  <div className="flex items-center justify-between text-[13px]">
                    <button type="button" onClick={() => { setStep('form'); resetAlerts(); }} className="inline-flex items-center gap-1.5 text-slate-400 transition hover:text-white">
                      <ArrowLeft className="size-3.5" /> {isPhoneFlow ? 'Change number' : 'Change email'}
                    </button>
                    <button type="button" onClick={resend} disabled={cooldown > 0 || loading} className="font-medium text-sky-300 transition hover:text-sky-200 disabled:text-slate-500">
                      {cooldown > 0 ? `Resend in ${cooldown}s` : 'Resend code'}
                    </button>
                  </div>
                  <p className="text-center text-xs text-slate-500">Can't find it? Check your spam folder.</p>
                </>
              ) : tab === 'register' ? (
                <form onSubmit={handleRegister} className="space-y-3.5" noValidate>
                  <InputField label="Full name" icon={User} value={regName} onChange={(e) => setRegName(e.target.value)} placeholder="Your name" autoComplete="name" />
                  <InputField label="Email" icon={Mail} type="email" value={regEmail} onChange={(e) => setRegEmail(e.target.value)} placeholder="name@example.com" autoComplete="email" />
                  <div className="grid gap-3.5 sm:grid-cols-2">
                    <InputField label="Password" type="password" value={regPassword} onChange={(e) => setRegPassword(e.target.value)} placeholder="Min. 8 characters" autoComplete="new-password" />
                    <InputField
                      label="Confirm"
                      type="password"
                      value={regConfirm}
                      onChange={(e) => setRegConfirm(e.target.value)}
                      placeholder="Repeat password"
                      autoComplete="new-password"
                      error={regConfirm && regConfirm !== regPassword ? 'Passwords differ' : undefined}
                    />
                  </div>
                  <Button type="submit" className="w-full" loading={loading} iconRight={ArrowRight}>Send verification code</Button>
                  <p className="text-center text-xs text-slate-500">We'll email a 6-digit code to confirm your address.</p>
                </form>
              ) : (
                <>
                  <SegmentedTabs
                    size="sm"
                    className="flex w-full [&>button]:flex-1 [&>button]:justify-center"
                    value={method}
                    onChange={(m) => { setMethod(m); resetAlerts(); }}
                    ariaLabel="Sign-in method"
                    options={[
                      { value: 'password', label: 'Password', icon: KeyRound },
                      { value: 'email-otp', label: 'Email code', icon: MailCheck },
                      { value: 'phone', label: 'Phone', icon: Smartphone },
                    ]}
                  />
                  {method === 'password' && (
                    <form onSubmit={handlePasswordLogin} className="space-y-3.5" noValidate>
                      <InputField label="Email" icon={Mail} type="email" value={signinEmail} onChange={(e) => setSigninEmail(e.target.value)} placeholder="name@example.com" autoComplete="email" />
                      <InputField
                        label="Password"
                        icon={Lock}
                        type="password"
                        value={signinPassword}
                        onChange={(e) => setSigninPassword(e.target.value)}
                        placeholder="Your password"
                        autoComplete="current-password"
                        aside={<button type="button" onClick={() => { setMethod('email-otp'); resetAlerts(); }} className="text-xs text-sky-300 hover:text-sky-200">Use an email code instead</button>}
                      />
                      <Button type="submit" className="w-full" loading={loading} iconRight={ArrowRight}>Sign in</Button>
                    </form>
                  )}
                  {method === 'email-otp' && (
                    <form onSubmit={handleEmailOtpRequest} className="space-y-3.5" noValidate>
                      <InputField label="Registered email" icon={Mail} type="email" value={signinEmail} onChange={(e) => setSigninEmail(e.target.value)} placeholder="name@example.com" autoComplete="email" hint="We'll send a one-time 6-digit code." />
                      <Button type="submit" className="w-full" loading={loading} iconRight={ArrowRight}>Email me a code</Button>
                    </form>
                  )}
                  {method === 'phone' && (
                    <form onSubmit={handlePhoneRequest} className="space-y-3.5" noValidate>
                      <InputField
                        label="Mobile number"
                        icon={Smartphone}
                        type="tel"
                        value={phone}
                        onChange={(e) => setPhone(e.target.value)}
                        placeholder="+91 98765 43210"
                        autoComplete="tel"
                        disabled={!firebaseReady}
                        hint={firebaseReady ? 'Include your country code. Standard SMS rates may apply.' : "Phone sign-in isn't set up on this server yet. Use email instead."}
                      />
                      <div id="phone-recaptcha" />
                      <Button type="submit" className="w-full" loading={loading} disabled={!firebaseReady} iconRight={ArrowRight}>Text me a code</Button>
                    </form>
                  )}
                </>
              )}
            </motion.div>
          </AnimatePresence>

          {step === 'form' && (
            <div className="space-y-4">
              <div className="flex items-center gap-3 text-xs text-slate-500">
                <span className="h-px flex-1 bg-line" /> or continue with <span className="h-px flex-1 bg-line" />
              </div>
              {firebaseReady ? (
                <Button variant="secondary" className="w-full" onClick={() => handleGoogle('firebase')} disabled={loading}>
                  <GoogleIcon /> Google
                </Button>
              ) : providers?.demo_google ? (
                <>
                  <Button variant="secondary" className="w-full" onClick={() => handleGoogle('demo')} disabled={loading}>
                    <GoogleIcon /> Google (demo account)
                  </Button>
                  {/* Development only: the server enables this with ALLOW_DEMO_GOOGLE_AUTH and refuses it in production */}
                  <p className="text-center text-xs text-slate-500">Development demo: one shared account. Scans there are visible to anyone who uses it.</p>
                </>
              ) : (
                <>
                  <Button variant="secondary" className="w-full" disabled>
                    <GoogleIcon /> Google
                  </Button>
                  <p className="text-center text-xs text-slate-500">Google sign-in isn't set up on this server yet.</p>
                </>
              )}
            </div>
          )}
        </div>
      </div>
    </Modal>
  );
};
