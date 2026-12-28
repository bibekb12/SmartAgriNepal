import { apiFetch } from "./api";

export interface CropRequirement {
  id: number;
  crop: number;
  soil_type: string;
  min_ph: string;
  max_ph: string;
  irrigation_req: boolean;
  season: string;
  weight: string;
}

export interface CropItem {
  id: number;
  name: string;
  slug: string;
  category: string;
  season: "spring" | "monsoon" | "autumn" | "winter" | "year_round";
  description: string;
  cultivation_guide: string;
  harvest_days: number | null;
  is_active: boolean;
  requirements: CropRequirement[];
}

export interface RecommendationRequest {
  farm_id?: number | null;
  soil_type: string;
  soil_ph: number;
  season: CropItem["season"];
  irrigation: boolean;
}

export interface CropRecommendationItem {
  id: number;
  farm_id: number | null;
  soil_type: string;
  soil_ph: string;
  season: string;
  irrigation: boolean;
  crop: number;
  crop_name: string;
  crop_slug: string;
  match_score: string;
  reason: string;
  created_at: string;
}

export interface PaginatedResponse<T> {
  count: number;
  results: T[];
}

export async function getCrops(params?: {
  q?: string;
  season?: string;
  category?: string;
}): Promise<CropItem[]> {
  const sp = new URLSearchParams();
  if (params?.q) sp.set("q", params.q.trim());
  if (params?.season) sp.set("season", params.season);
  if (params?.category) sp.set("category", params.category.trim());
  const qs = sp.toString();
  const data = await apiFetch<CropItem[] | PaginatedResponse<CropItem>>(
    `/crops/${qs ? `?${qs}` : ""}`
  );
  return Array.isArray(data) ? data : data.results || [];
}

export async function createCropRecommendation(
  payload: RecommendationRequest
): Promise<CropRecommendationItem[]> {
  const data = await apiFetch<{ recommendations: CropRecommendationItem[] }>(
    "/crops/recommendations/",
    {
      method: "POST",
      body: JSON.stringify(payload),
    }
  );
  return data.recommendations || [];
}

export async function getRecommendationHistory(): Promise<CropRecommendationItem[]> {
  const data = await apiFetch<
    CropRecommendationItem[] | PaginatedResponse<CropRecommendationItem>
  >("/crops/recommendations/history/");
  return Array.isArray(data) ? data : data.results || [];
}