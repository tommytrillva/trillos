"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api, Idea } from "@/lib/api";
import { Badge, EmptyState, GlassCard, PageHeader, Spinner } from "@/components/ui";

export default function IdeasPage() {
  const [ideas, setIdeas] = useState<Idea[] | null>(null);

  useEffect(() => {
    api.get<Idea[]>("/api/ideas").then(setIdeas).catch(() => setIdeas([]));
  }, []);

  return (
    <div>
      <PageHeader
        title="Idea Engine"
        subtitle="Every opportunity becomes typed, angled, prioritized video ideas. Open one to package it."
      />
      {!ideas ? (
        <Spinner />
      ) : ideas.length === 0 ? (
        <EmptyState message="No ideas yet — generate them from a topic in Trend Radar." />
      ) : (
        <div className="grid gap-4 lg:grid-cols-2">
          {ideas.map((idea) => (
            <Link key={idea.id} href={`/ideas/${idea.id}`}>
              <GlassCard hover className="h-full">
                <div className="flex items-start justify-between gap-3">
                  <h3 className="font-medium text-slate-100">{idea.title}</h3>
                  <Badge label={idea.priority} />
                </div>
                {idea.angle && (
                  <p className="mt-2 text-sm text-slate-400">{idea.angle}</p>
                )}
                <div className="mt-4 flex flex-wrap items-center gap-2 text-xs">
                  <Badge label={idea.status} />
                  <span className="rounded-full bg-white/5 px-2.5 py-0.5 text-slate-400">
                    {idea.video_type}
                  </span>
                  <span className="rounded-full bg-white/5 px-2.5 py-0.5 text-slate-400">
                    {idea.estimated_length}
                  </span>
                </div>
              </GlassCard>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
