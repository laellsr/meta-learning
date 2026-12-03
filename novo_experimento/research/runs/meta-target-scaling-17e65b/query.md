---
vault_tag: meta-target-scaling-17e65b
created: 2026-11-30T14:09:00-03:00
source: user-prompt
---

TEMA: Efeito de técnicas de escalonamento (StandardScaler, MinMaxScaler, RobustScaler, QuantileTransformer, normalização por dataset/relativa ao melhor, rankings) aplicadas ao META-ALVO (desempenho dos algoritmos base) em sistemas de meta-aprendizagem para seleção de algoritmos de classificação, com meta-modelos de regressão (Ridge, SVR, Random Forest, MLP). Referência base: Amorim, Cavalcanti & Cruz (2023) "The choice of scaling technique matters for classification performance".

PERGUNTAS DE METODOLOGIA a responder com fontes (respostas curtas e práticas, citando artigos):
1. A literatura de meta-learning/algorithm selection já estudou transformar o meta-alvo? (ex.: desempenho relativo/normalizado por dataset, rankings, "relative landmarkers", Brazdil et al. livro Metalearning 2022, ASlib, Kerschke et al. 2019). Normalização por coluna vs por linha (por dataset): qual é recomendada?
2. Avaliação no nível base: definições padrão de Virtual Best Solver (oráculo), Single Best Solver, regret/loss, "closed gap" (ASlib). Como tratar empates no melhor algoritmo (Acc@1 / top-1)?
3. Vazamento entre datasets quase duplicados do OpenML (versões e famílias, ex.: iris, credit-g): como estudos sérios curam a coleção (critérios do OpenML-CC18, Bischl et al. 2021) e se usam deduplicação ou GroupKFold no nível meta.
4. Pré-processamento dos algoritmos base para gerar o meta-alvo (escalonar atributos para KNN/SVM, imputação, one-hot) e se o meta-alvo deve usar F1-macro ou acurácia balanceada.
5. Comparação estatística: Demšar 2006 (Friedman + Nemenyi / diagrama CD), Benavoli et al. 2016 (críticas ao teste post-hoc por ranks médios; Wilcoxon + Holm), CV repetida. Qual é o protocolo recomendado para comparar 5 técnicas × 4 meta-modelos sobre centenas de datasets?
6. Sensibilidade de MLP/SVR à escala do alvo (LeCun et al. Efficient BackProp; epsilon do SVR relativo à escala do alvo) e se meta-modelos devem ter hiperparâmetros ajustados (CV aninhada) para uma comparação justa.
7. Quantos datasets estudos de meta-learning costumam usar e qual tamanho é razoável para um estudo acadêmico (centenas?).

Saída: relatório em português, conciso (até ~2500 palavras), com uma seção final "Recomendações para o protocolo experimental" em bullets, e lista de referências com URLs.
