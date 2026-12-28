// frontend/services/admin.ts
import { apiFetch } from "./api";
import type { CropItem } from "./crops";
import type { PaginatedResponse } from "./dashboard";
import type { MarketItem } from "./marketplace";

export interface AdminUserRecord {
  id: number;
  email: string;
  username: string;
  role: string;
  is_verified_expert: boolean;
  expert_profile?: {
    full_name?: string;
    specialization?: string;
  } | null;
}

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

export async function getExperts(): Promise<ExpertAccountSummary[]> {
  const data = await apiFetch<PaginatedResponse<AdminUserRecord> | AdminUserRecord[]>(
    "/accounts/admin/users/"
  );
  const users = Array.isArray(data) ? data : data.results || [];
  return users
    .filter((u) => u.role === "expert")
    .map((u) => ({
      id: u.id,
      email: u.email,
      username: u.username,
      role: u.role,
      is_verified_expert: u.is_verified_expert,
      full_name: u.expert_profile?.full_name || u.username,
      specialization: u.expert_profile?.specialization || "",
    }));
}

export function setExpertVerification(
  expertId: number,
  isVerified: boolean
): Promise<ExpertAccountSummary> {
  return apiFetch<ExpertAccountSummary>(
    `/accounts/admin/users/${expertId}/verify-expert/`,
    {
      method: "PATCH",
      body: JSON.stringify({ is_verified_expert: isVerified }),
    }
  );
}