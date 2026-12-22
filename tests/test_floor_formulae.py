"""Check the actual LaTeX groups used by the local formula transitions."""
import shutil
import unittest

from manim import TransformMatchingTex

from shared.style import YELLOW
from shared.transitions import local_match
from videos.floor.formulae import atan_path, collapse, regularized_cot


@unittest.skipUnless(shutil.which("latex") and shutil.which("dvisvgm"), "Requires Manim's LaTeX tools")
class FormulaTests(unittest.TestCase):
    def test_epsilon_is_a_new_term(self):
        exact, smooth = regularized_cot()
        self.assertAlmostEqual(exact.get_left()[0], smooth.get_left()[0])
        key = r"\frac{\sin(2x)}{1 - \cos(2x)"
        for eq in (exact, smooth):
            self.assertIsNotNone(eq.get_part_by_tex(key))
        self.assertEqual(smooth.get_part_by_tex(r"\varepsilon").get_color().to_hex(), YELLOW)
        self.assertIsInstance(local_match(exact, smooth), TransformMatchingTex)

    def test_cross_has_its_own_target(self):
        *_, floor = atan_path()
        atan = floor.get_part_by_tex(r"\arctan")
        unit = floor.get_part_by_tex(r"\frac{1}{\pi}")
        cot = floor.get_part_by_tex(r"\cot(\pi x)")
        self.assertLess(unit.get_right()[0], atan.get_left()[0])
        self.assertLess(atan.get_right()[0], cot.get_left()[0])

    def test_reduction_keeps_the_two_tangents_distinct(self):
        six, five, squared, four = collapse()
        for eq, count in zip((six, five, squared, four), (6, 5, 4, 4)):
            self.assertEqual(
                sum(glyph.get_color().to_hex() == YELLOW for glyph in eq.family_members_with_points()),
                count,
            )
            self.assertAlmostEqual(eq.get_part_by_tex(r"{x} - 0.5 +").get_y(), 0)
        for eq in (squared, four):
            self.assertIsNotNone(eq.get_part_by_tex(r"\pi"))
            self.assertIsNotNone(eq.get_part_by_tex(r"\tan(\pi {x})"))
        outer = r"\tan\big(\pi {x}\big)"
        self.assertGreater(squared.get_part_by_tex(outer).get_y(), 0)
        self.assertLess(four.get_part_by_tex(outer).get_y(), 0)


if __name__ == "__main__":
    unittest.main()
