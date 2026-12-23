export type ChannelType = 'email' | 'sms' | 'whatsapp' | 'qr';

export type RiskTier = 'Critical' | 'High' | 'Medium' | 'Low';

export interface HeaderMismatch {
  field: string;
  from_val: string;
  target_val: string;
  issue: string;
  severity: 'High' | 'Medium' | 'Low';
}

export interface HeaderAnalysis {
  from_header?: string;
  reply_to?: string;
  return_path?: string;
  spf_status?: string;
  dmarc_status?: string;
  received_hops: number;
  mismatches: HeaderMismatch[];
}

export interface LinkThreat {
  url: string;
  display_text?: string;
  domain: string;
  is_shortener: boolean;
  suspicious_tld: boolean;
  domain_age_days?: number;
  domain_age_verified?: boolean;
  entropy: number;
  mismatch: boolean;
  impersonated_brand?: string;
  excessive_subdomains?: boolean;
  is_official?: boolean;
  risk_contribution: string;
}

export interface SHAPExplanation {
  feature_name: string;
  impact_direction: 'increases_risk' | 'decreases_risk';
  plain_text: string;
  weight: number;
}

export interface SuspiciousKeyword {
  keyword: string;
  risk_level: 'high' | 'medium' | 'low';
  category: string;
  description: string;
}

export interface ScanResponse {
  id: string;
  user_id: string;
  channel: ChannelType;
  raw_input: string;
  risk_score: number;
  risk_tier: RiskTier;
  detected_category: string;
  detected_language: string;
  header_analysis?: HeaderAnalysis;
  link_analysis: LinkThreat[];
  shap_explanations: SHAPExplanation[];
  suspicious_keywords?: SuspiciousKeyword[];
  security_recommendations?: string[];
  decoded_qr_url?: string;
  created_at: string;
}

export interface ScanSummaryItem {
  id: string;
  channel: ChannelType;
  risk_score: number;
  risk_tier: RiskTier;
  detected_category: string;
  created_at: string;
}

export interface ScanPage {
  items: ScanSummaryItem[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  /** Per risk tier, with the channel/search filters applied but not the tier filter. */
  tier_counts: Record<RiskTier, number>;
}

export interface ScanStats {
  total: number;
  average_risk: number | null;
  by_tier: Record<RiskTier, number>;
  by_channel: Record<ChannelType, number>;
  timeline: { date: string; high: number; medium: number; low: number }[];
}

export interface AuthProviders {
  firebase: boolean;
  google_client_id: string | null;
  demo_google: boolean;
}

export interface TrendPoint {
  date: string;
  low: number;
  medium: number;
  high: number;
  total: number;
}

/** All scores are between 0 and 1. */
export interface ModelScores {
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
}

export interface BenchmarkMetrics extends ModelScores {
  available: boolean;
  test_samples: number;
  /** [[safe kept, safe flagged], [phishing missed, phishing caught]] */
  confusion_matrix: number[][];
  unseen_websites: ModelScores;
  baseline_logistic_regression: ModelScores;
}

export interface User {
  id: string;
  phone_or_email: string;
  display_name: string;
  auth_provider: string;
  user_role?: string;
}

// ── Admin Dashboard Interfaces ───────────────────
export interface AdminOverviewStats {
  status: string;
  total_users: number;
  total_scans: number;
  email_scans: number;
  message_scans: number;
  qr_scans: number;
  high_risk_scans: number;
  recent_activity: AdminRecentScan[];
}

export interface AdminRecentScan {
  id: string;
  user_id: string;
  user_name: string;
  user_email: string;
  channel: ChannelType;
  risk_score: number;
  risk_tier: RiskTier;
  detected_category: string;
  raw_input_preview: string;
  created_at: string;
}

export interface AdminUserItem {
  id: string;
  display_name: string;
  email: string;
  user_role: string;
  is_verified: boolean;
  created_at: string;
  total_scans: number;
  last_scan_date?: string | null;
}

export interface AdminUsersResponse {
  users: AdminUserItem[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface AdminUserScanDetail {
  id: string;
  channel: ChannelType;
  created_at: string;
  raw_input_preview: string;
  risk_score: number;
  risk_tier: RiskTier;
  detected_category: string;
  detected_language: string;
  decoded_qr_url?: string;
  indicators: string[];
  short_summary: string;
}

export interface AdminUserScansResponse {
  user: {
    id: string;
    display_name: string;
    email: string;
    user_role: string;
    created_at: string;
  };
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  scans: AdminUserScanDetail[];
}

export interface AdminScansResponse {
  scans: AdminRecentScan[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}
