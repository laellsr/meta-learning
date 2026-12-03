"""Pipeline de meta-aprendizagem com transformação do meta-alvo.

Mudanças em relação ao FINAL.ipynb:
* CV repetida (3×5) no nível meta em vez de uma única 5-fold;
* imputação/padronização das meta-features dentro do fold (sem vazamento);
* dois regimes de hiperparâmetros: ``default`` (idêntico ao FINAL, para
  replicar o resultado antigo) e ``tuned`` (GridSearchCV interno, 3 folds,
  ajustado separadamente para cada transformação do alvo → comparação justa);
* duas famílias de transformação do meta-alvo:
  - **por coluna** (por algoritmo, através dos datasets — o que o FINAL fazia):
    Standard, MinMax, Robust, Quantile;
  - **por linha** (por dataset, através dos algoritmos — desempenho relativo,
    comum na literatura de seleção de algoritmos): Row-MinMax e Row-Z.
    Não são invertíveis: só métricas de ranking/nível base se aplicam (MAE = NaN);
* predições NÃO são recortadas em [0, 1] antes do ranking (o recorte criava
  empates artificiais em 1.0 que o argmax resolvia sempre a favor do 1º algoritmo).
"""
from __future__ import annotations

import itertools
import warnings

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import spearmanr
from sklearn.base import BaseEstimator, TransformerMixin, clone
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV, KFold, RepeatedKFold
from sklearn.multioutput import MultiOutputRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import (MinMaxScaler, QuantileTransformer,
                                   RobustScaler, StandardScaler)
from sklearn.svm import SVR

from . import config as C

# ── Transformações do meta-alvo ─────────────────────────────────────────────


class RowScaler(BaseEstimator, TransformerMixin):
    """Escala cada linha (dataset) entre os algoritmos. Sem estado → sem vazamento."""

    def __init__(self, kind: str = "minmax"):
        self.kind = kind

    def fit(self, Y, y=None):
        return self

    def transform(self, Y):
        Y = np.asarray(Y, dtype=float)
        if self.kind == "minmax":
            lo = Y.min(axis=1, keepdims=True)
            rng = Y.max(axis=1, keepdims=True) - lo
            return (Y - lo) / np.where(rng < 1e-12, 1.0, rng)
        mu = Y.mean(axis=1, keepdims=True)
        sd = Y.std(axis=1, keepdims=True)
        return (Y - mu) / np.where(sd < 1e-12, 1.0, sd)

    def inverse_transform(self, Y):
        return np.asarray(Y, dtype=float)       # não invertível: fica na escala relativa


TRANSFORMS = {
    "Baseline":       (lambda: None, True),
    "Standard":       (lambda: StandardScaler(), True),
    "MinMax":         (lambda: MinMaxScaler(), True),
    "Robust":         (lambda: RobustScaler(), True),
    "Quantile":       (lambda: QuantileTransformer(output_distribution="normal",
                                                   n_quantiles=100, random_state=C.SEED), True),
    "Row-MinMax":     (lambda: RowScaler("minmax"), False),
    "Row-Z":          (lambda: RowScaler("z"), False),
}
TRANSFORM_NAMES = list(TRANSFORMS)
INVERTIBLE = {k for k, (_, inv) in TRANSFORMS.items() if inv}

# ── Meta-modelos ────────────────────────────────────────────────────────────


def make_model(name: str, regime: str):
    s = C.SEED
    if name == "Ridge":
        return Ridge(alpha=1.0)
    if name == "SVR":
        return MultiOutputRegressor(SVR(kernel="rbf", C=1.0, epsilon=0.1))
    if name == "RandomForest":
        return RandomForestRegressor(n_estimators=100, random_state=s, n_jobs=1)
    if name == "MLP":
        return MLPRegressor(hidden_layer_sizes=(16, 8), solver="adam",
                            max_iter=2000 if regime == "default" else 1000,
                            random_state=s)
    if name == "KNN":
        return KNeighborsRegressor(n_neighbors=5)
    raise ValueError(name)


