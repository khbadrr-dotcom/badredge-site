"""Search check. Every page listed in sitemap.xml must give Google the basics.

    python3 _src/check/seo_check.py

For each page: one <title>, one meta description and one canonical link, all inside <head>;
the canonical equals the sitemap address; one <h1>; no noindex; at least one JSON-LD block and
every block parses. Titles must be unique across the site. Exit code 0 = clean, 1 = failures.
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITE = "https://badredge.com"
TITLE_MAX, DESC_MIN, DESC_MAX = 72, 70, 160
NOINDEX_PAGES = ["/tools/clock/app/"]          # thin app shells that must stay out of the index


def page_file(path):
    return os.path.join(ROOT, path.strip("/"), "index.html") if path.strip("/") else os.path.join(ROOT, "index.html")


def check_page(path, s):
    out = []
    m = re.search(r"<head[^>]*>(.*?)</head>", s, re.S | re.I)
    if not m:
        return ["no <head>"]
    hd = m.group(1)
    titles = re.findall(r"<title>(.*?)</title>", s, re.S)
    head_titles = re.findall(r"<title>(.*?)</title>", hd, re.S)
    if len(titles) != 1 or len(head_titles) != 1:
        out.append(f"needs exactly one <title> inside <head> (page {len(titles)}, head {len(head_titles)})")
    elif len(html.unescape(head_titles[0])) > TITLE_MAX:
        out.append(f"title is {len(html.unescape(head_titles[0]))} characters, over {TITLE_MAX}")
    descs = re.findall(r'<meta\s+name="?description"?\s+content="(.*?)"', s, re.S)
    head_descs = re.findall(r'<meta\s+name="?description"?\s+content="(.*?)"', hd, re.S)
    if len(descs) != 1 or len(head_descs) != 1:
        out.append(f"needs exactly one meta description inside <head> (page {len(descs)}, head {len(head_descs)})")
    else:
        n = len(html.unescape(head_descs[0]))
        if not DESC_MIN <= n <= DESC_MAX:
            out.append(f"description is {n} characters, outside {DESC_MIN} to {DESC_MAX}")
    canon = re.findall(r'<link\s+rel="?canonical"?\s+href="(.*?)"', s)
    head_canon = re.findall(r'<link\s+rel="?canonical"?\s+href="(.*?)"', hd)
    if len(canon) != 1 or len(head_canon) != 1:
        out.append(f"needs exactly one canonical inside <head> (page {len(canon)}, head {len(head_canon)})")
    elif head_canon[0] != SITE + path:
        out.append(f"canonical {head_canon[0]} is not {SITE + path}")
    h1 = len(re.findall(r"<h1[\s>]", s))
    if h1 != 1:
        out.append(f"{h1} <h1> headings, needs 1")
    if re.search(r'<meta\s+name="?robots"?\s+content="[^"]*noindex', s):
        out.append("noindex on a page that is in the sitemap")
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', hd, re.S)
    if not blocks:
        out.append("no JSON-LD block inside <head>")
    for b in blocks:
        try:
            data = json.loads(b)
        except ValueError as e:
            out.append(f"JSON-LD does not parse: {e}")
            continue
        for node in data.get("@graph", []):
            for step in node.get("itemListElement", []) if node.get("@type") == "BreadcrumbList" else []:
                item = step.get("item", "")
                if not item.startswith(SITE) or not os.path.exists(page_file(item[len(SITE):])):
                    out.append(f"breadcrumb step {item} is not a page of this site")
    return out


def main():
    sm = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    paths = [u[len(SITE):] for u in re.findall(r"<loc>(.*?)</loc>", sm)]
    fails, seen = [], {}
    for p in paths:
        f = page_file(p)
        if not os.path.exists(f):
            fails.append((p, "in the sitemap but the file does not exist"))
            continue
        s = open(f, encoding="utf-8").read()
        fails += [(p, x) for x in check_page(p, s)]
        t = re.search(r"<title>(.*?)</title>", s, re.S)
        if t:
            seen.setdefault(html.unescape(t.group(1)).strip(), []).append(p)
    for t, ps in seen.items():
        if len(ps) > 1:
            fails.append((ps[0], f'title "{t}" is shared with {", ".join(ps[1:])}'))
    # every page on disk is either in the sitemap (and checked above) or tells search engines to stay out
    for d, _, files in os.walk(ROOT):
        rel = os.path.relpath(d, ROOT).replace(os.sep, "/")
        if "index.html" not in files or rel.split("/")[0] in ("_src", ".git", "node_modules"):
            continue
        p = "/" if rel == "." else f"/{rel}/"
        if p not in paths and not re.search(r'<meta\s+name="?robots"?\s+content="[^"]*noindex', open(os.path.join(d, "index.html"), encoding="utf-8").read()):
            fails.append((p, "is not in the sitemap and has no noindex: add it to the sitemap or mark it noindex"))
    for p in NOINDEX_PAGES:
        f = page_file(p)
        if os.path.exists(f) and "noindex" not in open(f, encoding="utf-8").read():
            fails.append((p, "must carry noindex"))
        if p in paths:
            fails.append((p, "must not be in the sitemap"))
    for p, x in fails:
        print(f"FAIL {p}: {x}")
    print(f"{len(paths)} pages checked, {len(fails)} failures")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
