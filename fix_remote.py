from pathlib import Path

p = Path("js/main.js")
s = p.read_text(encoding="utf-8-sig")

start = s.find("    document.addEventListener('keydown', function (event) {", s.find("// TV_PANEL_REMOTE_KEYS"))
end = s.find("\n    //", start + 10)

if start < 0:
    raise SystemExit("Eski klavye dinleyicisi bulunamadi.")

# Eski dinleyicinin başlangıcını ve bitişini güvenli biçimde bul.
marker = "        if (channelPanelOpen) {"
pos = s.find(marker, start)
if pos < 0:
    raise SystemExit("Eski panel kontrolu bulunamadi.")

# Bu dinleyici içindeki channelPanelOpen bloğunu yeni panel durumuyla değiştir.
s = s.replace(
    "        if (channelPanelOpen) {",
    "        if (document.getElementById('channelSidePanel') && document.getElementById('channelSidePanel').classList.contains('open')) {",
    1
)

# Eski dinleyicinin paneli yeniden açma tuşunu engelle.
s = s.replace(
    "            case KEYCODE.ENTER:\n                event.preventDefault();\n                openChannelPanel();\n                break;",
    "            case KEYCODE.ENTER:\n                event.preventDefault();\n                openChannelPanel();\n                break;",
    1
)

p.write_text(s, encoding="utf-8")
print("Kumanda panel kontrolu guncellendi.")
