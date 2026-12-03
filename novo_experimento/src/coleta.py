"""Coleta, limpeza e deduplicação de datasets do OpenML.

Mantém a ideia do FINAL.ipynb (separar o download, que é I/O-bound, do
processamento, com retry/backoff para 503/429), mas troca a thread única
produtora por um pool de ``DOWNLOAD_WORKERS`` downloads concorrentes.

Mudanças metodológicas em relação ao FINAL.ipynb:
* lista de datasets (``list_datasets``) em vez de tarefas, ordenada por ``did``
  → seleção determinística, independente do conteúdo do cache;
* deduplicação em dois níveis:
  1. **família por nome** normalizado (``PieChart1``/``PieChart2``,
     ``autoPrice``/``auto_price``, ``covertype_seed_0_nrows_2000``…);
  2. **impressão digital de conteúdo** (nº de linhas + distribuição de classes),
     que pega cópias com nomes diferentes (``credit-g`` vs.
     ``Creditability-German-Credit-Data``; as 4 versões do Iris);
* atributos categóricos preservados (sem one-hot aqui) — o pré-processamento
  acontece dentro da CV do nível base, sem vazamento;
* atributos categóricos com muitos níveis (IDs, texto livre) descartados;
* curadoria (OpenML-CC18): sem regressões binarizadas e sem dados artificiais.
"""
from __future__ import annotations

import hashlib
import random
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
import pandas as pd

from . import config as C

_FAMILY_STRIP = re.compile(r"(_?seed_\d+.*$|_?nrows.*$|^dataset_|^openml_)")


def family_key(name: str) -> str:
    """Normaliza o nome para agrupar versões/variações do mesmo dataset."""
    n = name.lower()
    n = _FAMILY_STRIP.sub("", n)
    n = re.sub(r"[^a-z]", "", n)          # remove dígitos, '_', '-', espaços
    return n or name.lower()


def content_fingerprint(y: pd.Series) -> str:
    """Nº de linhas + contagens de classe ordenadas → hash curto."""
    counts = sorted(y.value_counts().tolist(), reverse=True)
    raw = f"{len(y)}|{counts}"
    return hashlib.md5(raw.encode()).hexdigest()[:12]


def _openml():
    import openml
    openml.config.set_root_cache_directory(str(C.OPENML_CACHE))
    return openml


def list_candidates() -> pd.DataFrame:
    """Datasets ativos do OpenML que atendem aos critérios, 1 por família de nome."""
    openml = _openml()
    df = openml.datasets.list_datasets(output_format="dataframe", status="active")
    crit = (
        df.NumberOfInstances.between(C.MIN_INSTANCES, C.MAX_INSTANCES)
        & df.NumberOfFeatures.between(C.MIN_FEATURES, C.MAX_FEATURES)
        & df.NumberOfClasses.between(C.MIN_CLASSES, C.MAX_CLASSES)
        & (df.MinorityClassSize >= C.MIN_MINORITY)
        & (df.format.str.upper() == "ARFF")      # exclui Sparse_ARFF
    )
    df = df[crit].copy()
    # Curadoria no espírito do OpenML-CC18 (Bischl et al., 2021): fora alvos
    # transformados (regressões binarizadas) e dados artificiais/sintéticos.
    # Aplicada ANTES da deduplicação por família, para que a versão original
    # (ex.: autoPrice) não seja descartada em favor da binarizada (auto_price).
    desc = df["description_160"].fillna("").str.lower()
    motivo = pd.Series("", index=df.index)
    motivo[desc.str.contains("binari")] = "alvo binarizado (regressão → classificação)"
    artificial = (df["name"].str.match(r"(?i)^(bng|fri_c|gametes|art_)")
                  | desc.str.contains(r"\bartificial\b|\bsynthetic\b"))
    motivo[artificial & (motivo == "")] = "dataset artificial/sintético"
    pd.DataFrame({"did": df.did, "name": df.name, "motivo": motivo})[motivo != ""] \
        .to_csv(C.DADOS / "curadoria_excluidos.csv", index=False)
    df = df[motivo == ""].copy()
    df["family"] = df["name"].map(family_key)
    # Dentro de cada família: fica a versão mais recente do maior dataset.
    df = (df.sort_values(["family", "NumberOfInstances", "version", "did"],
                         ascending=[True, False, False, True])
            .drop_duplicates("family")
            .sort_values("did")
            .reset_index(drop=True))
    return df


def _fetch_with_retry(did: int, max_retries: int = 5, base_delay: float = 2.0):
    openml = _openml()
    for attempt in range(max_retries):
        try:
            return openml.datasets.get_dataset(
                did, download_data=True, download_qualities=False,
                download_features_meta_data=False)
        except Exception as e:  # noqa: BLE001
            msg = str(e)
            transient = any(c in msg for c in ("503", "502", "429", "Connection", "Timeout", "timed out"))
            if transient and attempt < max_retries - 1:
                time.sleep(base_delay * 2 ** attempt + random.uniform(0, 1))
                continue
            raise
    raise RuntimeError(f"falha após {max_retries} tentativas: {did}")


