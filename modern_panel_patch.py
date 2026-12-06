from pathlib import Path
import re

root = Path(".")
html_file = root / "index.html"
css_file = root / "css" / "style.css"
js_file = root / "js" / "main.js"

for f in (html_file, css_file, js_file):
    if not f.exists():
        raise SystemExit("Dosya bulunamadi: " + str(f))
    backup = f.with_name(f.name + ".before-modern-panel")
    if not backup.exists():
        backup.write_bytes(f.read_bytes())

html = html_file.read_text(encoding="utf-8-sig")
css = css_file.read_text(encoding="utf-8-sig")
js = js_file.read_text(encoding="utf-8-sig")

panel = """
    <aside id="channelSidePanel" class="channel-side-panel" aria-hidden="true">
        <div class="channel-panel-top">
            <div>
                <div class="channel-panel-eyebrow">CANLI TV</div>
                <div class="channel-panel-title">Kanallar</div>
            </div>
            <div class="channel-panel-hint">OK Seç <span>•</span> Geri Kapat</div>
        </div>
        <div class="channel-panel-content">
            <div id="channelSideList" class="channel-side-list"></div>
            <div class="channel-panel-categories">
                <div class="channel-category-heading">Kategoriler</div>
                <div class="channel-category active">Tüm Kanallar</div>
                <div class="channel-category">Favorilerim</div>
                <div class="channel-category">Ulusal</div>
                <div class="channel-category">Haber</div>
                <div class="channel-category">Spor</div>
                <div class="channel-category">Sinema</div>
                <div class="channel-category">Belgesel</div>
                <div class="channel-category">Çocuk</div>
                <div class="channel-category">Yaşam</div>
            </div>
        </div>
    </aside>
"""

if 'id="channelSidePanel"' not in html:
    anchor = '<div class="toast" id="toast"></div>'
    if anchor not in html:
        raise SystemExit("HTML panel ekleme noktasi bulunamadi. Dosyalar degistirilmedi.")
    html = html.replace(anchor, panel + "\n    " + anchor, 1)

