"""Avaliação dos algoritmos de nível base → meta-alvo (Y).

Mudanças em relação ao FINAL.ipynb:
* pré-processamento DENTRO da CV (imputação, one-hot, StandardScaler) —
  antes KNN e SVM rodavam sobre atributos crus, e o meta-alvo refletia a
  escala dos atributos em vez da qualidade do algoritmo;
* 7 algoritmos (inclui Regressão Logística e XGBoost na GPU) → rankings mais
  informativos para Spearman/Acc@1;
* mesmos folds para todos os algoritmos de um dataset;
* salva F1-macro (meta-alvo principal) e acurácia balanceada.
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.compose import ColumnTransformer, make_column_selector
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, f1_score
from sklearn.model_selection import StratifiedKFold
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

from . import config as C
from .coleta import load_dataset

CPU_ALGOS = ["KNN", "DecisionTree", "RandomForest", "GaussianNB", "SVM", "LogReg"]
GPU_ALGOS = ["XGBoost"]
ALGOS = CPU_ALGOS + GPU_ALGOS


def make_preprocessor() -> ColumnTransformer:
    num = make_pipeline(SimpleImputer(strategy="median"), StandardScaler())
    cat = make_pipeline(
        SimpleImputer(strategy="most_frequent"),
        OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=5,
                      sparse_output=False),
    )
    return ColumnTransformer(
        [("num", num, make_column_selector(dtype_include="number")),
         ("cat", cat, make_column_selector(dtype_include="category"))],
        remainder="drop", verbose_feature_names_out=False)


def make_classifier(name: str, use_gpu: bool = C.USE_GPU):
    s = C.SEED
    if name == "KNN":
        return KNeighborsClassifier(n_neighbors=5)
    if name == "DecisionTree":
        return DecisionTreeClassifier(random_state=s)
    if name == "RandomForest":
        return RandomForestClassifier(n_estimators=100, random_state=s, n_jobs=1)
    if name == "GaussianNB":
        return GaussianNB()
    if name == "SVM":
        return SVC(kernel="rbf", random_state=s)
    if name == "LogReg":
        return LogisticRegression(max_iter=2000)
    if name == "XGBoost":
        from xgboost import XGBClassifier
        return XGBClassifier(n_estimators=200, max_depth=6, learning_rate=0.1,
                             tree_method="hist",
                             device=C.GPU_DEVICE if use_gpu else "cpu",
                             n_jobs=1 if use_gpu else 1, random_state=s,
                             verbosity=0)
    raise ValueError(name)


def _evaluate(key: str, algos: list[str], use_gpu: bool) -> list[dict]:
    warnings.filterwarnings("ignore")
    X, y = load_dataset(key)
    cv = StratifiedKFold(n_splits=C.BASE_CV_FOLDS, shuffle=True, random_state=C.SEED)
    rows = []
    for algo in algos:
        f1s, bas = [], []
        try:
            for tr, te in cv.split(X, y):
                # rótulos contíguos 0..k-1 no treino (exigência do XGBoost)
                classes, y_tr = np.unique(y[tr], return_inverse=True)
                pipe = Pipeline([("prep", make_preprocessor()),
                                 ("clf", make_classifier(algo, use_gpu))])
                pipe.fit(X.iloc[tr], y_tr)
                pred = classes[np.asarray(pipe.predict(X.iloc[te])).astype(int)]
                f1s.append(f1_score(y[te], pred, average="macro"))
                bas.append(balanced_accuracy_score(y[te], pred))
            rows.append({"dataset": key, "algo": algo,
                         "f1_macro": float(np.mean(f1s)), "f1_macro_sd": float(np.std(f1s)),
                         "balanced_acc": float(np.mean(bas))})
        except Exception as e:  # noqa: BLE001
            rows.append({"dataset": key, "algo": algo, "f1_macro": np.nan,
                         "f1_macro_sd": np.nan, "balanced_acc": np.nan, "erro": str(e)[:120]})
    return rows


def evaluate_all(keys: list[str], use_gpu: bool = C.USE_GPU, verbose: bool = True) -> pd.DataFrame:
    """Algoritmos de CPU em paralelo (1 dataset por núcleo); XGBoost na GPU em série."""
    cpu = Parallel(n_jobs=C.N_JOBS, verbose=5 if verbose else 0)(
        delayed(_evaluate)(k, CPU_ALGOS, use_gpu) for k in keys)
    if verbose:
        print(f"CPU concluído; avaliando {GPU_ALGOS} {'na GPU' if use_gpu else 'na CPU'}…")
    if use_gpu:
        gpu = [_evaluate(k, GPU_ALGOS, True) for k in keys]
    else:
        gpu = Parallel(n_jobs=C.N_JOBS)(delayed(_evaluate)(k, GPU_ALGOS, False) for k in keys)
    long = pd.DataFrame([r for rs in cpu + gpu for r in rs])
    long.to_csv(C.DADOS / "avaliacao_base_long.csv", index=False)
    Y = long.pivot(index="dataset", columns="algo", values="f1_macro")[ALGOS]
    Y.to_csv(C.DADOS / "meta_target.csv")
    long.pivot(index="dataset", columns="algo", values="balanced_acc")[ALGOS] \
        .to_csv(C.DADOS / "meta_target_balanced_acc.csv")     # análise de sensibilidade
    return Y
