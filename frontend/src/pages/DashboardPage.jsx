import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { Link } from 'react-router-dom';
import {
  Zap, Target, TrendingUp, Award, Clock, BookOpen, Flame,
  Bot, Timer, Upload, BarChart3, ArrowRight, Loader2, Brain
} from 'lucide-react';
import { pathwaysAPI, analyticsAPI, schedulingAPI, motivationAPI } from '../services/api';

function StatCard({ icon: Icon, label, value, color }) {
  return (
    <div className="bg-dark-800 rounded-xl border border-dark-700 p-5 hover:border-primary-500/50 transition-all">
      <div className="flex items-center gap-3 mb-3">
        <div className={`p-2 rounded-lg ${color}`}>
          <Icon size={20} />
        </div>
        <span className="text-dark-400 text-sm">{label}</span>
      </div>
      <p className="text-2xl font-bold text-white">{value}</p>
    </div>
  );
}

function QuickAction({ to, icon: Icon, label, desc }) {
  return (
    <Link
      to={to}
      className="bg-dark-800 rounded-xl border border-dark-700 p-5 hover:border-primary-500/50 hover:bg-dark-700/50 transition-all group block"
    >
      <Icon size={24} className="text-primary-400 mb-3" />
      <h3 className="text-white font-medium mb-1">{label}</h3>
      <p className="text-dark-400 text-sm">{desc}</p>
      <ArrowRight size={16} className="text-primary-400 mt-3 group-hover:translate-x-1 transition-transform" />
    </Link>
  );
}

export default function DashboardPage() {
  const { user } = useAuth();
  const [stats, setStats] = useState(null);
  const [pathway, setPathway] = useState(null);
  const [motivation, setMotivation] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const [pathRes, motivRes] = await Promise.allSettled([
          pathwaysAPI.getMyPathway(),
          motivationAPI.getUserStats(),
        ]);
        if (pathRes.status === 'fulfilled') setPathway(pathRes.value.data);
        if (motivRes.status === 'fulfilled') setMotivation(motivRes.value.data);
      } catch {
        // non-critical
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  const displayName = user?.full_name || user?.username || user?.email?.split('@')[0] || 'Learner';

  return (
    <div className="animate-fade-in-up">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-2">
          Welcome back, {displayName}
        </h1>
        <p className="text-dark-400">Here's your learning overview</p>
      </div>

      {loading ? (
        <div className="flex items-center justify-center py-20">
          <Loader2 className="w-8 h-8 animate-spin text-primary-500" />
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
            <StatCard icon={Flame} label="Day Streak" value={motivation?.streak_days ?? 0} color="bg-orange-500/20 text-orange-400" />
            <StatCard icon={Target} label="Concepts Mastered" value={motivation?.concepts_mastered ?? 0} color="bg-green-500/20 text-green-400" />
            <StatCard icon={Zap} label="Points" value={motivation?.total_points ?? 0} color="bg-yellow-500/20 text-yellow-400" />
            <StatCard icon={Award} label="Level" value={motivation?.level ?? 'Beginner'} color="bg-purple-500/20 text-purple-400" />
          </div>

          {pathway && pathway.pathway && (
            <div className="bg-dark-800 rounded-xl border border-dark-700 p-6 mb-8">
              <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                <BookOpen size={20} className="text-primary-400" /> Your Learning Pathway
              </h2>
              <div className="space-y-3">
                {(pathway.pathway.steps || pathway.pathway.nodes || []).slice(0, 5).map((step, i) => (
                  <div key={i} className="flex items-center gap-3">
                    <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold shrink-0 ${
                      step.completed ? 'bg-green-500 text-white' : 'bg-dark-700 text-dark-400'
                    }`}>
                      {i + 1}
                    </div>
                    <span className={step.completed ? 'text-dark-400 line-through' : 'text-white'}>
                      {step.name || step.concept || step.title || `Step ${i + 1}`}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div>
            <h2 className="text-lg font-semibold text-white mb-4">Quick Actions</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              <QuickAction to="/study" icon={BookOpen} label="Continue Studying" desc="Pick up where you left off" />
              <QuickAction to="/tutor" icon={Bot} label="Ask AI Tutor" desc="Get instant help on any topic" />
              <QuickAction to="/focus" icon={Timer} label="Focus Session" desc="Start a distraction-free session" />
              <QuickAction to="/analytics" icon={BarChart3} label="View Progress" desc="Track your learning analytics" />
              <QuickAction to="/upload" icon={Upload} label="Upload Material" desc="Add PDFs to extract concepts" />
              <QuickAction to="/assessment" icon={Brain} label="My Assessment" desc="Personalized mastery insights & predictions" />
            </div>
          </div>
        </>
      )}
    </div>
  );
}
