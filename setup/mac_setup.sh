#!/bin/bash
# Minik Yuvalar Mac kurulumu.
#   bash setup/mac_setup.sh --check   → sadece kontrol eder, hiçbir şey kurmaz
#   bash setup/mac_setup.sh           → kontrol eder, eksik olanları tek tek SORARAK kurar
# [CHANGED] artık önce kontrol ediyor; kurulu olan hiçbir şeye dokunmuyor, eksikler için onay istiyor
cd "$(dirname "$0")/.."
CHECK_ONLY=0; [ "$1" = "--check" ] && CHECK_ONLY=1
export PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.homebrew/bin:$PATH"
ok()   { printf "  ✅ %-14s %s\n" "$1" "$2"; }
miss() { printf "  ❌ %-14s %s\n" "$1" "$2"; MISSING+=("$1"); }
MISSING=()

echo "== Kontrol =="
command -v brew >/dev/null && ok Homebrew "$(brew --version | head -1)" || miss Homebrew "yok"
PY=""
for c in python3.13 python3.12 python3.11 python3.10 python3; do
  if command -v $c >/dev/null && $c -c 'import sys; exit(0 if sys.version_info >= (3,10) else 1)' 2>/dev/null; then PY=$(command -v $c); break; fi
done
[ -n "$PY" ] && ok Python "$($PY --version) ($PY)" || miss python "3.10 veya üstü yok (sistemdeki: $(python3 --version 2>&1))"
command -v node >/dev/null && ok Node "$(node --version)" || miss node "yok"
command -v ffmpeg >/dev/null && ok ffmpeg "$(ffmpeg -version | head -1 | cut -d' ' -f3)" || miss ffmpeg "yok"
{ [ -f /opt/homebrew/lib/libcairo.2.dylib ] || [ -f /usr/local/lib/libcairo.2.dylib ] || [ -f "$HOME/.homebrew/lib/libcairo.2.dylib" ]; } && ok cairo "var" || miss cairo "yok (yazı katmanı için gerekli)"
command -v gh >/dev/null && ok "GitHub CLI" "$(gh --version | head -1)" || miss gh "yok"
[ -d "/Applications/Google Chrome.app" ] && ok Chrome "var" || miss Chrome "yok (render için gerekli, google.com/chrome'dan elle kur)"
ls "$HOME/Library/Fonts"/Poppins-Bold.ttf >/dev/null 2>&1 && ok Poppins "var" || miss Poppins "yazı tipi yok"
[ -x "$HOME/minik-env/bin/python" ] && ok "Python ortamı" "~/minik-env" || miss minik-env "Python paket ortamı yok"
[ -d engine/node_modules/playwright-core ] && ok playwright "var" || miss playwright "render kütüphanesi yok"
pmset -g sched 2>/dev/null | grep -qi "wakepoweron\|wake" && ok "Gece uyanma" "ayarlı" || miss pmset "Mac'in 01:55'te uyanma ayarı yok"

[ ${#MISSING[@]} -eq 0 ] && { echo; echo "Her şey hazır."; exit 0; }
[ $CHECK_ONLY = 1 ] && { echo; echo "Eksikler: ${MISSING[*]}"; echo "Kurmak için: bash setup/mac_setup.sh"; exit 0; }

ask() { read -r -p "  → $1 kurulsun mu? [e/h] " a; [ "$a" = "e" ] || [ "$a" = "E" ]; }
echo; echo "== Eksikler (her biri için sorulacak) =="
for m in "${MISSING[@]}"; do
  case $m in
    Homebrew) echo "  Homebrew için: https://brew.sh adresindeki tek satırlık komutu çalıştır, sonra bu scripti tekrar başlat."; exit 1 ;;
    python)   ask "Python 3.12 (Homebrew)" && brew install python@3.12 && PY=$(brew --prefix)/bin/python3.12 ;;
    node)     ask "Node.js (Homebrew)" && brew install node ;;
    ffmpeg)   ask "ffmpeg (Homebrew)" && brew install ffmpeg ;;
    cairo)    ask "cairo (Homebrew)" && brew install cairo ;;
    gh)       ask "GitHub CLI (Homebrew)" && brew install gh ;;
    Chrome)   echo "  Chrome'u google.com/chrome adresinden kur, sonra scripti tekrar çalıştır." ;;
    Poppins)  ask "Poppins yazı tipi (~/Library/Fonts)" && for w in Bold SemiBold; do curl -sfL -o "$HOME/Library/Fonts/Poppins-$w.ttf" "https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-$w.ttf"; done ;;
    minik-env) ask "Python paket ortamı (~/minik-env, sadece bu proje için)" && "$PY" -m venv "$HOME/minik-env" && "$HOME/minik-env/bin/pip" install -q --upgrade pip && "$HOME/minik-env/bin/pip" install -q -r pipeline/requirements.txt ;;
    playwright) ask "render kütüphanesi (engine/node_modules)" && (cd engine && npm install --no-audit --no-fund --silent) ;;
    pmset)    ask "Mac'in her gece 01:55'te uyanması (şifre sorulur)" && sudo pmset repeat wakeorpoweron MTWRFSU 01:55:00 ;;
  esac
done
echo; echo "Son durum:"; bash "$0" --check
