import shutil
import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from experiments.models import Dataset, Experiment
from ml_engine.tests.helpers import write_csv

MEDIA = tempfile.mkdtemp()


def csv_upload(path, name="data.csv"):
    with open(path, "rb") as handle:
        return SimpleUploadedFile(name, handle.read(), content_type="text/csv")


@override_settings(MEDIA_ROOT=MEDIA)
class ApiTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def setUp(self):
        self.client = APIClient()

    def upload(self, **kwargs):
        path = write_csv(**kwargs)
        self.addCleanup(__import__("os").remove, path)
        return self.client.post("/api/datasets/", {"file": csv_upload(path)}, format="multipart")

    def test_health(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "ok")

    def test_upload_lists_and_previews_dataset(self):
        response = self.upload()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["rows"], 120)
        self.assertEqual(response.data["column_names"], ["a", "b", "colour", "target"])
        self.assertEqual(len(self.client.get("/api/datasets/").data), 1)
        preview = self.client.get(f"/api/datasets/{response.data['id']}/preview/").data
        self.assertEqual(len(preview["rows"]), 8)
        self.assertEqual(preview["columns"][-1], "target")

    def test_upload_requires_file(self):
        self.assertEqual(self.client.post("/api/datasets/", {}, format="multipart").status_code, 400)

    def test_upload_rejects_non_csv(self):
        bad = SimpleUploadedFile("notes.txt", b"hello", content_type="text/plain")
        response = self.client.post("/api/datasets/", {"file": bad}, format="multipart")
        self.assertEqual(response.status_code, 400)
        self.assertIn("CSV", response.data["error"])

    def test_upload_rejects_oversized_file(self):
        big = SimpleUploadedFile("big.csv", b"a,b\n" + b"1,2\n" * (3 * 1024 * 1024), content_type="text/csv")
        response = self.client.post("/api/datasets/", {"file": big}, format="multipart")
        self.assertEqual(response.status_code, 400)
        self.assertIn("10 MB", response.data["error"])

    def test_upload_rejects_single_column_and_cleans_up(self):
        bad = SimpleUploadedFile("one.csv", b"a\n1\n2\n", content_type="text/csv")
        response = self.client.post("/api/datasets/", {"file": bad}, format="multipart")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Dataset.objects.count(), 0)

    def test_preview_unknown_dataset_is_404(self):
        self.assertEqual(self.client.get("/api/datasets/999/preview/").status_code, 404)

    def test_train_experiment_and_list_history(self):
        dataset_id = self.upload().data["id"]
        payload = {"dataset": dataset_id, "target_column": "target",
                   "task": "classification", "algorithm": "random_forest"}
        response = self.client.post("/api/experiments/", payload, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        self.assertIn("accuracy", response.data["metrics"])
        self.assertEqual(response.data["details"]["framework"], "scikit-learn")
        self.assertEqual(Experiment.objects.count(), 1)
        listed = self.client.get("/api/experiments/").data
        self.assertEqual(listed[0]["dataset_name"], "data.csv")

    def test_train_regression_experiment(self):
        dataset_id = self.upload(task="regression").data["id"]
        response = self.client.post("/api/experiments/", {
            "dataset": dataset_id, "target_column": "target",
            "task": "regression", "algorithm": "linear_regression"}, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        self.assertIn("r2", response.data["metrics"])

    def test_train_rejects_bad_requests(self):
        dataset_id = self.upload().data["id"]
        base = {"dataset": dataset_id, "target_column": "target", "task": "classification", "algorithm": "random_forest"}
        cases = [
            ({**base, "dataset": 999}, 404),
            ({**base, "target_column": "missing"}, 400),
            ({**base, "algorithm": "linear_regression"}, 400),
            ({**base, "task": "clustering"}, 400),
        ]
        for payload, expected in cases:
            self.assertEqual(self.client.post("/api/experiments/", payload, format="json").status_code, expected, payload)
        self.assertEqual(Experiment.objects.count(), 0)

    def test_algorithm_catalogue_endpoint(self):
        data = self.client.get("/api/algorithms/").data
        self.assertEqual(set(data), {"classification", "regression"})
        self.assertTrue(any(a["id"] == "pytorch_mlp" for a in data["classification"]))

    def test_unavailable_framework_returns_clear_400(self):
        from unittest import mock
        from ml_engine import deep_learning
        dataset_id = self.upload().data["id"]
        with mock.patch.object(deep_learning, "framework_available", return_value=False):
            response = self.client.post("/api/experiments/", {
                "dataset": dataset_id, "target_column": "target",
                "task": "classification", "algorithm": "tensorflow_mlp"}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("not installed", response.data["error"])
