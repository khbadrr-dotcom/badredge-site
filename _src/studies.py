"""Reusable research-study page: /research/<id>/.

One study = one content file (study_backtests.py) + one variants.json in _src/data/<folder>/ + forward.json in the page's data folder.
Guide: _src/STUDIES.md. Styles: assets/study.css. Behaviour: assets/study.js.
"""
import html, json, os
import seo
import study_backtests
import study_wider

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SITE = "https://badredge.com"
STUDIES = [(study_backtests.STUDY, "profitable-backtests")]
TV = "https://www.tradingview.com/u/kh_badrr/"
YT = "https://www.youtube.com/@badredge"

# Address of the sign-up service. Empty = the service is not connected yet,
# so the page shows an email link and no form. "preview" shows the form and says that nothing is saved.
SIGNUP_ENDPOINT = os.environ.get("SIGNUP_ENDPOINT", "")
# Click events (downloads, sign-up) stay off until the privacy page says that they are counted. Set to True together with that text.
EVENTS = os.environ.get("STUDY_EVENTS", "") == "1"
INTERESTS = ["Futures research", "Quantitative strategies", "Gold futures", "Equity index futures", "TradingView indicators", "Forward-testing updates"]

e = lambda x: html.escape(str(x), quote=True)


def usd(v):
    return "NA" if v in (None, "NA") else f"{'&minus;' if v < 0 else ''}${abs(v):,.0f}"


def load(study, folder):
    d = json.load(open(os.path.join(ROOT, "_src/data", folder, "variants.json"), encoding="utf-8"))
    rows = [dict(zip(d["columns"], r)) for r in d["rows"]]
    fw = json.load(open(os.path.join(ROOT, study["path"].strip("/"), "data/forward.json"), encoding="utf-8"))
    return d, rows, fw


# ───────────── head tags ─────────────
def register():
    """Structured data for each study, used by seo.jsonld()."""
    for s, _ in STUDIES:
        url, f = SITE + s["path"], SITE + s["path"] + "files/"
        author = {"@type": "Person", "name": "Khaled Badr", "url": SITE + "/about/", "sameAs": [TV, YT], "affiliation": seo.ORG}
        base = {"author": author, "publisher": seo.ORG, "datePublished": s["date"], "dateModified": s["date"], "version": s["version"], "inLanguage": "en", "isAccessibleForFree": True}
        seo.EXTRA[s["path"]] = [
            {"@type": "ScholarlyArticle", "@id": url + "#paper", "headline": s["title"], "alternativeHeadline": s["subtitle"], "abstract": s["abstract"], "keywords": ", ".join(s["keywords"]),
             "url": url, "mainEntityOfPage": url, "creativeWorkStatus": "Working paper, not peer reviewed", "image": f"{SITE}/assets/og/{s['path'].strip('/').replace('/', '-')}.jpg",
             "encoding": {"@type": "MediaObject", "contentUrl": f + s["files"]["paper"], "encodingFormat": "application/pdf"}, **base},
            {"@type": "Dataset", "@id": url + "#data", "name": f"{s['title']} Dataset of 325 futures strategy variants", "description": "Results of 325 intraday futures strategy variants in three periods, after costs, with stress test results for the 54 shortlisted. Hypothetical results for one contract.",
             "url": url + "#downloads", "keywords": ", ".join(s["keywords"]), "creator": author, "publisher": seo.ORG, "datePublished": s["date"], "version": s["version"], "isAccessibleForFree": True,
             "license": url + "#terms", "temporalCoverage": "2021-10-22/2026-12-23", "isPartOf": {"@id": url + "#paper"},
             "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f + s["files"]["csv"]},
                              {"@type": "DataDownload", "encodingFormat": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "contentUrl": f + s["files"]["xlsx"]}]}]


def register_wider():
    s = study_wider.STUDY; url = SITE + s["path"]
    author = {"@type": "Person", "name": "Khaled Badr", "url": SITE + "/about/", "sameAs": [TV, YT], "affiliation": seo.ORG}
    seo.EXTRA[s["path"]] = [{"@type": "ScholarlyArticle", "@id": url + "#paper", "headline": s["title"], "alternativeHeadline": s["subtitle"], "abstract": s["abstract"], "keywords": ", ".join(s["keywords"]),
        "url": url, "mainEntityOfPage": url, "creativeWorkStatus": "Working paper, not peer reviewed", "image": f"{SITE}/assets/og/{s['path'].strip('/').replace('/', '-')}.jpg",
        "encoding": {"@type": "MediaObject", "contentUrl": url + "files/" + s["paper"], "encodingFormat": "application/pdf"},
        "author": author, "publisher": seo.ORG, "datePublished": s["date"], "dateModified": s["date"], "version": s["version"], "inLanguage": "en", "isAccessibleForFree": True}]


def wider_page(page):
    s = study_wider.STUDY; url = SITE + s["path"]
    m = [("citation_title", f"{s['title']} {s['subtitle']}"), ("citation_author", "Badr, Khaled"), ("citation_publication_date", "2026/12"),
         ("citation_technical_report_institution", "Badr Edge"), ("citation_pdf_url", f"{url}files/{s['paper']}"), ("citation_abstract_html_url", url), ("citation_language", "en")]
    m += [("citation_keywords", k) for k in s["keywords"]]
    head = "".join(f'<meta name="{a}" content="{e(b)}">\n' for a, b in m) + f'<link rel="alternate" type="application/pdf" href="{s["path"]}files/{s["paper"]}">\n<link rel="stylesheet" href="/assets/study.css">\n<script src="/assets/study.js" defer></script>\n'
    b = os.path.getsize(os.path.join(ROOT, s["path"].strip("/"), "files", s["paper"]))
    body = study_wider.page_body(s, sec, steps, f"{b / 1048576:.1f} MB", study_wider.cite(s, SITE, ct_html), TV, YT)
    return page(s["path"], s["seo_title"], s["desc"], "/research/", body, head)


