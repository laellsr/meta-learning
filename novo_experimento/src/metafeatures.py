"""Extração de meta-features (X) com PyMFE.

Mantém os grupos do Experimento 4 (general, statistical, info-theory,
clustering). Diferenças em relação ao FINAL.ipynb:
* paralelizado entre datasets (joblib, todos os núcleos);
* atributos categóricos entram codificados (one-hot) em vez de descartados;
* **não** imputa nem remove meta-features globalmente aqui: isso agora é feito
  dentro de cada fold do nível meta (antes a mediana global vazava do teste
  para o treino).
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from . import config as C
from .coleta import load_dataset

GROUPS = ["general", "statistical", "info-theory", "clustering"]


def _numeric_matrix(X: pd.DataFrame) -> np.ndarray:
    num = X.select_dtypes(include="number")
    num = num.fillna(num.median())
    cat = X.select_dtypes(include="category")
    if cat.shape[1]:
        cat = pd.get_dummies(cat.astype("string").fillna("NA"), drop_first=True, dtype=float)
        num = pd.concat([num, cat], axis=1)
    M = num.to_numpy(dtype=float)
    M = M[:, np.nanstd(M, axis=0) > 1e-12]
    return M


def _extract(key: str) -> dict:
    warnings.filterwarnings("ignore")
    from pymfe.mfe import MFE
    try:
        X, y = load_dataset(key)
        M = _numeric_matrix(X)
        mfe = MFE(groups=GROUPS, random_state=C.SEED)
        mfe.fit(M, y, suppress_warnings=True)
        names, vals = mfe.extract(suppress_warnings=True)
        out = {n: (float(v) if v is not None else np.nan) for n, v in zip(names, vals)}
    except Exception as e:  # noqa: BLE001
        out = {"_erro": str(e)[:120]}
    out["dataset"] = key
    return out


def extract_all(keys: list[str], verbose: bool = True) -> pd.DataFrame:
    rows = Parallel(n_jobs=C.N_JOBS, verbose=5 if verbose else 0)(
        delayed(_extract)(k) for k in keys)
    df = pd.DataFrame(rows).set_index("dataset")
    if "_erro" in df.columns:
        failed = df["_erro"].notna()
        if verbose and failed.any():
            print(f"⚠ {failed.sum()} datasets falharam na extração")
        df = df.loc[~failed].drop(columns="_erro")
    df = df.replace([np.inf, -np.inf], np.nan)
    df.to_csv(C.DADOS / "meta_features.csv")
    return df
