// frontend/services/marketplace.ts
import { apiFetch } from "./api";
import { getAccessToken } from "./auth";

const API_BASE =
  (import.meta.env.PUBLIC_API_BASE_URL as string | undefined)?.replace(/\/$/, "") ||
  "http://localhost:8000/api";

export interface MarketItem {
  id: number;
  name: string;
  district: string;
  address: string;
  is_active: boolean;
}

export interface MarketPriceItem {
  id: number;
  market: number;
  market_name: string;
  market_district: string;
  crop: number;
  crop_name: string;
  price_per_unit: string;
  unit: "kg" | "quintal" | "dozen";
  updated_by: number | null;
  updated_by_email: string | null;
  updated_at: string;
}

export interface CSVImportSummary {
  created: number;
  updated: number;
  errors: Array<{ row: number; error: string }>;
}

export interface PaginatedResponse<T> {
  count: number;
  results: T[];
}

export async function getMarkets(district?: string): Promise<MarketItem[]> {
  const sp = new URLSearchParams();
  if (district?.trim()) sp.set("district", district.trim());
  const qs = sp.toString();
  const data = await apiFetch<MarketItem[] | PaginatedResponse<MarketItem>>(
    `/marketplace/markets/${qs ? `?${qs}` : ""}`
  );
  return Array.isArray(data) ? data : data.results || [];
}

export async function getMarketPrices(params?: {
  q?: string;
  district?: string;
  market?: string;
  crop?: string;
}): Promise<MarketPriceItem[]> {
  const sp = new URLSearchParams();
  if (params?.q?.trim()) sp.set("q", params.q.trim());
  if (params?.district?.trim()) sp.set("district", params.district.trim());
  if (params?.market?.trim()) sp.set("market", params.market.trim());
  if (params?.crop?.trim()) sp.set("crop", params.crop.trim());
  const qs = sp.toString();
  const data = await apiFetch<MarketPriceItem[] | PaginatedResponse<MarketPriceItem>>(
    `/marketplace/market-prices/${qs ? `?${qs}` : ""}`
  );
  return Array.isArray(data) ? data : data.results || [];
}

export function getMarketPricesExportUrl(district?: string): string {
  const sp = new URLSearchParams();
  if (district?.trim()) sp.set("district", district.trim());
  const qs = sp.toString();
  return `${API_BASE}/marketplace/market-prices/export/${qs ? `?${qs}` : ""}`;
}

export async function uploadMarketPricesCSV(file: File): Promise<CSVImportSummary> {
  const formData = new FormData();
  formData.append("file", file);

  const headers: Record<string, string> = {};
  const token = getAccessToken();
  if (token) headers.Authorization = `Bearer ${token}`;

  const res = await fetch(`${API_BASE}/marketplace/market-prices/import/`, {
    method: "POST",
    headers,
    body: formData,
  });

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw data;
  }
  return data as CSVImportSummary;
}

export async function createMarketPrice(payload: {
  market: number;
  crop: number;
  price_per_unit: string;
  unit: "kg" | "quintal" | "dozen";
}): Promise<MarketPriceItem> {
  return apiFetch<MarketPriceItem>("/marketplace/market-prices/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}