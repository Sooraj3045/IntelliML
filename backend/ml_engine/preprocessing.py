"""Shared data loading, validation and preprocessing for every model family."""
import pandas as pd
from scipy import sparse
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

TASKS = ("classification", "regression")
RANDOM_STATE = 42


def build_preprocessor(X: pd.DataFrame) -> ColumnTransformer:
    """Impute + scale numeric columns, impute + one-hot encode the rest."""
    numeric = X.select_dtypes(include=["number"]).columns.tolist()
    categorical = X.select_dtypes(exclude=["number"]).columns.tolist()
    transformers = []
    if numeric:
        transformers.append(("numeric", Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]), numeric))
    if categorical:
        transformers.append(("categorical", Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]), categorical))
    return ColumnTransformer(transformers)


def load_split(csv_path, target_column, task):
    """Read the CSV, validate it and return X_train, X_test, y_train, y_test."""
    if task not in TASKS:
        raise ValueError("Task must be 'classification' or 'regression'.")
    frame = pd.read_csv(csv_path)
    if target_column not in frame.columns:
        raise ValueError("Target column was not found.")
    if len(frame) < 10:
        raise ValueError("Please upload at least 10 rows.")
    frame = frame.dropna(subset=[target_column])
    if frame[target_column].nunique() < 2:
        raise ValueError("The target column must contain at least two distinct values.")
    X, y = frame.drop(columns=[target_column]), frame[target_column]
    if X.shape[1] == 0:
        raise ValueError("The dataset needs at least one feature column.")
    if task == "regression" and not pd.api.types.is_numeric_dtype(y):
        raise ValueError("Regression needs a numeric target column.")
    stratify = y if task == "classification" and y.value_counts().min() >= 2 else None
    return train_test_split(X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=stratify)


def to_dense(matrix):
    """Neural networks need dense float32 input; one-hot output may be sparse."""
    if sparse.issparse(matrix):
        matrix = matrix.toarray()
    return matrix.astype("float32")
