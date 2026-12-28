// frontend/services/notifications.ts
import { apiFetch } from "./api";
import type { NotificationItem, PaginatedResponse } from "./dashboard";

export async function listNotifications(params?: {
  page?: number;
  pageSize?: number;
  isRead?: "true" | "false" | "";
}): Promise<PaginatedResponse<NotificationItem>> {
  const sp = new URLSearchParams();
  if (params?.page) sp.set("page", String(params.page));
  if (params?.pageSize) sp.set("page_size", String(params.pageSize));
  if (params?.isRead) sp.set("is_read", params.isRead);
  const qs = sp.toString();
  return apiFetch<PaginatedResponse<NotificationItem>>(
    `/notifications/${qs ? `?${qs}` : ""}`
  );
}

export function markNotificationAsRead(id: number): Promise<NotificationItem> {
  return apiFetch<NotificationItem>(`/notifications/${id}/read/`, {
    method: "PATCH",
  });
}

export function markAllNotificationsAsRead(): Promise<{
  marked_read: number;
  unread_count: number;
}> {
  return apiFetch("/notifications/read-all/", {
    method: "POST",
  });
}

export function deleteNotification(id: number): Promise<void> {
  return apiFetch<void>(`/notifications/${id}/`, {
    method: "DELETE",
  });
}