"""Draws the README's repository structure picture, in a light and a dark version.

The README shows repo-structure.svg in GitHub's light theme and repo-structure-dark.svg in
its dark theme, so the picture is easy to read for everyone.

A file tree drawn as SVG, with file and folder icons from the Material Icon Theme (MIT licence,
in logos/material/). The icons are embedded, so the picture is a single self-contained file.

    python docs/diagrams/repo_structure.py
"""
import base64
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ICONS = HERE / "logos" / "material"
IMAGES = HERE.parent / "images"

# Colour names used in TREE; each theme gives them a value. Light matches GitHub's light theme,
# dark matches GitHub's dark theme.
GREEN, BLUE, ORANGE, GREY = "green", "blue", "orange", "grey"
THEMES = {
    "repo-structure.svg": {
        "bg": "#ffffff", "border": "#D0D7DE", "ink": "#1F2328", "muted": "#57606A", "line": "#D0D7DE",
        GREEN: "#2E7D32", BLUE: "#1A73E8", ORANGE: "#C2610C", GREY: "#6B7280",
        "band:scenarios/": "#E8F0FE", "band:results/": "#FFF4E8",
    },
    "repo-structure-dark.svg": {
        "bg": "#0D1117", "border": "#30363D", "ink": "#E6EDF3", "muted": "#9198A1", "line": "#3D444D",
        GREEN: "#3FB950", BLUE: "#58A6FF", ORANGE: "#F0883E", GREY: "#9198A1",
        "band:scenarios/": "#132339", "band:results/": "#2B1D10",
    },
}
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"

# (depth, name, comment, icon file in logos/material, colour of folder names)
TREE = [
    (0, "multi-source-mcp-benchmark/", "", "git", GREY),
    (1, "tools/", "", "folder-tools", GREEN),
    (2, "run_agent.py", "runs a local Ollama model on one case", "python", GREEN),
    (2, "grade.py", "scores an answer with the judge model", "python", GREEN),
    (2, "calibrate.py", "tests a judge on answers of known quality", "python", GREEN),
    (2, "mcp_probe.py", "lists or calls a tool inside the sandbox", "python", GREEN),
    (2, "plot_results.py", "draws the result charts", "python", GREEN),
    (1, "scenarios/", "the three cases", "folder-examples", BLUE),
    (2, "ledger-drift/", "seller payouts that do not add up", "folder-examples", BLUE),
    (2, "signal-check/", "a speed claim that was not tested fairly", "folder-examples", BLUE),
    (2, "root-cause/", "an outage with a misleading cause (every case has the files below)", "folder-examples", BLUE),
    (3, "brief.md", "the task given to the agent", "markdown", BLUE),
    (3, "mcp-servers.json", "the tools the agent may use", "json", BLUE),
    (3, "environment/", "sandbox settings and the evidence files", "folder-environment", BLUE),
    (3, "solution/", "data generator and correct answer, never shown to the agent", "folder-secure", BLUE),
    (3, "evaluation/", "scored facts, wrong conclusions, judge test answers", "folder-review", BLUE),
    (1, "docker/", "", "folder-docker", GREY),
    (2, "base.Dockerfile", "the sandbox image, with the tools built in", "docker", GREY),
    (1, "results/", "", "folder-database", ORANGE),
    (2, "runs/", "each agent's answer and record of its tool calls", "folder-log", ORANGE),
    (2, "grades/", "the judge's score for each answer", "folder-target", ORANGE),
    (2, "calibration/", "judge test logs", "folder-config", ORANGE),
    (2, "trial.json", "all results in one file, used for the charts", "json", ORANGE),
    (1, "tests/", "automatic tests, including the sandbox checks", "folder-test", GREY),
    (1, "docs/", "", "folder-docs", GREY),
    (2, "diagrams/", "the script that draws this picture, and its icons", "folder-scripts", GREY),
    (2, "images/", "diagrams, charts and terminal recordings", "folder-images", GREY),
    (1, ".github/workflows/", "tests and CodeQL on every push", "folder-gh-workflows", GREY),
    (1, "Makefile", "short commands: make up, make down, make test", "makefile", GREY),
    (1, "pyproject.toml", "package and test settings", "toml", GREY),
    (1, "README.md", "", "readme", GREY),
    (1, "SECURITY.md", "how to report a vulnerability", "lock", GREY),
    (1, "LICENSE", "MIT", "certificate", GREY),
]

