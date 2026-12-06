from pathlib import Path
import re

files = [
    Path("index.html"),
    Path("css/style.css"),
    Path("js/main.js")
]

for p in files:
    if not p.exists():
        raise SystemExit("Dosya bulunamadi: " + str(p))
    s = p.read_text(encoding="utf-8-sig")

    # UTF-8 metnin yanlis kodlamayla okunmasindan olusan karakterleri onar
    fixed = []
    for line in s.splitlines(keepends=True):
        if any(x in line for x in ("Ã", "Ä", "Å", "â€", "Â")):
            try:
                line = line.encode("cp1252").decode("utf-8")
            except (UnicodeEncodeError, UnicodeDecodeError):
                pass
        fixed.append(line)
    s = "".join(fixed)

    if p.name == "index.html":
        s = re.sub(
            r'<meta charset=["\'][^"\']+["\']',
            '<meta charset="UTF-8"',
            s,
            count=1,
            flags=re.I
        )

    if p.name == "style.css":
        s += """
/* TRANSPARENT GLASS CHANNEL PANEL */
#screen-player {
    isolation: isolate;
    overflow: hidden;
}
#videoPlayer {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: contain;
    z-index: 0;
}
#playerOverlay {
    z-index: 2;
}
#channelSidePanel {
    z-index: 20 !important;
    background: rgba(12, 16, 27, 0.28) !important;
    background-image: linear-gradient(
        110deg,
        rgba(15, 20, 32, 0.22),
        rgba(15, 20, 32, 0.48)
    ) !important;
    backdrop-filter: blur(22px) saturate(145%) !important;
    -webkit-backdrop-filter: blur(22px) saturate(145%) !important;
    border-left: 1px solid rgba(255,255,255,.20) !important;
    box-shadow: -20px 0 60px rgba(0,0,0,.18) !important;
}
#channelSidePanel .channel-side-item {
    background: rgba(255,255,255,.055) !important;
    border: 1px solid rgba(255,255,255,.10) !important;
}
#channelSidePanel .channel-side-item.selected {
    background: rgba(220,38,38,.32) !important;
    border: 1px solid rgba(255,100,100,.85) !important;
    box-shadow: inset 4px 0 #ff4545, 0 0 22px rgba(220,38,38,.16) !important;
}
#channelSidePanel .channel-category {
    background: rgba(255,255,255,.055) !important;
    border: 1px solid rgba(255,255,255,.10) !important;
}
#channelSidePanel .channel-category.active {
    background: rgba(220,38,38,.30) !important;
    border-color: rgba(255,100,100,.75) !important;
}
"""
    p.write_text(s, encoding="utf-8")

# Kaybolmus soru isaretli temel oynatici yazilarini duzelt
p = Path("index.html")
s = p.read_text(encoding="utf-8")
s = s.replace("? Oynat / Duraklat", "Oynat / Duraklat")
s = s.replace("? Ses", "Ses -")
s = s.replace("+ Ses", "Ses +")
s = s.replace(">Favorite<", ">Favoriler<")
p.write_text(s, encoding="utf-8")

print("GUNCELLENDI: Cam efekti, saydam panel ve UTF-8 duzenlemesi uygulandi.")
