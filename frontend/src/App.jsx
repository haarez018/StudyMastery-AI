import { Routes, Route, Navigate, NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from './context/AuthContext';
import { useState } from 'react';
import {
  LayoutDashboard, BookOpen, Bot, BarChart3, Timer,
  Upload, LogOut, Menu, X, GraduationCap, Brain
} from 'lucide-react';

import LoginPage from './pages/LoginPage';
import SignupPage from './pages/SignupPage';
import DashboardPage from './pages/DashboardPage';
import StudyPage from './pages/StudyPage';
import AITutorPage from './pages/AITutorPage';
import AnalyticsPage from './pages/AnalyticsPage';
import FocusModePage from './pages/FocusModePage';
import UploadPage from './pages/UploadPage';
import AssessmentPage from './pages/AssessmentPage';

function ProtectedRoute({ children }) {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? children : <Navigate to="/login" />;
}

const navItems = [
  { path: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { path: '/assessment', label: 'Assessment', icon: Brain },
  { path: '/study', label: 'Study Hub', icon: BookOpen },
  { path: '/tutor', label: 'AI Tutor', icon: Bot },
  { path: '/analytics', label: 'Analytics', icon: BarChart3 },
  { path: '/focus', label: 'Focus Mode', icon: Timer },
  { path: '/upload', label: 'Upload', icon: Upload },
];

function Sidebar({ collapsed, setCollapsed }) {
  const { logout, user } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <aside className={`fixed top-0 left-0 h-screen bg-dark-800 border-r border-dark-700 flex flex-col z-50 transition-all duration-300 ${collapsed ? 'w-16' : 'w-60'}`}>
      <div className="flex items-center gap-3 p-4 border-b border-dark-700">
        <GraduationCap className="w-8 h-8 text-primary-500 shrink-0" />
        {!collapsed && <span className="text-lg font-bold text-white whitespace-nowrap">StudyMasteryAI</span>}
        <button
          onClick={() => setCollapsed(!collapsed)}
          className="ml-auto text-dark-400 hover:text-white p-1"
        >
          {collapsed ? <Menu size={18} /> : <X size={18} />}
        </button>
      </div>

      <nav className="flex-1 py-4 space-y-1 px-2 overflow-y-auto">
        {navItems.map(({ path, label, icon: Icon }) => (
          <NavLink
            key={path}
            to={path}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-lg transition-all ${
                isActive
                  ? 'bg-primary-600 text-white shadow-lg shadow-primary-600/20'
                  : 'text-dark-400 hover:text-white hover:bg-dark-700'
              }`
            }
          >
            <Icon size={20} className="shrink-0" />
            {!collapsed && <span className="text-sm font-medium">{label}</span>}
          </NavLink>
        ))}
      </nav>

      <div className="p-3 border-t border-dark-700">
        {!collapsed && user && (
          <p className="text-xs text-dark-400 mb-2 truncate px-2">{user.email}</p>
        )}
        <button
          onClick={handleLogout}
          className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-red-400 hover:bg-red-500/10 hover:text-red-300 w-full transition-all"
        >
          <LogOut size={20} className="shrink-0" />
          {!collapsed && <span className="text-sm font-medium">Logout</span>}
        </button>
      </div>
    </aside>
  );
}

function AppLayout({ children }) {
  const [collapsed, setCollapsed] = useState(false);

  return (
    <div className="min-h-screen bg-dark-900">
      <Sidebar collapsed={collapsed} setCollapsed={setCollapsed} />
      <main className={`transition-all duration-300 min-h-screen ${collapsed ? 'ml-16' : 'ml-60'}`}>
        <div className="p-6 max-w-7xl mx-auto">
          {children}
        </div>
      </main>
    </div>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/signup" element={<SignupPage />} />
      <Route path="/dashboard" element={<ProtectedRoute><AppLayout><DashboardPage /></AppLayout></ProtectedRoute>} />
      <Route path="/assessment" element={<ProtectedRoute><AppLayout><AssessmentPage /></AppLayout></ProtectedRoute>} />
      <Route path="/study" element={<ProtectedRoute><AppLayout><StudyPage /></AppLayout></ProtectedRoute>} />
      <Route path="/tutor" element={<ProtectedRoute><AppLayout><AITutorPage /></AppLayout></ProtectedRoute>} />
      <Route path="/analytics" element={<ProtectedRoute><AppLayout><AnalyticsPage /></AppLayout></ProtectedRoute>} />
      <Route path="/focus" element={<ProtectedRoute><AppLayout><FocusModePage /></AppLayout></ProtectedRoute>} />
      <Route path="/upload" element={<ProtectedRoute><AppLayout><UploadPage /></AppLayout></ProtectedRoute>} />
      <Route path="*" element={<Navigate to="/dashboard" />} />
    </Routes>
  );
}
