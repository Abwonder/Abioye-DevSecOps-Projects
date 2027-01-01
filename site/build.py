#!/usr/bin/env python3
"""Builds the website from the lesson notes and writeups.

    pip install -r site/requirements.txt
    git clone https://github.com/Abwonder/security-writeups .writeups
    python3 site/build.py

The result goes in _site/. Lessons are read from PenetrationTesting/, so editing
a lesson updates both GitHub and the website.
"""
import html
import os
import posixpath
import re
import shutil
import sys
from datetime import date
from pathlib import Path
from urllib.parse import unquote

from markdown_it import MarkdownIt
from markdown_it.token import Token
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

ROOT = Path(__file__).resolve().parent.parent
SITE, OUT = ROOT / "site", ROOT / "_site"
WRITEUPS = Path(os.environ.get("WRITEUPS", ROOT / ".writeups"))
REPO = "https://github.com/Abwonder/Abioye-DevSecOps-Projects"
URL = "https://abwonder.github.io/Abioye-DevSecOps-Projects/"
LINUX = "PenetrationTesting/LinuxBasicForHacker/"
CH3 = LINUX + "Chapter_03-AnalyseNetwork_Ifconfig_ip/"
CH4 = LINUX + "Chapter_04-Handling-Packages-in-Linux/"

# source file, page address, title in the lesson list, video
LESSONS = [
    (CH4 + "testing/Installing_Kali_Linux_VmWare.md", "linux/install-kali/", "Install Kali Linux", None),
    (CH3 + "Lesson_doc.md", "linux/ip-basics/", "ifconfig vs. ip", "9zNzlEYj0-8"),
    (CH3 + "README.md", "linux/ip-advanced/", "Advanced ip commands", None),
    (CH3 + "Ipdoc-YouTube.md", "linux/ip-mac-simulator/", "IP and MAC allowlists", "rR4VIGYjEmE"),
    (CH3 + "dns_tutorial.md", "linux/dns-tutorial/", "How DNS works", "ekiTRT8xwNs"),
    (CH3 + "dns_labSetUp.md", "linux/dns-lab/", "DNS lab", None),
    (CH3 + "dns_TeachingMaterial.md", "linux/dns-deep-dive/", "DNS deep dive", None),
    (CH4 + "01-Tutorial_Handling_Software_Packages-Kali-Linux.md", "linux/apt-guide/", "Managing software with apt", "F43gAqNcwZs"),
    (CH4 + "02-Lab_Practical_Demonstration.md", "linux/apt-lab/", "Lab: inspect packages", None),
]
ARTICLES = [
    ("six-vulnerabilities-react-node-supabase.md", "writing/six-vulnerabilities/",
     "How six small configuration mistakes in a production app joined up into full database access."),
    ("padding-oracle-aes-cbc.md", "writing/padding-oracle/",
     "How an error message let me read encrypted data without the key, in a challenge app."),
]
WRITEUP_TITLES = ["Six vulnerabilities in one React, Node and Supabase app", "Reading encrypted pastes without the key"]
# Articles published elsewhere, newest first: date, title, address, one line about it
PUBLISHED = [
    ("2026-11-08", "Kubernetes pods stuck in Pending? How to troubleshoot them", "https://reclear.io/blog/kubernetes-pods-stuck-pending",
     "Read the scheduler event that names the cause, and fix the cases that never clear on their own."),
    ("2026-05-10", "Automating multi-region DNS failover with AWS Lambda and Route 53", "https://reclear.io/blog/how-to-automate-multi-region-failover-aws-lambda-route53",
     "Use health checks and Lambda functions so that failover does not wait for a person."),
    ("2026-04-20", "DIY Kubernetes vs. managed platform engineering", "https://reclear.io/blog/the-shift-from-diy-kubernetes-to-managed-platform-engineering",
     "Why running your own clusters creates outages and extra work, and what a managed platform changes."),
    ("2026-04-19", "Implementing zero-trust architecture in SaaS", "https://reclear.io/blog/implementing-zero-trust-architecture-in-saas",
     "Moving past the VPN, based on NIST SP 800-207."),
    ("2026-04-05", "Multi-cloud connectivity: AWS, Azure and GCP", "https://reclear.io/blog/2026-architects-guide-multi-cloud-connectivity",
     "How the three clouds connect, what the traffic costs and how to secure it."),
]
PAGE_FOR = {src: url for src, url, _, _ in LESSONS}
PAGE_FOR |= {LINUX + "README.md": "linux/", CH4 + "README.md": "linux/#chapter-4"}

warnings = []


def slug(text):
    return re.sub(r"[^\w\- ]", "", text.lower()).strip().replace(" ", "-")