def meta(s):
    url = SITE + s["path"]
    m = [("citation_title", f"{s['title']} {s['subtitle']}"), ("citation_author", "Badr, Khaled"), ("citation_publication_date", s["date"].replace("-", "/")),
         ("citation_technical_report_institution", "Badr Edge"), ("citation_pdf_url", f"{url}files/{s['files']['paper']}"), ("citation_abstract_html_url", url), ("citation_language", "en")]
    if s.get("doi"):
        m.append(("citation_doi", s["doi"]))
    m += [("citation_keywords", k) for k in s["keywords"]]
    return "".join(f'<meta name="{a}" content="{e(b)}">\n' for a, b in m) + f'<link rel="alternate" type="application/pdf" href="{s["path"]}files/{s["files"]["paper"]}">\n<link rel="stylesheet" href="/assets/study.css">\n<script src="/assets/study.js" defer></script>\n'


# ───────────── blocks ─────────────
def sec(i, eyebrow, h, lede, body, cls=""):
    return f'<section class="st-sec {cls}" id="{i}" aria-labelledby="{i}-h"><div class="wrap"><div class="st-h"><span class="eyebrow">{eyebrow}</span><h2 id="{i}-h">{h}</h2>{f"<p class=lede>{lede}</p>" if lede else ""}</div>{body}</div></section>'


def file_link(s, k, label, cls="btn", ev="file_download"):
    return f'<a class="{cls}" href="{s["path"]}files/{s["files"][k]}" data-ev="{ev}" data-file="{k}"{" download" if k in ("csv", "xlsx", "dict") else ""}>{label}</a>'


def signup(s, place, compact=False):
    head = f"""<div class="su-txt"><span class="eyebrow">Forward test</span><h2>Will the 23 still qualify after six months?</h2>
      <p>Follow our independent forward-testing programme. Receive the six-month and twelve-month research updates, including the strategies that fail.</p></div>"""
    dl = file_link(s, "paper", "Download the full study")
    if not SIGNUP_ENDPOINT:
        sub = "Follow%20the%20research&amp;body=Please%20send%20me%20the%20six-month%20and%20twelve-month%20updates%20of%20the%20study%20Do%20Profitable%20Backtests%20Survive."
        return f"""<div class="su" data-place="{place}">{head}<div class="su-act"><a class="btn primary" href="mailto:hello@badredge.com?subject={sub}" data-ev="signup_email">Follow the research</a>{dl}<small>Opens an email to hello@badredge.com. The study is free and needs no sign-up.</small></div></div>"""
    n = f"su-{place}"
    ints = "".join(f'<label class="ck chip-ck"><input type="checkbox" name="interests" value="{e(x)}"><span>{e(x)}</span></label>' for x in INTERESTS)
    return f"""<div class="su" data-place="{place}">{head}
    <form class="su-form" data-endpoint="{e(SIGNUP_ENDPOINT)}" data-study="{s['id']}" data-place="{place}" novalidate>
      <label class="su-l" for="{n}-em">Email address</label>
      <div class="su-row"><input id="{n}-em" name="email" type="email" autocomplete="email" inputmode="email" required maxlength="254" placeholder="you@example.com" aria-describedby="{n}-msg"><button class="btn primary" type="submit">Follow the research</button></div>
      <label class="ck"><input type="checkbox" name="research_consent" required><span>Email me the updates of this study: two reports, and a notice if a correction is made.</span></label>
      <label class="ck"><input type="checkbox" name="marketing_consent"><span>Optional: also tell me about new studies and new Badr Edge tools.</span></label>
      <details class="su-more"><summary>Choose topics (optional)</summary><div class="su-int">{ints}</div></details>
      <div class="su-hp" aria-hidden="true"><label>Leave this empty<input name="website" tabindex="-1" autocomplete="off"></label></div>
      <p class="su-msg" id="{n}-msg" role="status" aria-live="polite"></p>
      <details class="su-more"><summary>Privacy</summary><p>We store your email address, the choices above, the date and the page or campaign link you came from. They are used only to send what you ticked. You confirm by email first, and every message has an unsubscribe link that also deletes the address. We do not sell or share the list, and the address is never sent to the visitor statistics.</p></details>
    </form><div class="su-dl">{dl}<small>The study is free and needs no sign-up.</small></div></div>"""


