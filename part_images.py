import base64
import html

BRAND_COLORS = {
    "NVIDIA": ("#76b900", "#111b05"),
    "AMD": ("#ed1c24", "#1f0809"),
    "Intel": ("#0071c5", "#061626"),
    "ASUS": ("#38bdf8", "#0c192c"),
    "MSI": ("#f43f5e", "#1f0910"),
    "Gigabyte": ("#f97316", "#1f1006"),
    "ASRock": ("#22d3ee", "#071c21"),
    "Corsair": ("#eab308", "#1e1905"),
    "G.Skill": ("#a855f7", "#190a29"),
    "Kingston": ("#ef4444", "#210808"),
    "Crucial": ("#3b82f6", "#08142b"),
    "Samsung": ("#60a5fa", "#09172e"),
    "Western Digital": ("#cbd5e1", "#141923"),
    "Seagate": ("#10b981", "#061f17"),
    "Noctua": ("#d97706", "#211406"),
    "Arctic": ("#38bdf8", "#081a29"),
    "DeepCool": ("#14b8a6", "#061f1c"),
    "Thermalright": ("#f59e0b", "#211705"),
    "Lian Li": ("#e2e8f0", "#141821"),
    "NZXT": ("#c084fc", "#190d26"),
    "HYTE": ("#fb7185", "#240a10"),
    "Seasonic": ("#fbbf24", "#211905"),
    "Sapphire": ("#0ea5e9", "#071824"),
    "XFX": ("#94a3b8", "#12161f"),
    "Cooler Master": ("#a855f7", "#180a26"),
    "LG": ("#ec4899", "#240917"),
    "Keychron": ("#f97316", "#211005"),
    "Logitech": ("#06b6d4", "#061b21"),
    "Thermal Grizzly": ("#f43f5e", "#21090e")
}

def get_component_image_uri(brand, sub_type, model, price_text, stock):
    accent, bg_tint = BRAND_COLORS.get(brand, ("#38bdf8", "#0f172a"))
    safe_brand = html.escape(str(brand).upper())
    safe_type = html.escape(str(sub_type).upper())
    safe_stock = html.escape(str(stock).upper())
    stock_color = "#22c55e" if stock == "In Stock" else "#ef4444"

    words = str(model).split()
    line1 = html.escape(" ".join(words[:5]))
    line2 = html.escape(" ".join(words[5:10]))
    safe_price = html.escape(str(price_text))

    svg = f"""<svg xmlns="http://w3.org" width="800" height="420" viewBox="0 0 800 420">
      <defs>
        <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#090d16"/>
          <stop offset="55%" stop-color="{bg_tint}"/>
          <stop offset="100%" stop-color="#0b1120"/>
        </linearGradient>
      </defs>
      <rect width="800" height="420" rx="22" fill="url(#bg)" stroke="{accent}" stroke-width="3"/>
      <circle cx="690" cy="95" r="110" fill="{accent}" fill-opacity="0.08"/>
      <circle cx="110" cy="340" r="90" fill="{accent}" fill-opacity="0.06"/>
      <rect x="36" y="34" width="175" height="36" rx="18" fill="{accent}" fill-opacity="0.18" stroke="{accent}" stroke-width="1.5"/>
      <text x="123" y="57" font-family="Segoe UI, Arial, sans-serif" font-size="15" font-weight="700" fill="{accent}" text-anchor="middle">{safe_brand}</text>
      <rect x="225" y="34" width="210" height="36" rx="18" fill="#1e293b" stroke="#475569" stroke-width="1.5"/>
      <text x="330" y="57" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="600" fill="#e2e8f0" text-anchor="middle">{safe_type}</text>
      <rect x="595" y="34" width="168" height="36" rx="18" fill="{stock_color}" fill-opacity="0.18" stroke="{stock_color}" stroke-width="1.5"/>
      <text x="679" y="57" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="700" fill="{stock_color}" text-anchor="middle">{safe_stock}</text>
      <text x="40" y="155" font-family="Segoe UI, Arial, sans-serif" font-size="30" font-weight="800" fill="#f8fafc">{line1}</text>
      <text x="40" y="198" font-family="Segoe UI, Arial, sans-serif" font-size="26" font-weight="700" fill="#cbd5e1">{line2}</text>
      <line x1="40" y1="245" x2="760" y2="245" stroke="#334155" stroke-width="1.5"/>
      <text x="40" y="295" font-family="Segoe UI, Arial, sans-serif" font-size="16" font-weight="600" fill="#94a3b8">VERIFIED HARDWARE LISTING</text>
      <text x="40" y="345" font-family="Segoe UI, Arial, sans-serif" font-size="42" font-weight="800" fill="{accent}">{safe_price}</text>
      <text x="760" y="345" font-family="Segoe UI, Arial, sans-serif" font-size="16" font-weight="700" fill="#64748b" text-anchor="end">SILICONDOCK TELEMETRY</text>
    </svg>"""
    encoded = base64.b64encode(svg.encode("utf-8")).decode("utf-8")
    return f"data:image/svg+xml;base64,{encoded}"
