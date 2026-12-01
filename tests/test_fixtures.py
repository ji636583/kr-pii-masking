import unittest

from model.fixtures import KINDS, make_splits, split_metadata


class FixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.splits = make_splits(5090)

    def test_fixed_split_sizes_and_type_mix(self):
        metadata = split_metadata(self.splits)
        for name, size, per_type in (("train", 160, 40), ("validation", 48, 12), ("test", 80, 20)):
            with self.subTest(split=name):
                self.assertEqual(metadata[name]["records"], size)
                self.assertEqual(metadata[name]["positives"], dict.fromkeys(KINDS, per_type))
                self.assertTrue(any(not row.gold for row in self.splits[name]))

    def test_gold_offsets_and_dummy_number_prefixes(self):
        for rows in self.splits.values():
            for row in rows:
                cursor = 0
                for span in row.gold:
                    self.assertLessEqual(cursor, span.start)
                    self.assertLess(span.start, span.end)
                    self.assertLessEqual(span.end, len(row.text))
                    value = row.text[span.start:span.end]
                    if span.kind == "PHONE":
                        self.assertTrue(value.startswith("000"))
                    elif span.kind == "RRN":
                        self.assertTrue(value.startswith("991332"))
                    else:
                        self.assertTrue(value.startswith("표"))
                    cursor = span.end

    def test_fixed_test_fingerprint(self):
        metadata = split_metadata(self.splits)
        self.assertEqual(
            metadata["test"]["sha256"],
            "316c65d311000afac00fb3c70e9006c41c99267dd59ceb46265dc2bc46b187d9",
        )