def code(text, lang, _attrs=""):
    if lang == "mermaid":
        return f'<pre class="mermaid">{html.escape(text)}</pre>'
    try:
        lexer = get_lexer_by_name(lang or "text", stripnl=False)
    except ClassNotFound:
        lexer = get_lexer_by_name("text")
    body = highlight(text.rstrip() + "\n", lexer, HtmlFormatter(nowrap=True))
    return f'<pre tabindex="0"><code>{body}</code></pre>'


def render(text, source, here, repo_path=True):
    """Markdown to HTML. Returns (title, body, headings)."""
    md = MarkdownIt("commonmark", {"html": True, "highlight": code}).enable("table")
    tokens = md.parse(text)
    title, toc, used = None, [], {}
    for i, tok in enumerate(tokens):
        if tok.type == "heading_open":
            inner = tokens[i + 1]
            plain = "".join(c.content for c in inner.children if c.type in ("text", "code_inline"))
            if title is None:
                title = plain
                inner.children, inner.content = [], ""
                tok.hidden = tokens[i + 2].hidden = True
                continue
            if tok.tag == "h1":
                tok.tag = tokens[i + 2].tag = "h2"
            key = slug(plain)
            used[key] = used.get(key, -1) + 1
            key += f"-{used[key]}" if used[key] else ""
            tok.attrSet("id", key)
            if tok.tag == "h2":
                toc.append((key, plain))
        for child in tok.children or []:
            if child.type == "link_open":
                child.attrSet("href", link(child.attrGet("href"), source, here, repo_path))
            elif child.type == "image":
                src = child.attrGet("src")
                if "://" not in src:
                    child.attrSet("src", picture(src, source, here))
                if not child.content:
                    child.children = [Token("text", "", 0, content="Screenshot of this step")]
                child.attrSet("loading", "lazy")
    body = md.renderer.render(tokens, md.options, {})
    body = re.sub(r"<table>", '<div class="table" tabindex="0"><table>', body).replace("</table>", "</table></div>")
    return title, body, toc


def up(here):
    return "../" * here.count("/")


def link(href, source, here, repo_path):
    if re.match(r"[a-z]+:|#", href) or not repo_path:
        return href
    path, _, anchor = href.partition("#")
    target = posixpath.normpath(posixpath.join(posixpath.dirname(source), unquote(path)))
    if target in PAGE_FOR:
        url = PAGE_FOR[target]
        return up(here) + url + (f"#{anchor}" if anchor else "")
    if not (ROOT / target).exists():
        warnings.append(f"{source}: broken link {href}")
    return f"{REPO}/blob/main/{target}"


def picture(src, source, here):
    path = ROOT / posixpath.normpath(posixpath.join(posixpath.dirname(source), unquote(src)))
    if not path.exists():
        warnings.append(f"{source}: missing picture {src}")
        return src
    name = path.name.replace(" ", "-")
    (OUT / "assets/lessons").mkdir(parents=True, exist_ok=True)
    shutil.copy(path, OUT / "assets/lessons" / name)
    return f"{up(here)}assets/lessons/{name}"


def page(here, title, description, main, kind="", extra=""):
    root = up(here)
    if here == "404.html":
        root = "/Abioye-DevSecOps-Projects/"
    layout = (SITE / "layout.html").read_text()
    for key, value in {
        "title": html.escape(title), "description": html.escape(description, quote=True),
        "url": URL + here, "root": root, "main": main.replace("{{root}}", root), "kind": kind, "extra": extra,
    }.items():
        layout = layout.replace("{{%s}}" % key, value)
    path = OUT / here if here.endswith(".html") else OUT / here / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(layout)


def contents(toc):
    if len(toc) < 3:
        return ""
    items = "".join(f'<li><a href="#{k}">{html.escape(t)}</a></li>' for k, t in toc)
    return f'<nav class="toc" aria-label="On this page"><h2>On this page</h2><ul>{items}</ul></nav>'


