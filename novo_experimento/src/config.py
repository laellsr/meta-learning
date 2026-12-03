"""Configuração central do novo experimento.

Todos os caminhos ficam dentro de ``novo_experimento/``.
"""
from __future__ import annotations

import os
from pathlib import Path

# ── Caminhos ────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parents[1]          # novo_experimento/
DADOS = ROOT / "dados"
DATASETS_DIR = DADOS / "datasets"                   # um .parquet por dataset
OPENML_CACHE = DADOS / "openml_cache"               # cache bruto do OpenML (ignorado no git)
RESULTADOS = ROOT / "resultados"
FIGURAS = RESULTADOS / "figuras"

for _p in (DADOS, DATASETS_DIR, OPENML_CACHE, RESULTADOS, FIGURAS):
    _p.mkdir(parents=True, exist_ok=True)

# ── Reprodutibilidade ───────────────────────────────────────────────────────
SEED = 42

# ── Hardware ────────────────────────────────────────────────────────────────
N_JOBS = os.cpu_count() or 1        # paralelismo em CPU (joblib)
USE_GPU = True                      # ajustado em runtime por configure_gpu()
GPU_DEVICE = "cuda"

# ── Coleta de datasets (OpenML) ─────────────────────────────────────────────
# Critérios ampliados em relação ao FINAL.ipynb (100–2000 inst., 3–50 atrib.).
MIN_INSTANCES, MAX_INSTANCES = 100, 5000
MIN_FEATURES, MAX_FEATURES = 3, 100
MIN_CLASSES, MAX_CLASSES = 2, 10
MIN_MINORITY = 10                   # garante StratifiedKFold(5) com folga
N_DATASETS_TARGET = 500             # alvo após deduplicação (limitado pela oferta)
DOWNLOAD_WORKERS = 8                # downloads concorrentes (I/O-bound)
MAX_CATEGORY_LEVELS = 50            # atributos categóricos com mais níveis são descartados (IDs, texto livre)

# ── Nível base ──────────────────────────────────────────────────────────────
BASE_CV_FOLDS = 5
BASE_METRIC = "f1_macro"            # meta-alvo principal (balanced accuracy também é salva)

# ── Nível meta ──────────────────────────────────────────────────────────────
META_CV_FOLDS = 5
META_CV_REPEATS = 3                 # CV repetida 3×5 (FINAL usava 1×5)
INNER_CV_FOLDS = 3                  # CV interna para ajuste de hiperparâmetros
ALPHA = 0.05
TIE_TOL = 1e-6                      # tolerância de empate no melhor algoritmo
PRACTICAL_TOL = 0.005               # δ de equivalência prática (Acc@1 tolerante e ROPE)
