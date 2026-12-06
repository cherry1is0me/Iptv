from pathlib import Path
import re

hp = Path("index.html")
jp = Path("js/main.js")

html = Path("index.html.bak").read_text(encoding="utf-8-sig")
js = Path("js/main.js.bak").read_text(encoding="utf-8-sig")

# Donate butonunu kaldır
html, n = re.subn(r'\s*<button class="rail-icon" id="navDonate".*?</button>', '', html, count=1, flags=re.S)
assert n == 1, "Donate butonu bulunamadı"

# Ana ekrana tüm kanallar için alan ekle
old = '<div class="tile-row" id="favoritesRow"></div>'
assert old in html
html = html.replace(old, old + '\n<div class="channel-grid" id="homeChannels"></div>', 1)

# Donate referanslarını kaldır
js = js.replace("        if (document.getElementById('screen-donate').classList.contains('active')) return 2;\n", "")
js = js.replace("        document.getElementById('navDonate').classList.toggle('active', id === 'screen-donate');\n", "")
js = js.replace("        } else if (id === 'screen-donate') {\n            Focus.setZone('iconRail', 2, 0);\n", "")
js = js.replace("    document.getElementById('navDonate').addEventListener('click', function () { switchToScreen('screen-donate'); });\n", "")
js = js.replace("            return [[document.getElementById('navHome')], [document.getElementById('navCategories')], [document.getElementById('navDonate')], [document.getElementById('navSettings')]];",
                "            return [[document.getElementById('navHome')], [document.getElementById('navCategories')], [document.getElementById('navSettings')]];")
js = js.replace("            } else if (document.getElementById('screen-donate').classList.contains('active')) {\n                // no focusable content on the donate screen besides the rail\n", "")
js = js.replace("        if (document.getElementById('screen-donate').classList.contains('active')) { switchToScreen('screen-grid'); return; }\n", "")

# Kategori ve ayarlar için doğru sol menü satırları
js = js.replace("return 3;", "return 2;", 1)

# Ana ekran odağı
js = js.replace(
    "Focus.setZone(visibleFavorites().length ? 'favoritesRow' : 'iconRail', 0, 0);",
    "Focus.setZone(state.channels.length ? 'homeChannels' : 'iconRail', 0, 0);"
)
js = js.replace(
    "} else if (visibleFavorites().length) {\n                Focus.setZone('favoritesRow', 0, 0);",
    "} else if (state.channels.length) {\n                Focus.setZone('homeChannels', 0, 0);"
)

# Tüm kanalları ana ekrana çiz
marker = """    Focus.zones.favoritesRow = {
        getMatrix: function () { return [Array.prototype.slice.call(document.querySelectorAll('#favoritesRow .channel-tile'))]; }
    };"""

assert marker in js, "Favori odak alanı bulunamadı"

addition = marker + """

    function renderHomeChannels() {
        var grid = document.getElementById('homeChannels');
        grid.innerHTML = '';
        state.channels.forEach(function (ch) {
            grid.appendChild(buildChannelTile(ch, function () { playChannel(ch, 'all'); }));
        });
    }

    Focus.zones.homeChannels = {
        getMatrix: function () {
            return rowsByLayout(Array.prototype.slice.call(document.querySelectorAll('#homeChannels .channel-tile')));
        }
    };"""

js = js.replace(marker, addition, 1)

# Her kanal yenilemesinde ana listeyi de güncelle
marker = """    function renderFavoritesRow() {
        var row = document.getElementById('favoritesRow');"""
assert marker in js
js = js.replace(marker, """    function renderFavoritesRow() {
        renderHomeChannels();
        var row = document.getElementById('favoritesRow');""", 1)

# Kanal değiştirme tuşları tüm kanal listesini kullansın
old = "state.zapList = context === 'favorites' ? visibleFavorites() : (state.categories[state.activeCategoryIndex] || { channels: [] }).channels;"
assert old in js
js = js.replace(old, "state.zapList = context === 'favorites' ? visibleFavorites() : (context === 'all' ? state.channels : (state.categories[state.activeCategoryIndex] || { channels: [] }).channels);", 1)

# Eski donate ekranı kontrolü kalmasın
assert "navDonate" not in js
assert "screen-donate" not in js

hp.write_text(html, encoding="utf-8")
jp.write_text(js, encoding="utf-8")

print("BASARILI: Kanallar ana ekrana eklendi, Donate kaldırıldı.")

