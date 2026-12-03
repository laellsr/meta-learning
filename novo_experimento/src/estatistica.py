"""Testes estatísticos sobre as métricas por dataset.

Protocolo (Demšar 2006; Benavoli et al. 2016, 2017):
* Friedman entre as k transformações, por (regime, meta-modelo) — omnibus;
* principal: Wilcoxon pareado de cada transformação vs. Baseline com
  correção de Holm (o FINAL não corrigia comparações múltiplas) e tamanho de
  efeito rank-biserial pareado;
* relevância prática: teste do sinal bayesiano com ROPE (±0,005 no regret),
  porque com centenas de datasets diferenças irrelevantes viram "significativas";
* ranks médios + diferença crítica de Nemenyi só como apoio visual
  (testes por ranks médios dependem do conjunto comparado — Benavoli 2016).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import friedmanchisquare, rankdata, studentized_range, wilcoxon

from . import config as C

LOWER_IS_BETTER = {"mae": True, "rmse": True, "regret": True,
                   "spearman": False, "acc1": False, "acc1_tol": False, "f1_sel": False}

# Região de equivalência prática por métrica (em unidades da métrica).
ROPE = {"regret": C.PRACTICAL_TOL, "f1_sel": C.PRACTICAL_TOL, "mae": C.PRACTICAL_TOL,
        "rmse": C.PRACTICAL_TOL, "spearman": 0.02}


def bayesian_sign_test(a: np.ndarray, b: np.ndarray, rope: float, lower_is_better: bool,
                       n_samples: int = 50_000, prior: float = 1.0, seed: int = C.SEED) -> dict:
    """Teste do sinal bayesiano com ROPE (Benavoli et al., 2014/2017).

    Classifica cada dataset em 'a melhor', 'equivalente' (|a−b| ≤ rope) ou
    'b melhor'; posteriori Dirichlet(contagens + prior). Retorna a
    probabilidade de cada categoria ser a mais provável.
    """
    d = (b - a) if lower_is_better else (a - b)        # > 0 ⇒ a (transformação) melhor
    counts = np.array([(d > rope).sum(), (np.abs(d) <= rope).sum(), (d < -rope).sum()], float)
    rng = np.random.default_rng(seed)
    theta = rng.dirichlet(counts + prior, size=n_samples)
    win = np.bincount(theta.argmax(axis=1), minlength=3) / n_samples
    return {"P_melhor": win[0], "P_equivalente": win[1], "P_pior": win[2]}


def holm(pvals: np.ndarray) -> np.ndarray:
    p = np.asarray(pvals, dtype=float)
    out = np.full_like(p, np.nan)
    ok = ~np.isnan(p)
    pv = p[ok]
    order = np.argsort(pv)
    m = len(pv)
    adj = np.maximum.accumulate((m - np.arange(m)) * pv[order])
    res = np.empty(m)
    res[order] = np.minimum(adj, 1.0)
    out[ok] = res
    return out


def rank_biserial(a: np.ndarray, b: np.ndarray) -> float:
    d = a - b
    d = d[d != 0]
    if len(d) == 0:
        return 0.0
    r = rankdata(np.abs(d))
    return float((r[d > 0].sum() - r[d < 0].sum()) / r.sum())


def wide(pdf: pd.DataFrame, regime: str, model: str, metric: str, transforms) -> pd.DataFrame:
    sub = pdf[(pdf.regime == regime) & (pdf.model == model)]
    w = sub.pivot(index="dataset", columns="transform", values=metric)
    return w[[t for t in transforms if t in w.columns]].dropna()


def friedman_table(pdf, metric, transforms, regimes, models) -> pd.DataFrame:
    rows = []
    for rg in regimes:
        for m in models:
            w = wide(pdf, rg, m, metric, transforms)
            if w.shape[1] < 3:
                continue
            try:
                stat, p = friedmanchisquare(*[w[c].to_numpy() for c in w.columns])
            except ValueError:
                stat, p = np.nan, 1.0
            if np.isnan(p):
                p = 1.0                       # todas as colunas idênticas
            rows.append({"regime": rg, "model": m, "metric": metric, "k": w.shape[1],
                         "N": len(w), "chi2": stat, "p": p, "sig": p < C.ALPHA})
    return pd.DataFrame(rows)


def wilcoxon_vs_baseline(pdf, metric, transforms, regimes, models, baseline="Baseline") -> pd.DataFrame:
    lower = LOWER_IS_BETTER[metric]
    rows = []
    for rg in regimes:
        for m in models:
            w = wide(pdf, rg, m, metric, transforms)
            if baseline not in w:
                continue
            block = []
            for t in w.columns:
                if t == baseline:
                    continue
                a, b = w[t].to_numpy(), w[baseline].to_numpy()
                try:
                    p = wilcoxon(a, b, zero_method="zsplit").pvalue
                except ValueError:
                    p = 1.0
                # efeito > 0 ⇒ transformação melhor que o Baseline
                eff = rank_biserial(b, a) if lower else rank_biserial(a, b)
                row = {"regime": rg, "model": m, "metric": metric, "transform": t,
                       "mean_baseline": b.mean(), "mean_transform": a.mean(),
                       "delta": a.mean() - b.mean(), "p": p, "rank_biserial": eff}
                if metric in ROPE:
                    row.update(bayesian_sign_test(a, b, ROPE[metric], lower))
                block.append(row)
            if block:
                ps = holm(np.array([r["p"] for r in block]))
                for r, ph in zip(block, ps):
                    r["p_holm"] = ph
                    r["sig_holm"] = ph < C.ALPHA
                    r["direcao"] = ("melhora" if r["rank_biserial"] > 0 else "piora") if r["sig_holm"] else "n.s."
                rows += block
    return pd.DataFrame(rows)


def average_ranks(w: pd.DataFrame, lower_is_better: bool) -> pd.Series:
    vals = w.to_numpy()
    r = np.apply_along_axis(rankdata, 1, vals if lower_is_better else -vals)
    return pd.Series(r.mean(axis=0), index=w.columns).sort_values()


def nemenyi_cd(k: int, n: int, alpha: float = C.ALPHA) -> float:
    q = studentized_range.ppf(1 - alpha, k, np.inf) / np.sqrt(2)
    return float(q * np.sqrt(k * (k + 1) / (6.0 * n)))
