import { useState, useRef, useEffect, useCallback } from 'react';
import { tutorAPI, streamTutorChat } from '../services/api';
import {
  Send, Bot, User, Loader2, Lightbulb, BookOpen, Sparkles,
  Copy, Check, Trash2, Brain, Target, RefreshCw,
  ChevronRight, AlertCircle, XCircle, Trophy,
  GraduationCap, Code2, Calculator, FlaskConical,
  Mic, MicOff, Download, Layers, Pencil, Dumbbell,
  Volume2, VolumeX, RotateCcw, ChevronLeft,
} from 'lucide-react';

// ═══════════════════════════════════════════════════════════════
//  MARKDOWN RENDERER  (no external lib needed)
// ═══════════════════════════════════════════════════════════════
function parseInline(text) {
  if (!text) return null;
  const parts = [];
  const regex = /(\*\*(.+?)\*\*|`([^`]+)`|\*(.+?)\*)/g;
  let lastIndex = 0;
  let key = 0;
  let match;
  while ((match = regex.exec(text)) !== null) {
    if (match.index > lastIndex) parts.push(text.slice(lastIndex, match.index));
    if (match[0].startsWith('**'))
      parts.push(<strong key={key++} className="font-semibold text-white">{match[2]}</strong>);
    else if (match[0].startsWith('`'))
      parts.push(<code key={key++} className="bg-black/50 text-emerald-300 px-1.5 py-0.5 rounded text-xs font-mono">{match[3]}</code>);
    else if (match[0].startsWith('*'))
      parts.push(<em key={key++} className="italic text-dark-300">{match[4]}</em>);
    lastIndex = match.index + match[0].length;
  }
  if (lastIndex < text.length) parts.push(text.slice(lastIndex));
  return parts.length > 0 ? parts : text;
}

function MarkdownBlock({ text, streaming }) {
  if (!text && !streaming) return null;
  const display = (text || '') + (streaming ? '▍' : '');
  const lines = display.split('\n');
  const elements = [];
  let i = 0;
  while (i < lines.length) {
    const line = lines[i];
    if (line.trimStart().startsWith('```')) {
      const lang = line.trim().slice(3).trim() || 'code';
      const codeLines = [];
      i++;
      while (i < lines.length && !lines[i].trimStart().startsWith('```')) { codeLines.push(lines[i]); i++; }
      elements.push(
        <div key={i} className="my-2 rounded-lg overflow-hidden border border-dark-600">
          <div className="bg-dark-900 px-3 py-1 flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-red-500/70" />
            <span className="w-2.5 h-2.5 rounded-full bg-yellow-500/70" />
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-500/70" />
            <span className="text-xs text-dark-400 ml-2 font-mono">{lang}</span>
          </div>
          <pre className="bg-black/60 p-3 overflow-x-auto text-xs font-mono text-emerald-300 leading-relaxed"><code>{codeLines.join('\n')}</code></pre>
        </div>
      );
    } else if (line.startsWith('# '))  { elements.push(<h1 key={i} className="text-base font-bold text-white mt-3 mb-1">{parseInline(line.slice(2))}</h1>); }
    else if (line.startsWith('## ')) { elements.push(<h2 key={i} className="text-sm font-bold text-white mt-2 mb-1">{parseInline(line.slice(3))}</h2>); }
    else if (line.startsWith('### '))  { elements.push(<h3 key={i} className="text-sm font-semibold text-primary-300 mt-2 mb-0.5">{parseInline(line.slice(4))}</h3>); }
    else if (/^[-*] /.test(line)) {
      const items = [];
      while (i < lines.length && /^[-*] /.test(lines[i])) { items.push(lines[i].slice(2)); i++; }
      elements.push(<ul key={`ul-${i}`} className="list-disc list-inside space-y-0.5 my-1 ml-1">{items.map((it, j) => <li key={j} className="text-dark-200">{parseInline(it)}</li>)}</ul>);
      continue;
    } else if (/^\d+\. /.test(line)) {
      const items = [];
      while (i < lines.length && /^\d+\. /.test(lines[i])) { items.push(lines[i].replace(/^\d+\. /, '')); i++; }
      elements.push(<ol key={`ol-${i}`} className="list-decimal list-inside space-y-0.5 my-1 ml-1">{items.map((it, j) => <li key={j} className="text-dark-200">{parseInline(it)}</li>)}</ol>);
      continue;
    } else if (/^---+$/.test(line.trim())) {
      elements.push(<hr key={i} className="border-dark-600 my-2" />);
    } else if (line.trim() === '') {
      elements.push(<div key={i} className="h-1" />);
    } else {
      elements.push(<p key={i} className="text-dark-200 leading-relaxed">{parseInline(line)}</p>);
    }
    i++;
  }
  return <div className="text-sm space-y-0.5">{elements}</div>;
}

