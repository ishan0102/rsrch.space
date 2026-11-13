# type: ignore
import logging
import os
import sys
from datetime import datetime, timedelta, timezone
from urllib.parse import unquote_plus, urlsplit, urlunsplit
from dotenv import load_dotenv
from notion_client import Client
import httpx

load_dotenv()
logging.disable(sys.maxsize)


def normalize_url(url):
    """Remove known share metadata without changing which resource a URL opens."""
    url = url.strip()
    try:
        parts = urlsplit(url)
        host = parts.hostname
        port = parts.port
    except ValueError:
        return url
    if parts.scheme not in {"http", "https"} or not host or parts.username is not None:
        return url

    # Hash routers, saved application state and decryption keys need their fragment.
    fragment = parts.fragment
    keep_fragment = (
        fragment.startswith(("/", "!"))
        or host in {"mega.nz", "mega.co.nz", "matrix.to"}
        or ("=" in fragment and ":~:" not in fragment)
    )
    if not keep_fragment:
        fragment = ""

    # Keep the encoding, order, duplicates and bare keys of the fields we retain.
    fields = [
        (unquote_plus(field.partition("=")[0]).lower(), field)
        for field in parts.query.split("&") if field
    ]
    keys = {key for key, _ in fields}
    if keys & {"signature", "sig", "x-amz-signature", "x-goog-signature", "_nc_sid"}:
        return url if fragment else url.partition("#")[0]

    junk = {"fbclid", "gclid", "dclid", "msclkid", "mc_cid", "mc_eid", "_gl"}
    if host in {"x.com", "twitter.com", "mobile.twitter.com"} and "/status/" in parts.path:
        junk.update({"s", "t", "ref_src", "ref_url"})
    if host in {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}:
        junk.update({"si", "feature"})
    if host in {"docs.google.com", "drive.google.com", "colab.research.google.com"}:
        junk.add("usp")
    if host in {"lwn.net", "ericjmichaud.com", "jessylin.com", "maxhodak.com"}:
        junk.update({"ref", "referrer", "curius"})
    if host == "www.ft.com":
        junk.add("sharetype")
    if host.endswith(".blogspot.com") or host == "ai.googleblog.com":
        junk.add("m")
    if host == "busy.bar":
        junk.add("hn")

    # Substack share links also appear on publications' custom domains.
    substack_share = (
        host in {"substack.com", "www.thonking.ai", "www.transformernews.ai"}
        or host.endswith(".substack.com")
        or bool(keys & {"publication_id", "triedredirect", "showwelcomeonshare", "hide_intro_popup"})
    )
    if substack_share and ("/p/" in parts.path or "/inbox/post/" in parts.path):
        junk.update({"publication_id", "post_id", "isfreemail", "r", "triedredirect",
                     "showwelcomeonshare", "hide_intro_popup", "_src_ref", "sd"})

    query = "&".join(raw for key, raw in fields if key not in junk and not key.startswith("utm_"))
    authority = parts.netloc.lower() if "%" not in parts.netloc else parts.netloc
    if (parts.scheme, port) in {("http", 80), ("https", 443)}:
        authority = authority.rsplit(":", 1)[0]
    return urlunsplit((parts.scheme, authority, parts.path or "/", query, fragment))


def is_recent(timestamp, days=7):
    created = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    return created >= cutoff


def fetch_recent_links(notion, database_id):
    links = []
    seen_urls = set()
    cursor = None
    
    while True:
        response = notion.databases.query(
            database_id=database_id,
            start_cursor=cursor,
            sorts=[{"timestamp": "created_time", "direction": "descending"}]
        )
        
        if not response["results"]:
            break
        
        old_count = 0
        for item in response["results"]:
            if not is_recent(item["created_time"]):
                old_count += 1
                if old_count >= 10:
                    return links
                continue
            
            url = normalize_url(item["properties"]["URL"]["url"] or "")
            if not url or url in seen_urls:
                continue
            
            seen_urls.add(url)
            title_prop = item["properties"]["Title"]["title"]
            links.append({
                "url": url,
                "title": title_prop[0]["plain_text"] if title_prop else "",
                "notion_timestamp": item["created_time"]
            })
        
        cursor = response["next_cursor"] if response["has_more"] else None
        if not cursor:
            break
    
    return links


def upsert_links(links):
    url = os.environ["SUPABASE_URL"] + "/rest/v1/links"
    headers = {"apikey": os.environ["SUPABASE_KEY"], "Prefer": "resolution=merge-duplicates"}
    with httpx.Client(timeout=30) as client:
        for offset in range(0, len(links), 100):
            response = client.post(url, headers=headers, params={"on_conflict": "url"}, json=links[offset:offset + 100])
            response.raise_for_status()


if __name__ == "__main__":
    notion = Client(auth=os.getenv("NOTION_TOKEN"))
    
    print("Syncing links from Notion...")
    links = fetch_recent_links(notion, os.getenv("LINKS_DATABASE_ID"))
    
    if links:
        print(f"Upserting {len(links)} links to Supabase...")
        upsert_links(links)
        print("Done.")
    else:
        print("No recent links found.")
