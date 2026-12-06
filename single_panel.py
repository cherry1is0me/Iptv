from pathlib import Path

p = Path("js/main.js")
s = p.read_text(encoding="utf-8-sig")

# Eski panel fonksiyonlarini kaldir
start = s.find("var channelPanelOpen = false;")
end = s.find("var tvPanelIndex = 0;", start)

if start == -1 or end == -1:
    raise SystemExit("Panel kodu bulunamadi. Dosya degistirilmedi.")

s = s[:start] + s[end:]

# Geri tusu yeni paneli kontrol etsin
s = s.replace(
    "if (channelPanelOpen) { closeChannelPanel(); return; }",
    "if (document.getElementById('channelSidePanel') && document.getElementById('channelSidePanel').classList.contains('open')) { closeChannelPanel(); return; }"
)

# Eski kumanda dinleyicisinin panel kontrolunu etkisizlestir
s = s.replace(
    "if (channelPanelOpen) {",
    "if (document.getElementById('channelSidePanel') && document.getElementById('channelSidePanel').classList.contains('open')) { return; }"
)

# Eski panel degiskenine kalan referanslari temizle
s = s.replace(
    "if (!channelPanelOpen) overlay.classList.remove('visible');",
    "if (!document.getElementById('channelSidePanel') || !document.getElementById('channelSidePanel').classList.contains('open')) overlay.classList.remove('visible');"
)

p.write_text(s, encoding="utf-8")
print("Eski panel kaldirildi.")
