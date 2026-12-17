"""screening.py 的打标与评分单元测试（stdlib unittest，无需额外依赖）。

运行：
    cd pipeline && python3 -m unittest test_screening -v
"""

import unittest

import common
import screening


class TestInferModality(unittest.TestCase):
    def test_omega_not_meg(self):
        self.assertIsNone(screening.infer_modality("omega"))

    def test_meg(self):
        self.assertEqual(screening.infer_modality("MEG"), "meg")

    def test_mri_vs_fmri(self):
        self.assertEqual(screening.infer_modality("mri"), "fmri")
        self.assertEqual(screening.infer_modality("fmri"), "fmri")
        self.assertEqual(screening.infer_modality("functional MRI"), "fmri")

    def test_eeg_fmri_priority(self):
        self.assertEqual(screening.infer_modality("eeg-fmri"), "fmri")

    def test_calcium_imaging(self):
        self.assertEqual(screening.infer_modality("cell population imaging"), "calcium_imaging")

    def test_connectomics(self):
        self.assertEqual(screening.infer_modality("electron microscopy"), "connectomics")

    def test_electrophysiology(self):
        self.assertEqual(screening.infer_modality("electrophysiological approach"), "electrophysiology")


class TestInferPcTags(unittest.TestCase):
    def test_e3_imaging_visual(self):
        tags = screening.infer_pc_tags("natural scenes during two-photon calcium imaging", "calcium_imaging")
        self.assertIn("E1", tags["efficient_coding"])
        self.assertIn("E3", tags["efficient_coding"])

    def test_e3_not_for_electrophysiology(self):
        tags = screening.infer_pc_tags("natural scenes recording", "electrophysiology")
        self.assertIn("E1", tags["efficient_coding"])
        self.assertNotIn("E3", tags["efficient_coding"])

    def test_e3_movie_clips_imaging_vs_nonimaging(self):
        fmri = screening.infer_pc_tags("responses to naturalistic movie clips", "fmri")
        self.assertIn("E3", fmri["efficient_coding"])
        self.assertIn("P1", fmri["predictive_coding"])

        eeg = screening.infer_pc_tags("responses to naturalistic movie clips", "eeg")
        self.assertNotIn("E3", eeg["efficient_coding"])
        self.assertIn("P1", eeg["predictive_coding"])

    def test_e3_auditory_imaging(self):
        tags = screening.infer_pc_tags("natural speech listening", "fmri")
        self.assertIn("E1", tags["efficient_coding"])
        self.assertIn("E3", tags["efficient_coding"])

    def test_e3_auditory_not_for_electrophysiology(self):
        tags = screening.infer_pc_tags("natural speech recording", "electrophysiology")
        self.assertIn("E1", tags["efficient_coding"])
        self.assertNotIn("E3", tags["efficient_coding"])

    def test_oddball_p2(self):
        tags = screening.infer_pc_tags("auditory oddball EEG mismatch negativity", "eeg")
        self.assertIn("P2", tags["predictive_coding"])

    def test_laminar_p4(self):
        tags = screening.infer_pc_tags("laminar recording with top-down feedback", "electrophysiology")
        self.assertIn("P4", tags["predictive_coding"])

    def test_bare_cortex_no_p3(self):
        tags = screening.infer_pc_tags("recording in barrel cortex", "electrophysiology")
        self.assertNotIn("P3", tags["predictive_coding"])


class TestScoring(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = common.load_config()

    def test_fmri_score(self):
        manifest = {
            "modality": "fmri",
            "pc_criteria": {"efficient_coding": ["E1", "E3"], "predictive_coding": ["P1"]},
        }
        _, score = screening.score_conformance(self.cfg, manifest)
        self.assertAlmostEqual(score, 0.462, places=3)

    def test_calcium_score(self):
        manifest = {
            "modality": "calcium_imaging",
            "pc_criteria": {"efficient_coding": ["E1", "E3"], "predictive_coding": ["P1", "P3", "P4"]},
        }
        _, score = screening.score_conformance(self.cfg, manifest)
        self.assertAlmostEqual(score, 0.733, places=3)

    def test_veto_unknown_license(self):
        reasons = screening.check_veto({"license": "", "access": "open", "modality": "fmri"})
        self.assertTrue(any("许可" in r for r in reasons))

    def test_veto_restricted(self):
        reasons = screening.check_veto({"license": "CC-BY-4.0", "access": "restricted", "modality": "fmri"})
        self.assertTrue(any("受限" in r for r in reasons))

    def test_grade(self):
        cfg = {"criteria": {"conformance": {"high_threshold": 0.7, "mid_threshold": 0.4}}}
        self.assertEqual(screening.grade(cfg, 0.8, []), "A")
        self.assertEqual(screening.grade(cfg, 0.5, []), "B")
        self.assertEqual(screening.grade(cfg, 0.3, []), "C")
        self.assertEqual(screening.grade(cfg, 0.9, ["受限数据"]), "C (需人工复核)")


if __name__ == "__main__":
    unittest.main()
