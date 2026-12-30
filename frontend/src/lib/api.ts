/**
 * API client for the Health Assistant backend
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'https://ai-based-health-assistant-uotw.vercel.app/api/v1';

export interface RegisterRequest {
  email: string;
  password: string;
  full_name: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface UserResponse {
  id: string;
  email: string;
  full_name: string;
  role: string;
  is_active: boolean;
  is_verified: boolean;
}

export interface SymptomCheckRequest {
  symptoms: string[];
  duration_days?: number;
  severity?: 'mild' | 'moderate' | 'severe';
  age_group?: 'child' | 'adult' | 'senior';
}

export interface RecommendationItem {
  id: string;
  recommendation_type: string;
  title: string;
  content: string;
  is_approved: boolean;
}

export interface ConditionRecommendations {
  condition_id: string;
  condition_name: string;
  recommendations: RecommendationItem[];
}

export interface ConditionMatch {
  condition_id: string;
  condition_name: string;
  common_name: string | null;
  confidence_score: number;
  severity: string;
  matched_symptoms: string[];
  recommended_specialist: string | null;
}

export interface EmergencyAlert {
  rule_name: string;
  urgency: string;
  warning: string;
  action_required: string;
}

export interface SymptomCheckResponse {
  id: string;
  user_id: string;
  reported_symptoms: string[];
  is_emergency: boolean;
  triage_level: number;
  triage_label: string;
  emergency_alert: EmergencyAlert | null;
  possible_conditions: ConditionMatch[];
  recommendations: ConditionRecommendations[];
  medical_disclaimer: string;
  created_at: string;
}

class ApiError extends Error {
  constructor(public status: number, message: string, public data?: any) {
    super(message);
    this.name = 'ApiError';
  }
}

// Global session expiry handler - will be set by AuthProvider
let sessionExpiredHandler: (() => void) | null = null;

export function setSessionExpiredHandler(handler: () => void) {
  sessionExpiredHandler = handler;
}

async function fetchAPI<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`;
  
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
    ...options.headers,
  };

  const response = await fetch(url, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }));
    const errorMessage = errorData.detail || `Request failed with status ${response.status}`;
    
    // Check for 401 Unauthorized or "User not found" error
    if (response.status === 401 || errorMessage.toLowerCase().includes('user not found')) {
      if (sessionExpiredHandler) {
        sessionExpiredHandler();
      }
    }
    
    throw new ApiError(
      response.status,
      errorMessage,
      errorData
    );
  }

  return response.json();
}

function getAuthHeaders(): HeadersInit {
  const token = localStorage.getItem('access_token');
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export const api = {
  // Auth endpoints
  async register(data: RegisterRequest): Promise<UserResponse> {
    return fetchAPI<UserResponse>('/auth/register', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  async login(data: LoginRequest): Promise<TokenResponse> {
    const response = await fetchAPI<TokenResponse>('/auth/login', {
      method: 'POST',
      body: JSON.stringify(data),
    });
    
    // Store token in localStorage
    localStorage.setItem('access_token', response.access_token);
    
    return response;
  },

  async getCurrentUser(): Promise<UserResponse> {
    return fetchAPI<UserResponse>('/users/me', {
      headers: getAuthHeaders(),
    });
  },

  logout() {
    localStorage.removeItem('access_token');
  },

  // Symptom check endpoints
  async createSymptomCheck(data: SymptomCheckRequest): Promise<SymptomCheckResponse> {
    return fetchAPI<SymptomCheckResponse>('/symptom-checks', {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify(data),
    });
  },

  async getSymptomCheckHistory(): Promise<SymptomCheckResponse[]> {
    return fetchAPI<SymptomCheckResponse[]>('/symptom-checks', {
      headers: getAuthHeaders(),
    });
  },

  async getSymptomCheck(id: string): Promise<SymptomCheckResponse> {
    return fetchAPI<SymptomCheckResponse>(`/symptom-checks/${id}`, {
      headers: getAuthHeaders(),
    });
  },

  // Admin endpoints
  async getAdminDashboard(): Promise<AdminDashboardResponse> {
    return fetchAPI<AdminDashboardResponse>('/admin/dashboard', {
      headers: getAuthHeaders(),
    });
  },

  async getAllUsers(skip: number = 0, limit: number = 100): Promise<UserStatsSchema[]> {
    return fetchAPI<UserStatsSchema[]>(`/admin/users?skip=${skip}&limit=${limit}`, {
      headers: getAuthHeaders(),
    });
  },
};

export { ApiError };

// Admin types
export interface UserStatsSchema {
  id: string;
  email: string;
  full_name: string;
  role: string;
  is_active: boolean;
  is_verified: boolean;
  created_at: string;
  total_checks: number;
}

export interface RecentCheckSchema {
  id: string;
  user_email: string;
  user_name: string;
  reported_symptoms: string[];
  top_condition: string | null;
  confidence_score: number | null;
  is_emergency: boolean;
  created_at: string;
}

export interface DashboardStatsSchema {
  total_users: number;
  total_checks: number;
  total_emergency_alerts: number;
  checks_last_24h: number;
  new_users_last_7d: number;
  active_users_last_30d: number;
}

export interface AdminDashboardResponse {
  stats: DashboardStatsSchema;
  recent_users: UserStatsSchema[];
  recent_checks: RecentCheckSchema[];
}
