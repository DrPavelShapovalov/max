"""Запустить 16.12.2026 (просьба доктора от 03.12.2026): новая должность — заведующий операционным блоком
ФГБУ НМИЦ «ЦНИИСиЧЛХ» Минздрава России с 16 декабря 2026 г., врачом — челюстно-лицевым хирургом остаётся.
Формулировки подтверждены доктором: операционный блок всего ЦНИИСиЧЛХ, обе должности.
Запуск: python3 scheduled/2026-12-16-zav-operblok.py (из папки site), затем build.py и деплой.
Скрипт идемпотентен: повторный запуск ничего не ломает."""
import json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent.parent
ORG = 'ФГБУ НМИЦ «ЦНИИСиЧЛХ» Минздрава России'
EN_ORG = 'Central Research Institute of Dental and Maxillofacial Surgery'

RU = {
    ('hero', 'lede'): ('Врач — челюстно-лицевой хирург, кандидат медицинских наук. Детская клиника челюстно-лицевой хирургии ФГБУ НМИЦ «ЦНИИСиЧЛХ» Минздрава России, Москва. Лечу детей и подростков.',
                       'Врач — челюстно-лицевой хирург, кандидат медицинских наук, заведующий операционным блоком ЦНИИСиЧЛХ, Москва. Оперирую детей и подростков.'),
    ('hero', 'cardLine2'): ('ЦНИИСиЧЛХ · детская клиника', 'ЦНИИСиЧЛХ · зав. операционным блоком'),
    ('hero', 'ledePro'): ('Челюстно-лицевой хирург, к.м.н. (3.1.2. Челюстно-лицевая хирургия). ',
                          'Челюстно-лицевой хирург, к.м.н. (3.1.2. Челюстно-лицевая хирургия), заведующий операционным блоком ЦНИИСиЧЛХ. '),
    ('about', 'text'): ('С 2021 года работаю врачом',
                        f'С 16 декабря 2026 года — заведующий операционным блоком {ORG}. С 2021 года работаю врачом'),
}
RU_FACT = ('Врач — челюстно-лицевой хирург',
           f'Заведующий операционным блоком {ORG} (с 16 декабря 2026 г.); врач — челюстно-лицевой хирург')

EN = {
    ('hero', 'lede'): ('Oral and maxillofacial surgeon, PhD (Candidate of Medical Sciences). Pediatric Clinic of Maxillofacial Surgery, Central Research Institute of Dental and Maxillofacial Surgery, Moscow. I treat children and teenagers.',
                       f'Oral and maxillofacial surgeon, PhD (Candidate of Medical Sciences), Head of the Operating Unit at the {EN_ORG}, Moscow. I operate on children and teenagers.'),
    ('hero', 'cardLine2'): ('CRIDMS · pediatric clinic', 'CRIDMS · Head of Operating Unit'),
    ('hero', 'ledePro'): ('Oral and maxillofacial surgeon, PhD (specialty 3.1.2 Oral and Maxillofacial Surgery). ',
                          'Oral and maxillofacial surgeon, PhD (specialty 3.1.2 Oral and Maxillofacial Surgery), Head of the Operating Unit at CRIDMS. '),
    ('about', 'text'): ('Since 2021 I have worked as',
                        f'Since 16 December 2026 I have been Head of the Operating Unit at the {EN_ORG}. Since 2021 I have worked as'),
}
EN_FACT = ('Oral and maxillofacial surgeon',
           f'Head of the Operating Unit, {EN_ORG} (since 16 December 2026); oral and maxillofacial surgeon')

BUILD = [
    ("'Детский челюстно-лицевой хирург, к.м.н., ЦНИИСиЧЛХ, Москва. ",
     "'Детский челюстно-лицевой хирург, к.м.н., заведующий операционным блоком ЦНИИСиЧЛХ, Москва. "),
    ("'jobTitle': 'Детский челюстно-лицевой хирург',",
     "'jobTitle': ['Детский челюстно-лицевой хирург', 'Заведующий операционным блоком'],"),
]


def swap(s, old, new, where):
    if new in s:
        return s                      # уже применено
    if old not in s:
        sys.exit(f'Не нашёл исходный текст в {where}: {old[:60]}…')
    return s.replace(old, new, 1)


def content(name, edits, fact):
    p = HERE / name
    c = json.loads(p.read_text(encoding='utf-8'))
    for (sec, key), (old, new) in edits.items():
        c[sec][key] = swap(c[sec][key], old, new, f'{name}:{sec}.{key}')
    pos = [f for f in c['about']['facts'] if f['label'] in ('Должность', 'Position')]
    assert len(pos) == 1, name
    if pos[0]['value'] != fact[1]:
        assert pos[0]['value'] == fact[0], (name, pos[0]['value'])
        pos[0]['value'] = fact[1]
    p.write_text(json.dumps(c, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


content('content.json', RU, RU_FACT)
content('content.en.json', EN, EN_FACT)
b = HERE / 'build.py'
s = b.read_text(encoding='utf-8')
for old, new in BUILD:
    s = swap(s, old, new, 'build.py')
b.write_text(s, encoding='utf-8')
print('Готово: должность обновлена в content.json, content.en.json, build.py')
