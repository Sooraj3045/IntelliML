import os
import unittest
import unittest.mock

from django.test import SimpleTestCase

from ml_engine import deep_learning
from ml_engine.trainer import train_model
from .helpers import write_csv

HAS_TORCH = deep_learning.framework_available("pytorch")
HAS_TF = deep_learning.framework_available("tensorflow")


class DeepLearningMixin:
    algorithm = ""
    framework = ""

    def run_task(self, task):
        path = write_csv(task=task, missing=True)
        self.addCleanup(os.remove, path)
        return train_model(path, "target", task, self.algorithm)

    def test_classification(self):
        metrics, details = self.run_task("classification")
        self.assertGreater(metrics["accuracy"], 0.7)
        self.assertEqual(details["framework"], self.framework)
        self.assertEqual(len(details["loss_history"]), deep_learning.EPOCHS)
        self.assertLess(details["loss_history"][-1], details["loss_history"][0])

    def test_regression(self):
        metrics, details = self.run_task("regression")
        self.assertGreater(metrics["r2"], 0.5)
        self.assertEqual(details["framework"], self.framework)


@unittest.skipUnless(HAS_TORCH, "PyTorch not installed")
class PyTorchTests(DeepLearningMixin, SimpleTestCase):
    algorithm, framework = "pytorch_mlp", "pytorch"


@unittest.skipUnless(HAS_TF, "TensorFlow not installed")
class TensorFlowTests(DeepLearningMixin, SimpleTestCase):
    algorithm, framework = "tensorflow_mlp", "tensorflow"


class MissingFrameworkTests(SimpleTestCase):
    def test_clear_error_when_framework_missing(self):
        path = write_csv()
        self.addCleanup(os.remove, path)
        with unittest.mock.patch.object(deep_learning, "framework_available", return_value=False):
            with self.assertRaisesMessage(deep_learning.FrameworkUnavailable, "not installed"):
                train_model(path, "target", "classification", "pytorch_mlp")
