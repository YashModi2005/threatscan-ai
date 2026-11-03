import type {
  ScanResponse,
  ScanSummaryItem,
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

export const getAuthToken = (): string | null => {
  return localStorage.getItem('threatscan_token') || sessionStorage.getItem('threatscan_token');
};

export const setAuthToken = (token: string) => {
  localStorage.setItem('threatscan_token', token);
  sessionStorage.setItem('threatscan_token', token);
};

export const removeAuthToken = () => {
  localStorage.removeItem('threatscan_token');
  sessionStorage.removeItem('threatscan_token');
};

const getHeaders = () => {
  const token = getAuthToken();
  const headers: Record<string, string> = {};
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  return headers;
};

export const api = {
  // ── Email Register ────────────────────────────
  registerEmail: async (display_name: string, email: string, password: string) => {
    const res = await fetch(`${API_BASE_URL}/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ display_name, email, password }),
    });
    if (!res.ok) { const err = await res.json(); throw new Error(err.detail || 'Registration failed'); }
    const data = await res.json();
    setAuthToken(data.access_token);
    return data;
  },

  // ── Email OTP Registration ────────────────────
  sendEmailOTP: async (email: string, display_name?: string, password?: string) => {
    const res = await fetch(`${API_BASE_URL}/auth/send-otp`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, display_name, password }),
    });
    if (!res.ok) { const err = await res.json(); throw new Error(err.detail || 'Failed to send verification email'); }
    return res.json();
  },

  verifyEmailOTP: async (email: string, otp: string) => {
    const res = await fetch(`${API_BASE_URL}/auth/verify-otp`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, otp }),
    });
    if (!res.ok) { const err = await res.json(); throw new Error(err.detail || 'OTP verification failed'); }
    const data = await res.json();
    setAuthToken(data.access_token);
    return data;
  },

  // ── Email Login ───────────────────────────────
  loginEmail: async (email: string, password: string) => {
    const res = await fetch(`${API_BASE_URL}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    });
    if (!res.ok) { const err = await res.json(); throw new Error(err.detail || 'Login failed'); }
    const data = await res.json();
    setAuthToken(data.access_token);
    return data;
  },

  // ── Phone OTP ─────────────────────────────────
  sendOTP: async (phone_number: string) => {
    const res = await fetch(`${API_BASE_URL}/auth/otp/send`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ phone_number }),
    });
    if (!res.ok) throw new Error('Failed to send OTP');
    return res.json();
  },

  verifyOTP: async (phone_number: string, otp: string) => {
    const res = await fetch(`${API_BASE_URL}/auth/otp/verify`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ phone_number, otp }),
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'OTP verification failed');
    }
    const data = await res.json();
    setAuthToken(data.access_token);
    return data;
  },

  googleAuth: async (id_token: string = 'mock-google-token') => {
    const res = await fetch(`${API_BASE_URL}/auth/google`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id_token }),
    });
    if (!res.ok) throw new Error('Google Authentication failed');
    const data = await res.json();
    setAuthToken(data.access_token);
    return data;
  },

  firebaseAuth: async (id_token: string, provider: string, phone_or_email: string, display_name?: string) => {
    const res = await fetch(`${API_BASE_URL}/auth/firebase`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id_token, provider, phone_or_email, display_name }),
    });
    if (!res.ok) { const err = await res.json(); throw new Error(err.detail || 'Firebase auth failed'); }
    const data = await res.json();
    setAuthToken(data.access_token);
    return data;
  },

  getMe: async (): Promise<User> => {
    const res = await fetch(`${API_BASE_URL}/auth/me`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Failed to fetch user session');
    return res.json();
  },

  // Scan Submission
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

    const res = await fetch(`${API_BASE_URL}/scans`, {
      method: 'POST',
      headers: getHeaders(),
      body: formData,
    });

    if (!res.ok) {
      let errorMsg = 'Scan processing failed';
      try {
        const err = await res.json();
        errorMsg = typeof err.detail === 'string' ? err.detail : (err.message || errorMsg);
      } catch {
        try {
          const textErr = await res.text();
          errorMsg = textErr.substring(0, 150) || res.statusText || errorMsg;
        } catch {
          errorMsg = `Server error (${res.status})`;
        }
      }
      throw new Error(errorMsg);
    }
    return res.json();
  },

  // Scan History
  getScanHistory: async (): Promise<ScanSummaryItem[]> => {
    const res = await fetch(`${API_BASE_URL}/scans`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Failed to fetch scan history');
    return res.json();
  },

  getScanDetails: async (scanId: string): Promise<ScanResponse> => {
    const res = await fetch(`${API_BASE_URL}/scans/${scanId}`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Failed to fetch scan details');
    return res.json();
  },

  // Trends Analytics
  getTrends: async (): Promise<TrendPoint[]> => {
    const res = await fetch(`${API_BASE_URL}/trends`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Failed to fetch trends');
    return res.json();
  },

  // Benchmark Metrics (Phase 7 proof point)
  getBenchmarkMetrics: async (): Promise<BenchmarkMetrics> => {
    const res = await fetch(`${API_BASE_URL}/metrics/benchmark`, {
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Failed to fetch benchmark metrics');
    return res.json();
  },

  deleteScan: async (scanId: string) => {
    const res = await fetch(`${API_BASE_URL}/scans/${scanId}`, {
      method: 'DELETE',
      headers: getHeaders(),
    });
    if (!res.ok) throw new Error('Failed to delete scan');
    return res.json();
  },

  // Ollama AI Assistant
  askAssistant: async (message: string, history: Array<{ role: string; content: string }> = []) => {
    const res = await fetch(`${API_BASE_URL}/assistant/chat`, {
      method: 'POST',
      headers: { ...getHeaders(), 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, history }),
    });
    if (!res.ok) throw new Error('Failed to get response from AI Assistant');
    return res.json();
  },

  // Export Scan Report (PDF or JSON) with Auth Token
  exportScan: async (scanId: string, format: 'pdf' | 'json'): Promise<Blob> => {
    const res = await fetch(`${API_BASE_URL}/scans/${scanId}/export?format=${format}`, {
      headers: getHeaders(),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Export download failed' }));
      throw new Error(err.detail || 'Export download failed');
    }
    return res.blob();
  },

  // ── Admin Dashboard API ───────────────────────
  getAdminOverview: async (): Promise<AdminOverviewStats> => {
    const res = await fetch(`${API_BASE_URL}/admin/overview`, {
      headers: getHeaders(),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Failed to load admin overview' }));
      throw new Error(err.detail || 'Failed to load admin overview');
    }
    return res.json();
  },

  getAdminUsers: async (params?: { page?: number; page_size?: number; search?: string; role?: string }): Promise<AdminUsersResponse> => {
    const query = new URLSearchParams();
    if (params?.page) query.append('page', params.page.toString());
    if (params?.page_size) query.append('page_size', params.page_size.toString());
    if (params?.search) query.append('search', params.search);
    if (params?.role) query.append('role', params.role);

    const res = await fetch(`${API_BASE_URL}/admin/users?${query.toString()}`, {
      headers: getHeaders(),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Failed to load users' }));
      throw new Error(err.detail || 'Failed to load users');
    }
    return res.json();
  },

  getAdminUserDetails: async (userId: string): Promise<AdminUserItem> => {
    const res = await fetch(`${API_BASE_URL}/admin/users/${userId}`, {
      headers: getHeaders(),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Failed to load user details' }));
      throw new Error(err.detail || 'Failed to load user details');
    }
    return res.json();
  },

  getAdminUserScans: async (
    userId: string,
    params?: { page?: number; page_size?: number; channel?: string; risk_tier?: string; search?: string }
  ): Promise<AdminUserScansResponse> => {
    const query = new URLSearchParams();
    if (params?.page) query.append('page', params.page.toString());
    if (params?.page_size) query.append('page_size', params.page_size.toString());
    if (params?.channel) query.append('channel', params.channel);
    if (params?.risk_tier) query.append('risk_tier', params.risk_tier);
    if (params?.search) query.append('search', params.search);

    const res = await fetch(`${API_BASE_URL}/admin/users/${userId}/scans?${query.toString()}`, {
      headers: getHeaders(),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Failed to load user scans' }));
      throw new Error(err.detail || 'Failed to load user scans');
    }
    return res.json();
  },

  getAdminAllScans: async (params?: { page?: number; page_size?: number; channel?: string; risk_tier?: string; search?: string }): Promise<AdminScansResponse> => {
    const query = new URLSearchParams();
    if (params?.page) query.append('page', params.page.toString());
    if (params?.page_size) query.append('page_size', params.page_size.toString());
    if (params?.channel) query.append('channel', params.channel);
    if (params?.risk_tier) query.append('risk_tier', params.risk_tier);
    if (params?.search) query.append('search', params.search);

    const res = await fetch(`${API_BASE_URL}/admin/scans?${query.toString()}`, {
      headers: getHeaders(),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Failed to load scans' }));
      throw new Error(err.detail || 'Failed to load scans');
    }
    return res.json();
  },
};
