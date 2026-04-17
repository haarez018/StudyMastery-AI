import { useState, useEffect, useCallback } from 'react';
import { useAuth } from '../context/AuthContext';
import {
  Brain, Target, TrendingUp, AlertTriangle, Award, Loader2,
  ChevronRight, Zap, BookOpen, BarChart3, RefreshCw, Star,
  Shield, Flame, Eye, ArrowUpRight, Clock, Sparkles, Trophy,
  CheckCircle, XCircle, Minus
} from 'lucide-react';
import { assessmentAPI, conceptsAPI } from '../services/api';
import {
  RadialBarChart, RadialBar, ResponsiveContainer, PieChart, Pie, Cell,
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, LineChart, Line,
  Legend, Area, AreaChart
} from 'recharts';

const MASTERY_COLORS = {
  mastered: { bg: 'bg-emerald-500/15', border: 'border-emerald-500/40', text: 'text-emerald-400', fill: '#10b981' },
  proficient: { bg: 'bg-blue-500/15', border: 'border-blue-500/40', text: 'text-blue-400', fill: '#3b82f6' },
  developing: { bg: 'bg-amber-500/15', border: 'border-amber-500/40', text: 'text-amber-400', fill: '#f59e0b' },
  beginning: { bg: 'bg-red-500/15', border: 'border-red-500/40', text: 'text-red-400', fill: '#ef4444' },
};

const GRADE_COLORS = {
  A: '#10b981', B: '#3b82f6', C: '#f59e0b', D: '#f97316', F: '#ef4444',
};

const PIE_COLORS = ['#10b981', '#3b82f6', '#f59e0b', '#ef4444'];

function GlowCard({ children, className = '', glow = 'primary' }) {
  const glowColors = {
    primary: 'hover:shadow-primary-500/10',
    emerald: 'hover:shadow-emerald-500/10',
    amber: 'hover:shadow-amber-500/10',
    red: 'hover:shadow-red-500/10',
  };
  return (
    <div className={`bg-dark-800 rounded-2xl border border-dark-700 hover:border-dark-600 transition-all duration-300 hover:shadow-xl ${glowColors[glow] || ''} ${className}`}>
      {children}
    </div>
  );
}

function MasteryGauge({ value, label, size = 160 }) {
  const circumference = 2 * Math.PI * 45;
  const progress = (value / 100) * circumference;
  const color = value >= 80 ? '#10b981' : value >= 60 ? '#3b82f6' : value >= 40 ? '#f59e0b' : '#ef4444';

  return (
    <div className="flex flex-col items-center">
      <div className="relative" style={{ width: size, height: size }}>
        <svg viewBox="0 0 120 120" className="w-full h-full -rotate-90">
          <circle cx="60" cy="60" r="45" fill="none" stroke="#1e293b" strokeWidth="10" />
          <circle cx="60" cy="60" r="45" fill="none" stroke={`${color}30`} strokeWidth="10" />
          <circle
            cx="60" cy="60" r="45" fill="none"
            stroke={color}
            strokeWidth="10"
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={circumference - progress}
            className="transition-all duration-1000 ease-out"
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-3xl font-bold text-white">{Math.round(value)}%</span>
          <span className="text-xs text-dark-400 mt-0.5">mastery</span>
        </div>
      </div>
      {label && <p className="text-sm text-dark-400 mt-2 text-center">{label}</p>}
    </div>
  );
}

function StatusIcon({ status }) {
  if (status === 'mastered') return <CheckCircle size={16} className="text-emerald-400" />;
  if (status === 'proficient') return <Shield size={16} className="text-blue-400" />;
  if (status === 'developing') return <Minus size={16} className="text-amber-400" />;
  return <XCircle size={16} className="text-red-400" />;
}

