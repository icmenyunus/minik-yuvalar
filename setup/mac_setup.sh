#!/bin/bash
# One-time Mac setup for the Minik Yuvalar runner. Run from the repo folder:  bash setup/mac_setup.sh
set -e
command -v brew >/dev/null || { echo "Homebrew gerekli: https://brew.sh"; exit 1; }
brew install python@3.12 node ffmpeg cairo gh
[ -d "/Applications/Google Chrome.app" ] || { echo "Google Chrome kurulu olmalı (render için)"; exit 1; }
/opt/homebrew/bin/python3.12 -m venv "$HOME/minik-env"
"$HOME/minik-env/bin/pip" install -q --upgrade pip
"$HOME/minik-env/bin/pip" install -q -r pipeline/requirements.txt
mkdir -p "$HOME/Library/Fonts"
for w in Bold SemiBold; do
  [ -f "$HOME/Library/Fonts/Poppins-$w.ttf" ] || curl -sfL -o "$HOME/Library/Fonts/Poppins-$w.ttf" "https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-$w.ttf"
done
(cd engine && npm install --no-audit --no-fund --silent)
echo "Mac her gece 01:55'te uyansın (şifren sorulur):"
sudo pmset repeat wakeorpoweron MTWRFSU 01:55:00
echo "Kurulum tamam."
