"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const NAV = [
  { href: "/", label: "Dashboard", icon: "◈" },
  { href: "/trends", label: "Trend Radar", icon: "◉" },
  { href: "/ideas", label: "Idea Engine", icon: "✦" },
  { href: "/canvas", label: "Workflow Canvas", icon: "⬡" },
  { href: "/analytics", label: "Analytics & Learning", icon: "▲" },
  { href: "/assets", label: "Asset Library", icon: "▣" },
];

export default function Sidebar() {
  const pathname = usePathname();
  return (
    <aside className="glass fixed inset-y-4 left-4 z-20 flex w-56 flex-col rounded-2xl p-4">
      <Link href="/" className="mb-8 block px-2">
        <div className="text-lg font-bold tracking-tight text-slate-100">
          Tommy Trill <span className="text-violet-400">OS</span>
        </div>
        <div className="mt-0.5 text-[11px] uppercase tracking-widest text-slate-500">
          Creator Operating System
        </div>
      </Link>
      <nav className="flex flex-1 flex-col gap-1">
        {NAV.map((item) => {
          const active =
            item.href === "/" ? pathname === "/" : pathname.startsWith(item.href);
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 rounded-xl px-3 py-2 text-sm transition ${
                active
                  ? "bg-violet-600/20 text-violet-200 shadow-[inset_0_0_0_1px_rgba(167,139,250,0.3)]"
                  : "text-slate-400 hover:bg-white/5 hover:text-slate-200"
              }`}
            >
              <span className="text-xs">{item.icon}</span>
              {item.label}
            </Link>
          );
        })}
      </nav>
      <div className="px-2 text-[11px] leading-relaxed text-slate-600">
        Discover → Evaluate → Package → Produce → Publish → Analyze → Learn
      </div>
    </aside>
  );
}
