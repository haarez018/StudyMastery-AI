import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { TrendingUp, Target, Award, Clock, Loader2, BarChart3, Brain } from 'lucide-react';
import { analyticsAPI, motivationAPI } from '../services/api';
import {
  BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, PieChart, Pie, Cell
} from 'recharts';

const COLORS = ['#3b82f6', '#a855f7', '#10b981', '#f59e0b', '#ef4444', '#06b6d4'];

export default function AnalyticsPage() {
  const { token } = useAuth();
  const [tab, setTab] = useState('overview');
  const [dashboard, setDashboard] = useState(null);
  const [heatmap, setHeatmap] = useState(null);
  const [mastery, setMastery] = useState(null);
  const [trends, setTrends] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadAnalytics();
  }, []);

  const loadAnalytics = async () => {
    setLoading(true);
    try {
      const [dashRes, heatRes, mastRes, trendRes] = await Promise.allSettled([
        analyticsAPI.getComprehensive(),
        analyticsAPI.getHeatmap(),
        analyticsAPI.getMastery(),
        analyticsAPI.getTrends(),
      ]);
      if (dashRes.status === 'fulfilled') setDashboard(dashRes.value.data);
      if (heatRes.status === 'fulfilled') setHeatmap(heatRes.value.data);
      if (mastRes.status === 'fulfilled') setMastery(mastRes.value.data);
      if (trendRes.status === 'fulfilled') setTrends(trendRes.value.data);
    } catch {
      // ignore
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 className="w-8 h-8 animate-spin text-primary-500" />
      </div>
    );
  }

  const summaryStats = [
    { label: 'Total Study Hours', value: dashboard?.total_hours ?? dashboard?.study_hours ?? '0', icon: Clock, color: 'text-blue-400' },
    { label: 'Concepts Explored', value: dashboard?.concepts_explored ?? dashboard?.total_concepts ?? '0', icon: Brain, color: 'text-purple-400' },
    { label: 'Mastery Score', value: `${dashboard?.mastery_score ?? dashboard?.avg_mastery ?? 0}%`, icon: Target, color: 'text-green-400' },
    { label: 'Achievements', value: dashboard?.achievements ?? dashboard?.total_achievements ?? '0', icon: Award, color: 'text-yellow-400' },
  ];

  const trendData = trends?.trends || trends?.data || [];
  const masteryData = mastery?.matrix || mastery?.concepts || mastery?.data || [];
  const heatmapData = heatmap?.heatmap || heatmap?.data || [];

  return (
    <div className="animate-fade-in-up">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-white mb-2">Analytics</h1>
        <p className="text-dark-400">Track your learning progress</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {summaryStats.map(({ label, value, icon: Icon, color }) => (
          <div key={label} className="bg-dark-800 rounded-xl border border-dark-700 p-5">
            <Icon size={24} className={`${color} mb-3`} />
            <p className="text-2xl font-bold text-white">{value}</p>
            <p className="text-dark-400 text-sm">{label}</p>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <div className="bg-dark-800 rounded-xl border border-dark-700 p-6">
          <h3 className="text-white font-semibold mb-4 flex items-center gap-2">
            <TrendingUp size={18} className="text-primary-400" /> Learning Trend
          </h3>
          {trendData.length > 0 ? (
            <ResponsiveContainer width="100%" height={250}>
              <LineChart data={trendData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="date" stroke="#64748b" tick={{ fontSize: 12 }} />
                <YAxis stroke="#64748b" tick={{ fontSize: 12 }} />
                <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: '8px', color: '#f1f5f9' }} />
                <Line type="monotone" dataKey="score" stroke="#3b82f6" strokeWidth={2} dot={{ fill: '#3b82f6' }} />
                <Line type="monotone" dataKey="hours" stroke="#a855f7" strokeWidth={2} dot={{ fill: '#a855f7' }} />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-dark-400 text-center py-12">Start studying to see trends</p>
          )}
        </div>

        <div className="bg-dark-800 rounded-xl border border-dark-700 p-6">
          <h3 className="text-white font-semibold mb-4 flex items-center gap-2">
            <BarChart3 size={18} className="text-primary-400" /> Mastery by Concept
          </h3>
          {masteryData.length > 0 ? (
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={masteryData.slice(0, 8)}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="concept" stroke="#64748b" tick={{ fontSize: 11 }} angle={-25} textAnchor="end" height={60} />
                <YAxis stroke="#64748b" tick={{ fontSize: 12 }} />
                <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: '8px', color: '#f1f5f9' }} />
                <Bar dataKey="mastery" fill="#3b82f6" radius={[4, 4, 0, 0]}>
                  {masteryData.slice(0, 8).map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-dark-400 text-center py-12">Complete assessments to see mastery</p>
          )}
        </div>
      </div>

      {heatmapData.length > 0 && (
        <div className="bg-dark-800 rounded-xl border border-dark-700 p-6">
          <h3 className="text-white font-semibold mb-4">Activity Heatmap</h3>
          <div className="flex flex-wrap gap-1">
            {heatmapData.map((day, i) => (
              <div
                key={i}
                title={`${day.date}: ${day.count || day.hours || 0} sessions`}
                className="w-4 h-4 rounded-sm"
                style={{
                  backgroundColor: (day.count || day.hours || 0) > 3 ? '#3b82f6' :
                    (day.count || day.hours || 0) > 1 ? '#2563eb80' :
                    (day.count || day.hours || 0) > 0 ? '#2563eb40' : '#1e293b',
                }}
              />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
