# Novo experimento: transformação do meta-alvo em meta-aprendizagem

Este experimento refaz o estudo do Tema 3 (efeito de escalonar o **meta-alvo**) e corrige os problemas metodológicos encontrados na revisão do `FINAL.ipynb`. Tudo fica nesta pasta: código, dados, resultados e pesquisa bibliográfica.

## Como executar

```bash
cd novo_experimento
pip install -r requirements.txt          # no Python do sistema (sem ambiente isolado)
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 experimento.ipynb
```

A primeira célula do notebook habilita a GPU. Cada etapa grava cache em disco, então reexecutar só recalcula o que falta. Para forçar uma etapa, use as flags `FORCE_COLETA`, `FORCE_BASE`, `FORCE_MF` e `FORCE_META`.

## Estrutura

```
novo_experimento/
├── experimento.ipynb        # orquestra as etapas e mostra os resultados
├── RESULTADOS.md            # conclusões numéricas
├── requirements.txt
├── src/
│   ├── config.py            # caminhos, critérios e parâmetros
│   ├── gpu.py               # habilitação de CUDA (XGBoost) e 100% da memória da GPU
│   ├── coleta.py            # OpenML: curadoria, deduplicação, download concorrente
│   ├── nivel_base.py        # 7 classificadores com pré-processamento na CV → meta-alvo
│   ├── metafeatures.py      # PyMFE paralelo
│   ├── nivel_meta.py        # transformações do alvo, meta-modelos, CV repetida/aninhada, métricas
│   ├── estatistica.py       # Wilcoxon+Holm, rank-biserial, teste bayesiano com ROPE, Friedman, Nemenyi
│   └── graficos.py
├── dados/                   # datasets (.parquet), manifesto, excluídos, X e Y
├── resultados/              # CSVs, predições por fold, figuras/
└── research/                # vault do hyperresearch (pesquisa light via agy + Gemini 4 Neon Medium)
```

## Decisões: o que ficou, o que saiu, o que foi refeito

### Ficou
- **Pergunta e desenho central.** Os 4 meta-modelos (Ridge, SVR, RF, MLP) e as 5 opções por coluna (Baseline, Standard, MinMax, Robust, Quantile) continuam, e os scalers do alvo são ajustados só no treino e invertidos antes das métricas.
- **Meta-features do PyMFE**, com os mesmos 4 grupos do Experimento 4.
- **F1-macro como meta-alvo principal**, para manter a comparação com o relatório.
- **A sua estratégia de download rápido**: separar o download (I/O) do processamento, com retry/backoff para 503/429. O que mudou é que a thread produtora única virou um pool de 8 downloads concorrentes, e o cache passou para parquet, que preserva os tipos categóricos.
- O regime **`default`** reproduz exatamente os hiperparâmetros do FINAL. Assim dá para verificar se os achados antigos se mantêm nos dados corrigidos.

### Saiu
- **Duplicatas entre datasets.** No FINAL havia 4 versões do Iris, PieChart1–3, 4 variantes do credit-g e cleve/cleveland, e elas vazavam informação entre os folds do nível meta.
- **Regressões binarizadas e dados artificiais.** O critério segue o OpenML-CC18.
- **One-hot global e imputação global das meta-features antes da CV**, que causavam vazamento.
- **O recorte das predições em [0,1] antes do ranking**, que criava empates artificiais.
- **As 8 meta-features "manuais"**, que são um subconjunto do PyMFE (comentário C5 do professor).

### Refeito
| Ponto | Antes | Agora |
|---|---|---|
| Coleção | 200 datasets, 100–2000 inst. / 3–50 atrib. | todos os únicos e curados (308), 100–5000 inst. / 3–100 atrib., classe minoritária ≥ 10 |
| Deduplicação | prefixo do nome (falhava) | família por nome normalizado + impressão digital de conteúdo |
| Nível base | KNN/SVM sobre atributos crus | `Pipeline` com imputação + one-hot + StandardScaler dentro da CV |
| Algoritmos base | 5 | 7 (+ Regressão Logística, + XGBoost na GPU) |
| Meta-modelos | 4 (Ridge, SVR, RF, MLP) | 5 (+ KNN, rodado à parte com os mesmos folds em `predicoes_por_fold_knn.parquet`; backup da versão com 4 em `resultados_4metamodelos/`) |
| CV meta | 1 × 5 | 3 × 5 repetida |
| Hiperparâmetros | fixos | `default` **e** `tuned` (CV aninhada, Grid interno de 3 folds por transformação) |
| Transformações | 5 por coluna | 5 por coluna + 2 **por dataset** (Row-MinMax, Row-Z) |
| Acc@1 | `argmax` sem empates | com empates (tol. 1e-6) e versão prática (δ = 0,005) |
| Nível base (C4 do professor) | CSV gerado fora do notebook | F1 recomendado, regret, SBS (do treino), VBS, aleatório e lacuna fechada (ASlib), tudo no pipeline |
| Estatística | Friedman + Wilcoxon sem correção, só MAE | Wilcoxon + Holm (principal), rank-biserial, teste do sinal bayesiano com ROPE ±0,005, Friedman (omnibus) e CD (só visual), em regret, Spearman e MAE |
| Sensibilidade | — | meta-alvo alternativo: acurácia balanceada |

## GPU

A primeira célula chama `configure_gpu(fraction=1.0)`, que ativa CUDA e libera 100% da memória da GPU (RTX 3060) para o processo. O **XGBoost** do nível base treina com `device='cuda'`. Os estimadores do scikit-learn e o PyMFE não têm backend CUDA, então rodam em paralelo nos 16 núcleos da CPU (joblib). Por isso a GPU só fica em uso pleno na etapa do XGBoost. Para levar o resto à GPU seria preciso trocar de biblioteca (cuML só funciona no Linux), o que mudaria os algoritmos estudados.

## Pesquisa bibliográfica

O hyperresearch foi instalado nesta pasta e rodado pelo `agy` com **Gemini 4 Neon (Medium)** no tier *light*. O relatório está em `research/notes/final_report_meta-target-scaling-17e65b.md` (26 fontes, ship gate aprovado). As recomendações dele que mudaram o protocolo foram:

1. regret e lacuna fechada (ASlib) como métricas principais;
2. curadoria no padrão do OpenML-CC18 (sem binarizações nem dados artificiais);
3. CV aninhada para o `epsilon` e o `C` do SVR e para o `alpha` e a taxa de aprendizado do MLP;
4. Wilcoxon com Holm em vez de post-hoc por ranks médios (dependência do conjunto comparado, Benavoli et al. 2016), mais um teste bayesiano com ROPE para medir relevância prática;
5. análise de sensibilidade com acurácia balanceada.

**Divergência consciente:** o relatório sugere acurácia balanceada como meta-alvo **principal**. Aqui o F1-macro continua como principal, para manter a comparação com o relatório já entregue, e a acurácia balanceada entra como sensibilidade. Se as conclusões coincidirem, a escolha não importa.