css += """

/* Modern TV channel panel */
.channel-side-panel {
    position: absolute;
    z-index: 50;
    top: 0;
    right: 0;
    width: min(760px, 78vw);
    height: 100%;
    box-sizing: border-box;
    padding: 34px 30px;
    color: #fff;
    background: linear-gradient(110deg, rgba(13,17,27,.94), rgba(17,23,36,.98));
    border-left: 1px solid rgba(255,255,255,.12);
    backdrop-filter: blur(24px);
    -webkit-backdrop-filter: blur(24px);
    transform: translateX(105%);
    opacity: 0;
    visibility: hidden;
    transition: transform .32s cubic-bezier(.2,.8,.2,1), opacity .25s ease, visibility .32s;
    display: flex;
    flex-direction: column;
    font-family: Arial, sans-serif;
}
.channel-side-panel.open {
    transform: translateX(0);
    opacity: 1;
    visibility: visible;
}
.channel-panel-top {
    display: flex;
    justify-content: space-between;
    align-items: end;
    padding-bottom: 24px;
    border-bottom: 1px solid rgba(255,255,255,.12);
}
.channel-panel-eyebrow {
    color: #ef4444;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 3px;
    margin-bottom: 7px;
}
.channel-panel-title {
    font-size: 30px;
    font-weight: 750;
    letter-spacing: -.7px;
}
.channel-panel-hint {
    color: #aeb7c8;
    font-size: 12px;
    padding-bottom: 5px;
}
.channel-panel-hint span { padding: 0 6px; color: #ef4444; }
.channel-panel-content {
    display: grid;
    grid-template-columns: minmax(0, 1fr) 190px;
    gap: 22px;
    min-height: 0;
    flex: 1;
    padding-top: 20px;
}
.channel-side-list {
    overflow-y: auto;
    min-height: 0;
    padding-right: 8px;
    scrollbar-width: thin;
    scrollbar-color: #596273 transparent;
}
.channel-side-item {
    width: 100%;
    min-height: 68px;
    display: flex;
    align-items: center;
    gap: 15px;
    padding: 10px 14px;
    margin-bottom: 7px;
    border: 1px solid transparent;
    border-radius: 13px;
    background: rgba(255,255,255,.045);
    color: #fff;
    text-align: left;
    box-sizing: border-box;
    cursor: pointer;
}
.channel-side-item.selected {
    background: linear-gradient(100deg, rgba(220,38,38,.30), rgba(255,255,255,.09));
    border-color: rgba(248,76,76,.85);
    box-shadow: inset 3px 0 #ef4444, 0 5px 22px rgba(0,0,0,.18);
}
.channel-side-item:focus { outline: 2px solid #fff; outline-offset: 2px; }
.channel-side-number {
    width: 24px;
    color: #9da8ba;
    font-size: 12px;
    text-align: center;
}
.channel-side-logo {
    width: 43px;
    height: 43px;
    flex: 0 0 43px;
    object-fit: contain;
    border-radius: 9px;
    background: rgba(255,255,255,.09);
    padding: 5px;
    box-sizing: border-box;
}
.channel-side-name {
    font-size: 15px;
    font-weight: 650;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}
.channel-side-group {
    display: block;
    margin-top: 4px;
    color: #aab4c5;
    font-size: 11px;
}
.channel-category-heading {
    color: #929db0;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.5px;
    margin: 5px 0 14px;
    text-transform: uppercase;
}
.channel-category {
    padding: 13px 14px;
    margin-bottom: 7px;
    color: #c4ccda;
    background: rgba(255,255,255,.045);
    border: 1px solid transparent;
    border-radius: 10px;
    font-size: 13px;
}
.channel-category.active {
    color: white;
    background: rgba(239,68,68,.17);
    border-color: rgba(239,68,68,.5);
}
@media (max-width: 700px) {
    .channel-side-panel { width: 100%; padding: 22px 16px; }
    .channel-panel-content { grid-template-columns: minmax(0,1fr) 125px; gap: 10px; }
    .channel-category { padding: 11px 8px; font-size: 11px; }
    .channel-panel-title { font-size: 24px; }
    .channel-panel-hint { font-size: 10px; }
}
"""

functions = r"""
var channelPanelIndex = 0;

function renderChannelSidePanel() {
    var listEl = document.getElementById('channelSideList');
    if (!listEl) return;

    var list = state.zapList || state.channels || [];
    listEl.innerHTML = '';

    if (!list.length) {
        listEl.textContent = 'Kanal bulunamadı';
        return;
    }

    var currentIndex = list.indexOf(state.nowPlaying);
    channelPanelIndex = currentIndex >= 0 ? currentIndex : 0;

    list.forEach(function(ch, index) {
        var item = document.createElement('button');
        item.type = 'button';
        item.className = 'channel-side-item' + (index === channelPanelIndex ? ' selected' : '');
        item.dataset.index = index;

        var number = document.createElement('span');
        number.className = 'channel-side-number';
        number.textContent = String(index + 1).padStart(2, '0');

        var logo = document.createElement('img');
        logo.className = 'channel-side-logo';
        logo.alt = '';
        logo.src = ch.logo || '';
        logo.onerror = function() { this.style.visibility = 'hidden'; };

        var info = document.createElement('span');
        info.style.minWidth = '0';
        var name = document.createElement('span');
        name.className = 'channel-side-name';
        name.textContent = ch.name || 'İsimsiz kanal';

        var group = document.createElement('span');
        group.className = 'channel-side-group';
        group.textContent = ch.group || 'Canlı yayın';

        info.appendChild(name);
        info.appendChild(group);
        item.appendChild(number);
        item.appendChild(logo);
        item.appendChild(info);

        item.addEventListener('click', function() {
            channelPanelIndex = index;
            playChannel(ch, state.zapContext);
            closeChannelPanel();
        });
        listEl.appendChild(item);
    });

    updateChannelPanelSelection();
}

function updateChannelPanelSelection() {
    var items = document.querySelectorAll('.channel-side-item');
    items.forEach(function(item, index) {
        item.classList.toggle('selected', index === channelPanelIndex);
        if (index === channelPanelIndex) {
            item.scrollIntoView({ block: 'nearest' });
        }
    });
}

function openChannelPanel() {
    var panel = document.getElementById('channelSidePanel');
    if (!panel) return;
    renderChannelSidePanel();
    panel.classList.add('open');
    panel.setAttribute('aria-hidden', 'false');
    var overlay = document.getElementById('playerOverlay');
    if (overlay) overlay.classList.remove('visible');
}

function closeChannelPanel() {
    var panel = document.getElementById('channelSidePanel');
    if (!panel) return;
    panel.classList.remove('open');
    panel.setAttribute('aria-hidden', 'true');
}

function moveChannelPanel(delta) {
    var list = state.zapList || state.channels || [];
    if (!list.length) return;
    channelPanelIndex = (channelPanelIndex + delta + list.length) % list.length;
    updateChannelPanelSelection();
}

function selectChannelPanel() {
    var list = state.zapList || state.channels || [];
    if (!list.length || !list[channelPanelIndex]) return;
    var selected = list[channelPanelIndex];
    closeChannelPanel();
    playChannel(selected, state.zapContext);
}
"""

