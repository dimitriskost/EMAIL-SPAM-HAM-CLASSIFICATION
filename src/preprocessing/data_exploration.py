import pandas as pd
import numpy as np
from src.config import NUMERICAL_DATA


# Fix: Wrap script execution in __main__ guard so importing this module has no side effects
if __name__ == "__main__":
    # Load features and labels
    X = np.load(NUMERICAL_DATA / "X.npy")
    y = np.load(NUMERICAL_DATA / "y.npy")
    df = pd.DataFrame(X)

    # Print summary statistics
    print(df.describe().T.round(2))

    # Check missing values per column
    print(df.isnull().sum())

    # Count and locate duplicate rows
    dup_mask = df.duplicated(keep="first")
    print(f"Duplicates count: {dup_mask.sum()}")
    print(f"Duplicate indices: {np.where(dup_mask)[0]}")

    # Duplicates whose label differs from the first occurrence of the same row
    key = pd.util.hash_pandas_object(df, index=False)
    first_label = pd.Series(y).groupby(key).transform("first")
    bad_dup = (pd.Series(y) != first_label) & dup_mask
    print(f"Duplicates with a different label: {bad_dup.sum()}")
    print(f"Indices: {np.where(bad_dup)[0]}")
