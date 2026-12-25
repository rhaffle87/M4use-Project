import copy
import unittest

from correct_pcb_standoffs import CENTERS, PARAMETERS, changed_bodies, check_holes, clear, complete, correction_commands


class StandoffChecks(unittest.TestCase):
    def test_body_change_ignores_only_numerical_noise(self):
        before = {"bodies": [dict(name="ecad", volume_mm3=10.0, center_of_mass=[0, 0, 6.6058],
                                  bbox=dict(min=[0, 0, 6.6057999999999995], max=[1, 1, 8]),
                                  faces=6, closed=True)]}
        after = copy.deepcopy(before)
        after["bodies"][0]["bbox"]["min"][2] = 6.6058
        self.assertEqual(changed_bodies(before, after), [])
        for key, value in (("volume_mm3", 10.001), ("faces", 7), ("closed", False),
                           ("center_of_mass", [0, 0, 6.6068])):
            wrong = copy.deepcopy(after)
            wrong["bodies"][0][key] = value
            self.assertEqual(changed_bodies(before, wrong), ["ecad"])
        with self.assertRaises(ValueError):
            changed_bodies(before, {"bodies": []})
        with self.assertRaises(ValueError):
            changed_bodies(before, {"bodies": after["bodies"] * 2})

    def test_incomplete_never_clears(self):
        good = dict(count=0, interferences=[], unchecked=[], pairs_not_checked=0, budget_exceeded=False, truncated=False)
        self.assertTrue(clear(good))
        for key, value in (("unchecked", [dict(a="a", b="b")]), ("pairs_not_checked", 1),
                           ("budget_exceeded", True), ("truncated", True), ("skipped_pairs", 1)):
            self.assertFalse(clear({**good, key: value}))
        self.assertFalse(clear({"count": 0}))
        self.assertFalse(complete({**good, "count": 1}))
        self.assertTrue(complete({**good, "count": 1, "interferences": [{"a": "a", "b": "b"}]}))
        self.assertFalse(clear({**good, "count": 1}))

    def test_holes_require_all_four_positions_depth_and_diameter(self):
        data = {"holes": [dict(center=[x, y, 4.965], diameter=1.75, depth=2.8, through=False)
                          for x, y in CENTERS], "unchecked": []}
        self.assertEqual(len(check_holes(data, 4.965)), 4)
        for key, value in (("center", [0, 0, 4.965]), ("depth", 2.765),
                           ("diameter", 1.8), ("through", True)):
            wrong = copy.deepcopy(data)
            wrong["holes"][0][key] = value
            with self.assertRaises(ValueError):
                check_holes(wrong, 4.965)
        with self.assertRaises(ValueError):
            check_holes({**data, "unchecked": ["pilot"]}, 4.965)

    def test_edit_program_preserves_datums(self):
        commands = correction_commands(PARAMETERS)
        self.assertEqual(len(commands), 10)
        self.assertEqual([c["params"]["name"] for c in commands[:2]], [p[0] for p in PARAMETERS])
        for i, xy in enumerate(CENTERS, 1):
            height, pilot = commands[2 * i:2 * i + 2]
            self.assertEqual(height["command"], "timeline.edit")
            self.assertEqual(height["params"]["set"]["height"], "pcb_standoff_top_z - base_floor_top_z + 0.5 mm")
            self.assertEqual(pilot["params"]["set"]["base"], [*xy, "pcb_standoff_top_z - 2.8 mm"])


if __name__ == "__main__":
    unittest.main()
