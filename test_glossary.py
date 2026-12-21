import unittest
from glossary import read_terms


class TestGlossary(unittest.TestCase):
    def test_examples(self):
        index = {x: meaning for word, (_, _, meaning, forms) in read_terms().items()
                 for x in forms | {word}}
        for form, expected in [('Dotierung', '掺杂'), ('n-dotierten', '电子'),
                               ('Widerständen', '电阻'), ('Eigenwerten', '特征值'),
                               ('Zweitoren', '二端口'), ('Strom', '电流'),
                               ('Majoritätsladungsträger', '多数载流子')]:
            self.assertIn(expected, index[form])
