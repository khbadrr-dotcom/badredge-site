"""Content and layout of /research/wider-search/, the second study (What Survives a Wider Search?).

The page has no dataset and no live tracker yet: the paper is the record. Numbers below are copied from the final paper
(research-paper-2/final, SHA-256 552a2df2...). Entry conditions, exact settings and code are never published.
"""
import html

e = lambda x: html.escape(str(x), quote=True)

STUDY = {
    "id": "wider-search", "path": "/research/wider-search/", "version": "1.0", "date": "2026-12", "date_h": "December 2026", "read": "45 min paper",
    "title": "What Survives a Wider Search?", "short": "What Survives a Wider Search?",
    "subtitle": "Eight Candidates from 48 Million Parameter Settings and 44 Entry Models Across Ten Futures Markets",
    "seo_title": "What Survives a Wider Search? 8 of 512 futures strategies",
    "desc": "48 million settings, 44 day trading entry models, 10 futures markets. 8 of 512 combinations stayed profitable in both later years and after a wider search.",
    "lede": "We searched 36,992,160 parameter settings for 44 day trading entry models on ten futures markets, kept the best setting for each model and market on three years, and ran it unchanged on the two years after. Most failed. We then searched 11,045,160 more settings and tried four machine-learning models. 8 of 512 combinations stayed profitable in both later years and again after the wider search.",
    "for": "Written for day traders who tune strategies on past data, and for anyone who wants to see what is left after a very large search.",
    "keywords": ["futures trading", "day trading", "backtest overfitting", "data snooping", "multiple testing", "parameter optimization", "out-of-sample performance", "hidden Markov model", "gradient boosting", "graph neural network", "deflated Sharpe ratio"],
    "jel": "C12, C45, C52, C58, G13, G17",
    "abstract": "After a very wide search, with more ideas, more settings and smarter models, what is left that lasts? We searched 36,992,160 parameter settings for 44 intraday entry models in ten futures markets. For each of 512 combinations of model and market we kept the best setting on three years of data, October 2021 to October 2024, by a rule fixed in advance. The 501 picks were then run unchanged on the next two years. A second search of 11,045,160 settings, three machine-learning filters, a ranking model and five institutional tests followed. 8 of 512 combinations met the selection rules: profitable on the three tuning years and in each of the two years after, profitable at higher costs, and profitable in both later years again after 11 million more settings were searched. Three of them beat 95% of their random-day copies and two beat all 1,000. 332 of 501 picks (66.3%) lost money on the two unseen years. Together the picks made $1,616,207 on the tuning years and lost $356,594 afterwards. None of the three machine-learning filters improved the result, and a ranking model beat random picks in 1 of 3 clean periods. The two later years helped to choose the short list, and the work has not been independently reviewed. The 8 were selected for prospective validation on new data.",
    "paper": "what-survives-a-wider-search.pdf", "pages": 53,
    "feat": "48 million settings, 44 entry models, 10 futures markets. 332 of the 501 best settings lost money on the two years after, and 8 combinations stayed profitable in both later years and after a wider search. The paper is free.",
    "numbers": [
        ("48.0M", "settings searched", "36,992,160 in the first search and 11,045,160 in the wider search around the short list."),
        ("44", "entry models", "Ideas that had not been tested before, written as 59 rule sets before any run."),
        ("10", "futures markets", "Index, metal, energy and currency futures, one contract, fees and slippage on every trade."),
        ("332", "of 501 best settings lost", "On the two years after they were chosen, with nothing changed. That is 66.3%."),
        ("0 of 3", "machine-learning filters helped", "A regime model, boosted trees and a graph network each lowered the later profit."),
        ("8", "candidates for prospective validation", "Profitable in both later years and again after the wider search. 2 beat all 1,000 random-day copies."),
    ],
    # label, count, colour variable
    "split": [
        ("No setting passed the tuning rules", 11, "var(--c4)"),
        ("Lost on the two unseen years", 332, "var(--c5)"),
        ("Made money, missed a check", 91, "var(--c4)"),
        ("Passed both years, not shortlisted", 63, "var(--c3)"),
        ("Shortlisted, dropped in the wider search", 7, "var(--c6)"),
        ("Candidates", 8, "var(--c2)"),
    ],
    # step, what was done, data used, result
    "steps": [
        ("Choose the entry models", "44 ideas that had not been tested, written as 59 rule sets before any run.", "No data yet, rules first", "512 combinations"),
        ("Search the settings", "36,992,160 settings, each run with fees and slippage. One pick per combination, by a rule fixed in advance.", "Three tuning years, 2021 to 2024", "501 best settings"),
        ("Run them on unseen years", "Same settings, nothing changed.", "Two unseen years, 2024 to 2026", "169 of 501 made money"),
        ("Apply the lead and short-list rules", "Both unseen years profitable, enough trades, higher costs, drawdown, five good years.", "All five years", "78 leads, 15 shortlisted"),
        ("Search wider", "11,045,160 more settings on the 15.", "Tuned again on 2021 to 2024", "8 of 15 held again"),
        ("Add machine-learning filters", "Hidden Markov regimes and boosted trees on the 15. A graph neural network on 834 strategies.", "Fitted on earlier years, read on later years", "0 of 3 improved the result"),
        ("Rank instead of filter", "An ensemble model picks ten strategies a week, against random picks.", "Three clean periods", "1 of 3 beat random picks"),
        ("Apply institutional tests", "Five tests on 194 strategy and market pairs of the existing library.", "Five years", "0 of 194 met all five"),
        ("Forward test on new data", "Frozen settings, first review after 23 June 2027.", "Data from 30 December 2026", "8 candidates"),
    ],
    # id, name, market, tuning, 2024-25, 2025-26, wider search, regime filter, tree filter, random-day share
    "eight": [
        ("N-01", "Copper to Gold Ratio", "Nasdaq 100", 9180, 1749, 2830, 4579, 2955, 2618, "0.138"),
        ("N-02", "Dollar Pass-Through", "Copper", 1667, 799, 1790, 2589, 2212, 1152, "below 0.001"),
        ("N-03", "Pin Bar", "Gold", 2025, 732, 771, 1486, 1405, 510, "0.132"),
        ("N-04", "Heikin-Ashi Strong Open", "Gold", 888, 633, 819, 1576, -43, 819, "0.081"),
        ("N-05", "Relative Volume Switch", "Dow", 1567, 602, 704, 827, 1306, 692, "below 0.001"),
        ("N-06", "Ichimoku Cloud Break", "Gold", 1661, 859, 424, 1150, 1283, 568, "0.082"),
        ("N-07", "Three-Candle Thrust", "S&amp;P 500", 2787, 546, 703, 1457, 1383, 172, "0.109"),
        ("N-08", "Pin Bar", "S&amp;P 500", 1799, 493, 651, 1144, 978, 1034, "0.017"),
    ],
    "conclusion": ["<b>My conclusion as the author:</b> 8 of the 512 combinations qualify as candidates for prospective validation. Each was tuned on three years, made money in both of the two years that followed, stayed profitable at higher costs and kept a profitable setting when the search was widened. Seven more were shortlisted and then dropped, and the remaining 497 do not qualify.",
                   "Qualifying means that a combination has earned a test on new data, and the forward test decides whether it keeps its place. The two later years helped to choose the list, so they are no longer a clean test for it. 5 of the 8 trade the opposite of the idea as it was first written, and 6 trade in one direction only. The number of combinations that passed both later years is close to what two unrelated years would give. <b>Khaled Badr, December 2026. Next update after 23 June 2027.</b>"],
    "findings": [
        ("The best settings failed on later years", "332 of the 501 picks (66.3%) lost money on the two unseen years. Together they made $1,616,207 on the tuning years and lost $356,594 afterwards.", "Section 4"),
        ("Close to chance", "87 picks were profitable in both unseen years, against 76 expected if the two years were unrelated. The rank correlation between the two years is 0.014.", "Section 5"),
        ("A wider search improved the fit, not the result", "8 of the 15 shortlisted kept a profitable setting after 11 million more settings. The later profit of the 15 fell from $36,582 to $12,584.", "Section 6"),
        ("Filters are one more thing to fit", "A hidden Markov regime filter, a boosted-tree trade filter and a graph neural network each took away more profit than loss.", "Section 7"),
        ("Ranking showed small skill", "A ranking model beat random picks in 1 of 3 clean periods, on a hand-built library and not on the searched pool. Most of it was recent results continuing.", "Section 8"),
        ("Institutional tests", "None of the 194 strategy and market pairs of the existing library met all five institutional tests.", "Section 9"),
    ],
    "lessons": [
        ("A few combinations do survive", "8 of 512 met the selection rules and made money in both later years, before and after the wider search, and two of them beat every random-day copy. They are a short list for a forward test."),
        ("A bigger search gives a better backtest", "With enough settings, something will fit any three years. The best of 37 million fitted well and two thirds of them lost money afterwards."),
        ("Decide the rule before the search", "Keep years aside. This study can say what happened only because two years were left untouched and the pick rule was written first."),
        ("One good year after tuning proves little", "A pick that won the first unseen year was barely more likely to win the second."),
        ("Check direction", "More than half of the leads trade the opposite of their idea, and many are long only in markets that rose."),
        ("Do not size from the tuned drawdown", "Expect the real drawdown to be several times larger. Use new data as the judge."),
    ],
    "limits": [
        "The two later years were used to choose the short list and again in the wider search. They are clean for the 501 picks as a group and not for the 15.",
        "The random-entry control covers 49 of the 78 leads. The 29 leads in the scheduled-event and outside-data families have no such control.",
        "Economic surprises were tested only for releases that are not revised later.",
        "The continuous contract rolls on that day's own volume, which gives a small advantage on roll days. Its size was not measured.",
        "One tick of slippage is optimistic in the first minutes after a scheduled release. Each look-ahead test was run on one market per rule set.",
        "The work was done by the author with AI tools and has not been checked by an independent reviewer.",
    ],
}


