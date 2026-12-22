import tempfile
import unittest
from pathlib import Path
from glossary import read_terms, render_entry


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
                         '<h1>Abbildung</h1><p>映射</p><p>插图</p>'
                         '<p><small>数学 · Pl. Abbildungen</small></p>')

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
        self.assertIn('<p>表示，指的是</p><p>把……称为……</p><p>标明，标记</p>', html)
        self.assertNotIn('Pl.', html)