def funnel(s):
    top = s["funnel"][0][0]
    rows = pan = ""
    for i, (n, a, b, t, tested, need, went, out, info) in enumerate(s["funnel"]):
        rows += f"""{'<li class="fn-split" role="presentation"><span>Evaluation results are used from here on</span></li>' if i == 2 else ''}<li role="presentation"><button role="tab" type="button" id="fn-t{i}" aria-controls="fn-p{i}" aria-selected="{'true' if i == 0 else 'false'}" tabindex="{0 if i == 0 else -1}"><b>{n}</b><span class="fn-t">{t}</span><span class="fn-bar" aria-hidden="true"><i class="fa" style="width:{a / top * 100:.2f}%"></i><i class="fb" style="width:{b / top * 100:.2f}%"></i></span></button></li>"""
        pan += f"""<div role="tabpanel" id="fn-p{i}" aria-labelledby="fn-t{i}" tabindex="0"{'' if i == 0 else ' hidden'}><h3>{n} {t[0].lower() + t[1:]}</h3><dl><dt>What was tested</dt><dd>{tested}</dd><dt>Needed to stay in</dt><dd>{need}</dd><dt>Went on</dt><dd>{went}</dd><dt>{'Next' if i == len(s['funnel']) - 1 else 'Left the study here'}</dt><dd>{out}</dd><dt>Information used</dt><dd>{info}</dd></dl></div>"""
    return f"""<div class="fn"><div><p class="lg"><span><i class="k ka"></i>Rule-based variants</span><span><i class="k kb"></i>Kernel bands, added outside the rule</span></p><ol class="fn-l" role="tablist" aria-orientation="vertical" aria-label="Selection stages">{rows}</ol></div><div class="fn-p">{pan}</div></div>"""


def steps(s):
    """The eight steps of the research, in order."""
    return '<ol class="hw">' + "".join(f'<li><h3>{t}</h3><p>{d}</p><dl><div><dt>Data</dt><dd>{x}</dd></div><div><dt>Result</dt><dd><b>{r}</b></dd></div></dl></li>' for t, d, x, r in s["steps"]) + "</ol>"


def finding(s):
    import math
    def wil(k, n):
        z, p = 1.96, k / n; c = (p + z * z / (2 * n)) / (1 + z * z / n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n); return 100 * (c - h), 100 * (c + h)
    R = ""
    for t, sub, k, n, tone in s["rates"]:
        lo, hi = wil(k, n)
        R += f"""<div class="rt {tone}"><div class="rt-l"><strong>{t}</strong><small>{sub}</small></div><div class="rt-c" role="img" aria-label="{k} of {n} were profitable afterwards, {100 * k / n:.0f} percent, 95 percent interval {lo:.0f} to {hi:.0f} percent"><i class="rg" style="left:{lo:.1f}%;width:{hi - lo:.1f}%"></i><i class="dt" style="left:{100 * k / n:.1f}%"></i></div><div class="rt-v"><b>{100 * k / n:.0f}%</b><small>{k} of {n}</small></div></div>"""
    return f"""<div class="pf"><div class="pf-c"><p class="pf-t">Share that made money in the following six to nine weeks</p>{R}<div class="rt-ax" aria-hidden="true"><span>0%</span><span>25%</span><span>50%</span><span>75%</span><span>100%</span></div><p class="st-n">Dots are the observed shares and lines are 95% intervals. n = 257 originals with no recorded earlier look at the evaluation weeks.</p></div>
    <div class="pf-w"><p>A strategy that made money for two years made money again half of the time. A strategy that lost money for two years did so 43% of the time.</p><p>That gap is too small for this sample to rule out luck. When every variant starts on the same day, it shrinks to about 5 points.</p><p><strong>For a day trader:</strong> a profitable backtest moved the odds a little. It did not settle the question.</p></div></div>
    <details class="tn"><summary>Technical note</summary><p>41 of 81 against 75 of 176. The difference is 8 points, with a 95% interval of &minus;7 to +24 points from a bootstrap that resamples whole strategies. Fisher's exact test gives p = 0.28. With the same start date, 22 October, it is 35 of 66 against 50 of 104, 5 points, p = 0.64.</p><p>34 more originals had been seen by the author during the evaluation weeks. 24 of them were profitable in both periods. Adding them lifts the gap to 14 points, which is what selection alone would produce, so they are left out of the main result. Section 4 of the paper has the full table.</p></details>"""


def pairs_data(rows):
    by = {r["variant_id"]: r for r in rows}
    return [(r, by[r["paired_variant_id"]]) for r in rows if r["version"] == "original" and r["paired_variant_id"] != "NA"]


def lab(rows):
    sh = [r for r in rows if r["shortlisted"] == "yes"]
    c = lambda k, v="pass": sum(r[k] == v for r in sh)
    T = [("cost", "Higher costs", c("cost_test"), 54, "Slippage doubled and fees up by half. A variant passes if two years still end in profit."),
         ("rand", "Random entry", c("random_entry_test"), 54, "2,000 simulations with the same number of trades, direction mix, holding times and costs, entered at random. A pass means beating 95% of them."),
         ("nb", "Nearby settings", c("neighbour_test"), 52, "The same rules with slightly different settings. A pass needs 60% of the neighbours in profit. Three variants have nothing to vary."),
         ("mc", "Monte Carlo", c("monte_carlo_test"), 54, "Two years rebuilt 5,000 times from blocks of the real trades. A pass needs 80% of runs in profit, and 60% that gain $3,000 before losing $2,000."),
         ("corr", "Correlation", c("correlation_test"), 54, "Daily results against every other shortlisted variant. A pass needs the highest correlation below 0.5. It says something about overlap and nothing about quality.")]
    tabs = "".join(f'<button role="tab" type="button" id="lb-t-{k}" data-lab="{k}" aria-controls="lb-p" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}"><span>{t}</span><b>{p}<small> of {n} passed</small></b></button>' for i, (k, t, p, n, d) in enumerate(T))
    return f"""<div class="lb" data-desc="{e(json.dumps({k: d for k, t, p, n, d in T}))}"><div class="lb-tabs" role="tablist" aria-label="Robustness tests">{tabs}</div><div class="lb-p" id="lb-p" role="tabpanel" aria-labelledby="lb-t-cost" tabindex="0"><p class="lb-d">{T[0][4]}</p><div class="lb-ctl"></div><div class="lb-rows"><p class="st-n">The rows load with JavaScript. The same values are in the dataset below.</p></div></div></div>"""


