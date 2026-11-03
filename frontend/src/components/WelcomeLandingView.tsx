import React from 'react';
import { 
  ShieldCheck, 
  Mail, 
  MessageSquare, 
  QrCode, 
  ArrowRight, 
  Lock, 
  CheckCircle2 
} from 'lucide-react';

interface WelcomeLandingViewProps {
  onGetStarted: () => void;
}

export const WelcomeLandingView: React.FC<WelcomeLandingViewProps> = ({ onGetStarted }) => {
  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-50 via-white to-blue-50/30 flex flex-col justify-between antialiased text-slate-900 selection:bg-blue-600 selection:text-white">
      
      {/* ─── Top Brand Header ─── */}
      <header className="h-16 border-b border-slate-200/80 bg-white/80 backdrop-blur-md sticky top-0 z-40">
        <div className="max-w-7xl mx-auto h-full px-4 sm:px-6 lg:px-8 flex items-center justify-between">
          
          {/* Brand Logo */}
          <div className="flex items-center space-x-2.5">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-blue-600 to-cyan-500 p-0.5 shadow-sm">
              <div className="w-full h-full bg-white rounded-[6px] flex items-center justify-center">
                <ShieldCheck className="w-4 h-4 text-blue-600" />
              </div>
            </div>
            <div className="flex items-center space-x-1.5">
              <span className="font-heading font-extrabold text-base tracking-tight text-slate-900">
                ThreatScan<span className="text-blue-600">AI</span>
              </span>
              <span className="inline-flex items-center px-1.5 py-0.2 rounded-full text-[9px] font-semibold bg-blue-50 text-blue-700 border border-blue-200">
                v1.0
              </span>
            </div>
          </div>

          {/* Quick Login Action in Header */}
          <button
            onClick={onGetStarted}
            className="inline-flex items-center space-x-1.5 px-3.5 py-1.5 bg-white hover:bg-slate-50 text-slate-700 hover:text-blue-600 border border-slate-200 hover:border-blue-200 rounded-lg text-xs font-semibold transition-all shadow-sm active:scale-95"
          >
            <Lock className="w-3.5 h-3.5 text-blue-600" />
            <span>Sign In</span>
          </button>
        </div>
      </header>

      {/* ─── Hero Section ─── */}
      <main className="flex-1 max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 pt-12 pb-16 flex flex-col items-center justify-center text-center space-y-10">
        
        {/* Security Badge */}
        <div className="inline-flex items-center space-x-2 px-3.5 py-1 rounded-full bg-blue-50 border border-blue-200/80 text-blue-700 text-xs font-semibold shadow-xs">
          <ShieldCheck className="w-3.5 h-3.5 text-blue-600" />
          <span>AI-Powered Threat Intelligence Platform</span>
        </div>

        {/* Main Heading & Supporting Text */}
        <div className="space-y-4 max-w-3xl">
          <h1 className="text-3xl sm:text-4xl lg:text-5xl font-extrabold text-slate-900 tracking-tight font-heading leading-tight">
            Stay Safe from Phishing &amp; Online Scams
          </h1>
          <p className="text-base sm:text-lg text-slate-600 max-w-2xl mx-auto leading-relaxed">
            ThreatScan AI helps you identify suspicious emails, scam messages, and potentially dangerous QR codes using intelligent threat analysis.
          </p>
        </div>

        {/* Primary Call-to-Action */}
        <div className="flex flex-col items-center space-y-3 pt-2">
          <button
            onClick={onGetStarted}
            className="inline-flex items-center justify-center space-x-2.5 px-8 py-3.5 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl text-sm sm:text-base shadow-lg shadow-blue-600/25 transition-all hover:scale-[1.02] active:scale-[0.98] cursor-pointer"
          >
            <span>Get Started / Login</span>
            <ArrowRight className="w-4 h-4" />
          </button>
          <p className="text-xs text-slate-500 font-medium">
            Your first step towards safer digital communication.
          </p>
        </div>

        {/* ─── Three Feature Cards ─── */}
        <div className="w-full grid grid-cols-1 md:grid-cols-3 gap-6 pt-6 text-left">
          
          {/* Card 1: Email Phishing Detection */}
          <div className="bg-white border border-slate-200/90 rounded-2xl p-6 shadow-card hover:shadow-card-hover transition-all space-y-4 flex flex-col justify-between group">
            <div className="space-y-3">
              <div className="w-12 h-12 rounded-xl bg-blue-50 border border-blue-100 flex items-center justify-center text-blue-600 group-hover:scale-105 transition-transform">
                <Mail className="w-6 h-6" />
              </div>
              <h3 className="text-base font-bold text-slate-900 font-heading">
                Email Phishing Detection
              </h3>
              <p className="text-xs sm:text-sm text-slate-600 leading-relaxed">
                Identify suspicious emails, malicious links, phishing attempts, and potential email threats.
              </p>
            </div>
            <div className="pt-2 flex items-center space-x-1.5 text-[11px] font-semibold text-blue-600">
              <CheckCircle2 className="w-3.5 h-3.5 text-blue-600" />
              <span>SPF, DKIM &amp; Link Analysis</span>
            </div>
          </div>

          {/* Card 2: WhatsApp & Message Scam Detection */}
          <div className="bg-white border border-slate-200/90 rounded-2xl p-6 shadow-card hover:shadow-card-hover transition-all space-y-4 flex flex-col justify-between group">
            <div className="space-y-3">
              <div className="w-12 h-12 rounded-xl bg-cyan-50 border border-cyan-100 flex items-center justify-center text-cyan-600 group-hover:scale-105 transition-transform">
                <MessageSquare className="w-6 h-6" />
              </div>
              <h3 className="text-base font-bold text-slate-900 font-heading">
                WhatsApp &amp; Message Scam Detection
              </h3>
              <p className="text-xs sm:text-sm text-slate-600 leading-relaxed">
                Analyze suspicious WhatsApp messages, SMS messages, scam text, and potentially dangerous links.
              </p>
            </div>
            <div className="pt-2 flex items-center space-x-1.5 text-[11px] font-semibold text-cyan-600">
              <CheckCircle2 className="w-3.5 h-3.5 text-cyan-600" />
              <span>NLP &amp; Smishing Heuristics</span>
            </div>
          </div>

          {/* Card 3: QR Code Threat Detection */}
          <div className="bg-white border border-slate-200/90 rounded-2xl p-6 shadow-card hover:shadow-card-hover transition-all space-y-4 flex flex-col justify-between group">
            <div className="space-y-3">
              <div className="w-12 h-12 rounded-xl bg-indigo-50 border border-indigo-100 flex items-center justify-center text-indigo-600 group-hover:scale-105 transition-transform">
                <QrCode className="w-6 h-6" />
              </div>
              <h3 className="text-base font-bold text-slate-900 font-heading">
                QR Code Threat Detection
              </h3>
              <p className="text-xs sm:text-sm text-slate-600 leading-relaxed">
                Check QR-code content for suspicious URLs and potential security risks.
              </p>
            </div>
            <div className="pt-2 flex items-center space-x-1.5 text-[11px] font-semibold text-indigo-600">
              <CheckCircle2 className="w-3.5 h-3.5 text-indigo-600" />
              <span>Quishing Matrix Forensics</span>
            </div>
          </div>

        </div>

      </main>

      {/* ─── Simple Trust Footer ─── */}
      <footer className="py-6 border-t border-slate-200/70 text-center text-xs text-slate-400">
        <p>ThreatScan AI • Enterprise-Grade Multi-Channel Scam &amp; Phishing Detection</p>
      </footer>

    </div>
  );
};
