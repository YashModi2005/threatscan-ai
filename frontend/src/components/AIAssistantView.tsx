import React, { useState, useRef, useEffect } from 'react';
import { api } from '../services/api';
import { 
  Bot, 
  Send, 
  User, 
  Sparkles, 
  Loader2, 
  RefreshCw, 
  Copy, 
  Check 
} from 'lucide-react';

interface ChatMessage {
  id: string;
  sender: 'user' | 'assistant';
  text: string;
  source?: string;
  timestamp: string;
}

export const AIAssistantView: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: '1',
      sender: 'assistant',
      text: `👋 **Welcome to ThreatScan AI Copilot!**\n\nI am your dedicated cybersecurity reasoning assistant powered by your **local Ollama (Llama 3.1)** engine. All conversations are evaluated 100% on your local machine with zero external data transmission.\n\n**Here is what you can ask me:**\n* How to spot zero-day phishing links and high-entropy URLs\n* What to do if you accidentally clicked a fake SBI/HDFC KYC SMS\n* How attackers use WhatsApp forwarded APK files and task scams\n* Best practices for reporting cyber fraud on the National Cyber Crime portal`,
      source: 'Ollama Llama 3.1 Security Core',
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const handleCopy = (id: string, text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const handleSend = async (e?: React.FormEvent, customPrompt?: string) => {
    if (e) e.preventDefault();
    const promptToSend = customPrompt || input;
    if (!promptToSend.trim() || loading) return;

    const userText = promptToSend.trim();
    setInput('');
    const userMsg: ChatMessage = {
      id: Date.now().toString(),
      sender: 'user',
      text: userText,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    setMessages(prev => [...prev, userMsg]);
    setLoading(true);

    try {
      const historyForApi = messages.map(m => ({
        role: m.sender === 'user' ? 'user' : 'assistant',
        content: m.text
      }));

      const res = await api.askAssistant(userText, historyForApi);
      const botMsg: ChatMessage = {
        id: (Date.now() + 1).toString(),
        sender: 'assistant',
        text: res.response,
        source: res.source || 'Ollama Llama 3.1 Core',
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };
      setMessages(prev => [...prev, botMsg]);
    } catch (err: any) {
      const errorMsg: ChatMessage = {
        id: (Date.now() + 1).toString(),
        sender: 'assistant',
        text: `⚠️ **Ollama AI Connection Notice:**\nCould not communicate with the local Ollama daemon (${err.message || 'Port 11434 offline'}).\n\nEnsure \`ollama run llama3.1\` is active on your machine.`,
        source: 'System Diagnostic',
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };
      setMessages(prev => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  const sampleQuestions = [
    { title: 'Spotting Zero-Day Domains', query: 'How does Shannon entropy identify zero-day phishing domains before they are blocklisted?' },
    { title: 'Accidental OTP Disclosure', query: 'What emergency steps should I take if I accidentally shared a bank OTP with a scammer?' },
    { title: 'WhatsApp APK Analysis', query: 'Why are attackers sending APK attachments disguised as wedding invites or task rewards on WhatsApp?' },
    { title: 'Electricity Bill Fraud', query: 'How does the fake electricity disconnection SMS scam work in India?' }
  ];

  return (
    <div className="max-w-5xl mx-auto space-y-6 animate-in fade-in duration-300">
      
      {/* ─── Header Banner ─── */}
      <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-card flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-center space-x-4">
          <div className="w-12 h-12 rounded-2xl bg-gradient-to-tr from-blue-600 to-cyan-500 text-white flex items-center justify-center shadow-md shadow-blue-500/20">
            <Bot className="w-6 h-6" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <h2 className="text-xl font-bold text-slate-900 font-heading">
                AI Cybersecurity Reasoning Copilot
              </h2>
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 mr-1.5 animate-pulse" />
                OLLAMA 3.1 ACTIVE
              </span>
            </div>
            <p className="text-xs text-slate-500 mt-1">
              Local LLM zero-shot inference for threat analysis, risk mitigation, and forensic guidance.
            </p>
          </div>
        </div>

        <button
          onClick={() => setMessages([messages[0]])}
          className="inline-flex items-center space-x-1.5 px-3.5 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-semibold rounded-xl border border-slate-200 transition-colors self-start md:self-auto"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          <span>Reset Session</span>
        </button>
      </div>

      {/* ─── Main Chat Window (ChatGPT / Copilot Style) ─── */}
      <div className="bg-white border border-slate-200 rounded-3xl shadow-card flex flex-col h-[600px] overflow-hidden">
        
        {/* Messages Scroll Area */}
        <div className="flex-1 overflow-y-auto p-6 sm:p-8 space-y-6 bg-slate-50/50">
          {messages.map((msg) => {
            const isUser = msg.sender === 'user';
            return (
              <div
                key={msg.id}
                className={`flex items-start space-x-3.5 ${isUser ? 'flex-row-reverse space-x-reverse' : ''}`}
              >
                {/* Avatar */}
                <div className={`w-9 h-9 rounded-xl flex items-center justify-center shrink-0 shadow-sm ${
                  isUser 
                    ? 'bg-blue-600 text-white' 
                    : 'bg-white border border-slate-200 text-blue-600'
                }`}>
                  {isUser ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
                </div>

                {/* Message Bubble */}
                <div className={`group relative max-w-2xl rounded-2xl p-5 space-y-2 shadow-sm ${
                  isUser
                    ? 'bg-blue-600 text-white rounded-tr-none'
                    : 'bg-white border border-slate-200 text-slate-800 rounded-tl-none'
                }`}>
                  {/* Meta header */}
                  <div className={`flex items-center justify-between text-[11px] pb-1 border-b font-mono ${
                    isUser ? 'border-blue-500/50 text-blue-100' : 'border-slate-100 text-slate-400'
                  }`}>
                    <span className="font-semibold">{msg.source || (isUser ? 'You' : 'ThreatScan Copilot')}</span>
                    <span>{msg.timestamp}</span>
                  </div>

                  {/* Body text with markdown-friendly formatting */}
                  <div className="text-xs leading-relaxed whitespace-pre-wrap font-sans">
                    {msg.text}
                  </div>

                  {/* Copy Button for Assistant replies */}
                  {!isUser && (
                    <div className="pt-2 flex justify-end">
                      <button
                        onClick={() => handleCopy(msg.id, msg.text)}
                        className="inline-flex items-center space-x-1 px-2 py-1 bg-slate-50 hover:bg-slate-100 border border-slate-200 rounded-lg text-[10px] text-slate-600 font-mono transition-colors opacity-80 hover:opacity-100"
                      >
                        {copiedId === msg.id ? (
                          <>
                            <Check className="w-3 h-3 text-emerald-600" />
                            <span className="text-emerald-600 font-bold">Copied!</span>
                          </>
                        ) : (
                          <>
                            <Copy className="w-3 h-3 text-slate-400" />
                            <span>Copy Response</span>
                          </>
                        )}
                      </button>
                    </div>
                  )}
                </div>
              </div>
            );
          })}

          {/* Thinking / Skeleton Loader */}
          {loading && (
            <div className="flex items-start space-x-3.5">
              <div className="w-9 h-9 rounded-xl bg-white border border-slate-200 flex items-center justify-center text-blue-600 shadow-sm">
                <Loader2 className="w-4 h-4 animate-spin text-blue-600" />
              </div>
              <div className="p-5 bg-white border border-slate-200 rounded-2xl rounded-tl-none space-y-2 max-w-sm shadow-sm">
                <div className="flex items-center space-x-2 text-xs font-semibold text-blue-700 font-mono">
                  <Sparkles className="w-3.5 h-3.5 animate-spin" />
                  <span>Ollama Llama 3.1 is reasoning...</span>
                </div>
                <div className="space-y-1.5">
                  <div className="h-2.5 bg-slate-200 rounded-full animate-pulse w-48" />
                  <div className="h-2.5 bg-slate-200 rounded-full animate-pulse w-36" />
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* ─── Suggested Prompt Chips ─── */}
        <div className="px-6 py-2.5 bg-slate-100/70 border-t border-slate-200 flex flex-wrap items-center gap-2">
          <span className="text-[11px] font-bold text-slate-500 font-heading flex items-center space-x-1 mr-1">
            <Sparkles className="w-3 h-3 text-blue-600" />
            <span>Suggested Inquiries:</span>
          </span>
          {sampleQuestions.map((q, idx) => (
            <button
              key={idx}
              type="button"
              onClick={() => handleSend(undefined, q.query)}
              className="px-3 py-1 bg-white hover:bg-slate-50 border border-slate-200 text-[11px] font-medium text-slate-700 rounded-xl transition-all shadow-sm hover:border-blue-300 active:scale-95"
            >
              {q.title}
            </button>
          ))}
        </div>

        {/* ─── Input Bar ─── */}
        <form onSubmit={(e) => handleSend(e)} className="p-4 bg-white border-t border-slate-200 flex items-center space-x-3">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask Ollama AI about cybersecurity threats, phishing defense, or investigation techniques..."
            className="flex-1 px-4 py-3 bg-slate-50 border border-slate-200 rounded-2xl text-xs text-slate-900 placeholder-slate-400 focus:bg-white focus:border-blue-600 focus:ring-2 focus:ring-blue-600/10 focus:outline-none transition-all"
          />
          <button
            type="submit"
            disabled={!input.trim() || loading}
            className="px-5 py-3 bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs rounded-2xl shadow-md shadow-blue-600/20 transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center space-x-2 shrink-0 active:scale-95"
          >
            <span>Send</span>
            <Send className="w-3.5 h-3.5" />
          </button>
        </form>

      </div>
    </div>
  );
};
