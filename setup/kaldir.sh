#!/bin/bash
# Minik Yuvalar otomasyonunu bu Mac'ten kaldırır. Her adım için onay ister.
#   bash setup/kaldir.sh
cd "$(dirname "$0")/.."
export PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.homebrew/bin:$PATH"
ask() { read -r -p "→ $1 [e/h] " a; [ "$a" = "e" ] || [ "$a" = "E" ]; }
RUNNER="${RUNNER_DIR:-$HOME/actions-runner}"

if [ -d "$RUNNER" ] && ask "Runner (Mac'in GitHub için çalışması) durdurulup kaldırılsın mı?"; then
  (cd "$RUNNER" && ./svc.sh stop; ./svc.sh uninstall)
  TOKEN=$(gh api -X POST repos/icmenyunus/minik-yuvalar/actions/runners/remove-token --jq .token 2>/dev/null)
  if [ -n "$TOKEN" ]; then (cd "$RUNNER" && ./config.sh remove --token "$TOKEN"); else
    echo "  GitHub kaydını silmek için: repo → Settings → Actions → Runners → Mac'in yanındaki ⋯ → Remove runner"; fi
  ask "  $RUNNER klasörü de silinsin mi?" && rm -rf "$RUNNER"
fi
ask "Mac'in her gece 01:55'te uyanma ayarı kaldırılsın mı? (şifre sorulur)" && sudo pmset repeat cancel
ask "Python paket ortamı (~/minik-env) silinsin mi?" && rm -rf "$HOME/minik-env"
ask "Render kütüphanesi (engine/node_modules) silinsin mi?" && rm -rf engine/node_modules
echo "Homebrew ile kurulan araçlar (python, node, ffmpeg, cairo, gh) başka işlerde de kullanılabileceği için silinmedi."
echo "Tamam."
