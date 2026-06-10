"use client";

import { useCallback, useEffect, useState } from "react";
import { api, Note, PatternInsight, Snapshot, Video } from "@/lib/api";
import { Button, EmptyState, GlassCard, PageHeader, Spinner } from "@/components/ui";

const SNAPSHOT_FIELDS = [
  ["views", "Views"],
  ["ctr", "CTR %"],
  ["retention", "Retention %"],
  ["avd_seconds", "AVD (s)"],
  ["subscribers_gained", "Subs +"],
  ["likes", "Likes"],
  ["comments", "Comments"],
  ["shares", "Shares"],
] as const;

export default function AnalyticsPage() {
  const [videos, setVideos] = useState<Video[] | null>(null);
  const [insights, setInsights] = useState<PatternInsight[]>([]);
  const [notes, setNotes] = useState<Note[]>([]);
  const [selected, setSelected] = useState<Video | null>(null);
  const [snapshots, setSnapshots] = useState<Snapshot[]>([]);
  const [snapForm, setSnapForm] = useState<Record<string, number>>({});
  const [busy, setBusy] = useState(false);

  const load = useCallback(() => {
    api.get<Video[]>("/api/videos").then(setVideos).catch(() => setVideos([]));
    api.get<PatternInsight[]>("/api/analytics/patterns").then(setInsights).catch(() => {});
    api.get<Note[]>("/api/notes").then(setNotes).catch(() => {});
  }, []);

  useEffect(load, [load]);

  useEffect(() => {
    if (selected) {
      api
        .get<Snapshot[]>(`/api/videos/${selected.id}/snapshots`)
        .then(setSnapshots)
        .catch(() => setSnapshots([]));
    }
  }, [selected]);

  async function addSnapshot(e: React.FormEvent) {
    e.preventDefault();
    if (!selected) return;
    await api.post(`/api/videos/${selected.id}/snapshots`, snapForm);
    setSnapForm({});
    api.get<Snapshot[]>(`/api/videos/${selected.id}/snapshots`).then(setSnapshots);
    load();
  }

  async function generateNotes() {
    if (!selected) return;
    setBusy(true);
    try {
      await api.post(`/api/videos/${selected.id}/notes/generate`);
      load();
    } finally {
      setBusy(false);
    }
  }

  return (
    <div>
      <PageHeader
        title="Analytics & Learning"
        subtitle="Track every upload, detect patterns across videos, and turn results into Creator Notes."
      />

      {insights.length > 0 && (
        <div className="mb-6 grid gap-3 lg:grid-cols-2">
          {insights.map((p, i) => (
            <div key={i} className="rounded-2xl border border-emerald-500/20 bg-emerald-500/10 px-4 py-3 text-sm text-emerald-200">
              ▲ {p.finding}
              <span className="ml-2 text-xs text-emerald-400/60">n={p.sample_size}</span>
            </div>
          ))}
        </div>
      )}

      {!videos ? (
        <Spinner />
      ) : videos.length === 0 ? (
        <EmptyState message="No published videos in the knowledge database yet." />
      ) : (
        <div className="grid gap-6 lg:grid-cols-[320px_1fr]">
          <div className="space-y-3">
            {videos.map((v) => (
              <button
                key={v.id}
                onClick={() => setSelected(v)}
                className={`glass glass-hover w-full p-4 text-left ${
                  selected?.id === v.id ? "border-violet-500/60" : ""
                }`}
              >
                <div className="text-sm font-medium text-slate-100">{v.title}</div>
                <div className="mt-1 text-xs text-slate-500">
                  {v.video_type || "—"} · {v.thumbnail_style || "no style"} thumbnail
                </div>
              </button>
            ))}
          </div>

          <div>
            {!selected ? (
              <EmptyState message="Select a video to view snapshots and generate Creator Notes." />
            ) : (
              <div className="space-y-6">
                <GlassCard>
                  <div className="flex items-center justify-between gap-4">
                    <h2 className="font-medium text-slate-100">{selected.title}</h2>
                    <Button onClick={generateNotes} disabled={busy}>
                      {busy ? "Thinking…" : "✦ Generate Creator Notes"}
                    </Button>
                  </div>
                  {selected.hook && (
                    <p className="mt-2 text-sm text-slate-400">Hook: “{selected.hook}”</p>
                  )}
                </GlassCard>

                <GlassCard>
                  <h3 className="mb-3 text-sm font-semibold uppercase tracking-wider text-slate-400">
                    Analytics Snapshots
                  </h3>
                  {snapshots.length === 0 ? (
                    <p className="text-sm text-slate-500">No snapshots yet.</p>
                  ) : (
                    <div className="overflow-x-auto">
                      <table className="w-full text-sm">
                        <thead>
                          <tr className="text-left text-xs uppercase tracking-wider text-slate-500">
                            <th className="py-2 pr-4">Captured</th>
                            {SNAPSHOT_FIELDS.map(([k, label]) => (
                              <th key={k} className="py-2 pr-4">{label}</th>
                            ))}
                          </tr>
                        </thead>
                        <tbody>
                          {snapshots.map((s) => (
                            <tr key={s.id} className="border-t border-white/5 text-slate-300">
                              <td className="py-2 pr-4 text-xs text-slate-500">
                                {new Date(s.captured_at).toLocaleDateString()}
                              </td>
                              {SNAPSHOT_FIELDS.map(([k]) => (
                                <td key={k} className="py-2 pr-4">{s[k]}</td>
                              ))}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}

                  <form onSubmit={addSnapshot} className="mt-4 grid grid-cols-2 gap-3 md:grid-cols-4">
                    {SNAPSHOT_FIELDS.map(([key, label]) => (
                      <label key={key} className="block text-xs text-slate-400">
                        {label}
                        <input
                          type="number"
                          step="any"
                          value={snapForm[key] ?? ""}
                          onChange={(e) =>
                            setSnapForm({ ...snapForm, [key]: Number(e.target.value) })
                          }
                          className="mt-1 w-full rounded-lg border border-white/10 bg-white/5 px-2 py-1.5 text-slate-100 outline-none focus:border-violet-500"
                        />
                      </label>
                    ))}
                    <div className="col-span-2 md:col-span-4">
                      <Button type="submit" variant="ghost">+ Record Snapshot</Button>
                    </div>
                  </form>
                </GlassCard>

                <GlassCard>
                  <h3 className="mb-3 text-sm font-semibold uppercase tracking-wider text-slate-400">
                    Creator Notes
                  </h3>
                  {notes.filter((n) => n.video_id === selected.id).length === 0 ? (
                    <p className="text-sm text-slate-500">
                      No notes yet — generate them after recording a snapshot.
                    </p>
                  ) : (
                    <div className="space-y-4">
                      {notes
                        .filter((n) => n.video_id === selected.id)
                        .map((n) => (
                          <div key={n.id} className="grid gap-3 rounded-xl bg-white/5 p-4 md:grid-cols-2">
                            <div>
                              <div className="text-xs font-semibold uppercase text-emerald-300">What worked</div>
                              <p className="mt-1 text-sm text-slate-300">{n.what_worked}</p>
                            </div>
                            <div>
                              <div className="text-xs font-semibold uppercase text-rose-300">What failed</div>
                              <p className="mt-1 text-sm text-slate-300">{n.what_failed}</p>
                            </div>
                            <div>
                              <div className="text-xs font-semibold uppercase text-cyan-300">Repeat</div>
                              <p className="mt-1 text-sm text-slate-300">{n.repeat}</p>
                            </div>
                            <div>
                              <div className="text-xs font-semibold uppercase text-amber-300">Avoid</div>
                              <p className="mt-1 text-sm text-slate-300">{n.avoid}</p>
                            </div>
                          </div>
                        ))}
                    </div>
                  )}
                </GlassCard>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
