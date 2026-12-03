"""Habilitação da GPU (CUDA) para o experimento.

O que roda na GPU: o XGBoost do nível base (``device='cuda'``).
O que não roda: os estimadores do scikit-learn (KNN, SVM, RF, MLP, Ridge…) e
o PyMFE não têm backend CUDA — para eles o experimento usa todos os núcleos
da CPU via joblib. Por isso a GPU não fica em 100% o tempo todo: ela é usada
integralmente na etapa em que existe código CUDA.
"""
from __future__ import annotations

import os

from . import config as C


def configure_gpu(fraction: float = 1.0, verbose: bool = True) -> bool:
    """Ativa CUDA (se disponível) e libera 100% da memória da GPU para o processo."""
    os.environ.setdefault("CUDA_VISIBLE_DEVICES", "0")
    os.environ.setdefault("CUDA_DEVICE_ORDER", "PCI_BUS_ID")
    ok = False
    try:
        import torch
        ok = torch.cuda.is_available()
        if ok:
            torch.cuda.set_per_process_memory_fraction(fraction, 0)
            torch.backends.cudnn.benchmark = True
            torch.backends.cuda.matmul.allow_tf32 = True
            name = torch.cuda.get_device_name(0)
            mem = torch.cuda.get_device_properties(0).total_memory / 2**30
    except ImportError:
        pass
    if not ok:
        try:                                   # sem torch: testa o XGBoost direto
            import numpy as np
            from xgboost import XGBClassifier
            XGBClassifier(n_estimators=2, device="cuda").fit(np.random.rand(20, 2), np.arange(20) % 2)
            ok, name, mem = True, "CUDA (via XGBoost)", float("nan")
        except Exception:  # noqa: BLE001
            ok = False
    C.USE_GPU = ok
    if verbose:
        if ok:
            print(f"✓ GPU habilitada: {name} ({mem:.1f} GB) — fração de memória liberada: {fraction:.0%}")
            print("  XGBoost (nível base) usará device='cuda'.")
        else:
            print("⚠ CUDA indisponível — XGBoost roda na CPU.")
        print(f"✓ CPU: {C.N_JOBS} núcleos para scikit-learn / PyMFE (joblib).")
    return ok
