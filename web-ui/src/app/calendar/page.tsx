"use client";

import { useEffect, useState } from "react";
import { api, type CalendarItem } from "@/lib/api";
import { Calendar as CalendarIcon, Clock, AlertCircle } from "lucide-react";
import { format, addDays } from "date-fns";

export default function CalendarPage() {
  const [items, setItems] = useState<CalendarItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.tasks.schedule(14).then(r => {
      setItems(r.data?.items ?? []);
      setLoading(false);
    }).catch(() => setLoading(false));
  }, []);

  const today = new Date();
  const days = Array.from({ length: 14 }, (_, i) => addDays(today, i));

  const itemsByDate: Record<string, CalendarItem[]> = {};
  for (const item of items) {
    const d = item.date.split("T")[0];
    if (!itemsByDate[d]) itemsByDate[d] = [];
    itemsByDate[d].push(item);
  }

  return (
    <div className="p-8 max-w-4xl mx-auto">
      <div className="flex items-center gap-3 mb-6">
        <CalendarIcon className="w-5 h-5 text-emerald-600 dark:text-emerald-400" />
        <h1 className="text-2xl font-bold text-zinc-900 dark:text-zinc-50">Schedule</h1>
      </div>

      {loading ? (
        <div className="flex justify-center py-16">
          <div className="w-6 h-6 border-2 border-emerald-500 border-t-transparent rounded-full animate-spin" />
        </div>
      ) : (
        <div className="space-y-3">
          {days.map(day => {
            const dateStr = format(day, "yyyy-MM-dd");
            const dayItems = itemsByDate[dateStr] || [];
            const isToday = dateStr === format(today, "yyyy-MM-dd");
            return (
              <div
                key={dateStr}
                className={`flex gap-4 p-4 rounded-xl border ${
                  isToday
                    ? "border-emerald-300 dark:border-emerald-700 bg-emerald-50/50 dark:bg-emerald-950/30"
                    : "border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-900"
                }`}
              >
                <div className="w-20 shrink-0 text-center">
                  <div className={`text-xs font-medium ${isToday ? "text-emerald-600 dark:text-emerald-400" : "text-zinc-400"}`}>
                    {format(day, "EEE")}
                  </div>
                  <div className={`text-lg font-bold ${isToday ? "text-emerald-600 dark:text-emerald-400" : "text-zinc-700 dark:text-zinc-300"}`}>
                    {format(day, "d")}
                  </div>
                </div>
                <div className="flex-1 min-w-0">
                  {dayItems.length === 0 ? (
                    <p className="text-xs text-zinc-300 dark:text-zinc-700 py-1">No items</p>
                  ) : (
                    dayItems.map((item, i) => (
                      <div key={i} className="flex items-center gap-2 py-1">
                        {item.type === "deadline" ? (
                          <AlertCircle className="w-3.5 h-3.5 text-amber-500 shrink-0" />
                        ) : (
                          <Clock className="w-3.5 h-3.5 text-blue-500 shrink-0" />
                        )}
                        <span className="text-sm text-zinc-700 dark:text-zinc-300 truncate">{item.title}</span>
                        <span className="text-xs text-zinc-400 ml-auto shrink-0">{item.source}</span>
                      </div>
                    ))
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}