// ═══════════════════════════════════════════════════════════════
//  FLASHCARD MODAL  — 3-D flip animation
// ═══════════════════════════════════════════════════════════════
function FlashcardModal({ data, onClose }) {
  const [idx, setIdx] = useState(0);
  const [flipped, setFlipped] = useState(false);
  const [showHint, setShowHint] = useState(false);
  const [mastered, setMastered] = useState(new Set());

  const cards = data?.cards || [];
  const card = cards[idx];
  const total = cards.length;
  const masteredCount = mastered.size;

  const next = () => { setIdx((i) => Math.min(i + 1, total - 1)); setFlipped(false); setShowHint(false); };
  const prev = () => { setIdx((i) => Math.max(i - 1, 0)); setFlipped(false); setShowHint(false); };

  const markMastered = () => {
    setMastered((m) => { const n = new Set(m); n.has(idx) ? n.delete(idx) : n.add(idx); return n; });
    setTimeout(next, 300);
  };

  if (!card) return null;

  return (
    <div className="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
      <div className="bg-dark-800 border border-dark-600 rounded-2xl w-full max-w-md shadow-2xl">
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-dark-700">
          <div className="flex items-center gap-2">
            <Layers size={17} className="text-primary-400" />
            <span className="font-semibold text-white text-sm">{data?.topic || 'Flashcards'}</span>
          </div>
          <div className="flex items-center gap-3">
            <span className="text-xs text-emerald-400">{masteredCount}/{total} mastered</span>
            <button onClick={onClose} className="text-dark-400 hover:text-white"><XCircle size={20} /></button>
          </div>
        </div>

        {/* Progress */}
        <div className="px-4 pt-3">
          <div className="flex gap-1">
            {cards.map((_, i) => (
              <div key={i} className={`flex-1 h-1 rounded-full transition-all ${
                mastered.has(i) ? 'bg-emerald-500' : i === idx ? 'bg-primary-500' : 'bg-dark-600'
              }`} />
            ))}
          </div>
          <p className="text-xs text-dark-500 mt-1">{idx + 1} of {total}</p>
        </div>

        {/* 3-D flip card */}
        <div className="p-5">
          <div
            onClick={() => setFlipped((f) => !f)}
            style={{ perspective: '1000px', cursor: 'pointer' }}
          >
            <div style={{
              position: 'relative',
              minHeight: '180px',
              transformStyle: 'preserve-3d',
              transform: flipped ? 'rotateY(180deg)' : 'rotateY(0deg)',
              transition: 'transform 0.55s cubic-bezier(0.4,0,0.2,1)',
            }}>
              {/* Front */}
              <div style={{ backfaceVisibility: 'hidden', WebkitBackfaceVisibility: 'hidden' }}
                className="absolute inset-0 bg-gradient-to-br from-primary-900/60 to-dark-700 border border-primary-700/40 rounded-xl p-5 flex flex-col items-center justify-center text-center">
                <span className="text-xs text-primary-400 mb-3 uppercase tracking-wider font-medium">Question</span>
                <p className="text-white font-medium leading-relaxed text-sm">{card.front}</p>
                <p className="text-xs text-dark-400 mt-4">Click to reveal answer</p>
              </div>
              {/* Back */}
              <div style={{ backfaceVisibility: 'hidden', WebkitBackfaceVisibility: 'hidden', transform: 'rotateY(180deg)' }}
                className="absolute inset-0 bg-gradient-to-br from-emerald-900/50 to-dark-700 border border-emerald-700/40 rounded-xl p-5 flex flex-col items-center justify-center text-center">
                <span className="text-xs text-emerald-400 mb-3 uppercase tracking-wider font-medium">Answer</span>
                <p className="text-white leading-relaxed text-sm">{card.back}</p>
                {showHint && card.hint && (
                  <p className="text-xs text-yellow-400 mt-3 italic">💡 {card.hint}</p>
                )}
              </div>
            </div>
          </div>

          {/* Actions */}
          <div className="flex items-center justify-between mt-4 gap-2">
            <button onClick={prev} disabled={idx === 0}
              className="p-2 rounded-lg bg-dark-700 border border-dark-600 text-dark-400 hover:text-white disabled:opacity-30 transition-colors">
              <ChevronLeft size={16} />
            </button>

            <div className="flex gap-2 flex-1 justify-center">
              {flipped && card.hint && !showHint && (
                <button onClick={() => setShowHint(true)}
                  className="px-3 py-1.5 rounded-lg bg-yellow-900/40 border border-yellow-700/40 text-yellow-400 text-xs hover:bg-yellow-900/60 transition-colors">
                  💡 Hint
                </button>
              )}
              <button onClick={markMastered}
                className={`px-4 py-1.5 rounded-lg text-xs font-medium transition-colors ${
                  mastered.has(idx)
                    ? 'bg-emerald-700 text-white border border-emerald-600'
                    : 'bg-dark-700 border border-dark-600 text-dark-300 hover:border-emerald-600 hover:text-emerald-400'
                }`}>
                {mastered.has(idx) ? '✓ Mastered' : 'Mark Mastered'}
              </button>
            </div>

            <button onClick={next} disabled={idx === total - 1}
              className="p-2 rounded-lg bg-dark-700 border border-dark-600 text-dark-400 hover:text-white disabled:opacity-30 transition-colors">
              <ChevronRight size={16} />
            </button>
          </div>

          {/* Done */}
          {masteredCount === total && (
            <div className="mt-3 text-center text-sm text-emerald-400 font-medium animate-pulse">
              🎉 You mastered all {total} cards!
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

// ═══════════════════════════════════════════════════════════════
//  QUIZ PANEL  — interactive MCQ
// ═══════════════════════════════════════════════════════════════
function QuizPanel({ quiz, onClose }) {
  const [current, setCurrent] = useState(0);
  const [selected, setSelected] = useState(null);
  const [revealed, setRevealed] = useState(false);
  const [score, setScore] = useState(0);
  const [finished, setFinished] = useState(false);

  const questions = quiz?.questions || [];
  const q = questions[current];

  const handleReveal = () => {
    if (!selected) return;
    setRevealed(true);
    if (selected === q.correct) setScore((s) => s + 1);
  };

  const handleNext = () => {
    if (current + 1 >= questions.length) setFinished(true);
    else { setCurrent((c) => c + 1); setSelected(null); setRevealed(false); }
  };

  const pct = Math.round((score / questions.length) * 100);
  const grade = pct >= 90 ? { label: 'Excellent! 🌟', color: 'text-emerald-400' }
    : pct >= 70 ? { label: 'Good job! 👏', color: 'text-yellow-400' }
    : { label: 'Keep practising! 💪', color: 'text-red-400' };

  return (
    <div className="fixed inset-0 bg-black/75 backdrop-blur-sm z-50 flex items-center justify-center p-4">
      <div className="bg-dark-800 border border-dark-600 rounded-2xl w-full max-w-lg shadow-2xl">
        <div className="flex items-center justify-between p-4 border-b border-dark-700">
          <div className="flex items-center gap-2">
            <Brain size={17} className="text-purple-400" />
            <span className="font-semibold text-white text-sm">{quiz?.topic}</span>
            <span className="text-xs text-dark-400 bg-dark-700 px-2 py-0.5 rounded-full">{quiz?.difficulty}</span>
          </div>
          <button onClick={onClose} className="text-dark-400 hover:text-white"><XCircle size={20} /></button>
        </div>

        <div className="p-5">
          {finished ? (
            <div className="text-center py-4">
              <Trophy size={48} className="mx-auto text-yellow-400 mb-3" />
              <p className="text-3xl font-bold text-white mb-1">{score} / {questions.length}</p>
              <p className={`text-lg font-semibold mb-4 ${grade.color}`}>{grade.label}</p>
              <div className="w-full bg-dark-700 rounded-full h-2.5 mb-6">
                <div className={`h-2.5 rounded-full transition-all duration-700 ${pct >= 70 ? 'bg-emerald-500' : 'bg-red-500'}`} style={{ width: `${pct}%` }} />
              </div>
              <button onClick={onClose} className="px-5 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-xl text-sm font-medium transition-colors">Close</button>
            </div>
          ) : (
            <>
              <div className="flex items-center gap-2 mb-4">
                <div className="flex-1 bg-dark-700 rounded-full h-1.5">
                  <div className="h-1.5 rounded-full bg-primary-500 transition-all duration-300" style={{ width: `${(current / questions.length) * 100}%` }} />
                </div>
                <span className="text-xs text-dark-400 shrink-0">{current + 1}/{questions.length}</span>
              </div>
              <p className="text-sm font-medium text-white mb-4 leading-relaxed">{q.question}</p>
              <div className="space-y-2 mb-5">
                {(q.options || []).map((opt) => {
                  const letter = opt.charAt(0);
                  const isSelected = selected === letter;
                  const isCorrect = q.correct === letter;
                  let style = 'border-dark-600 bg-dark-700/60 text-dark-200 hover:border-primary-500 hover:text-white cursor-pointer';
                  if (revealed) {
                    if (isCorrect) style = 'border-emerald-500 bg-emerald-900/30 text-emerald-300 cursor-default';
                    else if (isSelected) style = 'border-red-500 bg-red-900/30 text-red-300 cursor-default';
                    else style = 'border-dark-700 bg-dark-800 text-dark-600 cursor-default';
                  } else if (isSelected) {
                    style = 'border-primary-500 bg-primary-900/30 text-white cursor-pointer';
                  }
                  return (
                    <button key={letter} onClick={() => !revealed && setSelected(letter)}
                      className={`w-full text-left px-4 py-2.5 rounded-xl border text-sm transition-all ${style}`}>
                      <span className="font-medium mr-2">{letter})</span>{opt.slice(3)}
                    </button>
                  );
                })}
              </div>
              {revealed && q.explanation && (
                <div className="bg-dark-900 border border-dark-600 rounded-xl p-3 mb-4 text-xs text-dark-300">
                  <span className="font-semibold text-white">Explanation: </span>{q.explanation}
                </div>
              )}
              <div className="flex gap-2">
                {!revealed ? (
                  <button onClick={handleReveal} disabled={!selected}
                    className="flex-1 py-2 bg-primary-600 hover:bg-primary-700 disabled:opacity-40 text-white rounded-xl text-sm font-medium transition-colors">
                    Check Answer
                  </button>
                ) : (
                  <button onClick={handleNext}
                    className="flex-1 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-xl text-sm font-medium flex items-center justify-center gap-1.5 transition-colors">
                    {current + 1 >= questions.length ? 'See Results' : 'Next'} <ChevronRight size={15} />
                  </button>
                )}
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}

// ═══════════════════════════════════════════════════════════════
//  PRACTICE PROBLEMS PANEL
// ═══════════════════════════════════════════════════════════════
function PracticePanel({ data, onClose }) {
  const [revealed, setRevealed] = useState({});
  const [hintShown, setHintShown] = useState({});
  const problems = data?.problems || [];

  return (
    <div className="fixed inset-0 bg-black/75 backdrop-blur-sm z-50 flex items-center justify-center p-4">
      <div className="bg-dark-800 border border-dark-600 rounded-2xl w-full max-w-2xl shadow-2xl max-h-[85vh] flex flex-col">
        <div className="flex items-center justify-between p-4 border-b border-dark-700 shrink-0">
          <div className="flex items-center gap-2">
            <Dumbbell size={17} className="text-orange-400" />
            <span className="font-semibold text-white text-sm">{data?.topic} — Practice Problems</span>
          </div>
          <button onClick={onClose} className="text-dark-400 hover:text-white"><XCircle size={20} /></button>
        </div>
        <div className="overflow-y-auto p-4 space-y-4">
          {problems.map((p) => (
            <div key={p.id} className="bg-dark-700/60 border border-dark-600 rounded-xl p-4">
              <div className="flex items-start gap-2 mb-3">
                <span className="w-6 h-6 rounded-full bg-primary-600 flex items-center justify-center text-xs font-bold text-white shrink-0 mt-0.5">{p.id}</span>
                <div>
                  <p className="text-sm text-white font-medium leading-relaxed">{p.problem}</p>
                  {p.key_concept && <span className="inline-block mt-1 text-xs bg-dark-600 text-dark-300 px-2 py-0.5 rounded-full">{p.key_concept}</span>}
                </div>
              </div>
              <div className="flex gap-2">
                {!hintShown[p.id] ? (
                  <button onClick={() => setHintShown((h) => ({ ...h, [p.id]: true }))}
                    className="text-xs px-3 py-1.5 rounded-lg bg-yellow-900/30 border border-yellow-700/40 text-yellow-400 hover:bg-yellow-900/50 transition-colors">
                    💡 Show Hint
                  </button>
                ) : (
                  <div className="flex-1 text-xs text-yellow-300 bg-yellow-900/20 border border-yellow-800/30 rounded-lg px-3 py-1.5">
                    {p.hint}
                  </div>
                )}
                {!revealed[p.id] ? (
                  <button onClick={() => setRevealed((r) => ({ ...r, [p.id]: true }))}
                    className="text-xs px-3 py-1.5 rounded-lg bg-emerald-900/30 border border-emerald-700/40 text-emerald-400 hover:bg-emerald-900/50 transition-colors ml-auto">
                    Show Solution
                  </button>
                ) : (
                  <div className="flex-1 text-xs bg-emerald-900/20 border border-emerald-800/30 rounded-xl p-3">
                    <p className="text-emerald-300 font-medium mb-1">Solution:</p>
                    <p className="text-dark-200 whitespace-pre-wrap">{p.solution}</p>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

// ═══════════════════════════════════════════════════════════════
//  MESSAGE BUBBLE
// ═══════════════════════════════════════════════════════════════
function Message({ msg, onCopy, copied, onFlashcards, flashcardLoading }) {
  const isUser = msg.role === 'user';
  return (
    <div className={`group flex gap-3 ${isUser ? 'justify-end' : ''}`}>
      {!isUser && (
        <div className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 mt-0.5 ${
          msg.isError ? 'bg-red-700/70' : 'bg-gradient-to-br from-primary-500 to-primary-700'
        }`}>
          {msg.isError ? <AlertCircle size={14} className="text-white" /> : <Bot size={15} className="text-white" />}
        </div>
      )}

      <div className="relative max-w-[78%]">
        <div className={`px-4 py-3 rounded-2xl ${
          isUser
            ? 'bg-primary-600 text-white rounded-br-sm'
            : msg.isError
            ? 'bg-red-900/30 border border-red-700/40 text-red-300 rounded-bl-sm'
            : 'bg-dark-700/80 rounded-bl-sm'
        }`}>
          {isUser
            ? <p className="text-sm leading-relaxed whitespace-pre-wrap">{msg.content}</p>
            : <MarkdownBlock text={msg.content} streaming={msg.streaming} />}
        </div>

        {/* Action bar on assistant messages */}
        {!isUser && !msg.isError && !msg.streaming && msg.content && (
          <div className="flex items-center gap-1 mt-1 opacity-0 group-hover:opacity-100 transition-opacity">
            <button onClick={() => onCopy(msg.content)}
              className="flex items-center gap-1 text-[11px] text-dark-400 hover:text-dark-200 px-2 py-0.5 rounded hover:bg-dark-700/50">
              {copied ? <><Check size={10} /> Copied</> : <><Copy size={10} /> Copy</>}
            </button>
            <button onClick={() => onFlashcards(msg.content)}
              disabled={flashcardLoading}
              className="flex items-center gap-1 text-[11px] text-dark-400 hover:text-primary-400 px-2 py-0.5 rounded hover:bg-dark-700/50 disabled:opacity-40">
              {flashcardLoading ? <Loader2 size={10} className="animate-spin" /> : <Layers size={10} />}
              Flashcards
            </button>
          </div>
        )}

        {msg.time && (
          <p className={`text-[10px] mt-0.5 ${isUser ? 'text-right text-primary-300/60' : 'text-dark-600'}`}>
            {msg.time}
          </p>
        )}
      </div>

      {isUser && (
        <div className="w-8 h-8 rounded-full bg-dark-600 flex items-center justify-center shrink-0 mt-0.5">
          <User size={15} className="text-dark-300" />
        </div>
      )}
    </div>
  );
}

// ═══════════════════════════════════════════════════════════════
//  TYPING DOTS
// ═══════════════════════════════════════════════════════════════
function ThinkingDots() {
  return (
    <div className="flex gap-3 items-end">
      <div className="w-8 h-8 rounded-full bg-gradient-to-br from-primary-500 to-primary-700 flex items-center justify-center shrink-0">
        <Bot size={15} className="text-white" />
      </div>
      <div className="bg-dark-700/80 px-4 py-3 rounded-2xl rounded-bl-sm">
        <div className="flex gap-1.5 items-center h-4">
          {[0, 1, 2].map((n) => (
            <span key={n} className="w-1.5 h-1.5 rounded-full bg-primary-400 animate-bounce"
              style={{ animationDelay: `${n * 150}ms` }} />
          ))}
        </div>
      </div>
    </div>
  );
}

// ═══════════════════════════════════════════════════════════════
//  CONSTANTS
// ═══════════════════════════════════════════════════════════════
const MODES = [
  { id: 'chat',     label: 'Chat',         icon: Sparkles,  color: 'text-primary-400', placeholder: 'Ask anything… (Ctrl+Enter to send)',              hint: 'General conversation & Q&A with full context memory' },
  { id: 'explain',  label: 'Explain',      icon: Lightbulb, color: 'text-yellow-400',  placeholder: 'Enter a concept to explain (e.g. "recursion")…',  hint: 'Structured explanation: definition, why it matters, example' },
  { id: 'steps',    label: 'Step-by-Step', icon: BookOpen,  color: 'text-emerald-400', placeholder: 'Describe the problem to solve step-by-step…',       hint: 'Full worked solution with every step shown' },
  { id: 'feedback', label: 'Feedback',     icon: Target,    color: 'text-orange-400',  placeholder: feedbackPlaceholder,                                 hint: 'Paste a problem → your answer → get detailed feedback' },
  { id: 'quiz',     label: 'Quiz Me',      icon: Brain,     color: 'text-purple-400',  placeholder: 'Enter a topic (e.g. "Calculus", "World War II")…',  hint: 'Generate an interactive 5-question MCQ quiz' },
  { id: 'feynman',  label: 'Teach Me',     icon: Pencil,    color: 'text-pink-400',    placeholder: 'Concept to explain, then type your explanation…',   hint: '🧠 Feynman Technique: you explain, AI scores your understanding' },
  { id: 'practice', label: 'Practice',     icon: Dumbbell,  color: 'text-red-400',     placeholder: 'Enter a topic for practice problems…',              hint: 'Get 3 practice problems with hints and worked solutions' },
];

function feedbackPlaceholder() { return 'Paste a problem + your answer…'; }
// fix: placeholder can't be a fn in object literal, patch below

const QUICK_ACTIONS = [
  { label: "Explain Newton's Laws",    icon: FlaskConical, mode: 'explain',  text: "Newton's Laws of Motion" },
  { label: 'Solve: x² - 5x + 6 = 0',  icon: Calculator,   mode: 'steps',    text: 'Solve: x² - 5x + 6 = 0' },
  { label: 'What is recursion?',        icon: Code2,        mode: 'explain',  text: 'Recursion in programming' },
  { label: 'Quiz: Photosynthesis',      icon: Brain,        mode: 'quiz',     text: 'Photosynthesis' },
  { label: 'Practice: Derivatives',    icon: Dumbbell,     mode: 'practice', text: 'Derivatives in Calculus' },
  { label: 'Explain Supply & Demand',  icon: GraduationCap,mode: 'explain',  text: 'Supply and demand in economics' },
];

const SUBJECTS = ['General', 'Mathematics', 'Physics', 'Chemistry', 'Biology',
  'Computer Science', 'History', 'Literature', 'Economics', 'Psychology'];

const VOICE_SUPPORTED = typeof window !== 'undefined' &&
  ('SpeechRecognition' in window || 'webkitSpeechRecognition' in window);

// ═══════════════════════════════════════════════════════════════
//  MAIN PAGE
// ═══════════════════════════════════════════════════════════════
export default function AITutorPage() {
  const [messages, setMessages] = useState([{
    role: 'assistant',
    content: "Hi! I'm **StudyAI** 👋\n\nI can **explain concepts**, **solve problems step-by-step**, **quiz you**, **generate flashcards**, and even **evaluate your understanding** using the Feynman Technique.\n\nWhat would you like to learn today?",
    time: ts(),
  }]);
  const [input, setInput]           = useState('');
  const [subject, setSubject]       = useState('');
  const [mode, setMode]             = useState('chat');
  const [loading, setLoading]       = useState(false);
  const [copiedKey, setCopiedKey]   = useState(null);
  const [quizData, setQuizData]     = useState(null);
  const [flashcardData, setFlashcardData] = useState(null);
  const [practiceData, setPracticeData]   = useState(null);
  const [flashcardLoading, setFlashcardLoading] = useState(false);
  const [sessionCount, setSessionCount] = useState(0);
  // Feedback 2-step
  const [fbStep, setFbStep]         = useState(0);
  const [fbProblem, setFbProblem]   = useState('');
  // Feynman topic capture
  const [feynmanTopic, setFeynmanTopic] = useState('');
  const [feynmanStep, setFeynmanStep]   = useState(0); // 0=topic, 1=explanation
  // Voice
  const [isListening, setIsListening] = useState(false);
  const [ttsEnabled, setTtsEnabled]   = useState(false);
  const recognitionRef = useRef(null);

  const endRef      = useRef(null);
  const textareaRef = useRef(null);
  const streamingIdRef = useRef(null); // tracks which msg is being streamed

  const currentMode = MODES.find((m) => m.id === mode) || MODES[0];

  // Placeholder text respects feedback & feynman step
  const placeholder = (() => {
    if (mode === 'feedback') {
      return fbStep === 0
        ? 'Type or paste the problem / question…'
        : 'Now type your answer to get feedback…';
    }
    if (mode === 'feynman') {
      return feynmanStep === 0
        ? 'Enter the concept you want to test yourself on…'
        : `Explain "${feynmanTopic}" in your own words…`;
    }
    return currentMode.placeholder;
  })();

  // Auto-scroll
  useEffect(() => { endRef.current?.scrollIntoView({ behavior: 'smooth' }); }, [messages, loading]);

  // Auto-resize textarea
  useEffect(() => {
    const ta = textareaRef.current;
    if (!ta) return;
    ta.style.height = 'auto';
    ta.style.height = `${Math.min(ta.scrollHeight, 160)}px`;
  }, [input]);

  function ts() {
    return new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  }

  const addMsg = (role, content, extra = {}) =>
    setMessages((prev) => [...prev, { role, content, time: ts(), ...extra }]);

  // ── Copy ──────────────────────────────────────────────────────
  const handleCopy = useCallback((text) => {
    navigator.clipboard.writeText(text).catch(() => {});
    setCopiedKey(text.slice(0, 30));
    setTimeout(() => setCopiedKey(null), 2000);
  }, []);

  // ── Flashcard generation ──────────────────────────────────────
  const handleFlashcards = useCallback(async (content) => {
    setFlashcardLoading(true);
    try {
      const res = await tutorAPI.generateFlashcards({ content, topic: subject || '' });
      setFlashcardData(res.data.flashcards);
    } catch {
      addMsg('assistant', 'Could not generate flashcards — try again.', { isError: true });
    } finally {
      setFlashcardLoading(false);
    }
  }, [subject]);

  // ── Clear chat ────────────────────────────────────────────────
  const clearChat = () => {
    setMessages([{ role: 'assistant', content: 'Chat cleared! What would you like to explore?', time: ts() }]);
    setSessionCount(0); setFbStep(0); setFbProblem('');
    setFeynmanStep(0); setFeynmanTopic('');
  };

  // ── Export notes ──────────────────────────────────────────────
  const exportNotes = () => {
    const header = `# StudyMasteryAI — Session Notes\n**Date:** ${new Date().toLocaleDateString()}\n**Subject:** ${subject || 'General'}\n\n---\n\n`;
    const body = messages.filter((m) => !m.isError)
      .map((m) => `**${m.role === 'user' ? '🧑 You' : '🤖 StudyAI'}** _(${m.time || ''})_\n\n${m.content}`)
      .join('\n\n---\n\n');
    const blob = new Blob([header + body], { type: 'text/markdown' });
    const url  = URL.createObjectURL(blob);
    const a    = document.createElement('a');
    a.href = url; a.download = `study-notes-${Date.now()}.md`; a.click();
    URL.revokeObjectURL(url);
  };

  // ── Voice input ───────────────────────────────────────────────
  const toggleVoice = () => {
    if (!VOICE_SUPPORTED) {
      addMsg('assistant', '**Voice input** is not supported in your browser. Please use Chrome or Edge.', { isError: true });
      return;
    }
    if (isListening) {
      recognitionRef.current?.stop();
      setIsListening(false);
      return;
    }
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    const rec = new SR();
    rec.continuous = false; rec.interimResults = true; rec.lang = 'en-US';
    rec.onstart  = () => setIsListening(true);
    rec.onend    = () => setIsListening(false);
    rec.onerror  = () => setIsListening(false);
    rec.onresult = (e) => {
      const t = Array.from(e.results).map((r) => r[0].transcript).join('');
      setInput(t);
    };
    rec.start();
    recognitionRef.current = rec;
  };

  // ── TTS speak ────────────────────────────────────────────────
  const speakText = (text) => {
    if (!ttsEnabled || !window.speechSynthesis) return;
    window.speechSynthesis.cancel();
    const utt = new SpeechSynthesisUtterance(text.replace(/[*_`#]/g, ''));
    utt.rate = 1; utt.pitch = 1;
    window.speechSynthesis.speak(utt);
  };

  // ── Quick action chip ─────────────────────────────────────────
  const handleQuickAction = (action) => {
    setMode(action.mode); setInput(action.text);
    setFbStep(0); setFbProblem('');
    setFeynmanStep(0); setFeynmanTopic('');
    setTimeout(() => textareaRef.current?.focus(), 50);
  };

  // ── Mode switch ───────────────────────────────────────────────
  const switchMode = (id) => {
    setMode(id); setFbStep(0); setFbProblem('');
    setFeynmanStep(0); setFeynmanTopic('');
  };

  // ── Regenerate ────────────────────────────────────────────────
  const handleRegenerate = async () => {
    if (loading) return;
    setMessages((prev) => {
      const idx = [...prev].reverse().findIndex((m) => m.role === 'assistant');
      if (idx === -1) return prev;
      return prev.filter((_, i) => i !== prev.length - 1 - idx);
    });
    setLoading(true);
    const history = messages.filter((m) => !m.isError).map(({ role, content }) => ({ role, content }));
    try {
      await runStream(history, subject);
    } finally {
      setLoading(false);
    }
  };

  // ── Streaming helper ──────────────────────────────────────────
  const runStream = async (history, subj) => {
    // Add placeholder streaming message
    const msgId = Date.now();
    streamingIdRef.current = msgId;
    setMessages((prev) => [...prev, { id: msgId, role: 'assistant', content: '', time: ts(), streaming: true }]);

    return new Promise((resolve) => {
      streamTutorChat({
        messages: history,
        subject: subj || null,
        onToken: (tok) => {
          setMessages((prev) =>
            prev.map((m) =>
              m.id === msgId ? { ...m, content: m.content + tok } : m
            )
          );
        },
        onDone: () => {
          setMessages((prev) => {
            const updated = prev.map((m) => m.id === msgId ? { ...m, streaming: false } : m);
            const final = updated.find((m) => m.id === msgId);
            if (final) speakText(final.content);
            return updated;
          });
          resolve();
        },
        onError: (err) => {
          setMessages((prev) =>
            prev.map((m) =>
              m.id === msgId
                ? { ...m, content: getErrMsg(err), streaming: false, isError: true }
                : m
            )
          );
          resolve();
        },
      });
    });
  };

  // ── Submit ────────────────────────────────────────────────────
  const handleSubmit = async (e) => {
    e?.preventDefault();
    const text = input.trim();
    if (!text || loading) return;
    setInput('');
    setLoading(true);
    setSessionCount((n) => n + 1);

    // ─ QUIZ ─
    if (mode === 'quiz') {
      addMsg('user', `Quiz me on: ${text}`);
      try {
        const res = await tutorAPI.generateQuiz({ topic: text, difficulty: 'medium', num_questions: 5 });
        addMsg('assistant', `Here's your **${text}** quiz — 5 questions ready! 🎯`);
        setQuizData(res.data.quiz);
      } catch (err) {
        addMsg('assistant', `Couldn't generate quiz. ${getErrMsg(err)}`, { isError: true });
      } finally { setLoading(false); }
      return;
    }

    // ─ PRACTICE PROBLEMS ─
    if (mode === 'practice') {
      addMsg('user', `Practice problems: ${text}`);
      try {
        const res = await tutorAPI.practice({ topic: text, difficulty: 'medium', count: 3 });
        addMsg('assistant', `Here are **3 practice problems** on **${text}**. Try them before revealing solutions! 💪`);
        setPracticeData({ ...res.data.problems, topic: text });
      } catch (err) {
        addMsg('assistant', `Couldn't generate problems. ${getErrMsg(err)}`, { isError: true });
      } finally { setLoading(false); }
      return;
    }

    // ─ FEEDBACK (2-step) ─
    if (mode === 'feedback') {
      if (fbStep === 0) {
        setFbProblem(text); setFbStep(1);
        addMsg('user', text);
        addMsg('assistant', "Got it! Now type **your answer** to this problem — I'll give you detailed feedback.");
        setLoading(false);
        return;
      } else {
        addMsg('user', text); setFbStep(0);
        try {
          const res = await tutorAPI.getFeedback({ problem: fbProblem, student_answer: text });
          const reply = res.data.response;
          addMsg('assistant', reply);
          speakText(reply);
        } catch (err) {
          addMsg('assistant', `Feedback failed. ${getErrMsg(err)}`, { isError: true });
        } finally { setLoading(false); setFbProblem(''); }
        return;
      }
    }

    // ─ FEYNMAN (2-step) ─
    if (mode === 'feynman') {
      if (feynmanStep === 0) {
        setFeynmanTopic(text); setFeynmanStep(1);
        addMsg('user', text);
        addMsg('assistant', `Great! Now explain **"${text}"** in your own words as if teaching someone new. I'll score your understanding.`);
        setLoading(false);
        return;
      } else {
        addMsg('user', text); setFeynmanStep(0);
        try {
          const res = await tutorAPI.teachMe({ topic: feynmanTopic, explanation: text });
          const reply = res.data.response;
          addMsg('assistant', reply);
          speakText(reply);
        } catch (err) {
          addMsg('assistant', `Evaluation failed. ${getErrMsg(err)}`, { isError: true });
        } finally { setLoading(false); setFeynmanTopic(''); }
        return;
      }
    }

    // ─ EXPLAIN ─
    if (mode === 'explain') {
      addMsg('user', text);
      try {
        const res = await tutorAPI.explain({ concept: text, level: 'intermediate' });
        const reply = res.data.response;
        addMsg('assistant', reply);
        speakText(reply);
      } catch (err) {
        addMsg('assistant', `Explanation failed. ${getErrMsg(err)}`, { isError: true });
      } finally { setLoading(false); }
      return;
    }

    // ─ STEP-BY-STEP ─
    if (mode === 'steps') {
      addMsg('user', text);
      try {
        const res = await tutorAPI.stepByStep({ problem: text, concept: subject || 'general' });
        const reply = res.data.response;
        addMsg('assistant', reply);
        speakText(reply);
      } catch (err) {
        addMsg('assistant', `Step-by-step failed. ${getErrMsg(err)}`, { isError: true });
      } finally { setLoading(false); }
      return;
    }

    // ─ CHAT (streaming) ─
    const userMsg = { role: 'user', content: text, time: ts() };
    setMessages((prev) => [...prev, userMsg]);
    const history = [...messages, userMsg]
      .filter((m) => !m.isError)
      .map(({ role, content }) => ({ role, content }));

    try {
      await runStream(history, subject);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') { e.preventDefault(); handleSubmit(); }
  };

  function getErrMsg(err) {
    if (err?.code === 'ECONNABORTED' || err?.message?.includes('timeout'))
      return '(Request timed out — Ollama may be busy.)';
    const d = err?.response?.data?.detail || err?.message || '';
    if (d.includes('Cannot connect to Ollama') || d.includes('connect'))
      return '(Cannot reach Ollama. Make sure it is running.)';
    return d ? `(${d})` : '';
  }

  const isEmpty = messages.length <= 1;

  // ── RENDER ────────────────────────────────────────────────────
  return (
    <div className="animate-fade-in-up h-[calc(100vh-7rem)] flex flex-col gap-3">

      {/* ── Header ── */}
      <div className="flex items-center justify-between flex-wrap gap-2">
        <div>
          <h1 className="text-2xl font-bold text-white flex items-center gap-2">
            <Bot size={24} className="text-primary-400" />
            AI Tutor
            <span className="flex items-center gap-1.5 text-xs font-normal bg-emerald-900/40 border border-emerald-700/40 text-emerald-400 px-2.5 py-0.5 rounded-full ml-1">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
              Online
            </span>
          </h1>
          <p className="text-dark-400 text-sm mt-0.5">
            {sessionCount > 0
              ? `${sessionCount} exchange${sessionCount !== 1 ? 's' : ''} this session`
              : 'Your 24/7 personal learning assistant'}
          </p>
        </div>

        <div className="flex items-center gap-2">
          {/* Subject */}
          <select value={subject} onChange={(e) => setSubject(e.target.value)}
            className="text-xs bg-dark-800 border border-dark-600 text-dark-300 rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-primary-500">
            {SUBJECTS.map((s) => <option key={s} value={s === 'General' ? '' : s}>{s}</option>)}
          </select>

          {/* TTS toggle */}
          <button onClick={() => setTtsEnabled((v) => !v)} title="Toggle read-aloud"
            className={`p-2 rounded-lg border transition-colors ${ttsEnabled ? 'bg-primary-600 border-primary-500 text-white' : 'bg-dark-800 border-dark-700 text-dark-400 hover:text-white'}`}>
            {ttsEnabled ? <Volume2 size={15} /> : <VolumeX size={15} />}
          </button>

          {/* Export */}
          <button onClick={exportNotes} title="Export session notes as Markdown"
            className="p-2 bg-dark-800 border border-dark-700 text-dark-400 hover:text-emerald-400 rounded-lg transition-colors">
            <Download size={15} />
          </button>

          {/* Regenerate */}
          <button onClick={handleRegenerate} disabled={loading || messages.length < 2} title="Regenerate last response"
            className="p-2 bg-dark-800 border border-dark-700 text-dark-400 hover:text-white rounded-lg transition-colors disabled:opacity-30">
            <RefreshCw size={15} />
          </button>

          {/* Clear */}
          <button onClick={clearChat} title="Clear chat"
            className="p-2 bg-dark-800 border border-dark-700 text-dark-400 hover:text-red-400 rounded-lg transition-colors">
            <Trash2 size={15} />
          </button>
        </div>
      </div>

      {/* ── Mode tabs ── */}
      <div className="flex gap-1.5 overflow-x-auto pb-0.5 scrollbar-hide">
        {MODES.map(({ id, label, icon: Icon, color }) => (
          <button key={id} onClick={() => switchMode(id)} title={MODES.find((m) => m.id === id)?.hint}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium whitespace-nowrap transition-all ${
              mode === id
                ? 'bg-primary-600 text-white shadow-lg shadow-primary-900/30'
                : 'bg-dark-800 border border-dark-700 text-dark-400 hover:text-white hover:border-dark-500'
            }`}>
            <Icon size={13} className={mode === id ? 'text-white' : color} />
            {label}
          </button>
        ))}
      </div>

      {/* ── Chat window ── */}
      <div className="flex-1 bg-dark-800 rounded-2xl border border-dark-700 overflow-hidden flex flex-col min-h-0">

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4 space-y-5">

          {/* Empty state */}
          {isEmpty && (
            <div className="pt-3">
              <p className="text-center text-dark-400 text-sm mb-4">Choose a quick action below, or type your own question</p>
              <div className="grid grid-cols-2 gap-2">
                {QUICK_ACTIONS.map((action) => (
                  <button key={action.label} onClick={() => handleQuickAction(action)}
                    className="flex items-center gap-2.5 p-3 rounded-xl bg-dark-700/50 border border-dark-600 hover:border-primary-500/60 hover:bg-dark-700 text-left transition-all group">
                    <action.icon size={15} className="text-primary-400 shrink-0" />
                    <span className="text-sm text-dark-300 group-hover:text-white transition-colors leading-snug">{action.label}</span>
                    <ChevronRight size={12} className="ml-auto text-dark-600 group-hover:text-dark-400 shrink-0" />
                  </button>
                ))}
              </div>

              {/* Feature highlights */}
              <div className="mt-5 grid grid-cols-3 gap-2">
                {[
                  { icon: Layers,  label: 'Auto Flashcards', desc: 'Hover any reply' },
                  { icon: Pencil,  label: 'Feynman Test',    desc: '"Teach Me" tab' },
                  { icon: Download,label: 'Export Notes',    desc: 'Header button' },
                ].map((f) => (
                  <div key={f.label} className="flex flex-col items-center text-center p-3 rounded-xl bg-dark-700/30 border border-dark-700">
                    <f.icon size={18} className="text-primary-400 mb-1.5" />
                    <p className="text-xs font-medium text-dark-200">{f.label}</p>
                    <p className="text-[10px] text-dark-500 mt-0.5">{f.desc}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Messages */}
          {messages.map((msg, i) => (
            <Message key={i} msg={msg}
              onCopy={handleCopy}
              copied={copiedKey === msg.content?.slice(0, 30)}
              onFlashcards={handleFlashcards}
              flashcardLoading={flashcardLoading}
            />
          ))}

          {/* Context hints */}
          {mode === 'feedback' && fbStep === 1 && !loading && (
            <div className="flex items-center gap-2 text-xs text-orange-300 bg-orange-900/20 border border-orange-800/30 rounded-xl px-3 py-2">
              <Target size={12} /> Step 2: Now type your answer to the problem above
            </div>
          )}
          {mode === 'feynman' && feynmanStep === 1 && !loading && (
            <div className="flex items-center gap-2 text-xs text-pink-300 bg-pink-900/20 border border-pink-800/30 rounded-xl px-3 py-2">
              <Pencil size={12} /> Explain <strong className="mx-1">"{feynmanTopic}"</strong> in your own words — AI will score you
            </div>
          )}

          {/* Loading */}
          {loading && <ThinkingDots />}

          {/* Quiz/Practice launch buttons */}
          {quizData && !loading && (
            <div className="flex justify-center pt-1">
              <button onClick={() => setQuizData(quizData)}
                className="flex items-center gap-2 px-5 py-2.5 bg-purple-600 hover:bg-purple-700 text-white rounded-xl text-sm font-medium transition-colors shadow-lg">
                <Brain size={15} /> Start Quiz ({quizData.questions?.length || 0} questions)
              </button>
            </div>
          )}
          {practiceData && !loading && (
            <div className="flex justify-center pt-1">
              <button onClick={() => setPracticeData(practiceData)}
                className="flex items-center gap-2 px-5 py-2.5 bg-orange-600 hover:bg-orange-700 text-white rounded-xl text-sm font-medium transition-colors shadow-lg">
                <Dumbbell size={15} /> Open Practice Problems
              </button>
            </div>
          )}

          <div ref={endRef} />
        </div>

        {/* ── Input area ── */}
        <div className="border-t border-dark-700 p-3">
          <div className="flex items-center gap-1.5 mb-2">
            <currentMode.icon size={11} className={currentMode.color} />
            <span className="text-xs text-dark-500">{currentMode.hint}</span>
            <span className="ml-auto text-xs text-dark-600">Ctrl+Enter to send</span>
          </div>

          <form onSubmit={handleSubmit} className="flex gap-2 items-end">
            <div className="flex-1 relative">
              <textarea
                ref={textareaRef}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder={placeholder}
                rows={1}
                disabled={loading}
                className="w-full resize-none rounded-xl bg-dark-700 border border-dark-600 text-white
                           placeholder-dark-500 text-sm px-4 py-2.5 min-h-[44px] max-h-[160px]
                           focus:outline-none focus:border-primary-500 transition-colors disabled:opacity-50
                           leading-relaxed pr-12"
              />
              {/* Voice button inside textarea */}
              {VOICE_SUPPORTED && (
                <button type="button" onClick={toggleVoice}
                  className={`absolute right-3 bottom-2.5 p-1 rounded-lg transition-colors ${
                    isListening ? 'text-red-400 animate-pulse' : 'text-dark-500 hover:text-primary-400'
                  }`}>
                  {isListening ? <MicOff size={16} /> : <Mic size={16} />}
                </button>
              )}
            </div>

            <button type="submit" disabled={loading || !input.trim()}
              className="bg-primary-600 hover:bg-primary-700 disabled:opacity-40 disabled:cursor-not-allowed
                         text-white p-3 rounded-xl transition-all shrink-0 self-end">
              {loading ? <Loader2 size={18} className="animate-spin" /> : <Send size={18} />}
            </button>
          </form>

          {/* Listening indicator */}
          {isListening && (
            <div className="flex items-center gap-1.5 mt-2 text-xs text-red-400">
              <span className="w-1.5 h-1.5 rounded-full bg-red-400 animate-ping" />
              Listening… speak now
            </div>
          )}
        </div>
      </div>

      {/* ── Modals ── */}
      {quizData    && <QuizPanel      quiz={quizData}         onClose={() => setQuizData(null)} />}
      {flashcardData && <FlashcardModal data={flashcardData} onClose={() => setFlashcardData(null)} />}
      {practiceData  && <PracticePanel  data={practiceData}   onClose={() => setPracticeData(null)} />}
    </div>
  );
}
