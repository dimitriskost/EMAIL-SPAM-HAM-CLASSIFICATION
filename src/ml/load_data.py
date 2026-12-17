
import numpy as np
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import joblib
from pathlib import Path


# Fix: Extract preprocessor builder with train-only imputation inside ColumnTransformer
# to prevent data leakage during train/test split and cross-validation
def build_preprocessor(
    n_features: int,
    categ_cols: tuple[int, ...] = (3, 4),
    bool_cols: tuple[int, ...] = (5, 15, 18),
) -> ColumnTransformer:
    continuous_cols = [j for j in range(n_features) if j not in categ_cols + bool_cols]

    transformers = [
        ('num', StandardScaler(), continuous_cols),
    ]

    # Fix: Impute column 3 (day bucket) with median and other categorical columns (e.g., weekday) with mode on train fold only
    median_cat_cols = [c for c in categ_cols if c == 3]
    mode_cat_cols = [c for c in categ_cols if c != 3]

    if median_cat_cols:
        transformers.append((
            'cat_median',
            Pipeline([
                ('imputer', SimpleImputer(strategy='median')),
                ('ohe', OneHotEncoder(handle_unknown='ignore', sparse_output=False)),
            ]),
            median_cat_cols,
        ))
    if mode_cat_cols:
        transformers.append((
            'cat_mode',
            Pipeline([
                ('imputer', SimpleImputer(strategy='most_frequent')),
                ('ohe', OneHotEncoder(handle_unknown='ignore', sparse_output=False)),
            ]),
            mode_cat_cols,
        ))

    transformers.append(('bool', 'passthrough', list(bool_cols)))
    return ColumnTransformer(transformers)


# Fix: Correct type annotation from np.array (function) to np.ndarray and remove unused os import
def load_data(
    X: np.ndarray,
    categ_cols: tuple[int, ...] = (3, 4),
    bool_cols: tuple[int, ...] = (5, 15, 18),
    preprocessor=None,
    save_path=None,
):
    """"""
    X = X.astype(np.float64).copy()
    # Fix: Validate no Inf values anywhere and no NaNs in non-categorical columns (categorical NaNs are imputed by the pipeline)
    non_categ_cols = [j for j in range(X.shape[1]) if j not in categ_cols]
    assert not np.isinf(X).any() and not np.isnan(X[:, non_categ_cols]).any(), "dirty input"

    if preprocessor is not None:
        return preprocessor.transform(X)

    preprocessor = build_preprocessor(X.shape[1], categ_cols=categ_cols, bool_cols=bool_cols)
    X_t = preprocessor.fit_transform(X)

    if save_path is not None:
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(preprocessor, save_path)

    return X_t, preprocessor


if __name__ == "__main__":
    from src.config import NUMERICAL_DATA, MODELS
    X_train = np.load(NUMERICAL_DATA / "X_train.npy")

    load_data(X_train, categ_cols=(3, 4), bool_cols=(5, 15, 18), save_path=MODELS / "loader.joblib")