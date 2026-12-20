"""Builds the header and project card SVGs in light and dark versions."""
from pathlib import Path

A = Path(__file__).resolve().parent.parent / "assets"
THEMES = {
    "light": dict(bg="#ffffff", fg="#0f172a", mute="#475569", line="#e2e8f0", accent="#0d9488", chip="#f1f5f9"),
    "dark": dict(bg="#0d1117", fg="#e6edf3", mute="#9aa4b2", line="#30363d", accent="#2dd4bf", chip="#161b22"),
}
FONT = "font-family=\"'Segoe UI', Helvetica, Arial, sans-serif\""


def header(t):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="230" viewBox="0 0 1200 230">
  <rect width="1200" height="230" rx="18" fill="{t['bg']}" stroke="{t['line']}"/>
  <g stroke="{t['accent']}" stroke-opacity="0.18" stroke-width="2" fill="none">
    <path d="M760 190 C 840 120, 900 200, 980 130 S 1120 90, 1170 40"/>
    <path d="M760 205 C 850 140, 910 215, 990 150 S 1125 110, 1175 65"/>
  </g>
  <g fill="{t['accent']}" fill-opacity="0.55">
    <circle cx="980" cy="130" r="5"/><circle cx="1170" cy="40" r="5"/><circle cx="860" cy="150" r="4"/>
  </g>
  <rect x="60" y="62" width="6" height="104" rx="3" fill="{t['accent']}"/>
  <text x="90" y="108" {FONT} font-size="48" font-weight="700" fill="{t['fg']}">Poorav Rastogi</text>
  <text x="92" y="146" {FONT} font-size="22" fill="{t['mute']}">Final year B.Tech IT at JIIT Noida  ·  Ex-Software Developer Intern at Nxt Interactive</text>
  <text x="92" y="178" {FONT} font-size="18" fill="{t['accent']}">Backend systems  ·  reliable event processing  ·  scientific Python open source</text>
</svg>
"""


def card(t, title, lines, tags):
    body = "".join(
        f'<text x="28" y="{92 + 26 * i}" {FONT} font-size="17" fill="{t["mute"]}">{l}</text>' for i, l in enumerate(lines)
    )
    x, chips = 28, ""
    for tag in tags:
        w = 14 + 8.6 * len(tag)
        chips += (
            f'<rect x="{x}" y="186" width="{w:.0f}" height="30" rx="15" fill="{t["chip"]}" stroke="{t["line"]}"/>'
            f'<text x="{x + w / 2:.0f}" y="206" {FONT} font-size="14" text-anchor="middle" fill="{t["fg"]}">{tag}</text>'
        )
        x += w + 8
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="590" height="240" viewBox="0 0 590 240">
  <rect x="1" y="1" width="588" height="238" rx="16" fill="{t['bg']}" stroke="{t['line']}"/>
  <rect x="28" y="30" width="36" height="5" rx="2.5" fill="{t['accent']}"/>
  <text x="28" y="64" {FONT} font-size="24" font-weight="700" fill="{t['fg']}">{title}</text>
  {body}
  {chips}
</svg>
"""


CARDS = {
    "mandate": ("Mandate", ["A payment control plane for AI agents: a budget", "with rules instead of a card number, in front of", "PayPal, with a hash-chained audit trail."], ["TypeScript", "MCP", "PayPal API", "Claude"]),
    "shopsphere": ("ShopSphere", ["Fault-tolerant e-commerce platform: transactional", "outbox, idempotent consumers, retries, DLQs, and", "a fault-injection reliability dashboard."], ["JavaScript", "RabbitMQ", "Redis", "MongoDB"]),
    "vera": ("Vera++", ["Merchant AI assistant for the magicpin AI", "Challenge: composes WhatsApp messages and runs", "multi-turn conversations behind a 5-endpoint API."], ["Python", "FastAPI", "LLMs"]),
    "pricetracker": ("Price Tracker", ["Tracks a product's price and stock every 2 hours,", "keeps the history, and logs every scrape attempt,", "failures included."], ["TypeScript", "Supabase", "Scraping"]),
}

for name, t in THEMES.items():
    (A / f"header-{name}.svg").write_text(header(t), encoding="utf-8")
    for key, (title, lines, tags) in CARDS.items():
        (A / f"{key}-{name}.svg").write_text(card(t, title, lines, tags), encoding="utf-8")
print("ok")
