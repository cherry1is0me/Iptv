from pathlib import Path

p = Path("css/style.css")
s = p.read_text(encoding="utf-8-sig")

s += """

/* Tam alan kaplayan TV kanal paneli */
.tv-channel-panel {
    top: 0 !important;
    bottom: 0 !important;
    height: 100vh !important;
    max-height: 100vh !important;
    display: flex;
    flex-direction: column;
    box-sizing: border-box;
}

.tv-panel-header {
    flex: 0 0 auto;
    padding: 28px 36px !important;
}

.tv-channel-list {
    flex: 1 1 auto;
    min-height: 0;
    max-height: none !important;
    overflow-y: auto;
    overflow-x: hidden;
    padding: 12px 28px 24px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    scrollbar-width: none;
}

.tv-channel-list::-webkit-scrollbar {
    display: none;
}

.tv-channel-item {
    flex: 0 0 calc((100vh - 190px) / 5);
    min-height: 90px;
    height: auto;
    max-height: 145px;
    box-sizing: border-box;
    padding: 12px 24px;
}

.tv-channel-logo,
.tv-channel-fallback {
    width: 64px;
    height: 64px;
    min-width: 64px;
    object-fit: contain;
}

.tv-channel-name {
    font-size: clamp(18px, 2vw, 25px);
}

.tv-channel-number {
    font-size: 21px;
}
"""

p.write_text(s, encoding="utf-8")
print("Panel tam ekran alanina uyarlandi.")
