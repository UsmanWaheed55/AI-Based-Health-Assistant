'use client';

import { useEffect, useState } from 'react';
import { useAuth } from '@/lib/auth-context';
import { api, AdminDashboardResponse } from '@/lib/api';
import { useRouter } from 'next/navigation';

export default function AdminDashboard() {
  const { user, loading } = useAuth();
  const router = useRouter();
  const [dashboardData, setDashboardData] = useState<AdminDashboardResponse | null>(null);
  const [error, setError] = useState<string>('');
  const [dataLoading, setDataLoading] = useState(true);

  useEffect(() => {
    // Redirect if not admin
    if (!loading && (!user || user.role !== 'admin')) {
      router.push('/');
      return;
    }

    // Fetch dashboard data
    if (user && user.role === 'admin') {
      fetchDashboardData();
    }
  }, [user, loading, router]);

  const fetchDashboardData = async () => {
    try {
      setDataLoading(true);
      const data = await api.getAdminDashboard();
      setDashboardData(data);
      setError('');
    } catch (err: any) {
      setError(err.message || 'Failed to load dashboard data');
      console.error('Admin dashboard error:', err);
    } finally {
      setDataLoading(false);
    }
  };

  if (loading || dataLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-[#0D9488] mx-auto mb-4"></div>
          <p className="text-slate-600 font-medium">Loading admin dashboard...</p>
        </div>
      </div>
    );
  }

  if (!user || user.role !== 'admin') {
    return null; // Will redirect
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
      {/* Header */}
      <nav className="bg-white/95 backdrop-blur-sm border-b border-slate-200 sticky top-0 z-50 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-3">
              <div className="flex items-center justify-center w-10 h-10 rounded-xl bg-gradient-to-br from-[#0D9488] to-[#14B8A6] shadow-md">
                <span className="text-white text-xl font-bold">🛡️</span>
              </div>
              <div>
                <h1 className="text-lg font-bold text-slate-900">Admin Dashboard</h1>
                <p className="text-xs text-slate-500">MediNova AI</p>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <button
                onClick={() => router.push('/')}
                className="px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100 rounded-lg transition-all"
              >
                ← Back to App
              </button>
              <div className="flex items-center gap-2 px-3 py-1.5 bg-emerald-50 border border-emerald-200 rounded-lg">
                <span className="text-xs font-semibold text-emerald-700">👤 {user.full_name}</span>
                <span className="text-xs bg-emerald-600 text-white px-2 py-0.5 rounded-full">ADMIN</span>
              </div>
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {error && (
          <div className="mb-6 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
            {error}
          </div>
        )}

        {dashboardData && (
          <>
            {/* Stats Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
              <StatCard
                icon="👥"
                title="Total Users"
                value={dashboardData.stats.total_users}
                subtitle={`${dashboardData.stats.new_users_last_7d} new this week`}
                color="blue"
              />
              <StatCard
                icon="📊"
                title="Total Checks"
                value={dashboardData.stats.total_checks}
                subtitle={`${dashboardData.stats.checks_last_24h} in last 24h`}
                color="teal"
              />
              <StatCard
                icon="🚨"
                title="Emergency Alerts"
                value={dashboardData.stats.total_emergency_alerts}
                subtitle={`${dashboardData.stats.active_users_last_30d} active users (30d)`}
                color="red"
              />
            </div>

            {/* Recent Users Table */}
            <div className="bg-white rounded-xl shadow-sm border border-slate-200 mb-8">
              <div className="px-6 py-4 border-b border-slate-200">
                <h2 className="text-lg font-bold text-slate-900">Recent Users</h2>
                <p className="text-sm text-slate-500">Latest registered accounts</p>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead className="bg-slate-50 border-b border-slate-200">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-semibold text-slate-700 uppercase">User</th>
                      <th className="px-6 py-3 text-left text-xs font-semibold text-slate-700 uppercase">Email</th>
                      <th className="px-6 py-3 text-left text-xs font-semibold text-slate-700 uppercase">Role</th>
                      <th className="px-6 py-3 text-left text-xs font-semibold text-slate-700 uppercase">Status</th>
                      <th className="px-6 py-3 text-left text-xs font-semibold text-slate-700 uppercase">Checks</th>
                      <th className="px-6 py-3 text-left text-xs font-semibold text-slate-700 uppercase">Registered</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-200">
                    {dashboardData.recent_users.map((user) => (
                      <tr key={user.id} className="hover:bg-slate-50 transition-colors">
                        <td className="px-6 py-4 text-sm font-medium text-slate-900">{user.full_name}</td>
                        <td className="px-6 py-4 text-sm text-slate-600">{user.email}</td>
                        <td className="px-6 py-4 text-sm">
                          <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold ${
                            user.role === 'admin' 
                              ? 'bg-purple-100 text-purple-800' 
                              : 'bg-blue-100 text-blue-800'
                          }`}>
                            {user.role}
                          </span>
                        </td>
                        <td className="px-6 py-4 text-sm">
                          <div className="flex gap-1">
                            {user.is_active && (
                              <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                                Active
                              </span>
                            )}
                            {user.is_verified && (
                              <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-teal-100 text-teal-800">
                                ✓ Verified
                              </span>
                            )}
                          </div>
                        </td>
                        <td className="px-6 py-4 text-sm text-slate-900 font-semibold">{user.total_checks}</td>
                        <td className="px-6 py-4 text-sm text-slate-600">
                          {new Date(user.created_at).toLocaleDateString('en-PK', {
                            year: 'numeric',
                            month: 'short',
                            day: 'numeric',
                          })}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Recent Activity Table */}
            <div className="bg-white rounded-xl shadow-sm border border-slate-200">
              <div className="px-6 py-4 border-b border-slate-200">
                <h2 className="text-lg font-bold text-slate-900">Recent Activity</h2>
                <p className="text-sm text-slate-500">Latest symptom checks across all users</p>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead className="bg-slate-50 border-b border-slate-200">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-semibold text-slate-700 uppercase">User</th>
                      <th className="px-6 py-3 text-left text-xs font-semibold text-slate-700 uppercase">Symptoms</th>
                      <th className="px-6 py-3 text-left text-xs font-semibold text-slate-700 uppercase">Top Condition</th>
                      <th className="px-6 py-3 text-left text-xs font-semibold text-slate-700 uppercase">Confidence</th>
                      <th className="px-6 py-3 text-left text-xs font-semibold text-slate-700 uppercase">Status</th>
                      <th className="px-6 py-3 text-left text-xs font-semibold text-slate-700 uppercase">Time</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-200">
                    {dashboardData.recent_checks.map((check) => (
                      <tr key={check.id} className="hover:bg-slate-50 transition-colors">
                        <td className="px-6 py-4 text-sm">
                          <div>
                            <p className="font-medium text-slate-900">{check.user_name}</p>
                            <p className="text-xs text-slate-500">{check.user_email}</p>
                          </div>
                        </td>
                        <td className="px-6 py-4 text-sm">
                          <div className="flex flex-wrap gap-1 max-w-xs">
                            {check.reported_symptoms.slice(0, 3).map((symptom, idx) => (
                              <span key={idx} className="inline-block bg-slate-100 text-slate-700 px-2 py-0.5 rounded text-xs">
                                {symptom}
                              </span>
                            ))}
                            {check.reported_symptoms.length > 3 && (
                              <span className="inline-block text-slate-500 px-2 py-0.5 text-xs">
                                +{check.reported_symptoms.length - 3}
                              </span>
                            )}
                          </div>
                        </td>
                        <td className="px-6 py-4 text-sm text-slate-900">
                          {check.top_condition || <span className="text-slate-400">N/A</span>}
                        </td>
                        <td className="px-6 py-4 text-sm">
                          {check.confidence_score ? (
                            <span className="font-semibold text-slate-900">
                              {(check.confidence_score * 100).toFixed(1)}%
                            </span>
                          ) : (
                            <span className="text-slate-400">N/A</span>
                          )}
                        </td>
                        <td className="px-6 py-4 text-sm">
                          {check.is_emergency ? (
                            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-bold bg-red-100 text-red-700">
                              🚨 Emergency
                            </span>
                          ) : (
                            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-700">
                              ✓ Normal
                            </span>
                          )}
                        </td>
                        <td className="px-6 py-4 text-sm text-slate-600">
                          {new Date(check.created_at).toLocaleString('en-PK', {
                            month: 'short',
                            day: 'numeric',
                            hour: '2-digit',
                            minute: '2-digit',
                          })}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        )}
      </main>
    </div>
  );
}

interface StatCardProps {
  icon: string;
  title: string;
  value: number;
  subtitle: string;
  color: 'blue' | 'teal' | 'red';
}

function StatCard({ icon, title, value, subtitle, color }: StatCardProps) {
  const colorClasses = {
    blue: 'from-blue-500 to-blue-600',
    teal: 'from-teal-500 to-teal-600',
    red: 'from-red-500 to-red-600',
  };

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <p className="text-sm font-medium text-slate-600 mb-1">{title}</p>
          <p className="text-3xl font-bold text-slate-900 mb-1">{value.toLocaleString()}</p>
          <p className="text-xs text-slate-500">{subtitle}</p>
        </div>
        <div className={`flex items-center justify-center w-12 h-12 rounded-xl bg-gradient-to-br ${colorClasses[color]} shadow-md`}>
          <span className="text-2xl">{icon}</span>
        </div>
      </div>
    </div>
  );
}
