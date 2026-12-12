from sklearn.metrics import (accuracy_score, f1_score, mean_absolute_error,
                             mean_squared_error, precision_score, r2_score, recall_score)


def compute_metrics(task, y_true, prediction):
    if task == "classification":
        return {
            "accuracy": round(float(accuracy_score(y_true, prediction)), 4),
            "precision_weighted": round(float(precision_score(y_true, prediction, average="weighted", zero_division=0)), 4),
            "recall_weighted": round(float(recall_score(y_true, prediction, average="weighted", zero_division=0)), 4),
            "f1_weighted": round(float(f1_score(y_true, prediction, average="weighted", zero_division=0)), 4),
            "test_samples": int(len(y_true)),
        }
    return {
        "mae": round(float(mean_absolute_error(y_true, prediction)), 4),
        "rmse": round(float(mean_squared_error(y_true, prediction) ** 0.5), 4),
        "r2": round(float(r2_score(y_true, prediction)), 4),
        "test_samples": int(len(y_true)),
    }
