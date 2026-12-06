import unittest

from model.fixtures import Sample, Span
from model.metrics import TAGS, decode, evaluate, token_labels


class BioMetricTests(unittest.TestCase):
    def test_label_and_decode_roundtrip_with_special_tokens(self):
        offsets = [(0, 0), (0, 2), (2, 4), (5, 7), (0, 0)]
        gold = [Span(0, 4, "PERSON"), Span(5, 7, "PHONE")]
        labels, unaligned = token_labels(gold, offsets)
        self.assertEqual(unaligned, 0)
        self.assertEqual(labels[0], -100)
        self.assertEqual(labels[-1], -100)
        self.assertEqual(labels[1:4], [TAGS.index(tag) for tag in ("B-PERSON", "I-PERSON", "B-PHONE")])
        self.assertEqual(decode(labels, offsets), gold)

    def test_split_token_boundary_is_reported(self):
        _, unaligned = token_labels([Span(1, 2, "PERSON")], [(0, 2)])
        self.assertEqual(unaligned, 1)

    def test_one_token_cannot_have_two_gold_types(self):
        with self.assertRaises(ValueError):
            token_labels([Span(0, 1, "PERSON"), Span(1, 2, "PHONE")], [(0, 2)])

    def test_span_errors_and_character_errors_are_distinct(self):
        gold = Sample("positive", " 가나다 ", (Span(1, 4, "PERSON"),))
        control = Sample("control", "코드", ())
        scores = evaluate([gold, control], [[Span(2, 5, "PERSON")], [Span(0, 2, "PHONE")]])
        self.assertEqual((scores["micro"]["tp"], scores["micro"]["fp"], scores["micro"]["fn"]), (0, 2, 1))
        self.assertEqual(scores["unmasked_private_characters"], 1)
        self.assertEqual(scores["overmasked_public_characters"], 3)
        self.assertEqual(scores["rows_with_unmasked_private_characters"], 1)
        self.assertEqual(scores["negative_controls_overmasked"], 1)
