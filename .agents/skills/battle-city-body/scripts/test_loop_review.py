"""Run with python -B scripts/test_loop_review.py from the body skill."""
import csv
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import loop_review
import prepare


# Four quads meeting at vertex 4, numbered left to right from the top row.
GRID = [[0, 1, 4, 3], [1, 2, 5, 4], [3, 4, 7, 6], [4, 5, 8, 7]]


class TraceTests(unittest.TestCase):
    def test_connected_grid_cannot_replace_a_planned_turn(self):
        route = dict(expected="outer hip > turn under fold > cleft",
                     observed="outer hip > straight across > cleft", trace="3 4 5")
        with self.assertRaisesRegex(ValueError, "route differs"):
            loop_review.check_path(loop_review.adjacency(GRID), route)

    def test_trace_must_follow_real_edges_and_rails(self):
        graph = loop_review.adjacency(GRID)
        route = dict(expected="a > b > c", observed="a > b > c")
        loop_review.check_path(graph, dict(route, trace="3 4 5"))
        for trace, reason in [("0 4 8", "missing edit edge"), ("3 4 7", "switched rows"),
                              ("3 4 5 4", "doubles back"), ("3 4 3", "closure")]:
            with self.subTest(trace=trace), self.assertRaisesRegex(ValueError, reason):
                loop_review.check_path(graph, dict(route, trace=trace))

    def test_closure_checks_the_first_vertex_too(self):
        graph = loop_review.adjacency(GRID)
        path = "chin > temple > crown > return > chin"
        with self.assertRaisesRegex(ValueError, "switched rows at regular vertex 4"):
            loop_review.check_path(graph, dict(expected=path, observed=path, trace="4 3 0 1 4"))

    def test_partial_head_loop_cannot_pass_even_if_labels_match(self):
        path = "chin > temple > crown"
        route = dict(feature="facial contour and crown", expected=path,
                     observed=path, trace="3 4 5")
        with self.assertRaisesRegex(ValueError, "must return"):
            loop_review.check_path(loop_review.adjacency(GRID), route)


def write_rows(path, rows):
    with path.open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = out = Path(tmp.name)
        prepare.init_review(out)
        self.rows, self.routes = [], []
        for filename, rows in [("review.tsv", self.rows), ("routes.tsv", self.routes)]:
            with (out / filename).open(encoding="utf8") as f:
                rows.extend(csv.DictReader(f, delimiter="\t"))
        self.assertEqual([r["part"] for r in self.rows], prepare.parts)
        self.assertTrue(all(r["status"] == "open" for r in self.rows))
        for row in self.rows:
            row.update({k: "test" for k, v in row.items() if not v})
            row.update(status="pass", evidence="wire.png", landmark_evidence="marks.png")
        faces = []
        for r in self.routes:
            quad = list(range(len(faces) * 4, len(faces) * 4 + 4))
            faces.append(quad)
            ids = list(map(str, quad))
            r.update(view="rear", reference_crop="ref.png", mesh_crop="wire.png",
                     expected="start > middle > end", observed="start > middle > end",
                     object="Body", trace=" ".join(ids[:3]))
            if r["feature"] in loop_review.CLOSED:
                path = "start > above > opposite > below > start"
                r.update(expected=path, observed=path, trace=" ".join(ids + ids[:1]))
        # Stand-ins exercise file checks only. There is no visual verdict in a unit test.
        for name in ["wire.png", "marks.png", "ref.png"]:
            (out / name).write_text(name)
        self.blend = out / "test.blend"
        self.blend.write_bytes(b"reviewed checkpoint")
        digest = hashlib.sha256(self.blend.read_bytes()).hexdigest()
        targets = [dict(side=s, height_pct=h, width=".25", depth=".30", width_error=".01",
                        depth_error=".01", source="fixture") for s, h in prepare.STATIONS]
        write_rows(out / "ankles.tsv", targets)
        foot = dict(ankle={h: [.25, .30] for _, h in prepare.STATIONS},
                    heel=dict(area_mm2=100), ball=dict(area_mm2=150))
        hand = dict(wrist=dict(turns_deg=[[0]*13]*2))
        (out / "geometry.json").write_text(json.dumps(dict(
            blend_sha256=digest, feet=dict(L=foot, R=foot), hands=dict(L=hand, R=hand))))
        (out / "geometry.topology.json").write_text(json.dumps(
            dict(blend_sha256=digest, faces={"Body": faces})))
        self.save()
        prepare.check(out, pairs=True)

    def save(self):
        write_rows(self.out / "review.tsv", self.rows)
        write_rows(self.out / "routes.tsv", self.routes)

    def test_paired_evidence_and_unresolved_status(self):
        prepare.check(self.out, self.blend)
        page = (self.out / self.rows[1]["loop_evidence"]).read_text(encoding="utf8")
        self.assertLess(page.index("ref.png"), page.index("wire.png"))
        self.rows[1]["status"] = "rework"
        self.save()
        with self.assertRaisesRegex(SystemExit, "Jaw line: status"):
            prepare.check(self.out, self.blend)

    def test_missing_head_route(self):
        self.routes = [r for r in self.routes if r["feature"] != "neck diagonal"]
        self.save()
        with self.assertRaisesRegex(SystemExit, "Jaw line: missing neck diagonal"):
            prepare.check(self.out, self.blend)

    def test_same_rail_cannot_stand_in_for_two_fingers(self):
        by_name = {r["feature"]: r for r in self.routes}
        by_name["middle"]["trace"] = " ".join(reversed(by_name["index"]["trace"].split()))
        self.save()
        prepare.check(self.out, pairs=True)
        with self.assertRaisesRegex(SystemExit, "same entire rail already used for index"):
            prepare.check(self.out, self.blend)

    def test_candidate_only_and_stale_evidence(self):
        (self.out / "wire.png").write_bytes(b"modified crop")
        with self.assertRaisesRegex(SystemExit, "regenerate"):
            prepare.check(self.out, self.blend)
        (self.out / "ref.png").write_bytes((self.out / "wire.png").read_bytes())
        with self.assertRaisesRegex(SystemExit, "identical reference"):
            prepare.check(self.out, pairs=True)

    def test_mixed_checkpoints(self):
        self.blend.write_bytes(b"newer save")
        with self.assertRaisesRegex(SystemExit, "changed Blender file"):
            prepare.check(self.out, self.blend)
        (self.out / "geometry.json").write_text(json.dumps(dict(blend_sha256="other")))
        with self.assertRaisesRegex(SystemExit, "different saves"):
            prepare.check(self.out, self.blend)

    def test_swollen_ankle_on_one_side(self):
        path = self.out / "geometry.json"
        audit = json.loads(path.read_text())
        audit["feet"]["R"]["ankle"]["30"][0] = .34
        path.write_text(json.dumps(audit))
        with self.assertRaisesRegex(SystemExit, "R ankle at 30% width"):
            prepare.check(self.out, self.blend)


if __name__ == "__main__":
    unittest.main()