GRIDS = {
    "Ridge": {"model__alpha": [0.01, 0.1, 1.0, 10.0, 100.0]},
    "SVR": {"model__estimator__C": [0.1, 1.0, 10.0],
            "model__estimator__epsilon": [0.01, 0.1]},
    "RandomForest": {"model__max_features": [1.0, 0.5, "sqrt"],
                     "model__min_samples_leaf": [1, 5]},
    "MLP": {"model__hidden_layer_sizes": [(16, 8), (64, 32)],
            "model__alpha": [1e-4, 1e-2],
            "model__learning_rate_init": [1e-3, 1e-2]},
    "KNN": {"model__n_neighbors": [3, 5, 10, 20],
            "model__weights": ["uniform", "distance"]},
}
MODEL_NAMES = list(GRIDS)
REGIMES = ["default", "tuned"]


def build_estimator(model: str, transform: str, regime: str):
    x_pipe = Pipeline([("impute", SimpleImputer(strategy="median")),
                       ("scale", StandardScaler()),
                       ("model", make_model(model, regime))])
    make_t, _ = TRANSFORMS[transform]
    t = make_t()
    est = x_pipe if t is None else TransformedTargetRegressor(
        regressor=x_pipe, transformer=t, check_inverse=False)
    if regime == "default":
        return est
    grid = GRIDS[model]
    if t is not None:
        grid = {f"regressor__{k}": v for k, v in grid.items()}
    return GridSearchCV(est, grid, scoring=row_spearman_scorer,
                        cv=KFold(C.INNER_CV_FOLDS, shuffle=True, random_state=C.SEED),
                        n_jobs=1, error_score=-1.0)

# ── Métricas por dataset ────────────────────────────────────────────────────


def spearman_rows(Yt: np.ndarray, Yp: np.ndarray) -> np.ndarray:
    out = np.empty(len(Yt))
    for i, (t, p) in enumerate(zip(Yt, Yp)):
        r = spearmanr(t, p).statistic if np.ptp(p) > 0 and np.ptp(t) > 0 else np.nan
        out[i] = 0.0 if np.isnan(r) else r     # predição constante = sem informação
    return out


def row_spearman_scorer(estimator, X, Y):
    return float(np.mean(spearman_rows(np.asarray(Y), estimator.predict(X))))


def row_metrics(Yt: np.ndarray, Yp: np.ndarray, invertible: bool, sbs_idx: int) -> dict:
    """Métricas por dataset (linha). Yp está na escala original se ``invertible``."""
    sel = np.argmax(Yp, axis=1)
    f1_sel = Yt[np.arange(len(Yt)), sel]
    vbs = Yt.max(axis=1)
    out = {
        "spearman": spearman_rows(Yt, Yp),
        # Acc@1 com empates: acerto se o escolhido está entre os melhores.
        "acc1": (f1_sel >= vbs - C.TIE_TOL).astype(float),
        # Acc@1 prática: escolhido a no máximo δ do melhor (δ = C.PRACTICAL_TOL).
        "acc1_tol": (f1_sel >= vbs - C.PRACTICAL_TOL).astype(float),
        "f1_sel": f1_sel,
        "regret": vbs - f1_sel,
        "vbs": vbs,
        "sbs": Yt[:, sbs_idx],
        "random": Yt.mean(axis=1),
    }
    if invertible:
        Yc = np.clip(Yp, 0.0, 1.0)
        out["mae"] = np.abs(Yt - Yc).mean(axis=1)
        out["rmse"] = np.sqrt(((Yt - Yc) ** 2).mean(axis=1))
    else:
        out["mae"] = out["rmse"] = np.full(len(Yt), np.nan)
    return out

# ── Execução ────────────────────────────────────────────────────────────────


def _run_task(regime, model, transform, rep, fold, tr, te, X, Y):
    warnings.filterwarnings("ignore")
    est = build_estimator(model, transform, regime)
    est.fit(X[tr], Y[tr])
    Yp = np.asarray(est.predict(X[te]), dtype=float).reshape(len(te), -1)
    sbs_idx = int(np.argmax(Y[tr].mean(axis=0)))         # Single Best do treino
    m = row_metrics(Y[te], Yp, transform in INVERTIBLE, sbs_idx)
    params = getattr(est, "best_params_", None)
    rows = pd.DataFrame(m)
    rows["ds_idx"] = te
    rows[["regime", "model", "transform", "rep", "fold"]] = regime, model, transform, rep, fold
    rows["best_params"] = str(params) if params else ""
    return rows


