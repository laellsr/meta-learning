## Coverage Matrix — query phrase → atomic item mapping

| Query phrase (verbatim) | Mapped atomic item(s) | Scope check | Gap? |
|---|---|---|---|
| "StandardScaler, MinMaxScaler, RobustScaler, QuantileTransformer" | Entities: scaling techniques; Sub-Q1, Sub-Q5, Sub-Q6 | OK — full scope | No |
| "normalização por dataset/relativa ao melhor, rankings" | Entities: target transformations; Sub-Q1 | OK — full scope | No |
| "META-ALVO (desempenho dos algoritmos base)" | Scope condition + Sub-Q1, Sub-Q4, Sub-Q6 | OK — full scope | No |
| "meta-modelos de regressão (Ridge, SVR, Random Forest, MLP)" | Entities: Ridge, SVR, Random Forest, MLP; Sub-Q5, Sub-Q6 | OK — full scope | No |
| "Amorim, Cavalcanti & Cruz (2023)" | Entity: Amorim et al. (2023) | OK — full scope | No |
| "relative landmarkers, Brazdil et al. livro Metalearning 2022, ASlib, Kerschke et al. 2019" | Sub-Q1 + Entities | OK — full scope | No |
| "Normalização por coluna vs por linha (por dataset)" | Sub-Q1 | OK — full scope | No |
| "Virtual Best Solver (oráculo), Single Best Solver, regret/loss, closed gap (ASlib)" | Sub-Q2 | OK — full scope | No |
| "empates no melhor algoritmo (Acc@1 / top-1)" | Sub-Q2 | OK — full scope | No |
| "datasets quase duplicados do OpenML (versões e famílias, ex.: iris, credit-g)" | Sub-Q3 | OK — full scope | No |
| "OpenML-CC18, Bischl et al. 2021, deduplicação ou GroupKFold" | Sub-Q3 | OK — full scope | No |
| "Pré-processamento dos algoritmos base (escalonar atributos para KNN/SVM, imputação, one-hot)" | Sub-Q4 | OK — full scope | No |
| "F1-macro ou acurácia balanceada" | Sub-Q4 | OK — full scope | No |
| "Demšar 2006, Benavoli et al. 2016, CV repetida" | Sub-Q5 | OK — full scope | No |
| "5 técnicas × 4 meta-modelos sobre centenas de datasets" | Sub-Q5 | OK — full scope | No |
| "Sensibilidade de MLP/SVR à escala do alvo (LeCun et al. Efficient BackProp; epsilon do SVR)" | Sub-Q6 | OK — full scope | No |
| "hiperparâmetros ajustados (CV aninhada)" | Sub-Q6 | OK — full scope | No |
| "Quantos datasets estudos de meta-learning costumam usar" | Sub-Q7 | OK — full scope | No |
| "relatório em português, conciso (até ~2500 palavras), Recomendações para o protocolo experimental em bullets, lista de referências com URLs" | Required formats & sections | OK — full scope | No |
