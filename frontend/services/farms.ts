// frontend/services/farms.ts
import { apiFetch } from "./api";
import type { FarmSummary, PaginatedResponse } from "./dashboard";

export interface FarmRecord extends FarmSummary {
  owner?: number;
  owner_email?: string;
  municipality?: string;
  notes?: string;
  created_at?: string;
  updated_at?: string;
}

export interface FarmPayload {
  name: string;
  district: string;
  municipality?: string;
  area_hectares?: string | null;
  soil_type?: string;
  soil_ph?: string | null;
  irrigation: boolean;
  notes?: string;
}

export async function listFarms(params?: {
  district?: string;
  q?: string;
}): Promise<FarmRecord[]> {
  const sp = new URLSearchParams();
  if (params?.district?.trim()) sp.set("district", params.district.trim());
  if (params?.q?.trim()) sp.set("q", params.q.trim());
  const qs = sp.toString();
  const data = await apiFetch<PaginatedResponse<FarmRecord> | FarmRecord[]>(
    `/farms/${qs ? `?${qs}` : ""}`
  );
  return Array.isArray(data) ? data : data.results || [];
}

export function createFarm(payload: FarmPayload): Promise<FarmRecord> {
  return apiFetch<FarmRecord>("/farms/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updateFarm(
  id: number,
  payload: Partial<FarmPayload>
): Promise<FarmRecord> {
  return apiFetch<FarmRecord>(`/farms/${id}/`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export function deleteFarm(id: number): Promise<void> {
  return apiFetch<void>(`/farms/${id}/`, {
    method: "DELETE",
  });
}