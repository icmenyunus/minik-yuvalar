# Bulut makinesini hazırlar ve bölümü yerleştirir
set -e
mkdir -p ~/.fonts && cp ../minik2d/fonts/*.ttf ~/.fonts/ && fc-cache -f > /dev/null
which ffmpeg > /dev/null || (sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg > /dev/null)
pip install -q numpy scipy scikit-image pillow cairocffi playwright
npm install --silent three@0.170.0 && ln -sfn ../node_modules/three www/three
python bolum_sec.py "$1" && if [ -f bolum/$1/model.py ]; then python bolum/$1/model.py; fi
python ev.py
