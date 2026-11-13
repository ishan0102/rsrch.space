# rsrch.space
Ishan's favorite links.

## Notes
We can't update the Python dependencies, we don't know how. More seriously, Notion deprecated the database query endpoint (https://developers.notion.com/reference/post-database-query) and I don't want to migrate, so we're going to stick with this.

Run `python main.py` from `scripts/` to sync recent Notion saves into Supabase.
The sync removes tracking parameters and ordinary section anchors before grouping
by URL. It preserves unrecognized parameters, signed URLs, and fragment-based
routes or saved settings. The newest Notion save supplies the title and date.
