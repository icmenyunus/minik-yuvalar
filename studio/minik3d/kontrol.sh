# bash kontrol.sh <bolum> <t1,t2,...>  → kontrol.jpg (altyazı ve etiketlerle kareler); hata varsa yazar
cd "$(dirname "$0")" && python3 bolum_sec.py "$1" || exit 1
if [ -f "bolum/$1/model.py" ]; then python3 "bolum/$1/model.py" | tail -1 || exit 1; fi
for f in bolum/"$1"/*.js; do node --check --input-type=module < "$f" || { echo "SÖZDİZİMİ HATASI $f"; exit 1; }; done
node --check --input-type=module < www/scene.js || { echo "SAHNE SÖZDİZİMİ HATASI"; exit 1; }
python3 -c "import json;json.load(open('overlay.json'))" || exit 1
rm -f kontrol.jpg; python3 ev.py > /dev/null; o=$(mktemp -d); timeout 900 python3 render3d.py "$o" "$2" 2>&1 | grep -v "404\|BITTI" ; python3 compose.py "$o" stills "$2" kontrol.jpg && echo "kontrol.jpg hazır (soldan sağa, satır başı 6 kare): $2"
