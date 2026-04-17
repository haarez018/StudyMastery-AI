import axios from 'axios';

// ✅ USE THIS (Vite uses import.meta.env, NOT process.env)
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

console.log('📡 API URL:', API_URL);

// ── Standard API instance (10s timeout) ─────────────────────────
const api = axios.create({
  baseURL: API_URL,
  timeout: 10000,
  headers: { 'Content-Type': 'application/json' },
});

// ── AI API instance (120s timeout — Ollama can be slow) ─────────
const aiApi = axios.create({
  baseURL: API_URL,
  timeout: 120000,
  headers: { 'Content-Type': 'application/json' },
});

// Shared interceptor factory
function addTokenInterceptor(instance) {
  instance.interceptors.request.use(
    (config) => {
      const token = localStorage.getItem('access_token');
      if (token) {
        config.params = config.params || {};
        config.params.token = token;
      }
      return config;
    },
    (error) => {
      console.error('Request error:', error);
      return Promise.reject(error);
    }
  );

  instance.interceptors.response.use(
    (response) => response,
    (error) => {
      if (error.response?.status === 401) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('user');
        window.location.href = '/login';
        return Promise.reject(new Error('Unauthorized - please login again'));
      }
      if (error.response?.status === 500) {
        console.error('Server error:', error.response.data);
        return Promise.reject(new Error('Server error - please try again'));
      }
      return Promise.reject(error);
    }
  );
}

addTokenInterceptor(api);
addTokenInterceptor(aiApi);

// ==================== AUTH ====================
export const authService = {
  signup: (data) => api.post('/auth/signup', data),
  login: (data) => api.post('/auth/login', data),
  getMe: (token) => api.get('/auth/me', { params: { token } }),
  logout: () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user');
  },
};

// Alias for backward compatibility
export const authAPI = authService;

// ==================== DOCUMENTS ====================
export const documentsAPI = {
  upload: (file, token) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/documents/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      params: { token },
    });
  },
  list: (token) => api.get('/documents/list', { params: { token } }),
  get: (docId, token) => api.get(`/documents/${docId}`, { params: { token } }),
  delete: (docId, token) => api.delete(`/documents/${docId}`, { params: { token } }),
  extractConcepts: (docId, token) => api.post(`/concepts/extract-from-document/${docId}`, {}, { params: { token } }),
};

// ==================== CONCEPTS ====================
export const conceptsAPI = {
  list: (token) => api.get('/concepts/list', { params: { token } }),
  get: (conceptId, token) => api.get(`/concepts/${conceptId}`, { params: { token } }),
  explain: (conceptId, style, token) => api.get(`/concepts/${conceptId}/explain/${style}`, { params: { token } }),
  create: (data, token) => api.post('/concepts/create', data, { params: { token } }),
};

// ==================== STUCK DETECTION ====================
export const stuckAPI = {
  detect: (conceptId, token) => api.post(`/stuck/detect-struggling/${conceptId}`, {}, { params: { token } }),
  getHint: (data, token) => api.post('/stuck/get-hint', data, { params: { token } }),
  escalateMentor: (conceptId, problemDesc, token) => 
    api.post(`/stuck/escalate-mentor/${conceptId}`, { problem_description: problemDesc }, { params: { token } }),
  getSimilar: (conceptId, token) => api.get(`/stuck/similar-problems/${conceptId}`, { params: { token } }),
  changeStrategy: (data, token) => api.post('/stuck/change-strategy', data, { params: { token } }),
};

// ==================== SCHEDULING ====================
export const schedulingAPI = {
  getOptimalTimes: (token) => api.get('/scheduling/optimal-times', { params: { token } }),
  generateSchedule: (hours, token) => 
    api.post('/scheduling/generate-schedule', { hours_per_week: hours }, { params: { token } }),
  getTodaySessions: (token) => api.get('/scheduling/today-sessions', { params: { token } }),
  getConsistency: (token) => api.get('/scheduling/consistency', { params: { token } }),
  getAvailableSlots: (token) => api.get('/scheduling/available-slots', { params: { token } }),
  sendReminder: (userId, token) => api.post(`/scheduling/reminder/${userId}`, {}, { params: { token } }),
};

