from pathlib import Path

html_path = Path("index.html")
css_path = Path("css/style.css")
js_path = Path("js/main.js")

for p in (html_path, css_path, js_path):
    if not p.exists():
        raise SystemExit("Dosya bulunamadi: " + str(p))

html = html_path.read_text(encoding="utf-8-sig")
css = css_path.read_text(encoding="utf-8-sig")
js = js_path.read_text(encoding="utf-8-sig")

# Kanal paneli
panel = """
<aside id="channelSidePanel" class="tv-channel-panel" aria-hidden="true">
    <header class="tv-panel-header">
        <div>
            <span class="tv-panel-label">CANLI YAYIN</span>
            <h2>Kanallar</h2>
        </div>
        <span class="tv-panel-help">OK Seç &nbsp; · &nbsp; Geri Kapat</span>
    </header>
    <div id="channelSideList" class="tv-channel-list"></div>
</aside>
"""

if 'id="channelSidePanel"' not in html:
    anchor = '<div class="toast" id="toast"></div>'
    if anchor not in html:
        raise SystemExit("HTML panel ekleme noktasi bulunamadi.")
    html = html.replace(anchor, panel + "\n" + anchor, 1)

# Logo kullanan kanal kartları ve şeffaf panel tasarımı
css += """
/* TV CHANNEL PANEL */
#screen-player { position: relative; overflow: hidden; }
#channelSidePanel.tv-channel-panel {
    position: absolute;
    z-index: 100;
    top: 0;
    right: 0;
    width: min(570px, 58vw);
    height: 100%;
    box-sizing: border-box;
    padding: 30px 28px;
    display: flex;
    flex-direction: column;
    color: #fff;
    background: rgba(15, 20, 32, .34);
    -webkit-backdrop-filter: blur(24px) saturate(150%);
    backdrop-filter: blur(24px) saturate(150%);
    border-left: 1px solid rgba(255,255,255,.18);
    box-shadow: -15px 0 50px rgba(0,0,0,.16);
    transform: translateX(105%);
    opacity: 0;
    visibility: hidden;
    transition: transform .32s ease, opacity .25s ease, visibility .32s;
}
#channelSidePanel.tv-channel-panel.open {
    transform: translateX(0);
    opacity: 1;
    visibility: visible;
}
.tv-panel-header {
    display: flex;
    align-items: end;
    justify-content: space-between;
    padding-bottom: 22px;
    border-bottom: 1px solid rgba(255,255,255,.18);
}
.tv-panel-label {
    display: block;
    color: #ff5555;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 7px;
}
.tv-panel-header h2 {
    margin: 0;
    color: white;
    font-size: 29px;
    font-weight: 750;
}
.tv-panel-help { color: rgba(255,255,255,.72); font-size: 11px; }
.tv-channel-list {
    overflow-y: auto;
    flex: 1;
    min-height: 0;
    padding: 18px 5px 10px 0;
    scrollbar-width: thin;
    scrollbar-color: rgba(255,255,255,.35) transparent;
}
.tv-channel-item {
    display: flex;
    align-items: center;
    width: 100%;
    min-height: 72px;
    box-sizing: border-box;
    gap: 14px;
    margin: 0 0 8px;
    padding: 10px 14px;
    border: 1px solid rgba(255,255,255,.10);
    border-radius: 13px;
    background: rgba(255,255,255,.075);
    color: white;
    text-align: left;
    cursor: pointer;
}
.tv-channel-item.selected {
    background: rgba(220,38,38,.30);
    border-color: rgba(255,105,105,.9);
    box-shadow: inset 4px 0 #f04444;
}
.tv-channel-number {
    width: 25px;
    flex: 0 0 25px;
    color: rgba(255,255,255,.65);
    font-size: 12px;
    text-align: center;
}
.tv-channel-logo {
    width: 48px;
    height: 48px;
    flex: 0 0 48px;
    object-fit: contain;
    padding: 5px;
    box-sizing: border-box;
    border-radius: 10px;
    background: rgba(255,255,255,.92);
}
.tv-channel-fallback {
    display: none;
    width: 48px;
    height: 48px;
    flex: 0 0 48px;
    align-items: center;
    justify-content: center;
    border-radius: 10px;
    background: rgba(255,255,255,.16);
    color: white;
    font-size: 19px;
    font-weight: 800;
}
.tv-channel-info { min-width: 0; flex: 1; }
.tv-channel-name {
    display: block;
    overflow: hidden;
    color: white;
    font-size: 15px;
    font-weight: 700;
    text-overflow: ellipsis;
    white-space: nowrap;
}
.tv-channel-group {
    display: block;
    margin-top: 5px;
    color: rgba(255,255,255,.65);
    font-size: 11px;
}
@media(max-width:700px) {
    #channelSidePanel.tv-channel-panel { width: 92vw; padding: 22px 16px; }
    .tv-panel-header h2 { font-size: 24px; }
}
"""

