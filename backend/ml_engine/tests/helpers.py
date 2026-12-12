import os
import tempfile

import numpy as np
import pandas as pd


def write_csv(task="classification", rows=120, missing=False, categorical=True):
    """Create a small synthetic CSV and return its path (caller removes it)."""
    rng = np.random.default_rng(0)
    frame = pd.DataFrame({"a": rng.normal(size=rows), "b": rng.normal(size=rows)})
    if categorical:
        frame["colour"] = rng.choice(["red", "green", "blue"], size=rows)
    signal = frame["a"] + 0.5 * frame["b"]
    frame["target"] = (signal > 0).map({True: "yes", False: "no"}) if task == "classification" else signal * 3 + 1
    if missing:
        frame.loc[::7, "a"] = np.nan
        frame.loc[::11, "colour"] = None
    handle, path = tempfile.mkstemp(suffix=".csv")
    os.close(handle)
    frame.to_csv(path, index=False)
    return path