// ==================== FOCUS MODE ====================
export const focusAPI = {
  startSession: (duration, token) => 
    api.post('/focus/start-session', { duration_minutes: duration }, { params: { token } }),
  getAmbientSounds: (token) => api.get('/focus/ambient-sounds', { params: { token } }),
  enablePomodoro: (work, breakTime, token) => 
    api.post('/focus/enable-pomodoro', { work_minutes: work, break_minutes: breakTime }, { params: { token } }),
  blockDistractions: (token) => api.post('/focus/block-distractions', {}, { params: { token } }),
  getStats: (sessionId, token) => api.get(`/focus/session-stats/${sessionId}`, { params: { token } }),
  endSession: (sessionId, token) => api.post(`/focus/end-session/${sessionId}`, {}, { params: { token } }),
};

// ==================== PEER SUPPORT ====================
export const peerAPI = {
  createPost: (data, token) => api.post('/peer/forum/post', data, { params: { token } }),
  getTopics: (token) => api.get('/peer/forum/topics', { params: { token } }),
  getTrending: (token) => api.get('/peer/forum/trending', { params: { token } }),
  askQuestion: (data, token) => api.post('/peer/question/ask', data, { params: { token } }),
  answerQuestion: (data, token) => api.post('/peer/question/answer', data, { params: { token } }),
  createGroup: (data, token) => api.post('/peer/group/create', data, { params: { token } }),
  joinGroup: (groupId, token) => api.post(`/peer/group/join/${groupId}`, {}, { params: { token } }),
  getReputation: (token) => api.get('/peer/reputation', { params: { token } }),
  getMyGroups: (token) => api.get('/peer/my-groups', { params: { token } }),
};

// ─────────────────────────────────────────────────────────────────────────────
// ★  STREAMING HELPER  — real-time token-by-token responses via SSE
//    Uses native fetch (axios doesn't support ReadableStream well)
// ─────────────────────────────────────────────────────────────────────────────
export async function streamTutorChat({ messages, subject, onToken, onDone, onError }) {
  const token = localStorage.getItem('access_token');
  const base = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

  try {
    const res = await fetch(
      `${base}/tutor/chat-stream?token=${encodeURIComponent(token || '')}`,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ messages, subject }),
      }
    );

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `HTTP ${res.status}`);
    }

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop(); // keep incomplete last line

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue;
        try {
          const data = JSON.parse(line.slice(6));
          if (data.error) { onError?.(new Error(data.error)); return; }
          if (data.token) onToken?.(data.token);
          if (data.done)  { onDone?.(); return; }
        } catch { /* skip malformed lines */ }
      }
    }
    onDone?.();
  } catch (err) {
    onError?.(err);
  }
}

// ==================== AI TUTOR (uses aiApi — 120 s timeout) ====================
export const tutorAPI = {
  // Primary: send full conversation history for natural, context-aware responses
  chat: (messages, subject) =>
    aiApi.post('/tutor/chat', { messages, subject }),

  // Specialised modes
  explain:      (data) => aiApi.post('/tutor/explain', data),
  stepByStep:   (data) => aiApi.post('/tutor/step-by-step', data),
  getFeedback:  (data) => aiApi.post('/tutor/feedback', data),
  generateQuiz: (data) => aiApi.post('/tutor/quiz', data),
  solve:        (data) => aiApi.post('/tutor/solve', data),

  // Meta
  checkAvailability: () => aiApi.get('/tutor/availability'),
  getFeatures:       () => aiApi.get('/tutor/features'),

  // ★ New features
  generateFlashcards: (data) => aiApi.post('/tutor/flashcards', data),
  teachMe:            (data) => aiApi.post('/tutor/teach-me', data),
  practice:           (data) => aiApi.post('/tutor/practice', data),

  // Legacy (kept for backward compatibility)
  askQuestion: (data) => aiApi.post('/tutor/ask-question', data),
};

