import React, { useEffect, useRef, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { Bot, Send } from 'lucide-react';
import type { ScanResponse } from '../../types/scan';
import { api } from '../../services/api';
import { cn, errorMessage } from '../../lib/ui';
import { fadeUp } from '../../lib/motion';
import { Button } from '../ui/Button';
import { TypingDots } from '../ui/TypingDots';

interface QA { question: string; answer: string; source: string; failed?: boolean }

const quickQuestions = ['What specific risk was detected?', 'How should I protect my accounts?', 'Is this a zero-day phishing link?', 'Why was this risk tier assigned?'];

/** In-context Q&A about one scan; prepends the scan summary to each question (unchanged from the original flow). */
export const ScanAssistantPanel: React.FC<{ scan: ScanResponse }> = ({ scan }) => {
  const [question, setQuestion] = useState('');
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState<QA[]>([]);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => { endRef.current?.scrollIntoView({ behavior: 'smooth', block: 'nearest' }); }, [history, loading]);

  const ask = async (text?: string) => {
    const q = (text ?? question).trim();
    if (!q || loading) return;
    setLoading(true);
    setQuestion('');
    try {
      const context = `[Scan Context: Channel=${scan.channel}, Category=${scan.detected_category}, Tier=${scan.risk_tier}, Score=${scan.risk_score}/100, Text="${scan.raw_input.slice(0, 120)}"] User Question: ${q}`;
      const prior = history.filter((h) => !h.failed).flatMap((h) => [{ role: 'user', content: h.question }, { role: 'assistant', content: h.answer }]);
      const res = await api.askAssistant(context, prior);
      setHistory((h) => [...h, { question: q, answer: res.response, source: res.source }]);
    } catch (err) {
      setHistory((h) => [...h, { question: q, answer: `${errorMessage(err, 'Could not reach the assistant')}. Make sure Ollama is running on http://localhost:11434.`, source: 'Connection error', failed: true }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <motion.section variants={fadeUp} className="panel overflow-hidden">
      <header className="flex items-center gap-3 border-b border-line p-5">
        <span className="flex size-10 items-center justify-center rounded-xl border border-sky-400/30 bg-gradient-to-br from-sky-400/20 to-blue-600/10 text-sky-300">
          <Bot className="size-5" />
        </span>
        <div className="min-w-0">
          <h2 className="text-[15px] font-semibold">Ask the AI copilot about this scan</h2>
          <p className="text-[13px] text-slate-400">The scan's verdict and content are passed as context to your local Ollama model.</p>
        </div>
      </header>

      <div className="space-y-4 p-5">
        {(history.length > 0 || loading) && (
          <div className="max-h-96 space-y-4 overflow-y-auto pr-1">
            <AnimatePresence initial={false}>
              {history.map((item, i) => (
                <motion.div key={i} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="space-y-2.5">
                  <p className="ml-auto w-fit max-w-[85%] rounded-2xl rounded-br-md bg-sky-500/90 px-4 py-2.5 text-[13.5px] text-white">{item.question}</p>
                  <div className={cn('max-w-[92%] rounded-2xl rounded-bl-md border px-4 py-3', item.failed ? 'border-rose-500/30 bg-rose-500/[0.07]' : 'border-line bg-white/[0.03]')}>
                    <p className="whitespace-pre-wrap text-[13.5px] leading-relaxed text-slate-200">{item.answer}</p>
                    <p className="mt-2 font-mono text-[10.5px] text-slate-500">{item.source}</p>
                  </div>
                </motion.div>
              ))}
            </AnimatePresence>
            {loading && <TypingDots label="Thinking…" />}
            <div ref={endRef} />
          </div>
        )}

        <div className="flex flex-wrap gap-2">
          {quickQuestions.map((q) => (
            <button
              key={q}
              type="button"
              onClick={() => ask(q)}
              disabled={loading}
              className="rounded-full border border-line bg-white/[0.03] px-3 py-1.5 text-xs text-slate-300 transition hover:border-sky-400/40 hover:text-white disabled:opacity-50"
            >
              {q}
            </button>
          ))}
        </div>

        <form onSubmit={(e) => { e.preventDefault(); ask(); }} className="flex gap-2">
          <input
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask a question about this scan…"
            aria-label="Question about this scan"
            className="field h-11 flex-1 px-4"
          />
          <Button type="submit" icon={Send} loading={loading} disabled={!question.trim()} aria-label="Ask">
            <span className="hidden sm:inline">Ask</span>
          </Button>
        </form>
      </div>
    </motion.section>
  );
};
