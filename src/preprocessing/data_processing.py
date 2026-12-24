import pandas as pd
import numpy as np
from src.config import NUMERICAL_DATA


def clean_dataset(categ_cols: tuple[int, ...] = (3, 4)) -> None:
    # Load raw features and labels
    matrix = np.load(NUMERICAL_DATA / "X.npy")
    vector = np.load(NUMERICAL_DATA / "y.npy").astype(int)

    # Create working copies
    new_matrix = matrix.copy()
    new_vector = vector.copy()

    # Check for NaN values in non-categorical columns and remove rows with NaNs
    non_categ_cols = [j for j in range(new_matrix.shape[1]) if j not in categ_cols]
    nan_mask = np.isnan(new_matrix[:, non_categ_cols]).any(axis=1)
    new_matrix = new_matrix[~nan_mask]
    new_vector = new_vector[~nan_mask]

    # Remove duplicated rows with different labels
    df = pd.DataFrame(new_matrix)
    row_hash = pd.util.hash_pandas_object(df, index=False)
    n_unique_labels = pd.Series(new_vector).groupby(row_hash).transform("nunique")
    conflict_mask = (n_unique_labels > 1).to_numpy()
    new_matrix = new_matrix[~conflict_mask]
    new_vector = new_vector[~conflict_mask]

    # Remove remaining exact duplicate rows from both X and y before splitting
    unique_mask = ~pd.DataFrame(new_matrix).duplicated(keep="first").to_numpy()
    new_matrix = new_matrix[unique_mask]
    new_vector = new_vector[unique_mask]

    # Save cleaned arrays
    np.save(NUMERICAL_DATA / "X_clean.npy", new_matrix)
    np.save(NUMERICAL_DATA / "y_clean.npy", new_vector)

    print(f"Saved X_clean: {new_matrix.shape}, y_clean: {new_vector.shape}")


if __name__ == "__main__":
    clean_dataset()