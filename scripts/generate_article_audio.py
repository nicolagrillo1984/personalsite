#!/usr/bin/env python3
"""Generate neural-voice narration audio for blog articles.

Extracts the spoken text from a blog/<slug>/index.html article page (the
article's own <h1> title, plus every h2/h3/h4/p/blockquote/li inside its
.article-prose block, in document order) and synthesizes it with edge-tts
(the free Microsoft neural voices behind Edge's "Read aloud" / Azure TTS;
no API key needed), saving the result to assets/audio/<slug>.mp3.

This keeps the "listen to this article" feature self-installing: an
article page needs nothing added to it for this to work beyond running
this script once per new/edited article and committing the resulting
mp3 — main.js derives the audio file's URL from the page's own slug, it
does not read a per-article data attribute.

Usage:
    python scripts/generate_article_audio.py <slug> [<slug> ...]
    python scripts/generate_article_audio.py --all
"""
import argparse
import asyncio
import os

from html.parser import HTMLParser

import edge_tts

VOICE = "it-IT-GiuseppeMultilingualNeural"

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOG_DIR = os.path.join(REPO_ROOT, "blog")
AUDIO_DIR = os.path.join(REPO_ROOT, "assets", "audio")

SPOKEN_TAGS = {"h2", "h3", "h4", "p", "blockquote", "li"}


class ArticleTextExtractor(HTMLParser):
    """Collects the spoken text of one article page: the first <h1> it
    finds (the article title, in .article-header), then the text of every
    h2/h3/h4/p/blockquote/li that is a descendant of .article-prose, in
    document order. Comments (the EDIT:TITLE/EDIT:BODY markers) are never
    passed to handle_data by HTMLParser, so they never pollute the text."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.h1_done = False
        self.in_h1 = False
        self.prose_depth = None     # tag-nesting depth at which .article-prose opened
        self.capture_depth = None   # tag-nesting depth at which the current spoken tag opened
        self.figure_depth = None    # inside a <figure> (diagrams): visual only, never narrated
        self.buffer = []
        self.chunks = []

    @staticmethod
    def _has_class(attrs, cls):
        for name, value in attrs:
            if name == "class" and value and cls in value.split():
                return True
        return False

    def _flush(self):
        text = " ".join("".join(self.buffer).split())
        if text:
            self.chunks.append(text)
        self.buffer = []

    def handle_starttag(self, tag, attrs):
        self.depth += 1
        if tag == "h1" and not self.h1_done:
            self.in_h1 = True
            self.buffer = []
        if tag == "div" and self.prose_depth is None and self._has_class(attrs, "article-prose"):
            self.prose_depth = self.depth
        if tag == "figure" and self.prose_depth is not None and self.figure_depth is None:
            self.figure_depth = self.depth
        if self.prose_depth is not None and self.figure_depth is None and self.capture_depth is None and tag in SPOKEN_TAGS:
            self.capture_depth = self.depth
            self.buffer = []

    def handle_startendtag(self, tag, attrs):
        # Self-closed tags (e.g. <br/>) must not shift the depth count used
        # to match capture/prose start and end tags.
        pass

    def handle_endtag(self, tag):
        if self.in_h1 and tag == "h1":
            self._flush()
            self.in_h1 = False
            self.h1_done = True
        if self.capture_depth is not None and self.depth == self.capture_depth:
            self._flush()
            self.capture_depth = None
        if self.figure_depth is not None and self.depth == self.figure_depth:
            self.figure_depth = None
        if self.prose_depth is not None and self.depth == self.prose_depth:
            self.prose_depth = None
        self.depth -= 1

    def handle_data(self, data):
        if self.in_h1 or self.capture_depth is not None:
            self.buffer.append(data)


def extract_text(article_path):
    with open(article_path, "r", encoding="utf-8") as f:
        html = f.read()
    parser = ArticleTextExtractor()
    parser.feed(html)
    parser.close()
    return "\n".join(parser.chunks)


async def synthesize(text, out_path):
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(out_path)


def process_slug(slug):
    article_path = os.path.join(BLOG_DIR, slug, "index.html")
    if not os.path.isfile(article_path):
        print(f"SKIP {slug}: no article found at {article_path}")
        return False
    text = extract_text(article_path)
    if not text.strip():
        print(f"SKIP {slug}: no spoken text extracted (check .article-prose markup)")
        return False
    os.makedirs(AUDIO_DIR, exist_ok=True)
    out_path = os.path.join(AUDIO_DIR, slug + ".mp3")
    asyncio.run(synthesize(text, out_path))
    size_kb = os.path.getsize(out_path) / 1024
    print(f"{slug}: {len(text)} chars of text -> {out_path} ({size_kb:.0f} KB)")
    return True


def discover_all_slugs():
    if not os.path.isdir(BLOG_DIR):
        return []
    return sorted(
        name for name in os.listdir(BLOG_DIR)
        if os.path.isfile(os.path.join(BLOG_DIR, name, "index.html"))
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slugs", nargs="*", help="Article slug(s) under blog/ (directory name)")
    ap.add_argument("--all", action="store_true", help="Process every blog/<slug>/index.html")
    args = ap.parse_args()

    slugs = discover_all_slugs() if args.all else args.slugs
    if not slugs:
        ap.error("pass one or more slugs, or --all")

    ok = 0
    for slug in slugs:
        if process_slug(slug):
            ok += 1
    print(f"Done: {ok}/{len(slugs)} article(s) synthesized with voice {VOICE}.")


if __name__ == "__main__":
    main()
