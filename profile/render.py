"""Run with Python 3.9+ and an authenticated GitHub CLI."""

import hashlib
import json
import subprocess
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]
KIBANA = "https://github.com/elastic/kibana"
INTRO = [
    "I build observability tools at Elastic.",
    "In Kibana, I work on synthetic monitoring, web performance and SLOs.",
    "TypeScript · React · Elasticsearch",
    "Berlin area, Germany",
]
LINKS = [
    ("LinkedIn", "in/shahzad31", "https://www.linkedin.com/in/shahzad31/"),
    ("Portfolio", "selected work", "https://shahzad31.github.io/#/work"),
    ("Kibana", "elastic/kibana", KIBANA),
    ("Synthetics", "browser checks", "https://github.com/elastic/synthetics"),
]
WORK = [
    ("Web vitals", "Built SLO templates for page performance, errors and sessions.", 310704),
    ("JavaScript", "Grouped browser errors by stack trace to surface repeats.", 310710),
    ("Sessions", "Made the first sessions visible within seconds of setup.", 310530),
]
GREEN, WHITE, DIM, LINE = "#65ff48", "#efffee", "#9ab69e", "#28532b"


def window(today):
    monday = today - timedelta(days=today.weekday())
    return monday - timedelta(weeks=52), monday - timedelta(days=1)


def weekly_counts(start, dates):
    weeks = [0] * 52
    for day in dates:
        index = (day - start).days // 7
        if not 0 <= index < len(weeks):
            raise ValueError(f"Merge date outside requested range: {day}")
        weeks[index] += 1
    return weeks


def merge_dates(pages):
    by_number = {}
    total = pages[0]["data"]["search"]["issueCount"]
    for page in pages:
        for node in page["data"]["search"]["nodes"]:
            by_number[node["number"]] = date.fromisoformat(node["mergedAt"][:10])
    if len(by_number) != total:
        raise ValueError(f"Incomplete GitHub search: got {len(by_number)} of {total} PRs")
    return list(by_number.values())


def graphql(query, *args):
    cmd = ["gh", "api", "graphql", "-f", f"query={query}", *args]
    return json.loads(subprocess.check_output(cmd, text=True, timeout=120))


def fetch(today):
    filters = {
        "prs": "author:shahzad31",
        "merged": "author:shahzad31 is:merged",
        "reviews": "reviewed-by:shahzad31 -author:shahzad31",
        "elastic": "author:shahzad31 is:merged org:elastic",
        "kibana": "author:shahzad31 is:merged repo:elastic/kibana",
        "synthetics": "author:shahzad31 is:merged repo:elastic/synthetics",
    }
    searches = "\n".join(
        f'{key}: search(type: ISSUE, query: "is:public is:pr {terms}") {{ issueCount }}'
        for key, terms in filters.items()
    )
    data = graphql("""
      { user(login: "shahzad31") {
          followers { totalCount }
          repos: repositories(privacy: PUBLIC, ownerAffiliations: OWNER) { totalCount }
        }
    """ + searches + "}")["data"]
    stats = {key: data[key]["issueCount"] for key in filters}
    for key in ("repos", "followers"):
        stats[key] = data["user"][key]["totalCount"]
    if not (stats["prs"] >= stats["merged"] >= stats["elastic"] >= stats["kibana"] > 0):
        raise ValueError("Inconsistent public PR totals")

    start, end = window(today)
    # Split the year to stay below GitHub's 1,000-result limit per search.
    dates = []
    for offset in range(0, 52, 13):
        first = start + timedelta(weeks=offset)
        last = first + timedelta(weeks=13) - timedelta(days=1)
        terms = f"is:public is:pr {filters['kibana']} merged:{first}..{last}"
        pages = graphql("""
          query($terms: String!, $endCursor: String) {
            search(type: ISSUE, query: $terms, first: 100, after: $endCursor) {
              issueCount
              pageInfo { hasNextPage endCursor }
              nodes { ... on PullRequest { number mergedAt } }
            }
          }
        """, "-f", f"terms={terms}", "--paginate", "--slurp")
        dates.extend(merge_dates(pages))
    return stats, weekly_counts(start, dates)


def text(x, y, value, size=18, color=WHITE, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(value)}</text>')


def line(y, x=0, end=900):
    return f'<path d="M{x} {y}H{end}" stroke="{LINE}"/>'


