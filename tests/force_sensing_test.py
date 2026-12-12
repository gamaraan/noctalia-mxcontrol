# Adapted from Brad-Fullwood’s omarchy-mxcontrol PR #19.
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))
import mxctl  # noqa: E402


class FakeRangeSetting:
    name = "force-sensing"
    kind = 0x04

    def __init__(self):
        self.written = []

    def write(self, value, save=True):
        self.written.append(value)
        return value


class ApplyRangeSettingTests(unittest.TestCase):
    def test_plain_value(self):
        setting = FakeRangeSetting()
        mxctl.apply_setting(setting, None, 4105)
        self.assertEqual(setting.written, [4105])

    def test_single_force_button_map_from_saved_profile(self):
        # profiles.json stores ForceSensing's read() result, {"0": 4105}.
        setting = FakeRangeSetting()
        mxctl.apply_setting(setting, None, {"0": 4105})
        self.assertEqual(setting.written, [4105])


if __name__ == "__main__":
    unittest.main()