function ConceptMasteryCard({ concept, onSelect }) {
  const mastery = concept.mastery_percentage ?? concept.mastery ?? 0;
  const status = mastery >= 80 ? 'mastered' : mastery >= 60 ? 'proficient' : mastery >= 40 ? 'developing' : 'beginning';
  const colors = MASTERY_COLORS[status];

  return (
    <div
      onClick={() => onSelect(concept)}
      className={`group relative overflow-hidden rounded-xl border p-4 cursor-pointer transition-all duration-300 hover:scale-[1.02] ${colors.bg} ${colors.border}`}
    >
      <div className="absolute top-0 right-0 w-20 h-20 opacity-5">
        <Brain size={80} />
      </div>
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-2">
          <StatusIcon status={status} />
          <h4 className="text-white font-medium text-sm truncate max-w-[180px]">
            {concept.concept_name || concept.name || 'Concept'}
          </h4>
        </div>
        <ChevronRight size={14} className="text-dark-500 group-hover:text-white transition-colors" />
      </div>
      <div className="flex items-end justify-between">
        <div>
          <p className={`text-xs font-medium capitalize ${colors.text}`}>{status}</p>
          <p className="text-dark-500 text-xs mt-0.5">
            {concept.attempts || concept.total_attempts || 0} attempts
          </p>
        </div>
        <div className="text-right">
          <span className={`text-2xl font-bold ${colors.text}`}>{Math.round(mastery)}%</span>
        </div>
      </div>
      {/* Mini progress bar */}
      <div className="mt-3 h-1.5 bg-dark-900/50 rounded-full overflow-hidden">
        <div
          className="h-full rounded-full transition-all duration-700"
          style={{ width: `${mastery}%`, backgroundColor: colors.fill }}
        />
      </div>
    </div>
  );
}

