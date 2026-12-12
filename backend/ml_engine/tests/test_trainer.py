import os
from django.test import SimpleTestCase

from ml_engine.trainer import SKLEARN_MODELS, list_algorithms, train_model
from .helpers import write_csv


class SklearnTrainerTests(SimpleTestCase):
    def setUp(self):
        self.paths = []

    def tearDown(self):
        for p in self.paths:
            os.remove(p)

    def csv(self, **kwargs):
        path = write_csv(**kwargs)
        self.paths.append(path)
        return path

    def test_every_classifier_returns_metrics(self):
        path = self.csv(task="classification")
        for algorithm in SKLEARN_MODELS["classification"]:
            metrics, details = train_model(path, "target", "classification", algorithm)
            self.assertGreater(metrics["accuracy"], 0.7, algorithm)
            self.assertEqual(metrics["test_samples"], 24)
            self.assertEqual(details["framework"], "scikit-learn")

    def test_every_regressor_returns_metrics(self):
        path = self.csv(task="regression")
        for algorithm in SKLEARN_MODELS["regression"]:
            metrics, _ = train_model(path, "target", "regression", algorithm)
            self.assertGreater(metrics["r2"], 0.5, algorithm)
            self.assertIn("rmse", metrics)

    def test_handles_missing_values_and_categoricals(self):
        path = self.csv(task="classification", missing=True)
        metrics, _ = train_model(path, "target", "classification", "random_forest")
        self.assertIn("f1_weighted", metrics)

    def test_numeric_only_dataset(self):
        path = self.csv(task="regression", categorical=False)
        metrics, _ = train_model(path, "target", "regression", "linear_regression")
        self.assertGreater(metrics["r2"], 0.9)

    def test_training_is_deterministic(self):
        path = self.csv(task="classification")
        first, _ = train_model(path, "target", "classification", "random_forest")
        second, _ = train_model(path, "target", "classification", "random_forest")
        self.assertEqual(first, second)

    def test_rejects_unknown_target(self):
        with self.assertRaisesMessage(ValueError, "Target column was not found"):
            train_model(self.csv(), "nope", "classification", "random_forest")

    def test_rejects_algorithm_for_wrong_task(self):
        with self.assertRaisesMessage(ValueError, "Algorithm does not match"):
            train_model(self.csv(task="classification"), "target", "classification", "linear_regression")

    def test_rejects_unknown_task(self):
        with self.assertRaises(ValueError):
            train_model(self.csv(), "target", "clustering", "random_forest")

    def test_rejects_tiny_dataset(self):
        with self.assertRaisesMessage(ValueError, "at least 10 rows"):
            train_model(self.csv(rows=5), "target", "classification", "random_forest")

    def test_rejects_text_target_for_regression(self):
        with self.assertRaisesMessage(ValueError, "numeric target"):
            train_model(self.csv(task="classification"), "target", "regression", "random_forest")


class AlgorithmCatalogueTests(SimpleTestCase):
    def test_catalogue_lists_all_frameworks_for_both_tasks(self):
        catalogue = list_algorithms()
        for task in ("classification", "regression"):
            ids = {a["id"] for a in catalogue[task]}
            self.assertTrue({"random_forest", "pytorch_mlp", "tensorflow_mlp"} <= ids)
        sklearn_entries = [a for a in catalogue["classification"] if a["framework"] == "scikit-learn"]
        self.assertTrue(all(a["available"] for a in sklearn_entries))
