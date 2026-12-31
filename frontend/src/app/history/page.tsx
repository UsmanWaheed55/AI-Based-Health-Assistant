'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/lib/auth-context';
import { api, SymptomCheckResponse, ApiError } from '@/lib/api';
import { translations, specialistTranslations } from '@/lib/translations';

export default function HistoryPage() {
  const { user, loading: authLoading } = useAuth();
  const router = useRouter();
  const [history, setHistory] = useState<SymptomCheckResponse[]>([]);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [historyError, setHistoryError] = useState('');
  const [language, setLanguage] = useState<'en' | 'ur'>(() => {
    if (typeof window !== 'undefined') {
      const saved = localStorage.getItem('language');
      return (saved === 'ur' || saved === 'en') ? saved : 'en';
    }
    return 'en';
  });

  const t = translations[language];
  const isUrdu = language === 'ur';

  useEffect(() => {
    if (!authLoading && !user) {
      router.push('/');
      return;
    }

    if (user) {
      loadHistory();
    }
  }, [user, authLoading, router]);

  const loadHistory = async () => {
    setHistoryLoading(true);
    setHistoryError('');
    try {
      const historyData = await api.getSymptomCheckHistory();
      setHistory(historyData);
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

  if (authLoading || !user) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-[#F8FAFC]">
        <div className="text-center">
          <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-[#0D9488] border-r-transparent mb-3"></div>
          <p className="text-sm text-[#475569]">{t.loading}</p>
        </div>
      </main>
    );
  }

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

  return (
    <div dir={isUrdu ? 'rtl' : 'ltr'} className="dashboard-background min-h-screen">
      {/* Top Navigation Bar */}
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

            {/* Right side controls */}
            <div className="flex items-center gap-1.5 sm:gap-3">
              {/* Language Toggle */}
              <button
                onClick={() => {
                  const newLang = language === 'en' ? 'ur' : 'en';
                  setLanguage(newLang);
                  localStorage.setItem('language', newLang);
                }}
                className="flex items-center gap-1 px-2 sm:px-3 py-1 sm:py-1.5 text-[11px] sm:text-[13px] font-semibold text-[#475569] bg-white border border-[#E2E8F0] rounded-lg hover:border-[#0D9488] hover:bg-[#F0FDFA] transition-all"
              >
                <svg className="w-3 h-3 sm:w-4 sm:h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 5h12M9 3v2m1.048 9.5A18.022 18.022 0 016.412 9m6.088 9h7M11 21l5-10 5 10M12.751 5C11.783 10.77 8.07 15.61 3 18.129" />
                </svg>
                <span className="hidden sm:inline">{language === 'en' ? 'EN' : 'اردو'}</span>
              </button>

              {/* Admin Dashboard Link (if admin) */}
              {user?.role === 'admin' && (
                <a
                  href="/admin"
                  className="hidden sm:flex items-center gap-2 px-3 py-2 text-[14px] font-medium text-purple-700 hover:bg-purple-50 rounded-lg transition-all border border-purple-200"
                >
                  <span>🛡️</span>
                  <span>Admin</span>
                </a>
              )}

              {/* User Avatar */}
              <div className="flex items-center justify-center w-7 h-7 sm:w-9 sm:h-9 rounded-full bg-gradient-to-br from-[#0D9488] to-[#14B8A6] text-white text-[11px] sm:text-[13px] font-bold flex-shrink-0">
                {getUserInitials()}
              </div>
            </div>
          </div>
        </div>
      </nav>

      <main className="max-w-[1200px] mx-auto px-4 sm:px-6 py-6">
        {/* Header with Back Button */}
        <div className="mb-6">
          <button
            onClick={() => router.push('/')}
            className="inline-flex items-center gap-2 px-4 py-2 text-[14px] font-semibold text-[#0D9488] hover:bg-[#F0FDFA] rounded-lg transition-all mb-4"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 19l-7-7m0 0l7-7m-7 7h18" />
            </svg>
            {isUrdu ? 'ایپ پر واپس جائیں' : '← Back to App'}
          </button>

          <h1 className="text-[28px] sm:text-[32px] font-bold text-[#0F172A] mb-2">
            {t.symptomCheckHistory}
          </h1>
          <p className="text-[14px] sm:text-[15px] text-[#64748B]">
            {isUrdu ? 'آپ کے ماضی کے تمام علامات کے چیک' : 'Your complete symptom check records'}
          </p>
        </div>

        {/* Loading State */}
        {historyLoading && (
          <div className="bg-white rounded-2xl shadow-sm border border-[#E2E8F0] p-12 text-center">
            <div className="inline-block h-10 w-10 animate-spin rounded-full border-4 border-solid border-[#0D9488] border-r-transparent mb-4"></div>
            <p className="text-[14px] text-[#475569]">{t.loading}</p>
          </div>
        )}

        {/* Error State */}
        {historyError && !historyLoading && (
          <div className="bg-[#FEF2F2] border border-[#FEE2E2] rounded-2xl p-6 text-center">
            <svg className="w-12 h-12 text-[#DC2626] mx-auto mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
            <p className="text-[14px] text-[#DC2626] font-medium">{historyError}</p>
            <button
              onClick={loadHistory}
              className="mt-4 px-4 py-2 bg-[#0D9488] text-white text-[14px] font-semibold rounded-lg hover:bg-[#0F766E] transition-all"
            >
              {isUrdu ? 'دوبارہ کوشش کریں' : 'Try Again'}
            </button>
          </div>
        )}

        {/* Empty State */}
        {!historyLoading && !historyError && history.length === 0 && (
          <div className="bg-white rounded-2xl shadow-sm border border-[#E2E8F0] p-12 text-center">
            <svg className="w-16 h-16 text-[#CBD5E1] mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
            </svg>
            <h3 className="text-[18px] font-bold text-[#0F172A] mb-2">{isUrdu ? 'کوئی ریکارڈ نہیں' : 'No History Yet'}</h3>
            <p className="text-[14px] text-[#64748B] mb-6">{t.noResultsYet}</p>
            <button
              onClick={() => router.push('/')}
              className="inline-flex items-center gap-2 px-6 py-3 bg-gradient-to-r from-teal-600 to-emerald-600 hover:from-teal-700 hover:to-emerald-700 text-white text-[15px] font-semibold rounded-xl transition-all shadow-md"
            >
              {isUrdu ? 'علامات چیک کریں' : 'Check Symptoms'}
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
              </svg>
            </button>
          </div>
        )}

        {/* History List */}
        {!historyLoading && !historyError && history.length > 0 && (
          <div className="space-y-4">
            {history.slice().reverse().map((check, index) => {
              const displayIndex = history.length - index;
              const isEmergency = check.is_emergency || check.triage_level === 4;
              
              return (
                <div
                  key={check.id}
                  className={`bg-white rounded-2xl shadow-sm border-2 p-5 sm:p-6 transition-all hover:shadow-lg ${
                    isEmergency ? 'border-[#FCA5A5] bg-gradient-to-r from-white to-[#FEF2F2]' : 'border-[#E2E8F0]'
                  }`}
                >
                  {/* Header Row */}
                  <div className="flex items-start justify-between gap-4 mb-4">
                    <div className="flex-1">
                      <div className="flex items-center gap-3 mb-2">
                        <span className="flex items-center justify-center w-8 h-8 rounded-lg bg-[#F0FDFA] text-[#0D9488] text-[14px] font-bold">
                          #{displayIndex}
                        </span>
                        <h3 className="text-[16px] sm:text-[18px] font-bold text-[#0F172A]">
                          {t.completed}
                        </h3>
                        {isEmergency && (
                          <span className="inline-flex items-center gap-1 px-2.5 py-1 bg-[#FEE2E2] text-[#991B1B] text-[11px] font-bold uppercase tracking-wide rounded-full">
                            <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                            </svg>
                            {t.emergency}
                          </span>
                        )}
                      </div>
                      <p className="text-[13px] text-[#64748B]">
                        {t.createdAt}: {new Date(check.created_at).toLocaleString(isUrdu ? 'ur-PK' : 'en-PK', {
                          dateStyle: 'medium',
                          timeStyle: 'short',
                          timeZone: 'Asia/Karachi'
                        })}
                      </p>
                    </div>

                    {/* Triage Level Badge */}
                    {check.triage_level && (
                      <div className={`flex items-center gap-2 px-3 py-2 rounded-lg border-2 ${
                        check.triage_level === 4
                          ? 'bg-[#FEE2E2] border-[#DC2626] text-[#991B1B]'
                          : check.triage_level === 3
                          ? 'bg-[#FEF3C7] border-[#F59E0B] text-[#92400E]'
                          : check.triage_level === 2
                          ? 'bg-[#DBEAFE] border-[#3B82F6] text-[#1E40AF]'
                          : 'bg-[#D1FAE5] border-[#10B981] text-[#065F46]'
                      }`}>
                        <span className="text-[18px] font-bold">{check.triage_level}</span>
                        <span className="text-[11px] font-semibold uppercase">{t.triageLevel}</span>
                      </div>
                    )}
                  </div>

                  {/* Symptoms */}
                  <div className="mb-4">
                    <p className="text-[13px] font-semibold text-[#64748B] mb-2">{t.symptoms} ({check.reported_symptoms.length}):</p>
                    <div className="flex flex-wrap gap-2">
                      {check.reported_symptoms.map((symptom, idx) => (
                        <span
                          key={`${check.id}-symptom-${idx}`}
                          className="inline-flex items-center px-3 py-1 rounded-lg text-[13px] font-medium bg-[#F0FDFA] text-[#0D9488] border border-[#CCFBF1]"
                        >
                          {symptom}
                        </span>
                      ))}
                    </div>
                  </div>

                  {/* Top Condition */}
                  {check.possible_conditions && check.possible_conditions.length > 0 && (
                    <div className="pt-4 border-t border-[#E2E8F0]">
                      <p className="text-[13px] font-semibold text-[#64748B] mb-2">{t.topResult}:</p>
                      <div className="flex items-center justify-between gap-4">
                        <div className="flex-1">
                          <h4 className="text-[15px] font-bold text-[#0F172A] mb-1">
                            {check.possible_conditions[0].condition_name}
                          </h4>
                          {check.possible_conditions[0].recommended_specialist && (
                            <div className="flex items-center gap-2">
                              <svg className="w-4 h-4 text-[#0D9488]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                              </svg>
                              <span className="text-[12px] font-medium text-[#64748B]">
                                {isUrdu && specialistTranslations[check.possible_conditions[0].recommended_specialist]
                                  ? specialistTranslations[check.possible_conditions[0].recommended_specialist]
                                  : check.possible_conditions[0].recommended_specialist}
                              </span>
                            </div>
                          )}
                        </div>
                        <span className="px-3 py-1 bg-[#F0FDFA] text-[#0D9488] text-[13px] font-bold rounded-lg">
                          {(check.possible_conditions[0].confidence_score * 100).toFixed(0)}%
                        </span>
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </main>
    </div>
  );
}
