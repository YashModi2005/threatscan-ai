import type { SHAPExplanation } from '../../types/scan';

export interface ExplainedFactor {
  title: string;
  description: string;
  increasesRisk: boolean;
  weight: number;
}

/** Turns raw model feature names into plain-language clues (same mapping the previous UI used). */
export const explainFactor = (shap: SHAPExplanation): ExplainedFactor => {
  const increasesRisk = shap.impact_direction === 'increases_risk' || shap.weight > 0;
  const weight = Math.abs(shap.weight || 20);
  let title = (shap.feature_name || '').trim().replace(/Suspicious\s+Suspicious/gi, 'Suspicious');
  let description = (shap.plain_text || '').trim();

  const has = (...keys: string[]) => keys.some((k) => title.includes(k));
  if (has('Urgency / Spam Phrasing', 'Urgent Language', 'High-Pressure Phrasing')) title = 'High-pressure or threatening language';
  else if (has('Account Suspension Threat', 'Account Threat')) title = 'Urgent warning combined with a link';
  else if (has('XGBoost', 'ML URL Forensics', 'AI Model URL Safety')) title = increasesRisk ? 'Link flagged by the URL safety model' : 'Link passed the URL safety model';
  else if (has('Zero-Day', 'Domain Registration')) title = 'Brand-new website (registered under 14 days ago)';
  else if (has('Hyperlink Text Mismatch', 'Text Mismatch')) title = 'Misleading link — text and destination differ';
  else if (has('Email Header Spoofing', 'Sender Mismatch')) title = 'Sender identity does not match';
  else if (has('Link Shortener', 'Shortener Obfuscation')) title = 'Real destination hidden by a link shortener';
  else if (has('High-Risk TLD', 'Domain Extension')) title = 'Suspicious low-cost domain extension';
  else if (has('APK Download', 'Dangerous App')) title = 'Android app file (.APK) attached';
  else if (has('WhatsApp Viral', 'Forwarded')) title = 'Frequently forwarded message';
  else if (has('Standard Content', 'No Suspicious Signals')) title = 'No suspicious signals detected';

  if (description.includes('UCI Phishing Websites dataset') || description.includes('XGBoost model') || description.includes('0.0% likely phishing')) {
    description = increasesRisk
      ? 'The URL model found structural patterns common in scam sites, such as deceptive subdomains or unusual character arrangements.'
      : 'The URL model checked spelling, domain name, characters and length, and found normal characteristics with no deception indicators.';
  } else if (description.includes('Suspicious Urgency / Spam')) {
    description = "The message uses urgent or threatening phrases ('account will be blocked', 'update now') — a tactic to make people act before checking.";
  } else if (description.includes('Unverified external link embedded inside an urgent bank account suspension')) {
    description = 'A threat (like an account block) paired with a link to click — the most common pattern used to harvest passwords, PINs and bank details.';
  } else if (description.includes('zero-day phishing infrastructure')) {
    description = 'The linked website was created less than 14 days ago. Fraudsters spin up fresh domains to run campaigns before filters catch up.';
  }

  return { title, description, increasesRisk, weight };
};
