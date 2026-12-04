"""Пример плана операций в формате Word — ВСЕ пациенты, врачи и диагнозы вымышленные.
Повторяет структуру настоящего плана (таблица из 11 колонок, строки-заголовки залов), чтобы проверять программу.
Запуск: python3 make_sample.py пример-плана.docx (только стандартная библиотека)."""
import sys, zipfile
from xml.sax.saxutils import escape

HDR = ['№', 'Ф.И.О.\n№ и/б', 'Возраст', 'Дата\nгоспит.', 'Вид оплаты', '№\nпалаты/отделение', 'Диагноз',
       'Название операции', 'ЭТН/м/а\nВремя операции', 'Операционная бригада\n(хирург/ассистенты)', 'Анестезиолог']
ADULT = [
    ('1я операционная – 2 смены (операционное время с 8:30 до 20:00) Ответственные хирурги: Иванов/Петров', [
        ('1-1', 'Пациент А.А.\n1001', '27', '02.12', 'ВМПвОМС', 'ЧЛХ', 'Микрогнатия нижней челюсти', 'Гениопластика', 'кЭТН 1:30', 'Иванов\nОрдинатор', 'Орлова'),
        ('1-2', 'Пациент Б.Б.\n1002', '50', '01.12', 'ОМС', 'ЧЛХ', 'Перелом нижней челюсти', 'Остеосинтез', 'кЭТН 2:30', 'Петров\nОрдинатор', 'Орлова'),
        ('1-3', 'Пациент В.В.\n1003', '44', '01.12', 'ПМУ', 'ЧЛХ', 'Деформация челюстей', 'Двучелюстная операция', 'кЭТН 5:30', 'Иванов\nПетров', 'Орлова'),
        ('1-4', 'Пациент Г.Г.\n1004', '38', '30.11', 'ОМС', 'ЧЛХ', 'Киста нижней челюсти', 'Цистэктомия', 'кЭТН 2:00', 'Петров', 'Орлова')]),
    ('2я операционная – 2 смены (операционное время с 8:30 до 20:00) Ответственные хирурги: Сидоров', [
        ('2-1', 'Пациент Д.Д.\n1005', '12', '01.12', 'ОМС', 'ЧЛХ', 'Киста верхней челюсти', 'Цистэктомия', 'кЭТН 1:30', 'Сидоров', 'Волков'),
        ('2-2', 'Пациент Е.Е. с 11.00!!!\n1006', '35', '30.11', 'ВМП', 'ЧЛХ', 'Анкилоз ВНЧС', 'Артропластика', 'кЭТН 3:30', 'Сидоров\nОрдинатор', 'Волков')]),
]
CHILD = [
    ('6я операционная – 2 смены (операционное время с 8:30 до 20:00) Ответственные хирурги: Кузнецов', [
        ('6-1', 'Пациент Ж.Ж.\n2001', '16 л', '2.12', 'ПМУ', '4 эт', 'Деформация носа', 'Риносептопластика', 'ЭТН 5:00 + 1:10', 'Кузнецов', 'Зайцева'),
        ('6-2', 'Пациент З.З.\n2002', '9 л', '1.12', 'ВМП в ОМС', '4 эт', 'Недоразвитие нижней челюсти', 'Установка дистракционных аппаратов', 'ЭТН 3:00 + 1:10', 'Кузнецов', 'Зайцева'),
    ]),
    ('7я операционная – 2 смены (операционное время с 8:30 до 20:00) Ответственные хирурги: Смирнов', [
        ('7-1', 'Пациент К.К.\n2004', '4 г', '04.12', 'ОМС', 'ДЧЛХ', 'Киста нижней челюсти', 'Цистотомия', 'ЭТН 1:00 + 1:00', 'Смирнов', 'Морозов'),
        ('7-2', 'Пациент Л.Л.\n2005', '14 л', '27.11', 'ВМП', 'ДЧЛХ', 'Сужение верхней челюсти', 'Хирургически ассистированное расширение', 'ЭТН 2:30 + 1:10', 'Смирнов\nОрдинатор', 'Морозов'),
        ('Р-1', 'Пациент И.И.\n2003', '7 л', '2.12', 'ОМС', '4 эт', 'Расщелина альвеолярного отростка', 'Костная пластика', 'ЭТН 2:00 + 1:10', 'Смирнов', 'Морозов')]),
]

def par(t, bold=False):
    r = '<w:rPr><w:b/></w:rPr>' if bold else ''
    return f'<w:p><w:r>{r}<w:t xml:space="preserve">{escape(t)}</w:t></w:r></w:p>'

def cell(t, span=None, bold=False):
    pr = f'<w:tcPr><w:gridSpan w:val="{span}"/></w:tcPr>' if span else ''
    return f'<w:tc>{pr}' + ''.join(par(x, bold) for x in str(t).split('\n')) + '</w:tc>'

def table(rooms):
    rows = ['<w:tr>' + ''.join(cell(h, bold=True) for h in HDR) + '</w:tr>']
    for title, ops in rooms:
        rows.append('<w:tr>' + cell(title, span=11, bold=True) + '</w:tr>')
        rows += ['<w:tr>' + ''.join(cell(x) for x in op) + '</w:tr>' for op in ops]
    return '<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/></w:tblPr>' + ''.join(rows) + '</w:tbl>'

body = (par('«Утверждаю»') + par('ПРИМЕР — все данные вымышленные') + par('ВЗРОСЛАЯ КЛИНИКА', True)
        + par('План операций на ЧЕТВЕРГ 03.12.2026 года', True) + table(ADULT)
        + par('ДЕТСКАЯ КЛИНИКА', True) + par('План операций на ЧЕТВЕРГ 03.12.2026 года', True) + table(CHILD)
        + par('Заведующий операционным блоком_______________'))
doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
       f'<w:body>{body}</w:body></w:document>')
ct = ('<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
      '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
rels = ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
with zipfile.ZipFile(sys.argv[1] if len(sys.argv) > 1 else 'пример-плана.docx', 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', ct); z.writestr('_rels/.rels', rels); z.writestr('word/document.xml', doc)
