'use client';

// MediNova AI - Pakistan Health Assistant
import { useState, useEffect } from 'react';
import { useAuth } from '@/lib/auth-context';
import { api, SymptomCheckResponse, ApiError } from '@/lib/api';
import BodyMap from '@/components/BodyMap';
import VoiceInput from '@/components/VoiceInput';
import HospitalFinder from '@/components/HospitalFinder';
import SeasonalAlerts from '@/components/SeasonalAlerts';

// Pakistan cities with Rescue 1122 availability
const PAKISTAN_CITIES = [
  { name: 'Abbottabad', has1122: true, province: 'KP' },
  { name: 'Islamabad', has1122: true, province: 'ICT' },
  { name: 'Rawalpindi', has1122: true, province: 'Punjab' },
  { name: 'Lahore', has1122: true, province: 'Punjab' },
  { name: 'Karachi', has1122: false, province: 'Sindh' }, // Uses 115
  { name: 'Peshawar', has1122: true, province: 'KP' },
  { name: 'Quetta', has1122: true, province: 'Balochistan' },
  { name: 'Multan', has1122: true, province: 'Punjab' },
  { name: 'Mianwali', has1122: true, province: 'Punjab' },
  { name: 'Faisalabad', has1122: true, province: 'Punjab' },
  { name: 'Swat', has1122: true, province: 'KP' },
  { name: 'Gilgit', has1122: false, province: 'GB' },
  { name: 'Hyderabad', has1122: false, province: 'Sindh' },
  { name: 'Sialkot', has1122: true, province: 'Punjab' },
  { name: 'Gujranwala', has1122: true, province: 'Punjab' },
  { name: 'Sargodha', has1122: true, province: 'Punjab' },
];

// Urdu translations for core UI
const translations = {
  en: {
    welcomeBack: 'Welcome back!',
    checkSymptoms: 'Check Symptoms',
    history: 'History',
    logout: 'Logout',
    totalChecks: 'Total Checks',
    symptomsLogged: 'Symptoms Logged',
    emergencyAlerts: 'Emergency Alerts',
    lastCheck: 'Last Check',
    enterSymptoms: 'Enter your symptoms',
    addSymptom: 'Add Symptom',
    checkNow: 'Check Now',
    analysisResults: 'Analysis Results',
    possibleConditions: 'Possible Conditions',
    recommendations: 'Treatment & Care Recommendations',
    medicalDisclaimer: 'Medical Disclaimer',
    emergencyCall: 'In a medical emergency, call',
    selectCity: 'Select Your City',
    language: 'Language',
    recommendedSpecialist: 'Recommended Specialist',
    triageLevel: 'Triage Level',
    selfCareGuidance: 'Self-Care Guidance',
    routineDoctor: 'Routine Doctor Consultation',
    urgentCare: 'Urgent Medical Attention',
    emergency: 'Medical Emergency',
    noneYet: 'None yet',
    quickAdd: 'Quick add:',
    addOneSymptom: 'Add at least 1 symptom above to run AI analysis.',
  },
  ur: {
    welcomeBack: '!خوش آمدید',
    checkSymptoms: 'علامات جانچیں',
    history: 'تاریخ',
    logout: 'لاگ آؤٹ',
    totalChecks: 'کل جانچیں',
    symptomsLogged: 'علامات ریکارڈ',
    emergencyAlerts: 'ایمرجنسی الرٹ',
    lastCheck: 'آخری جانچ',
    enterSymptoms: 'اپنی علامات درج کریں',
    addSymptom: 'علامت شامل کریں',
    checkNow: 'ابھی جانچیں',
    analysisResults: 'تجزیہ کے نتائج',
    possibleConditions: 'ممکنہ بیماریاں',
    recommendations: 'علاج اور نگہداشت کی سفارشات',
    medicalDisclaimer: 'طبی اعلامیہ',
    emergencyCall: 'طبی ایمرجنسی میں کال کریں',
    selectCity: 'اپنا شہر منتخب کریں',
    language: 'زبان',
    recommendedSpecialist: 'تجویز کردہ ماہر',
    triageLevel: 'ٹرائیج لیول',
    selfCareGuidance: 'خود کی دیکھ بھال',
    routineDoctor: 'معمول کا ڈاکٹر مشاورت',
    urgentCare: 'فوری طبی توجہ',
    emergency: 'طبی ایمرجنسی',
    noneYet: 'ابھی تک نہیں',
    quickAdd: 'فوری شامل کریں:',
    addOneSymptom: 'AI تجزیہ شروع کرنے کے لیے اوپر کم از کم 1 علامت شامل کریں۔',
  },
};

// Specialist translations
const specialistTranslations: Record<string, string> = {
  'Cardiologist': 'ماہر قلب',
  'Pulmonologist': 'ماہر پھیپھڑے',
  'Gastroenterologist': 'ماہر معدہ',
  'Neurologist': 'ماہر اعصاب',
  'Dermatologist': 'ماہر جلد',
  'ENT Specialist': 'کان، ناک، گلے کا ماہر',
  'Orthopedic Specialist': 'ماہر ہڈیاں',
  'Endocrinologist': 'ماہر غدود',
  'Nephrologist': 'ماہر گردہ',
  'Ophthalmologist': 'ماہر آنکھ',
  'General Physician': 'عام ڈاکٹر',
};

// Quick symptom translations (English -> Urdu display, but always pass English to backend)
const quickSymptomTranslations: Record<string, string> = {
  'Fever': 'بخار',
  'Headache': 'سر درد',
  'Cough': 'کھانسی',
  'Fatigue': 'تھکاوٹ',
  'Chest Pain': 'سینے میں درد',
  'Shortness of Breath': 'سانس لینے میں دشواری',
};

