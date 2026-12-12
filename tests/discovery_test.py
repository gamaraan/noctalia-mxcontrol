# Adapted from omarchy-mxcontrol PRs #16 and #18.
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))
import mxctl  # noqa: E402

class DeviceNameTests(unittest.TestCase):
    def test_accepts_pro_series_names_without_the_g(self):
        # Solaar's name and codename for a PRO X Wireless (WPID 4093) on Lightspeed.
        self.assertTrue(mxctl.is_mx_name("PRO X Wireless"))
        self.assertTrue(mxctl.is_mx_name("PRO X"))

    def test_still_accepts_g_series_names(self):
        self.assertTrue(mxctl.is_mx_name("G Pro Wireless Gaming Mouse"))
        self.assertTrue(mxctl.is_mx_name("G915 TKL LIGHTSPEED Wireless RGB Mechanical Gaming Keyboard"))
        self.assertTrue(mxctl.is_mx_name("MX Master 3S"))

    def test_rejects_pro_headsets_webcams_and_receivers(self):
        self.assertFalse(mxctl.is_mx_name("PRO X 2 LIGHTSPEED Gaming Headset"))
        self.assertFalse(mxctl.is_mx_name("C922 Pro Stream Webcam"))
        self.assertFalse(mxctl.is_mx_name("Lightspeed Receiver"))
        self.assertFalse(mxctl.is_mx_name("Programmable"))


class DiscoveryTests(unittest.TestCase):
    def test_device_online_uses_ping_not_cached_protocol(self):
        class Awake:
            online = False
            protocol = 4.5

            def ping(self):
                return True

        class AsleepPaired:
            # Bolt register_new_device() sets online=True without a ping, and
            # the descriptor caches HID++ 4.5. That is not a live device.
            online = True
            protocol = 4.5
            _protocol = 4.5

            def ping(self):
                self.online = False
                return False

        self.assertTrue(mxctl.device_is_online(Awake()))
        self.assertFalse(mxctl.device_is_online(AsleepPaired()))

    def test_device_online_treats_no_such_device_as_offline(self):
        class NoSuchDevice(Exception):
            pass

        class AsleepLightspeed:
            # The receiver answers the ping with UNKNOWN_DEVICE; Solaar raises
            # NoSuchDevice and leaves the pairing-time online=True in place.
            online = True

            def ping(self):
                raise NoSuchDevice()

        class Flaky:
            online = True

            def ping(self):
                raise OSError("transient")

        self.assertFalse(mxctl.device_is_online(AsleepLightspeed()))
        self.assertTrue(mxctl.device_is_online(Flaky()))

    def test_reset_feature_probe_allows_another_query(self):
        class Feats:
            supported = False
            count = 0

        class Dev:
            features = Feats()
            _feature_settings_checked = True

        dev = Dev()
        mxctl.reset_feature_probe(dev)
        self.assertTrue(dev.features.supported)
        self.assertFalse(dev._feature_settings_checked)

    def test_progress_complete_requires_settings_on_online_devices(self):
        described = [
            {"online": True, "settings": [{"name": "dpi"}]},
            {"online": True, "settings": []},
        ]
        self.assertFalse(mxctl.progress_complete(described))
        described[1]["settings"] = [{"name": "fn-swap"}]
        self.assertTrue(mxctl.progress_complete(described))
        self.assertEqual(mxctl.settings_incomplete({"devices": [
            {"id": "keys", "settings": [], "readonly": False},
            {"id": "mouse", "settings": [{"name": "dpi"}], "readonly": False},
        ]}), ["keys"])


if __name__ == "__main__":
    unittest.main()
