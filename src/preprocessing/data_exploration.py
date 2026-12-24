import pandas as pd
import numpy as np
from src.config import NUMERICAL_DATA, DOCS_DIR
import matplotlib.pyplot as plt
import seaborn as sns


if __name__ == "__main__":
    # Load features and labels
    X = np.load(NUMERICAL_DATA / "X.npy")
    y = np.load(NUMERICAL_DATA / "y.npy")
    df = pd.DataFrame(X)

    # Print summary statistics
    print(df.describe().T.round(2))

    # Check missing values per column
    print(df.isnull().sum())
    print(np.isnan(y).sum())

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

    # Exclude binary and categorical features for plots (we assume 10 unique values is a reasonable threshold)
    data = df.loc[:, df.nunique() > 10]  
    data = data[~dup_mask]  # Exclude duplicates for visualization

    # Visualize the distribution of each feature
    fig, axes = plt.subplots(nrows=len(data.columns)//3+1, ncols=3, figsize=(15, 20))
    axes = axes.flatten()

    for i, col in enumerate(data.columns):
        sns.boxplot(data=data, x=col, ax=axes[i])
        axes[i].set_title(f"Feature {col}")
    plt.tight_layout()
    plt.savefig(DOCS_DIR / "feature_boxplots.png")

    plt.figure(figsize=(12, 10))
    sns.heatmap(data=data.corr(), annot=True, fmt=".2f", cmap="coolwarm")
    plt.savefig(DOCS_DIR / "feature_correlation_heatmap.png")

