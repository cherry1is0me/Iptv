from pathlib import Path

p = Path("js/main.js")
s = p.read_text(encoding="utf-8-sig")

old = """        if (document.getElementById('channelSidePanel') && document.getElementById('channelSidePanel').classList.contains('open')) { return; }
            event.preventDefault();
            event.stopPropagation();

            if (key === KEYCODE.UP) moveChannelPanel(-1);
            else if (key === KEYCODE.DOWN) moveChannelPanel(1);
            else if (key === KEYCODE.ENTER) selectPanelChannel();
            else if (key === KEYCODE.BACK || key === KEYCODE.LEFT) closeChannelPanel();
            return;
        }
"""

new = """        var sidePanel = document.getElementById('channelSidePanel');
        if (sidePanel && sidePanel.classList.contains('open')) return;

"""

if old not in s:
    raise SystemExit("Hedef kod bulunamadi; dosya degistirilmedi.")

s = s.replace(old, new, 1)
p.write_text(s, encoding="utf-8")
print("Kumanda kodu duzeltildi.")
