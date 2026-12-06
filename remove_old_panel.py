from pathlib import Path
import re

p = Path("index.html")
s = p.read_text(encoding="utf-8-sig")

s, n = re.subn(
    r'\s*<aside id="channelPanel"[^>]*>.*?</aside>',
    '',
    s,
    count=1,
    flags=re.S
)

if n != 1:
    raise SystemExit("Eski kanal paneli bulunamadi; dosya degistirilmedi.")

p.write_text(s, encoding="utf-8")
print("Eski panel kaldirildi. Yeni panel tek kaldi.")
