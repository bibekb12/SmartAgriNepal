// frontend/services/dashboard.ts
import { apiFetch } from "./api";

export interface FarmSummary {
  id: number;
  name: string;
  district?: string;
  area_hectares?: string | number;
  soil_type?: string;
  soil_ph?: string | number;
  irrigation?: boolean;
}

export interface NotificationItem {
  id: number;
  kind: string;
  title: string;
  message: string;
  target_url: string;
  is_read: boolean;
  created_at: string;
}

export interface PaginatedResponse<T> {
  count: number;
  total_pages: number;
  current_page: number;
  results: T[];
  unread_count?: number;
}

export interface WeatherProxyPayload {
  stale: boolean;
  source: string;
  farming_tip: string;
  data: {
    location: string;
    temp_c: string | number;
    humidity: number;
    rainfall_mm: string | number;
    condition: string;
    fetched_at: string;
  };
}

export function getFarms() {
  return apiFetch<PaginatedResponse<FarmSummary> | FarmSummary[]>("/farmers/");
}

export function getNotifications(pageSize = 5) {
  return apiFetch<PaginatedResponse<NotificationItem>>(
    `/notifications/?page_size=${pageSize}`
  );
}

export function markNotificationRead(id: number) {
  return apiFetch<NotificationItem>(`/notifications/${id}/read/`, {
    method: "PATCH",
  });
}

export function getWeatherByLocation(location: string) {
  const q = encodeURIComponent(location.trim());
  return apiFetch<WeatherProxyPayload>(`/weather/?location=${q}`);
}