function ExamPredictionCard({ prediction }) {
  if (!prediction) return null;
  const grade = prediction.grade || prediction.predicted_grade || 'N/A';
  const score = prediction.predicted_score ?? prediction.score ?? 0;
  const confidence = prediction.confidence || prediction.confidence_level || 'Medium';

  return (
    <GlowCard className="p-6" glow="primary">
      <div className="flex items-center gap-2 mb-5">
        <div className="p-2 rounded-lg bg-violet-500/20">
          <Trophy size={20} className="text-violet-400" />
        </div>
        <h3 className="text-white font-semibold">Exam Prediction</h3>
      </div>

      <div className="flex items-center gap-8">
        {/* Grade circle */}
        <div className="relative">
          <div
            className="w-24 h-24 rounded-full flex items-center justify-center border-4"
            style={{ borderColor: GRADE_COLORS[grade] || '#64748b' }}
          >
            <span className="text-4xl font-black text-white">{grade}</span>
          </div>
          <div className="absolute -bottom-1 -right-1 p-1 rounded-full bg-dark-800">
            <Star size={16} className="text-yellow-400 fill-yellow-400" />
          </div>
        </div>

        <div className="flex-1 space-y-3">
          <div>
            <p className="text-dark-400 text-xs mb-1">Predicted Score</p>
            <div className="flex items-baseline gap-1">
              <span className="text-2xl font-bold text-white">{Math.round(score)}</span>
              <span className="text-dark-500 text-sm">/100</span>
            </div>
          </div>
          <div>
            <p className="text-dark-400 text-xs mb-1">Confidence</p>
            <span className={`text-xs font-medium px-2.5 py-1 rounded-full ${
              confidence === 'High' ? 'bg-emerald-500/20 text-emerald-400' :
              confidence === 'Medium' ? 'bg-amber-500/20 text-amber-400' :
              'bg-red-500/20 text-red-400'
            }`}>
              {confidence}
            </span>
          </div>
        </div>
      </div>

      {prediction.concepts && prediction.concepts.length > 0 && (
        <div className="mt-5 pt-4 border-t border-dark-700">
          <p className="text-dark-400 text-xs mb-2">Per-concept breakdown</p>
          <div className="space-y-2">
            {prediction.concepts.slice(0, 4).map((c, i) => (
              <div key={i} className="flex items-center gap-2">
                <span className="text-xs text-dark-300 flex-1 truncate">{c.concept || c.name}</span>
                <div className="w-24 h-1.5 bg-dark-700 rounded-full overflow-hidden">
                  <div className="h-full rounded-full bg-violet-500" style={{ width: `${c.predicted_score || c.mastery || 0}%` }} />
                </div>
                <span className="text-xs text-dark-400 w-8 text-right">{c.grade || ''}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </GlowCard>
  );
}

function WeakAreasCard({ weakAreas: rawWeakAreas }) {
  const weakAreas = Array.isArray(rawWeakAreas) ? rawWeakAreas : [];
  if (weakAreas.length === 0) return null;

  return (
    <GlowCard className="p-6" glow="amber">
      <div className="flex items-center gap-2 mb-5">
        <div className="p-2 rounded-lg bg-amber-500/20">
          <AlertTriangle size={20} className="text-amber-400" />
        </div>
        <h3 className="text-white font-semibold">Areas to Strengthen</h3>
        <span className="ml-auto text-xs bg-amber-500/20 text-amber-400 px-2.5 py-1 rounded-full font-medium">
          {weakAreas.length} area{weakAreas.length !== 1 ? 's' : ''}
        </span>
      </div>

      <div className="space-y-3">
        {weakAreas.slice(0, 6).map((area, i) => {
          const mastery = area.mastery_level ?? area.mastery ?? 0;
          return (
            <div key={i} className="flex items-center gap-3 p-3 rounded-lg bg-dark-700/40 hover:bg-dark-700/60 transition-all group">
              <div className="w-8 h-8 rounded-lg bg-amber-500/10 flex items-center justify-center shrink-0">
                <span className="text-amber-400 text-sm font-bold">{i + 1}</span>
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-white text-sm font-medium truncate">
                  {area.concept_name || area.concept || area.name}
                </p>
                <p className="text-dark-500 text-xs mt-0.5">
                  {area.recommendation || `Mastery: ${Math.round(mastery)}%`}
                </p>
              </div>
              <div className="flex items-center gap-2 shrink-0">
                <div className="w-16 h-1.5 bg-dark-600 rounded-full overflow-hidden">
                  <div className="h-full rounded-full bg-amber-500" style={{ width: `${mastery}%` }} />
                </div>
                <span className="text-xs text-amber-400 font-medium w-8 text-right">{Math.round(mastery)}%</span>
              </div>
            </div>
          );
        })}
      </div>

      {weakAreas.length > 0 && (
        <p className="text-xs text-dark-500 mt-4 flex items-center gap-1">
          <Sparkles size={12} className="text-amber-400" />
          Focus on these to boost your overall mastery significantly
        </p>
      )}
    </GlowCard>
  );
}

export default function AssessmentPage() {
  const { token } = useAuth();
  const [tab, setTab] = useState('overview');
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [dashboard, setDashboard] = useState(null);
  const [examPrediction, setExamPrediction] = useState(null);
  const [weakAreas, setWeakAreas] = useState([]);
  const [progress, setProgress] = useState(null);
  const [report, setReport] = useState(null);
  const [concepts, setConcepts] = useState([]);
  const [selectedConcept, setSelectedConcept] = useState(null);
  const [conceptMastery, setConceptMastery] = useState(null);
  const [conceptRetention, setConceptRetention] = useState(null);
  const [conceptLoading, setConceptLoading] = useState(false);

  const loadData = useCallback(async (isRefresh = false) => {
    if (isRefresh) setRefreshing(true); else setLoading(true);
    try {
      const results = await Promise.allSettled([
        assessmentAPI.getDashboard(),
        assessmentAPI.getExamPrediction(),
        assessmentAPI.getWeakAreas(),
        assessmentAPI.getProgress(30),
        assessmentAPI.getReport(),
        conceptsAPI.list(),
      ]);

      if (results[0].status === 'fulfilled') {
        const d = results[0].value.data;
        setDashboard(d?.dashboard || d);
      }
      if (results[1].status === 'fulfilled') {
        const d = results[1].value.data;
        setExamPrediction(d?.exam_prediction || d);
      }
      if (results[2].status === 'fulfilled') {
        const d = results[2].value.data;
        const outer = d?.weak_areas || d;
        const wa = Array.isArray(outer) ? outer : outer?.weak_areas || outer?.concepts || [];
        setWeakAreas(Array.isArray(wa) ? wa : []);
      }
      if (results[3].status === 'fulfilled') {
        const d = results[3].value.data;
        setProgress(d?.progress || d);
      }
      if (results[4].status === 'fulfilled') {
        const d = results[4].value.data;
        setReport(d?.comprehensive_report || d);
      }
      if (results[5].status === 'fulfilled') {
        const d = results[5].value.data;
        setConcepts(Array.isArray(d) ? d : d?.concepts || []);
      }
    } catch {
      // non-critical
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useEffect(() => { loadData(); }, [loadData]);

  const loadConceptDetail = async (concept) => {
    setSelectedConcept(concept);
    setConceptLoading(true);
    setConceptMastery(null);
    setConceptRetention(null);
    try {
      const [mastRes, retRes] = await Promise.allSettled([
        assessmentAPI.getMastery(concept.id),
        assessmentAPI.getRetention(concept.id),
      ]);
      if (mastRes.status === 'fulfilled') {
        const d = mastRes.value.data;
        setConceptMastery(d?.mastery || d);
      }
      if (retRes.status === 'fulfilled') {
        const d = retRes.value.data;
        setConceptRetention(d?.retention || d);
      }
    } catch {
      // ignore
    } finally {
      setConceptLoading(false);
    }
  };

  // Derive stats
  const overallMastery = dashboard?.overall_mastery ?? dashboard?.mastery_percentage ?? 0;
  const conceptsCount = dashboard?.total_concepts ?? concepts.length ?? 0;
  const statusBreakdown = dashboard?.status_breakdown || dashboard?.breakdown || {};
  const masteredCount = statusBreakdown.mastered ?? statusBreakdown.Mastered ?? 0;
  const proficientCount = statusBreakdown.proficient ?? statusBreakdown.Proficient ?? 0;
  const developingCount = statusBreakdown.developing ?? statusBreakdown.Developing ?? 0;
  const beginningCount = statusBreakdown.beginning ?? statusBreakdown.Beginning ?? 0;

  const pieData = [
    { name: 'Mastered', value: masteredCount, color: '#10b981' },
    { name: 'Proficient', value: proficientCount, color: '#3b82f6' },
    { name: 'Developing', value: developingCount, color: '#f59e0b' },
    { name: 'Beginning', value: beginningCount, color: '#ef4444' },
  ].filter(d => d.value > 0);

  const conceptsList = dashboard?.concepts || [];
  const progressData = progress?.daily_data || progress?.data || progress?.progress || [];

  const tabs = [
    { id: 'overview', label: 'Overview', icon: BarChart3 },
    { id: 'concepts', label: 'Concept Mastery', icon: Brain },
    { id: 'predictions', label: 'Predictions', icon: Sparkles },
    { id: 'progress', label: 'Progress', icon: TrendingUp },
  ];

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-24 animate-fade-in-up">
        <div className="relative">
          <div className="w-16 h-16 rounded-full border-4 border-dark-700 border-t-primary-500 animate-spin" />
          <Brain size={24} className="text-primary-400 absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2" />
        </div>
        <p className="text-dark-400 mt-4 text-sm">Analyzing your learning profile...</p>
      </div>
    );
  }

  return (
    <div className="animate-fade-in-up">
      {/* Header */}
      <div className="mb-6 flex items-start justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white mb-1 flex items-center gap-3">
            <div className="p-2 rounded-xl bg-gradient-to-br from-primary-600 to-violet-600">
              <Brain size={24} className="text-white" />
            </div>
            Personalized Assessment
          </h1>
          <p className="text-dark-400">AI-powered analysis of your learning mastery</p>
        </div>
        <button
          onClick={() => loadData(true)}
          disabled={refreshing}
          className="flex items-center gap-2 px-4 py-2 rounded-lg bg-dark-800 border border-dark-700 text-dark-400 hover:text-white hover:border-dark-600 transition-all text-sm"
        >
          <RefreshCw size={14} className={refreshing ? 'animate-spin' : ''} />
          Refresh
        </button>
      </div>

      {/* Tab Navigation */}
      <div className="flex gap-2 mb-6 overflow-x-auto pb-2">
        {tabs.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            onClick={() => setTab(id)}
            className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-medium whitespace-nowrap transition-all ${
              tab === id
                ? 'bg-gradient-to-r from-primary-600 to-violet-600 text-white shadow-lg shadow-primary-600/20'
                : 'bg-dark-800 text-dark-400 hover:text-white hover:bg-dark-700 border border-dark-700'
            }`}
          >
            <Icon size={16} /> {label}
          </button>
        ))}
      </div>

      {/* ============== OVERVIEW TAB ============== */}
      {tab === 'overview' && (
        <div className="space-y-6">
          {/* Hero Stats Row */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Overall Mastery Gauge */}
            <GlowCard className="p-6 flex flex-col items-center justify-center" glow="emerald">
              <MasteryGauge value={overallMastery} size={180} />
              <h3 className="text-white font-semibold mt-3">Overall Mastery</h3>
              <p className="text-dark-400 text-sm mt-1">{conceptsCount} concepts tracked</p>
            </GlowCard>

            {/* Status Distribution */}
            <GlowCard className="p-6">
              <h3 className="text-white font-semibold mb-4 flex items-center gap-2">
                <Target size={18} className="text-primary-400" /> Mastery Distribution
              </h3>
              {pieData.length > 0 ? (
                <div className="flex items-center gap-4">
                  <ResponsiveContainer width={140} height={140}>
                    <PieChart>
                      <Pie
                        data={pieData}
                        cx="50%"
                        cy="50%"
                        innerRadius={35}
                        outerRadius={60}
                        paddingAngle={3}
                        dataKey="value"
                      >
                        {pieData.map((entry, i) => (
                          <Cell key={i} fill={entry.color} />
                        ))}
                      </Pie>
                    </PieChart>
                  </ResponsiveContainer>
                  <div className="space-y-2.5 flex-1">
                    {[
                      { label: 'Mastered', count: masteredCount, color: 'bg-emerald-500' },
                      { label: 'Proficient', count: proficientCount, color: 'bg-blue-500' },
                      { label: 'Developing', count: developingCount, color: 'bg-amber-500' },
                      { label: 'Beginning', count: beginningCount, color: 'bg-red-500' },
                    ].map(item => (
                      <div key={item.label} className="flex items-center gap-2">
                        <div className={`w-2.5 h-2.5 rounded-full ${item.color}`} />
                        <span className="text-dark-400 text-xs flex-1">{item.label}</span>
                        <span className="text-white text-sm font-medium">{item.count}</span>
                      </div>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="flex flex-col items-center justify-center py-6">
                  <Target size={40} className="text-dark-600 mb-3" />
                  <p className="text-dark-500 text-sm">Start practicing to see distribution</p>
                </div>
              )}
            </GlowCard>

            {/* Quick Stats */}
            <div className="space-y-3">
              {[
                { icon: Flame, label: 'Mastered', value: masteredCount, color: 'text-emerald-400', bg: 'bg-emerald-500/15' },
                { icon: Zap, label: 'In Progress', value: proficientCount + developingCount, color: 'text-blue-400', bg: 'bg-blue-500/15' },
                { icon: AlertTriangle, label: 'Needs Work', value: beginningCount, color: 'text-red-400', bg: 'bg-red-500/15' },
                { icon: BookOpen, label: 'Total Concepts', value: conceptsCount, color: 'text-violet-400', bg: 'bg-violet-500/15' },
              ].map(({ icon: Icon, label, value, color, bg }) => (
                <GlowCard key={label} className="p-4 flex items-center gap-4">
                  <div className={`p-2.5 rounded-xl ${bg}`}>
                    <Icon size={18} className={color} />
                  </div>
                  <div className="flex-1">
                    <p className="text-dark-400 text-xs">{label}</p>
                    <p className="text-white text-lg font-bold">{value}</p>
                  </div>
                </GlowCard>
              ))}
            </div>
          </div>

          {/* Exam Prediction & Weak Areas */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <ExamPredictionCard prediction={examPrediction} />
            <WeakAreasCard weakAreas={weakAreas} />
          </div>

          {/* Concept Cards Grid */}
          {conceptsList.length > 0 && (
            <div>
              <h3 className="text-white font-semibold mb-4 flex items-center gap-2">
                <Brain size={18} className="text-primary-400" /> All Concepts
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
                {conceptsList.map((concept, i) => (
                  <ConceptMasteryCard key={concept.id || i} concept={concept} onSelect={() => { setTab('concepts'); loadConceptDetail(concept); }} />
                ))}
              </div>
            </div>
          )}

          {/* Empty State */}
          {conceptsCount === 0 && !dashboard && (
            <GlowCard className="p-12 text-center">
              <div className="w-20 h-20 mx-auto mb-5 rounded-2xl bg-gradient-to-br from-primary-600/20 to-violet-600/20 flex items-center justify-center">
                <Brain size={40} className="text-primary-400" />
              </div>
              <h3 className="text-white text-xl font-semibold mb-2">Begin Your Assessment Journey</h3>
              <p className="text-dark-400 mb-6 max-w-md mx-auto">
                Upload study materials, extract concepts, and practice to unlock personalized mastery insights,
                exam predictions, and adaptive learning recommendations.
              </p>
              <div className="flex items-center justify-center gap-3">
                <a href="/upload" className="bg-gradient-to-r from-primary-600 to-violet-600 text-white px-6 py-2.5 rounded-xl font-medium inline-flex items-center gap-2 hover:shadow-lg hover:shadow-primary-500/20 transition-all">
                  <BookOpen size={16} /> Upload Materials
                </a>
                <a href="/study" className="bg-dark-700 text-white px-6 py-2.5 rounded-xl font-medium inline-flex items-center gap-2 hover:bg-dark-600 transition-all">
                  <Target size={16} /> Start Studying
                </a>
              </div>
            </GlowCard>
          )}
        </div>
      )}

      {/* ============== CONCEPTS TAB ============== */}
      {tab === 'concepts' && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Concepts List */}
          <div className="lg:col-span-1 space-y-3">
            <h3 className="text-white font-semibold mb-2 flex items-center gap-2 text-sm">
              <BookOpen size={16} className="text-primary-400" />
              Your Concepts ({concepts.length})
            </h3>
            {concepts.length > 0 ? (
              <div className="space-y-2 max-h-[600px] overflow-y-auto pr-1">
                {concepts.map((c, i) => (
                  <button
                    key={c.id || i}
                    onClick={() => loadConceptDetail(c)}
                    className={`w-full text-left p-3 rounded-xl border transition-all ${
                      selectedConcept?.id === c.id
                        ? 'bg-primary-600/15 border-primary-500/50 text-white'
                        : 'bg-dark-800 border-dark-700 text-dark-300 hover:bg-dark-700 hover:text-white'
                    }`}
                  >
                    <div className="flex items-center gap-2">
                      <Brain size={14} className={selectedConcept?.id === c.id ? 'text-primary-400' : 'text-dark-500'} />
                      <span className="text-sm font-medium truncate">{c.name || c.concept_name}</span>
                    </div>
                  </button>
                ))}
              </div>
            ) : (
              <GlowCard className="p-6 text-center">
                <BookOpen size={32} className="text-dark-600 mx-auto mb-3" />
                <p className="text-dark-500 text-sm">No concepts yet. Upload PDFs to begin.</p>
              </GlowCard>
            )}
          </div>

          {/* Concept Detail */}
          <div className="lg:col-span-2">
            {conceptLoading ? (
              <GlowCard className="p-12 text-center">
                <Loader2 className="w-8 h-8 animate-spin text-primary-500 mx-auto mb-3" />
                <p className="text-dark-400 text-sm">Loading mastery data...</p>
              </GlowCard>
            ) : selectedConcept && conceptMastery ? (
              <div className="space-y-5">
                <GlowCard className="p-6">
                  <div className="flex items-start gap-4">
                    <MasteryGauge
                      value={conceptMastery.mastery_percentage ?? conceptMastery.mastery ?? 0}
                      size={130}
                    />
                    <div className="flex-1">
                      <h3 className="text-white text-lg font-semibold mb-2">
                        {selectedConcept.name || selectedConcept.concept_name}
                      </h3>
                      <div className="grid grid-cols-2 gap-3">
                        {[
                          { label: 'Status', value: conceptMastery.status || 'N/A' },
                          { label: 'Accuracy', value: `${Math.round((conceptMastery.accuracy ?? 0) * 100)}%` },
                          { label: 'Confidence', value: `${Math.round((conceptMastery.confidence ?? 0) * 100)}%` },
                          { label: 'Attempts', value: conceptMastery.attempts ?? conceptMastery.total_attempts ?? 0 },
                        ].map(({ label, value }) => (
                          <div key={label} className="bg-dark-700/50 rounded-lg p-2.5">
                            <p className="text-dark-500 text-xs">{label}</p>
                            <p className="text-white text-sm font-medium capitalize">{value}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                </GlowCard>

                {conceptRetention && (
                  <GlowCard className="p-6">
                    <h4 className="text-white font-semibold mb-4 flex items-center gap-2">
                      <Clock size={16} className="text-cyan-400" /> Memory Retention Prediction
                    </h4>
                    <div className="grid grid-cols-3 gap-4 mb-4">
                      <div className="bg-dark-700/50 rounded-lg p-3 text-center">
                        <p className="text-dark-500 text-xs mb-1">Current</p>
                        <p className="text-white text-xl font-bold">
                          {Math.round((conceptRetention.current_retention ?? conceptRetention.retention ?? 1) * 100)}%
                        </p>
                      </div>
                      <div className="bg-dark-700/50 rounded-lg p-3 text-center">
                        <p className="text-dark-500 text-xs mb-1">In 7 Days</p>
                        <p className="text-amber-400 text-xl font-bold">
                          {Math.round((conceptRetention.retention_7d ?? conceptRetention.prediction_7d ?? 0.5) * 100)}%
                        </p>
                      </div>
                      <div className="bg-dark-700/50 rounded-lg p-3 text-center">
                        <p className="text-dark-500 text-xs mb-1">Memory Strength</p>
                        <p className="text-cyan-400 text-xl font-bold">
                          {Math.round((conceptRetention.memory_strength ?? 0.5) * 100)}%
                        </p>
                      </div>
                    </div>
                    {conceptRetention.daily_retention && (
                      <ResponsiveContainer width="100%" height={180}>
                        <AreaChart data={conceptRetention.daily_retention}>
                          <defs>
                            <linearGradient id="retentionGrad" x1="0" y1="0" x2="0" y2="1">
                              <stop offset="5%" stopColor="#06b6d4" stopOpacity={0.3} />
                              <stop offset="95%" stopColor="#06b6d4" stopOpacity={0} />
                            </linearGradient>
                          </defs>
                          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                          <XAxis dataKey="day" stroke="#64748b" tick={{ fontSize: 11 }} />
                          <YAxis stroke="#64748b" tick={{ fontSize: 11 }} domain={[0, 100]} />
                          <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: '8px', color: '#f1f5f9' }} />
                          <Area type="monotone" dataKey="retention" stroke="#06b6d4" fill="url(#retentionGrad)" strokeWidth={2} />
                        </AreaChart>
                      </ResponsiveContainer>
                    )}
                    <p className="text-dark-500 text-xs mt-2 flex items-center gap-1">
                      <Eye size={12} /> Based on Ebbinghaus forgetting curve analysis
                    </p>
                  </GlowCard>
                )}
              </div>
            ) : (
              <GlowCard className="p-12 text-center">
                <Eye size={48} className="text-dark-600 mx-auto mb-4" />
                <h3 className="text-white text-lg font-medium mb-2">Select a Concept</h3>
                <p className="text-dark-400 text-sm">Choose a concept from the list to view detailed mastery and retention data</p>
              </GlowCard>
            )}
          </div>
        </div>
      )}

      {/* ============== PREDICTIONS TAB ============== */}
      {tab === 'predictions' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <ExamPredictionCard prediction={examPrediction} />

            <GlowCard className="p-6" glow="emerald">
              <div className="flex items-center gap-2 mb-5">
                <div className="p-2 rounded-lg bg-emerald-500/20">
                  <Award size={20} className="text-emerald-400" />
                </div>
                <h3 className="text-white font-semibold">Readiness Summary</h3>
              </div>

              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-dark-400 text-sm">Overall Preparedness</span>
                  <span className="text-white font-bold text-lg">{Math.round(overallMastery)}%</span>
                </div>
                <div className="h-3 bg-dark-700 rounded-full overflow-hidden">
                  <div
                    className="h-full rounded-full bg-gradient-to-r from-emerald-500 to-cyan-500 transition-all duration-1000"
                    style={{ width: `${overallMastery}%` }}
                  />
                </div>

                <div className="grid grid-cols-2 gap-3 mt-4">
                  {[
                    { label: 'Strong Areas', value: masteredCount + proficientCount, icon: CheckCircle, color: 'text-emerald-400' },
                    { label: 'Needs Review', value: developingCount + beginningCount, icon: AlertTriangle, color: 'text-amber-400' },
                    { label: 'Concepts Tested', value: conceptsCount, icon: Brain, color: 'text-blue-400' },
                    { label: 'Mastery Rate', value: conceptsCount > 0 ? `${Math.round((masteredCount / Math.max(conceptsCount, 1)) * 100)}%` : '0%', icon: TrendingUp, color: 'text-violet-400' },
                  ].map(({ label, value, icon: Icon, color }) => (
                    <div key={label} className="bg-dark-700/40 rounded-xl p-3">
                      <Icon size={14} className={`${color} mb-1.5`} />
                      <p className="text-white font-semibold text-sm">{value}</p>
                      <p className="text-dark-500 text-xs">{label}</p>
                    </div>
                  ))}
                </div>
              </div>
            </GlowCard>
          </div>

          <WeakAreasCard weakAreas={weakAreas} />

          {/* Comprehensive report section */}
          {report && (
            <GlowCard className="p-6">
              <div className="flex items-center gap-2 mb-4">
                <div className="p-2 rounded-lg bg-primary-500/20">
                  <BarChart3 size={20} className="text-primary-400" />
                </div>
                <h3 className="text-white font-semibold">Comprehensive Report</h3>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {[
                  { label: 'Total Study Time', value: report.total_study_time || report.study_hours || 'N/A', icon: Clock },
                  { label: 'Avg Accuracy', value: `${Math.round((report.average_accuracy ?? report.avg_accuracy ?? 0) * 100)}%`, icon: Target },
                  { label: 'Learning Style', value: report.primary_learning_style || report.learning_style || 'Adaptive', icon: Sparkles },
                ].map(({ label, value, icon: Icon }) => (
                  <div key={label} className="bg-dark-700/40 rounded-xl p-4 flex items-center gap-3">
                    <Icon size={18} className="text-primary-400" />
                    <div>
                      <p className="text-dark-500 text-xs">{label}</p>
                      <p className="text-white font-medium capitalize">{value}</p>
                    </div>
                  </div>
                ))}
              </div>
            </GlowCard>
          )}
        </div>
      )}

      {/* ============== PROGRESS TAB ============== */}
      {tab === 'progress' && (
        <div className="space-y-6">
          {/* Progress Chart */}
          <GlowCard className="p-6">
            <h3 className="text-white font-semibold mb-5 flex items-center gap-2">
              <TrendingUp size={18} className="text-primary-400" /> Learning Progress (30 days)
            </h3>
            {progressData.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <AreaChart data={progressData}>
                  <defs>
                    <linearGradient id="progressGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                    </linearGradient>
                    <linearGradient id="accuracyGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#10b981" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#10b981" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="date" stroke="#64748b" tick={{ fontSize: 11 }} />
                  <YAxis stroke="#64748b" tick={{ fontSize: 11 }} />
                  <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: '8px', color: '#f1f5f9' }} />
                  <Legend />
                  <Area type="monotone" dataKey="accuracy" name="Accuracy" stroke="#10b981" fill="url(#accuracyGrad)" strokeWidth={2} />
                  <Area type="monotone" dataKey="score" name="Score" stroke="#3b82f6" fill="url(#progressGrad)" strokeWidth={2} />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex flex-col items-center justify-center py-16">
                <TrendingUp size={48} className="text-dark-600 mb-4" />
                <p className="text-dark-500 text-sm">Practice regularly to see your progress trends</p>
              </div>
            )}
          </GlowCard>

          {/* Progress Stats */}
          {progress && (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              {[
                { label: 'Total Attempts', value: progress.total_attempts ?? 0, icon: Zap, color: 'text-yellow-400', bg: 'bg-yellow-500/15' },
                { label: 'Avg Accuracy', value: `${Math.round((progress.average_accuracy ?? progress.accuracy ?? 0) * 100)}%`, icon: Target, color: 'text-emerald-400', bg: 'bg-emerald-500/15' },
                { label: 'Concepts Explored', value: progress.unique_concepts ?? concepts.length, icon: BookOpen, color: 'text-blue-400', bg: 'bg-blue-500/15' },
                { label: 'Trend', value: progress.trend || 'Steady', icon: ArrowUpRight, color: 'text-violet-400', bg: 'bg-violet-500/15' },
              ].map(({ label, value, icon: Icon, color, bg }) => (
                <GlowCard key={label} className="p-5">
                  <div className={`p-2 rounded-lg ${bg} w-fit mb-3`}>
                    <Icon size={18} className={color} />
                  </div>
                  <p className="text-2xl font-bold text-white capitalize">{value}</p>
                  <p className="text-dark-400 text-sm">{label}</p>
                </GlowCard>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
