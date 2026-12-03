"""Figuras do novo experimento (salvas em resultados/figuras/)."""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from . import config as C
from .estatistica import LOWER_IS_BETTER, average_ranks, nemenyi_cd, wide
from .nivel_meta import MODEL_NAMES, TRANSFORM_NAMES

PALETTE = dict(zip(TRANSFORM_NAMES, sns.color_palette("tab10", len(TRANSFORM_NAMES))))
LABEL = {"mae": "MAE", "rmse": "RMSE", "spearman": "Spearman (ranking)",
         "acc1": "Acc@1 (com empates)", "acc1_tol": "Acc@1 (δ=0,005)", "f1_sel": "F1-macro do recomendado",
         "regret": "Regret (VBS − recomendado)", "closed_gap": "Lacuna SBS→VBS fechada"}


def _save(fig, name):
    fig.savefig(C.FIGURAS / f"{name}.png", dpi=150, bbox_inches="tight")


def meta_target_distribution(Y: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(10, 4))
    sns.boxplot(data=Y, ax=ax, color="steelblue")
    ax.set_ylabel("F1-macro (CV 5-fold)")
    ax.set_title("Distribuição do meta-alvo por algoritmo base")
    best = Y.eq(Y.max(axis=1), axis=0).sum()
    for i, a in enumerate(Y.columns):
        ax.text(i, 1.02, f"melhor em {best[a]}", ha="center", fontsize=8)
    ax.set_ylim(0, 1.08)
    _save(fig, "distribuicao_meta_alvo")
    return fig


def bars(summary: pd.DataFrame, metric: str, regime: str):
    s = summary[summary.regime == regime]
    fig, ax = plt.subplots(figsize=(12, 4.2))
    sns.barplot(data=s, x="model", y=metric, hue="transform", palette=PALETTE,
                order=MODEL_NAMES, hue_order=TRANSFORM_NAMES, ax=ax)
    ax.set_title(f"{LABEL[metric]} — regime {regime}")
    ax.set_xlabel("")
    ax.set_ylabel(LABEL[metric])
    if metric == "closed_gap":
        ax.axhline(0, color="k", lw=0.8)
    ax.legend(ncol=4, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.1))
    _save(fig, f"barras_{metric}_{regime}")
    return fig


def boxplots(pdf: pd.DataFrame, metric: str, regime: str):
    sub = pdf[pdf.regime == regime]
    fig, axes = plt.subplots(1, len(MODEL_NAMES), figsize=(16, 4), sharey=True)
    for ax, m in zip(axes, MODEL_NAMES):
        d = sub[sub.model == m]
        sns.boxplot(data=d, x="transform", y=metric, order=TRANSFORM_NAMES,
                    palette=PALETTE, hue="transform", legend=False, ax=ax, showfliers=False)
        ax.set_title(m)
        ax.set_xlabel("")
        ax.tick_params(axis="x", rotation=60)
    axes[0].set_ylabel(LABEL[metric])
    fig.suptitle(f"{LABEL[metric]} por dataset — regime {regime}")
    _save(fig, f"boxplot_{metric}_{regime}")
    return fig


def heatmap_delta(wil: pd.DataFrame, metric: str, regime: str):
    d = wil[(wil.metric == metric) & (wil.regime == regime)]
    piv = d.pivot(index="model", columns="transform", values="delta").reindex(MODEL_NAMES)
    sig = d.pivot(index="model", columns="transform", values="sig_holm").reindex(MODEL_NAMES)
    piv = piv[[t for t in TRANSFORM_NAMES if t in piv.columns]]
    sig = sig[piv.columns]
    annot = piv.map(lambda v: f"{v:+.4f}") + sig.map(lambda s: "*" if s else "")
    fig, ax = plt.subplots(figsize=(10, 3.6))
    cmap = "RdYlGn_r" if LOWER_IS_BETTER[metric] else "RdYlGn"
    lim = np.nanmax(np.abs(piv.to_numpy())) or 1
    sns.heatmap(piv.astype(float), annot=annot, fmt="", cmap=cmap, center=0,
                vmin=-lim, vmax=lim, ax=ax, cbar_kws={"label": f"Δ {LABEL[metric]}"})
    ax.set_title(f"Δ {LABEL[metric]} vs. Baseline — regime {regime} (* = Wilcoxon+Holm p<0,05)")
    ax.set_xlabel("")
    ax.set_ylabel("")
    _save(fig, f"heatmap_delta_{metric}_{regime}")
    return fig


