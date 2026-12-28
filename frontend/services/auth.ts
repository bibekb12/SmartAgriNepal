export type UserRole = "farmer" | "expert" | "buyer" | "seller" | "admin";

export const accountRoles = [
  "farmer",
  "expert",
  "buyer",
  "seller",
] as const;

export interface FarmerProfileSummary {
  full_name?: string;
  phone?: string;
  district?: string;
  municipality?: string;
}

export interface ExpertProfileSummary {
  full_name?: string;
  phone?: string;
  specialization?: string;
  license_number?: string;
  bio?: string;
}

export interface AuthUser {
  id: number;
  email: string;
  username: string;
  role: UserRole;
  is_email_verified: boolean;
  is_verified_expert: boolean;
  farmer_profile?: FarmerProfileSummary | null;
  expert_profile?: ExpertProfileSummary | null;
}

export interface ApiErrorShape {
  error_code?: string;
  message?: string;
  details?: Record<string, string[] | string> | string[] | null;
  status_code?: number;
}

export interface RegisterPayload {
  email: string;
  username: string;
  password: string;
  role: "farmer" | "expert" | "buyer" | "seller";
  full_name: string;
  phone?: string;
  district?: string;
  specialization?: string;
}

const API_BASE =
  (import.meta.env.PUBLIC_API_BASE_URL as string | undefined)
    ?.replace(/\/+$/, "") || "http://localhost:8000/api";

const ACCESS_KEY = "access_token";
const REFRESH_KEY = "refresh_token";
const USER_KEY = "auth_user";

export function getAccessToken(): string | null {
  return typeof window === "undefined" ? null : localStorage.getItem(ACCESS_KEY);
}

export function getRefreshToken(): string | null {
  return typeof window === "undefined" ? null : localStorage.getItem(REFRESH_KEY);
}

export function setToken(access: string, refresh: string): void {
  localStorage.setItem(ACCESS_KEY, access);
  localStorage.setItem(REFRESH_KEY, refresh);
}

export function clearSession(): void {
  localStorage.removeItem(ACCESS_KEY);
  localStorage.removeItem(REFRESH_KEY);
  localStorage.removeItem(USER_KEY);
}

export function saveUser(user: AuthUser): void {
  localStorage.setItem(USER_KEY, JSON.stringify(user));
}

export function getStoredUser(): AuthUser | null {
  if (typeof window === "undefined") return null;
  const raw = localStorage.getItem(USER_KEY);
  if (!raw) return null;
  try {
    return JSON.parse(raw) as AuthUser;
  } catch {
    return null;
  }
}

export function redirectPathForRole(role: UserRole): string {
  switch (role) {
    case "admin":
      return "/admin";
    case "expert":
      return "/expert/queue";
    case "farmer":
    case "buyer":
    case "seller":
    default:
      return "/dashboard";
  }
}

export async function fetchMe(accessToken: string): Promise<AuthUser> {
  const res = await fetch(`${API_BASE}/accounts/me/`, {
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
  });
  if (!res.ok) {
    throw new Error("Could not load user profile.");
  }
  return (await res.json()) as AuthUser;
}

export async function loginUser(email: string, password: string): Promise<AuthUser> {
  const res = await fetch(`${API_BASE}/accounts/login/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw data as ApiErrorShape;
  }

  setToken(data.access, data.refresh);
  const user = await fetchMe(data.access);
  saveUser(user);
  return user;
}

export async function registerUser(payload: RegisterPayload): Promise<AuthUser> {
  const res = await fetch(`${API_BASE}/accounts/register/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw data as ApiErrorShape;
  }
  return data as AuthUser;
}

export async function logoutUser(): Promise<void> {
  const refresh = getRefreshToken();
  const access = getAccessToken();
  try {
    if (refresh && access) {
      await fetch(`${API_BASE}/accounts/logout/`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${access}`,
        },
        body: JSON.stringify({ refresh }),
      });
    }
  } finally {
    clearSession();
  }
}