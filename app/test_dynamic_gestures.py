import unittest

from dynamic_gestures import DYNAMIC_GESTURES, DynamicGestureDetector, hand_anchor


def make_hand(x, y, handedness="Right"):
    landmarks = [(x, y, 0.0) for _ in range(21)]
    return {"landmarks": landmarks, "handedness": handedness}


class DynamicGestureTests(unittest.TestCase):
    def test_detects_all_four_swipe_directions(self):
        cases = (
            ("Swipe Up", [(0.5, 0.7), (0.5, 0.55), (0.5, 0.4)]),
            ("Swipe Down", [(0.5, 0.3), (0.5, 0.45), (0.5, 0.6)]),
            ("Swipe Left", [(0.7, 0.5), (0.55, 0.5), (0.4, 0.5)]),
            ("Swipe Right", [(0.3, 0.5), (0.45, 0.5), (0.6, 0.5)]),
        )
        for expected, points in cases:
            detector = DynamicGestureDetector()
            results = [detector.update(make_hand(x, y), t)
                       for t, (x, y) in zip((0.0, 0.1, 0.2), points)]
            self.assertEqual(results[-1], expected)
            self.assertIn(expected, DYNAMIC_GESTURES)

    def test_ignores_small_jitters_and_respects_cooldown(self):
        detector = DynamicGestureDetector(cooldown_s=1.0)
        for t, y in ((0.0, 0.50), (0.1, 0.52), (0.2, 0.49), (0.3, 0.51)):
            self.assertIsNone(detector.update(make_hand(0.5, y), t))

        # Trigger one Swipe Up
        self.assertIsNone(detector.update(make_hand(0.5, 0.70), 1.0))
        self.assertIsNone(detector.update(make_hand(0.5, 0.55), 1.1))
        self.assertEqual(detector.update(make_hand(0.5, 0.40), 1.2), "Swipe Up")

        # Immediate follow-up inside cooldown is ignored
        self.assertIsNone(detector.update(make_hand(0.5, 0.70), 1.4))
        self.assertIsNone(detector.update(make_hand(0.5, 0.55), 1.5))
        self.assertIsNone(detector.update(make_hand(0.5, 0.35), 1.6))

    def test_ignores_ambiguous_diagonal_motion(self):
        detector = DynamicGestureDetector()
        self.assertIsNone(detector.update(make_hand(0.3, 0.3), 0.0))
        self.assertIsNone(detector.update(make_hand(0.45, 0.45), 0.1))
        self.assertIsNone(detector.update(make_hand(0.6, 0.6), 0.2))

    def test_hand_anchor_requires_landmarks(self):
        with self.assertRaises(ValueError):
            hand_anchor({"landmarks": [(0.0, 0.0, 0.0)]})


if __name__ == "__main__":
    unittest.main()
