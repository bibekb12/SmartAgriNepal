// frontend/services/weather.ts
import { apiFetch } from "./api";

export interface ForecastSlot {
  dt_txt: string;
  temp_c: number | null;
  humidity: number | null;
  rainfall_mm: number | null;
  condition: string;
  icon: string;
}

export interface WeatherRecordItem {
  id: number;
  location: string;
  country: string;
  lat: string | null;
  lon: string | null;
  temp_c: string;
  feels_like_c: string | null;
  humidity: number;
  rainfall_mm: string;
  wind_speed_mps: string;
  condition: string;
  description: string;
  icon: string;
  forecast_json: ForecastSlot[];
  fetched_at: string;
}

export interface WeatherProxyResponse {
  stale: boolean;
  source: string;
  farming_tip: string;
  data: WeatherRecordItem;
}

export async function getWeather(location: string): Promise<WeatherProxyResponse> {
  const q = encodeURIComponent(location.trim());
  return apiFetch<WeatherProxyResponse>(`/weather/?location=${q}`);
}

export async function getWeatherHistory(location?: string): Promise<WeatherRecordItem[]> {
  const sp = new URLSearchParams();
  if (location?.trim()) sp.set("location", location.trim());
  const qs = sp.toString();
  return apiFetch<WeatherRecordItem[]>(`/weather/history/${qs ? `?${qs}` : ""}`);
}