# Resultados do novo experimento

**Configuração:** 308 datasets curados e deduplicados do OpenML, 7 algoritmos base (meta-alvo = F1-macro), 76 meta-features do PyMFE (81 extraídas; 5 removidas por excesso de valores ausentes ou por serem constantes), 5 meta-modelos (Ridge, SVR, RF, MLP, KNN) × 7 transformações do alvo × 2 regimes de hiperparâmetros, CV 3×5 no nível meta. A execução completa levou cerca de 30 min (16 núcleos + RTX 3060 para o XGBoost). O KNN (`KNeighborsRegressor`) foi acrescentado depois, numa rodada à parte com os mesmos folds (`predicoes_por_fold_knn.parquet`); os resultados dos outros 4 meta-modelos não mudaram. O backup da versão com 4 meta-modelos está em `resultados_4metamodelos/`.
Tabelas em `resultados/*.csv`, figuras em `resultados/figuras/`, saídas completas em `experimento.ipynb`.

## Referências em nível base

| | F1-macro médio |
|---|---|
| VBS (oráculo) | 0,7281 |
| SBS (melhor algoritmo fixo, XGBoost em todos os folds) | 0,7053 |
| Escolha aleatória | 0,6604 |

A lacuna SBS → VBS é de só **0,023** de F1. Esse é o ganho máximo que qualquer meta-modelo pode trazer sobre usar sempre o XGBoost. Os vencedores por dataset (com empates) foram: XGBoost 91, LogReg 88, RF 60, DT 50, SVM 30, GNB 20, KNN 18.

## Lacuna fechada (1 = oráculo, 0 = SBS, < 0 = pior que o SBS)

| Meta-modelo | Regime | Baseline | Standard | MinMax | Robust | Quantile | Row-MinMax | Row-Z |
|---|---|---|---|---|---|---|---|---|
| Ridge | default | 0,07 | 0,07 | 0,07 | 0,07 | −0,18 | 0,03 | 0,00 |
| Ridge | tuned | 0,23 | 0,23 | 0,23 | 0,23 | 0,15 | 0,12 | 0,14 |
| SVR | default | **−0,20** | 0,20 | −0,13 | **0,23** | 0,19 | 0,18 | 0,17 |
| SVR | tuned | 0,15 | 0,21 | 0,12 | 0,23 | 0,16 | 0,17 | 0,16 |
| RF | default | 0,33 | 0,34 | 0,32 | 0,32 | 0,24 | 0,27 | 0,23 |
| RF | tuned | 0,32 | 0,33 | 0,32 | 0,33 | **0,34** | 0,30 | 0,22 |
| MLP | default | **−0,77** | **0,07** | −0,74 | −0,21 | −0,21 | −0,22 | −0,27 |
| MLP | tuned | −0,40 | −0,05 | −0,37 | −0,06 | −0,35 | −0,17 | −0,15 |
| KNN | default | 0,01 | 0,01 | 0,01 | 0,01 | −0,04 | −0,03 | −0,09 |
| KNN | tuned | 0,10 | 0,10 | 0,10 | 0,10 | 0,12 | 0,09 | 0,09 |

## Respostas às perguntas de pesquisa

### 1. Existe diferença relevante entre as transformações do meta-alvo?
**Depende do meta-modelo e, principalmente, de os hiperparâmetros estarem ajustados ou não.**

- **Ridge:** é invariante a Standard, MinMax e Robust, com resultados idênticos (a invariância é matemática). Quantile e as transformações por linha não ajudam.
- **Random Forest:** é praticamente invariante. No regime `tuned`, o Friedman do regret dá p = 0,98, e o teste bayesiano dá P(equivalente) = 1,0 para todas as transformações. Só o Quantile piora o Spearman (p_Holm = 0,035).
- **SVR:** no regime `default`, todas as transformações centradas melhoram o regret em cerca de 0,009 (p_Holm < 0,001). No regime `tuned`, a diferença **desaparece**: o Friedman dá p = 0,18, todos os Wilcoxon são n.s. e P(equivalente) = 1,0.
- **KNN:** é invariante a Standard, MinMax e Robust pelo mesmo motivo do Ridge: os vizinhos dependem só de X, e a predição é uma média dos alvos dos vizinhos, o que comuta com qualquer transformação afim por coluna. Os resultados são idênticos ao Baseline. Nenhuma diferença no regret é significativa (Friedman p = 0,16 no `default` e 0,86 no `tuned`; P(equivalente) = 1,0 em todas). Só o Quantile piora o Spearman no `default` (Δ = −0,024, p_Holm = 0,026).
- **MLP:** é o único com efeito que **sobrevive ao ajuste**. No regime `tuned`, Standard e Robust reduzem o regret em 0,008 (p_Holm < 0,001), com P(melhor que o Baseline) de 0,99 e 0,83. Row-MinMax e Row-Z também melhoram.

