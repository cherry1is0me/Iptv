from pathlib import Path
p = Path("js/main.js")
s = p.read_text(encoding="utf-8-sig")

old = """function chooseTvPanelChannel() {
    var channels = state.channels || [];
    if (!channels[tvPanelIndex]) return;
    var channel = channels[tvPanelIndex];
    closeChannelPanel();
    playChannel(channel, state.zapContext);
}"""

new = """function chooseTvPanelChannel() {
    var channels = state.channels || [];
    if (!channels[tvPanelIndex]) return;
    var channel = channels[tvPanelIndex];
    closeChannelPanel();
    playChannel(channel, 'all');
}"""

if old not in s:
    raise SystemExit("Fonksiyon bulunamadi; dosya degistirilmedi.")

p.write_text(s.replace(old, new, 1), encoding="utf-8")
print("Kanal secimi duzeltildi.")