def usd(v):
    return f"{'&minus;' if v < 0 else ''}${abs(v):,.0f}"


def split(s):
    tot = sum(n for _, n, _ in s["split"])
    bar = "".join(f'<i style="width:{n / tot * 100:.2f}%;background:{c}" title="{e(t)}: {n}"></i>' for t, n, c in s["split"])
    leg = "".join(f'<li><span class="k" style="background:{c}"></span><b>{n}</b>{e(t)}</li>' for t, n, c in s["split"])
    return f'<div class="ws-sp"><div class="ws-bar" role="img" aria-label="What happened to the 512 combinations: ' + ", ".join(f"{n} {t.lower()}" for t, n, _ in s["split"]) + f'">{bar}</div><ul class="ws-lg">{leg}</ul><p class="st-n">Each of the 512 combinations of entry model and market, by where it left the study. One contract, after fees and slippage. Hypothetical results.</p></div>'


def eight(s):
    H = "".join(f'<th scope="col"{" class=r" if i > 1 else ""}>{x}</th>' for i, x in enumerate(("Candidate", "Market", "Tuning 2021-24", "Unseen 2024-25", "Unseen 2025-26", "Wider search", "Regime filter", "Tree filter", "Random-day share")))
    td = lambda l, v: f'<td class="r{" ws-neg" if v < 0 else ""}" data-l="{l}">{usd(v)}</td>'
    rows = "".join(f'<tr><th scope="row"><b>{i}</b><span>{n}</span></th><td data-l="Market">{m}</td>{td("Tuning 2021-24", a)}{td("Unseen 2024-25", b)}{td("Unseen 2025-26", c)}{td("Wider search", d)}{td("Regime filter", f)}{td("Tree filter", g)}<td class="r{" ws-gold" if p in ("below 0.001", "0.017") else ""}" data-l="Random-day share">{p}</td></tr>' for i, n, m, a, b, c, d, f, g, p in s["eight"])
    return f"""<div class="vd"><p>{s['conclusion'][0]}</p><p>{s['conclusion'][1]}</p></div>
    <div class="st-tw" tabindex="0" role="region" aria-label="The 8 candidates"><table class="st-t tr-t"><thead><tr>{H}</tr></thead><tbody>{rows}</tbody></table></div>
    <p class="st-n">Net profit of one contract after fees and slippage, hypothetical. Tuning: the three years the setting was chosen on. Unseen: the two years after. Wider search, regime filter and tree filter are results on the two unseen years together. The last column is the share of 1,000 random-day copies that did at least as well per trade; three beat at least 95% of them, and N-02 and N-05 beat all 1,000. Entry conditions and settings are not published.</p>
    <div class="vd-r"><h3>How the list is updated after six months</h3><dl class="df"><dt>Still qualifies</dt><dd>At least 20 trades, a net profit after costs, and a drawdown no larger than the largest in its five years of history.</dd><dt>No longer qualifies</dt><dd>A net loss after costs and a drawdown larger than the largest in its five years.</dd><dt>Undecided</dt><dd>Any other result. The test goes on for six more months.</dd></dl><p class="st-n">The forward test counts trades from 30 December 2026, the day after the settings were fixed.</p></div>"""


