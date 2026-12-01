import "server-only";
import { createClient } from "@supabase/supabase-js";
import type { Entry } from "./types";

const BATCH_SIZE = 1000;

// Cache bounded metadata batches, not queries or article bodies. Keeping each
// batch separate also stays below Next's per-entry data-cache size limit.
async function getBatch(batch: number) {
  const key = process.env.NEXT_PUBLIC_SUPABASE_KEY;
  if (!key?.startsWith("sb_publishable_")) {
    throw new Error("Configure a Supabase publishable key for Engblogs.");
  }
  const db = createClient(process.env.NEXT_PUBLIC_SUPABASE_URL!, key, {
    auth: { persistSession: false, autoRefreshToken: false },
    global: {
      fetch: (input, init) =>
        fetch(input, {
          ...init,
          next: { revalidate: 21600, tags: ["engblogs"] },
        }),
    },
  });
  const { data, error } = await db
    .from("engblogs_article_links")
    .select("title,link,published_at")
    .order("published_at", { ascending: false, nullsFirst: false })
    .order("id", { ascending: false })
    .range(batch * BATCH_SIZE, (batch + 1) * BATCH_SIZE - 1);
  if (error) {
    console.error("Engblogs index query failed", {
      batch,
      code: error.code,
      message: error.message,
    });
    throw new Error("Links are temporarily unavailable.");
  }
  return (data ?? []).map(
    (article): Entry => ({
      title: article.title,
      url: article.link,
      notion_timestamp: article.published_at
        ? `${article.published_at}T12:00:00Z`
        : null,
    }),
  );
}

export async function getEngblogEntries(): Promise<Entry[]> {
  const entries: Entry[] = [];
  for (let batch = 0; ; batch++) {
    const rows = await getBatch(batch);
    entries.push(...rows);
    if (rows.length < BATCH_SIZE) {
      return Array.from(
        new Map(
          entries
            .filter((entry) => /^https?:\/\//i.test(entry.url))
            .map((entry) => [entry.url, entry]),
        ).values(),
      );
    }
  }
}
