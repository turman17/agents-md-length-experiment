"""Draw the article's SVG charts and cover from results.json (numbers are never typed by hand).

Usage: python charts.py <output_dir>   then convert with rsvg-convert.
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

from run import CONDS, MODELS, RULE_NAMES

HERE = Path(__file__).resolve().parent
COLORS = {"sonnet": "#2a78d6", "haiku": "#eb6834"}
INK, MUTED, GRID = "#1f1f1e", "#6b6a64", "#e4e3dd"
FONT = "Helvetica, Arial, sans-serif"
LABELS = {"L0": "none", "L12": "12 lines", "L40": "40 lines", "L200_mid": "200, middle",
          "L200_top": "200, top", "L200_end": "200, end"}


def load():
    recs = json.loads((HERE / "results.json").read_text())
    by = defaultdict(list)
    for r in recs:
        by[(r["model"], r["cond"])].append(r)
    return recs, by


def text(x, y, s, size=16, fill=INK, anchor="start", weight="normal", family=FONT):
    s = s.replace("<", "&lt;").replace(">", "&gt;") if "&" not in s else s
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" font-weight="{weight}">{s}</text>')


def bar(x, y, w, h, color):
    # 4px rounded top, square base
    r = min(4, w / 2, h)
    return (f'<path d="M{x},{y + h} V{y + r} Q{x},{y} {x + r},{y} H{x + w - r} Q{x + w},{y} {x + w},{y + r} '
            f'V{y + h} Z" fill="{color}"/>')


def compliance_chart(by) -> str:
    W, H = 1200, 660
    left, right, top, bottom = 90, 40, 160, 90
    pw, ph = W - left - right, H - top - bottom
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
           text(left, 48, "Key rules followed, by AGENTS.md length and position", 26, weight="bold"),
           text(left, 80, "Same 12 key rules in every file. 3 tasks x 2 runs = 6 runs per bar, scored by hidden tests.", 16, MUTED)]
    for v in range(0, 101, 25):
        y = top + ph - ph * v / 100
        out.append(f'<line x1="{left}" x2="{W - right}" y1="{y}" y2="{y}" stroke="{GRID}" stroke-width="1"/>')
        out.append(text(left - 12, y + 5, f"{v}%", 14, MUTED, "end"))
    group = pw / len(CONDS)
    bw = 52
    for i, c in enumerate(CONDS):
        cx = left + group * i + group / 2
        for j, m in enumerate(MODELS):
            rs = by[(m, c)]
            p = 100 * sum(r["rules_followed"] for r in rs) / sum(r["rules_applicable"] for r in rs)
            x = cx - bw - 1 + j * (bw + 2)
            h = ph * p / 100
            out.append(bar(x, top + ph - h, bw, h, COLORS[m]))
            out.append(text(x + bw / 2, top + ph - h - 8, f"{p:.0f}%", 14, INK, "middle"))
        out.append(text(cx, top + ph + 28, LABELS[c], 16, INK, "middle"))
    out.append(f'<line x1="{left}" x2="{W - right}" y1="{top + ph}" y2="{top + ph}" stroke="{MUTED}" stroke-width="1"/>')
    out.append(text(left + group / 2, top + ph + 56, "no file", 13, MUTED, "middle"))
    lx = W - right - 260
    for j, m in enumerate(MODELS):
        out.append(f'<rect x="{lx + j * 130}" y="{top - 62}" width="14" height="14" rx="3" fill="{COLORS[m]}"/>')
        out.append(text(lx + j * 130 + 22, top - 50, m.capitalize(), 15))
    out.append("</svg>")
    return "\n".join(out)


def l0_chart(by) -> str:
    rows = []
    l0 = [r for m in MODELS for r in by[(m, "L0")]]
    for rule, name in RULE_NAMES.items():
        rs = [r for r in l0 if rule in r["rules"]]
        k = sum(r["rules"][rule] for r in rs)
        rows.append((k / len(rs), k, len(rs), rule, name))
    rows.sort(key=lambda t: (-t[0], int(t[3][1:])))
    W = 1200
    left, right, top, rowh = 380, 120, 120, 38
    H = top + rowh * len(rows) + 60
    pw = W - left - right
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
           text(40, 48, "With no AGENTS.md, which rules did the agent follow anyway?", 26, weight="bold"),
           text(40, 80, "Sonnet + Haiku, 12 runs without a rules file. Share of runs where the rule applied and was followed.", 16, MUTED)]
    for v in (0, 50, 100):
        x = left + pw * v / 100
        out.append(f'<line x1="{x}" x2="{x}" y1="{top - 10}" y2="{top + rowh * len(rows)}" stroke="{GRID}" stroke-width="1"/>')
        out.append(text(x, top + rowh * len(rows) + 24, f"{v}%", 14, MUTED, "middle"))
    for i, (share, k, n, rule, name) in enumerate(rows):
        y = top + i * rowh
        out.append(text(left - 14, y + 20, name, 16, INK, "end"))
        w = max(pw * share, 0)
        if w > 0:
            out.append(f'<rect x="{left}" y="{y + 6}" width="{w}" height="20" rx="4" fill="#2a78d6"/>')
        out.append(text(left + w + 10, y + 21, f"{k}/{n}", 14, INK))
    out.append(f'<line x1="{left}" x2="{left}" y1="{top - 10}" y2="{top + rowh * len(rows)}" stroke="{MUTED}" stroke-width="1"/>')
    out.append("</svg>")
    return "\n".join(out)


def cover(by) -> str:
    W, H = 1400, 600
    mono = "Courier New, Courier, monospace"
    card = "Menlo, Monaco, monospace"

    def rate(c):
        rs = [r for m in MODELS for r in by[(m, c)]]
        return sum(r["rules_followed"] for r in rs), sum(r["rules_applicable"] for r in rs)

    def tokens(c):
        rs = [r for m in MODELS for r in by[(m, c)]]
        return sum(r["usage"]["input_tokens"] for r in rs) / len(rs)

    t12 = tokens("L12")
    rows = []
    for c, label in (("L0", "none    "), ("L12", "12 lines"), ("L40", "40 lines"), ("L200_mid", "200 mid "),
                     ("L200_end", "200 end ")):
        k, n = rate(c)
        rows.append((label, f"{100 * k / n:.0f}%", "" if c in ("L0", "L12") else f"+{100 * (tokens(c) / t12 - 1):.0f}% tokens", c))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
           '<rect x="800" y="40" width="560" height="250" rx="18" fill="#17211d"/>',
           text(830, 88, "&gt;&gt;&gt; key rules followed", 21, "#7fc79a", family=card)]
    for i, (label, p, extra, c) in enumerate(rows):
        y = 128 + i * 34
        color = "#f2817a" if c == "L0" else "#8ee0a6"
        out.append(text(830, y, label, 21, "#e8efe9", family=card))
        out.append(text(990, y, p, 21, color, family=card))
        out.append(text(1080, y, extra, 21, "#f2c14e", family=card))
    out += [text(40, 330, "Does a Longer", 66, family=mono),
            text(140, 420, "AGENTS.md Help?", 66, family=mono),
            text(52, 540, "0, 12, 40 and 200 lines · 72 runs · hidden tests", 30, family=mono),
            "</svg>"]
    return "\n".join(out)


def main() -> None:
    out = Path(sys.argv[1])
    _, by = load()
    (out / "cover-1400x600.svg").write_text(cover(by))
    (out / "compliance-by-length.svg").write_text(compliance_chart(by))
    (out / "rules-without-file.svg").write_text(l0_chart(by))
    print("wrote 3 SVGs to", out)


if __name__ == "__main__":
    main()