def _clean(oml_ds) -> pd.DataFrame | None:
    X, y, cat_ind, _ = oml_ds.get_data(dataset_format="dataframe",
                                       target=oml_ds.default_target_attribute)
    if X is None or y is None or isinstance(y, pd.DataFrame):
        return None                                     # sem alvo ou multi-alvo
    y = y.astype(str)
    keep = y.notna() & (y != "nan")
    X, y = X.loc[keep].reset_index(drop=True), y.loc[keep].reset_index(drop=True)

    cols = {}
    for col, is_cat in zip(X.columns, cat_ind):
        s = X[col]
        if is_cat or s.dtype == object or str(s.dtype) in ("category", "string", "str"):
            s = s.astype("string")
            if s.nunique(dropna=True) > C.MAX_CATEGORY_LEVELS:
                continue                                # ID/texto livre
            cols[col] = s.astype("category")
        else:
            s = pd.to_numeric(s, errors="coerce")
            if s.notna().sum() == 0 or s.nunique(dropna=True) <= 1:
                continue
            cols[col] = s.astype(float)
    if len(cols) < 1:
        return None
    df = pd.DataFrame(cols)
    df.columns = [f"f{i}" for i in range(df.shape[1])]

    # Classes raras (< MIN_MINORITY) impossibilitam a CV estratificada → removidas.
    vc = y.value_counts()
    ok = y.isin(vc[vc >= C.MIN_MINORITY].index)
    df, y = df.loc[ok].reset_index(drop=True), y.loc[ok].reset_index(drop=True)
    if y.nunique() < 2 or len(y) < C.MIN_INSTANCES:
        return None
    df["target"] = pd.Categorical(y).codes.astype(int)
    return df


def _download_and_clean(row: dict):
    did, name = int(row["did"]), row["name"]
    try:
        ds = _fetch_with_retry(did)
        df = _clean(ds)
        if df is None:
            return row, None, "sem dados válidos após limpeza"
        return row, df, None
    except Exception as e:  # noqa: BLE001
        return row, None, str(e)[:120]


def collect(n_target: int = C.N_DATASETS_TARGET, verbose: bool = True) -> pd.DataFrame:
    """Baixa/carrega datasets até ``n_target`` válidos e únicos.

    O cache em ``dados/datasets/*.parquet`` é reaproveitado; a ordem de aceitação
    é sempre a ordem de ``did`` dos candidatos (determinística).
    """
    cand = list_candidates()
    if verbose:
        print(f"Candidatos no OpenML (1 por família de nome): {len(cand)}")

    manifest, log = [], []
    seen_fp: dict[str, str] = {}
    rows = cand.to_dict("records")
    batch = C.DOWNLOAD_WORKERS * 4
    i = 0
    with ThreadPoolExecutor(max_workers=C.DOWNLOAD_WORKERS) as pool:
        while i < len(rows) and len(manifest) < n_target:
            chunk = rows[i:i + batch]
            i += batch
            futures = {}
            results = {}
            for r in chunk:
                key = f"{family_key(r['name'])}_{int(r['did'])}"
                path = C.DATASETS_DIR / f"{key}.parquet"
                if path.exists():
                    results[r["did"]] = (r, pd.read_parquet(path), None)
                else:
                    futures[pool.submit(_download_and_clean, r)] = r["did"]
            for fut in as_completed(futures):
                results[futures[fut]] = fut.result()
            # Aceitação em ordem de did → determinística.
            for r in chunk:
                if len(manifest) >= n_target:
                    break
                r, df, err = results[r["did"]]
                key = f"{family_key(r['name'])}_{int(r['did'])}"
                if df is None:
                    log.append({"did": r["did"], "name": r["name"], "motivo": f"erro: {err}"})
                    continue
                fp = content_fingerprint(df["target"])
                if fp in seen_fp:
                    log.append({"did": r["did"], "name": r["name"],
                                "motivo": f"duplicata de conteúdo de {seen_fp[fp]}"})
                    continue
                seen_fp[fp] = key
                path = C.DATASETS_DIR / f"{key}.parquet"
                if not path.exists():
                    df.to_parquet(path, index=False)
                n_cat = int(sum(str(t) == "category" for t in df.dtypes))
                manifest.append({
                    "dataset": key, "did": int(r["did"]), "name": r["name"],
                    "version": int(r["version"]), "family": family_key(r["name"]),
                    "n_instances": len(df), "n_features": df.shape[1] - 1,
                    "n_categorical": n_cat, "n_classes": int(df["target"].nunique()),
                    "fingerprint": fp,
                })
            if verbose:
                print(f"  processados {min(i, len(rows))}/{len(rows)} candidatos → {len(manifest)} válidos")

    man = pd.DataFrame(manifest)
    man.to_csv(C.DADOS / "manifest_datasets.csv", index=False)
    pd.DataFrame(log).to_csv(C.DADOS / "datasets_excluidos.csv", index=False)
    if verbose:
        print(f"✓ {len(man)} datasets únicos. Excluídos: {len(log)} (ver dados/datasets_excluidos.csv)")
    return man


def load_dataset(key: str) -> tuple[pd.DataFrame, np.ndarray]:
    df = pd.read_parquet(C.DATASETS_DIR / f"{key}.parquet")
    y = df.pop("target").to_numpy()
    return df, y