// ==================== ANALYTICS ====================
export const analyticsAPI = {
  getHeatmap: (token) => api.get('/analytics/heatmap', { params: { token } }),
  getMastery: (token) => api.get('/analytics/mastery-matrix', { params: { token } }),
  getTrends: (token) => api.get('/analytics/trends', { params: { token } }),
  getComprehensive: (token) => api.get('/analytics/comprehensive-dashboard', { params: { token } }),
  getGrowthInsights: (token) => api.get('/analytics/growth-insights', { params: { token } }),
  export: (format, token) => api.get(`/analytics/export?format=${format}`, { params: { token } }),
};

// ==================== CAREER ====================
export const careerAPI = {
  mapConceptToCareers: (data, token) => api.post('/career/concept-to-careers', data, { params: { token } }),
  getNarrative: (data, token) => api.post('/career/narrative', data, { params: { token } }),
  getLearningPath: (data, token) => api.post('/career/learning-path', data, { params: { token } }),
  getMatchScore: (data, token) => api.post('/career/match-score', data, { params: { token } }),
  getIndustryInsights: (industry, token) => api.get(`/career/industry-insights/${industry}`, { params: { token } }),
  getPopularCareers: (token) => api.get('/career/popular-careers', { params: { token } }),
};

// ==================== PATHWAYS ====================
export const pathwaysAPI = {
  generate: (data, token) => api.post('/pathways/generate', data, { params: { token } }),
  recommendNext: (token) => api.get('/pathways/recommend-next', { params: { token } }),
  getReadiness: (conceptId, token) => api.get(`/pathways/readiness/${conceptId}`, { params: { token } }),
  adjustDifficulty: (conceptId, token) => api.post(`/pathways/adjust-difficulty/${conceptId}`, {}, { params: { token } }),
  getMyPathway: (token) => api.get('/pathways/my-pathway', { params: { token } }),
  getPathwayNarrative: (token) => api.get('/pathways/pathway-narrative', { params: { token } }),
};

// ==================== SIMULATIONS ====================
export const simulationsAPI = {
  generateScenario: (data, token) => api.post('/simulations/generate-scenario', data, { params: { token } }),
  generateLab: (data, token) => api.post('/simulations/generate-lab', data, { params: { token } }),
  evaluateAction: (data, token) => api.post('/simulations/evaluate-action', data, { params: { token } }),
  recordCompletion: (data, token) => api.post('/simulations/record-completion', data, { params: { token } }),
  getRealWorldApp: (data, token) => api.post('/simulations/real-world-application', data, { params: { token } }),
};

// ==================== ASSESSMENT ====================
export const assessmentAPI = {
  getMastery: (conceptId, token) => api.get(`/assessment/mastery/${conceptId}`, { params: { token } }),
  getRetention: (conceptId, token) => api.get(`/assessment/retention/${conceptId}`, { params: { token } }),
  getExamPrediction: (token) => api.post('/assessment/exam-prediction', null, { params: { token } }),
  getDashboard: (token) => api.get('/assessment/dashboard', { params: { token } }),
  getWeakAreas: (token) => api.get('/assessment/weak-areas', { params: { token } }),
  getProgress: (days, token) => api.get('/assessment/progress', { params: { token, days: days || 30 } }),
  getReport: (token) => api.get('/assessment/comprehensive-report', { params: { token } }),
};

// ==================== MOTIVATION ====================
export const motivationAPI = {
  getUserStats: (token) => api.get('/motivation/user-stats', { params: { token } }),
  checkAchievement: (token) => api.post('/motivation/check-achievement', {}, { params: { token } }),
  getDailyChallenge: (token) => api.get('/motivation/daily-challenge', { params: { token } }),
  getCelebration: (type, token) => api.get(`/motivation/celebration/${type}`, { params: { token } }),
  getLeaderboard: (token) => api.get('/motivation/leaderboard', { params: { token } }),
  getMotivationBoost: (token) => api.get('/motivation/motivation-boost', { params: { token } }),
};

// ==================== HEALTH ====================
export const healthAPI = {
  check: () => api.get('/health'),
  getInfo: () => api.get('/info'),
  getMetrics: () => api.get('/metrics'),
};

// Export default api instance for custom requests
export default api;