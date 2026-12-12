"""Tabular neural networks in PyTorch and TensorFlow/Keras.

Both frameworks are imported lazily so the API still starts (and the
scikit-learn workflow still works) when they are not installed.
"""
import importlib.util

import numpy as np
from sklearn.preprocessing import LabelEncoder

from .metrics import compute_metrics
from .preprocessing import RANDOM_STATE

HIDDEN_UNITS = (64, 32)
EPOCHS = 40
BATCH_SIZE = 32
LEARNING_RATE = 1e-3


class FrameworkUnavailable(ValueError):
    """Raised when a deep-learning framework is not installed."""


def framework_available(name):
    module = {"pytorch": "torch", "tensorflow": "tensorflow"}[name]
    return importlib.util.find_spec(module) is not None


def _prepare_targets(task, y_train, y_test):
    """Classification -> integer labels; regression -> standardised floats."""
    if task == "classification":
        encoder = LabelEncoder().fit(np.concatenate([np.asarray(y_train), np.asarray(y_test)]))
        return encoder.transform(y_train), encoder.transform(y_test), len(encoder.classes_), None
    y_train = np.asarray(y_train, dtype="float32")
    mean, std = float(y_train.mean()), float(y_train.std()) or 1.0
    return (y_train - mean) / std, np.asarray(y_test, dtype="float32"), 1, (mean, std)


def _finish(task, y_test, raw_prediction, scale, n_classes, history, framework):
    if task == "classification":
        prediction = raw_prediction.argmax(axis=1)
    else:
        mean, std = scale
        prediction = raw_prediction.reshape(-1) * std + mean
    metrics = compute_metrics(task, y_test, prediction)
    details = {"framework": framework, "epochs": EPOCHS, "hidden_units": list(HIDDEN_UNITS),
               "loss_history": [round(float(v), 5) for v in history]}
    return metrics, details


def train_pytorch(task, X_train, X_test, y_train, y_test):
    if not framework_available("pytorch"):
        raise FrameworkUnavailable("PyTorch is not installed on this server (pip install -r requirements-dl.txt).")
    import torch
    from torch import nn

    torch.manual_seed(RANDOM_STATE)
    y_tr, y_te, n_out, scale = _prepare_targets(task, y_train, y_test)
    layers, width = [], X_train.shape[1]
    for units in HIDDEN_UNITS:
        layers += [nn.Linear(width, units), nn.ReLU()]
        width = units
    model = nn.Sequential(*layers, nn.Linear(width, n_out))
    loss_fn = nn.CrossEntropyLoss() if task == "classification" else nn.MSELoss()
    optimiser = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)

    features = torch.from_numpy(X_train)
    targets = torch.from_numpy(y_tr.astype("int64" if task == "classification" else "float32"))
    if task == "regression":
        targets = targets.unsqueeze(1)
    generator = torch.Generator().manual_seed(RANDOM_STATE)

    history = []
    for _ in range(EPOCHS):
        model.train()
        order = torch.randperm(len(features), generator=generator)
        total = 0.0
        for start in range(0, len(order), BATCH_SIZE):
            idx = order[start:start + BATCH_SIZE]
            optimiser.zero_grad()
            loss = loss_fn(model(features[idx]), targets[idx])
            loss.backward()
            optimiser.step()
            total += loss.item() * len(idx)
        history.append(total / len(features))

    model.eval()
    with torch.no_grad():
        raw = model(torch.from_numpy(X_test)).numpy()
    return _finish(task, y_te, raw, scale, n_out, history, "pytorch")


def train_tensorflow(task, X_train, X_test, y_train, y_test):
    if not framework_available("tensorflow"):
        raise FrameworkUnavailable("TensorFlow is not installed on this server (pip install -r requirements-dl.txt).")
    import os
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
    import tensorflow as tf
    from tensorflow import keras

    keras.utils.set_random_seed(RANDOM_STATE)
    y_tr, y_te, n_out, scale = _prepare_targets(task, y_train, y_test)
    model = keras.Sequential(
        [keras.layers.Input(shape=(X_train.shape[1],))]
        + [keras.layers.Dense(units, activation="relu") for units in HIDDEN_UNITS]
        + [keras.layers.Dense(n_out)]
    )
    loss = (keras.losses.SparseCategoricalCrossentropy(from_logits=True)
            if task == "classification" else keras.losses.MeanSquaredError())
    model.compile(optimizer=keras.optimizers.Adam(LEARNING_RATE), loss=loss)
    fit = model.fit(X_train, y_tr, epochs=EPOCHS, batch_size=BATCH_SIZE, verbose=0, shuffle=True)
    raw = model.predict(X_test, verbose=0)
    tf.keras.backend.clear_session()
    return _finish(task, y_te, raw, scale, n_out, fit.history["loss"], "tensorflow")