### 2. Há uma recomendação geral?
**Sim: padronizar o meta-alvo com centralização em zero, usando StandardScaler (ou RobustScaler, que é equivalente).**
O StandardScaler nunca ficou significativamente pior que o Baseline em nenhum meta-modelo, regime, métrica (regret, Spearman, MAE) ou meta-alvo (F1 e acurácia balanceada). Ele foi o melhor ou ficou empatado com o melhor no MLP (nos dois regimes) e no SVR, e nos invariantes (Ridge, KNN) é idêntico ao Baseline. Ninguém perde nada ao aplicá-lo, e os modelos sensíveis ganham. O MinMaxScaler **não** serve como substituto: no MLP ele é tão ruim quanto não escalonar, porque deixa o alvo em [0,1] com média positiva.

### 3. As diferenças sobrevivem ao ajuste de hiperparâmetros?
**Só no MLP.** No SVR, o ganho do escalonamento era um **artefato do `epsilon`**. Com o alvo bruto (F1 com desvio de ~0,2), o `epsilon=0.1` padrão engole quase todo o erro. A CV interna confirma o mecanismo: para o Baseline ela escolhe `epsilon=0.01` em 14 de 15 folds, e para o StandardScaler mantém `epsilon=0.1` em 13 de 15.
Ajustar hiperparâmetros pesa **mais** que escalonar o alvo: no Ridge, ajustar o `alpha` (escolhido = 100) leva a lacuna fechada de 0,07 para 0,23, enquanto nenhum scaler linear muda nada. O KNN repete o padrão: o ajuste (quase sempre `weights="distance"`, `n_neighbors` = 10 na maioria dos folds) leva a lacuna fechada de 0,01 para 0,10.

### 4. Normalizar por dataset é melhor que por coluna?
**Não, na métrica que importa.** Row-MinMax e Row-Z aumentam um pouco o **Spearman** do Ridge e do RF (+0,01 a +0,02, sem significância após Holm) e o do MLP (significativo), ou seja, ordenam melhor o meio do ranking. O **regret** (escolher o primeiro do ranking) não melhora em relação ao StandardScaler, e no RF `tuned` o Row-Z é a pior opção (lacuna fechada de 0,22 contra 0,33).

## Relevância prática
- O melhor sistema é o **Random Forest com qualquer transformação**, que fecha ~33% da lacuna: F1 de 0,713 contra 0,705 do SBS (+0,008).
- No regime `tuned`, a maior diferença de regret entre transformações (fora o MLP) é menor que 0,003, dentro do ROPE de ±0,005. No KNN ela é de só 0,0007.
- O KNN fica no meio: fecha ~10% da lacuna no `tuned` (F1 de 0,708), abaixo de RF, SVR e Ridge e acima do MLP.
- O MLP fica pior que o SBS em quase todas as configurações. Mesmo escalonado e ajustado, não é um bom meta-modelo com cerca de 250 datasets de treino.

## Sensibilidade: acurácia balanceada como meta-alvo
O padrão se repete. Só o MLP tem diferenças significativas após Holm (Standard, Robust, Row-MinMax). A concordância no ordenamento das transformações entre F1 e acurácia balanceada vai de 0,52 (KNN) a 0,93 (MLP); a baixa concordância do KNN e do RF reflete diferenças minúsculas entre transformações, não inversões relevantes. No KNN, Baseline/Standard/MinMax/Robust voltam a ser idênticos (lacuna fechada de 0,29). O RF + StandardScaler volta a ser o melhor (lacuna fechada de 0,37). **As conclusões não dependem da métrica base.**

## Comparação com o relatório anterior (FINAL.ipynb, 198 datasets)

| Conclusão anterior | Agora |
|---|---|
| Ridge invariante a scalers lineares | **mantida**, e vale também para o KNN (novo meta-modelo) |
| MLP colapsa sem padronização centrada | **mantida** no `default`, **atenuada** no `tuned` (mas ainda significativa) |
| RobustScaler reduz o erro do SVR | **só com hiperparâmetros padrão**; some quando o `epsilon` é ajustado |
| QuantileTransformer piora o ranking | **mantida em parte**: piora o Spearman no RF (nos dois regimes) e no Ridge (`default`); no SVR e no MLP melhora em relação ao Baseline, como as demais transformações centradas, mas nunca supera o StandardScaler |
| RobustScaler é o padrão mais seguro | **ajustada**: padronização centrada (Standard ≈ Robust); o Standard fica um pouco à frente no MLP |
| Ganho em nível base | pequeno: o melhor meta-modelo fica +0,008 de F1 acima do SBS; as diferenças entre scalers ficam abaixo de 0,01 de F1 |

**Mensagem central para o artigo:** a escolha do escalonamento do meta-alvo importa sobretudo porque os hiperparâmetros padrão dos meta-modelos sensíveis à escala (`epsilon` do SVR, taxa de aprendizado e regularização do MLP) pressupõem um alvo padronizado. Padronizar o alvo é uma salvaguarda barata e nunca prejudica. Já o ganho prático em nível base é pequeno diante da lacuna entre o Single Best e o oráculo.

## Limitações
- O `alpha` do Ridge foi escolhido no limite da grade (100). Uma grade maior pode melhorar o Ridge, mas não muda a invariância.
- As grades são pequenas (5–8 combinações) por custo computacional. O MLP usa uma única semente de inicialização.
- A lacuna SBS → VBS é estreita (0,023), o que limita qualquer ganho do meta-modelo. Uma coleção com algoritmos base mais diversos (ou sem o XGBoost) abriria mais espaço.
