from pathlib import Path
import re

hp = Path("index.html")
jp = Path("js/main.js")

html = hp.read_text(encoding="utf-8-sig")
js = jp.read_text(encoding="utf-8-sig")

# Eski panel kopyalarini kaldir
html = re.sub(
    r'<aside\b[^>]*id=["\']channelSidePanel["\'][^>]*>.*?</aside>',
    '',
    html,
    flags=re.I | re.S
)

# Tek ve temiz panel ekle
panel = """
<aside id="channelSidePanel" class="tv-channel-panel" aria-hidden="true">
    <header class="tv-panel-header">
        <div>
            <span class="tv-panel-label">CANLI YAYIN</span>
            <h2>Kanallar</h2>
        </div>
        <span class="tv-panel-help">OK: Seç · Geri: Kapat</span>
    </header>
    <div id="channelSideList" class="tv-channel-list"></div>
</aside>
"""
anchor = '<div class="toast" id="toast"></div>'
if anchor not in html:
    raise SystemExit("Toast alani bulunamadi.")
html = html.replace(anchor, panel + "\n" + anchor, 1)

# Kanal listesini tum playlistten al
new_function = r"""
function renderChannelSidePanel() {
    var container = document.getElementById('channelSideList');
    if (!container) return;

    var channels = state.channels || [];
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
            playChannel(ch, 'all');
        });

        container.appendChild(button);
    });

    updateTvPanelSelection();
}
"""

js, count = re.subn(
    r'function renderChannelSidePanel\(\)\s*\{.*?(?=function updateTvPanelSelection\(\))',
    new_function + "\n",
    js,
    count=1,
    flags=re.S
)

if count != 1:
    raise SystemExit("Kanal paneli fonksiyonu bulunamadi. Dosyalar kaydedilmedi.")

# Kumanda secimi de tum kanallarda calissin
js = js.replace(
    "var channels = state.zapList && state.zapList.length\n        ? state.zapList\n        : (state.channels || []);",
    "var channels = state.channels || [];"
)

hp.write_text(html, encoding="utf-8")
jp.write_text(js, encoding="utf-8")

print("Tamamlandi: Tek panel ve tum kanallar etkin.")
