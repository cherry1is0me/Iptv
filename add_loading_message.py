from pathlib import Path

p = Path("js/main.js")
s = p.read_text(encoding="utf-8-sig")

needle = """        var ch = state.nowPlaying;
        if (!ch) return;
"""

replacement = """        var ch = state.nowPlaying;
        if (!ch) return;

        showToast('Yayin deneniyor...');
"""

if needle not in s:
    raise SystemExit("startPlayback alani bulunamadi.")

s = s.replace(needle, replacement, 1)

needle2 = """        if (state.hls) {
            state.hls.destroy();
            state.hls = null;
        }
"""

replacement2 = """        if (state.hls) {
            state.hls.destroy();
            state.hls = null;
        }

        videoPlayer.addEventListener('playing', function () {
            var toast = document.getElementById('toast');
            if (toast) toast.classList.remove('visible');
        }, { once: true });
"""

if needle2 not in s:
    raise SystemExit("HLS alani bulunamadi.")

s = s.replace(needle2, replacement2, 1)
p.write_text(s, encoding="utf-8")
print("Yayin deneniyor mesaji eklendi.")