def earlier(s, rows):
    """Section on the three years before the development period."""
    two = [r for r in rows if r["profitable_dev"] == "yes"]; lost = [r for r in rows if r["profitable_dev"] == "no"]
    y = lambda q: sum(r["profitable_earlier_years"] == "yes" for r in q)
    bar = lambda t, k, n, tone: f"""<div class="rt {tone}"><div class="rt-l"><strong>{t}</strong><small>{n} variants</small></div><div class="rt-c" role="img" aria-label="{k} of {n} made money in the three years before"><i class="rg" style="left:0;width:{100 * k / n:.1f}%"></i></div><div class="rt-v"><b>{100 * k / n:.0f}%</b><small>{k} of {n}</small></div></div>"""
    ok = [r for r in two if r["earlier_years_check"] == "pass"]; seen = sum(r["earlier_years_seen"] == "yes" for r in ok)
    tb = "".join(f"""<tr><th scope="row"><b>{r['variant_id']}</b><span>{e(r['strategy'])}</span></th><td data-l="Market">{e(r['market'])}</td><td data-l="Bars">{r['bar_minutes']} min</td><td class="r" data-l="3 years before">{usd(r['earlier_net_usd'])}</td><td class="r" data-l="At higher costs">{usd(r['earlier_net_higher_costs_usd'])}</td><td class="r" data-l="Two years">{usd(r['dev_net_usd'])}</td><td class="r" data-l="Weeks after">{usd(r['eval_net_usd'])}</td><td class="r" data-l="Largest drawdown">{usd(r['five_year_max_drawdown_usd'])}</td><td data-l="Earlier years seen">{r['earlier_years_seen'].capitalize()}</td></tr>""" for r in ok)
    H = "".join(f'<th scope="col"{" class=r" if i in range(3, 8) else ""}>{x}</th>' for i, x in enumerate(("Variant", "Market", "Bars", "3 years before", "At higher costs", "Two years", "Weeks after", "Largest drawdown", "Earlier years seen")))
    return f"""<div class="pf"><div class="pf-c"><p class="pf-t">Share that made money from October 2021 to October 2024</p>{bar("Profitable over the two years", y(two), len(two), "a")}{bar("Lost over the two years", y(lost), len(lost), "b")}<div class="rt-ax" aria-hidden="true"><span>0%</span><span>25%</span><span>50%</span><span>75%</span><span>100%</span></div><p class="st-n">All 325 variants with the same rules, settings and costs. n = 325.</p></div>
    <div class="pf-w"><p>Together the {len(two)} winning backtests lost $211,070 over the three years before, and lost money in each of them.</p><p>Of the 13 variants that passed every stress test, 2 made money there. The stress tests reuse the same two years, so they cannot show whether a result depends on the period.</p><p><strong>For a day trader:</strong> run the same rules on older years before trusting them.</p></div></div>
    <div class="tr-g"><h3>The {len(ok)} that passed on the earlier years</h3><p>They made money over the two years and met four conditions set before the run: profit after costs, at least two of the three years in profit, profit at higher costs, and enough trades. For {seen} of them those years had been in view when the rules were developed or chosen, so {len(ok) - seen} passes are a clean test. 21 trade stock index futures and two trade platinum.</p><div class="st-tw" tabindex="0" role="region" aria-label="Variants that passed on the earlier years"><table class="st-t tr-t"><thead><tr>{H}</tr></thead><tbody>{tb}</tbody></table></div><p class="st-n">Net profit of one contract after costs, hypothetical. The largest drawdown is over all five years. BE-032 and BE-033 are two versions of one strategy. Section 8 of the paper has the details.</p></div>"""


