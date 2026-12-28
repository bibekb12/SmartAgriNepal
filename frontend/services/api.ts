import { clearSession, getAccessToken, getRefreshToken, setToken, type ApiErrorShape } from "./auth";

const API_BASE =
  (import.meta.env.PUBLIC_API_BASE_URL as string | undefined)
    ?.replace(/\/+$/, "") || "http://localhost:8000/api";

let refreshPromise: Promise<string | null> | null = null;

async function refreshAccessToken(): Promise<string | null> {
  const refresh = getRefreshToken();
  if (!refresh) return null;

  if (!refreshPromise) {
    refreshPromise = (async () => {
      try {
        const res = await fetch(`${API_BASE}/accounts/token/refresh/`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ refresh }),
        });
        if (!res.ok) return null;
        const data = await res.json();
        if (!data?.access) return null;
        setToken(data.access, data.refresh || refresh);
        return data.access as string;
      } catch {
        return null;
      } finally {
        refreshPromise = null;
      }
    })();
  }
  return refreshPromise;
}

export async function apiFetch<T>(
  path: string,
  init: RequestInit = {},
  retryOn401 = true
): Promise<T> {
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  const headers = new Headers(init.headers || {});
  if (!headers.has("Content-Type") && !(init.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  const token = getAccessToken();
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const res = await fetch(`${API_BASE}${normalizedPath}`, {
    ...init,
    headers,
  });

  if (res.status === 401 && retryOn401) {
    const nextToken = await refreshAccessToken();
    if (nextToken) {
      return apiFetch<T>(path, init, false);
    }
    clearSession();
    if (typeof window !== "undefined") {
      window.location.href = "/auth/login";
    }
  }

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const err: ApiErrorShape = {
      status_code: res.status,
      error_code: data?.error_code || `HTTP_${res.status}`,
      message: data?.message || data?.detail || "Request failed.",
      details: data?.details ?? null,
    };
    throw err;
  }

  return data as T;
}