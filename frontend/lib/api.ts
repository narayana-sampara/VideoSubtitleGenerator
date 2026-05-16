export type VideoRecord = {
  id: string;
  title: string;
  language: string;
  status: "pending" | "processing" | "complete" | "failed" | "not_found";
  progress: number;
  error_message: string;
  uploaded_at?: string;
  processing_started_at?: string | null;
  processed_at?: string | null;
  original_video_url?: string | null;
  processed_video_url?: string | null;
  subtitle_urls?: Array<{ language: string; url: string | null }>;
  token?: string;
};

export type UploadResponse = {
  video: VideoRecord;
  token: string;
  status_url: string;
  websocket_url: string;
};

export type AuthUser = {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
};

export type UserSubscription = {
  plan: "free" | "pro" | "enterprise";
  tier_name: string;
  status: string;
  is_active: boolean;
  monthly_video_limit: number;
  monthly_processing_seconds: number;
  max_video_duration_seconds: number;
  current_period_start?: string | null;
  current_period_end?: string | null;
  provider_subscription_id?: string;
};

export type UsageSummary = {
  subscription: UserSubscription;
  videos_used: number;
  videos_remaining: number;
  processing_seconds_used: number;
  processing_seconds_remaining: number;
};

export type SubscriptionPlan = {
  plan: UserSubscription["plan"];
  name: string;
  monthly_video_limit: number;
  monthly_processing_seconds: number;
  max_video_duration_seconds: number;
  stripe_configured: boolean;
};

export type AuthResponse = {
  user: AuthUser;
  access: string;
  refresh: string;
};

export type SupportedLanguage = {
  code: string;
  name: string;
  supports_transcription: boolean;
  supports_alignment: boolean;
};

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "") || "http://localhost:8002";

const DEFAULT_GUEST_TOKEN = process.env.NEXT_PUBLIC_DEFAULT_GUEST_TOKEN || "guest-token";

const ACCESS_TOKEN_KEY = "auth-access-token";
const REFRESH_TOKEN_KEY = "auth-refresh-token";
const AUTH_USER_KEY = "auth-user";
const IS_GUEST_SESSION_KEY = "is-guest-session";

export function getAccessToken(): string | null {
  if (typeof window === "undefined") {
    return null;
  }
  // Try to get user's authentication token first
  const userToken = localStorage.getItem(ACCESS_TOKEN_KEY);
  if (userToken) {
    return userToken;
  }
  // Fall back to default guest token if no user token exists
  return DEFAULT_GUEST_TOKEN;
}

export function isGuestSession(): boolean {
  if (typeof window === "undefined") {
    return true;
  }
  return localStorage.getItem(ACCESS_TOKEN_KEY) === null;
}

export function saveAuthSession(auth: AuthResponse) {
  localStorage.setItem(ACCESS_TOKEN_KEY, auth.access);
  localStorage.setItem(REFRESH_TOKEN_KEY, auth.refresh);
  localStorage.setItem(AUTH_USER_KEY, JSON.stringify(auth.user));
  window.dispatchEvent(new Event("auth-session-changed"));
}

export function clearAuthSession() {
  localStorage.removeItem(ACCESS_TOKEN_KEY);
  localStorage.removeItem(REFRESH_TOKEN_KEY);
  localStorage.removeItem(AUTH_USER_KEY);
  window.dispatchEvent(new Event("auth-session-changed"));
}

export function getStoredUser(): AuthUser | null {
  if (typeof window === "undefined") {
    return null;
  }
  const raw = localStorage.getItem(AUTH_USER_KEY);
  return raw ? (JSON.parse(raw) as AuthUser) : null;
}

function authHeaders(): HeadersInit {
  const token = getAccessToken();
  return token ? { Authorization: `Bearer ${token}` } : {};
}

async function parseResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const text = await response.text();
    let message = text || `Request failed with status ${response.status}`;
    try {
      const payload = JSON.parse(text) as { detail?: string };
      message = payload.detail || message;
    } catch {
      // Fall back to the raw response body when the API does not return JSON.
    }
    throw new Error(message);
  }
  if (response.status === 204) {
    return undefined as T;
  }
  return response.json() as Promise<T>;
}

export async function uploadVideo(input: {
  title: string;
  language: string;
  file: File;
}): Promise<UploadResponse> {
  const form = new FormData();
  form.append("title", input.title);
  form.append("language", input.language);
  form.append("video_file", input.file);

  const response = await fetch(`${API_BASE_URL}/api/v1/videos/upload/`, {
    method: "POST",
    headers: authHeaders(),
    body: form
  });
  return parseResponse<UploadResponse>(response);
}

export async function fetchSupportedLanguages(): Promise<SupportedLanguage[]> {
  const response = await fetch(`${API_BASE_URL}/api/v1/languages/`, {
    cache: "no-store"
  });
  return parseResponse<SupportedLanguage[]>(response);
}

export async function signup(input: {
  username: string;
  email: string;
  password: string;
}): Promise<AuthResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/auth/signup/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(input)
  });
  return parseResponse<AuthResponse>(response);
}

export async function login(input: { username: string; password: string }): Promise<AuthResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/auth/login/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(input)
  });
  return parseResponse<AuthResponse>(response);
}

export async function fetchCurrentUser(): Promise<AuthUser> {
  const response = await fetch(`${API_BASE_URL}/api/v1/auth/me/`, {
    headers: authHeaders(),
    cache: "no-store"
  });
  return parseResponse<AuthUser>(response);
}

export async function fetchSubscriptionPlans(): Promise<SubscriptionPlan[]> {
  const response = await fetch(`${API_BASE_URL}/api/v1/subscriptions/plans/`, {
    cache: "no-store"
  });
  return parseResponse<SubscriptionPlan[]>(response);
}

export async function fetchMySubscription(): Promise<UserSubscription> {
  const response = await fetch(`${API_BASE_URL}/api/v1/subscriptions/me/`, {
    headers: authHeaders(),
    cache: "no-store"
  });
  return parseResponse<UserSubscription>(response);
}

export async function fetchUsageSummary(): Promise<UsageSummary> {
  const response = await fetch(`${API_BASE_URL}/api/v1/usage/`, {
    headers: authHeaders(),
    cache: "no-store"
  });
  return parseResponse<UsageSummary>(response);
}

export async function createCheckoutSession(plan: "pro" | "enterprise"): Promise<{ id: string; url: string }> {
  const response = await fetch(`${API_BASE_URL}/api/v1/subscriptions/checkout/`, {
    method: "POST",
    headers: { "Content-Type": "application/json", ...authHeaders() },
    body: JSON.stringify({ plan })
  });
  return parseResponse<{ id: string; url: string }>(response);
}

export async function logout(): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/api/v1/auth/logout/`, {
    method: "POST",
    headers: authHeaders()
  });
  await parseResponse<void>(response);
}

export async function fetchVideoStatus(id: string, token: string): Promise<VideoRecord> {
  const response = await fetch(`${API_BASE_URL}/api/v1/videos/${id}/status/`, {
    headers: { Authorization: `Bearer ${token}` },
    cache: "no-store"
  });
  return parseResponse<VideoRecord>(response);
}

export async function fetchVideoLibrary(): Promise<VideoRecord[]> {
  const response = await fetch(`${API_BASE_URL}/api/v1/videos/`, {
    headers: authHeaders(),
    cache: "no-store"
  });
  return parseResponse<VideoRecord[]>(response);
}

export async function deleteVideo(id: string, token: string): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/api/v1/videos/${id}/`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${token}` }
  });
  await parseResponse<void>(response);
}