if 'function openChannelPanel()' not in js:
    anchor = 'function showOverlay() {'
    if anchor not in js:
        raise SystemExit("JavaScript fonksiyon ekleme noktasi bulunamadi. Dosyalar degistirilmedi.")
    js = js.replace(anchor, functions + "\n" + anchor, 1)

# Capture remote keys before the old navigation handler receives them.
if 'MODERN_CHANNEL_PANEL_KEYS' not in js:
    key_handler = r"""
    // MODERN_CHANNEL_PANEL_KEYS
    document.addEventListener('keydown', function(event) {
        var player = document.getElementById('screen-player');
        if (!player || !player.classList.contains('active')) return;

        var panel = document.getElementById('channelSidePanel');
        var isOpen = panel && panel.classList.contains('open');
        var code = event.keyCode;

        if (isOpen) {
            if (code === 38 || code === 427) {
                event.preventDefault(); event.stopImmediatePropagation();
                moveChannelPanel(-1); return;
            }
            if (code === 40 || code === 428) {
                event.preventDefault(); event.stopImmediatePropagation();
                moveChannelPanel(1); return;
            }
            if (code === 13) {
                event.preventDefault(); event.stopImmediatePropagation();
                selectChannelPanel(); return;
            }
            if (code === 10009 || code === 27 || code === 8) {
                event.preventDefault(); event.stopImmediatePropagation();
                closeChannelPanel(); return;
            }
            if (code === 37 || code === 39) {
                event.preventDefault(); event.stopImmediatePropagation(); return;
            }
        } else {
            if (code === 13) {
                event.preventDefault(); event.stopImmediatePropagation();
                openChannelPanel(); return;
            }
            if (code === 37) {
                event.preventDefault(); event.stopImmediatePropagation();
                zapChannel(-1); return;
            }
            if (code === 39) {
                event.preventDefault(); event.stopImmediatePropagation();
                zapChannel(1); return;
            }
        }
    }, true);
"""
    anchor = "    document.addEventListener('keydown', function (event) {"
    if anchor not in js:
        raise SystemExit("Kumanda tus dinleyicisi bulunamadi. Dosyalar degistirilmedi.")
    js = js.replace(anchor, key_handler + "\n" + anchor, 1)

html_file.write_text(html, encoding="utf-8")
css_file.write_text(css, encoding="utf-8")
js_file.write_text(js, encoding="utf-8")
print("TAMAMLANDI: Modern kanal paneli eklendi.")
