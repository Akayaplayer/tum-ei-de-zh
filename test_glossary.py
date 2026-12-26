import tempfile
import unittest
from pathlib import Path
from glossary import read_counts, read_terms, render_entry, write_counts


class TestGlossary(unittest.TestCase):
    def test_examples(self):
        index = {x: meaning for word, (_, _, meaning, forms, _) in read_terms().items()
                 for x in forms | {word}}
        for form, expected in [('Dotierung', '掺杂'), ('n-dotierten', '电子'),
                               ('Widerständen', '电阻'), ('Eigenwerten', '特征值'),
                               ('Zweitoren', '二端口'), ('Strom', '电流'),
                               ('Majoritätsladungsträger', '多数载流子')]:
            self.assertIn(expected, index[form])

    def test_foreign_plurals_take_no_dative_n(self):
        terms = read_terms()
        for word, plural in [('Maximum', 'Maxima'), ('Lemma', 'Lemmata'),
                             ('Rundungsmodus', 'Rundungsmodi')]:
            _, shown, _, forms, _ = terms[word]
            self.assertEqual(plural, shown)
            self.assertIn(plural, forms)
            self.assertNotIn(plural + 'n', forms)
        self.assertIn('Widerständen', terms['Widerstand'][3])

    def test_phrase_plural_gets_no_dative_n(self):
        _, shown, _, forms, _ = read_terms()['spezifischer Widerstand']
        self.assertEqual('spezifische Widerstände', shown)
        self.assertIn('spezifischen Widerständen', forms)
        self.assertNotIn('spezifische Widerständen', forms)

    def test_abbreviations_and_apostrophes(self):
        index = {x: word for word, (_, _, _, forms, _) in read_terms().items()
                 for x in forms | {word}}
        for form, word in [('bzw.', 'bzw'), ('z. B.', 'zum Beispiel'),
                           ("Don't-Care-Stelle", 'Freistelle')]:
            self.assertEqual(word, index[form])
        head = 'lemma\tplural\tsubject\tzh_CN\taliases\tgender'
        for wrong in ['.B', "'s", 'a"b', 'a&b', 'a/b']:
            with self.assertRaises(ValueError):
                self.read(head, f'Strom\t-\t电路理论\t电流\t{wrong}\tder')

    def test_senses_before_metadata(self):
        self.assertEqual(render_entry('Abbildung', '数学', 'Abbildungen', '映射；插图'),
                         '<h1>Abbildung</h1><p>1. 映射</p><p>2. 插图</p>'
                         '<p><small>数学 · Pl. Abbildungen</small></p>')

    def test_only_distinct_meanings_are_numbered(self):
        def senses(word, meaning):
            return render_entry(word, '学术德语', '-', meaning).split('</h1>')[1].split('<p><small>')[0]
        self.assertEqual('<p>桌子</p>', senses('Tisch', '桌子'))
        self.assertEqual('<p>房屋</p><p>nach Hause：回家</p>', senses('Haus', '房屋；nach Hause：回家'))
        self.assertEqual('<p>1. 支配</p><p class="u">zur Verfügung stehen：可供使用</p><p>2. 指令</p>',
                         senses('Verfügung', '支配；zur Verfügung stehen：可供使用；指令'))
        self.assertEqual('<p>1. der：微米</p><p>2. das：千分尺</p>',
                         senses('Mikrometer', 'der：微米；das：千分尺'))
        self.assertEqual('<p>1. 过孔，通孔</p><p>2. TSV：硅通孔</p>',
                         senses('Via', '过孔，通孔；TSV：硅通孔'))
        self.assertEqual('<p>1. 铺开</p><p>2. sich ausbreiten：传播</p>',
                         senses('ausbreiten', '铺开；sich ausbreiten：传播'))

    def test_counts_only_cover_glossary_words(self):
        with tempfile.TemporaryDirectory() as folder:
            scan, out = Path(folder, 'counts'), Path(folder, 'counts.tsv')
            self.assertEqual({}, read_counts(out))
            scan.write_text('["Kurs", {"Strom": 2, "Mustermann": 5}]\n["Kurs", {"Strom": 3}]\n')
            write_counts({'Strom': (), 'Netz': ()}, scan, out)
            self.assertEqual('lemma\tcount\nStrom\t5\n', out.read_text())
            self.assertEqual({'Strom': 5}, read_counts(out))
            scan.write_text('["Kurs", {"Mustermann": 5}]\n')
            with self.assertRaises(ValueError):
                write_counts({'Strom': ()}, scan, out)
            self.assertEqual({'Strom': 5}, read_counts(out))
            for wrong in ['Strom\t0', 'Strom\t-1', 'Strom\tx', 'Strom', 'Strom\t1\nStrom\t2']:
                out.write_text(f'lemma\tcount\n{wrong}\n')
                with self.assertRaises(ValueError):
                    read_counts(out)
        self.assertTrue(render_entry('Strom', '电路理论', 'Ströme', '电流', 'der', 5).endswith(
            '</small></p><small>TUM EI 课程资料中出现 5 次</small>'))
        self.assertNotIn('出现', render_entry('Strom', '电路理论', 'Ströme', '电流', 'der'))

    def test_gender_shown_below_senses(self):
        terms = read_terms()
        for word, gender in [('Widerstand', 'der'), ('Spannung', 'die'), ('Zweitor', 'das'),
                             ('Akzeptor', 'der'), ('Leiter', 'der|die'), ('Daten', '')]:
            self.assertEqual(gender, terms[word][4])
        self.assertTrue(render_entry('Moment', '工程力学', 'Momente', '力矩', 'das|der').endswith(
            '<p>力矩</p><p><small>工程力学 · das/der · Pl. Momente</small></p>'))

    def read(self, *lines):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, 'terms.tsv')
            path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
            return read_terms(path)

    def test_gender_column_optional_but_checked(self):
        old = 'lemma\tplural\tsubject\tzh_CN\taliases'
        row = 'Strom\tStröme\t电路理论\t电流\t'
        self.assertEqual('', self.read(old, row)['Strom'][4])
        self.assertEqual('', self.read(old + '\tgender', row)['Strom'][4])
        self.assertEqual('der', self.read(old + '\tgender', row + '\tder')['Strom'][4])
        for wrong in ['m', 'der|der', 'der,die']:
            with self.assertRaises(ValueError):
                self.read(old + '\tgender', row + '\t' + wrong)

    def test_verb_alias_and_layout(self):
        subject, plural, meaning, forms, gender = read_terms()['bezeichnen']
        self.assertIn('bezeichnet', forms)
        html = render_entry('bezeichnen', subject, plural, meaning, gender)
        self.assertEqual('', gender)
        self.assertIn('<p>1. 表示，指的是</p><p>2. 把……称为……</p><p>3. 标明，标记</p>', html)
        self.assertNotIn('Pl.', html)
