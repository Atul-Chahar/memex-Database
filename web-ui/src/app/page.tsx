"use client";

import { useEffect, useState } from "react";
import { api, type HealthScore, type GraphStats, type ActivityEntry } from "@/lib/api";
import { BookOpen, GitBranch, Activity, AlertTriangle, CheckCircle2, Clock } from "lucide-react";

function ScoreGauge({ score }: { score: number }) {
  const color = score >= 80 ? "text-emerald-400" : score >= 60 ? "text-yellow-400" : "text-red-400";
  const grade = score >= 90 ? "A" : score >= 80 ? "B" : score >= 70 ? "C" : score >= 60 ? "D" : "F";
  return (
    <div className="flex flex-col items-center">
      <div className={`text-5xl font-bold ${color}`}>{score}</div>
      <div className="text-sm text-zinc-500 mt-1">Grade: {grade}</div>
      <div className="text-xs text-zinc-600 mt-0.5">Health Score</div>
    </div>
  );
}

function StatCard({ icon: Icon, label, value, sub }: { icon: React.ElementType; label: string; value: string; sub?: string }) {
  return (
    <div className="bg-white dark:bg-zinc-900 rounded-xl border border-zinc-200 dark:border-zinc-800 p-5">
      <div className="flex items-center gap-3 mb-3">
        <div className="p-2 rounded-lg bg-emerald-50 dark:bg-emerald-950">
          <Icon className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
        </div>
        <span className="text-sm text-zinc-500">{label}</span>
      </div>
      <div className="text-2xl font-semibold text-zinc-900 dark:text-zinc-50">{value}</div>
      {sub && <div className="text-xs text-zinc-400 mt-1">{sub}</div>}
    </div>
  );
}

export default function DashboardPage() {
  const [health, setHealth] = useState<HealthScore | null>(null);
  const [graph, setGraph] = useState<GraphStats | null>(null);
  const [activity, setActivity] = useState<ActivityEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      api.quality.score().catch(() => null),
      api.graph.stats().catch(() => null),
      api.index.activity(7).catch(() => null),
    ]).then(([h, g, a]) => {
      setHealth(h?.data ?? null);
      setGraph(g?.data ?? null);
      setActivity(a?.data ?? []);
      setLoading(false);
      if (!h && !g) setError("Could not connect to Memex API. Make sure it's running on port 8080.");
    });
  }, []);

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center h-full p-8">
        <AlertTriangle className="w-12 h-12 text-yellow-500 mb-4" />
        <h2 className="text-lg font-semibold mb-2">API Not Connected</h2>
        <p className="text-sm text-zinc-500 max-w-md text-center">{error}</p>
        <code className="mt-4 text-xs bg-zinc-100 dark:bg-zinc-900 px-4 py-2 rounded-lg font-mono">
          cd memex-api && python main.py
        </code>
      </div>
    );
  }

  return (
    <div className="p-8 max-w-6xl mx-auto space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-zinc-900 dark:text-zinc-50">Dashboard</h1>
        <p className="text-sm text-zinc-500 mt-1">Your personal knowledge wiki at a glance</p>
      </div>

      {loading ? (
        <div className="flex items-center justify-center h-48">
          <div className="w-6 h-6 border-2 border-emerald-500 border-t-transparent rounded-full animate-spin" />
        </div>
      ) : (
        <>
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <StatCard icon={BookOpen} label="Wiki Pages" value={String(health?.total_pages ?? graph?.pages_indexed ?? 0)} sub="Total pages indexed" />
            <StatCard icon={GitBranch} label="Entities" value={String(graph?.total_entities ?? 0)} sub={`${graph?.total_relationships ?? 0} relationships`} />
            <StatCard icon={Activity} label="This Week" value={String(activity.length)} sub="Recent changes" />
            <StatCard icon={Clock} label="Stale Pages" value="—" sub="Need review" />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {health && (
              <div className="bg-white dark:bg-zinc-900 rounded-xl border border-zinc-200 dark:border-zinc-800 p-6 flex flex-col items-center">
                <ScoreGauge score={health.score} />
                <div className="w-full mt-6 space-y-2">
                  {Object.entries(health.components).map(([key, val]) => (
                    <div key={key} className="flex items-center justify-between text-sm">
                      <span className="text-zinc-500 capitalize">{key.replace(/_/g, " ")}</span>
                      <div className="flex items-center gap-2">
                        <div className="w-24 h-1.5 bg-zinc-100 dark:bg-zinc-800 rounded-full overflow-hidden">
                          <div
                            className="h-full bg-emerald-500 rounded-full"
                            style={{ width: `${(val.score / val.max) * 100}%` }}
                          />
                        </div>
                        <span className="text-xs font-medium text-zinc-600 dark:text-zinc-400 w-8">{val.score}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {graph && (
              <div className="bg-white dark:bg-zinc-900 rounded-xl border border-zinc-200 dark:border-zinc-800 p-6">
                <h3 className="text-sm font-semibold text-zinc-700 dark:text-zinc-300 mb-4">Entity Types</h3>
                <div className="space-y-3">
                  {Object.entries(graph.entity_types).map(([type, count]) => (
                    <div key={type} className="flex items-center justify-between text-sm">
                      <span className="text-zinc-600 dark:text-zinc-400 capitalize">{type}</span>
                      <div className="flex items-center gap-2">
                        <div className="w-32 h-1.5 bg-zinc-100 dark:bg-zinc-800 rounded-full overflow-hidden">
                          <div
                            className="h-full bg-violet-500 rounded-full"
                            style={{ width: `${(count / graph.total_entities) * 100}%` }}
                          />
                        </div>
                        <span className="text-xs font-medium text-zinc-600 dark:text-zinc-400 w-6 text-right">{count}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="bg-white dark:bg-zinc-900 rounded-xl border border-zinc-200 dark:border-zinc-800 p-6">
              <h3 className="text-sm font-semibold text-zinc-700 dark:text-zinc-300 mb-4">Recent Activity</h3>
              <div className="space-y-2">
                {activity.slice(0, 6).map((entry, i) => (
                  <div key={i} className="flex items-start gap-2 text-xs">
                    <CheckCircle2 className="w-3 h-3 text-emerald-500 mt-0.5 shrink-0" />
                    <div>
                      <span className="text-zinc-500">[{entry.timestamp}]</span>{" "}
                      <span className="text-zinc-700 dark:text-zinc-300">{entry.description}</span>
                    </div>
                  </div>
                ))}
                {activity.length === 0 && (
                  <p className="text-xs text-zinc-400">No recent activity</p>
                )}
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  );
}