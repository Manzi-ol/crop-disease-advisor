import os
import unittest
from unittest import mock

from advisor import CROPS, PROBLEMS, SYMPTOMS, diagnose
from app import app


class AdvisorTests(unittest.TestCase):
    def test_dataset_covers_all_crops(self):
        self.assertGreaterEqual(len(PROBLEMS), 10)
        self.assertEqual({p["crop"] for p in PROBLEMS}, set(CROPS))

    def test_tomato_early_blight_ranks_first(self):
        result = diagnose("tomato", ["leaf_spots", "yellow_leaves", "brown_spots"])
        self.assertEqual(result["matches"][0]["id"], "tomato-early-blight")
        self.assertEqual(result["matches"][0]["score"], 100)

    def test_crop_filter_excludes_other_crops(self):
        result = diagnose("maize", ["holes_in_leaves", "insects_visible"])
        self.assertEqual(result["matches"][0]["id"], "maize-fall-armyworm")
        self.assertTrue(all(m["id"].startswith("maize") for m in result["matches"]))

    def test_actions_and_prevention_present(self):
        result = diagnose("bean", ["mosaic_pattern"])
        match = result["matches"][0]
        self.assertGreaterEqual(len(match["actions"]), 3)
        self.assertTrue(match["prevention"])
        self.assertIn("curling_leaves", match["also_look_for"])

    def test_unknown_symptom_rejected(self):
        with self.assertRaises(ValueError):
            diagnose("tomato", ["purple_sparkles"])

    def test_unknown_crop_rejected(self):
        with self.assertRaises(ValueError):
            diagnose("banana", ["leaf_spots"])

    def test_empty_symptoms_rejected(self):
        with self.assertRaises(ValueError):
            diagnose("tomato", [])

    def test_limit_is_respected(self):
        result = diagnose("tomato", ["leaf_spots", "brown_spots", "fruit_rot"], limit=1)
        self.assertEqual(len(result["matches"]), 1)

    def test_no_match_returns_advice(self):
        result = diagnose("cabbage", ["fruit_rot"])
        self.assertEqual(result["count"], 0)
        self.assertIn("extension officer", result["advice"])

    def test_symptom_labels_exist(self):
        for problem in PROBLEMS:
            for key in problem["symptoms"]:
                self.assertIn(key, SYMPTOMS)


class AdvisorApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_index_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Crop Disease Advisor", response.data)

    def test_options(self):
        data = self.client.get("/api/options").get_json()
        self.assertEqual(data["crops"], CROPS)
        self.assertEqual(len(data["symptoms"]), len(SYMPTOMS))

    def test_diagnose_endpoint(self):
        response = self.client.post(
            "/api/diagnose", json={"crop": "potato", "symptoms": ["wilting", "dark_stems"]}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["matches"][0]["id"], "potato-blackleg")

    def test_diagnose_validation(self):
        response = self.client.post("/api/diagnose", json={"crop": "tomato", "symptoms": []})
        self.assertEqual(response.status_code, 400)

    def test_vision_without_key(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            response = self.client.post(
                "/api/vision", json={"crop": "tomato", "image_base64": "abc"}
            )
        self.assertEqual(response.status_code, 503)


if __name__ == "__main__":
    unittest.main()