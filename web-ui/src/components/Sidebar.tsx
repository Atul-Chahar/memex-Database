"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  BookOpen,
  GitBranch,
  Calendar,
  Search,
  Activity,
  LayoutDashboard,
  Settings,
  FileText,
} from "lucide-react";

const navItems = [
  { href: "/", icon: LayoutDashboard, label: "Dashboard" },
  { href: "/pages", icon: FileText, label: "Pages" },
  { href: "/search", icon: Search, label: "Search" },
  { href: "/graph", icon: GitBranch, label: "Knowledge Graph" },
  { href: "/calendar", icon: Calendar, label: "Calendar" },
  { href: "/activity", icon: Activity, label: "Activity" },
  { href: "/settings", icon: Settings, label: "Settings" },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="w-56 flex flex-col bg-zinc-950 text-zinc-200 h-full shrink-0">
      <div className="p-4 flex items-center gap-2 border-b border-zinc-800">
        <BookOpen className="w-5 h-5 text-emerald-400" />
        <span className="font-semibold text-sm tracking-tight">Memex Wiki</span>
      </div>

      <nav className="flex-1 p-2 space-y-0.5">
        {navItems.map(({ href, icon: Icon, label }) => {
          const active = href === "/" ? pathname === "/" : pathname.startsWith(href);
          return (
            <Link
              key={href}
              href={href}
              className={`flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm transition-colors ${
                active
                  ? "bg-emerald-900/40 text-emerald-300"
                  : "text-zinc-400 hover:text-zinc-100 hover:bg-zinc-900"
              }`}
            >
              <Icon className="w-4 h-4" />
              {label}
            </Link>
          );
        })}
      </nav>

      <div className="p-4 border-t border-zinc-800">
        <div className="text-xs text-zinc-600">
          <div className="font-medium text-zinc-500 mb-1">Memex API</div>
          <div className="flex items-center gap-1.5">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
            <span>Connected</span>
          </div>
        </div>
      </div>
    </aside>
  );
}