def lessons():
    for n, (src, here, label, video) in enumerate(LESSONS):
        text = (ROOT / src).read_text().replace("\r\n", "\n")
        if src == CH3 + "README.md":  # the top of this file is GitHub navigation
            text = text[text.index("# Advanced networking"):]
        # GitHub navigation lines: the website has its own
        text = re.sub(r"^\[(Watch the video|Back to)[^\n]*\n", "", text, flags=re.M)
        text = re.sub(r"^\*\*Next:\*\*[^\n]*\n?", "", text, flags=re.M)
        title, body, toc = render(text, src, here)
        root = up(here)
        side = "".join(
            f'<li><a href="{root}{u}"{" aria-current=page" if u == here else ""}>{html.escape(t)}</a></li>'
            for _, u, t, _ in LESSONS)
        player = ""
        if video:
            player = (f'<div class="video" data-video="{video}"><a class="button" '
                      f'href="https://www.youtube.com/watch?v={video}">Watch the video lesson</a>'
                      f'<p>Loads from YouTube when you choose to watch.</p></div>')
        pager = ""
        if n:
            pager += f'<a href="{root}{LESSONS[n-1][1]}"><span>Previous</span>{html.escape(LESSONS[n-1][2])}</a>'
        if n + 1 < len(LESSONS):
            pager += f'<a class="next" href="{root}{LESSONS[n+1][1]}"><span>Next</span>{html.escape(LESSONS[n+1][2])}</a>'
        extra = ""
        if 'class="mermaid"' in body:
            extra = ('<script type="module">import m from "https://cdn.jsdelivr.net/npm/mermaid@11.4.1/dist/mermaid.esm.min.mjs";'
                     'm.initialize({startOnLoad:true,theme:"neutral",sequence:{useMaxWidth:false}});</script>')
        main = (f'<div class="doc"><nav class="lessons" aria-label="Lessons"><details open><summary>Linux lessons</summary>'
                f'<ul>{side}</ul></details></nav><article class="prose"><h1>{html.escape(title)}</h1>{player}{contents(toc)}{body}'
                f'<nav class="pager" aria-label="More lessons">{pager}</nav>'
                f'<p class="source"><a href="{REPO}/blob/main/{src}">View or correct this lesson on GitHub</a></p></article></div>')
        page(here, f"{title} | Abioye Oyatoye", f"{label}: a free hands-on Linux lesson by Abioye Oyatoye.", main, "lesson", extra)


def articles():
    for name, here, description in ARTICLES:
        src = WRITEUPS / "writeups" / name
        if not src.exists():
            sys.exit(f"Missing {src}. Clone security-writeups first (see the top of this file).")
        title, body, toc = render(src.read_text(), name, here, repo_path=False)
        main = (f'<article class="prose article"><h1>{html.escape(title)}</h1>{contents(toc)}{body}'
                f'<p class="source"><a href="https://github.com/Abwonder/security-writeups/blob/main/writeups/{name}">View this writeup on GitHub</a></p></article>')
        page(here, f"{title} | Abioye Oyatoye", description, main)


def published(items):
    rows = "".join(
        f'<li><time datetime="{d}">{date.fromisoformat(d).strftime("%-d %B %Y")}</time>'
        f'<h3><a href="{u}">{html.escape(t)}</a></h3><p>{html.escape(about)}</p></li>' for d, t, u, about in items)
    return f'<ul class="articles">{rows}</ul>'


def writing_page():
    rows = "".join(f'<li><h3><a href="{{{{root}}}}{u}">{html.escape(t)}</a></h3><p>{html.escape(about)}</p></li>'
                   for (_, u, about), t in zip(ARTICLES, WRITEUP_TITLES))
    text = (SITE / "pages/writing.html").read_text()
    text = text.replace("{{writeups}}", f'<ul class="articles">{rows}</ul>').replace("{{articles_all}}", published(PUBLISHED))
    page("writing/", "Articles and writeups | Abioye Oyatoye",
         "Security writeups and cloud engineering articles by Abioye Oyatoye.", text)


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(SITE / "assets", OUT / "assets")
    page("", "Abioye Oyatoye | Security engineer",
         "Security engineer who tests web apps and APIs, proves what is wrong and shows developers the fix.",
         (SITE / "pages/home.html").read_text().replace("{{articles_latest}}", published(PUBLISHED[:3])), "home")
    writing_page()
    page("cv/", "CV | Abioye Oyatoye", "Experience, skills and training of Abioye Oyatoye, security engineer.",
         (SITE / "pages/cv.html").read_text(), "cvpage")
    page("linux/", "Linux for security beginners | Abioye Oyatoye",
         "Free Linux lessons with videos, notes, labs and challenges.", (SITE / "pages/linux.html").read_text())
    page("404.html", "Page not found | Abioye Oyatoye", "Page not found.", (SITE / "pages/404.html").read_text())
    lessons()
    articles()
    (OUT / ".nojekyll").touch()
    urls = ["", "writing/", "cv/", "linux/"] + [u for _, u, _, _ in LESSONS] + [u for _, u, _ in ARTICLES]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                     + "".join(f"<url><loc>{URL}{u}</loc></url>" for u in urls) + "</urlset>\n")
    if warnings:
        sys.exit("\n".join(warnings))
    print(f"Built {len(urls)} pages in {OUT}")


if __name__ == "__main__":
    main()
