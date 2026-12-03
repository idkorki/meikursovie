#!/bin/bash
# Полная пересборка 2км: расчёт -> эпюры -> эскизы А1 -> записка -> PDF -> ~/работы мэи/курсовые механика/2км
# (DST=<папка> - собрать в другую папку)
set -e
cd "$(dirname "$0")"
python3 calc.py >/dev/null
python3 figs.py
python3 drawing.py
python3 report.py
cd out
soffice --headless --convert-to pdf "Власов_прикладная_механика.docx" >/dev/null
DST="${DST:-../../../../2км}"
cp "Власов_прикладная_механика.docx" "Власов_прикладная_механика.pdf" \
   Эскиз_А1_чистовой.pdf Эскиз_А1_с_размерами.pdf Эскиз_А1_элементы.pdf Эскиз_А1_опоры_червяка.pdf "$DST/"
echo "готово: $(cd "$DST" && pwd)"