def candidates(s, rows):
    """The author's signed conclusion, the stage table, the candidates and the update rule."""
    by = {r["variant_id"]: r for r in rows}
    tr = lambda ids: "".join(f"""<tr><th scope="row"><b>{i}</b><span>{e(by[i]['strategy'])}</span></th><td data-l="Market">{e(by[i]['market'])}</td><td data-l="Bars">{by[i]['bar_minutes']} min</td><td data-l="Status">{'Lead candidate' if i in LEAD else 'With reservations'}</td><td data-l="Main doubt">{e(s['doubt'][i])}</td></tr>""" for i in ids)
    LEAD = [i for i in s["doubt"] if by[i]["outcome"] == "passed every applicable test"]
    ids = LEAD + [i for i in s["doubt"] if i not in LEAD]
    stages = "".join(f'<tr class="sg-h"><th scope="rowgroup" colspan="2">{a}</th></tr>' if n is None else f'<tr><th scope="row">{a}</th><td class="r">{n}</td></tr>' for a, n in s["stages"])
    return f"""<div class="vd"><p>{s['conclusion'][0]}</p><p>{s['conclusion'][1]}</p></div>
    <div class="st-tw" tabindex="0" role="region" aria-label="What the 23 represent"><table class="st-t sg-t"><thead><tr><th scope="col">Research stage</th><th scope="col" class="r">Variants</th></tr></thead><tbody>{stages}</tbody></table></div><p class="st-n sg-n">The last five rows overlap and do not add up to 23.</p>
    <div class="st-tw" tabindex="0" role="region" aria-label="Variants that qualify for forward testing"><table class="st-t tr-t"><thead><tr><th scope="col">Variant</th><th scope="col">Market</th><th scope="col">Bars</th><th scope="col">Status</th><th scope="col">Main doubt</th></tr></thead><tbody>{tr(ids)}</tbody></table></div>
    <div class="vd-r"><h3>How the list is updated after six months</h3><dl class="df"><dt>Still qualifies</dt><dd>At least 20 trades, a net profit after costs, and a drawdown no larger than the largest in its five years of history.</dd><dt>No longer qualifies</dt><dd>A net loss after costs and a drawdown larger than the largest in its five years.</dd><dt>Undecided</dt><dd>Any other result. The test goes on to twelve months. A variant still undecided then gets one last review on data to 23 June 2028, and leaves the list if it does not qualify there.</dd></dl></div>"""


def tracker(s, fw):
    cut = fw["cutoffs"]
    def rows(g):
        o = ""
        for c in [x for x in fw["candidates"] if x["group"] == g]:
            r = c["results"][-1] if c["results"] else None
            v = lambda k, f: f(r[k]) if r and r.get(k) is not None else '<span class="pd">Pending</span>'
            o += f"""<tr{"" if r else " class=np"}><th scope="row"><b>{c['id']}</b><span>{e(c['strategy'])}</span></th><td data-l="Family">{e(c['family'])}</td><td data-l="Market">{e(c['market'])}</td><td data-l="Bars">{c['bar_minutes']} min</td><td data-l="Status"><span class="tag">{e(c['status'])}</span>{'' if r else '<span class="mo">, no results yet</span>'}</td><td class="r" data-l="Trades">{v('completed_trades', lambda x: f'{x:,}')}</td><td class="r" data-l="Net">{v('net_usd', usd)}</td><td class="r" data-l="Win rate">{v('win_rate_pct', lambda x: f'{x:.1f}%')}</td><td class="r" data-l="Profit factor">{v('profit_factor', lambda x: f'{x:.2f}')}</td><td class="r" data-l="Drawdown">{v('max_drawdown_usd', usd)}</td></tr>"""
        return o
    H = "".join(f'<th scope="col"{" class=r" if x in ("Trades", "Net", "Win rate", "Profit factor", "Drawdown") else ""}>{x}</th>' for x in ("Variant", "Family", "Market", "Bars", "Status", "Trades", "Net", "Win rate", "Profit factor", "Drawdown"))
    t = lambda g, h, p: f'<div class="tr-g"><h3>{h}</h3><p>{p}</p><div class="st-tw" tabindex="0" role="region" aria-label="{h}"><table class="st-t tr-t"><thead><tr>{H}</tr></thead><tbody>{rows(g)}</tbody></table></div></div>'
    done = lambda c: "Published" if any(r["cutoff"] == c["date"] for x in fw["candidates"] for r in x["results"]) else "Pending"
    from datetime import date
    dh = lambda d: date.fromisoformat(d).strftime("%-d %B %Y")
    lv = dh(fw["latest_verified"]) if fw["latest_verified"] else "None yet"
    ups = "".join(f'<li><a href="{s["path"]}data/{u["file"]}" data-ev="file_download" data-file="snapshot">{"Correction of the " if u["correction"] else ""}{dh(u["cutoff"])} results</a><small>Checked {dh(u["verified_on"])}{". " + e(u["correction"]) if u["correction"] else ""}</small></li>' for u in fw.get("updates", []))
    log = f'<details class="tn"><summary>Saved results and corrections</summary><ul class="tr-log">{ups}</ul></details>' if ups else ""
    end = all(c["status"] == "Completed" for c in fw["candidates"])
    return f"""<div class="tr-top"><ol class="tl"><li class="on"><b>{dh(fw['started'])}</b><span>Forward test started</span></li>{''.join(f'<li{" class=on" if done(c) == "Published" else ""}><b>{dh(c["date"])}</b><span>{c["label"]} of data</span><em>{done(c)}</em></li>' for c in cut)}</ol><dl class="tr-s"><div><dt>Latest verified update</dt><dd>{lv}</dd></div><div><dt>Research status</dt><dd>{"Completed" if end else "Collecting data"}</dd></div></dl></div>
    {t('qualified', 'Qualified: 23 variants', 'They made money over the two years and passed the four checks on the three years before. BE-161 and BE-032 also passed every stress test and are the lead candidates. BE-032 and BE-161 count from 24 December 2026, the other 21 from 28 December 2026.')}{t('comparison', 'Comparison group: 14 that do not qualify', 'They passed the stress tests, or missed only the Monte Carlo test, and then did not pass the check on the earlier years. They run on the same new data to show whether that check was worth making. They count from 24 December 2026.')}
    <p class="st-n">Results are added after each cut-off, once checked. Rules, settings and cost assumptions stay as they were on 25 December 2026, and no variant is replaced. Hypothetical results from recorded market data, one contract, not connected to any trading account.</p>{log}"""


