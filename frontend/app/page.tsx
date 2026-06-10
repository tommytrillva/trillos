"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api, Dashboard } from "@/lib/api";
import { Badge, EmptyState, GlassCard, PageHeader, ScoreRing, Spinner } from "@/components/ui";

const PIPELINE_STAGES = ["idea", "packaging", "production", "published"];

export default function DashboardPage() {
  const [data, setData] = useState<Dashboard | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .get<Dashboard>("/api/dashboard")
      .then(setData)
      .catch((e) => setError(e.message));
  }, []);

  if (error)
    return (
      <EmptyState message={`Backend unreachable (${error}). Start it with: uvicorn app.main:app --reload`} />
    );
  if (!data) return <Spinner />;

  return (
    <div>
      <PageHeader
        title="Mission Control"
        subtitle={
          data.ai_enabled
            ? "Claude is wired in — generation runs at full power."
            : "Running in template mode — set ANTHROPIC_API_KEY on the backend to enable Claude."
        }
      />

      <div className="grid grid-cols-2 gap-4 md:grid-cols-3 xl:grid-cols-6">
        {Object.entries(data.counts).map(([key, value]) => (
          <GlassCard key={key} hover>
            <div className="text-3xl font-semibold text-slate-100">{value}</div>
            <div className="mt-1 text-xs uppercase tracking-wider text-slate-500">
              {key.replace("_", " ")}
            </div>
          </GlassCard>
        ))}
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <GlassCard>
          <h2 className="mb-4 text-sm font-semibold uppercase tracking-wider text-slate-400">
            Top Opportunities
          </h2>
          {data.top_opportunities.length === 0 ? (
            <p className="text-sm text-slate-500">
              No topics yet — add one in <Link className="text-violet-300 underline" href="/trends">Trend Radar</Link>.
            </p>
          ) : (
            <ul className="space-y-3">
              {data.top_opportunities.map((t) => (
                <li key={t.id} className="flex items-center gap-4">
                  <ScoreRing score={t.score} size={48} />
                  <div className="min-w-0 flex-1">
                    <Link
                      href="/trends"
                      className="block truncate text-sm font-medium text-slate-200 hover:text-violet-300"
                    >
                      {t.name}
                    </Link>
                  </div>
                  <Badge label={t.status} />
                </li>
              ))}
            </ul>
          )}
        </GlassCard>

        <GlassCard>
          <h2 className="mb-4 text-sm font-semibold uppercase tracking-wider text-slate-400">
            Pipeline
          </h2>
          <div className="space-y-4">
            {PIPELINE_STAGES.map((stage) => {
              const count = data.pipeline[stage] ?? 0;
              const total = Math.max(1, Object.values(data.pipeline).reduce((a, b) => a + b, 0));
              return (
                <div key={stage}>
                  <div className="mb-1 flex justify-between text-xs text-slate-400">
                    <span className="capitalize">{stage}</span>
                    <span>{count}</span>
                  </div>
                  <div className="h-2 rounded-full bg-white/5">
                    <div
                      className="h-2 rounded-full bg-gradient-to-r from-violet-600 to-cyan-400"
                      style={{ width: `${(count / total) * 100}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>

          <h2 className="mb-3 mt-8 text-sm font-semibold uppercase tracking-wider text-slate-400">
            Learned Patterns
          </h2>
          {data.insights.length === 0 ? (
            <p className="text-sm text-slate-500">
              Patterns appear once at least two videos have analytics snapshots.
            </p>
          ) : (
            <ul className="space-y-2">
              {data.insights.map((p, i) => (
                <li key={i} className="rounded-xl bg-emerald-500/10 px-3 py-2 text-sm text-emerald-200">
                  {p.finding}
                </li>
              ))}
            </ul>
          )}
        </GlassCard>
      </div>
    </div>
  );
}
