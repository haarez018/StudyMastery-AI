import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { GraduationCap, Mail, Lock, User, ArrowRight, Loader2 } from 'lucide-react';

export default function SignupPage() {
  const [form, setForm] = useState({ email: '', username: '', full_name: '', password: '', confirmPassword: '' });
  const [localError, setLocalError] = useState('');
  const [success, setSuccess] = useState(false);
  const { signup, loading, error, setError } = useAuth();
  const navigate = useNavigate();

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
    setLocalError('');
    setError(null);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (form.password !== form.confirmPassword) {
      setLocalError('Passwords do not match');
      return;
    }
    if (form.password.length < 8) {
      setLocalError('Password must be at least 8 characters');
      return;
    }
    try {
      await signup({
        email: form.email,
        username: form.username,
        full_name: form.full_name,
        password: form.password,
      });
      setSuccess(true);
      setTimeout(() => navigate('/login'), 1500);
    } catch {
      // error set in context
    }
  };

  const displayError = localError || error;

  return (
    <div className="min-h-screen bg-dark-900 flex items-center justify-center p-4">
      <div className="w-full max-w-md animate-fade-in-up">
        <div className="text-center mb-8">
          <GraduationCap className="w-16 h-16 text-primary-500 mx-auto mb-4" />
          <h1 className="text-3xl font-bold text-white mb-2">Join StudyMasteryAI</h1>
          <p className="text-dark-400">Start your personalized learning journey</p>
        </div>

        <div className="bg-dark-800 rounded-2xl border border-dark-700 p-8">
          <h2 className="text-xl font-semibold text-white mb-6">Create account</h2>

          {success && (
            <div className="bg-green-500/10 border border-green-500/30 text-green-400 px-4 py-3 rounded-lg mb-4 text-sm">
              Account created! Redirecting to login...
            </div>
          )}

          {displayError && (
            <div className="bg-red-500/10 border border-red-500/30 text-red-400 px-4 py-3 rounded-lg mb-4 text-sm">
              {displayError}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="text-sm text-dark-400 mb-1 block">Full Name</label>
              <div className="relative">
                <User className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-dark-500" />
                <input name="full_name" value={form.full_name} onChange={handleChange} placeholder="John Doe" required className="pl-10" />
              </div>
            </div>
            <div>
              <label className="text-sm text-dark-400 mb-1 block">Username</label>
              <div className="relative">
                <User className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-dark-500" />
                <input name="username" value={form.username} onChange={handleChange} placeholder="johndoe" required className="pl-10" />
              </div>
            </div>
            <div>
              <label className="text-sm text-dark-400 mb-1 block">Email</label>
              <div className="relative">
                <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-dark-500" />
                <input name="email" type="email" value={form.email} onChange={handleChange} placeholder="you@example.com" required className="pl-10" />
              </div>
            </div>
            <div>
              <label className="text-sm text-dark-400 mb-1 block">Password</label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-dark-500" />
                <input name="password" type="password" value={form.password} onChange={handleChange} placeholder="Min 8 characters" required className="pl-10" />
              </div>
            </div>
            <div>
              <label className="text-sm text-dark-400 mb-1 block">Confirm Password</label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-dark-500" />
                <input name="confirmPassword" type="password" value={form.confirmPassword} onChange={handleChange} placeholder="Re-enter password" required className="pl-10" />
              </div>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-primary-600 hover:bg-primary-700 text-white font-medium py-3 rounded-lg flex items-center justify-center gap-2 transition-all disabled:opacity-50"
            >
              {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <>Create Account <ArrowRight size={18} /></>}
            </button>
          </form>

          <p className="text-center text-dark-400 text-sm mt-6">
            Already have an account?{' '}
            <Link to="/login" className="text-primary-400 hover:text-primary-300 font-medium">Sign in</Link>
          </p>
        </div>
      </div>
    </div>
  );
}