def cd_diagram(pdf: pd.DataFrame, metric: str, regime: str, model: str, ax=None):
    """Diagrama de diferença crítica (Nemenyi) desenhado à mão."""
    w = wide(pdf, regime, model, metric, TRANSFORM_NAMES)
    ranks = average_ranks(w, LOWER_IS_BETTER[metric])
    k, n = w.shape[1], len(w)
    cd = nemenyi_cd(k, n)
    own = ax is None
    if own:
        fig, ax = plt.subplots(figsize=(8, 2.6))
    lo, hi = 1, k
    ax.set_xlim(lo - 0.3, hi + 0.3)
    ax.set_ylim(-len(ranks) * 0.35 - 0.6, 1.2)
    ax.hlines(0, lo, hi, color="k", lw=1)
    for r in range(lo, hi + 1):
        ax.vlines(r, 0, 0.1, color="k", lw=1)
        ax.text(r, 0.2, str(r), ha="center", fontsize=8)
    ax.hlines(0.8, lo, lo + cd, color="crimson", lw=2)
    ax.text(lo + cd / 2, 0.95, f"CD={cd:.2f}", ha="center", fontsize=8, color="crimson")
    for i, (name, r) in enumerate(ranks.items()):
        y = -0.35 * (i + 1)
        ax.plot([r, r], [0, y], color=PALETTE[name], lw=1)
        ax.text(r + 0.05, y, f"{name} ({r:.2f})", fontsize=8, va="center", color=PALETTE[name])
    # barras horizontais ligando grupos não distinguíveis
    rv = ranks.to_numpy()
    bars_y = 0.45
    for i in range(len(rv)):
        j = np.searchsorted(rv, rv[i] + cd, side="right") - 1
        if j > i:
            ax.hlines(bars_y, rv[i], rv[j], color="gray", lw=3, alpha=0.6)
            bars_y -= 0.08
    ax.axis("off")
    ax.set_title(f"{model} — {LABEL[metric]} ({regime}, N={n})", fontsize=9)
    if own:
        _save(fig, f"cd_{metric}_{regime}_{model}")
        return fig
    return ax


def cd_grid(pdf: pd.DataFrame, metric: str, regime: str):
    nrows = int(np.ceil(len(MODEL_NAMES) / 2))
    fig, axes = plt.subplots(nrows, 2, figsize=(15, 3.25 * nrows))
    for ax, m in zip(axes.flat, MODEL_NAMES):
        cd_diagram(pdf, metric, regime, m, ax=ax)
    for ax in list(axes.flat)[len(MODEL_NAMES):]:
        ax.set_visible(False)
    fig.suptitle(f"Diagramas de diferença crítica — {LABEL[metric]} — regime {regime}")
    _save(fig, f"cd_{metric}_{regime}")
    return fig


def default_vs_tuned(summary: pd.DataFrame, metric: str):
    piv = summary.pivot_table(index=["model", "transform"], columns="regime",
                              values=metric, observed=True).reset_index()
    fig, axes = plt.subplots(1, len(MODEL_NAMES), figsize=(16, 4), sharey=True)
    for ax, m in zip(axes, MODEL_NAMES):
        d = piv[piv.model == m].set_index("transform").reindex(TRANSFORM_NAMES)
        x = np.arange(len(d))
        ax.bar(x - 0.2, d["default"], 0.4, label="default", color="lightgray")
        ax.bar(x + 0.2, d["tuned"], 0.4, label="tuned", color="steelblue")
        ax.set_xticks(x, d.index, rotation=60)
        ax.set_title(m)
    axes[0].set_ylabel(LABEL[metric])
    axes[0].legend()
    fig.suptitle(f"{LABEL[metric]}: hiperparâmetros padrão vs. ajustados")
    _save(fig, f"default_vs_tuned_{metric}")
    return fig
