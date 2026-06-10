"use client";

import { useEffect, useMemo, useState } from "react";
import { Background, Controls, Edge, MiniMap, Node, ReactFlow } from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { api, Idea, Topic } from "@/lib/api";
import { PageHeader } from "@/components/ui";

const STAGES = [
  { id: "discover", label: "Discover", x: 0 },
  { id: "evaluate", label: "Evaluate", x: 260 },
  { id: "package", label: "Package", x: 520 },
  { id: "produce", label: "Produce", x: 780 },
  { id: "publish", label: "Publish", x: 1040 },
  { id: "analyze", label: "Analyze", x: 1300 },
  { id: "learn", label: "Learn", x: 1560 },
];

const stageStyle = {
  background: "rgba(124,58,237,0.18)",
  border: "1px solid rgba(167,139,250,0.5)",
  borderRadius: 14,
  color: "#ede9fe",
  fontWeight: 600,
  width: 180,
  backdropFilter: "blur(12px)",
};

const itemStyle = {
  background: "rgba(255,255,255,0.05)",
  border: "1px solid rgba(148,163,184,0.2)",
  borderRadius: 12,
  color: "#cbd5e1",
  fontSize: 11,
  width: 180,
  backdropFilter: "blur(12px)",
};

const STATUS_STAGE: Record<string, string> = {
  idea: "evaluate",
  packaging: "package",
  production: "produce",
  published: "publish",
};

export default function CanvasPage() {
  const [topics, setTopics] = useState<Topic[]>([]);
  const [ideas, setIdeas] = useState<Idea[]>([]);

  useEffect(() => {
    api.get<Topic[]>("/api/topics").then(setTopics).catch(() => {});
    api.get<Idea[]>("/api/ideas").then(setIdeas).catch(() => {});
  }, []);

  const { nodes, edges } = useMemo(() => {
    const nodes: Node[] = STAGES.map((s) => ({
      id: s.id,
      position: { x: s.x, y: 0 },
      data: { label: s.label },
      style: stageStyle,
    }));
    const edges: Edge[] = STAGES.slice(0, -1).map((s, i) => ({
      id: `stage-${s.id}`,
      source: s.id,
      target: STAGES[i + 1].id,
      animated: true,
      style: { stroke: "rgba(167,139,250,0.6)" },
    }));
    // loop back: learn feeds discover
    edges.push({
      id: "loop",
      source: "learn",
      target: "discover",
      animated: true,
      label: "feedback loop",
      style: { stroke: "rgba(34,211,238,0.5)" },
      labelStyle: { fill: "#67e8f9", fontSize: 10 },
      labelBgStyle: { fill: "transparent" },
    });

    topics.slice(0, 6).forEach((t, i) => {
      const id = `topic-${t.id}`;
      nodes.push({
        id,
        position: { x: 0, y: 110 + i * 70 },
        data: { label: `${t.name} · ${Math.round(t.opportunity_score)}` },
        style: itemStyle,
      });
      edges.push({
        id: `e-${id}`,
        source: id,
        target: "discover",
        style: { stroke: "rgba(148,163,184,0.3)" },
      });
    });

    const perStage: Record<string, number> = {};
    ideas.slice(0, 18).forEach((idea) => {
      const stage = STATUS_STAGE[idea.status] ?? "evaluate";
      const stageX = STAGES.find((s) => s.id === stage)?.x ?? 260;
      const row = (perStage[stage] = (perStage[stage] ?? 0) + 1);
      const id = `idea-${idea.id}`;
      nodes.push({
        id,
        position: { x: stageX, y: 110 + (row - 1) * 70 },
        data: { label: idea.title },
        style: itemStyle,
      });
      edges.push({
        id: `e-${id}`,
        source: stage,
        target: id,
        style: { stroke: "rgba(148,163,184,0.3)" },
      });
    });

    return { nodes, edges };
  }, [topics, ideas]);

  return (
    <div>
      <PageHeader
        title="Workflow Canvas"
        subtitle="The whole operating loop on an infinite canvas — topics enter at Discover, learnings feed back in."
      />
      <div className="glass h-[70vh] overflow-hidden">
        <ReactFlow nodes={nodes} edges={edges} fitView colorMode="dark" proOptions={{ hideAttribution: false }}>
          <Background color="rgba(148,163,184,0.15)" gap={24} />
          <Controls />
          <MiniMap
            pannable
            zoomable
            style={{ background: "rgba(12,15,26,0.9)" }}
            maskColor="rgba(7,9,15,0.6)"
            nodeColor={() => "rgba(124,58,237,0.6)"}
          />
        </ReactFlow>
      </div>
    </div>
  );
}
