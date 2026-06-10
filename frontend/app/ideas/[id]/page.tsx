"use client";

import { useCallback, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import {
  api, Checklist, ChecklistItem, Idea, Package, PublishPackage, Script,
} from "@/lib/api";
import { Badge, Button, EmptyState, GlassCard, PageHeader, Spinner } from "@/components/ui";

const TABS = ["Packaging", "Script", "Production", "Publishing"] as const;
type Tab = (typeof TABS)[number];

export default function IdeaStudioPage() {
  const { id } = useParams<{ id: string }>();
  const [idea, setIdea] = useState<Idea | null>(null);
  const [tab, setTab] = useState<Tab>("Packaging");
  const [pkg, setPkg] = useState<Package | null>(null);
  const [script, setScript] = useState<Script | null>(null);
  const [checklist, setChecklist] = useState<Checklist | null>(null);
  const [publish, setPublish] = useState<PublishPackage | null>(null);
  const [busy, setBusy] = useState(false);
  const [notFound, setNotFound] = useState(false);

  const loadAll = useCallback(() => {
    api.get<Idea>(`/api/ideas/${id}`).then(setIdea).catch(() => setNotFound(true));
    api.get<Package>(`/api/ideas/${id}/package`).then(setPkg).catch(() => {});
    api.get<Script>(`/api/ideas/${id}/script`).then(setScript).catch(() => {});
    api.get<Checklist>(`/api/ideas/${id}/checklist`).then(setChecklist).catch(() => {});
    api.get<PublishPackage>(`/api/ideas/${id}/publish`).then(setPublish).catch(() => {});
  }, [id]);

  useEffect(loadAll, [loadAll]);

  async function generate(path: string) {
    setBusy(true);
    try {
      await api.post(`/api/ideas/${id}/${path}`);
      loadAll();
    } finally {
      setBusy(false);
    }
  }

  async function toggleItem(index: number) {
    if (!checklist) return;
    const items = checklist.items.map((item, i) =>
      i === index ? { ...item, done: !item.done } : item,
    );
    setChecklist({ ...checklist, items });
    await api.put(`/api/ideas/${id}/checklist`, { items });
  }

  if (notFound) return <EmptyState message="Idea not found." />;
  if (!idea) return <Spinner />;

  return (
    <div>
      <PageHeader
        title={idea.title}
        subtitle={idea.angle || undefined}
        action={
          <div className="flex items-center gap-2">
            <Badge label={idea.priority} />
            <Badge label={idea.status} />
            <span className="rounded-full bg-white/5 px-2.5 py-0.5 text-xs text-slate-400">
              {idea.video_type} · {idea.estimated_length}
            </span>
          </div>
        }
      />

      <div className="mb-6 flex gap-2">
        {TABS.map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`rounded-xl px-4 py-2 text-sm transition ${
              tab === t
                ? "bg-violet-600/20 text-violet-200 shadow-[inset_0_0_0_1px_rgba(167,139,250,0.3)]"
                : "text-slate-400 hover:bg-white/5"
            }`}
          >
            {t}
          </button>
        ))}
      </div>

      {tab === "Packaging" && (
        <section>
          <div className="mb-4">
            <Button onClick={() => generate("package")} disabled={busy}>
              {busy ? "Generating…" : pkg ? "↻ Regenerate Package" : "✦ Generate Package"}
            </Button>
          </div>
          {!pkg ? (
            <EmptyState message="No package yet — generate 10 titles, 5 thumbnail concepts, 3 hooks, description, chapters, tags and a pinned comment." />
          ) : (
            <div className="grid gap-6 xl:grid-cols-2">
              <GlassCard>
                <h3 className="mb-3 text-sm font-semibold uppercase tracking-wider text-slate-400">
                  Titles ({pkg.titles.length})
                </h3>
                <ul className="space-y-2">
                  {pkg.titles.map((t, i) => (
                    <li key={i} className="flex items-center gap-3 rounded-xl bg-white/5 px-3 py-2">
                      <span className="shrink-0 rounded-full bg-violet-500/15 px-2 py-0.5 text-[10px] uppercase tracking-wide text-violet-300">
                        {t.category.replace("_", "/")}
                      </span>
                      <span className="text-sm text-slate-200">{t.text}</span>
                    </li>
                  ))}
                </ul>
              </GlassCard>

              <div className="space-y-6">
                <GlassCard>
                  <h3 className="mb-3 text-sm font-semibold uppercase tracking-wider text-slate-400">
                    Hooks — result first
                  </h3>
                  <ol className="list-inside list-decimal space-y-2 text-sm text-slate-200">
                    {pkg.hooks.map((h, i) => (
                      <li key={i}>{h}</li>
                    ))}
                  </ol>
                </GlassCard>

                <GlassCard>
                  <h3 className="mb-3 text-sm font-semibold uppercase tracking-wider text-slate-400">
                    Thumbnail Concepts
                  </h3>
                  <div className="space-y-3">
                    {pkg.thumbnail_concepts.map((c, i) => (
                      <div key={i} className="rounded-xl bg-white/5 p-3">
                        <div className="flex items-center gap-2">
                          <span className="font-semibold text-slate-100">“{c.text}”</span>
                          <span className="flex gap-1">
                            {c.palette.map((hex) => (
                              <span
                                key={hex}
                                title={hex}
                                className="h-3.5 w-3.5 rounded-full border border-white/20"
                                style={{ background: hex }}
                              />
                            ))}
                          </span>
                        </div>
                        <p className="mt-1 text-xs text-slate-400">
                          {c.expression} · {c.layout} · {c.objects}
                          {c.logos.length > 0 && ` · logos: ${c.logos.join(", ")}`}
                        </p>
                      </div>
                    ))}
                  </div>
                </GlassCard>
              </div>

              <GlassCard>
                <h3 className="mb-3 text-sm font-semibold uppercase tracking-wider text-slate-400">
                  Description & Chapters
                </h3>
                <p className="whitespace-pre-line text-sm text-slate-300">{pkg.description}</p>
                <ul className="mt-4 space-y-1 text-sm">
                  {pkg.chapters.map((c, i) => (
                    <li key={i} className="flex gap-3">
                      <span className="w-12 font-mono text-cyan-300">{c.time}</span>
                      <span className="text-slate-300">{c.label}</span>
                    </li>
                  ))}
                </ul>
              </GlassCard>

              <GlassCard>
                <h3 className="mb-3 text-sm font-semibold uppercase tracking-wider text-slate-400">
                  Tags & Pinned Comment
                </h3>
                <div className="flex flex-wrap gap-1.5">
                  {pkg.tags.map((tag) => (
                    <span key={tag} className="rounded-full bg-white/5 px-2.5 py-1 text-xs text-slate-300">
                      #{tag}
                    </span>
                  ))}
                </div>
                <div className="mt-4 rounded-xl border border-amber-500/20 bg-amber-500/10 p-3 text-sm text-amber-100">
                  📌 {pkg.pinned_comment}
                </div>
              </GlassCard>
            </div>
          )}
        </section>
      )}

      {tab === "Script" && (
        <section>
          <div className="mb-4">
            <Button onClick={() => generate("script")} disabled={busy}>
              {busy ? "Generating…" : script ? "↻ Regenerate Outline" : "✦ Generate Outline"}
            </Button>
          </div>
          {!script ? (
            <EmptyState message="No outline yet. Outlines only — never robotic word-for-word scripts." />
          ) : (
            <div className="space-y-4">
              {script.sections.map((s, i) => (
                <GlassCard key={i}>
                  <div className="flex items-baseline gap-3">
                    <span className="font-mono text-sm text-cyan-300">{s.time}</span>
                    <h3 className="font-medium text-slate-100">{s.label}</h3>
                  </div>
                  <ul className="mt-2 list-inside list-disc space-y-1 text-sm text-slate-300">
                    {s.beats.map((b, j) => (
                      <li key={j}>{b}</li>
                    ))}
                  </ul>
                </GlassCard>
              ))}
            </div>
          )}
        </section>
      )}

      {tab === "Production" && (
        <section>
          <div className="mb-4">
            <Button onClick={() => generate("checklist")} disabled={busy}>
              {busy ? "Creating…" : checklist ? "↻ Reset Checklist" : "✦ Create Checklist"}
            </Button>
          </div>
          {!checklist ? (
            <EmptyState message="No checklist yet — recording, editing and export steps for this video." />
          ) : (
            <div className="grid gap-6 lg:grid-cols-3">
              {["recording", "editing", "export"].map((phase) => (
                <GlassCard key={phase}>
                  <h3 className="mb-3 text-sm font-semibold uppercase tracking-wider text-slate-400">
                    {phase}
                  </h3>
                  <ul className="space-y-2">
                    {checklist.items.map((item: ChecklistItem, i: number) =>
                      item.phase === phase ? (
                        <li key={i}>
                          <label className="flex cursor-pointer items-start gap-2 text-sm">
                            <input
                              type="checkbox"
                              checked={item.done}
                              onChange={() => toggleItem(i)}
                              className="mt-0.5 accent-violet-500"
                            />
                            <span className={item.done ? "text-slate-500 line-through" : "text-slate-200"}>
                              {item.label}
                            </span>
                          </label>
                        </li>
                      ) : null,
                    )}
                  </ul>
                </GlassCard>
              ))}
            </div>
          )}
        </section>
      )}

      {tab === "Publishing" && (
        <section>
          <div className="mb-4">
            <Button onClick={() => generate("publish")} disabled={busy}>
              {busy ? "Generating…" : publish ? "↻ Regenerate Upload Package" : "✦ Generate Upload Package"}
            </Button>
          </div>
          {!publish ? (
            <EmptyState message="No upload package yet — YouTube metadata plus posts for X, Instagram, TikTok, Threads and LinkedIn." />
          ) : (
            <div className="grid gap-6 xl:grid-cols-2">
              <GlassCard>
                <h3 className="mb-3 text-sm font-semibold uppercase tracking-wider text-slate-400">
                  YouTube
                </h3>
                <p className="font-medium text-slate-100">{publish.youtube_title}</p>
                <p className="mt-2 whitespace-pre-line text-sm text-slate-300">
                  {publish.youtube_description}
                </p>
                <div className="mt-3 flex flex-wrap gap-1.5">
                  {publish.youtube_tags.map((t) => (
                    <span key={t} className="rounded-full bg-white/5 px-2.5 py-1 text-xs text-slate-300">
                      #{t}
                    </span>
                  ))}
                </div>
              </GlassCard>
              <div className="space-y-4">
                {(
                  [
                    ["Community Post", publish.community_post],
                    ["X", publish.x_post],
                    ["Instagram", publish.instagram_caption],
                    ["TikTok", publish.tiktok_caption],
                    ["Threads", publish.threads_post],
                    ["LinkedIn", publish.linkedin_post],
                  ] as const
                ).map(([label, text]) => (
                  <GlassCard key={label}>
                    <h3 className="mb-2 text-xs font-semibold uppercase tracking-wider text-slate-400">
                      {label}
                    </h3>
                    <p className="whitespace-pre-line text-sm text-slate-300">{text}</p>
                  </GlassCard>
                ))}
              </div>
            </div>
          )}
        </section>
      )}
    </div>
  );
}
