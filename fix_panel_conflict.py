from pathlib import Path
import re

p = Path("js/main.js")
s = p.read_text(encoding="utf-8-sig")
Path("js/main.js.backup").write_text(s, encoding="utf-8")

start = s.find("var channelPanelOpen = false;")
end = s.find("var tvPanelIndex = 0;", start)

if start < 0 or end < 0:
    raise SystemExit("Eski panel kodu bulunamadi; dosya degistirilmedi.")

s = s[:start] + "var channelPanelOpen = false;\n\n" + s[end:]

s = s.replace(
    "if (channelPanelOpen) { closeChannelPanel(); return; }",
    "if (document.getElementById('channelSidePanel').classList.contains('open')) { closeChannelPanel(); return; }"
)

s = s.replace(
    "if (!channelPanelOpen) overlay.classList.remove('visible');",
    "if (!document.getElementById('channelSidePanel').classList.contains('open')) overlay.classList.remove('visible');"
)

p.write_text(s, encoding="utf-8")
print("Eski panel sistemi temizlendi.")