def prepare_meta_dataset(X_meta: pd.DataFrame, Y_meta: pd.DataFrame):
    idx = X_meta.index.intersection(Y_meta.dropna().index)
    X = X_meta.loc[idx]
    # Remove meta-features quase vazias ou constantes (decisão não supervisionada e
    # sem usar o alvo; imputação fica para dentro do fold).
    X = X.loc[:, (X.notna().mean() >= 0.8) & (X.nunique() > 1)]
    Xa = np.clip(X.to_numpy(dtype=float), -1e10, 1e10)
    return idx, X.columns, Xa, Y_meta.loc[idx].to_numpy(dtype=float)


def run_meta(X_meta: pd.DataFrame, Y_meta: pd.DataFrame,
             regimes=REGIMES, models=MODEL_NAMES, transforms=TRANSFORM_NAMES,
             tag: str = "", verbose: bool = True) -> pd.DataFrame:
    idx, _, X, Y = prepare_meta_dataset(X_meta, Y_meta)
    rkf = RepeatedKFold(n_splits=C.META_CV_FOLDS, n_repeats=C.META_CV_REPEATS,
                        random_state=C.SEED)
    splits = [(i // C.META_CV_FOLDS, i % C.META_CV_FOLDS, tr, te)
              for i, (tr, te) in enumerate(rkf.split(X))]
    tasks = [(rg, m, t, rep, f, tr, te)
             for rg, m, t in itertools.product(regimes, models, transforms)
             for rep, f, tr, te in splits]
    if verbose:
        print(f"Nível meta: {len(idx)} datasets × {X.shape[1]} meta-features × {Y.shape[1]} algoritmos")
        print(f"{len(tasks)} tarefas (regimes × modelos × transformações × folds) em {C.N_JOBS} núcleos")
    # Ordena as tarefas mais caras primeiro (MLP/RF ajustados) para balancear o pool.
    cost = {"MLP": 3, "RandomForest": 2, "SVR": 1, "KNN": 0, "Ridge": 0}
    tasks.sort(key=lambda t: (t[0] == "tuned", cost[t[1]]), reverse=True)
    out = Parallel(n_jobs=C.N_JOBS, verbose=5 if verbose else 0)(
        delayed(_run_task)(*t, X, Y) for t in tasks)
    df = pd.concat(out, ignore_index=True)
    df["dataset"] = np.asarray(idx)[df["ds_idx"].to_numpy()]
    df.to_parquet(C.RESULTADOS / f"predicoes_por_fold{tag}.parquet", index=False)
    return df


METRICS = ["mae", "rmse", "spearman", "acc1", "acc1_tol", "f1_sel", "regret"]


def per_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Média das repetições → uma linha por (regime, modelo, transformação, dataset)."""
    cols = METRICS + ["vbs", "sbs", "random"]
    return (df.groupby(["regime", "model", "transform", "dataset"], observed=True)[cols]
              .mean().reset_index())


def summary(pdf: pd.DataFrame) -> pd.DataFrame:
    g = pdf.groupby(["regime", "model", "transform"], observed=True)
    s = g[METRICS + ["vbs", "sbs", "random"]].mean()
    # Fração da lacuna SBS→VBS fechada (ASlib): 1 = oráculo, 0 = Single Best, <0 = pior que SBS.
    s["closed_gap"] = (s["f1_sel"] - s["sbs"]) / (s["vbs"] - s["sbs"])
    s = s.reset_index()
    s["transform"] = pd.Categorical(s["transform"], TRANSFORM_NAMES, ordered=True)
    s["model"] = pd.Categorical(s["model"], MODEL_NAMES, ordered=True)
    return s.sort_values(["regime", "model", "transform"]).reset_index(drop=True)
