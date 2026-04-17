import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import {
  BookOpen, Play, Lightbulb, Target, ChevronRight, Loader2,
  Brain, Sparkles, GraduationCap, RefreshCw
} from 'lucide-react';
import { pathwaysAPI, conceptsAPI, simulationsAPI, assessmentAPI } from '../services/api';

export default function StudyPage() {
  const { token } = useAuth();
  const [tab, setTab] = useState('pathway');
  const [pathway, setPathway] = useState(null);
  const [concepts, setConcepts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedConcept, setSelectedConcept] = useState(null);
  const [explanation, setExplanation] = useState('');
  const [explainLoading, setExplainLoading] = useState(false);
  const [quiz, setQuiz] = useState(null);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [pathRes, conceptRes] = await Promise.allSettled([
        pathwaysAPI.getMyPathway(),
        conceptsAPI.list(),
      ]);
      if (pathRes.status === 'fulfilled') setPathway(pathRes.value.data);
      if (conceptRes.status === 'fulfilled') {
        const data = conceptRes.value.data;
        setConcepts(Array.isArray(data) ? data : data.concepts || []);
      }
    } catch {
      // ignore
    } finally {
      setLoading(false);
    }
  };

  const explainConcept = async (concept, style = 'logical') => {
    setExplainLoading(true);
    setSelectedConcept(concept);
    setExplanation('');
    try {
      const res = await conceptsAPI.explain(concept.id, style);
      setExplanation(res.data.explanation || res.data.content || JSON.stringify(res.data));
    } catch {
      setExplanation('Failed to load explanation. Make sure your AI API key is configured.');
    } finally {
      setExplainLoading(false);
    }
  };

  const generatePathway = async () => {
    setLoading(true);
    try {
      const res = await pathwaysAPI.generate({ goal: 'master all concepts', difficulty: 'intermediate' });
      setPathway(res.data);
    } catch {
      // ignore
    } finally {
      setLoading(false);
    }
  };

  const tabs = [
    { id: 'pathway', label: 'Learning Pathway', icon: Target },
    { id: 'concepts', label: 'Concepts', icon: BookOpen },
    { id: 'explain', label: 'AI Explain', icon: Lightbulb },
  ];

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 className="w-8 h-8 animate-spin text-primary-500" />
      </div>
    );
  }

  return (
    <div className="animate-fade-in-up">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-white mb-2">Study Hub</h1>
        <p className="text-dark-400">Your personalized learning center</p>
      </div>

      <div className="flex gap-2 mb-6 overflow-x-auto pb-2">
        {tabs.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            onClick={() => setTab(id)}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium whitespace-nowrap transition-all ${
              tab === id
                ? 'bg-primary-600 text-white'
                : 'bg-dark-800 text-dark-400 hover:text-white hover:bg-dark-700'
            }`}
          >
            <Icon size={16} /> {label}
          </button>
        ))}
      </div>

      {tab === 'pathway' && (
        <div className="space-y-4">
          {pathway?.pathway ? (
            <>
              <div className="bg-dark-800 rounded-xl border border-dark-700 p-6">
                <div className="flex items-center justify-between mb-4">
                  <h2 className="text-lg font-semibold text-white flex items-center gap-2">
                    <Target size={20} className="text-primary-400" /> Your Pathway
                  </h2>
                  <button onClick={generatePathway} className="text-sm text-primary-400 hover:text-primary-300 flex items-center gap-1">
                    <RefreshCw size={14} /> Regenerate
                  </button>
                </div>
                <div className="space-y-3">
                  {(pathway.pathway.steps || pathway.pathway.nodes || []).map((step, i) => (
                    <div
                      key={i}
                      className="flex items-center gap-4 p-3 rounded-lg bg-dark-700/50 hover:bg-dark-700 cursor-pointer transition-all"
                      onClick={() => step.concept_id && explainConcept({ id: step.concept_id, name: step.name || step.concept })}
                    >
                      <div className={`w-10 h-10 rounded-full flex items-center justify-center text-sm font-bold shrink-0 ${
                        step.completed ? 'bg-green-500 text-white' : 'bg-primary-600/20 text-primary-400'
                      }`}>
                        {step.completed ? '✓' : i + 1}
                      </div>
                      <div className="flex-1">
                        <p className={`font-medium ${step.completed ? 'text-dark-400' : 'text-white'}`}>
                          {step.name || step.concept || step.title || `Step ${i + 1}`}
                        </p>
                        {step.description && <p className="text-dark-400 text-sm">{step.description}</p>}
                      </div>
                      <ChevronRight size={16} className="text-dark-500" />
                    </div>
                  ))}
                </div>
              </div>
            </>
          ) : (
            <div className="bg-dark-800 rounded-xl border border-dark-700 p-8 text-center">
              <GraduationCap size={48} className="text-dark-500 mx-auto mb-4" />
              <h3 className="text-white text-lg font-medium mb-2">No Pathway Yet</h3>
              <p className="text-dark-400 mb-4">Generate an AI-powered learning pathway tailored to your goals</p>
              <button
                onClick={generatePathway}
                className="bg-primary-600 hover:bg-primary-700 text-white px-6 py-2.5 rounded-lg font-medium transition-all inline-flex items-center gap-2"
              >
                <Sparkles size={18} /> Generate Pathway
              </button>
            </div>
          )}
        </div>
      )}

      {tab === 'concepts' && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {concepts.length > 0 ? concepts.map((concept) => (
            <div
              key={concept.id}
              className="bg-dark-800 rounded-xl border border-dark-700 p-5 hover:border-primary-500/50 cursor-pointer transition-all"
              onClick={() => { setTab('explain'); explainConcept(concept); }}
            >
              <div className="flex items-start justify-between mb-2">
                <h3 className="text-white font-medium">{concept.name}</h3>
                <span className={`text-xs px-2 py-1 rounded-full ${
                  concept.difficulty === 'beginner' ? 'bg-green-500/20 text-green-400' :
                  concept.difficulty === 'intermediate' ? 'bg-yellow-500/20 text-yellow-400' :
                  'bg-red-500/20 text-red-400'
                }`}>
                  {concept.difficulty || 'intermediate'}
                </span>
              </div>
              <p className="text-dark-400 text-sm line-clamp-2">{concept.description || 'Click to explore this concept'}</p>
              {concept.category && (
                <span className="text-xs text-primary-400 mt-2 block">{concept.category}</span>
              )}
            </div>
          )) : (
            <div className="col-span-2 bg-dark-800 rounded-xl border border-dark-700 p-8 text-center">
              <BookOpen size={48} className="text-dark-500 mx-auto mb-4" />
              <h3 className="text-white text-lg font-medium mb-2">No Concepts Yet</h3>
              <p className="text-dark-400">Upload a PDF or create concepts to get started</p>
            </div>
          )}
        </div>
      )}

      {tab === 'explain' && (
        <div className="bg-dark-800 rounded-xl border border-dark-700 p-6">
          {selectedConcept ? (
            <>
              <h2 className="text-xl font-semibold text-white mb-2 flex items-center gap-2">
                <Brain size={22} className="text-primary-400" />
                {selectedConcept.name}
              </h2>
              <div className="flex gap-2 mb-4">
                {['logical', 'visual', 'emotional', 'kinesthetic'].map(style => (
                  <button
                    key={style}
                    onClick={() => explainConcept(selectedConcept, style)}
                    className="text-xs px-3 py-1.5 rounded-full bg-dark-700 text-dark-400 hover:text-white hover:bg-dark-600 transition-all capitalize"
                  >
                    {style}
                  </button>
                ))}
              </div>
              {explainLoading ? (
                <div className="flex items-center gap-2 text-dark-400 py-8">
                  <Loader2 className="w-5 h-5 animate-spin" /> Generating explanation...
                </div>
              ) : (
                <div className="prose prose-invert max-w-none">
                  <p className="text-dark-200 whitespace-pre-wrap leading-relaxed">{explanation}</p>
                </div>
              )}
            </>
          ) : (
            <div className="text-center py-8">
              <Lightbulb size={48} className="text-dark-500 mx-auto mb-4" />
              <p className="text-dark-400">Select a concept from the Concepts tab to get an AI explanation</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
