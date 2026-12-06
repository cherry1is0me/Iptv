from pathlib import Path

p = Path("css/style.css")
s = p.read_text(encoding="utf-8-sig")

s += """

/* Kanal listesini tekrar gorunur yap */
#channelSidePanel {
    overflow: hidden !important;
}

#channelSideList {
    display: flex !important;
    flex-direction: column !important;
    flex: 1 1 auto !important;
    width: 100% !important;
    min-height: 0 !important;
    height: calc(100vh - 150px) !important;
    overflow-y: auto !important;
    overflow-x: hidden !important;
    visibility: visible !important;
    opacity: 1 !important;
    padding: 12px 28px 24px !important;
    gap: 10px !important;
}

#channelSideList .tv-channel-item {
    display: flex !important;
    flex: 0 0 76px !important;
    width: 100% !important;
    min-height: 76px !important;
    visibility: visible !important;
    opacity: 1 !important;
}
"""

p.write_text(s, encoding="utf-8")
print("Kanal listesi gorunurlugu duzeltildi.")
