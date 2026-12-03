import React, { useEffect, useRef, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { AlertTriangle, ArrowUp, Bot, Check, Copy, Fish, KeyRound, MessageCircleWarning, RotateCcw, Smartphone, User, Zap } from 'lucide-react';
import { api } from '../services/api';
import { cn, errorMessage } from '../lib/ui';
import { fadeUp, stagger } from '../lib/motion';
import { Button } from './ui/Button';
import { RichText } from './ui/RichText';
import { TypingDots } from './ui/TypingDots';

interface ChatMessage {
  id: string;
  sender: 'user' | 'assistant';
  text: string;
  source?: string;
  timestamp: string;
  failed?: boolean;
}

interface AssistantReply { response: string; source?: string; status?: string }

type Connection = 'unknown' | 'online' | 'offline';

const now = () => new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
let seq = 0;
const nextId = () => `${Date.now()}-${++seq}`;

const suggestions = [
  { icon: Zap, title: 'Spotting zero-day domains', query: 'How does Shannon entropy identify zero-day phishing domains before they are blocklisted?' },
  { icon: KeyRound, title: 'I shared an OTP', query: 'What emergency steps should I take if I accidentally shared a bank OTP with a scammer?' },
  { icon: Smartphone, title: 'WhatsApp APK lures', query: 'Why are attackers sending APK attachments disguised as wedding invites or task rewards on WhatsApp?' },
  { icon: Fish, title: 'Electricity bill scam', query: 'How does the fake electricity disconnection SMS scam work in India?' },
];

const statusUi: Record<Connection, { label: string; cls: string; dot: string }> = {
  unknown: { label: 'Status after first reply', cls: 'border-line text-slate-400', dot: 'bg-slate-500' },
  online: { label: 'Ollama connected', cls: 'border-emerald-500/30 bg-emerald-500/10 text-emerald-200', dot: 'bg-emerald-400' },
  offline: { label: 'Ollama offline · fallback replies', cls: 'border-amber-500/30 bg-amber-500/10 text-amber-200', dot: 'bg-amber-400' },
};

export const AIAssistantView: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [connection, setConnection] = useState<Connection>('unknown');
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    const el = scrollRef.current;
    if (el) el.scrollTo({ top: el.scrollHeight, behavior: 'smooth' });
  }, [messages, loading]);

  // Grow the textarea with its content, up to ~6 lines
  useEffect(() => {
    const el = inputRef.current;
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = `${Math.min(el.scrollHeight, 160)}px`;
  }, [input]);

  const handleCopy = async (id: string, text: string) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopiedId(id);
      setTimeout(() => setCopiedId(null), 2000);
    } catch { /* clipboard blocked: leave the button unchanged */ }
  };

  const send = async (custom?: string) => {
    const text = (custom ?? input).trim();
    if (!text || loading) return;
    setInput('');
    const userMsg: ChatMessage = { id: nextId(), sender: 'user', text, timestamp: now() };
    const history = messages.filter((m) => !m.failed).map((m) => ({ role: m.sender, content: m.text }));
    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);
    try {
      const res: AssistantReply = await api.askAssistant(text, history);
      if (res.status === 'online' || res.status === 'offline') setConnection(res.status);
      setMessages((prev) => [...prev, { id: nextId(), sender: 'assistant', text: res.response, source: res.source, timestamp: now() }]);
    } catch (err) {
      setConnection('offline');
      setMessages((prev) => [...prev, {
        id: nextId(),
        sender: 'assistant',
        failed: true,
        text: `Couldn't reach the assistant (${errorMessage(err, 'request failed')}). Check that the backend is running and \`ollama run llama3.1\` is active on this machine.`,
        source: 'Connection error',
        timestamp: now(),
      }]);
    } finally {
      setLoading(false);
      inputRef.current?.focus();
    }
  };

  const status = statusUi[connection];

  return (
    <motion.div variants={stagger} initial="hidden" animate="show" className="mx-auto flex h-[calc(100vh-7.5rem)] min-h-[520px] max-w-4xl flex-col lg:h-[calc(100vh-8.5rem)]">
      <motion.section variants={fadeUp} className="panel flex min-h-0 flex-1 flex-col overflow-hidden">
        {/* Header */}
        <header className="flex items-center gap-3 border-b border-line px-4 py-3.5 sm:px-5">
          <span className="relative flex size-10 items-center justify-center rounded-xl border border-sky-400/30 bg-gradient-to-br from-sky-400/25 to-blue-600/10 text-sky-200">
            <Bot className="size-5" />
          </span>
          <div className="min-w-0 flex-1">
            <h1 className="text-[15px] font-semibold">AI security copilot</h1>
            <p className="truncate text-xs text-slate-500">Runs on your local Ollama model — conversations stay on this machine</p>
          </div>
          <span className={cn('hidden items-center gap-1.5 rounded-full border px-2.5 py-1 text-[11px] sm:inline-flex', status.cls)} role="status">
            <span className={cn('size-1.5 rounded-full', status.dot, connection === 'online' && 'animate-pulse')} />
            {status.label}
          </span>
          <Button variant="ghost" size="sm" icon={RotateCcw} onClick={() => setMessages([])} disabled={!messages.length || loading} aria-label="New conversation">
            <span className="hidden sm:inline">New chat</span>
          </Button>
        </header>

        {/* Messages */}
        <div ref={scrollRef} className="min-h-0 flex-1 space-y-5 overflow-y-auto px-4 py-6 sm:px-6">
          {messages.length === 0 && !loading ? (
            <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="mx-auto flex max-w-xl flex-col items-center gap-6 py-6 text-center">
              <span className="relative flex size-16 items-center justify-center rounded-2xl border border-sky-400/30 bg-sky-400/10 text-sky-300 shadow-[0_0_40px_-8px_rgb(56_189_248/0.6)]">
                <Bot className="size-8" />
              </span>
              <div className="space-y-2">
                <h2 className="text-xl font-semibold">How can I help you stay safe?</h2>
                <p className="text-sm text-slate-400">Ask about phishing techniques, what to do after a scam, or how ThreatScan's detection works.</p>
              </div>
              <div className="grid w-full gap-2.5 sm:grid-cols-2">
                {suggestions.map((s) => (
                  <button key={s.title} onClick={() => send(s.query)} className="group flex items-start gap-3 rounded-xl border border-line bg-white/[0.02] p-3.5 text-left transition-all duration-200 hover:-translate-y-0.5 hover:border-sky-400/35 hover:bg-sky-400/[0.05]">
                    <s.icon className="mt-0.5 size-4 shrink-0 text-sky-300 transition-transform group-hover:scale-110" />
                    <span>
                      <span className="block text-[13px] font-medium text-slate-100">{s.title}</span>
                      <span className="line-clamp-2 text-xs text-slate-500">{s.query}</span>
                    </span>
                  </button>
                ))}
              </div>
            </motion.div>
          ) : (
            <AnimatePresence initial={false}>
              {messages.map((m) => {
                const isUser = m.sender === 'user';
                return (
                  <motion.div
                    key={m.id}
                    initial={{ opacity: 0, y: 12, scale: 0.98 }}
                    animate={{ opacity: 1, y: 0, scale: 1 }}
                    transition={{ duration: 0.25 }}
                    className={cn('flex gap-3', isUser && 'flex-row-reverse')}
                  >
                    <span className={cn('flex size-8 shrink-0 items-center justify-center rounded-lg', isUser ? 'bg-gradient-to-br from-sky-400 to-blue-600 text-white' : m.failed ? 'border border-amber-500/30 bg-amber-500/10 text-amber-300' : 'border border-line bg-white/[0.04] text-sky-300')}>
                      {isUser ? <User className="size-4" /> : m.failed ? <AlertTriangle className="size-4" /> : <Bot className="size-4" />}
                    </span>
                    <div className={cn('group min-w-0 max-w-[85%] space-y-1.5', isUser && 'items-end text-right')}>
                      <div
                        className={cn(
                          'rounded-2xl px-4 py-3 text-left text-[14px] leading-relaxed',
                          isUser ? 'rounded-tr-md bg-sky-500/90 text-white' : m.failed ? 'rounded-tl-md border border-amber-500/25 bg-amber-500/[0.06] text-slate-200' : 'rounded-tl-md border border-line bg-white/[0.03] text-slate-200',
                        )}
                      >
                        {isUser ? <p className="whitespace-pre-wrap">{m.text}</p> : <RichText text={m.text} />}
                      </div>
                      <div className={cn('flex items-center gap-2 text-[11px] text-slate-500', isUser && 'justify-end')}>
                        <span>{m.timestamp}</span>
                        {m.source && <span className="truncate">· {m.source}</span>}
                        {!isUser && (
                          <button onClick={() => handleCopy(m.id, m.text)} className="inline-flex items-center gap-1 rounded-md px-1.5 py-0.5 opacity-70 transition hover:bg-white/5 hover:text-slate-200 hover:opacity-100 sm:opacity-0 sm:group-hover:opacity-100" aria-label="Copy response">
                            {copiedId === m.id ? <><Check className="size-3 text-emerald-400" /> Copied</> : <><Copy className="size-3" /> Copy</>}
                          </button>
                        )}
                      </div>
                    </div>
                  </motion.div>
                );
              })}
              {loading && (
                <motion.div key="typing" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="flex gap-3">
                  <span className="flex size-8 shrink-0 items-center justify-center rounded-lg border border-line bg-white/[0.04] text-sky-300"><Bot className="size-4" /></span>
                  <TypingDots label="Reasoning…" />
                </motion.div>
              )}
            </AnimatePresence>
          )}
        </div>

        {/* Composer */}
        <div className="border-t border-line p-3 sm:p-4">
          {messages.length > 0 && (
            <div className="mb-2.5 flex gap-2 overflow-x-auto pb-1">
              {suggestions.map((s) => (
                <button key={s.title} onClick={() => send(s.query)} disabled={loading} className="shrink-0 rounded-full border border-line px-3 py-1 text-xs text-slate-400 transition hover:border-sky-400/40 hover:text-white disabled:opacity-40">
                  {s.title}
                </button>
              ))}
            </div>
          )}
          <form onSubmit={(e) => { e.preventDefault(); send(); }} className="flex items-end gap-2 rounded-2xl border border-line-strong bg-ink-950/60 p-1.5 transition focus-within:border-sky-400/60 focus-within:shadow-[0_0_0_4px_rgb(56_189_248/0.1)]">
            <MessageCircleWarning className="mb-3 ml-2.5 hidden size-4 shrink-0 text-slate-500 sm:block" />
            <textarea
              ref={inputRef}
              rows={1}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(); } }}
              placeholder="Ask about a threat, a scam pattern, or what to do next…"
              aria-label="Message the AI copilot"
              className="max-h-40 min-h-10 flex-1 resize-none bg-transparent px-2 py-2.5 text-[14px] text-slate-100 placeholder:text-slate-500 focus:outline-none"
            />
            <motion.div whileTap={{ scale: 0.9 }}>
              <Button type="submit" size="md" className="size-10 rounded-xl px-0" disabled={!input.trim() || loading} loading={loading} aria-label="Send">
                {!loading && <ArrowUp className="size-4" />}
              </Button>
            </motion.div>
          </form>
          <p className="mt-2 text-center text-[11px] text-slate-600">Enter to send · Shift+Enter for a new line</p>
        </div>
      </motion.section>
    </motion.div>
  );
};
