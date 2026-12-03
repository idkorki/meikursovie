"""Точечные исправления пп. 1-12 в PREKMEX.docx (решение пользователя) -> _base_fixed.docx.

Правятся только текстовые узлы w:t / m:t в конкретных абзацах; формулы и оформление не трогаются.
Раздел с недописанным выбором муфты (от «Выбор стандартной компенсирующей муфты» до конца) удаляется —
вместо него report.py дописывает разделы 13-17.
"""
import copy
import shutil
import zipfile
from lxml import etree

import os
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', 'исходные', '1км', 'PREKMEX.docx')
DST = os.path.join(HERE, 'base_PREKMEX_fixed.docx')
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
M = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'

# (индекс элемента body, старый текст узла, новый текст узла)
EDITS = [
    (41, '43', '55'), (41, ',87', ',94'),
    (55, '475,87', '466,82'), (55, '=37,24=28', '=37,24 → 38'),
    (63, '- число витков червяка', '- передаточное число червячной передачи'),
    (64, ' = 10000 ', ' = 16000 '),
    (95, '=143,6', '=143,8'),
    (99, ' = 10 ', ' = 10 (стандартное значение для m = 6,3)'), (99, 'мм', ''),
    (108, '9+0,06⋅36', '9,4+0,06⋅36'), (108, '⋅6,3=70,31', '⋅6,3=72,83'),
    (109, 'С учетом выхода шлифовального круга: b₁ = 70,31 + 3·6,3 = 89,21 мм. ',
     'С учетом выхода шлифовального круга: b₁ = 72,83 + 3·6,3 = 91,73 мм '
     '(C₁ = 9,4 и C₂ = 0,06 — по табл. 9.8 интерполяцией между x = −1 и x = −0,5 для x = −0,78). '),
    (110, 'Принимаем b₁ = 90 мм.', 'Принимаем b₁ = 95 мм.'),
    (145, '=221,8', '=220,9'),
    (146, ' = 221,8 МПа ', ' = 220,9 МПа '),
    (147, '=221,8⋅', '=220,9⋅'), (147, '2,5', '2,2'), (147, '=350,7', '=327,6'),
    (155, '=60⋅52,78⋅10000⋅0,78=2,47⋅', '=60⋅52,78⋅16000⋅0,52=2,63⋅'),
    (156, '2,47⋅', '2,63⋅'),
    (158, '=23,4', '=22,2'),
    (159, ' = 23,4 МПа ', ' = 22,2 МПа '),
    (160, '=23,4⋅2,5=58,5', '=22,2⋅2,2=48,8'),
]

# новые абзацы: (вставить после элемента с индексом, текст)
INSERTS = [
    (127, 'Фактическая мощность на валу червяка P₁ = 3,25 кВт превышает номинальную мощность '
          'двигателя 3,0 кВт на (3,25 − 3,0)/3,0·100 % = 8 %. При переменной нагрузке (блок '
          'нагружения) допускаемая перегрузка асинхронных двигателей составляет 10…12 % '
          '(Дмитриева, гл. 7), поэтому двигатель АИР112МА6 оставляем.'),
    (147, 'Здесь Tmax/Tном = 2,2 — отношение максимального момента к номинальному для '
          'двигателя АИР112МА6 (табл. А1 учебника Дмитриевой).'),
    (168, 'Оребрение корпуса предусмотрено учебником (Дмитриева, с. 104) как основной способ '
          'отвода избыточного тепла: оно увеличивает охлаждаемую поверхность на 30…40 % без '
          'изменения межосевого расстояния.'),
]


def main():
    z = zipfile.ZipFile(SRC)
    x = etree.fromstring(z.read('word/document.xml'))
    body = x.find(W + 'body')
    els = list(body)
    for i, old, new in EDITS:
        nodes = [t for t in els[i].iter(W + 't', M + 't') if t.text == old]
        if not nodes:
            raise SystemExit(f'не найден узел {old!r} в элементе {i}')
        nodes[0].text = new
    # вставки — копия абзаца-образца с одним прогоном
    sample = els[168]
    for i, text in sorted(INSERTS, reverse=True):
        p = etree.SubElement(body, W + 'p')
        body.remove(p)
        ppr = sample.find(W + 'pPr')
        if ppr is not None:
            p.append(copy.deepcopy(ppr))
        r = etree.SubElement(p, W + 'r')
        rpr = sample.find('.//' + W + 'r/' + W + 'rPr')
        if rpr is not None:
            r.append(copy.deepcopy(rpr))
        t = etree.SubElement(r, W + 't')
        t.text = text
        t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        els[i].addnext(p)
    # удаление пустых абзацев после теплового расчета и раздела муфты (до sectPr)
    els = list(body)
    start = next(k for k, e in enumerate(els)
                 if ''.join(t.text or '' for t in e.iter(W + 't')) == 'Тепловой режим удовлетворительный.')
    for e in els[start + 1:]:
        if e.tag != W + 'sectPr':
            body.remove(e)
    data = etree.tostring(x, xml_declaration=True, encoding='UTF-8', standalone=True)
    with zipfile.ZipFile(DST, 'w', zipfile.ZIP_DEFLATED) as out:
        for item in z.infolist():
            out.writestr(item, data if item.filename == 'word/document.xml' else z.read(item.filename))
    print(DST)


if __name__ == '__main__':
    main()