# Panel fonksiyonları
functions = r"""
var tvPanelIndex = 0;

function renderChannelSidePanel() {
    var container = document.getElementById('channelSideList');
    if (!container) return;

    var channels = state.zapList && state.zapList.length
        ? state.zapList
        : (state.channels || []);

    container.innerHTML = '';

    if (!channels.length) {
        container.textContent = 'Kanal bulunamadi';
        return;
    }

    var current = channels.indexOf(state.nowPlaying);
    tvPanelIndex = current >= 0 ? current : 0;

    channels.forEach(function(ch, index) {
        var button = document.createElement('button');
        button.type = 'button';
        button.className = 'tv-channel-item' + (index === tvPanelIndex ? ' selected' : '');

        var number = document.createElement('span');
        number.className = 'tv-channel-number';
        number.textContent = String(index + 1).padStart(2, '0');

        var logo = document.createElement('img');
        logo.className = 'tv-channel-logo';
        logo.alt = '';
        logo.loading = 'eager';

        var fallback = document.createElement('span');
        fallback.className = 'tv-channel-fallback';
        fallback.textContent = (ch.name || 'TV').trim().substring(0, 2).toLocaleUpperCase('tr-TR');

        logo.onerror = function() {
            logo.style.display = 'none';
            fallback.style.display = 'flex';
        };

        if (ch.logo) {
            logo.src = ch.logo;
        } else {
            logo.style.display = 'none';
            fallback.style.display = 'flex';
        }

        var info = document.createElement('span');
        info.className = 'tv-channel-info';

        var name = document.createElement('span');
        name.className = 'tv-channel-name';
        name.textContent = ch.name || 'TV Kanalı';

        var group = document.createElement('span');
        group.className = 'tv-channel-group';
        group.textContent = ch.group || 'Canlı yayın';

        info.appendChild(name);
        info.appendChild(group);

        button.appendChild(number);
        button.appendChild(logo);
        button.appendChild(fallback);
        button.appendChild(info);

        button.addEventListener('click', function() {
            tvPanelIndex = index;
            closeChannelPanel();
            playChannel(ch, state.zapContext);
        });

        container.appendChild(button);
    });

    updateTvPanelSelection();
}

function updateTvPanelSelection() {
    var items = document.querySelectorAll('.tv-channel-item');
    items.forEach(function(item, index) {
        item.classList.toggle('selected', index === tvPanelIndex);
    });
    var selected = items[tvPanelIndex];
    if (selected) selected.scrollIntoView({ block: 'nearest' });
}

function openChannelPanel() {
    renderChannelSidePanel();
    var panel = document.getElementById('channelSidePanel');
    if (panel) {
        panel.classList.add('open');
        panel.setAttribute('aria-hidden', 'false');
    }
}

function closeChannelPanel() {
    var panel = document.getElementById('channelSidePanel');
    if (panel) {
        panel.classList.remove('open');
        panel.setAttribute('aria-hidden', 'true');
    }
}

function moveTvPanel(delta) {
    var channels = state.zapList && state.zapList.length
        ? state.zapList
        : (state.channels || []);
    if (!channels.length) return;
    tvPanelIndex = (tvPanelIndex + delta + channels.length) % channels.length;
    updateTvPanelSelection();
}

function chooseTvPanelChannel() {
    var channels = state.zapList && state.zapList.length
        ? state.zapList
        : (state.channels || []);
    if (!channels[tvPanelIndex]) return;
    var channel = channels[tvPanelIndex];
    closeChannelPanel();
    playChannel(channel, state.zapContext);
}
"""

if 'function renderChannelSidePanel()' not in js:
    anchor = 'function showOverlay() {'
    if anchor not in js:
        raise SystemExit("main.js icinde fonksiyon noktasi bulunamadi.")
    js = js.replace(anchor, functions + "\n" + anchor, 1)

# Kumanda tuşlarını panel açıkken yönlendir
if 'TV_PANEL_REMOTE_KEYS' not in js:
    listener = r"""
    // TV_PANEL_REMOTE_KEYS
    document.addEventListener('keydown', function(event) {
        var screen = document.getElementById('screen-player');
        if (!screen || !screen.classList.contains('active')) return;

        var panel = document.getElementById('channelSidePanel');
        var opened = panel && panel.classList.contains('open');
        var key = event.keyCode;

        if (opened) {
            if (key === 38) {
                event.preventDefault(); event.stopImmediatePropagation();
                moveTvPanel(-1);
            } else if (key === 40) {
                event.preventDefault(); event.stopImmediatePropagation();
                moveTvPanel(1);
            } else if (key === 13) {
                event.preventDefault(); event.stopImmediatePropagation();
                chooseTvPanelChannel();
            } else if (key === 10009 || key === 27 || key === 8) {
                event.preventDefault(); event.stopImmediatePropagation();
                closeChannelPanel();
            }
        } else if (key === 13) {
            event.preventDefault(); event.stopImmediatePropagation();
            openChannelPanel();
        }
    }, true);
"""
    anchor = "    document.addEventListener('keydown', function (event) {"
    if anchor not in js:
        raise SystemExit("Kumanda tus dinleyicisi bulunamadi.")
    js = js.replace(anchor, listener + "\n" + anchor, 1)

html_path.write_text(html, encoding="utf-8")
css_path.write_text(css, encoding="utf-8")
js_path.write_text(js, encoding="utf-8")
print("Tamamlandi: Kanal logolari, yedek bas harfleri ve saydam panel eklendi.")