# tinted bands (colours in THEMES) behind these folders and everything inside them
BANDS = ["scenarios/", "results/"]

ROW, INDENT, ICON, PAD = 30, 26, 20, 24
TOP = 22
COMMENT_X = 380
WIDTH = 960


def icon(name: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode((ICONS / f"{name}.svg").read_bytes()).decode()


def last_child_flags() -> list[bool]:
    """For each row, whether it is the last child of its parent (for drawing elbows and lines)."""
    flags = []
    for i, (d, *_rest) in enumerate(TREE):
        last = True
        for d2, *_ in TREE[i + 1:]:
            if d2 < d:
                break
            if d2 == d:
                last = False
                break
        flags.append(last)
    return flags


def build(t: dict) -> str:
    last = last_child_flags()
    height = TOP + len(TREE) * ROW + PAD
    out = [(f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
           f'viewBox="0 0 {WIDTH} {height}" role="img" aria-label="Repository structure">'),
           (f'<rect x="0.75" y="0.75" width="{WIDTH - 1.5}" height="{height - 1.5}" rx="12" '
           f'fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>')]

    for folder_name in BANDS:
        start = next(i for i, r in enumerate(TREE) if r[1] == folder_name)
        end = start
        while end + 1 < len(TREE) and TREE[end + 1][0] > TREE[start][0]:
            end += 1
        x = PAD + TREE[start][0] * INDENT - 8
        out.append(f'<rect x="{x}" y="{TOP + start * ROW + 1}" width="{WIDTH - x - 14}" '
                   f'height="{(end - start + 1) * ROW - 2}" rx="8" fill="{t["band:" + folder_name]}"/>')

    open_levels: list[int] = []  # depths whose vertical line continues below the current row
    for i, (d, name, comment, icon_name, colour) in enumerate(TREE):
        y = TOP + i * ROW
        mid = y + ROW / 2
        if d > 0:
            for lvl in open_levels:
                if lvl < d:
                    x = PAD + (lvl - 1) * INDENT + 10
                    out.append(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y + ROW}" stroke="{t["line"]}" stroke-width="1.5"/>')
            x = PAD + (d - 1) * INDENT + 10
            out.append(f'<path d="M{x} {y} V{mid if last[i] else y + ROW} M{x} {mid} H{x + 12}" '
                       f'fill="none" stroke="{t["line"]}" stroke-width="1.5"/>')
        open_levels = [lvl for lvl in open_levels if lvl < d] + ([d] if not last[i] and d > 0 else [])

        ix = PAD + d * INDENT
        out.append(f'<image x="{ix}" y="{mid - ICON / 2}" width="{ICON}" height="{ICON}" '
                   f'preserveAspectRatio="xMidYMid meet" href="{icon(icon_name)}"/>')
        is_dir = name.endswith("/")
        weight = "700" if is_dir or d == 0 else "500"
        fill = t[colour] if is_dir and d > 0 else t["ink"]
        size = 15 if d == 0 else 13.5
        out.append(f'<text x="{ix + ICON + 8}" y="{mid + 4.5}" font-family="{MONO}" font-size="{size}" '
                   f'font-weight="{weight}" fill="{fill}">{escape(name)}</text>')
        if comment:
            out.append(f'<text x="{COMMENT_X}" y="{mid + 4.5}" font-family="{SANS}" font-size="13" '
                       f'fill="{t["muted"]}">{escape(comment)}</text>')
    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    for name, theme in THEMES.items():
        (IMAGES / name).write_text(build(theme))
        print(f"wrote {IMAGES / name}")
