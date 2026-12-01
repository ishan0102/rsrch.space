# rsrch.space
Ishan's favorite links.

## Notes
We can't update the Python dependencies, we don't know how. More seriously, Notion deprecated the database query endpoint (https://developers.notion.com/reference/post-database-query) and I don't want to migrate, so we're going to stick with this.

Run `python main.py` from `scripts/` to sync recent Notion saves into Supabase.
The sync removes tracking parameters and ordinary section anchors before grouping
by URL. It preserves unrecognized parameters, signed URLs, and fragment-based
routes or saved settings. The newest Notion save supplies the title and date.

## Engblogs

`/engblogs` is hosted with the reading list. It reads link metadata from
`public.engblogs_posts` in the same Supabase project, using the existing
`NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_KEY` (publishable) environment
variables. It does not read summaries, tags, article bodies or feed descriptions. The route is unlisted and marked noindex, with the same compact link rows as the main reading list. Ingestion stays
in the Engblogs scheduled worker.

Both routes render the same `HomeClient`, `LinkList`, and `LinkRow`: instant
search across titles and URLs, domain/AI/arXiv filters, Random, and 50-row
infinite scrolling. Engblogs loads only its compact title/URL/date index, cached
in 1,000-row server batches for six hours. Searching, filtering, scrolling and
Random never query Supabase. The hourly collector continues independently; new
links appear when the six-hour page/index cache refreshes.

For local development, put those public environment variables in
`client/.env.local`, then run `bun install` and `bun run dev` from `client/`.
Verify changes with `bunx tsc --noEmit` and `bun run build`.