def cite(s):
    url = SITE + s["path"]; y = s["date"][:4]; full = f"{s['title']} {s['subtitle']}"
    C = [("APA", f"Badr, K. ({y}). {full} (Working paper). Badr Edge. {url}"),
         ("Chicago", f"Badr, Khaled. {y}. “{full}.” Working paper, Badr Edge, December 25. {url}."),
         ("BibTeX", f"@techreport{{badr{y}backtests,\n  author      = {{Badr, Khaled}},\n  title       = {{{full}}},\n  institution = {{Badr Edge}},\n  type        = {{Working paper}},\n  year        = {{{y}}},\n  month       = dec,\n  url         = {{{url}}}\n}}"),
         ("Dataset", f"Badr, K. ({y}). Dataset of 325 futures strategy variants [Data set]. Badr Edge. {url}")]
    return ct_html(C)


def ct_html(C):
    return '<div class="ct">' + "".join(f'<div class="ct-i"><div><h4>{t}</h4><button type="button" class="cp" data-copy="ct-{i}" data-kind="{t}">Copy</button></div><pre id="ct-{i}">{e(x)}</pre></div>' for i, (t, x) in enumerate(C)) + "</div>"


def size(s, k):
    b = os.path.getsize(os.path.join(ROOT, s["path"].strip("/"), "files", s["files"][k]))
    return f"{b / 1048576:.1f} MB" if b > 1048576 else f"{max(1, round(b / 1024))} KB"


