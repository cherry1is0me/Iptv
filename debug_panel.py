from pathlib import Path

p = Path("js/main.js")
s = p.read_text(encoding="utf-8-sig")

old = "var channels = state.channels || [];\n    container.innerHTML = '';"

new = """var channels = state.channels || [];
    console.log('[TV PANEL] Kanal sayisi:', channels.length, 'Ilk kanal:', channels[0]);
    container.innerHTML = '';"""

if old not in s:
    raise SystemExit("Kod bulunamadi; dosya degistirilmedi.")

s = s.replace(old, new, 1)
p.write_text(s, encoding="utf-8")
print("Teshis eklendi.")
