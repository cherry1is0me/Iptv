from pathlib import Path

p = Path("js/main.js")
s = p.read_text(encoding="utf-8-sig")

old = """    var selected = items[tvPanelIndex];
    if (selected) selected.scrollIntoView({ block: 'nearest' });"""

new = """    var selected = items[tvPanelIndex];
    var container = document.getElementById('channelSideList');

    if (selected && container) {
        var itemTop = selected.offsetTop;
        var itemBottom = itemTop + selected.offsetHeight;
        var viewTop = container.scrollTop;
        var viewBottom = viewTop + container.clientHeight;

        if (itemTop < viewTop) {
            container.scrollTop = itemTop;
        } else if (itemBottom > viewBottom) {
            container.scrollTop = itemBottom - container.clientHeight;
        }
    }"""

if old not in s:
    raise SystemExit("Liste kaydirma kodu bulunamadi.")

s = s.replace(old, new, 1)

old = """    closeChannelPanel();
    playChannel(channel, 'all');
}"""

new = """    closeChannelPanel();
    tvPanelIndex = channels.indexOf(channel);
    playChannel(channel, 'all');
}"""

if old not in s:
    raise SystemExit("Kanal secim kodu bulunamadi.")

s = s.replace(old, new, 1)

p.write_text(s, encoding="utf-8")

css = Path("css/style.css")
c = css.read_text(encoding="utf-8-sig")
c += """

/* Toast her zaman oynaticinin ustunde gorunsun */
#toast {
    position: fixed !important;
    z-index: 99999 !important;
    top: 50% !important;
    bottom: auto !important;
    left: 50% !important;
    transform: translate(-50%, 20px);
    opacity: 0;
    pointer-events: none;
    font-size: 22px;
    padding: 20px 34px;
    text-align: center;
}

#toast.visible {
    opacity: 1;
    transform: translate(-50%, 0);
}
"""
css.write_text(c, encoding="utf-8")

print("Liste kaymasi ve yayin mesaji duzeltildi.")
