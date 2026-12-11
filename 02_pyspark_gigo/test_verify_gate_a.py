import unittest

import numpy as np
import pandas as pd

from verify_gate_a import audit_sensor, window_ends


class GateATests(unittest.TestCase):
    def test_windows_reject_gap_and_zero(self):
        ts = np.arange(24) * 300
        self.assertEqual(len(window_ends(ts, np.ones(24))), 13)
        ts[12:] += 3600
        self.assertEqual(len(window_ends(ts, np.ones(24))), 2)
        speeds = np.ones(24)
        speeds[0] = 0
        self.assertEqual(len(window_ends(ts, speeds)), 1)

    def test_interpolation_and_boundary_removal(self):
        raw = pd.DataFrame({"timestamp": pd.date_range("2020-01-01", periods=15, freq="5min"),
                            "speed": [10., 0., 0., 40.] + [40.] * 10 + [0.]})
        clean = raw.iloc[:-1].copy()
        clean.loc[1:2, "speed"] = [20., 30.]
        result = audit_sensor("s1", raw, clean)
        self.assertEqual(result["imputed_zero"], 2)
        self.assertEqual(result["removed_outside"], 1)
        self.assertEqual(result["restored_windows"], 3)
        clean.loc[1, "speed"] = 25.
        with self.assertRaises(AssertionError):
            audit_sensor("s1", raw, clean)


if __name__ == "__main__":
    unittest.main()
