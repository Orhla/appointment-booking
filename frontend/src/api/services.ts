import type { Service } from "@/lib/types";
import { api } from "@/api/client";

export type ServiceCreate = Omit<Service, "id">;

export async function fetchServices(): Promise<Service[]> {
  const response = await api.get<Service[]>(`/services/`);
  return response.data;
}

export async function createService(data: ServiceCreate): Promise<Service> {
  const response = await api.post<Service>("/services/", data);
  return response.data;
}