def cite(s, SITE, ct):
    url = SITE + s["path"]; full = f"{s['title']} {s['subtitle']}"
    C = [("APA", f"Badr, K. (2026). {full} (Working paper). Badr Edge. {url}"),
         ("Chicago", f"Badr, Khaled. 2026. “{full}.” Working paper, Badr Edge, December. {url}."),
         ("BibTeX", f"@techreport{{badr2026wider,\n  author      = {{Badr, Khaled}},\n  title       = {{{full}}},\n  institution = {{Badr Edge}},\n  type        = {{Working paper}},\n  year        = {{2026}},\n  month       = dec,\n  url         = {{{url}}}\n}}")]
    return ct(C)


def page_body(s, sec, steps, size, cite_html, TV, YT):
    P_ = s["path"]; pdf = f'{P_}files/{s["paper"]}'
    dl = lambda cls, label: f'<a class="{cls}" href="{pdf}" data-ev="file_download" data-file="paper">{label}</a>'
    follow = '<a class="btn primary" href="mailto:hello@badredge.com?subject=Follow%20the%20research&amp;body=Please%20send%20me%20the%20forward-test%20update%20of%20the%20study%20What%20Survives%20a%20Wider%20Search." data-ev="signup_email">Follow the research</a>'
    return f"""<div class="st" data-study="{s['id']}">
<header class="st-hero"><div class="wrap">
  <div class="st-ht"><nav class="bc" aria-label="Breadcrumb"><a href="/">Home</a><a href="/research/">Research</a><span aria-current="page">{e(s['short'])}</span></nav>
    <h1>{e(s['title'])}</h1>
    <p class="lede">{e(s['lede'])}</p><p class="st-for">{e(s['for'])}</p>
    <div class="st-act">{dl('btn primary', 'Read the full research')}<a class="btn" href="#candidates">See the 8 candidates</a><a class="btn" href="#findings">What failed</a></div>
    <dl class="st-meta"><div><dt>Author</dt><dd><a href="#author">Khaled Badr</a></dd></div><div><dt>Date</dt><dd><time datetime="{s['date']}">{s['date_h']}</time></dd></div><div><dt>Version</dt><dd>{s['version']}</dd></div><div><dt>Type</dt><dd>Working paper, not peer reviewed</dd></div><div><dt>Reading time</dt><dd>{s['read']}</dd></div></dl></div>
  <a class="st-pv" href="{pdf}" data-ev="file_download" data-file="paper"><img src="{P_}paper-preview.webp" width="1105" height="1430" alt="Cover of the paper. A row of tiles shows the work searched and failed, and a gold panel shows the 8 candidates and their combined result over five years, with no amounts" fetchpriority="high"></a>
</div></header>
<nav class="st-nav" aria-label="On this page"><div class="wrap"><a href="#numbers">In numbers</a><a href="#how">How we tested</a><a href="#candidates">The 8 candidates</a><a href="#findings">What failed</a><a href="#lessons">For day traders</a><a href="#limits">Limits</a><a href="#downloads">Download</a></div></nav>
""" + sec("numbers", "Research in numbers", "8 of 512 combinations stayed profitable in both later years and through a wider search", "Most of what entered the study failed. A candidate means something only if the rules it met were hard.", split(s) + '<dl class="nm">' + "".join(f"<div><dt><b>{a}</b><span>{b}</span></dt><dd>{c}</dd></div>" for a, b, c in s["numbers"]) + "</dl>", "first") \
        + sec("how", "How we tested", "Nine steps, from an idea to a candidate", "Every setting was chosen on three years and judged on the two years after, with full costs. Years start on 22 October.", steps(s)) \
        + sec("candidates", "Candidates for prospective validation", "The 8 and what each one passed", "They did not pass everything that was tried on them. The table shows each stage, including the one loss.", eight(s)) \
        + sec("findings", "What failed", "Why so few are left", "The reasons, with the part of the paper that covers each.", '<div class="wy">' + "".join(f'<div><h3>{a}</h3><p>{b}</p><a href="{pdf}" data-ev="file_download" data-file="paper">{c} of the paper</a></div>' for a, b, c in s["findings"]) + "</div>") \
        + sec("lessons", "What this means for day traders", "Six lessons from the search", "", '<div class="wy">' + "".join(f"<div><h3>{a}</h3><p>{b}</p></div>" for a, b in s["lessons"]) + "</div>") \
        + sec("limits", "Limits of this study", "What the evidence does not cover", "", '<ul class="ws-li">' + "".join(f"<li>{x}</li>" for x in s["limits"]) + "</ul>") \
        + sec("downloads", "Download", "The paper and how to cite it", "", f"""<div class="dl"><a href="{pdf}" data-ev="file_download" data-file="paper"><b>Full paper</b><span>PDF, {s['pages']} pages</span><small>{size}</small></a></div>
    <div class="dl2"><div><h3>Abstract</h3><p class="ab">{e(s['abstract'])}</p><p class="st-n"><b>Keywords</b> {e(', '.join(s['keywords']))}. <b>JEL</b> {s['jel']}.</p></div><div><h3>Cite this study</h3>{cite_html}</div></div>
    <div class="dl2"><div id="terms"><h3>Follow-up report and terms</h3><p>The forward-test report follows the 23 June 2027 review and will be listed here, including the candidates that fail.</p><p>The paper is free to read and to use in research and teaching with a citation. Raw market data is licensed and is not shared. Entry conditions, exact settings and code are not disclosed.</p></div><div><h3>Follow the research</h3><p>Get the forward-test update when it is published.</p><p class="st-act">{follow}</p></div></div>""") \
        + sec("author", "Author", "Khaled Badr", "", f"""<div class="au"><p>Khaled Badr is the founder of Badr Edge and an independent systematic futures researcher. The work covers intraday market behaviour, quantitative strategy development, robustness testing and research tools for TradingView.</p><p class="au-l"><a href="/about/">About Badr Edge</a><a href="/research/profitable-backtests/">Study: Do Profitable Backtests Survive?</a><a href="{TV}" target="_blank" rel="noopener" data-ev="tradingview_visit">TradingView</a><a href="{YT}" target="_blank" rel="noopener">YouTube</a><a href="mailto:hello@badredge.com">hello@badredge.com</a></p><p class="st-n">The author trades futures and runs Badr Edge, which offers trading tools. No outside funding was received. AI tools (Claude, Anthropic) wrote the test code, ran the searches and models and helped to draft the text under the author's instructions. The author is responsible for the content.</p></div>""") \
        + """<section class="st-sec st-end"><div class="wrap"><p class="st-n st-nfa">Research and education only. Not financial advice, not a recommendation and not a signal. All results are hypothetical backtest results for one contract. Past results do not predict future results. Futures trading carries a high risk of loss.</p></div></section></div>
"""
