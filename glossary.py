"""Build the standalone glossary, or check proposed terminology changes."""
import argparse
import csv
import html
import os
from pathlib import Path
import plistlib
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent
HEAD = ['lemma', 'plural', 'subject', 'zh_CN', 'aliases', 'gender']
GENDERS = ('der', 'die', 'das')
# Under a noun, "zur Verfügung stehen：可供使用" is a fixed phrase, not a further
# meaning. "der：…；das：…" and verb patterns like "achten auf：…" are meanings.
IDIOM = re.compile('(?!(?:der|die|das)：)[A-Za-zÄÖÜäöüß][^一-鿿：]*：')


def read_terms(path=ROOT / 'terms.tsv'):
    terms = {}
    with path.open(encoding='utf-8-sig', newline='') as stream:
        rows = csv.reader(stream, delimiter='\t')
        # Files and rows without the trailing gender column stay valid.
        if next(rows, []) not in (HEAD, HEAD[:-1]):
            raise ValueError('Unexpected TSV header')
        for line, row in enumerate(rows, 2):
            if len(row) == len(HEAD) - 1:
                row.append('')
            if len(row) != len(HEAD) or any(cell.strip() != cell for cell in row):
                raise ValueError(f'Line {line}: check columns and whitespace')
            word, plural, subject, meaning, aliases, gender = row
            forms = set(aliases.split('|')) if aliases else set()
            if plural != '-':
                forms.add(plural)
                # Foreign plurals (Maxima, Modi) keep their form in the dative.
                # In phrases the adjective changes too; aliases list those forms.
                if ' ' not in plural and not plural.endswith(('n', 's', 'a', 'i')):
                    forms.add(plural + 'n')
            if not word or word in terms or not subject or not re.search('[一-鿿]', meaning):
                raise ValueError(f'Line {line}: duplicate or missing field')
            if any(not re.fullmatch(r"[A-Za-zÄÖÜäöüßẞ0-9][A-Za-zÄÖÜäöüßẞ0-9 .'’-]*", x)
                   for x in forms | {word}) or re.search(r'[@<>\r\n]|https?://|/Users/|\d{7}', subject + meaning):
                raise ValueError(f'Line {line}: invalid form or non-glossary content')
            articles = gender.split('|') if gender else []
            if len(set(articles)) != len(articles) or not set(articles) <= set(GENDERS):
                raise ValueError(f'Line {line}: gender must be der, die or das, joined by |')
            terms[word] = (subject, plural, meaning, forms - {word}, gender)
    return terms


def render_entry(word, subject, plural, meaning, gender=''):
    senses = list(dict.fromkeys(part.strip() for part in meaning.split('；') if part.strip()))
    if not senses:
        raise ValueError(f'No meaning for {word}')
    idioms = [sense for sense in senses if word[0].isupper() and IDIOM.match(sense)]
    # Number the meanings only when there is more than one.
    numbered = len(senses) - len(idioms) > 1
    lines, number = '', 0
    for sense in senses:
        text = html.escape(sense)
        if not numbered:
            lines += f'<p>{text}</p>'
        elif sense in idioms:
            lines += f'<p class="u">{text}</p>'
        else:
            number += 1
            lines += f'<p>{number}. {text}</p>'
    note = ' · '.join(filter(None, [subject, gender.replace('|', '/'),
                                    '' if plural == '-' else f'Pl. {plural}']))
    return f'<h1>{html.escape(word)}</h1>{lines}<p><small>{html.escape(note)}</small></p>'


def build(terms, kit):
    out = ROOT / 'build'
    out.mkdir(exist_ok=True)
    kit = kit.resolve()
    with (out / 'terms.xml').open('w', encoding='utf-8') as xml:
        print('<d:dictionary xmlns="http://www.w3.org/1999/xhtml" xmlns:d="http://www.apple.com/DTDs/DictionaryService-1.0.rng">', file=xml)
        for i, (word, (subject, plural, meaning, forms, gender)) in enumerate(sorted(terms.items())):
            print(f'<d:entry id="e{i}" d:title="{word}">', file=xml)
            for form in [word] + sorted(forms):
                print(f'<d:index d:value="{form}" d:title="{word}"/>', file=xml)
            print(render_entry(word, subject, plural, meaning, gender) + '</d:entry>', file=xml)
        print('</d:dictionary>', file=xml)
    name = '德汉简体 · EI 专业术语'
    info = dict(CFBundleIdentifier='org.eiglossary.dezh.terms', CFBundleName=name,
                CFBundleDisplayName=name, CFBundleShortVersionString='1.1.0',
                DCSDictionaryCSS='DefaultStyle.css',
                DCSDictionaryLanguages=[dict(DCSDictionaryIndexLanguage='de',
                                             DCSDictionaryDescriptionLanguage='zh')])
    with (out / 'Info.plist').open('wb') as stream:
        plistlib.dump(info, stream)
    shutil.copyfile(ROOT / 'DefaultStyle.css', out / 'DefaultStyle.css')
    env = dict(os.environ, LC_ALL='en_US.UTF-8', DICT_DEV_KIT_OBJ_DIR='objects')
    subprocess.run([str(kit), '-v', '10.11', '-c', '0', '-s', '0', 'EI-Glossary',
                    'terms.xml', 'DefaultStyle.css', 'Info.plist'], cwd=out, env=env, check=True)
    print(out / 'objects/EI-Glossary.dictionary')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--kit', type=Path, help='path to build_dict.sh')
    args = parser.parse_args()
    data = read_terms()
    print(len(data), 'entries')
    if args.kit:
        build(data, args.kit)
