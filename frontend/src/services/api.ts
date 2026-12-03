import type {
  ScanResponse,
  ScanSummaryItem,
  ScanPage,
  ScanStats,
  AuthProviders,
  TrendPoint,
  BenchmarkMetrics,
  User,
  AdminOverviewStats,
  AdminUsersResponse,
  AdminUserItem,
  AdminUserScansResponse,
  AdminScansResponse,
} from '../types/scan';

const API_BASE_URL = '/api/v1';

/** Fired when an authenticated request comes back 401 (expired or revoked session). */
export const UNAUTHORIZED_EVENT = 'threatscan:unauthorized';

/**
 * The session lives in an HttpOnly cookie set by the backend, so page scripts never see the token.
 * This header marks requests as coming from the web app: the backend requires it on cookie-authenticated
 * state changes (CSRF protection) and, seeing it, leaves the raw token out of sign-in responses.
 */
const WEB_HEADERS = { 'X-Requested-With': 'ThreatScan' };

// Tokens used to be kept in localStorage/sessionStorage, readable by any script on the page. Clear leftovers.
try {
  localStorage.removeItem('threatscan_token');
  sessionStorage.removeItem('threatscan_token');
} catch { /* storage unavailable (privacy mode) */ }

/** Error carrying the HTTP status, so callers can branch on it instead of matching message text. */
export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

/**
 * Throws an ApiError with the backend's message. Handles FastAPI's string `detail`, its validation
 * list (`[{msg}]`), and non-JSON bodies such as proxy errors. `notify` is false for sign-in calls,
 * where a 401 means wrong credentials rather than an expired session.
 */
const fail = async (res: Response, fallback: string, notify = true): Promise<never> => {
  let message = fallback;
  try {
    const body = await res.json();
    const detail = body?.detail;
    if (typeof detail === 'string') message = detail;
    else if (Array.isArray(detail)) message = detail.map((d: { msg?: string }) => d?.msg).filter(Boolean).join('; ') || fallback;
    else if (typeof body?.message === 'string') message = body.message;
  } catch {
    message = `${fallback} (server returned ${res.status})`;
  }
  if (res.status === 401 && notify) window.dispatchEvent(new Event(UNAUTHORIZED_EVENT));
  throw new ApiError(message, res.status);
};

const send = (path: string, init: RequestInit = {}) =>
  fetch(`${API_BASE_URL}${path}`, {
    ...init,
    credentials: 'same-origin',
    headers: { ...WEB_HEADERS, ...(init.headers as Record<string, string> | undefined) },
  });

const call = async <T>(path: string, fallback: string, init: RequestInit = {}, notify = true): Promise<T> => {
  const res = await send(path, init);
  if (!res.ok) await fail(res, fallback, notify);
  return res.json() as Promise<T>;
};

const postJson = <T>(path: string, body: unknown, fallback: string, notify = true) =>
  call<T>(path, fallback, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }, notify);

const query = (params: Record<string, string | number | undefined>) => {
  const q = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) if (v !== undefined && v !== '') q.append(k, String(v));
  const s = q.toString();
  return s ? `?${s}` : '';
};

export interface SessionUser {
  user_id: string;
  display_name: string;
  phone_or_email: string;
  user_role?: string;
}

