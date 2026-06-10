const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    const body = await res.text().catch(() => "");
    throw new Error(`${res.status} ${res.statusText}${body ? `: ${body}` : ""}`);
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export const api = {
  get: <T>(path: string) => request<T>(path),
  post: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: "POST", body: body ? JSON.stringify(body) : undefined }),
  patch: <T>(path: string, body: unknown) =>
    request<T>(path, { method: "PATCH", body: JSON.stringify(body) }),
  put: <T>(path: string, body: unknown) =>
    request<T>(path, { method: "PUT", body: JSON.stringify(body) }),
  delete: (path: string) => request<void>(path, { method: "DELETE" }),
};

// ---------- Types mirroring the backend schemas ----------

export interface Topic {
  id: number;
  name: string;
  source: string;
  notes: string;
  search_score: number;
  competition_score: number;
  urgency_score: number;
  authority_score: number;
  interest_score: number;
  opportunity_score: number;
  status: string;
  created_at: string;
}

export interface Idea {
  id: number;
  topic_id: number | null;
  title: string;
  video_type: string;
  angle: string;
  estimated_length: string;
  priority: string;
  status: string;
  created_at: string;
}

export interface TitleVariant {
  category: string;
  text: string;
}

export interface ThumbnailConcept {
  text: string;
  expression: string;
  logos: string[];
  palette: string[];
  layout: string;
  objects: string;
}

export interface Chapter {
  time: string;
  label: string;
}

export interface Package {
  id: number;
  idea_id: number;
  titles: TitleVariant[];
  thumbnail_concepts: ThumbnailConcept[];
  hooks: string[];
  description: string;
  chapters: Chapter[];
  tags: string[];
  pinned_comment: string;
}

export interface ScriptSection {
  time: string;
  label: string;
  beats: string[];
}

export interface Script {
  id: number;
  idea_id: number;
  sections: ScriptSection[];
}

export interface ChecklistItem {
  phase: string;
  label: string;
  done: boolean;
}

export interface Checklist {
  id: number;
  idea_id: number;
  items: ChecklistItem[];
}

export interface PublishPackage {
  id: number;
  idea_id: number;
  youtube_title: string;
  youtube_description: string;
  youtube_tags: string[];
  chapters: Chapter[];
  community_post: string;
  x_post: string;
  instagram_caption: string;
  tiktok_caption: string;
  threads_post: string;
  linkedin_post: string;
}

export interface Asset {
  id: number;
  name: string;
  category: string;
  url: string;
  tags: string[];
  meta: Record<string, unknown>;
  created_at: string;
}

export interface Video {
  id: number;
  idea_id: number | null;
  title: string;
  topic: string;
  hook: string;
  thumbnail_url: string;
  thumbnail_style: string;
  video_type: string;
  published_at: string | null;
  lessons_learned: string;
}

export interface Snapshot {
  id: number;
  video_id: number;
  views: number;
  ctr: number;
  retention: number;
  avd_seconds: number;
  subscribers_gained: number;
  likes: number;
  comments: number;
  shares: number;
  traffic_sources: Record<string, number>;
  search_keywords: string[];
  captured_at: string;
}

export interface PatternInsight {
  dimension: string;
  finding: string;
  sample_size: number;
}

export interface Note {
  id: number;
  video_id: number | null;
  what_worked: string;
  what_failed: string;
  repeat: string;
  avoid: string;
  created_at: string;
}

export interface Dashboard {
  ai_enabled: boolean;
  counts: {
    topics: number;
    ideas: number;
    in_production: number;
    published: number;
    assets: number;
    notes: number;
  };
  top_opportunities: { id: number; name: string; score: number; status: string }[];
  pipeline: Record<string, number>;
  insights: PatternInsight[];
}
