"""Synthetic millimetre fixtures. Run with Python and NumPy or Blender's Python."""
import unittest

import numpy as np
import fit_checks as fit


def sole():
    # Raised toes and arch. Two broad support patches on either side of the arch.
    points = [[x, y, z] for y, z in [(0, 6), (45, 0), (80, 0), (140, 12),
                                      (200, 0), (240, 0), (250, 5)]
              for x in (60, 95, 100, 105, 140)]
    faces = [[v, v+1, v+6, v+5] for v in range(30) if v % 5 != 4]
    # Separate section fixture to verify interpolation across ankle heights.
    points.extend([[100+dx*w, 200+dy*35, z] for z, w in [(20, 35), (120, 25)]
                   for dx, dy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]])
    for i in range(4):
        a, b = 35+i, 35+(i+1) % 4
        faces.append([a, b, b+4, a+4])
    return np.array(points, dtype=float), faces


def sleeve():
    xyz = np.zeros((50, 3))
    rings = [fit.PALM, fit.CUFF, range(26, 38), range(38, 50)]
    faces = []
    for z, ring in enumerate(rings):
        for i, v in enumerate(ring):
            theta = i*np.pi/6
            xyz[v] = [18*np.cos(theta), 15*np.sin(theta), 20*z]
            if z:
                prev = rings[z-1]
                faces.append([prev[i-1], prev[i], v, ring[i-1]])
    return xyz, faces, list(range(26))


class FitTests(unittest.TestCase):
    def test_flat_support_on_both_sides_and_interpolated_ankle(self):
        xyz, faces = sole()
        for sign in (1, -1):
            result = fit.foot(xyz * [sign, 1, 1], faces, sign)
            self.assertEqual(result["ball"]["area_mm2"], 80*35)
            self.assertEqual(result["heel"]["span_mm"], 80)
            np.testing.assert_allclose(result["ankle"]["30"], [59/250, 70/250])

    def test_rounded_sole_still_has_lowest_points_at_zero(self):
        xyz, faces = sole()
        xyz[:, 2] += ((xyz[:, 0]-100)/15)**2
        self.assertEqual(xyz[[7, 22], 2].tolist(), [0., 0.])
        with self.assertRaisesRegex(ValueError, "flat support"):
            fit.foot(xyz, faces, 1)

    def test_narrow_or_rolled_support(self):
        for raised in ([60, 140], [60, 95]):
            xyz, faces = sole()
            xyz[np.isin(xyz[:, 0], raised) & (xyz[:, 1] < 100), 2] += 3
            with self.assertRaisesRegex(ValueError, "ball contact"):
                fit.foot(xyz, faces, 1)

    def test_two_disconnected_edges_do_not_make_a_flat_sole(self):
        xyz, faces = sole()
        xyz[[7, 12], 2] = 4
        with self.assertRaisesRegex(ValueError, "ball contact"):
            fit.foot(xyz, faces, 1)

    def test_wrist_weld_and_neutral_tangent(self):
        xyz, faces, ids = sleeve()
        result = fit.wrist(xyz, faces, ids)
        self.assertEqual(np.max(result["turns_deg"]), 0)
        with self.assertRaisesRegex(ValueError, "12 continuous"):
            fit.wrist(xyz, faces[:-1], ids)

    def test_intact_hand_with_kink_or_local_bulge(self):
        for vertices in (slice(26, 38), 26):
            xyz, faces, ids = sleeve()
            xyz[vertices, 0] += 9
            with self.assertRaisesRegex(ValueError, "wrist rail"):
                fit.wrist(xyz, faces, ids)

    def test_drift_of_whole_forearm(self):
        xyz, faces, ids = sleeve()
        xyz[26:38, 0] += 7
        xyz[38:, 0] += 14
        with self.assertRaisesRegex(ValueError, "wrist centre"):
            fit.wrist(xyz, faces, ids)

    def test_pinched_cylinder_with_straight_centre(self):
        xyz, faces, ids = sleeve()
        xyz[26:38, :2] *= .86
        with self.assertRaisesRegex(ValueError, "diameter pinch"):
            fit.wrist(xyz, faces, ids)


if __name__ == "__main__":
    unittest.main()
