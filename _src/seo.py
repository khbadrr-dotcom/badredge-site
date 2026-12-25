"""What each page tells a search engine: search titles for the simulators and structured data for every page.

build.py calls jsonld() from head(); tool_bar.py writes TOOL_SEO and jsonld() into the three hand-built simulators.
Check the result with: python3 _src/check/seo_check.py
"""
import json

SITE = "https://badredge.com"
ORG = {"@type": "Organization", "name": "Badr Edge", "url": SITE + "/", "logo": SITE + "/assets/favicon.svg"}
PROFILES = ["https://www.youtube.com/@badredge", "https://www.instagram.com/badr_edge/", "https://www.tiktok.com/@badr_edge",
            "https://x.com/Badredge", "https://www.threads.com/@badr_edge", "https://www.tradingview.com/u/kh_badrr/"]

# The simulators are hand-built pages: title and description as a trader would type the search. The visible H1 keeps the product name.
TOOL_SEO = {
    "pass": ("Prop firm evaluation pass calculator",
             "Free prop firm evaluation calculator for futures traders. Enter win rate, average win and loss and the account rules to see pass odds by size. Education only."),
    "payout": ("Prop firm payout calculator",
               "Free prop firm payout calculator for funded futures accounts. Models winning-day rules, buffers, splits and caps to estimate days to a payout. Education only."),
    "sizing": ("Futures contract size calculator",
               "Free futures position size calculator for prop accounts. Shows how many micro or mini contracts a trailing max loss allows on gold and Nasdaq. Education only."),
}

EXTRA = {}   # path -> list of schema.org nodes that replace the default WebPage node (filled by studies.py)
SECTIONS = {"tools": "Tools", "guides": "Guides", "research": "Research", "about": "About", "pine": "Pine Scripts"}   # only sections that have an index page


def crumbs(path, title):
    """Home > section > page, as a BreadcrumbList. The section step is left out on the section's own index page."""
    parts = [p for p in path.strip("/").split("/") if p]
    steps = [("Home", SITE + "/")]
    if len(parts) > 1 and parts[0] in SECTIONS:
        steps.append((SECTIONS[parts[0]], f"{SITE}/{parts[0]}/"))
    steps.append((title, SITE + path))
    return {"@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(steps)]}


def jsonld(path, title, desc, image):
    """One <script type="application/ld+json"> tag for the page at `path`. `title` is the page title without the site suffix."""
    url = SITE + path
    if path == "/":
        graph = [{"@type": "WebSite", "name": "Badr Edge", "url": url, "description": desc}, dict(ORG, sameAs=PROFILES)]
    else:
        parts = path.strip("/").split("/")
        if parts[0] == "guides" and len(parts) > 1:
            main = {"@type": "Article", "headline": title, "description": desc, "image": image, "mainEntityOfPage": url,
                    "author": ORG, "publisher": ORG}
        elif parts[0] == "tools" and len(parts) > 1 and parts[1] != "indicators":
            main = {"@type": "WebApplication", "name": title, "description": desc, "url": url, "image": image,
                    "applicationCategory": "FinanceApplication", "operatingSystem": "Any", "isAccessibleForFree": True,
                    "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "publisher": ORG}
        else:
            main = {"@type": "WebPage", "name": title, "description": desc, "url": url, "isPartOf": {"@type": "WebSite", "name": "Badr Edge", "url": SITE + "/"}}
        graph = EXTRA.get(path, [main]) + [crumbs(path, title)]
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    return '<script type="application/ld+json">' + data.replace("</", "<\\/") + "</script>"