def study_page(page, s, folder):
    d, rows, fw = load(s, folder)
    keep = [c for c in d["columns"] if c not in ("research_version", "symbol")]
    ix = [d["columns"].index(c) for c in keep]
    data = json.dumps({"c": keep, "r": [[r[i] for i in ix] for r in d["rows"]]}, separators=(",", ":"))
    out = os.path.join(ROOT, s["path"].strip("/"), "data", "variants.json")
    open(out, "w", encoding="utf-8").write(data)
    P = pairs_data(rows); up = sum(b["eval_net_usd"] > a["eval_net_usd"] for a, b in P)
    fams = sorted({r["family"] for r in rows}); mk = sorted({r["market"] for r in rows}); tf = sorted({r["bar_minutes"] for r in rows})
    opt = lambda xs, f=str: "".join(f'<option value="{e(x)}">{e(f(x))}</option>' for x in xs)
    dls = [("paper", "Full paper", "PDF, 43 pages"), ("summary", "Executive summary", "PDF, 2 pages"), ("csv", "Dataset, CSV", f"325 rows, {len(d['columns'])} columns"), ("xlsx", "Dataset, Excel", "Variants, pairs and dictionary"), ("dict", "Data dictionary", "Meaning and unit of each column"), ("method", "Methodology supplement", "PDF, 10 pages")]
    P_ = s["path"]
    body = f"""<div class="st" data-study="{s['id']}" data-src="{P_}data/variants.json"{" data-events" if EVENTS else ""}>
<header class="st-hero"><div class="wrap">
  <div class="st-ht"><nav class="bc" aria-label="Breadcrumb"><a href="/">Home</a><a href="/research/">Research</a><span aria-current="page">{e(s.get("short", s["title"]))}</span></nav>
    <h1>{e(s['title'])}</h1>
    <p class="lede">{e(s['lede'])}</p><p class="st-for">{e(s['for'])}</p>
    <div class="st-act">{file_link(s, 'paper', 'Read the full research', 'btn primary')}<a class="btn" href="#results">Explore the results</a><a class="btn" href="#forward">Follow the forward test</a></div>
    <dl class="st-meta"><div><dt>Author</dt><dd><a href="#author">Khaled Badr</a></dd></div><div><dt>Date</dt><dd><time datetime="{s['date']}">{s['date_h']}</time></dd></div><div><dt>Version</dt><dd>{s['version']}</dd></div><div><dt>Type</dt><dd>Working paper, not peer reviewed</dd></div><div><dt>Reading time</dt><dd>{s['read']}</dd></div></dl></div>
  <a class="st-pv" href="{P_}files/{s['files']['paper']}" data-ev="file_download" data-file="paper"><img src="{P_}paper-preview.webp" width="1105" height="1430" alt="Cover of the paper. A chart of the winning backtests added together falls over the three years before, rises over the two years of the backtest and flattens in the weeks after" fetchpriority="high"></a>
</div></header>
<nav class="st-nav" aria-label="On this page"><div class="wrap"><a href="#how">How we tested</a><a href="#earlier">Main finding</a><a href="#finding">The weeks after</a><a href="#pairs">Optimization</a><a href="#results">All 325</a><a href="#failed">What failed</a><a href="#lab">Robustness lab</a><a href="#candidates">Candidates</a><a href="#forward">Forward test</a><a href="#downloads">Downloads</a></div></nav>
""" + sec("numbers", "Research in numbers", "73.5% of profitable backtests lost money when tested on the preceding three years", "That is 108 of the 147 variants with a profitable two-year record. Only 23 of the 325 (7.1%) qualified for a forward test.", '<div class="be-fig">' + open(os.path.join(ROOT, s["path"].strip("/"), "data/split.svg"), encoding="utf-8").read() + '<ol class="be-m" aria-hidden="true"><li><b>178</b><span>lost over the two years</span><i style="width:54.8%;background-color:var(--c4)"></i></li><li><b>108</b><span>made money, then lost on the earlier years</span><i style="width:33.2%;background-color:var(--c6)"></i></li><li><b>16</b><span>made money there, but missed one check or more</span><i style="width:4.9%;background-color:var(--c5)"></i></li><li><b>23</b><span>qualify for a forward test</span><i style="width:7.1%;background-color:var(--c2)"></i></li></ol></div><dl class="nm">' + "".join(f"<div><dt><b>{a}</b><span>{b}</span></dt><dd>{c}</dd></div>" for a, b, c in s["numbers"]) + "</dl>", "first") \
        + sec("how", "How we tested", "Eight steps, from an idea to a candidate", "Every strategy was run on recent years, on the weeks after and on older years, with full costs.", steps(s)) \
        + sec("earlier", "Main finding", "108 of 147 winning backtests lost money on the three years before", "", earlier(s, rows)) \
        + sec("funnel", "Selection", "From 325 to 13", "Pick a stage to see what was tested, what it took to stay in and why the others left.", funnel(s)) \
        + sec("finding", "The weeks after", "A good backtest helped a little. The sample cannot rule out luck.", "", finding(s) + signup(s, "finding")) \
        + sec("pairs", "Optimization", "Better settings on paper, a coin toss afterwards", f"34 variants were run twice: with their original settings and with the best settings found in the search. In the following weeks {up} optimized versions did better and {len(P) - up} did worse.", f"""<div class="pr"><div class="pr-sum" role="img" aria-label="{up} better, {len(P) - up} worse"><i class="ka" style="width:{up / len(P) * 100}%"><b>{up}</b> better</i><i class="kd" style="width:{100 - up / len(P) * 100}%"><b>{len(P) - up}</b> worse</i></div>
    <div class="ctl"><label>Show<select id="pr-f"><option value="all">All 34 pairs</option><option value="up">Optimized did better</option><option value="dn">Optimized did worse</option></select></label><label>Market<select id="pr-m"><option value="">All markets</option>{opt(sorted({a['market'] for a, b in P}))}</select></label><label>Order<select id="pr-s"><option value="id">ID</option><option value="up">Largest gain first</option><option value="dn">Largest loss first</option></select></label><p class="cnt" id="pr-c" role="status"></p></div>
    <div class="pr-l" id="pr-l"><p class="st-n">The pairs load with JavaScript. They are also in Figure 6 of the paper and in the dataset.</p></div><button type="button" class="btn pr-m" id="pr-x" hidden>Show all</button><p class="st-n">Net profit of one contract in the evaluation weeks, after costs. All 34 together: {usd(sum(a['eval_net_usd'] for a, b in P))} with original settings and {usd(sum(b['eval_net_usd'] for a, b in P))} optimized. Six to nine weeks of data, so single pairs prove nothing.</p></div>""") \
        + sec("results", "Full results", "All 325 variants, passed and rejected", "Every variant, in a neutral order. This is a record of tests and not a list of recommendations.", f"""<div class="ex">
    <div class="ctl"><label class="w2">Search<input type="search" id="ex-q" placeholder="ID, strategy or market" autocomplete="off"></label><label>Market<select id="ex-market"><option value="">All</option>{opt(mk)}</select></label><label>Family<select id="ex-family"><option value="">All</option>{opt(fams)}</select></label><label>Bar size<select id="ex-bar_minutes"><option value="">All</option>{opt(tf, lambda x: f'{x} min')}</select></label><label>Version<select id="ex-version"><option value="">All</option><option value="original">Original</option><option value="optimized">Optimized</option></select></label><label>Stage reached<select id="ex-stage"><option value="">All</option><option value="d">Lost over two years</option><option value="e">Lost in evaluation</option><option value="b">Profitable in both periods</option><option value="s">Shortlisted (54)</option><option value="p">Passed every stress test (13)</option><option value="o">Passed the four checks on the earlier years (34)</option><option value="f">In the forward test (37)</option></select></label></div>
    <div class="ex-bar"><p class="cnt" id="ex-c" role="status"></p><button type="button" class="tb" id="ex-r">Reset</button>{file_link(s, 'csv', 'Download CSV', 'tb')}</div>
    <div class="st-tw" tabindex="0" role="region" aria-label="Results of all variants"><table class="st-t ex-t" id="ex-t"><caption class="vh">Results of 325 variants. Column headers sort the table.</caption><thead></thead><tbody><tr><td>The table loads with JavaScript. <a href="{P_}files/{s['files']['csv']}">Download the CSV</a> or see Appendix A of the paper.</td></tr></tbody></table></div><button type="button" class="btn ex-more" id="ex-m" hidden>Show all</button>
    <details class="tn"><summary>What the columns mean</summary><dl class="df"><dt>Two years</dt><dd>22 October 2024 to 21 October 2026, the period used to choose settings.</dd><dt>3 years before</dt><dd>22 October 2021 to 21 October 2024, the same rules and costs. The row details show each year.</dd><dt>Evaluation</dt><dd>From 22 October or 9 November to 23 December 2026. Every variant is counted from its stated start. In 19 variants, 60 trades from late October came before that date and were removed. Appendix E of the paper shows what changed.</dd><dt>Net</dt><dd>Profit or loss of one contract after fees and slippage.</dd><dt>PF</dt><dd>Profit factor: gross profit divided by gross loss. NA means there was no losing trade.</dd><dt>Win rate</dt><dd>Share of trades with a net profit. A high share can go with a loss when the average loss is larger than the average win.</dd><dt>Drawdown</dt><dd>Largest fall from an earlier peak in closed-trade profit.</dd><dt>Not tested</dt><dd>Only the 54 shortlisted variants went through the stress tests.</dd></dl></details></div>""") \
        + sec("failed", "Lessons", "What failed and why", "302 of 325 variants do not qualify. These are the reasons, with the part of the paper that covers each.", '<div class="wy">' + "".join(f'<div><h3>{a}</h3><p>{b}</p><a href="{P_}files/{s["files"]["paper"]}" data-ev="file_download" data-file="paper">{c} of the paper</a></div>' for a, b, c in s["why"]) + "</div>") \
        + sec("lab", "Robustness laboratory", "Five tests on the 54 shortlisted variants", "Every value here was calculated in the study. The tests reuse the two development years, so they can reject a variant and cannot confirm one.", lab(rows)) \
        + sec("candidates", "Candidates for prospective validation", "23 of 325 qualify for a test on new data", "They were selected by the check on the earlier years and not by the stress tests.", candidates(s, rows)) \
        + sec("forward", "Forward test", "The 23 on new data, no changes", "Results are added after 23 June and 23 December 2027. Fourteen variants that do not qualify run beside them for comparison.", tracker(s, fw) + signup(s, "tracker")) \
        + sec("downloads", "Download centre", "The paper, the data and how to cite them", "", '<div class="dl">' + "".join(f'<a href="{P_}files/{s["files"][k]}" data-ev="file_download" data-file="{k}"{" download" if k in ("csv", "xlsx", "dict") else ""}><b>{a}</b><span>{b}</span><small>{size(s, k)}</small></a>' for k, a, b in dls) + f"""</div>
    <div class="dl2"><div><h3>Abstract</h3><p class="ab">{e(s['abstract'])}</p><p class="st-n"><b>Keywords</b> {e(', '.join(s['keywords']))}. <b>JEL</b> {s['jel']}.</p></div><div><h3>Cite this study</h3>{cite(s)}</div></div>
    <div class="dl2"><div id="terms"><h3>Follow-up reports and terms</h3><p>The six-month report follows the 23 June 2027 cut-off and the twelve-month report follows 23 December 2027. Both will be listed here.</p><p>The paper and dataset are free to read and to use in research and teaching with a citation. Raw market data is licensed and is not shared. Entry rules, settings and code are not disclosed.</p></div></div>""") \
        + sec("author", "Author", "Khaled Badr", "", f"""<div class="au"><p>Khaled Badr is the founder of Badr Edge and an independent systematic futures researcher. The work covers intraday market behaviour, quantitative strategy development, robustness testing and research tools for TradingView.</p><p class="au-l"><a href="/about/">About Badr Edge</a><a href="{TV}" target="_blank" rel="noopener" data-ev="tradingview_visit">TradingView</a><a href="{YT}" target="_blank" rel="noopener">YouTube</a><a href="mailto:hello@badredge.com">hello@badredge.com</a></p><p class="st-n">The author trades futures and runs Badr Edge, which offers trading tools. No outside funding was received. AI tools (Claude, Anthropic) ran searches and tests and helped to draft the text under the author's instructions. The author is responsible for the content.</p></div>""") \
        + f"""<section class="st-sec st-tools" aria-labelledby="tools-h"><div class="wrap"><div class="st-h"><h2 id="tools-h">Explore the tools behind Badr Edge research</h2><p>Chart indicators for TradingView. They are separate products and are not the strategies tested in this study.</p></div><ul>{''.join(f'<li><a href="{u}"{" target=_blank rel=noopener" if u.startswith("http") else ""} data-ev="{"tradingview_visit" if u.startswith("http") else "indicators_visit"}"><b>{a}</b><span>{b}</span><small>{c}</small></a></li>' for a, b, u, c in s['tools'])}</ul></div></section>
<section class="st-sec st-end"><div class="wrap">{signup(s, 'end')}<p class="st-n st-nfa">Research and education only. Not financial advice, not a recommendation and not a signal. All results are hypothetical backtest results for one contract. Past results do not predict future results. Futures trading carries a high risk of loss.</p></div></section></div>
"""
    return page(P_, s["seo_title"], s["desc"], "/research/", body, meta(s))


FEAT_1 = "325 day trading strategy variants, 10 futures markets, full costs. 73.5% of the profitable backtests lost money on the three years before, and 23 variants qualify for a test on new data. The paper and all results are free."


def feature(s=None, tag="New study"):
    """Card that links to a study. With no argument: the newest study, used on the home page and the research index."""
    s = s or study_wider.STUDY
    return f"""<a class="st-feat reveal" href="{s['path']}"><span class="st-fi"><img src="{s['path']}paper-preview.webp" width="1105" height="1430" alt="" loading="lazy" decoding="async"></span><span class="st-ft"><span class="eyebrow">{tag}</span><strong>{e(s['title'])}</strong><span class="st-fd">{s.get('feat', FEAT_1)}</span><span class="go">Read the study</span></span></a>"""


def feature_first():
    return feature(STUDIES[0][0], "First study")


def feature_pair():
    """Both studies as two cards: side by side on desktop, one under the other on phones."""
    return f'<div class="st-pair">{feature()}{feature_first()}</div>'


def build_all(page):
    return [study_page(page, s, f) for s, f in STUDIES] + [wider_page(page)]


register()
register_wider()
