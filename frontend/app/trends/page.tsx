"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { api, Topic } from "@/lib/api";
import { Badge, Button, EmptyState, GlassCard, PageHeader, ScoreRing, Spinner } from "@/components/ui";

const SCORE_FIELDS = [
  ["search_score", "Search Demand"],
  ["urgency_score", "Urgency"],
  ["authority_score", "Authority"],
  ["interest_score", "Interest"],
  ["competition_score", "Competition"],
] as const;

type ScoreField = (typeof SCORE_FIELDS)[number][0];

const DEFAULT_FORM = {
  name: "",
  source: "manual",
  notes: "",
  search_score: 5,
  urgency_score: 5,
  authority_score: 5,
  interest_score: 5,
  competition_score: 5,
};

export default function TrendsPage() {
  const router = useRouter();
  const [topics, setTopics] = useState<Topic[] | null>(null);
  const [form, setForm] = useState({ ...DEFAULT_FORM });
  const [showForm, setShowForm] = useState(false);
  const [busy, setBusy] = useState<number | null>(null);

  const load = useCallback(() => {
    api.get<Topic[]>("/api/topics").then(setTopics).catch(() => setTopics([]));
  }, []);

  useEffect(load, [load]);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    await api.post("/api/topics", form);
    setForm({ ...DEFAULT_FORM });
    setShowForm(false);
    load();
  }

  async function generateIdeas(topicId: number) {
    setBusy(topicId);
    try {
      await api.post(`/api/ideas/generate/${topicId}`);
      router.push("/ideas");
    } finally {
      setBusy(null);
    }
  }

  return (
    <div>
      <PageHeader
        title="Trend Radar"
        subtitle="Detect opportunities before competitors. Score demand, urgency, authority, interest — and the competition."
        action={
          <Button onClick={() => setShowForm((v) => !v)}>
            {showForm ? "Close" : "+ Add Topic"}
          </Button>
        }
      />

      {showForm && (
        <GlassCard className="mb-6">
          <form onSubmit={submit} className="space-y-4">
            <div className="grid gap-4 md:grid-cols-2">
              <label className="block text-sm">
                <span className="text-slate-400">Topic</span>
                <input
                  required
                  value={form.name}
                  onChange={(e) => setForm({ ...form, name: e.target.value })}
                  placeholder="e.g. Higgsfield DaVinci Plugin"
                  className="mt-1 w-full rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-slate-100 outline-none focus:border-violet-500"
                />
              </label>
              <label className="block text-sm">
                <span className="text-slate-400">Source</span>
                <select
                  value={form.source}
                  onChange={(e) => setForm({ ...form, source: e.target.value })}
                  className="mt-1 w-full rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-slate-100 outline-none focus:border-violet-500 [&>option]:bg-slate-900"
                >
                  {["manual", "youtube", "x", "reddit", "product_hunt", "openai", "google", "anthropic", "midjourney", "runway", "kling", "higgsfield", "adobe", "davinci"].map((s) => (
                    <option key={s} value={s}>{s}</option>
                  ))}
                </select>
              </label>
            </div>
            <label className="block text-sm">
              <span className="text-slate-400">Notes</span>
              <textarea
                value={form.notes}
                onChange={(e) => setForm({ ...form, notes: e.target.value })}
                rows={2}
                className="mt-1 w-full rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-slate-100 outline-none focus:border-violet-500"
              />
            </label>
            <div className="grid gap-4 md:grid-cols-5">
              {SCORE_FIELDS.map(([field, label]) => (
                <label key={field} className="block text-sm">
                  <span className="flex justify-between text-slate-400">
                    {label} <span className="text-violet-300">{form[field as ScoreField]}</span>
                  </span>
                  <input
                    type="range"
                    min={1}
                    max={10}
                    value={form[field as ScoreField]}
                    onChange={(e) =>
                      setForm({ ...form, [field]: Number(e.target.value) })
                    }
                    className="mt-2 w-full"
                  />
                </label>
              ))}
            </div>
            <Button type="submit">Score Opportunity</Button>
          </form>
        </GlassCard>
      )}

      {!topics ? (
        <Spinner />
      ) : topics.length === 0 ? (
        <EmptyState message="No topics on the radar yet. Add one to score its opportunity." />
      ) : (
        <div className="grid gap-4 lg:grid-cols-2">
          {topics.map((t) => (
            <GlassCard key={t.id} hover>
              <div className="flex items-start gap-4">
                <ScoreRing score={t.opportunity_score} />
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <h3 className="truncate font-medium text-slate-100">{t.name}</h3>
                    <Badge label={t.status} />
                  </div>
                  <p className="mt-0.5 text-xs text-slate-500">via {t.source}</p>
                  <div className="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-xs text-slate-400">
                    <span>Search {t.search_score}</span>
                    <span>Urgency {t.urgency_score}</span>
                    <span>Authority {t.authority_score}</span>
                    <span>Interest {t.interest_score}</span>
                    <span className="text-rose-300/70">Competition {t.competition_score}</span>
                  </div>
                </div>
              </div>
              <div className="mt-4 flex gap-2">
                <Button onClick={() => generateIdeas(t.id)} disabled={busy === t.id}>
                  {busy === t.id ? "Generating…" : "✦ Generate Ideas"}
                </Button>
                <Button
                  variant="ghost"
                  onClick={() =>
                    api
                      .patch(`/api/topics/${t.id}`, {
                        status: t.status === "archived" ? "new" : "archived",
                      })
                      .then(load)
                  }
                >
                  {t.status === "archived" ? "Restore" : "Archive"}
                </Button>
              </div>
            </GlassCard>
          ))}
        </div>
      )}
    </div>
  );
}
