from pathlib import Path

p = Path("index.html")
s = p.read_text(encoding="utf-8-sig")

s = s.replace("OK: Seç · Geri: Kapat", "OK: Sec - Geri: Kapat")
s = s.replace("KANALLAR", "KANALLAR")
s = s.replace("? ? Gezin ? OK Se? ? Geri Kapat", "Yukari / Asagi: Gezin - OK: Sec - Geri: Kapat")

p.write_text(s, encoding="utf-8")
print("HTML UTF-8 olarak kaydedildi.")