def heading(name, index, command=None):
    body = [
        text(36, 40, "~/", 24, GREEN, 700),
        text(66, 40, name, 24, WHITE, 700),
        text(864, 40, f"// {index:02}", 15, DIM, anchor="end"),
        line(51, 36, 864),
    ]
    if command:
        body.append(text(36, 78, "$ " + command, 16, DIM))
    return body


def svg(title, height, body, width=900):
    content = "\n".join(body)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<title>{escape(title)}</title>
<defs>
<pattern id="grid" width="45" height="45" patternUnits="userSpaceOnUse">
<path d="M0 45V0H45" fill="none" stroke="#14281a"/>
</pattern>
</defs>
<rect width="100%" height="100%" fill="#060c08"/>
<rect width="100%" height="100%" fill="url(#grid)"/>
<g font-family="Menlo,Consolas,'Liberation Mono',monospace">
{content}
</g>
</svg>
"""


def boot():
    body = [
        '<rect width="900" height="40" fill="#09150c"/>',
        f'<path d="M0 24V1H24M876 1H899V24" stroke="{GREEN}" fill="none" stroke-width="2"/>',
        text(36, 26, "SYS://SHAHZAD31  // NODE:BERLIN", 15, DIM),
        f'<circle cx="788" cy="21" r="5" fill="{GREEN}"/>',
        text(864, 26, "ONLINE", 15, "#afffb1", anchor="end"), line(40),
        text(36, 70, "~/boot", 15, DIM), text(864, 70, "// 00", 15, DIM, anchor="end"),
        text(36, 100, "$ whoami", 16, DIM),
        '<defs><filter id="glow"><feGaussianBlur stdDeviation="6"/></filter></defs>',
        '<g filter="url(#glow)" opacity=".48">' + text(36, 181, "SHAHZAD", 80, GREEN, 700) + '</g>',
        text(36, 181, "SHAHZAD", 80, WHITE, 700),
        f'<rect x="387" y="176" width="37" height="7" fill="{GREEN}"/>',
    ]
    for i, phrase in enumerate(INTRO):
        y = 224 + 30 * i
        body.extend([text(36, y, ">>", 19, GREEN), text(72, y, phrase, 19)])
    return body + [line(342)]


def link_card(index, label, subtitle):
    x, right = (36 if index == 0 else 6), (189 if index == 3 else 219)
    return [
        f'<path d="M{x} 6H{right - 16}L{right} 22V84H{x}Z" fill="#09140c" stroke="#42743f"/>',
        text(x + 14, 39, label, 19, WHITE, 700),
        text(x + 14, 66, subtitle, 15, DIM),
        f'<path d="M{right-30} 40l12 -12m-11 0h11v11" fill="none" stroke="{GREEN}" stroke-width="2"/>',
    ]


def stats_panel(stats):
    body = heading("stats", 2, "gh stats --user shahzad31 --public")
    cards = [
        ("KIBANA PRs", "kibana", "merged"),
        ("PUBLIC PRs", "prs", f"{stats['merged']:,} merged"),
        ("PRs REVIEWED", "reviews", "by other authors"),
        ("SYNTHETICS PRs", "synthetics", "merged"),
    ]
    for i, (label, key, note) in enumerate(cards):
        x = 36 + i * 210
        body.extend([
            f'<rect x="{x}" y="103" width="198" height="119" rx="4" fill="#08130b" stroke="{LINE}"/>',
            f'<path d="M{x} 115v-12h12" stroke="{GREEN}" fill="none" stroke-width="2"/>',
            text(x + 14, 130, label, 15, DIM),
            text(x + 14, 177, f"{stats[key]:,}", 43, GREEN, 700),
            text(x + 14, 207, note, 15, DIM),
        ])
    rows = [
        ("Public repos", f"{stats['repos']:,}"), ("Elastic PRs merged", f"{stats['elastic']:,}"),
        ("Followers", f"{stats['followers']:,}"), ("Member since", "Feb 2013"),
    ]
    for i, (label, value) in enumerate(rows):
        x, y = 36 + 432 * (i % 2), 259 + 35 * (i // 2)
        body.extend([
            text(x, y, label, 17, "#a1ffae"),
            f'<path d="M{x+len(label)*11+8} {y-4}H{x+388-len(value)*11}" stroke="#45764c" stroke-dasharray="2 4"/>',
            text(x + 396, y, value, 17, WHITE, 700, "end"),
        ])
    return body + [line(320)]


def skyline(start, weeks, summary, period):
    body = heading("skyline", 3, "gh pr list --author shahzad31 --state merged")
    body.extend([text(36, 116, summary, 20, WHITE, 700), text(36, 144, period, 16, DIM)])
    ceiling = max(3, ((max(weeks) + 2) // 3) * 3)
    for tick in range(4):
        y = 324 - tick * 48
        body.extend([line(y, 78, 864), text(65, y + 5, str(tick * ceiling // 3), 14, DIM, anchor="end")])
    for i, total in enumerate(weeks):
        x, h = 81 + 15 * i, round(total * 144 / ceiling)
        day = start + timedelta(weeks=i)
        body.append(f'<rect x="{x}" y="{324-h}" width="12" height="{h}" fill="{GREEN}">'
                    f'<title>{day}: {total} merged</title></rect>')
        if i % 8 == 2:
            body.append(text(x + 6, 352, day.strftime("%b"), 15, DIM, anchor="middle"))
    return body + [line(376)]


def render(today, stats, weeks):
    assets, images = {}, []

    def add(name, alt, height, body, url=None, width=900):
        content = svg(alt, height, body, width)
        ElementTree.fromstring(content)
        assets[name + ".svg"] = content
        version = hashlib.sha256(content.encode()).hexdigest()[:10]
        image = (f'<img align="top" width="{width * 100 // 900}%" '
                 f'src="profile/out/{name}.svg?v={version}" alt="{escape(alt)}">')
        images.append(f'<a href="{url}">{image}</a>' if url else image)

    add("boot", "Shahzad — " + " ".join(INTRO), 343, boot())
    add("links", "Links", 90, heading("links", 1, "ping shahzad31 --all"))
    for i, (label, subtitle, url) in enumerate(LINKS):
        add(label.lower(), label, 110, link_card(i, label, subtitle), url, 225)
    add("stats", f"{stats['kibana']:,} merged Kibana PRs · {stats['reviews']:,} public PRs reviewed",
        321, [line(0)] + stats_panel(stats))
    start, end = window(today)
    summary = f"{sum(weeks):,} Kibana PRs merged in 52 weeks"
    period = f"PRs per week · {start:%d %b %Y} – {end:%d %b %Y}"
    add("skyline", summary + " · " + period, 377, skyline(start, weeks, summary, period),
        f"{KIBANA}/pulls?q=is%3Apr+author%3Ashahzad31+is%3Amerged")
    add("work", "Selected work", 63, heading("selected-work", 4))
    for label, detail, number in WORK:
        add(label.lower().replace(" ", "-"), f"{label}: {detail}", 42, [
            text(36, 27, label, 17, "#a1ffae", 700), text(189, 27, detail, 17),
            text(864, 27, "↗", 19, GREEN, anchor="end"),
        ], f"{KIBANA}/pull/{number}")
    add("exit", f"Updated {today}", 63, [
        '<rect y="19" width="900" height="44" fill="#09150c"/>', line(19),
        text(36, 47, "shahzad31@github:~$", 16, DIM),
        f'<rect x="228" y="33" width="9" height="17" fill="{GREEN}"/>',
        text(864, 47, today.strftime("%d %b %Y").upper(), 16, DIM, anchor="end"),
    ])
    links = " · ".join(f"[{label}]({url})" for label, _, url in LINKS)
    work = "\n".join(f"- [{label}]({KIBANA}/pull/{n}) — {detail}" for label, detail, n in WORK)
    readme = f"""<!-- Generated by profile/render.py -->
<p align="center">{''.join(images)}</p>

<details>
<summary>Text version</summary>

### Shahzad

{' '.join(INTRO[:2])}

{INTRO[2]} · {INTRO[3]}

{links}

### Public GitHub activity · {today}

- {stats['prs']:,} public pull requests, {stats['merged']:,} merged.
- {stats['elastic']:,} merged in Elastic, including {stats['kibana']:,} in Kibana and {stats['synthetics']:,} in Synthetics.
- Reviewed {stats['reviews']:,} public pull requests by other authors.
- {stats['repos']:,} public repositories · {stats['followers']:,} followers · member since Feb 2013.
- {summary} ({start} to {end}, UTC).

### Selected work

{work}

</details>
"""
    return readme, assets


if __name__ == "__main__":
    today = datetime.now(timezone.utc).date()
    readme, assets = render(today, *fetch(today))
    output = ROOT / "profile" / "out"
    output.mkdir(exist_ok=True)
    for name, content in assets.items():
        (output / name).write_text(content, encoding="utf-8")
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
