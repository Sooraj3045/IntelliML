from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

from . import deep_learning
from .metrics import compute_metrics
from .preprocessing import RANDOM_STATE, build_preprocessor, load_split, to_dense

# Factories (not instances) so every run gets a fresh, unfitted estimator.
SKLEARN_MODELS = {
    "classification": {
        "logistic_regression": lambda: LogisticRegression(max_iter=1000),
        "random_forest": lambda: RandomForestClassifier(n_estimators=120, random_state=RANDOM_STATE),
        "decision_tree": lambda: DecisionTreeClassifier(random_state=RANDOM_STATE),
    },
    "regression": {
        "linear_regression": lambda: LinearRegression(),
        "random_forest": lambda: RandomForestRegressor(n_estimators=120, random_state=RANDOM_STATE),
        "decision_tree": lambda: DecisionTreeRegressor(random_state=RANDOM_STATE),
    },
}
DEEP_MODELS = {"pytorch_mlp": ("pytorch", deep_learning.train_pytorch),
               "tensorflow_mlp": ("tensorflow", deep_learning.train_tensorflow)}


def list_algorithms():
    """Catalogue used by the API/UI: every algorithm per task and whether it can run here."""
    catalogue = {}
    for task, models in SKLEARN_MODELS.items():
        entries = [{"id": a, "framework": "scikit-learn", "available": True} for a in models]
        entries += [{"id": a, "framework": fw, "available": deep_learning.framework_available(fw)}
                    for a, (fw, _) in DEEP_MODELS.items()]
        catalogue[task] = entries
    return catalogue


def train_model(csv_path, target_column, task, algorithm):
    """Train one model and return ``(metrics, details)``."""
    if algorithm in DEEP_MODELS:
        framework, runner = DEEP_MODELS[algorithm]
        if not deep_learning.framework_available(framework):
            raise deep_learning.FrameworkUnavailable(
                f"{framework.title()} is not installed on this server (pip install -r requirements-dl.txt).")
        X_train, X_test, y_train, y_test = load_split(csv_path, target_column, task)
        preprocessor = build_preprocessor(X_train)
        Xtr = to_dense(preprocessor.fit_transform(X_train))
        Xte = to_dense(preprocessor.transform(X_test))
        return runner(task, Xtr, Xte, y_train, y_test)

    models = SKLEARN_MODELS.get(task, {})
    if algorithm not in models:
        raise ValueError("Algorithm does not match the selected task.")
    X_train, X_test, y_train, y_test = load_split(csv_path, target_column, task)
    pipeline = Pipeline([("preprocessor", build_preprocessor(X_train)), ("model", models[algorithm]())])
    pipeline.fit(X_train, y_train)
    metrics = compute_metrics(task, y_test, pipeline.predict(X_test))
    return metrics, {"framework": "scikit-learn"}
