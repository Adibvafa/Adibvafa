"""Build the animated project cards in this folder and point README.md at them: python cards/make_cards.py.

Bump VERSION on every change: GitHub's file CDN keeps serving a cached file at an unchanged path, so each version
gets new file names.
"""

import base64
import io
import re
import urllib.request
from pathlib import Path

from PIL import Image

VERSION = 5
ROOT = Path(__file__).resolve().parent.parent
FLUENT = "https://raw.githubusercontent.com/Tarikul-Islam-Anik/Animated-Fluent-Emojis/master/Emojis/"
FONT = "'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
CARDS = [
    ("bioreason", "BioReason", "dna.png", "NeurIPS 2025", "First reasoning model for biology"),
    ("bioreason-pro", "BioReason-Pro", FLUENT + "Objects/Microscope.png", "bioRxiv 2026",
     "Multimodal reasoning for proteins"),
    ("bioreason-pro-2", "BioReason-Pro 2", FLUENT + "Travel%20and%20places/Rocket.png", "NVIDIA 2026",
     "Next-gen protein function reasoning"),
    ("codontransformer", "CodonTransformer", "codontransformer.png", "Nature Communications",
     "#1 codon optimization tool"),
    ("medrax", "MedRAX", "medrax_logo.png", "ICML 2025", "AI agent for chest X-ray analysis"),
    ("memorilla", "Memorilla", FLUENT + "Animals/Gorilla.png", "Stanford 2026", "Memory as a modality for LLMs"),
]


def icon(src: str) -> str:
    """A 160 px PNG of the icon (its first frame), base64-encoded.

    Args:
        src: A file in the repo root or an image URL.

    Returns:
        The PNG's base64 text.
    """
    raw = urllib.request.urlopen(src).read() if src.startswith("http") else (ROOT / src).read_bytes()
    img = Image.open(io.BytesIO(raw)).convert("RGBA")
    img.thumbnail((160, 160))
    out = io.BytesIO()
    img.save(out, "PNG", optimize=True)
    return base64.b64encode(out.getvalue()).decode()


def card(title: str, src: str, venue: str, desc: str, delay: float) -> str:
    """One white card: fades up, draws its turquoise border, floats its icon.

    Args:
        title: Project name.
        src: Icon file or URL.
        venue: Text of the venue pill.
        desc: One-line description.
        delay: Seconds before the entrance animation starts.

    Returns:
        The SVG document.
    """
    pill = len(venue) * 8.4 + 28
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="340" height="232" viewBox="0 0 340 232">
<defs>
  <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#0D9488"/><stop offset="0.55" stop-color="#14B8A6"/><stop offset="1" stop-color="#22D3EE"/>
  </linearGradient>
  <filter id="s" x="-10%" y="-10%" width="120%" height="135%">
    <feDropShadow dx="0" dy="6" stdDeviation="7" flood-color="#0D9488" flood-opacity="0.22"/>
  </filter>
  <clipPath id="c"><rect x="8" y="8" width="324" height="212" rx="20"/></clipPath>
</defs>
<style>
  .card {{ animation: rise .9s cubic-bezier(.2,.8,.2,1) {delay}s both; }}
  @keyframes rise {{ from {{ opacity: 0; transform: translateY(18px); }} to {{ opacity: 1; transform: none; }} }}
  .border {{ stroke-dasharray: 1100; stroke-dashoffset: 1100; animation: draw 1.8s ease-out {delay + 0.3}s forwards; }}
  @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
  .logo {{ transform-box: fill-box; transform-origin: center; animation: float 3.4s ease-in-out {delay}s infinite; }}
  @keyframes float {{ 0%, 100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-5px); }} }}
  .shine {{ animation: shine 5s ease-in-out {delay + 1.5}s infinite; }}
  @keyframes shine {{ 0% {{ transform: translateX(-120px); }} 35%, 100% {{ transform: translateX(470px); }} }}
  .title {{ font: 700 26px {FONT}; fill: #0F3D3A; }}
  .pill {{ font: 700 12px {FONT}; fill: #FFFFFF; letter-spacing: .7px; }}
  .desc {{ font: 500 16px {FONT}; fill: #0F766E; }}
  .arrow {{ font: 700 17px {FONT}; fill: #14B8A6; }}
</style>
<g class="card">
  <rect x="8" y="8" width="324" height="212" rx="20" fill="#FFFFFF" filter="url(#s)"/>
  <g clip-path="url(#c)">
    <rect x="8" y="8" width="324" height="7" fill="url(#g)"/>
    <rect class="shine" x="0" y="8" width="60" height="212" fill="#FFFFFF" opacity="0.35" transform="skewX(-20)"/>
  </g>
  <rect class="border" x="8" y="8" width="324" height="212" rx="20" fill="none" stroke="url(#g)" stroke-width="2.5"/>
  <text class="arrow" x="310" y="38" text-anchor="middle">&#8599;</text>
  <image class="logo" x="141" y="36" width="58" height="58" href="data:image/png;base64,{icon(src)}"/>
  <text class="title" x="170" y="126" text-anchor="middle">{title}</text>
  <rect x="{170 - pill / 2:.1f}" y="137" width="{pill:.1f}" height="26" rx="13" fill="url(#g)"/>
  <text class="pill" x="170" y="150" text-anchor="middle" dominant-baseline="central">{venue.upper()}</text>
  <text class="desc" x="170" y="194" text-anchor="middle">{desc}</text>
</g>
</svg>
"""


def main() -> None:
    """Write every card's SVG under this version's name, drop the old ones and relink README.md."""
    readme = (ROOT / "README.md").read_text()
    for old in (ROOT / "cards").glob("*.svg"):
        old.unlink()
    for i, (slug, title, src, venue, desc) in enumerate(CARDS):
        name = f"{slug}-v{VERSION}.svg"
        (ROOT / "cards" / name).write_text(card(title, src, venue, desc, round(0.15 * i, 2)))
        readme = re.sub(rf'cards/{slug}(-v\d+)?\.svg(\?v=\d+)?"', f'cards/{name}"', readme)
    (ROOT / "README.md").write_text(readme)


if __name__ == "__main__":
    main()
