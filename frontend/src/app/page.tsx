'use client';

import { useState } from 'react';
import { useAuth } from '@/lib/auth-context';
import { api, SymptomCheckResponse, ApiError } from '@/lib/api';

export default function Home() {
  const { user, loading, login, register, logout } = useAuth();
  const [authMode, setAuthMode] = useState<'login' | 'register'>('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [authError, setAuthError] = useState('');
  const [authLoading, setAuthLoading] = useState(false);

  // Symptom check state
  const [symptoms, setSymptoms] = useState<string[]>([]);
  const [symptomInput, setSymptomInput] = useState('');
  const [checkResult, setCheckResult] = useState<SymptomCheckResponse | null>(null);
  const [checkLoading, setCheckLoading] = useState(false);
  const [checkError, setCheckError] = useState('');
  const [history, setHistory] = useState<SymptomCheckResponse[]>([]);
  const [showHistory, setShowHistory] = useState(false);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [historyError, setHistoryError] = useState('');

  const handleAuth = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthError('');
    setAuthLoading(true);

    try {
      if (authMode === 'login') {
        await login(email, password);
      } else {
        await register(email, password, fullName);
      }
    } catch (error) {
      if (error instanceof ApiError) {
        setAuthError(error.message);
      } else {
        setAuthError('An error occurred');
      }
    } finally {
      setAuthLoading(false);
    }
  };

  const addSymptom = () => {
    if (symptomInput.trim() && !symptoms.includes(symptomInput.trim())) {
      setSymptoms([...symptoms, symptomInput.trim()]);
      setSymptomInput('');
    }
  };

  const removeSymptom = (symptom: string) => {
    setSymptoms(symptoms.filter(s => s !== symptom));
  };

  const handleSymptomCheck = async () => {
    if (symptoms.length === 0) {
      setCheckError('Please add at least one symptom');
      return;
    }

    setCheckLoading(true);
    setCheckError('');
    setCheckResult(null);

    try {
      const result = await api.createSymptomCheck({ symptoms });
      setCheckResult(result);
      setSymptoms([]);
    } catch (error) {
      if (error instanceof ApiError) {
        setCheckError(error.message);
      } else {
        setCheckError('An error occurred');
      }
    } finally {
      setCheckLoading(false);
    }
  };

  const loadHistory = async () => {
    setHistoryLoading(true);
    setHistoryError('');
    try {
      const historyData = await api.getSymptomCheckHistory();
      setHistory(historyData);
      setShowHistory(true);
    } catch (error) {
      console.error('Failed to load history:', error);
      if (error instanceof ApiError) {
        setHistoryError(error.message);
      } else {
        setHistoryError('Failed to load history');
      }
    } finally {
      setHistoryLoading(false);
    }
  };

  if (loading) {
    return (
      <main className="flex min-h-screen items-center justify-center">
        <div className="text-xl">Loading...</div>
      </main>
    );
  }

  if (!user) {
    return (
      <main className="flex min-h-screen flex-col items-center justify-center p-6 bg-gradient-to-b from-blue-50 to-white">
        <div className="w-full max-w-md bg-white rounded-lg shadow-lg p-8">
          <h1 className="text-3xl font-bold text-center mb-6 text-blue-600">
            AI Health Assistant
          </h1>

          <div className="flex gap-2 mb-6">
            <button
              onClick={() => setAuthMode('login')}
              className={`flex-1 py-2 rounded ${
                authMode === 'login'
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-200 text-gray-700'
              }`}
            >
              Login
            </button>
            <button
              onClick={() => setAuthMode('register')}
              className={`flex-1 py-2 rounded ${
                authMode === 'register'
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-200 text-gray-700'
              }`}
            >
              Register
            </button>
          </div>

          <form onSubmit={handleAuth} className="space-y-4">
            {authMode === 'register' && (
              <div>
                <label className="block text-sm font-medium mb-1">Full Name</label>
                <input
                  type="text"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  className="w-full px-4 py-2 border rounded focus:ring-2 focus:ring-blue-500"
                  required
                />
              </div>
            )}

            <div>
              <label className="block text-sm font-medium mb-1">Email</label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full px-4 py-2 border rounded focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-1">Password</label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full px-4 py-2 border rounded focus:ring-2 focus:ring-blue-500"
                required
                minLength={8}
              />
            </div>

            {authError && (
              <div className="text-red-600 text-sm bg-red-50 p-3 rounded">
                {authError}
              </div>
            )}

            <button
              type="submit"
              disabled={authLoading}
              className="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700 disabled:bg-gray-400"
            >
              {authLoading ? 'Processing...' : authMode === 'login' ? 'Login' : 'Register'}
            </button>
          </form>
        </div>
      </main>
    );
  }

  return (
    <main className="min-h-screen bg-gradient-to-b from-blue-50 to-white p-6">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
          <div className="flex justify-between items-center">
            <div>
              <h1 className="text-3xl font-bold text-blue-600">AI Health Assistant</h1>
              <p className="text-gray-600 mt-1">Welcome, {user.full_name}</p>
            </div>
            <div className="flex gap-3">
              <button
                onClick={loadHistory}
                disabled={historyLoading}
                className="px-4 py-2 bg-blue-100 text-blue-700 rounded hover:bg-blue-200 disabled:bg-gray-300 disabled:text-gray-500"
              >
                {historyLoading ? 'Loading...' : 'View History'}
              </button>
              <button
                onClick={logout}
                className="px-4 py-2 bg-red-100 text-red-700 rounded hover:bg-red-200"
              >
                Logout
              </button>
            </div>
          </div>
        </div>

        {/* Symptom Input */}
        <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
          <h2 className="text-2xl font-bold mb-4">Check Your Symptoms</h2>

          <div className="flex gap-2 mb-4">
            <input
              type="text"
              value={symptomInput}
              onChange={(e) => setSymptomInput(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addSymptom())}
              placeholder="Enter a symptom (e.g., fever, cough)"
              className="flex-1 px-4 py-2 border rounded focus:ring-2 focus:ring-blue-500"
            />
            <button
              onClick={addSymptom}
              className="px-6 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
            >
              Add
            </button>
          </div>

          {symptoms.length > 0 && (
            <div className="mb-4">
              <h3 className="font-semibold mb-2">Your Symptoms:</h3>
              <div className="flex flex-wrap gap-2">
                {symptoms.map((symptom) => (
                  <span
                    key={symptom}
                    className="bg-blue-100 text-blue-800 px-3 py-1 rounded-full flex items-center gap-2"
                  >
                    {symptom}
                    <button
                      onClick={() => removeSymptom(symptom)}
                      className="text-blue-600 hover:text-blue-800 font-bold"
                    >
                      ×
                    </button>
                  </span>
                ))}
              </div>
            </div>
          )}

          {checkError && (
            <div className="mb-4 text-red-600 bg-red-50 p-3 rounded">
              {checkError}
            </div>
          )}

          <button
            onClick={handleSymptomCheck}
            disabled={checkLoading || symptoms.length === 0}
            className="w-full bg-green-600 text-white py-3 rounded-lg hover:bg-green-700 disabled:bg-gray-400 font-semibold"
          >
            {checkLoading ? 'Analyzing...' : 'Analyze Symptoms'}
          </button>
        </div>

        {/* Results */}
        {checkResult && !showHistory && (
          <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
            <h2 className="text-2xl font-bold mb-4">Analysis Results</h2>

            {checkResult.is_emergency && checkResult.emergency_alert && (
              <div className="bg-red-100 border-2 border-red-600 rounded-lg p-4 mb-6">
                <h3 className="text-xl font-bold text-red-800 mb-2">
                  🚨 EMERGENCY ALERT
                </h3>
                <p className="font-semibold text-red-900 mb-2">
                  {checkResult.emergency_alert.rule_name}
                </p>
                <p className="text-red-800 mb-2">
                  {checkResult.emergency_alert.warning}
                </p>
                <p className="text-red-900 font-semibold bg-red-200 p-3 rounded">
                  ⚠️ {checkResult.emergency_alert.action_required}
                </p>
              </div>
            )}

            {!checkResult.is_emergency && checkResult.possible_conditions.length > 0 && (
              <div>
                <h3 className="text-lg font-semibold mb-3">Possible Conditions:</h3>
                <div className="space-y-3">
                  {checkResult.possible_conditions.map((condition, index) => (
                    <div
                      key={condition.condition_id}
                      className="border rounded-lg p-4 hover:bg-gray-50"
                    >
                      <div className="flex justify-between items-start mb-2">
                        <h4 className="font-bold text-lg">
                          {index + 1}. {condition.condition_name}
                          {condition.common_name && (
                            <span className="text-gray-600 font-normal text-sm ml-2">
                              ({condition.common_name})
                            </span>
                          )}
                        </h4>
                        <span className={`px-3 py-1 rounded-full text-sm font-semibold ${
                          condition.severity === 'high' || condition.severity === 'critical'
                            ? 'bg-red-100 text-red-800'
                            : condition.severity === 'moderate'
                            ? 'bg-yellow-100 text-yellow-800'
                            : 'bg-green-100 text-green-800'
                        }`}>
                          {condition.severity}
                        </span>
                      </div>
                      <div className="text-sm text-gray-600 mb-2">
                        Confidence: {(condition.confidence_score * 100).toFixed(0)}%
                      </div>
                      <div className="text-sm">
                        <span className="font-semibold">Matched symptoms:</span>{' '}
                        {condition.matched_symptoms.join(', ')}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="mt-6 p-4 bg-yellow-50 border border-yellow-200 rounded">
              <p className="text-sm text-gray-700">
                <strong>Medical Disclaimer:</strong> {checkResult.medical_disclaimer}
              </p>
            </div>
          </div>
        )}

        {/* History */}
        {showHistory && (
          <div className="bg-white rounded-lg shadow-lg p-6">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-2xl font-bold">Symptom Check History</h2>
              <button
                onClick={() => {
                  setShowHistory(false);
                  setHistoryError('');
                }}
                className="px-4 py-2 bg-gray-200 text-gray-700 rounded hover:bg-gray-300"
              >
                ← Back
              </button>
            </div>

            {historyError && (
              <div className="mb-4 text-red-600 bg-red-50 p-3 rounded">
                {historyError}
              </div>
            )}

            {history.length === 0 ? (
              <div className="text-center py-8">
                <p className="text-gray-600 text-lg">No symptom checks yet.</p>
                <p className="text-gray-500 text-sm mt-2">
                  Your symptom check history will appear here after you analyze symptoms.
                </p>
              </div>
            ) : (
              <div className="space-y-4">
                {history.map((check, index) => (
                  <div
                    key={check.id}
                    className="border-2 rounded-lg p-4 hover:bg-gray-50 transition-colors"
                  >
                    <div className="flex justify-between items-start mb-3">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-2">
                          <span className="text-lg font-bold text-gray-800">
                            Check #{history.length - index}
                          </span>
                          <span className="text-sm text-gray-500">
                            {new Date(check.created_at).toLocaleDateString('en-US', {
                              year: 'numeric',
                              month: 'short',
                              day: 'numeric',
                              hour: '2-digit',
                              minute: '2-digit'
                            })}
                          </span>
                        </div>
                        
                        <div className="bg-blue-50 rounded p-3 mb-2">
                          <p className="text-sm font-semibold text-gray-700 mb-1">
                            Symptoms Reported:
                          </p>
                          <div className="flex flex-wrap gap-2">
                            {check.reported_symptoms.map((symptom) => (
                              <span
                                key={symptom}
                                className="bg-blue-200 text-blue-900 px-2 py-1 rounded text-sm"
                              >
                                {symptom}
                              </span>
                            ))}
                          </div>
                        </div>

                        {check.possible_conditions && check.possible_conditions.length > 0 && (
                          <div className="mt-2">
                            <p className="text-sm font-semibold text-gray-700 mb-1">
                              Top Condition:
                            </p>
                            <p className="text-sm text-gray-800">
                              {check.possible_conditions[0].condition_name}
                              {check.possible_conditions[0].common_name && 
                                ` (${check.possible_conditions[0].common_name})`}
                            </p>
                          </div>
                        )}
                      </div>

                      {check.is_emergency && (
                        <span className="bg-red-100 text-red-800 px-3 py-1 rounded-full text-sm font-bold whitespace-nowrap ml-4">
                          🚨 Emergency
                        </span>
                      )}
                    </div>

                    <div className="text-xs text-gray-500 italic border-t pt-2 mt-2">
                      {check.medical_disclaimer}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </main>
  );
}
