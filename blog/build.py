#!/usr/bin/env python3
import os
import re
import sys
import pathlib
import datetime
from dataclasses import dataclass
from typing import List

try:
    import markdown  # type: ignore
except ImportError:
    print("This script requires the 'markdown' package. Install with: pip install markdown")
    sys.exit(1)

ROOT = pathlib.Path(__file__).resolve().parents[1]
POSTS_DIR = ROOT / "blog" / "posts"
OUTPUT_DIR = ROOT / "blog"
ROOT_INDEX = ROOT / "index.html"

POST_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{title}} | Notes on Systems</title>
    <link rel="stylesheet" href="/style.css">
</head>
<body>
    <div class="page">
        <header>
            <div class="site-title">Hugh Fitzpatrick</div>
            <div class="site-subtitle">Notes on systems, infrastructure, and software.</div>
            <nav>
                <a href="/">home</a>
                <a href="/blog/">all posts</a>
                <a href="mailto:hugh.fitzpatrick2@ucdconnect.ie">email</a>
                <a href="https://github.com/hughfitz24">github</a>
            </nav>
        </header>

        <main>
            <article class="post">
                <h1>{{title}}</h1>
                <div class="post-meta-block">
                    <span>{{date}}</span>
                    <span>{{read_time}} min read</span>
                    {{tags_line}}
                </div>
                <div class="post-content">
{{content}}
                </div>
            </article>
        </main>

        <footer>
            <div>Built as a very small site. No JS, no tracking.</div>
            <div>© 2025 Hugh Fitzpatrick</div>
        </footer>
    </div>
</body>
</html>
"""

INDEX_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Blog | Notes on Systems</title>
    <link rel="stylesheet" href="/style.css">
</head>
<body>
    <div class="page">
        <header>
            <div class="site-title">Hugh Fitzpatrick</div>
            <div class="site-subtitle">Notes on systems, infrastructure, and software.</div>
            <nav>
                <a href="/">home</a>
                <a href="/blog/">all posts</a>
                <a href="mailto:hugh.fitzpatrick2@ucdconnect.ie">email</a>
                <a href="https://github.com/hughfitz24">github</a>
            </nav>
        </header>

        <main>
            <p class="intro">
                All posts. The front page shows a smaller selection; this is the full list.
            </p>

            <ul class="post-list">
{{items}}
            </ul>
        </main>
    </div>
</body>
</html>
"""

HOME_TEMPLATE = """<!DOCTYPE html>
<html lang=\"en\">
<head>
    <meta charset=\"UTF-8\">
    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">
    <title>Hugh Fitzpatrick | Notes on Systems</title>
    <link rel=\"stylesheet\" href=\"/style.css\">
</head>
<body>
    <div class=\"page\">
        <header>
            <div class=\"site-title\">Hugh Fitzpatrick</div>
            <div class=\"site-subtitle\">Notes on systems, infrastructure, and software.</div>
            <nav>
                <a href=\"/\">home</a>
                <a href=\"/blog/\">all posts</a>
                <a href=\"mailto:hugh.fitzpatrick2@ucdconnect.ie\">email</a>
                <a href=\"https://github.com/hughfitz24\">github</a>
            </nav>
        </header>

        <main>
            <p class=\"intro\">
                I write about infrastructure, platforms, and the odd low-level rabbit hole.
                This page lists a few recent posts; older ones live under <a href=\"/blog/\">/blog</a>.
            </p>

            <ul class=\"post-list\">
{{items}}
            </ul>
        </main>
    </div>
</body>
</html>
"""

@dataclass
class Post:
    title: str
    slug: str
    date: str
    read_time: int
    tags: List[str]


def parse_frontmatter(text: str):
    match = re.match(r"^---\n([\s\S]*?)\n---\n([\s\S]*)$", text)
    if not match:
        raise ValueError("No frontmatter found")

    fm_raw, body = match.group(1), match.group(2)
    data = {}
    for line in fm_raw.splitlines():
        if not line.strip() or ":" not in line:
            continue
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip().strip('"')
    return data, body


def reading_time(text: str) -> int:
    words = len(text.split())
    return max(1, (words + 199) // 200)


def render_post(md_path: pathlib.Path) -> Post:
    raw = md_path.read_text(encoding="utf-8")
    fm, body_md = parse_frontmatter(raw)

    html_body = markdown.markdown(
        body_md,
        extensions=[
            "extra",        # tables, definition lists, etc.
            "fenced_code",  # ``` code blocks
        ],
    )

    title = fm.get("title", md_path.stem)
    slug = fm.get("slug", md_path.stem)
    date = fm.get("date", datetime.date.today().isoformat())
    tags = [t.strip() for t in fm.get("tags", "").split(",") if t.strip()]
    rt = int(fm.get("readTime", reading_time(body_md)))

    tags_line = ""
    if tags:
        tags_line = "<span>" + ", ".join(tags) + "</span>"

    content_block = "\n".join("                    " + line for line in html_body.splitlines())

    html = (
        POST_TEMPLATE
        .replace("{{title}}", title)
        .replace("{{date}}", date)
        .replace("{{read_time}}", str(rt))
        .replace("{{tags_line}}", tags_line)
        .replace("{{content}}", content_block)
    )

    out_path = OUTPUT_DIR / f"{slug}.html"
    out_path.write_text(html, encoding="utf-8")
    print(f"generated {out_path.relative_to(ROOT)}")

    return Post(title=title, slug=slug, date=date, read_time=rt, tags=tags)


def render_index(posts: List[Post]):
    posts_sorted = sorted(posts, key=lambda p: p.date, reverse=True)
    items = []
    for p in posts_sorted:
        tags_str = ", ".join(p.tags) if p.tags else ""
        item = f"""                <li class=\"post-item\">
                    <div class=\"post-title\"><a href=\"/{'blog/' + p.slug + '.html'}\">{p.title}</a></div>
                    <div class=\"post-meta\">{p.date} · {p.read_time} min read{(' · ' + tags_str) if tags_str else ''}</div>
                </li>"""
        items.append(item)
    html = INDEX_TEMPLATE.replace("{{items}}", "\n".join(items))
    (OUTPUT_DIR / "index.html").write_text(html, encoding="utf-8")
    print("generated blog/index.html")


def render_home(posts: List[Post], limit: int = 5):
    posts_sorted = sorted(posts, key=lambda p: p.date, reverse=True)[:limit]
    items = []
    for p in posts_sorted:
        tags_str = ", ".join(p.tags) if p.tags else ""
        item = f"""                <li class=\"post-item\">
                    <div class=\"post-title\"><a href=\"/{'blog/' + p.slug + '.html'}\">{p.title}</a></div>
                    <div class=\"post-meta\">{p.date} · {p.read_time} min read{(' · ' + tags_str) if tags_str else ''}</div>
                </li>"""
        items.append(item)
    html = HOME_TEMPLATE.replace("{{items}}", "\n".join(items))
    ROOT_INDEX.write_text(html, encoding="utf-8")
    print("updated index.html with recent posts")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # delete existing generated html posts (but leave index.html)
    for f in OUTPUT_DIR.glob("*.html"):
        if f.name != "index.html":
            f.unlink()

    posts: List[Post] = []
    for md_file in sorted(POSTS_DIR.glob("*.md")):
        posts.append(render_post(md_file))

    if posts:
        render_index(posts)
        render_home(posts)
    else:
        print("no posts found; index.html not updated")


if __name__ == "__main__":
    main()
