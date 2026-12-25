"""Fill template.html from site.json and write docs/index.html."""
import html, json, random, re
from pathlib import Path

here = Path(__file__).parent
s = json.loads((here / "site.json").read_text(encoding="utf-8"))
digits = re.sub(r"\D", "", s["phone"])
assert len(digits) == 10, "phone must have 10 digits"


def floor():
    """Plank floor drawing: every board is laid except one, which slides into place."""
    rnd = random.Random(11)
    tones = ["#c99a5f", "#c08f53", "#d1a56c", "#b98849", "#c6965a", "#d6ac75"]
    out, new = [], ""
    row_h, w = 50, 900
    for r in range(8):
        x = -rnd.randint(20, 260)
        while x < w:
            bw = rnd.randint(230, 400)
            y = r * row_h
            hole = r == 4 and x <= 330 < x + bw
            tone = "#e3bf8c" if hole else rnd.choice(tones)
            grain = "".join(
                f'<path d="M{x+rnd.randint(8,60)} {y+g+rnd.randint(-3,3)}q{bw//4} {rnd.randint(-7,7)} {bw//2} 0t{bw//4} {rnd.randint(-3,3)}"/>'
                for g in (13, 25, 37))
            board = (f'<rect x="{x}" y="{y}" width="{bw-2}" height="{row_h-2}" fill="{tone}"/>'
                     f'<g fill="none" stroke="#7a5122" stroke-opacity=".28" stroke-width="1.4">{grain}</g>')
            if hole:
                out.append(f'<rect x="{x}" y="{y}" width="{bw-2}" height="{row_h-2}" fill="#3a2a18"/>'
                           f'<path d="M{x} {y+4}h{bw-2}" stroke="#1d140a" stroke-width="8"/>')
                new = f'<g class="new-board">{board}</g>'
            else:
                out.append(board)
            x += bw
    return ('<svg class="floor" viewBox="0 0 900 398" preserveAspectRatio="xMidYMid slice" role="img" '
            'aria-label="Drawing of a wood floor with one new board sliding into place">'
            + "".join(out) + new + "</svg>")


ld = {"@context": "https://schema.org", "@type": "HomeAndConstructionBusiness", "name": s["name"],
      "url": s["url"], "telephone": f"+1-{s['phone']}", "email": s["email"],
      "description": "Flooring repair in Crystal Lake and McHenry County, Illinois.",
      "areaServed": [f"{t}, IL" for t in s["towns"]]}

page = (here / "template.html").read_text(encoding="utf-8")
values = {
    "NAME": html.escape(s["name"]), "OWNER": html.escape(s["owner"]),
    "FIRST": html.escape(s["owner"].split()[0]),
    "PHONE": f"({digits[:3]}) {digits[3:6]}-{digits[6:]}", "TEL": "+1" + digits,
    "EMAIL": html.escape(s["email"]), "URL": s["url"], "FLOOR": floor(),
    "TOWNS": "".join(f"<li>{html.escape(t)}</li>" for t in s["towns"]),
    "TOWN_OPTIONS": "".join(f'<option value="{html.escape(t)}">' for t in s["towns"]),
    "LD": json.dumps(ld),
}
for k, v in values.items():
    page = page.replace("{{" + k + "}}", v)
assert "{{" not in page, "unfilled placeholder"
(here / "docs" / "index.html").write_text(page, encoding="utf-8", newline="\n")
(here / "docs" / ".nojekyll").write_text("")
print("built", len(page))