export const api = {
  // ── Sign-in (each sets the HttpOnly session cookie) ─────────
  getAuthProviders: () => call<AuthProviders>('/auth/providers', 'Failed to load sign-in options', {}, false),

  sendEmailOTP: (email: string, display_name?: string, password?: string) =>
    postJson<{ message: string; email: string }>('/auth/send-otp', { email, display_name, password }, 'Failed to send verification email', false),

  verifyEmailOTP: (email: string, otp: string) =>
    postJson<SessionUser>('/auth/verify-otp', { email, otp }, 'OTP verification failed', false),

  loginEmail: (email: string, password: string) =>
    postJson<SessionUser>('/auth/login', { email, password }, 'Login failed', false),

  /** Development-only shared demo account; the backend refuses it unless ALLOW_DEMO_GOOGLE_AUTH=true. */
  googleDemo: () => postJson<SessionUser>('/auth/google', { id_token: 'mock-google-token' }, 'Demo sign-in failed', false),

  /** Exchange a Firebase ID token (Google popup or phone SMS) for a session. The server verifies it. */
  firebaseAuth: (id_token: string, provider: string, display_name?: string) =>
    postJson<SessionUser>('/auth/firebase', { id_token, provider, display_name }, 'Sign-in failed', false),

  logout: () => send('/auth/logout', { method: 'POST' }),

  getMe: async (): Promise<User> => {
    const res = await send('/auth/me');
    if (!res.ok) throw new ApiError('Failed to fetch user session', res.status);
    return res.json();
  },

  // ── Scans ────────────────────────────────────────
  submitScan: async (
    channel: string,
    content?: string,
    file?: File,
    meta?: {
      is_forwarded_many_times?: boolean;
      is_group_chat?: boolean;
      has_apk_attachment?: boolean;
      email_subject?: string;
      email_sender?: string;
    }
  ): Promise<ScanResponse> => {
    const formData = new FormData();
    formData.append('channel', channel);
    if (content) formData.append('content', content);
    if (file) formData.append('file', file);
    if (meta?.is_forwarded_many_times) formData.append('is_forwarded_many_times', 'true');
    if (meta?.is_group_chat) formData.append('is_group_chat', 'true');
    if (meta?.has_apk_attachment) formData.append('has_apk_attachment', 'true');
    if (meta?.email_subject) formData.append('email_subject', meta.email_subject);
    if (meta?.email_sender) formData.append('email_sender', meta.email_sender);
    return call<ScanResponse>('/scans', 'Scan processing failed', { method: 'POST', body: formData });
  },

  /** The most recent scans, for the dashboard's recent list and the scanner's history rail. */
  getRecentScans: (limit = 8) => call<ScanSummaryItem[]>(`/scans${query({ limit })}`, 'Failed to fetch recent scans'),

  /** One page of history, filtered and counted on the server. */
  getScanPage: (params: { page: number; page_size: number; channel?: string; risk_tier?: string; search?: string }) =>
    call<ScanPage>(`/scans/page${query(params)}`, 'Failed to fetch scan history'),

  /** Dashboard aggregates over all of the user's scans, bucketed by the browser's local day. */
  getScanStats: (days = 14) =>
    call<ScanStats>(`/scans/stats${query({ days, tz_offset_minutes: new Date().getTimezoneOffset() })}`, 'Failed to fetch scan statistics'),

  getScanDetails: (scanId: string) => call<ScanResponse>(`/scans/${encodeURIComponent(scanId)}`, 'Failed to fetch scan details'),

  deleteScan: (scanId: string) => call<{ message: string }>(`/scans/${encodeURIComponent(scanId)}`, 'Failed to delete scan', { method: 'DELETE' }),

  getTrends: () => call<TrendPoint[]>(`/trends${query({ tz_offset_minutes: new Date().getTimezoneOffset() })}`, 'Failed to fetch trends'),

  getBenchmarkMetrics: () => call<BenchmarkMetrics>('/metrics/benchmark', 'Failed to fetch benchmark metrics'),

  askAssistant: (message: string, history: Array<{ role: string; content: string }> = []) =>
    postJson<{ response: string; source: string; status?: string }>('/assistant/chat', { message, history }, 'Failed to get response from AI Assistant'),

  exportScan: async (scanId: string, format: 'pdf' | 'json'): Promise<Blob> => {
    const res = await send(`/scans/${encodeURIComponent(scanId)}/export${query({ format })}`);
    if (!res.ok) await fail(res, 'Export download failed');
    return res.blob();
  },

  // ── Admin Dashboard API ───────────────────────
  getAdminOverview: () => call<AdminOverviewStats>('/admin/overview', 'Failed to load admin overview'),

  getAdminUsers: (params: { page?: number; page_size?: number; search?: string; role?: string } = {}) =>
    call<AdminUsersResponse>(`/admin/users${query(params)}`, 'Failed to load users'),

  getAdminUserDetails: (userId: string) => call<AdminUserItem>(`/admin/users/${encodeURIComponent(userId)}`, 'Failed to load user details'),

  getAdminUserScans: (userId: string, params: { page?: number; page_size?: number; channel?: string; risk_tier?: string; search?: string } = {}) =>
    call<AdminUserScansResponse>(`/admin/users/${encodeURIComponent(userId)}/scans${query(params)}`, 'Failed to load user scans'),

  getAdminAllScans: (params: { page?: number; page_size?: number; channel?: string; risk_tier?: string; search?: string } = {}) =>
    call<AdminScansResponse>(`/admin/scans${query(params)}`, 'Failed to load scans'),
};
