// frontend/services/admin.ts
import { apiFetch } from "./api";
import type { CropItem } from "./crops";
import type { MarketItem } from "./marketplace";

export interface ExpertAccountSummary {
  id: number;
  email: string;
  username: string;
  role: string;
  is_verified_expert: boolean;
  full_name?: string;
  specialization?: string;
}

export function createMarket(payload: {
  name: string;
  district: string;
  address?: string;
  is_active?: boolean;
}): Promise<MarketItem> {
  return apiFetch<MarketItem>("/marketplace/markets/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function createCrop(payload: {
  name: string;
  category?: string;
  season: CropItem["season"];
  description?: string;
  cultivation_guide?: string;
  harvest_days?: number | null;
  is_active?: boolean;
}): Promise<CropItem> {
  return apiFetch<CropItem>("/crops/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function getExperts(): Promise<ExpertAccountSummary[]> {
  return apiFetch<ExpertAccountSummary[]>("/auth/experts/");
}

export function setExpertVerification(
  expertId: number,
  isVerified: boolean
): Promise<ExpertAccountSummary> {
  return apiFetch<ExpertAccountSummary>(`/auth/experts/${expertId}/verify/`, {
    method: "PATCH",
    body: JSON.stringify({ is_verified_expert: isVerified }),
  });
}