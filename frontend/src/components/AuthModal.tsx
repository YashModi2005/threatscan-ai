import React, { useState, useRef, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { 
  ShieldCheck, 
  ArrowRight, 
  Lock, 
  X, 
  Mail, 
  User, 
  Eye, 
  EyeOff, 
  CheckCircle2, 
  AlertCircle, 
  ArrowLeft,
  KeyRound
} from 'lucide-react';
import { api } from '../services/api';

type AuthTab = 'signin' | 'register';
type SigninMode = 'password' | 'otp';
type RegisterStep = 'form' | 'otp';

interface AuthModalProps {
  onClose: () => void;
}

export const AuthModal: React.FC<AuthModalProps> = ({ onClose }) => {
  const { loginWithGoogle, loginWithEmail, verifyEmailOTP } = useAuth();

  const [tab, setTab] = useState<AuthTab>('signin');
  const [signinMode, setSigninMode] = useState<SigninMode>('password');
  const [registerStep, setRegisterStep] = useState<RegisterStep>('form');

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [showPassword, setShowPassword] = useState(false);

  // Registration Form Fields
  const [regName, setRegName] = useState('');
  const [regEmail, setRegEmail] = useState('');
  const [regPassword, setRegPassword] = useState('');
  const [regConfirm, setRegConfirm] = useState('');

  // Sign In Form Fields
  const [signinEmail, setSigninEmail] = useState('');
  const [signinPassword, setSigninPassword] = useState('');

  // 6-Digit Email OTP State
  const [activeEmail, setActiveEmail] = useState('');
  const [otpDigits, setOtpDigits] = useState<string[]>(['', '', '', '', '', '']);
  const [resendCooldown, setResendCooldown] = useState<number>(0);

  const inputRefs = [
    useRef<HTMLInputElement>(null),
    useRef<HTMLInputElement>(null),
    useRef<HTMLInputElement>(null),
    useRef<HTMLInputElement>(null),
    useRef<HTMLInputElement>(null),
    useRef<HTMLInputElement>(null),
  ];

  const resetAlerts = () => { setError(null); setSuccess(null); };

  useEffect(() => {
    if (resendCooldown <= 0) return;
    const timer = setInterval(() => {
      setResendCooldown((prev) => prev - 1);
    }, 1000);
    return () => clearInterval(timer);
  }, [resendCooldown]);

  useEffect(() => {
    if (registerStep === 'otp') {
      setTimeout(() => {
        inputRefs[0].current?.focus();
      }, 100);
    }
  }, [registerStep]);

  // Initiate Registration via OTP
  const handleRegisterSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    resetAlerts();

    const cleanEmail = regEmail.trim().toLowerCase();
    const cleanName = regName.trim();

    if (!cleanName || !cleanEmail || !regPassword) {
      return setError('Please fill in all required fields.');
    }
    if (!cleanEmail.includes('@')) {
      return setError('Please enter a valid email address.');
    }
    if (regPassword !== regConfirm) {
      return setError('Passwords do not match. Please check again.');
    }
    if (regPassword.length < 6) {
      return setError('Password must be at least 6 characters long.');
    }

    setLoading(true);
    try {
      await api.sendEmailOTP(cleanEmail, cleanName, regPassword);
      setActiveEmail(cleanEmail);
      setSuccess(`Verification OTP code sent to ${cleanEmail}`);
      setRegisterStep('otp');
      setResendCooldown(30);
    } catch (err: any) {
      setError(err.message || 'Failed to send verification email. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  // Initiate Sign In via Gmail OTP
  const handleSigninOtpSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    resetAlerts();

    const cleanEmail = signinEmail.trim().toLowerCase();
    if (!cleanEmail || !cleanEmail.includes('@')) {
      return setError('Please enter a valid email address.');
    }

    setLoading(true);
    try {
      await api.sendEmailOTP(cleanEmail);
      setActiveEmail(cleanEmail);
      setSuccess(`6-Digit OTP code sent to ${cleanEmail}`);
      setRegisterStep('otp');
      setResendCooldown(30);
    } catch (err: any) {
      setError(err.message || 'Failed to send OTP to your email.');
    } finally {
      setLoading(false);
    }
  };

  // Resend Email OTP
  const handleResendOtp = async () => {
    if (resendCooldown > 0 || loading) return;
    resetAlerts();
    setLoading(true);
    try {
      const targetEmail = activeEmail || regEmail.trim().toLowerCase() || signinEmail.trim().toLowerCase();
      await api.sendEmailOTP(targetEmail, regName.trim(), regPassword);
      setSuccess(`New verification OTP sent to ${targetEmail}`);
      setOtpDigits(['', '', '', '', '', '']);
      setResendCooldown(30);
      inputRefs[0].current?.focus();
    } catch (err: any) {
      setError(err.message || 'Failed to resend OTP.');
    } finally {
      setLoading(false);
    }
  };

  // Verify OTP & Complete Auth
  const triggerVerifyOtp = async (code: string) => {
    if (code.length !== 6 || loading) return;
    resetAlerts();
    setLoading(true);
    try {
      const targetEmail = activeEmail || regEmail.trim().toLowerCase() || signinEmail.trim().toLowerCase();
      await verifyEmailOTP(targetEmail, code);
      setSuccess('Account verified and logged in successfully!');
      setTimeout(() => {
        onClose();
      }, 400);
    } catch (err: any) {
      setError(err.message || 'Invalid or expired OTP verification code.');
    } finally {
      setLoading(false);
    }
  };

  // Handle individual digit input changes
  const handleDigitChange = (index: number, value: string) => {
    const rawDigits = value.replace(/\D/g, '');

    if (rawDigits.length >= 6) {
      const pasted = rawDigits.slice(0, 6).split('');
      setOtpDigits(pasted);
      inputRefs[5].current?.focus();
      triggerVerifyOtp(pasted.join(''));
      return;
    }

    const singleDigit = rawDigits.slice(-1);
    const newDigits = [...otpDigits];
    newDigits[index] = singleDigit;
    setOtpDigits(newDigits);

    if (singleDigit && index < 5) {
      inputRefs[index + 1].current?.focus();
    }

    const fullCode = newDigits.join('');
    if (fullCode.length === 6) {
      triggerVerifyOtp(fullCode);
    }
  };

  const handleKeyDown = (index: number, e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Backspace') {
      if (!otpDigits[index] && index > 0) {
        inputRefs[index - 1].current?.focus();
      }
    }
  };

  const handlePaste = (e: React.ClipboardEvent<HTMLInputElement>) => {
    e.preventDefault();
    const pastedData = e.clipboardData.getData('text').replace(/\D/g, '').slice(0, 6);
    if (pastedData) {
      const newDigits = ['', '', '', '', '', ''];
      for (let i = 0; i < pastedData.length; i++) {
        newDigits[i] = pastedData[i];
      }
      setOtpDigits(newDigits);

      const lastIndex = Math.min(pastedData.length, 5);
      inputRefs[lastIndex].current?.focus();

      if (pastedData.length === 6) {
        triggerVerifyOtp(pastedData);
      }
    }
  };

  // Password Login Submit
  const handlePasswordLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    resetAlerts();
    if (!signinEmail || !signinPassword) return setError('Please enter both email and password.');
    setLoading(true);
    try {
      await loginWithEmail(signinEmail.trim().toLowerCase(), signinPassword);
      onClose();
    } catch (err: any) {
      setError(err.message || 'Login failed. Invalid email or password.');
    } finally {
      setLoading(false);
    }
  };

  // Google Sign-In
  const handleGoogle = async () => {
    resetAlerts();
    setLoading(true);
    try {
      await loginWithGoogle();
      onClose();
    } catch (err: any) {
      setError(err.message || 'Google sign-in failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 backdrop-blur-sm p-4 animate-in fade-in duration-200">
      
      <div className="relative w-full max-w-md bg-white border border-slate-200 rounded-3xl shadow-2xl overflow-hidden animate-in zoom-in-95 duration-200">
        
        {/* Top Accent Gradient Bar */}
        <div className="h-1.5 w-full bg-gradient-to-r from-blue-600 via-indigo-600 to-cyan-500" />

        {/* Card Header */}
        <div className="px-7 pt-6 pb-4 flex items-center justify-between border-b border-slate-100">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 rounded-2xl bg-blue-50 text-blue-600 flex items-center justify-center border border-blue-200">
              <ShieldCheck className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-slate-900 font-heading">
                ThreatScan<span className="text-blue-600">AI</span>
              </h2>
              <p className="text-xs text-slate-500 font-medium">Enterprise Authentication Portal</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-slate-700 hover:bg-slate-100 p-2 rounded-xl transition-all"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Main Tab Switcher */}
        <div className="px-7 pt-5">
          <div className="bg-slate-100 p-1 rounded-2xl border border-slate-200 flex gap-1">
            <button
              onClick={() => { setTab('signin'); setRegisterStep('form'); resetAlerts(); }}
              className={`flex-1 py-2 text-xs font-bold rounded-xl transition-all flex items-center justify-center space-x-2 ${
                tab === 'signin'
                  ? 'bg-white text-blue-600 shadow-sm'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              <Lock className="w-3.5 h-3.5" />
              <span>Sign In</span>
            </button>

            <button
              onClick={() => { setTab('register'); setRegisterStep('form'); resetAlerts(); }}
              className={`flex-1 py-2 text-xs font-bold rounded-xl transition-all flex items-center justify-center space-x-2 ${
                tab === 'register'
                  ? 'bg-white text-blue-600 shadow-sm'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              <User className="w-3.5 h-3.5" />
              <span>Create Account</span>
            </button>
          </div>
        </div>

        {/* Body Content */}
        <div className="p-7 space-y-4">
          
          {/* Alerts */}
          {error && (
            <div className="flex items-start space-x-2.5 p-3.5 bg-rose-50 border border-rose-200 rounded-2xl text-xs text-rose-700 font-medium">
              <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
              <span>{error}</span>
            </div>
          )}
          {success && (
            <div className="flex items-start space-x-2.5 p-3.5 bg-emerald-50 border border-emerald-200 rounded-2xl text-xs text-emerald-700 font-medium">
              <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
              <span>{success}</span>
            </div>
          )}

          {/* ════════════════════════════════════════════════════════════════
              TAB 1: SIGN IN (Supports Password & Gmail OTP Login)
             ════════════════════════════════════════════════════════════════ */}
          {tab === 'signin' && registerStep === 'form' && (
            <div className="space-y-4">
              
              {/* Sign In Mode Sub-Selector */}
              <div className="flex items-center justify-between border-b border-slate-100 pb-2.5">
                <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider font-heading">
                  Sign In Method
                </span>
                <div className="flex items-center space-x-1 bg-slate-100 p-0.5 rounded-lg text-xs">
                  <button
                    type="button"
                    onClick={() => { setSigninMode('password'); resetAlerts(); }}
                    className={`px-2.5 py-1 rounded-md text-[11px] font-semibold transition-all flex items-center space-x-1 ${
                      signinMode === 'password' ? 'bg-white text-blue-600 shadow-sm font-bold' : 'text-slate-600 hover:text-slate-900'
                    }`}
                  >
                    <KeyRound className="w-3 h-3" />
                    <span>Password</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => { setSigninMode('otp'); resetAlerts(); }}
                    className={`px-2.5 py-1 rounded-md text-[11px] font-semibold transition-all flex items-center space-x-1 ${
                      signinMode === 'otp' ? 'bg-white text-blue-600 shadow-sm font-bold' : 'text-slate-600 hover:text-slate-900'
                    }`}
                  >
                    <Mail className="w-3 h-3" />
                    <span>Gmail OTP</span>
                  </button>
                </div>
              </div>

              {/* Mode A: Password Login */}
              {signinMode === 'password' ? (
                <form onSubmit={handlePasswordLogin} className="space-y-3.5">
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1">Email Address</label>
                    <div className="relative">
                      <Mail className="absolute left-3.5 top-3 w-4 h-4 text-slate-400" />
                      <input
                        type="email"
                        value={signinEmail}
                        onChange={(e) => setSigninEmail(e.target.value)}
                        placeholder="name@example.com"
                        required
                        className="w-full pl-10 pr-4 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-900 placeholder-slate-400 focus:bg-white focus:border-blue-600 focus:outline-none"
                      />
                    </div>
                  </div>

                  <div>
                    <div className="flex items-center justify-between mb-1">
                      <label className="block text-xs font-semibold text-slate-700">Password</label>
                      <button
                        type="button"
                        onClick={() => { setSigninMode('otp'); resetAlerts(); }}
                        className="text-[11px] text-blue-600 hover:underline font-semibold"
                      >
                        Sign in via Gmail OTP →
                      </button>
                    </div>
                    <div className="relative">
                      <Lock className="absolute left-3.5 top-3 w-4 h-4 text-slate-400" />
                      <input
                        type={showPassword ? 'text' : 'password'}
                        value={signinPassword}
                        onChange={(e) => setSigninPassword(e.target.value)}
                        placeholder="••••••••"
                        required
                        className="w-full pl-10 pr-10 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-900 focus:bg-white focus:border-blue-600 focus:outline-none font-mono"
                      />
                      <button
                        type="button"
                        onClick={() => setShowPassword(!showPassword)}
                        className="absolute right-3 top-3 text-slate-400 hover:text-slate-600"
                      >
                        {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                      </button>
                    </div>
                  </div>

                  <button
                    type="submit"
                    disabled={loading}
                    className="w-full py-3 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl text-xs shadow-md shadow-blue-600/20 transition-all flex items-center justify-center space-x-2 disabled:opacity-50 active:scale-95"
                  >
                    <span>Sign In with Password</span>
                    <ArrowRight className="w-4 h-4" />
                  </button>
                </form>
              ) : (
                /* Mode B: Gmail OTP Login */
                <form onSubmit={handleSigninOtpSubmit} className="space-y-3.5">
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1">Enter Registered Email / Gmail</label>
                    <div className="relative">
                      <Mail className="absolute left-3.5 top-3 w-4 h-4 text-slate-400" />
                      <input
                        type="email"
                        value={signinEmail}
                        onChange={(e) => setSigninEmail(e.target.value)}
                        placeholder="name@gmail.com"
                        required
                        className="w-full pl-10 pr-4 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-900 placeholder-slate-400 focus:bg-white focus:border-blue-600 focus:outline-none"
                      />
                    </div>
                    <p className="text-[11px] text-slate-500 mt-1">
                      We will send a secure 6-digit one-time passcode to this email.
                    </p>
                  </div>

                  <button
                    type="submit"
                    disabled={loading}
                    className="w-full py-3 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl text-xs shadow-md shadow-blue-600/20 transition-all flex items-center justify-center space-x-2 disabled:opacity-50 active:scale-95"
                  >
                    <span>Send 6-Digit OTP to Gmail</span>
                    <ArrowRight className="w-4 h-4" />
                  </button>

                  <div className="text-center pt-1">
                    <button
                      type="button"
                      onClick={() => { setSigninMode('password'); resetAlerts(); }}
                      className="text-xs text-slate-500 hover:text-slate-800 font-semibold"
                    >
                      ← Back to Password Sign In
                    </button>
                  </div>
                </form>
              )}

            </div>
          )}

          {/* ════════════════════════════════════════════════════════════════
              TAB 2: REGISTER (Account Creation with Gmail OTP)
             ════════════════════════════════════════════════════════════════ */}
          {tab === 'register' && registerStep === 'form' && (
            <form onSubmit={handleRegisterSubmit} className="space-y-3.5">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Full Name</label>
                <div className="relative">
                  <User className="absolute left-3.5 top-3 w-4 h-4 text-slate-400" />
                  <input
                    type="text"
                    value={regName}
                    onChange={(e) => setRegName(e.target.value)}
                    placeholder="Yash Patel"
                    required
                    className="w-full pl-10 pr-4 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-900 placeholder-slate-400 focus:bg-white focus:border-blue-600 focus:outline-none"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Email / Gmail Address</label>
                <div className="relative">
                  <Mail className="absolute left-3.5 top-3 w-4 h-4 text-slate-400" />
                  <input
                    type="email"
                    value={regEmail}
                    onChange={(e) => setRegEmail(e.target.value)}
                    placeholder="name@gmail.com"
                    required
                    className="w-full pl-10 pr-4 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-900 placeholder-slate-400 focus:bg-white focus:border-blue-600 focus:outline-none"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-2.5">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Password</label>
                  <input
                    type={showPassword ? 'text' : 'password'}
                    value={regPassword}
                    onChange={(e) => setRegPassword(e.target.value)}
                    placeholder="••••••••"
                    required
                    className="w-full px-3.5 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-900 focus:bg-white focus:border-blue-600 focus:outline-none font-mono"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Confirm</label>
                  <input
                    type={showPassword ? 'text' : 'password'}
                    value={regConfirm}
                    onChange={(e) => setRegConfirm(e.target.value)}
                    placeholder="••••••••"
                    required
                    className="w-full px-3.5 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-900 focus:bg-white focus:border-blue-600 focus:outline-none font-mono"
                  />
                </div>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full py-3 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl text-xs shadow-md shadow-blue-600/20 transition-all flex items-center justify-center space-x-2 disabled:opacity-50 active:scale-95"
              >
                <span>Verify &amp; Create Account via OTP</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </form>
          )}

          {/* ════════════════════════════════════════════════════════════════
              6-DIGIT OTP VERIFICATION SCREEN (For both Register and Sign In)
             ════════════════════════════════════════════════════════════════ */}
          {registerStep === 'otp' && (
            <div className="space-y-4">
              <div className="text-center space-y-1">
                <h3 className="text-sm font-bold text-slate-900 font-heading">Enter 6-Digit Verification Code</h3>
                <p className="text-xs text-slate-600">
                  Verification code sent to <span className="font-semibold text-blue-600">{activeEmail}</span>
                </p>
                <p className="text-[11px] text-slate-400">
                  Please check your email inbox (or spam folder) for the 6-digit code.
                </p>
              </div>

              <div className="flex justify-center gap-2" onPaste={handlePaste}>
                {otpDigits.map((d, i) => (
                  <input
                    key={i}
                    ref={inputRefs[i]}
                    type="text"
                    inputMode="numeric"
                    maxLength={1}
                    value={d}
                    onChange={(e) => handleDigitChange(i, e.target.value)}
                    onKeyDown={(e) => handleKeyDown(i, e)}
                    className="w-12 h-14 text-center text-xl font-bold font-mono bg-slate-50 border-2 border-slate-200 rounded-xl text-slate-900 focus:bg-white focus:border-blue-600 focus:outline-none transition-all shadow-sm"
                  />
                ))}
              </div>

              <div className="flex items-center justify-between text-xs font-mono pt-2">
                <button
                  type="button"
                  onClick={() => setRegisterStep('form')}
                  className="text-slate-500 hover:text-slate-800 flex items-center space-x-1"
                >
                  <ArrowLeft className="w-3.5 h-3.5" />
                  <span>Change Email</span>
                </button>

                <button
                  type="button"
                  onClick={handleResendOtp}
                  disabled={resendCooldown > 0 || loading}
                  className="text-blue-600 hover:underline font-bold disabled:opacity-50"
                >
                  {resendCooldown > 0 ? `Resend (${resendCooldown}s)` : 'Resend Code'}
                </button>
              </div>
            </div>
          )}

          {/* Alternative Social Sign In */}
          {registerStep === 'form' && (
            <div className="pt-2 space-y-3">
              <div className="flex items-center space-x-3 text-[11px] text-slate-400">
                <div className="h-px bg-slate-200 flex-1" />
                <span>OR SIGN IN WITH</span>
                <div className="h-px bg-slate-200 flex-1" />
              </div>

              <button
                type="button"
                onClick={handleGoogle}
                disabled={loading}
                className="w-full py-2.5 bg-slate-50 hover:bg-slate-100 border border-slate-200 rounded-xl text-xs font-semibold text-slate-700 flex items-center justify-center space-x-2 transition-colors disabled:opacity-50"
              >
                <svg className="w-4 h-4" viewBox="0 0 24 24">
                  <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
                  <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
                  <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.06H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.94l2.85-2.22.81-.63z"/>
                  <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.06l3.66 2.84c.87-2.6 3.3-4.52 6.16-4.52z"/>
                </svg>
                <span>Continue with Google</span>
              </button>
            </div>
          )}

        </div>
      </div>
    </div>
  );
};
