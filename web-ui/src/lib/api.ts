const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8080";

async function apiFetch<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      "X-API-Key": process.env.NEXT_PUBLIC_API_KEY || "",
      ...options.headers,
    },
  });

  if (!res.ok) {
    const error = await res.json().catch(() => ({ error: { message: res.statusText } }));
    throw new Error(error.error?.message || `HTTP ${res.status}`);
  }

  if (res.status === 204) return {} as T;
  return res.json();
}

export interface PageRef {
  id: string;
  title: string;
  path: string;
  type: string;
  category: string;
  status: string;
  tags: string[];
  updated: string;
  rev?: number;
  created?: string;
  body?: string;
  cross_refs?: Record<string, string[]>;
}

export interface PagesResponse {
  data: PageRef[];
  meta: { total: number; page: number; per_page: number; total_pages: number };
  links: { self: string; next: string | null; prev: string | null; last: string };
}

export interface SearchResult {
  rank: number;
  page_id: string;
  title: string;
  snippet: string;
  score: number;
  path: string;
  updated: string;
}

export interface GraphStats {
  total_entities: number;
  total_relationships: number;
  entity_types: Record<string, number>;
  pages_indexed: number;
  built_at: string;
}

export interface Entity {
  name: string;
  type: string;
  mention_count: number;
  pages: string[];
  connections: string[];
}

export interface HealthScore {
  score: number;
  grade: string;
  components: Record<string, { score: number; max: number }>;
  total_pages: number;
  calculated_at: string;
}

export interface ActivityEntry {
  timestamp: string;
  action: string;
  category: string;
  page_id: string;
  description: string;
}

export interface CalendarItem {
  type: string;
  title: string;
  date: string;
  source: string;
}

export interface Notification {
  id: string;
  title: string;
  message: string;
  severity: string;
  read: boolean;
  created_at: string;
}

export const api = {
  pages: {
    list: (params: Record<string, string | number> = {}) => {
      const qs = new URLSearchParams(params as Record<string, string>).toString();
      return apiFetch<PagesResponse>(`/api/v1/pages${qs ? `?${qs}` : ""}`);
    },
    get: (id: string) => apiFetch<{ data: PageRef }>(`/api/v1/pages/${id}`),
    create: (data: Partial<PageRef>) =>
      apiFetch<{ data: PageRef }>("/api/v1/pages", { method: "POST", body: JSON.stringify(data) }),
    update: (id: string, data: Partial<PageRef>) =>
      apiFetch<{ data: PageRef }>(`/api/v1/pages/${id}`, { method: "PUT", body: JSON.stringify(data) }),
    patch: (id: string, data: Partial<PageRef>) =>
      apiFetch<{ data: PageRef }>(`/api/v1/pages/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
    delete: (id: string) => apiFetch<void>(`/api/v1/pages/${id}`, { method: "DELETE" }),
  },

  search: {
    keyword: (q: string, limit = 10) =>
      apiFetch<{ data: SearchResult[]; meta: Record<string, unknown> }>(`/api/v1/search?q=${encodeURIComponent(q)}&limit=${limit}`),
    semantic: (q: string, limit = 10) =>
      apiFetch<{ data: SearchResult[]; meta: Record<string, unknown> }>(`/api/v1/search/semantic?q=${encodeURIComponent(q)}&limit=${limit}`),
    hybrid: (q: string, limit = 10) =>
      apiFetch<{ data: SearchResult[]; meta: Record<string, unknown> }>(`/api/v1/search/hybrid?q=${encodeURIComponent(q)}&limit=${limit}`),
  },

  graph: {
    stats: () => apiFetch<{ data: GraphStats }>("/api/v1/graph"),
    entities: (type?: string, page = 1, per_page = 50) => {
      const params = new URLSearchParams({ page: String(page), per_page: String(per_page) });
      if (type) params.set("type", type);
      return apiFetch<{ data: Entity[]; meta: Record<string, unknown> }>(`/api/v1/graph/entities?${params}`);
    },
    pagerank: (limit = 10) =>
      apiFetch<{ data: Array<{ entity: string; score: number; rank: number }> }>(`/api/v1/graph/analytics/pagerank?limit=${limit}`),
    clusters: (min_size = 3) =>
      apiFetch<{ data: Array<{ cluster_id: number; members: string[]; size: number; coherence: number }> }>(
        `/api/v1/graph/analytics/clusters?min_size=${min_size}`
      ),
  },

  quality: {
    score: () => apiFetch<{ data: HealthScore }>("/api/v1/quality/score"),
  },

  tasks: {
    today: (date?: string) => {
      const params = date ? `?date=${date}` : "";
      return apiFetch<{ data: { date: string; tasks: unknown[]; calendar_events: unknown[] } }>(`/api/v1/tasks/today${params}`);
    },
    schedule: (days = 7) =>
      apiFetch<{ data: { items: CalendarItem[] } }>(`/api/v1/schedule?days=${days}`),
  },

  index: {
    get: () => apiFetch<{ data: { categories: unknown[]; total_pages: number } }>("/api/v1/index"),
    summary: () => apiFetch<{ data: { summary: string; hot_context: string } }>("/api/v1/summary"),
    activity: (days = 7) =>
      apiFetch<{ data: ActivityEntry[]; meta: { total: number } }>(`/api/v1/activity?days=${days}`),
  },

  health: () => apiFetch<{ status: string }>("/health"),
};