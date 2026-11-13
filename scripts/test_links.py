import unittest
from datetime import datetime, timezone
from unittest.mock import Mock

from main import fetch_recent_links, normalize_url


class LinkTests(unittest.TestCase):
    def test_normalization(self):
        cases = [
            ("HTTPS://Example.com:443/a%2Fb/?UtM_Source=x#section", "https://example.com/a%2Fb/"),
            ("https://example.com?fbclid=x", "https://example.com/"),
            ("https://blog.example/p/article?publication_id=3&r=2&utm_source=mail",
             "https://blog.example/p/article"),
            ("https://news.ycombinator.com/item?id=123&utm_source=x#comment",
             "https://news.ycombinator.com/item?id=123"),
            ("https://www.youtube.com/watch?v=A&list=B&si=C", "https://www.youtube.com/watch?v=A&list=B"),
            ("https://docs.google.com/file/d/1?usp=sharing&resourcekey=abc",
             "https://docs.google.com/file/d/1?resourcekey=abc"),
            ("https://scottaaronson.blog/?p=123", "https://scottaaronson.blog/?p=123"),
            ("https://wiki.c2.com/?SecondSystemEffect", "https://wiki.c2.com/?SecondSystemEffect"),
            ("https://arxiv.org/search/?query=a%2Bb&tag=0&tag=&utm_medium=web#results",
             "https://arxiv.org/search/?query=a%2Bb&tag=0&tag="),
            ("https://example.com/#:~:text=hello", "https://example.com/"),
            ("https://example.com/?utm_source=mail#/doc/12", "https://example.com/#/doc/12"),
            ("https://playground.tensorflow.org/#activation=tanh", "https://playground.tensorflow.org/#activation=tanh"),
            ("https://example.com/file?utm_medium=a&X-Amz-Signature=123#top",
             "https://example.com/file?utm_medium=a&X-Amz-Signature=123"),
            ("https://example.com:8000/a", "https://example.com:8000/a"),
            ("mailto:a@example.org", "mailto:a@example.org"),
        ]
        for raw, expected in cases:
            with self.subTest(raw=raw):
                self.assertEqual(normalize_url(raw), expected)
                self.assertEqual(normalize_url(expected), expected)

    def test_sync_merges_aliases_across_pages_but_keeps_distinct_items(self):
        timestamp = datetime.now(timezone.utc).isoformat()

        def page(url, title):
            return {"created_time": timestamp, "properties": {
                "URL": {"url": url}, "Title": {"title": [{"plain_text": title}]},
            }}

        url = "https://news.ycombinator.com/item?id="
        notion = Mock()
        notion.databases.query.side_effect = [
            {"results": [page(url + "1&utm_source=x", "new")], "next_cursor": "2", "has_more": True},
            {"results": [page(url + "1#top", "old"), page(url + "2", "other"), page(None, "empty")],
             "has_more": False},
        ]
        links = fetch_recent_links(notion, "db")
        self.assertEqual([(row["url"], row["title"]) for row in links], [(url + "1", "new"), (url + "2", "other")])
