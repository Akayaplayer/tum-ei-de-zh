import unittest
from glossary import read_terms, render_entry


class TestGlossary(unittest.TestCase):
    def test_examples(self):
        index = {x: meaning for word, (_, _, meaning, forms) in read_terms().items()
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
            _, shown, _, forms = terms[word]
            self.assertEqual(plural, shown)
            self.assertIn(plural, forms)
            self.assertNotIn(plural + 'n', forms)
        self.assertIn('Widerständen', terms['Widerstand'][3])

    def test_senses_before_metadata(self):
        self.assertEqual(render_entry('Abbildung', '数学', 'Abbildungen', '映射；插图'),
                         '<h1>Abbildung</h1><p>映射</p><p>插图</p>'
                         '<p><small>数学 · Pl. Abbildungen</small></p>')

    def test_verb_alias_and_layout(self):
        subject, plural, meaning, forms = read_terms()['bezeichnen']
        self.assertIn('bezeichnet', forms)
        html = render_entry('bezeichnen', subject, plural, meaning)
        self.assertIn('<p>表示，指的是</p><p>把……称为……</p><p>标明，标记</p>', html)
        self.assertNotIn('Pl.', html)
