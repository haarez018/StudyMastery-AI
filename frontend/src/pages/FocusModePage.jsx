import { useState, useEffect, useRef } from 'react';
import { useAuth } from '../context/AuthContext';
import { Play, Pause, RotateCcw, Volume2, VolumeX, Clock, Target, Zap, CheckCircle } from 'lucide-react';
import { focusAPI } from '../services/api';

const AMBIENT_SOUNDS = [
  { name: 'Forest', emoji: '🌲' },
  { name: 'Coffee Shop', emoji: '☕' },
  { name: 'Rain', emoji: '🌧️' },
  { name: 'Ocean Waves', emoji: '🌊' },
  { name: 'Thunderstorm', emoji: '⛈️' },
  { name: 'Library', emoji: '📚' },
];

export default function FocusModePage() {
  const { token } = useAuth();
  const [isActive, setIsActive] = useState(false);
  const [isPaused, setIsPaused] = useState(false);
  const [isBreak, setIsBreak] = useState(false);
  const [timeLeft, setTimeLeft] = useState(25 * 60);
  const [workMinutes, setWorkMinutes] = useState(25);
  const [breakMinutes, setBreakMinutes] = useState(5);
  const [completedCycles, setCompletedCycles] = useState(0);
  const [selectedSound, setSelectedSound] = useState(null);
  const [sessionId, setSessionId] = useState(null);
  const [stats, setStats] = useState(null);
  const timerRef = useRef(null);

  useEffect(() => {
    if (isActive && !isPaused) {
      timerRef.current = setInterval(() => {
        setTimeLeft(prev => {
          if (prev <= 1) {
            if (isBreak) {
              setIsBreak(false);
              setCompletedCycles(c => c + 1);
              return workMinutes * 60;
            } else {
              setIsBreak(true);
              return breakMinutes * 60;
            }
          }
          return prev - 1;
        });
      }, 1000);
    }
    return () => clearInterval(timerRef.current);
  }, [isActive, isPaused, isBreak, workMinutes, breakMinutes]);

  const startSession = async () => {
    setIsActive(true);
    setIsPaused(false);
    setIsBreak(false);
    setTimeLeft(workMinutes * 60);
    setCompletedCycles(0);
    try {
      const res = await focusAPI.startSession(workMinutes);
      setSessionId(res.data.session_id);
    } catch {
      // continue without server session
    }
  };

  const endSession = async () => {
    setIsActive(false);
    setIsPaused(false);
    clearInterval(timerRef.current);
    if (sessionId) {
      try {
        const res = await focusAPI.endSession(sessionId);
        setStats(res.data);
      } catch {
        // ignore
      }
    }
  };

  const togglePause = () => setIsPaused(!isPaused);
  const resetTimer = () => {
    setTimeLeft(workMinutes * 60);
    setIsBreak(false);
    setIsPaused(false);
  };

  const minutes = Math.floor(timeLeft / 60);
  const seconds = timeLeft % 60;
  const progress = isBreak
    ? ((breakMinutes * 60 - timeLeft) / (breakMinutes * 60)) * 100
    : ((workMinutes * 60 - timeLeft) / (workMinutes * 60)) * 100;

  return (
    <div className="animate-fade-in-up">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-white mb-2">Focus Mode</h1>
        <p className="text-dark-400">Deep focus with Pomodoro timer & ambient sounds</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Timer */}
        <div className="lg:col-span-2">
          <div className="bg-dark-800 rounded-xl border border-dark-700 p-8 text-center">
            <div className="mb-4">
              <span className={`text-sm font-medium px-3 py-1 rounded-full ${
                isBreak ? 'bg-green-500/20 text-green-400' : 'bg-primary-600/20 text-primary-400'
              }`}>
                {isBreak ? 'Break Time' : isActive ? 'Focus Time' : 'Ready to Focus'}
              </span>
            </div>

            <div className="relative w-64 h-64 mx-auto mb-8">
              <svg className="w-full h-full -rotate-90" viewBox="0 0 120 120">
                <circle cx="60" cy="60" r="54" fill="none" stroke="#334155" strokeWidth="6" />
                <circle
                  cx="60" cy="60" r="54" fill="none"
                  stroke={isBreak ? '#10b981' : '#3b82f6'}
                  strokeWidth="6"
                  strokeLinecap="round"
                  strokeDasharray={`${2 * Math.PI * 54}`}
                  strokeDashoffset={`${2 * Math.PI * 54 * (1 - progress / 100)}`}
                  style={{ transition: 'stroke-dashoffset 1s linear' }}
                />
              </svg>
              <div className="absolute inset-0 flex flex-col items-center justify-center">
                <span className="text-5xl font-mono font-bold text-white">
                  {String(minutes).padStart(2, '0')}:{String(seconds).padStart(2, '0')}
                </span>
                <span className="text-dark-400 text-sm mt-1">
                  Cycle {completedCycles + 1}
                </span>
              </div>
            </div>

            <div className="flex items-center justify-center gap-4">
              {!isActive ? (
                <button
                  onClick={startSession}
                  className="bg-primary-600 hover:bg-primary-700 text-white px-8 py-3 rounded-xl font-medium flex items-center gap-2 transition-all"
                >
                  <Play size={20} /> Start Focus
                </button>
              ) : (
                <>
                  <button
                    onClick={togglePause}
                    className="bg-dark-700 hover:bg-dark-600 text-white px-6 py-3 rounded-xl font-medium flex items-center gap-2 transition-all"
                  >
                    {isPaused ? <Play size={18} /> : <Pause size={18} />}
                    {isPaused ? 'Resume' : 'Pause'}
                  </button>
                  <button
                    onClick={resetTimer}
                    className="bg-dark-700 hover:bg-dark-600 text-white px-6 py-3 rounded-xl font-medium flex items-center gap-2 transition-all"
                  >
                    <RotateCcw size={18} /> Reset
                  </button>
                  <button
                    onClick={endSession}
                    className="bg-red-500/20 hover:bg-red-500/30 text-red-400 px-6 py-3 rounded-xl font-medium transition-all"
                  >
                    End Session
                  </button>
                </>
              )}
            </div>

            {!isActive && (
              <div className="flex items-center justify-center gap-6 mt-6">
                <div>
                  <label className="text-dark-400 text-xs block mb-1">Work (min)</label>
                  <input
                    type="number"
                    value={workMinutes}
                    onChange={e => { setWorkMinutes(+e.target.value); setTimeLeft(+e.target.value * 60); }}
                    min={1}
                    max={90}
                    className="w-20 text-center text-sm"
                  />
                </div>
                <div>
                  <label className="text-dark-400 text-xs block mb-1">Break (min)</label>
                  <input
                    type="number"
                    value={breakMinutes}
                    onChange={e => setBreakMinutes(+e.target.value)}
                    min={1}
                    max={30}
                    className="w-20 text-center text-sm"
                  />
                </div>
              </div>
            )}
          </div>

          {stats && (
            <div className="bg-dark-800 rounded-xl border border-dark-700 p-6 mt-6">
              <h3 className="text-white font-semibold mb-3 flex items-center gap-2">
                <CheckCircle size={18} className="text-green-400" /> Session Complete
              </h3>
              <div className="grid grid-cols-3 gap-4">
                <div className="text-center">
                  <p className="text-2xl font-bold text-white">{stats.duration_minutes || workMinutes}m</p>
                  <p className="text-dark-400 text-sm">Duration</p>
                </div>
                <div className="text-center">
                  <p className="text-2xl font-bold text-white">{stats.focus_score || 95}%</p>
                  <p className="text-dark-400 text-sm">Focus Score</p>
                </div>
                <div className="text-center">
                  <p className="text-2xl font-bold text-white">+{stats.reward || 50}</p>
                  <p className="text-dark-400 text-sm">Points Earned</p>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Ambient Sounds */}
        <div>
          <div className="bg-dark-800 rounded-xl border border-dark-700 p-6">
            <h3 className="text-white font-semibold mb-4 flex items-center gap-2">
              <Volume2 size={18} className="text-primary-400" /> Ambient Sounds
            </h3>
            <div className="space-y-2">
              {AMBIENT_SOUNDS.map(sound => (
                <button
                  key={sound.name}
                  onClick={() => setSelectedSound(selectedSound === sound.name ? null : sound.name)}
                  className={`w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-all ${
                    selectedSound === sound.name
                      ? 'bg-primary-600/20 border border-primary-500/50 text-white'
                      : 'bg-dark-700/50 text-dark-300 hover:bg-dark-700 hover:text-white'
                  }`}
                >
                  <span className="text-xl">{sound.emoji}</span>
                  <span className="text-sm font-medium">{sound.name}</span>
                  {selectedSound === sound.name && (
                    <VolumeX size={14} className="ml-auto text-primary-400" />
                  )}
                </button>
              ))}
            </div>
          </div>

          <div className="bg-dark-800 rounded-xl border border-dark-700 p-6 mt-6">
            <h3 className="text-white font-semibold mb-3 flex items-center gap-2">
              <Zap size={18} className="text-yellow-400" /> Session Stats
            </h3>
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-dark-400 text-sm">Completed Cycles</span>
                <span className="text-white font-medium">{completedCycles}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-dark-400 text-sm">Current Phase</span>
                <span className={`font-medium ${isBreak ? 'text-green-400' : 'text-primary-400'}`}>
                  {isBreak ? 'Break' : isActive ? 'Focus' : 'Idle'}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-dark-400 text-sm">Ambient Sound</span>
                <span className="text-white font-medium">{selectedSound || 'None'}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
