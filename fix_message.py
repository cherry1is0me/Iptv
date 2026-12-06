from pathlib import Path

p = Path("js/main.js")
s = p.read_text(encoding="utf-8-sig")

s = s.replace("Yay?n a??lamad?. Ba?ka bir kanal deneyin.", "Yayın açılamadı. Başka bir kanal deneyin.")
p.write_text(s, encoding="utf-8")
print("Mesaj düzeltildi.")
