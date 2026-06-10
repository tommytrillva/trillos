"use client";

import { useCallback, useEffect, useState } from "react";
import { api, Asset } from "@/lib/api";
import { Button, EmptyState, GlassCard, PageHeader, Spinner } from "@/components/ui";

const CATEGORY_LABELS: Record<string, string> = {
  logo: "Logos",
  app_icon: "App Icons",
  lut: "LUTs",
  sfx: "Sound Effects",
  motion_graphic: "Motion Graphics",
  thumbnail_template: "Thumbnail Templates",
  font: "Fonts",
  lower_third: "Lower Thirds",
  intro_stinger: "Intro Stingers",
  face_cutout: "Face Cutouts",
  brand_color: "Brand Colors",
};

export default function AssetsPage() {
  const [assets, setAssets] = useState<Asset[] | null>(null);
  const [categories, setCategories] = useState<string[]>([]);
  const [filter, setFilter] = useState<string>("");
  const [form, setForm] = useState({ name: "", category: "logo", url: "" });
  const [showForm, setShowForm] = useState(false);

  const load = useCallback(() => {
    api
      .get<Asset[]>(`/api/assets${filter ? `?category=${filter}` : ""}`)
      .then(setAssets)
      .catch(() => setAssets([]));
  }, [filter]);

  useEffect(() => {
    api.get<string[]>("/api/assets/categories").then(setCategories).catch(() => {});
  }, []);

  useEffect(load, [load]);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    await api.post("/api/assets", { ...form, tags: [], meta: {} });
    setForm({ name: "", category: "logo", url: "" });
    setShowForm(false);
    load();
  }

  return (
    <div>
      <PageHeader
        title="Asset Library"
        subtitle="Brand kit and production assets — logos, LUTs, SFX, templates, cutouts, colors."
        action={
          <Button onClick={() => setShowForm((v) => !v)}>
            {showForm ? "Close" : "+ Add Asset"}
          </Button>
        }
      />

      {showForm && (
        <GlassCard className="mb-6">
          <form onSubmit={submit} className="grid items-end gap-4 md:grid-cols-4">
            <label className="block text-sm">
              <span className="text-slate-400">Name</span>
              <input
                required
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                className="mt-1 w-full rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-slate-100 outline-none focus:border-violet-500"
              />
            </label>
            <label className="block text-sm">
              <span className="text-slate-400">Category</span>
              <select
                value={form.category}
                onChange={(e) => setForm({ ...form, category: e.target.value })}
                className="mt-1 w-full rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-slate-100 outline-none focus:border-violet-500 [&>option]:bg-slate-900"
              >
                {categories.map((c) => (
                  <option key={c} value={c}>{CATEGORY_LABELS[c] ?? c}</option>
                ))}
              </select>
            </label>
            <label className="block text-sm">
              <span className="text-slate-400">URL / path (optional)</span>
              <input
                value={form.url}
                onChange={(e) => setForm({ ...form, url: e.target.value })}
                className="mt-1 w-full rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-slate-100 outline-none focus:border-violet-500"
              />
            </label>
            <Button type="submit">Save Asset</Button>
          </form>
        </GlassCard>
      )}

      <div className="mb-6 flex flex-wrap gap-2">
        <button
          onClick={() => setFilter("")}
          className={`rounded-full px-3 py-1.5 text-xs transition ${
            !filter ? "bg-violet-600/30 text-violet-200" : "bg-white/5 text-slate-400 hover:text-slate-200"
          }`}
        >
          All
        </button>
        {categories.map((c) => (
          <button
            key={c}
            onClick={() => setFilter(c)}
            className={`rounded-full px-3 py-1.5 text-xs transition ${
              filter === c ? "bg-violet-600/30 text-violet-200" : "bg-white/5 text-slate-400 hover:text-slate-200"
            }`}
          >
            {CATEGORY_LABELS[c] ?? c}
          </button>
        ))}
      </div>

      {!assets ? (
        <Spinner />
      ) : assets.length === 0 ? (
        <EmptyState message="No assets in this category yet." />
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          {assets.map((a) => (
            <GlassCard key={a.id} hover>
              <div className="flex items-start justify-between gap-2">
                <div className="min-w-0">
                  <div className="truncate text-sm font-medium text-slate-100">{a.name}</div>
                  <div className="mt-1 text-xs text-slate-500">
                    {CATEGORY_LABELS[a.category] ?? a.category}
                  </div>
                </div>
                {typeof a.meta?.hex === "string" && (
                  <span
                    className="h-6 w-6 shrink-0 rounded-full border border-white/20"
                    style={{ background: a.meta.hex }}
                    title={a.meta.hex}
                  />
                )}
              </div>
              <div className="mt-3 flex items-center justify-between">
                {a.url ? (
                  <a
                    href={a.url}
                    target="_blank"
                    rel="noreferrer"
                    className="text-xs text-cyan-300 hover:underline"
                  >
                    Open ↗
                  </a>
                ) : (
                  <span className="text-xs text-slate-600">no file linked</span>
                )}
                <button
                  onClick={() => api.delete(`/api/assets/${a.id}`).then(load)}
                  className="text-xs text-slate-500 transition hover:text-rose-400"
                >
                  Delete
                </button>
              </div>
            </GlassCard>
          ))}
        </div>
      )}
    </div>
  );
}