export default function Home() {
  const { user, loading, sessionExpired, login, register, logout, clearSessionExpiredMessage } = useAuth();
  const [authMode, setAuthMode] = useState<'login' | 'register'>('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [authError, setAuthError] = useState('');
  const [authLoading, setAuthLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);

  // Pakistan defaults
  const [selectedCity, setSelectedCity] = useState('Islamabad');
  const [language, setLanguage] = useState<'en' | 'ur'>('en');
  const t = translations[language];
  const isUrdu = language === 'ur';
  
  // Get emergency number based on city
  const getEmergencyNumber = () => {
    const city = PAKISTAN_CITIES.find(c => c.name === selectedCity);
    if (city?.has1122) return '1122 (Rescue 1122)';
    if (selectedCity === 'Karachi') return '115 (Edhi / Chippa)';
    return '1122 / 115';
  };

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

  // Clear session expired message when switching auth modes
  useEffect(() => {
    if (sessionExpired) {
      clearSessionExpiredMessage();
    }
  }, [authMode]);

  const handleAuth = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthError('');
    setAuthLoading(true);
    clearSessionExpiredMessage(); // Clear session expired message on login attempt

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
      <main className="flex min-h-screen items-center justify-center bg-[#F8FAFC]">
        <div className="text-center">
          <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-[#0D9488] border-r-transparent mb-3"></div>
          <p className="text-sm text-[#475569]">Loading...</p>
        </div>
      </main>
    );
  }

  if (!user) {
    return (
      <main className="auth-background flex items-center justify-center min-h-screen py-4 px-4 overflow-x-hidden">
        <div className="w-full max-w-6xl">
          {/* Split Screen Container */}
          <div className="bg-white/80 backdrop-blur-sm rounded-2xl shadow-[0_10px_40px_rgba(15,23,42,0.08)] overflow-hidden flex flex-col lg:grid lg:grid-cols-2 lg:min-h-[560px]">
            
            {/* Left Side - Hero & Benefits */}
            <div className="hidden lg:flex lg:flex-col lg:justify-center p-8 bg-gradient-to-br from-[#F0FDFA] to-white relative overflow-hidden">
              {/* Decorative circle */}
              <div className="absolute top-0 right-0 w-64 h-64 bg-[#0D9488]/5 rounded-full -translate-y-32 translate-x-32"></div>
              
              {/* Brand */}
              <div className="relative z-10 space-y-3">
                <div className="flex items-center gap-2">
                  <div className="flex items-center justify-center w-10 h-10 rounded-xl bg-[#0D9488]">
                    <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                    </svg>
                  </div>
                  <span className="text-[20px] font-bold text-[#0D9488]">MediNova AI</span>
                </div>

                {/* Headline */}
                <h1 className="text-[34px] font-bold text-[#0F172A] leading-tight">
                  Intelligent Healthcare<br />Personalized Care
                </h1>
                <p className="text-[15px] text-[#475569] leading-relaxed max-w-md">
                  Get personalized health insights powered by AI. Check symptoms, understand conditions, and take control of your wellbeing in Pakistan.
                </p>

                {/* Benefits */}
                <div className="space-y-2.5">
                  {[
                    { icon: '✓', text: 'Instant symptom checks' },
                    { icon: '✓', text: 'Private & secure' },
                    { icon: '✓', text: '24/7 symptom guidance' }
                  ].map((benefit, i) => (
                    <div key={i} className="flex items-center gap-3">
                      <div className="flex items-center justify-center w-6 h-6 rounded-full bg-[#0D9488] text-white text-sm font-bold">
                        {benefit.icon}
                      </div>
                      <span className="text-[15px] text-[#0F172A] font-medium">{benefit.text}</span>
                    </div>
                  ))}
                </div>

                {/* Illustration - Enhanced with Card & Constrained Size */}
                <div className="bg-[#F0FDFA] border border-[#CCFBF1] rounded-xl p-4 shadow-[0_8px_24px_rgba(13,148,136,0.08)]">
                  <svg className="w-full max-w-[280px] h-auto mx-auto" viewBox="0 0 400 240" fill="none" xmlns="http://www.w3.org/2000/svg">
                    {/* Background cards with 3D effect */}
                    <rect x="40" y="50" width="300" height="150" rx="14" fill="#FFFFFF" opacity="0.6"/>
                    <rect x="50" y="35" width="300" height="150" rx="14" fill="#FFFFFF" opacity="0.8"/>
                    
                    {/* Main card */}
                    <rect x="60" y="20" width="300" height="150" rx="14" fill="#FFFFFF" stroke="#E2E8F0" strokeWidth="1"/>
                    
                    {/* Heart rate line */}
                    <path d="M 90 90 L 120 90 L 135 75 L 150 110 L 165 75 L 180 90 L 330 90" 
                          stroke="#0D9488" strokeWidth="2.5" strokeLinecap="round" fill="none"/>
                    
                    {/* Heart icon */}
                    <circle cx="210" cy="75" r="20" fill="#0D9488" opacity="0.1"/>
                    <path d="M 210 82 C 210 82 200 73 200 67 C 200 63 202.5 60.5 205.5 60.5 C 207.5 60.5 210 62 210 62 C 210 62 212.5 60.5 214.5 60.5 C 217.5 60.5 220 63 220 67 C 220 73 210 82 210 82 Z" 
                          fill="#0D9488"/>
                    
                    {/* Decorative dots */}
                    <circle cx="100" cy="130" r="3" fill="#0D9488" opacity="0.3"/>
                    <circle cx="300" cy="55" r="3" fill="#0D9488" opacity="0.3"/>
                    
                    {/* Stats bars */}
                    <rect x="90" y="120" width="70" height="7" rx="3.5" fill="#E6FFFA"/>
                    <rect x="90" y="120" width="52" height="7" rx="3.5" fill="#0D9488"/>
                    
                    <rect x="90" y="135" width="85" height="7" rx="3.5" fill="#E6FFFA"/>
                    <rect x="90" y="135" width="64" height="7" rx="3.5" fill="#14B8A6"/>
                  </svg>
                </div>
              </div>
            </div>

            {/* Right Side - Auth Form */}
            <div className="flex items-center justify-center p-6 lg:p-8">
              <div className="w-full max-w-md">
                {/* Mobile brand (shows only on mobile) */}
                <div className="lg:hidden flex items-center justify-center gap-2 mb-8">
                  <div className="flex items-center justify-center w-10 h-10 rounded-xl bg-[#0D9488]">
                    <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                    </svg>
                  </div>
                  <span className="text-[20px] font-bold text-[#0D9488]">MediNova AI</span>
                </div>

                {/* Card header - Dynamic heading based on mode */}
                <div className="mb-6">
                  <h2 className="text-[24px] font-bold text-[#0F172A] mb-1">
                    {authMode === 'login' ? 'Welcome back' : 'Create your account'}
                  </h2>
                  <p className="text-[14px] text-[#475569]">
                    {authMode === 'login' ? 'Sign in to continue' : 'Start your personalized health check'}
                  </p>
                </div>

                {/* Tab Switcher */}
                <div className="flex gap-2 mb-6 p-1 bg-[#F1F5F9] rounded-lg">
                  <button
                    onClick={() => setAuthMode('login')}
                    className={`flex-1 py-2.5 px-4 rounded-md text-[14px] font-semibold transition-all ${
                      authMode === 'login'
                        ? 'bg-white text-[#0D9488] shadow-sm'
                        : 'text-[#64748B] hover:text-[#475569]'
                    }`}
                  >
                    Sign In
                  </button>
                  <button
                    onClick={() => setAuthMode('register')}
                    className={`flex-1 py-2.5 px-4 rounded-md text-[14px] font-semibold transition-all ${
                      authMode === 'register'
                        ? 'bg-white text-[#0D9488] shadow-sm'
                        : 'text-[#64748B] hover:text-[#475569]'
                    }`}
                  >
                    Register
                  </button>
                </div>

                {/* Auth Form */}
                <form onSubmit={handleAuth} className="space-y-4">
                  {authMode === 'register' && (
                    <div>
                      <label className="block text-[13px] font-medium text-[#334155] mb-1.5">Full Name</label>
                      <input
                        type="text"
                        value={fullName}
                        onChange={(e) => setFullName(e.target.value)}
                        className="w-full px-4 py-2.5 text-[14px] border border-[#E2E8F0] rounded-lg focus:border-[#0D9488] focus:ring-2 focus:ring-[#0D9488]/10 transition-all placeholder:text-slate-500"
                        placeholder="Enter your full name"
                        required
                      />
                    </div>
                  )}

                  <div>
                    <label className="block text-[13px] font-medium text-[#334155] mb-1.5">Email Address</label>
                    <div className="relative">
                      <div className="absolute left-3.5 top-1/2 -translate-y-1/2 text-[#94A3B8]">
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 12a4 4 0 10-8 0 4 4 0 008 0zm0 0v1.5a2.5 2.5 0 005 0V12a9 9 0 10-9 9m4.5-1.206a8.959 8.959 0 01-4.5 1.207" />
                        </svg>
                      </div>
                      <input
                        type="email"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        className="w-full pl-11 pr-4 py-2.5 text-[14px] border border-[#E2E8F0] rounded-lg focus:border-[#0D9488] focus:ring-2 focus:ring-[#0D9488]/10 transition-all placeholder:text-slate-500"
                        placeholder="you@example.com"
                        required
                      />
                    </div>
                  </div>

                  <div>
                    <div className="flex items-center justify-between mb-1.5">
                      <label className="block text-[13px] font-medium text-[#334155]">Password</label>
                      {authMode === 'login' && (
                        <button
                          type="button"
                          className="text-[12px] text-[#0D9488] hover:text-[#0F766E] font-medium"
                          onClick={() => alert('Password reset functionality coming soon!')}
                        >
                          Forgot password?
                        </button>
                      )}
                    </div>
                    <div className="relative">
                      <div className="absolute left-3.5 top-1/2 -translate-y-1/2 text-[#94A3B8]">
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                        </svg>
                      </div>
                      <input
                        type={showPassword ? 'text' : 'password'}
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        className="w-full pl-11 pr-11 py-2.5 text-[14px] border border-[#E2E8F0] rounded-lg focus:border-[#0D9488] focus:ring-2 focus:ring-[#0D9488]/10 transition-all placeholder:text-slate-500"
                        placeholder="••••••••"
                        required
                        minLength={8}
                      />
                      <button
                        type="button"
                        onClick={() => setShowPassword(!showPassword)}
                        className="absolute right-3.5 top-1/2 -translate-y-1/2 text-[#94A3B8] hover:text-[#64748B] transition-colors"
                      >
                        {showPassword ? (
                          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.88 9.88l-3.29-3.29m7.532 7.532l3.29 3.29M3 3l3.59 3.59m0 0A9.953 9.953 0 0112 5c4.478 0 8.268 2.943 9.543 7a10.025 10.025 0 01-4.132 5.411m0 0L21 21" />
                          </svg>
                        ) : (
                          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                          </svg>
                        )}
                      </button>
                    </div>
                  </div>

                  {sessionExpired && (
                    <div className="text-[13px] text-[#D97706] bg-[#FFFBEB] px-3.5 py-2.5 rounded-lg border border-[#FDE68A]">
                      Session expired. Please sign in again.
                    </div>
                  )}

                  {authError && (
                    <div className="text-[13px] text-[#DC2626] bg-[#FEF2F2] px-3.5 py-2.5 rounded-lg border border-[#FEE2E2]">
                      {authError}
                    </div>
                  )}

                  <button
                    type="submit"
                    disabled={authLoading}
                    className="w-full bg-[#0D9488] text-white py-3 px-4 rounded-lg hover:bg-[#0F766E] disabled:bg-[#CBD5E1] disabled:cursor-not-allowed font-semibold text-[14px] transition-all shadow-sm"
                  >
                    {authLoading ? (
                      <span className="flex items-center justify-center gap-2">
                        <div className="inline-block h-4 w-4 animate-spin rounded-full border-2 border-solid border-current border-r-transparent"></div>
                        Processing...
                      </span>
                    ) : (
                      authMode === 'login' ? 'Sign In' : 'Create Account'
                    )}
                  </button>

                  {/* Privacy note - Enhanced visibility */}
                  <div className="flex items-center justify-center gap-2 pt-2">
                    <svg className="w-4 h-4 text-[#0D9488]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                    </svg>
                    <p className="text-[12px] text-slate-600 font-medium">Your health data stays private and secure.</p>
                  </div>
                </form>
              </div>
            </div>
          </div>
        </div>
      </main>
    );
  }

  // Helper functions for dashboard
  const getGreeting = () => {
    const hour = new Date().getHours();
    if (hour < 12) return 'Good Morning';
    if (hour < 18) return 'Good Afternoon';
    return 'Good Evening';
  };

  const getUserInitials = () => {
    if (user.full_name) {
      return user.full_name
        .split(' ')
        .map(n => n[0])
        .join('')
        .toUpperCase()
        .slice(0, 2);
    }
    return user.email.slice(0, 2).toUpperCase();
  };

  // Format snake_case symptom to Title Case (chest_pain → Chest Pain)
  const formatSymptom = (symptom: string): string => {
    return symptom
      .split('_')
      .map(word => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
      .join(' ');
  };

  // Quick-select symptoms
  const quickSymptoms = ['Fever', 'Headache', 'Cough', 'Fatigue', 'Chest Pain', 'Shortness of Breath'];
  
  const addQuickSymptom = (symptom: string) => {
    if (!symptoms.includes(symptom)) {
      setSymptoms([...symptoms, symptom]);
    }
  };

  const totalChecks = history.length;
  const totalSymptoms = history.reduce((acc, check) => acc + check.reported_symptoms.length, 0);
  const emergencyAlerts = history.filter(check => check.is_emergency).length;
  const lastCheckDate = history.length > 0 
    ? new Date(history[history.length - 1].created_at).toLocaleDateString('en-PK', { 
        month: 'short', 
        day: 'numeric',
        timeZone: 'Asia/Karachi'
      })
    : t.noneYet;

  // Helper function to format recommendation type
  const formatRecommendationType = (type: string): { label: string; icon: string; bgColor: string; borderColor: string; textColor: string } => {
    const typeMap: Record<string, { label: string; icon: string; bgColor: string; borderColor: string; textColor: string }> = {
      'SELF_CARE': { label: 'Self Care', icon: '🏠', bgColor: 'bg-blue-50', borderColor: 'border-blue-200', textColor: 'text-blue-700' },
      'MEDICATION': { label: 'OTC Medicine', icon: '💊', bgColor: 'bg-purple-50', borderColor: 'border-purple-200', textColor: 'text-purple-700' },
      'DOCTOR_VISIT': { label: 'Doctor Visit', icon: '👨‍⚕️', bgColor: 'bg-teal-50', borderColor: 'border-teal-200', textColor: 'text-teal-700' },
      'EMERGENCY': { label: 'Emergency', icon: '🚨', bgColor: 'bg-red-50', borderColor: 'border-red-200', textColor: 'text-red-700' },
      'LIFESTYLE': { label: 'Lifestyle', icon: '🌿', bgColor: 'bg-green-50', borderColor: 'border-green-200', textColor: 'text-green-700' },
    };
    return typeMap[type] || typeMap['SELF_CARE'];
  };

  return (
    <div dir={isUrdu ? 'rtl' : 'ltr'} className="dashboard-background min-h-screen">
      {/* Premium Top Navigation Bar - Mobile Responsive */}
      <nav className="bg-white/95 backdrop-blur-sm border-b border-[#E2E8F0] sticky top-0 z-50 shadow-sm">
        <div className="max-w-[1200px] mx-auto px-3 sm:px-6">
          <div className="flex justify-between items-center h-14 sm:h-16 gap-2">
            {/* Logo & Brand */}
            <div className="flex items-center gap-1.5 sm:gap-2.5 flex-shrink-0">
              <div className="flex items-center justify-center w-8 h-8 sm:w-9 sm:h-9 rounded-lg bg-gradient-to-br from-[#0D9488] to-[#14B8A6]">
                <svg className="w-4 h-4 sm:w-5 sm:h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                </svg>
              </div>
              <span className="text-[16px] sm:text-[18px] font-bold text-[#0D9488] whitespace-nowrap">MediNova</span>
            </div>

            {/* Navigation & User - Responsive */}
            <div className="flex items-center gap-1.5 sm:gap-3">
              {/* Main Navigation - Hidden on small mobile, show icons */}
              <button
                onClick={() => {
                  setShowHistory(false);
                  setCheckResult(null);
                }}
                className={`hidden xs:flex px-2 sm:px-4 py-1.5 sm:py-2 text-[13px] sm:text-[14px] font-semibold rounded-lg transition-all ${
                  !showHistory
                    ? 'text-[#0D9488] bg-[#F0FDFA]'
                    : 'text-[#475569] hover:bg-[#F1F5F9]'
                }`}
              >
                <span className="hidden sm:inline">{t.checkSymptoms}</span>
                <span className="sm:hidden">Check</span>
              </button>
              <button
                onClick={loadHistory}
                disabled={historyLoading}
                className={`hidden xs:flex px-2 sm:px-4 py-1.5 sm:py-2 text-[13px] sm:text-[14px] font-semibold rounded-lg transition-all ${
                  showHistory
                    ? 'text-[#0D9488] bg-[#F0FDFA]'
                    : 'text-[#475569] hover:bg-[#F1F5F9]'
                } disabled:opacity-50 disabled:cursor-not-allowed`}
              >
                {historyLoading ? '...' : t.history}
              </button>

              {/* Vertical Divider */}
              <div className="hidden sm:block h-6 w-px bg-slate-200"></div>

              {/* City Selector - Compact on mobile */}
              <div className="relative">
                <select
                  value={selectedCity}
                  onChange={(e) => setSelectedCity(e.target.value)}
                  className="pl-2 sm:pl-3 pr-6 sm:pr-8 py-1 sm:py-1.5 text-[11px] sm:text-[13px] font-medium text-[#475569] bg-white border border-[#E2E8F0] rounded-lg hover:border-[#0D9488] focus:border-[#0D9488] focus:ring-2 focus:ring-[#0D9488]/10 transition-all cursor-pointer appearance-none"
                  title={t.selectCity}
                >
                  {PAKISTAN_CITIES.map((city) => (
                    <option key={city.name} value={city.name}>
                      {city.name}
                    </option>
                  ))}
                </select>
                <div className="absolute right-1.5 sm:right-2.5 top-1/2 -translate-y-1/2 pointer-events-none text-[#94A3B8]">
                  <svg className="w-3 h-3 sm:w-4 sm:h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                  </svg>
                </div>
              </div>

              {/* Language Toggle - Compact on mobile */}
              <button
                onClick={() => setLanguage(language === 'en' ? 'ur' : 'en')}
                className="flex items-center gap-1 px-2 sm:px-3 py-1 sm:py-1.5 text-[11px] sm:text-[13px] font-semibold text-[#475569] bg-white border border-[#E2E8F0] rounded-lg hover:border-[#0D9488] hover:bg-[#F0FDFA] transition-all"
                title={t.language}
              >
                <svg className="w-3 h-3 sm:w-4 sm:h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 5h12M9 3v2m1.048 9.5A18.022 18.022 0 016.412 9m6.088 9h7M11 21l5-10 5 10M12.751 5C11.783 10.77 8.07 15.61 3 18.129" />
                </svg>
                <span className="hidden sm:inline">{language === 'en' ? 'EN' : 'اردو'}</span>
              </button>

              {/* Vertical Divider */}
              <div className="hidden sm:block h-6 w-px bg-slate-200"></div>

              {/* User Avatar */}
              <div className="flex items-center justify-center w-7 h-7 sm:w-9 sm:h-9 rounded-full bg-gradient-to-br from-[#0D9488] to-[#14B8A6] text-white text-[11px] sm:text-[13px] font-bold flex-shrink-0">
                {getUserInitials()}
              </div>

              <button
                onClick={logout}
                className="hidden sm:flex px-3 py-2 text-[14px] font-medium text-[#DC2626] hover:bg-[#FEF2F2] rounded-lg transition-all"
              >
                {t.logout}
              </button>
              
              {/* Mobile logout icon */}
              <button
                onClick={logout}
                className="sm:hidden p-1.5 text-[#DC2626] hover:bg-[#FEF2F2] rounded-lg transition-all"
                title="Logout"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
                </svg>
              </button>
            </div>
          </div>
        </div>
      </nav>

      <main className="max-w-[1200px] mx-auto px-4 sm:px-6 py-6">
        {!showHistory ? (
          <>
            {/* Welcome Hero Banner - Compact */}
            <div className="bg-gradient-to-r from-[#F0FDFA] to-[#E6FFFA] rounded-2xl p-4 sm:p-6 mb-5 border border-[#CCFBF1] shadow-sm">
              <div className="flex items-center justify-between gap-4">
                <div className="flex-1">
                  <p className="text-[12px] sm:text-[13px] font-medium text-[#0D9488] mb-0.5 sm:mb-1">{getGreeting()}</p>
                  <h1 className="text-[20px] sm:text-[28px] font-bold text-[#0F172A] mb-1 sm:mb-2">{t.welcomeBack}</h1>
                  <p className="text-[13px] sm:text-[15px] text-[#475569]">Your health starts with understanding your symptoms.</p>
                </div>
                {/* Enhanced Healthcare Illustration */}
                <svg className="hidden md:block w-24 lg:w-28 h-24 lg:h-28 flex-shrink-0" viewBox="0 0 112 112" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <circle cx="56" cy="56" r="48" fill="#FFFFFF" opacity="0.6"/>
                  <circle cx="56" cy="56" r="38" fill="#0D9488" opacity="0.08"/>
                  <rect x="28" y="40" width="56" height="36" rx="6" fill="white" stroke="#0D9488" strokeWidth="2"/>
                  <path d="M 32 58 L 42 58 L 46 48 L 50 68 L 54 52 L 58 58 L 80 58" stroke="#14B8A6" strokeWidth="2.5" strokeLinecap="round" fill="none"/>
                  <path d="M 56 65 C 56 65 48 59 48 54 C 48 51 50 49 52 49 C 54 49 56 51 56 51 C 56 51 58 49 60 49 C 62 49 64 51 64 54 C 64 59 56 65 56 65 Z" fill="#0D9488"/>
                  <circle cx="74" cy="34" r="8" fill="#10B981" opacity="0.9"/>
                  <path d="M 74 30 L 74 34 L 76 36" stroke="white" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" fill="none"/>
                  <circle cx="38" cy="34" r="6" fill="#14B8A6" opacity="0.9"/>
                  <path d="M 38 32 L 38 36 M 36 34 L 40 34" stroke="white" strokeWidth="1.5" strokeLinecap="round"/>
                </svg>
              </div>
            </div>

            {/* MOVED TO TOP: Enhanced Symptom Checker Card */}
            <div className="bg-white rounded-2xl shadow-sm border border-[#E2E8F0] p-4 sm:p-6 mb-5">
              <div className="flex items-center gap-2 mb-4 sm:mb-5">
                <svg className="w-5 h-5 text-[#0D9488]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
                <h2 className="text-[18px] sm:text-[20px] font-bold text-[#0F172A]">{t.checkSymptoms}</h2>
              </div>

              {/* Improved Search Box - Wider, Taller, Better Spacing */}
              <div className="flex flex-col sm:flex-row gap-2 mb-3">
                <div className="relative flex-1">
                  <div className="absolute left-4 top-1/2 -translate-y-1/2 text-[#94A3B8]">
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                    </svg>
                  </div>
                  <input
                    type="text"
                    value={symptomInput}
                    onChange={(e) => setSymptomInput(e.target.value)}
                    onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addSymptom())}
                    placeholder={t.enterSymptoms}
                    className="w-full pl-12 pr-16 py-4 text-[15px] border-2 border-[#E2E8F0] rounded-xl focus:border-[#0D9488] focus:ring-4 focus:ring-[#0D9488]/10 transition-all placeholder:text-slate-400"
                  />
                  <div className="absolute right-3 top-1/2 -translate-y-1/2">
                    <VoiceInput
                      onTranscript={(text) => setSymptomInput(text)}
                      language={language}
                    />
                  </div>
                </div>
                <button
                  onClick={addSymptom}
                  className="px-6 sm:px-8 py-4 bg-gradient-to-r from-teal-600 to-emerald-600 hover:from-teal-700 hover:to-emerald-700 text-white text-[15px] font-semibold rounded-xl transition-all shadow-sm whitespace-nowrap"
                >
                  {t.addSymptom}
                </button>
              </div>

              {/* Quick-Select Symptom Chips */}
              <div className="mb-4">
                <p className="text-[12px] font-medium text-slate-600 mb-2">{t.quickAdd}</p>
                <div className="flex flex-wrap gap-2">
                  {quickSymptoms.map((symptom) => (
                    <button
                      key={symptom}
                      onClick={() => addQuickSymptom(symptom)}
                      disabled={symptoms.includes(symptom)}
                      className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-[13px] font-medium transition-all ${
                        symptoms.includes(symptom)
                          ? 'bg-slate-100 text-slate-400 cursor-not-allowed'
                          : 'bg-white border border-slate-200 text-slate-700 hover:border-teal-300 hover:bg-teal-50 hover:text-teal-700 cursor-pointer'
                      }`}
                    >
                      <span className="text-[16px] leading-none">+</span>
                      {isUrdu ? quickSymptomTranslations[symptom] : symptom}
                    </button>
                  ))}
                </div>
              </div>

              {symptoms.length > 0 && (
                <div className="mb-5 p-4 bg-gradient-to-r from-[#F0FDFA] to-[#EFF6FF] rounded-xl border border-[#CCFBF1]">
                  <p className="text-[13px] font-semibold text-[#0F172A] mb-3">Your Symptoms ({symptoms.length}):</p>
                  <div className="flex flex-wrap gap-2">
                    {symptoms.map((symptom, index) => (
                      <span
                        key={symptom}
                        className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-lg text-[13px] font-medium transition-all hover:scale-105 ${
                          index % 4 === 0 ? 'bg-teal-50 text-teal-700 border border-teal-200' :
                          index % 4 === 1 ? 'bg-sky-50 text-sky-700 border border-sky-200' :
                          index % 4 === 2 ? 'bg-indigo-50 text-indigo-700 border border-indigo-200' :
                          'bg-amber-50 text-amber-700 border border-amber-200'
                        }`}
                      >
                        {symptom}
                        <button
                          onClick={() => removeSymptom(symptom)}
                          className="hover:scale-110 transition-transform"
                        >
                          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                          </svg>
                        </button>
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {checkError && (
                <div className="mb-4 text-sm text-[#DC2626] bg-[#FEF2F2] px-4 py-3 rounded-xl border border-[#FEE2E2]">
                  {checkError}
                </div>
              )}

              {/* Improved Analyze Button */}
              {symptoms.length === 0 ? (
                <div>
                  <button
                    disabled
                    className="w-full bg-slate-200 text-slate-500 py-4 px-4 rounded-xl font-bold text-[15px] cursor-not-allowed"
                  >
                    <span className="flex items-center justify-center gap-2">
                      <svg className="w-5 h-5 opacity-50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                      </svg>
                      {t.checkNow}
                    </span>
                  </button>
                  <p className="text-[12px] text-slate-500 text-center mt-2">{t.addOneSymptom}</p>
                </div>
              ) : (
                <button
                  onClick={handleSymptomCheck}
                  disabled={checkLoading}
                  className="w-full bg-gradient-to-r from-teal-600 to-emerald-600 hover:from-teal-700 hover:to-emerald-700 disabled:from-gray-300 disabled:to-gray-400 text-white py-4 px-4 rounded-xl font-bold text-[15px] transition-all shadow-md hover:shadow-lg disabled:cursor-not-allowed disabled:shadow-none"
                >
                  {checkLoading ? (
                    <span className="flex items-center justify-center gap-2">
                      <div className="inline-block h-5 w-5 animate-spin rounded-full border-3 border-solid border-current border-r-transparent"></div>
                      Analyzing Symptoms...
                    </span>
                  ) : (
                    <span className="flex items-center justify-center gap-2">
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                      </svg>
                      {t.checkNow}
                    </span>
                  )}
                </button>
              )}
            </div>

            {/* Interactive Body Map */}
            {!checkResult && (
              <div className="mb-5">
                <BodyMap
                  onSymptomSelect={(symptom) => {
                    if (!symptoms.includes(symptom)) {
                      setSymptoms([...symptoms, symptom]);
                    }
                  }}
                  language={language}
                />
              </div>
            )}

            {/* Pakistan Seasonal Health Alerts - MOVED AFTER SYMPTOM CHECKER */}
            {!checkResult && (
              <div className="mb-5">
                <SeasonalAlerts language={language} />
              </div>
            )}

            {/* 4 Quick Stats Cards */}
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 mb-6">
              <div className="bg-white rounded-xl p-4 border border-[#E2E8F0] hover:shadow-md transition-all cursor-pointer">
                <div className="flex items-center gap-3">
                  <div className="flex items-center justify-center w-10 h-10 rounded-lg bg-[#F0FDFA]">
                    <svg className="w-5 h-5 text-[#0D9488]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                    </svg>
                  </div>
                  <div>
                    <p className="text-2xl font-bold text-slate-900">{totalChecks}</p>
                    <p className="text-[12px] text-[#64748B]">{t.totalChecks}</p>
                  </div>
                </div>
              </div>

              <div className="bg-white rounded-xl p-4 border border-[#E2E8F0] hover:shadow-md transition-all cursor-pointer">
                <div className="flex items-center gap-3">
                  <div className="flex items-center justify-center w-10 h-10 rounded-lg bg-[#EFF6FF]">
                    <svg className="w-5 h-5 text-[#3B82F6]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 8h10M7 12h4m1 8l-4-4H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-3l-4 4z" />
                    </svg>
                  </div>
                  <div>
                    <p className="text-2xl font-bold text-slate-900">{totalSymptoms}</p>
                    <p className="text-[12px] text-[#64748B]">{t.symptomsLogged}</p>
                  </div>
                </div>
              </div>

              <div className="bg-white rounded-xl p-4 border border-[#E2E8F0] hover:shadow-md transition-all cursor-pointer">
                <div className="flex items-center gap-3">
                  <div className="flex items-center justify-center w-10 h-10 rounded-lg bg-[#FEF2F2]">
                    <svg className="w-5 h-5 text-[#DC2626]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                    </svg>
                  </div>
                  <div>
                    <p className={`text-2xl font-bold ${emergencyAlerts > 0 ? 'text-[#DC2626]' : 'text-slate-900'}`}>{emergencyAlerts}</p>
                    <p className="text-[12px] text-[#64748B]">{t.emergencyAlerts}</p>
                  </div>
                </div>
              </div>

              <div className="bg-white rounded-xl p-4 border border-[#E2E8F0] hover:shadow-md transition-all cursor-pointer">
                <div className="flex items-center gap-3">
                  <div className="flex items-center justify-center w-10 h-10 rounded-lg bg-[#F5F3FF]">
                    <svg className="w-5 h-5 text-[#8B5CF6]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                    </svg>
                  </div>
                  <div>
                    <p className="text-[16px] font-bold text-slate-900">{lastCheckDate}</p>
                    <p className="text-[12px] text-[#64748B]">{t.lastCheck}</p>
                  </div>
                </div>
              </div>
            </div>

            {/* Enhanced Symptom Checker Card */}
            <div className="bg-white rounded-2xl shadow-sm border border-[#E2E8F0] p-6 mb-5">
              <div className="flex items-center gap-2 mb-5">
                <svg className="w-5 h-5 text-[#0D9488]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
                <h2 className="text-[20px] font-bold text-[#0F172A]">{t.checkSymptoms}</h2>
              </div>

              <div className="flex gap-2 mb-3">
                <div className="relative flex-1">
                  <div className="absolute left-3.5 top-1/2 -translate-y-1/2 text-[#94A3B8]">
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                    </svg>
                  </div>
                  <input
                    type="text"
                    value={symptomInput}
                    onChange={(e) => setSymptomInput(e.target.value)}
                    onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addSymptom())}
                    placeholder={t.enterSymptoms}
                    className="w-full pl-11 pr-14 py-3 text-[14px] border border-[#E2E8F0] rounded-xl focus:border-[#0D9488] focus:ring-2 focus:ring-[#0D9488]/10 transition-all placeholder:text-slate-500"
                  />
                  <div className="absolute right-3 top-1/2 -translate-y-1/2">
                    <VoiceInput
                      onTranscript={(text) => setSymptomInput(text)}
                      language={language}
                    />
                  </div>
                </div>
                <button
                  onClick={addSymptom}
                  className="px-6 py-3 bg-gradient-to-r from-teal-600 to-emerald-600 hover:from-teal-700 hover:to-emerald-700 text-white text-[14px] font-semibold rounded-xl transition-all shadow-sm"
                >
                  {t.addSymptom}
                </button>
              </div>

              {/* Quick-Select Symptom Chips */}
              <div className="mb-4">
                <p className="text-[12px] font-medium text-slate-600 mb-2">{t.quickAdd}</p>
                <div className="flex flex-wrap gap-2">
                  {quickSymptoms.map((symptom) => (
                    <button
                      key={symptom}
                      onClick={() => addQuickSymptom(symptom)}
                      disabled={symptoms.includes(symptom)}
                      className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-[13px] font-medium transition-all ${
                        symptoms.includes(symptom)
                          ? 'bg-slate-100 text-slate-400 cursor-not-allowed'
                          : 'bg-white border border-slate-200 text-slate-700 hover:border-teal-300 hover:bg-teal-50 hover:text-teal-700 cursor-pointer'
                      }`}
                    >
                      <span className="text-[16px] leading-none">+</span>
                      {isUrdu ? quickSymptomTranslations[symptom] : symptom}
                    </button>
                  ))}
                </div>
              </div>

              {symptoms.length > 0 && (
                <div className="mb-5 p-4 bg-gradient-to-r from-[#F0FDFA] to-[#EFF6FF] rounded-xl border border-[#CCFBF1]">
                  <p className="text-[13px] font-semibold text-[#0F172A] mb-3">Your Symptoms ({symptoms.length}):</p>
                  <div className="flex flex-wrap gap-2">
                    {symptoms.map((symptom, index) => (
                      <span
                        key={symptom}
                        className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-lg text-[13px] font-medium transition-all hover:scale-105 ${
                          index % 4 === 0 ? 'bg-teal-50 text-teal-700 border border-teal-200' :
                          index % 4 === 1 ? 'bg-sky-50 text-sky-700 border border-sky-200' :
                          index % 4 === 2 ? 'bg-indigo-50 text-indigo-700 border border-indigo-200' :
                          'bg-amber-50 text-amber-700 border border-amber-200'
                        }`}
                      >
                        {symptom}
                        <button
                          onClick={() => removeSymptom(symptom)}
                          className="hover:scale-110 transition-transform"
                        >
                          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                          </svg>
                        </button>
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {checkError && (
                <div className="mb-4 text-sm text-[#DC2626] bg-[#FEF2F2] px-4 py-3 rounded-xl border border-[#FEE2E2]">
                  {checkError}
                </div>
              )}

              {/* Improved Analyze Button */}
              {symptoms.length === 0 ? (
                <div>
                  <button
                    disabled
                    className="w-full bg-slate-200 text-slate-500 py-3.5 px-4 rounded-xl font-bold text-[15px] cursor-not-allowed"
                  >
                    <span className="flex items-center justify-center gap-2">
                      <svg className="w-5 h-5 opacity-50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                      </svg>
                      {t.checkNow}
                    </span>
                  </button>
                  <p className="text-[12px] text-slate-500 text-center mt-2">{t.addOneSymptom}</p>
                </div>
              ) : (
                <button
                  onClick={handleSymptomCheck}
                  disabled={checkLoading}
                  className="w-full bg-gradient-to-r from-teal-600 to-emerald-600 hover:from-teal-700 hover:to-emerald-700 disabled:from-gray-300 disabled:to-gray-400 text-white py-3.5 px-4 rounded-xl font-bold text-[15px] transition-all shadow-md hover:shadow-lg disabled:cursor-not-allowed disabled:shadow-none"
                >
                  {checkLoading ? (
                    <span className="flex items-center justify-center gap-2">
                      <div className="inline-block h-5 w-5 animate-spin rounded-full border-3 border-solid border-current border-r-transparent"></div>
                      Analyzing Symptoms...
                    </span>
                  ) : (
                    <span className="flex items-center justify-center gap-2">
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                      </svg>
                      {t.checkNow}
                    </span>
                  )}
                </button>
              )}
            </div>

            {/* Interactive Body Map */}
            {!checkResult && (
              <div className="mb-5">
                <BodyMap
                  onSymptomSelect={(symptom) => {
                    if (!symptoms.includes(symptom)) {
                      setSymptoms([...symptoms, symptom]);
                    }
                  }}
                  language={language}
                />
              </div>
            )}

            {/* Quick Access Hospital Finder */}
            {!checkResult && symptoms.length === 0 && (
              <div className="mb-5">
                <HospitalFinder
                  city={selectedCity}
                  recommendedSpecialist={null}
                  language={language}
                />
              </div>
            )}

            {/* Empty State - Before Analysis */}
            {!checkResult && symptoms.length === 0 && (
              <div className="bg-white rounded-2xl shadow-sm border border-[#E2E8F0] p-10 text-center">
                <div className="flex justify-center mb-3">
                  {/* Stethoscope Icon */}
                  <svg className="w-14 h-14 text-teal-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M19 14a7 7 0 01-14 0M12 14v7m6-14h2a2 2 0 012 2v1a2 2 0 01-2 2h-2m0 0a3 3 0 01-6 0m6 0a3 3 0 00-6 0m6 0H6" />
                  </svg>
                </div>
                <h3 className="text-[17px] font-bold text-slate-900 mb-1.5">Start by entering your symptoms</h3>
                <p className="text-[13px] text-slate-600 max-w-sm mx-auto">Our AI will analyze possible conditions and check for urgent warning signs.</p>
              </div>
            )}

            {/* Results Section */}
            {checkResult && (
              <div className="bg-white rounded-2xl shadow-sm border border-[#E2E8F0] p-6 fade-in">
                {/* Show Selected Symptoms at Top of Results */}
                <div className="mb-5 p-4 bg-gradient-to-r from-[#F0FDFA] to-[#EFF6FF] rounded-xl border-2 border-[#0D9488]">
                  <div className="flex items-center gap-2 mb-3">
                    <svg className="w-5 h-5 text-[#0D9488]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                    </svg>
                    <p className="text-[14px] font-bold text-[#0D9488]">Your Reported Symptoms ({checkResult.reported_symptoms.length}):</p>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    {checkResult.reported_symptoms.map((symptom, index) => (
                      <span
                        key={`reported-${symptom}-${index}`}
                        className="inline-flex items-center px-3 py-1.5 rounded-lg text-[13px] font-medium bg-white text-[#0D9488] border-2 border-[#0D9488]"
                      >
                        {symptom}
                      </span>
                    ))}
                  </div>
                </div>

                <h2 className="text-[20px] font-bold text-[#0F172A] mb-5">{t.analysisResults}</h2>

                {/* Triage Level Banner */}
                {checkResult.triage_level && (
                  <div className={`mb-6 rounded-xl p-5 border-2 ${
                    checkResult.triage_level === 4
                      ? 'bg-gradient-to-r from-[#FEF2F2] to-[#FEE2E2] border-[#DC2626] animate-pulse'
                      : checkResult.triage_level === 3
                      ? 'bg-gradient-to-r from-[#FFFBEB] to-[#FEF3C7] border-[#F59E0B]'
                      : checkResult.triage_level === 2
                      ? 'bg-gradient-to-r from-[#EFF6FF] to-[#DBEAFE] border-[#3B82F6]'
                      : 'bg-gradient-to-r from-[#F0FDF4] to-[#DCFCE7] border-[#10B981]'
                  }`}>
                    <div className="flex items-center justify-between gap-4">
                      <div className="flex items-center gap-3">
                        <div className={`flex items-center justify-center w-12 h-12 rounded-full ${
                          checkResult.triage_level === 4
                            ? 'bg-[#DC2626]'
                            : checkResult.triage_level === 3
                            ? 'bg-[#F59E0B]'
                            : checkResult.triage_level === 2
                            ? 'bg-[#3B82F6]'
                            : 'bg-[#10B981]'
                        }`}>
                          <span className="text-white text-[20px] font-bold">{checkResult.triage_level}</span>
                        </div>
                        <div>
                          <p className="text-[12px] font-semibold text-[#64748B] uppercase tracking-wide mb-1">
                            {t.triageLevel}
                          </p>
                          <h3 className={`text-[16px] font-bold ${
                            checkResult.triage_level === 4
                              ? 'text-[#991B1B]'
                              : checkResult.triage_level === 3
                              ? 'text-[#92400E]'
                              : checkResult.triage_level === 2
                              ? 'text-[#1E40AF]'
                              : 'text-[#065F46]'
                          }`}>
                            {checkResult.triage_level === 4 ? t.emergency :
                             checkResult.triage_level === 3 ? t.urgentCare :
                             checkResult.triage_level === 2 ? t.routineDoctor :
                             t.selfCareGuidance}
                          </h3>
                        </div>
                      </div>
                      {checkResult.triage_level === 4 && (
                        <a
                          href={`tel:${selectedCity === 'Karachi' ? '115' : '1122'}`}
                          className="flex items-center gap-2 px-4 py-2.5 bg-[#DC2626] hover:bg-[#B91C1C] text-white text-[14px] font-bold rounded-lg transition-all shadow-lg hover:shadow-xl"
                        >
                          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
                          </svg>
                          <span>{selectedCity === 'Karachi' ? '115' : '1122'}</span>
                        </a>
                      )}
                    </div>
                  </div>
                )}

                {checkResult.is_emergency && checkResult.emergency_alert && (
                  <div className="bg-[#FEF2F2] border-l-4 border-[#DC2626] rounded-xl p-6 mb-6 shadow-lg">
                    <div className="flex items-start gap-4">
                      <div className="flex-shrink-0">
                        <div className="flex items-center justify-center w-12 h-12 rounded-full bg-[#DC2626]">
                          <svg className="w-7 h-7 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                          </svg>
                        </div>
                      </div>
                      <div className="flex-1">
                        <h3 className="text-[18px] font-bold text-[#991B1B] mb-2">
                          🚨 EMERGENCY ALERT
                        </h3>
                        <p className="text-[15px] font-semibold text-[#7F1D1D] mb-3">
                          {checkResult.emergency_alert.rule_name}
                        </p>
                        <p className="text-[14px] text-[#991B1B] mb-4 leading-relaxed">
                          {checkResult.emergency_alert.warning}
                        </p>
                        <div className="bg-white border-l-2 border-[#DC2626] rounded-lg p-4">
                          <p className="text-[14px] text-[#7F1D1D] font-semibold leading-relaxed">
                            ⚠️ {checkResult.emergency_alert.action_required}
                          </p>
                        </div>
                      </div>
                    </div>
                  </div>
                )}

                {!checkResult.is_emergency && checkResult.possible_conditions.length > 0 && (
                  <div>
                    <h3 className="text-[16px] font-bold text-[#0F172A] mb-4">{t.possibleConditions}</h3>
                    <div className="space-y-3">
                      {checkResult.possible_conditions.map((condition, index) => (
                        <div
                          key={condition.condition_id}
                          className="border border-[#E2E8F0] rounded-xl p-5 hover:border-[#0D9488] hover:shadow-md transition-all"
                        >
                          <div className="flex justify-between items-start mb-3">
                            <div className="flex-1">
                              <div className="flex items-baseline gap-2 mb-1">
                                <span className="text-[12px] font-bold text-[#64748B]">#{index + 1}</span>
                                <h4 className="text-[16px] font-bold text-[#0F172A]">
                                  {condition.condition_name}
                                </h4>
                              </div>
                              {condition.common_name && (
                                <p className="text-[13px] text-[#64748B]">
                                  ({condition.common_name})
                                </p>
                              )}
                            </div>
                            <span className={`flex-shrink-0 px-3 py-1 rounded-full text-[11px] font-bold uppercase tracking-wide ${
                              condition.severity === 'high' || condition.severity === 'critical'
                                ? 'bg-[#FEE2E2] text-[#991B1B]'
                                : condition.severity === 'moderate'
                                ? 'bg-[#FEF3C7] text-[#92400E]'
                                : 'bg-[#D1FAE5] text-[#065F46]'
                            }`}>
                              {condition.severity}
                            </span>
                          </div>
                          <div className="flex items-center gap-4 mb-3">
                            <div className="text-[13px] text-[#64748B]">
                              <span className="font-semibold">Confidence:</span>{' '}
                              <span className="text-[#0F172A] font-bold">{(condition.confidence_score * 100).toFixed(0)}%</span>
                            </div>
                            {condition.recommended_specialist && (
                              <div className="flex items-center gap-2 px-3 py-1 bg-[#F0FDFA] border border-[#CCFBF1] rounded-lg">
                                <svg className="w-4 h-4 text-[#0D9488]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                                </svg>
                                <span className="text-[12px] font-semibold text-[#0D9488]">
                                  {t.recommendedSpecialist}: {isUrdu && specialistTranslations[condition.recommended_specialist] 
                                    ? specialistTranslations[condition.recommended_specialist]
                                    : condition.recommended_specialist}
                                </span>
                              </div>
                            )}
                          </div>
                          <div className="text-[13px] text-[#475569] pt-3 border-t border-[#F1F5F9]">
                            <span className="font-semibold text-[#0F172A]">Matched:</span>{' '}
                            {condition.matched_symptoms.join(', ')}
                          </div>
                        </div>
                      ))}
                    </div>

                    {/* Treatment & Medicine Recommendations */}
                    {checkResult.recommendations && checkResult.recommendations.length > 0 && (
                      <div className="mt-6 pt-6 border-t-2 border-[#E2E8F0]">
                        <h3 className="text-[17px] font-bold text-[#0F172A] mb-5 flex items-center gap-2">
                          <span className="text-[20px]">💡</span>
                          {t.recommendations}
                        </h3>
                        
                        {checkResult.recommendations.map((conditionRec) => (
                          <div key={conditionRec.condition_id} className="mb-6 last:mb-0">
                            <h4 className="text-[14px] font-semibold text-[#475569] mb-3 pl-1">
                              For <span className="text-[#0D9488]">{conditionRec.condition_name}</span>:
                            </h4>
                            
                            <div className="space-y-3">
                              {conditionRec.recommendations.map((rec) => {
                                const style = formatRecommendationType(rec.recommendation_type);
                                
                                return (
                                  <div 
                                    key={rec.id} 
                                    className={`${style.bgColor} border ${style.borderColor} rounded-xl p-4 hover:shadow-md transition-all`}
                                  >
                                    <div className="flex items-start gap-3">
                                      <span className="text-[24px] flex-shrink-0">{style.icon}</span>
                                      <div className="flex-1 min-w-0">
                                        <div className="flex items-center gap-2 mb-1 flex-wrap">
                                          <span className={`text-[11px] font-bold uppercase tracking-wide ${style.textColor} px-2 py-0.5 rounded-md bg-white/50`}>
                                            {style.label}
                                          </span>
                                          <h5 className={`text-[14px] font-bold ${style.textColor}`}>
                                            {rec.title}
                                          </h5>
                                        </div>
                                        <p className="text-[13px] text-[#475569] leading-relaxed whitespace-pre-line">
                                          {rec.content}
                                        </p>
                                      </div>
                                    </div>
                                  </div>
                                );
                              })}
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {!checkResult.is_emergency && checkResult.possible_conditions.length === 0 && (
                  <div className="text-center py-10">
                    <div className="inline-flex items-center justify-center w-14 h-14 rounded-full bg-[#F1F5F9] mb-4">
                      <svg className="w-7 h-7 text-[#64748B]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                      </svg>
                    </div>
                    <p className="text-[15px] text-[#475569]">No matching conditions found for the reported symptoms.</p>
                  </div>
                )}

                {/* Hospital Finder - Show for non-emergency results */}
                {!checkResult.is_emergency && checkResult.possible_conditions.length > 0 && (
                  <div className="mt-6">
                    <HospitalFinder
                      city={selectedCity}
                      recommendedSpecialist={checkResult.possible_conditions[0]?.recommended_specialist}
                      language={language}
                    />
                  </div>
                )}

                <div className="mt-6 p-4 bg-[#FFFBEB] border border-[#FDE68A] rounded-xl">
                  <p className="text-[13px] text-[#78350F] leading-relaxed">
                    <span className="font-bold">Medical Disclaimer:</span> {checkResult.medical_disclaimer}
                  </p>
                </div>
              </div>
            )}

            {/* Recent History Preview */}
            {history.length > 0 && !checkResult && (
              <div className="bg-white rounded-2xl shadow-sm border border-[#E2E8F0] p-6 mt-5">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-[18px] font-bold text-slate-900">Recent Checks</h3>
                  <button
                    onClick={() => setShowHistory(true)}
                    className="text-[14px] font-semibold text-[#0D9488] hover:text-[#0F766E] transition-colors"
                  >
                    View All History →
                  </button>
                </div>
                <div className="space-y-3">
                  {history.slice(-3).reverse().map((check) => (
                    <div key={check.id} className="border border-[#E2E8F0] rounded-xl p-4 hover:border-teal-300 hover:bg-[#F8FAFC] transition-all cursor-pointer">
                      <div className="flex items-center justify-between mb-3">
                        <span className="text-[12px] text-slate-600 font-medium">
                          {new Date(check.created_at).toLocaleDateString('en-PK', { 
                            month: 'short', 
                            day: 'numeric', 
                            hour: '2-digit', 
                            minute: '2-digit',
                            timeZone: 'Asia/Karachi'
                          })}
                        </span>
                        {check.is_emergency ? (
                          <span className="bg-red-100 text-red-700 px-2.5 py-1 rounded-full text-[11px] font-bold">
                            Emergency
                          </span>
                        ) : (
                          <span className="bg-teal-100 text-teal-700 px-2.5 py-1 rounded-full text-[11px] font-bold">
                            Completed
                          </span>
                        )}
                      </div>
                      <div className="flex flex-wrap gap-1.5">
                        {check.reported_symptoms.slice(0, 4).map((symptom) => (
                          <span
                            key={symptom}
                            className="inline-block bg-slate-100 text-slate-700 px-2.5 py-1 rounded-md text-[12px] font-medium"
                          >
                            {formatSymptom(symptom)}
                          </span>
                        ))}
                        {check.reported_symptoms.length > 4 && (
                          <span className="inline-block text-slate-500 px-2 py-1 text-[12px] font-medium">
                            +{check.reported_symptoms.length - 4} more
                          </span>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Trust Strip & Medical Disclaimer */}
            <div className="mt-8 pt-6 border-t border-slate-200">
              <div className="flex flex-wrap items-center justify-center gap-6 mb-4">
                {[
                  { icon: '⚡', text: 'AI Powered' },
                  { icon: '🔒', text: 'Privacy Protected' },
                  { icon: '🛡️', text: 'Medical Safety First' },
                  { icon: '🚨', text: 'Instant Emergency Alerts' }
                ].map((item) => (
                  <div key={item.text} className="flex items-center gap-2">
                    <span className="text-[16px]">{item.icon}</span>
                    <p className="text-[13px] font-semibold text-slate-600">{item.text}</p>
                  </div>
                ))}
              </div>
              <p className="text-[12px] text-slate-500 text-center max-w-2xl mx-auto leading-relaxed">
                <span className="font-semibold text-slate-700">{t.medicalDisclaimer}:</span> For informational purposes only. {t.emergencyCall} <span className="font-bold text-[#DC2626]">{getEmergencyNumber()}</span> immediately.
              </p>
            </div>
          </>
        ) : (
          /* History Section */
          <div className="bg-white rounded-xl shadow-sm border border-[#E2E8F0] p-6">
            <div className="flex justify-between items-center mb-5">
              <h2 className="text-[18px] font-semibold text-[#0F172A]">Symptom Check History</h2>
              <button
                onClick={() => {
                  setShowHistory(false);
                  setHistoryError('');
                }}
                className="px-3 py-1.5 text-[13px] font-medium text-[#475569] hover:bg-[#F1F5F9] rounded-lg transition-all"
              >
                ← Back
              </button>
            </div>

            {historyError && (
              <div className="mb-4 text-sm text-[#DC2626] bg-[#FEF2F2] px-3.5 py-2.5 rounded-lg border border-[#FEE2E2]">
                {historyError}
              </div>
            )}

            {history.length === 0 ? (
              <div className="text-center py-12">
                <div className="inline-flex items-center justify-center w-14 h-14 rounded-full bg-[#F1F5F9] mb-4">
                  <svg className="w-7 h-7 text-[#94A3B8]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                </div>
                <p className="text-[15px] font-medium text-[#475569] mb-1">No symptom checks yet</p>
                <p className="text-[13px] text-[#64748B]">
                  Your symptom check history will appear here
                </p>
              </div>
            ) : (
              <div className="space-y-4">
                {history.map((check, index) => (
                  <div
                    key={check.id}
                    className="border border-[#E2E8F0] rounded-xl p-4 hover:border-teal-300 hover:bg-slate-50 transition-all cursor-pointer"
                  >
                    <div className="flex justify-between items-start mb-3">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-1">
                          <span className="text-[14px] font-bold text-slate-900">
                            Check #{history.length - index}
                          </span>
                          <span className="text-[12px] text-slate-600">
                            {new Date(check.created_at).toLocaleDateString('en-PK', {
                              month: 'short',
                              day: 'numeric',
                              year: 'numeric',
                              hour: '2-digit',
                              minute: '2-digit',
                              timeZone: 'Asia/Karachi'
                            })}
                          </span>
                        </div>
                      </div>

                      {check.is_emergency ? (
                        <span className="flex-shrink-0 bg-red-100 text-red-700 px-2.5 py-1 rounded-full text-[11px] font-bold">
                          Emergency
                        </span>
                      ) : (
                        <span className="flex-shrink-0 bg-teal-100 text-teal-700 px-2.5 py-1 rounded-full text-[11px] font-bold">
                          Completed
                        </span>
                      )}
                    </div>
                    
                    <div className="bg-slate-50 rounded-lg p-3 mb-2">
                      <p className="text-[12px] font-semibold text-slate-700 mb-2">
                        Symptoms:
                      </p>
                      <div className="flex flex-wrap gap-1.5">
                        {check.reported_symptoms.map((symptom) => (
                          <span
                            key={symptom}
                            className="inline-block bg-white border border-slate-200 text-slate-700 px-2.5 py-1 rounded-md text-[12px] font-medium"
                          >
                            {formatSymptom(symptom)}
                          </span>
                        ))}
                      </div>
                    </div>

                    {check.possible_conditions && check.possible_conditions.length > 0 && (
                      <div className="pt-2 border-t border-slate-100">
                        <p className="text-[12px] font-semibold text-slate-600 mb-1">
                          Top Result:
                        </p>
                        <p className="text-[13px] text-slate-900 font-semibold">
                          {check.possible_conditions[0].condition_name}
                          {check.possible_conditions[0].common_name && 
                            <span className="text-slate-600 font-normal"> ({check.possible_conditions[0].common_name})</span>}
                        </p>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
}