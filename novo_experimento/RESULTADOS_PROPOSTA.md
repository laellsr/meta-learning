# Resultados e Discussão (proposta de reescrita)

> Proposta de texto para substituir a seção de resultados do `novo_experimento`, escrita no estilo do relatório (`docs/latex-report-en/relatorio-sbc.tex`): achado no título de cada subseção, mecanismo explicado, estatística dentro da interpretação e tabela de consistência no final. As notas para edição estão ao fim do documento.

Esta seção está organizada da seguinte forma:

- a Seção 1 define as referências em nível base;
- a Seção 2 mede o ganho prático de cada configuração;
- a Seção 3 analisa cada meta-modelo e o mecanismo que explica o seu comportamento;
- as Seções 4 e 5 tratam da normalização por dataset e da sensibilidade à métrica base;
- a Seção 6 consolida a consistência dos achados.

Siglas das transformações: **BL** = Baseline (alvo bruto), **SS** = StandardScaler, **MM** = MinMaxScaler, **RS** = RobustScaler, **QT** = QuantileTransformer, **RM** = Row-MinMax, **RZ** = Row-Z.

---

## 1. Referências em nível base: a lacuna a ser fechada é estreita

O meta-alvo é o F1-macro de 7 algoritmos base em 308 datasets, com desvio-padrão de cerca de 0,2 entre datasets. Três referências delimitam o espaço de ganho de qualquer meta-modelo:

| Referência | F1-macro médio |
|---|---|
| Oráculo (VBS) | 0,728 |
| Single Best (SBS): XGBoost, escolhido nos 15 folds de treino | 0,705 |
| Escolha aleatória | 0,660 |

A lacuna entre o SBS e o oráculo é de apenas **0,023** de F1. Esse é o ganho máximo que um meta-modelo pode oferecer sobre a heurística de usar sempre o XGBoost. A estreiteza da lacuna não significa que um único algoritmo domine. Contando os empates, os vencedores por dataset se distribuem entre XGBoost (91), Regressão Logística (88), RF (60), DT (50), SVM (30), GNB (20) e KNN (18). O XGBoost é o melhor em média, mas raramente fica longe do melhor. Toda diferença entre transformações deve ser lida diante dessa escala: uma variação de 0,005 de F1 equivale a cerca de 20% da lacuna.

Os resultados usam a **lacuna fechada**, (F1 recomendado − SBS) / (VBS − SBS). Ela vale 1 para o oráculo, 0 para um empate com o SBS e fica negativa quando o meta-modelo é pior que a heurística estática.

---

## 2. Ganho prático em nível base: o ajuste de hiperparâmetros pesa mais que o escalonamento

A Tabela 1 resume a lacuna fechada das 70 configurações (5 meta-modelos × 7 transformações × 2 regimes).

**Tabela 1.** Lacuna SBS→VBS fechada (CV 3×5, N = 308). Em negrito, o melhor valor da linha. O símbolo † marca diferença significativa no regret em relação ao Baseline (Wilcoxon pareado, Holm dentro de cada bloco regime × meta-modelo, m = 6).

| Meta-modelo | Regime | BL | SS | MM | RS | QT | RM | RZ |
|---|---|---|---|---|---|---|---|---|
| Ridge | default | **0,07** | **0,07** | **0,07** | **0,07** | −0,18 | 0,03 | 0,00 |
| Ridge | tuned | **0,23** | **0,23** | **0,23** | **0,23** | 0,15 | 0,12 | 0,14 |
| SVR | default | −0,20 | 0,20† | −0,13† | **0,23**† | 0,19† | 0,18† | 0,17† |
| SVR | tuned | 0,15 | 0,21 | 0,12 | **0,23** | 0,16 | 0,17 | 0,16 |
| RF | default | 0,33 | **0,34** | 0,32 | 0,32 | 0,24† | 0,27 | 0,23 |
| RF | tuned | 0,32 | 0,33 | 0,32 | 0,33 | **0,34** | 0,30 | 0,22 |
| MLP | default | −0,77 | **0,07**† | −0,74 | −0,21† | −0,21† | −0,22† | −0,27† |
| MLP | tuned | −0,40 | **−0,05**† | −0,37 | −0,06† | −0,35 | −0,17† | −0,15† |
| KNN | default | **0,01** | **0,01** | **0,01** | **0,01** | −0,04 | −0,03 | −0,09 |
| KNN | tuned | 0,10 | 0,10 | 0,10 | 0,10 | **0,12** | 0,09 | 0,09 |

A tabela mostra quatro padrões práticos:

1. **O ajuste de hiperparâmetros move mais a lacuna que qualquer transformação.** No Ridge, ajustar o `alpha` (o valor escolhido foi 100) leva a lacuna fechada de 0,07 para 0,23, enquanto nenhuma transformação linear altera um único resultado. No KNN, o ajuste (quase sempre `weights="distance"` e `n_neighbors = 10`) leva a lacuna de 0,01 para 0,10. No SVR com alvo bruto, ela passa de −0,20 para 0,15.

2. **No regime `default`, o escalonamento decide se o SVR e o MLP são úteis.** O SVR sem escalonamento fica abaixo do SBS (−0,20) e, com padronização, passa a fechar 20–23% da lacuna. O MLP sem padronização centrada fecha −0,77, ou seja, perde para o SBS por uma margem maior que a própria lacuna.

3. **No regime `tuned`, quase todas as diferenças entre transformações desaparecem.** Fora o MLP, a maior diferença de regret entre transformações de um mesmo meta-modelo é de 0,003 de F1, dentro da região de equivalência prática (ROPE de ±0,005).

4. **O melhor sistema é o Random Forest, com qualquer transformação**, que fecha cerca de 33% da lacuna: F1 de 0,713 contra 0,705 do SBS.

A Tabela 2 testa os contrastes que sustentam esses padrões.

**Tabela 2.** Testes de Wilcoxon pareados em nível base (N = 308). W/E/D = vitórias, empates e derrotas por dataset no F1 do algoritmo recomendado (média das 3 repetições). n_ef = número de datasets sem empate. r_rb = correlação rank-biserial pareada (positiva = primeira estratégia melhor). P(eq.) = probabilidade de equivalência prática pelo teste do sinal bayesiano (ROPE ±0,005).

| Comparação | Regime | ΔF1 | W/E/D | n_ef | p_Holm | r_rb | P(eq.) | Veredito |
|---|---|---|---|---|---|---|---|---|
| *Família 1 (confirmatória): efeito do escalonamento dentro do modelo, Holm por bloco (m = 6)* | | | | | | | | |
| SVR+RS vs SVR+BL | default | +0,010 | 149/73/86 | 235 | < 0,001 | +0,38 | 0,89 | Significativo |
| SVR+RS vs SVR+BL | tuned | +0,002 | 102/130/76 | 178 | 0,31 | +0,17 | 1,00 | Equivalente |
| SVR+SS vs SVR+BL | tuned | +0,001 | 95/140/73 | 168 | 0,35 | +0,18 | 1,00 | Equivalente |
| MLP+SS vs MLP+BL | default | +0,019 | 166/57/85 | 251 | < 0,001 | +0,52 | 0,02 | Ganho relevante |
| MLP+SS vs MLP+BL | tuned | +0,008 | 168/32/108 | 276 | < 0,001 | +0,28 | 0,01 | Ganho relevante |
| MLP+RS vs MLP+BL | tuned | +0,008 | 161/36/111 | 272 | < 0,001 | +0,32 | 0,17 | Ganho relevante |
| MLP+MM vs MLP+BL | tuned | +0,001 | 118/75/115 | 233 | 1,00 | +0,03 | 1,00 | Inerte |
| RF+SS vs RF+BL | tuned | +0,000 | 40/233/35 | 75 | 1,00 | +0,14 | 1,00 | Invariante |
| Ridge+SS vs Ridge+BL | ambos | 0,000 | 0/308/0 | 0 | — | 0,00 | 1,00 | Idêntico |
| *Família 2 (exploratória): meta-modelos contra heurísticas, Holm (m = 9)* | | | | | | | | |
| MLP+BL vs Aleatório | default | +0,027 | 224/2/82 | 306 | < 10⁻¹⁹ | — | — | Melhor que o acaso |
| MLP+BL vs SBS | default | −0,018 | 96/54/158 | 254 | 3,2×10⁻⁶ | — | — | Perde para o SBS |
| RF+SS vs SBS | default | +0,008 | 96/166/46 | 142 | 5,7×10⁻⁵ | — | — | Supera o SBS |
| RF+SS vs SBS | tuned | +0,008 | 91/170/47 | 138 | 4,3×10⁻⁴ | — | — | Supera o SBS |
| Ridge+SS vs SBS | tuned | +0,005 | 96/150/62 | 158 | 0,021 | — | — | Supera o SBS |
| SVR+BL vs SBS | default | −0,005 | 97/84/127 | 224 | 0,12 | — | — | Empate sob Holm |
| SVR+RS vs SBS | tuned | +0,005 | 117/88/103 | 220 | 0,36 | — | — | Empate sob Holm |
| MLP+SS vs SBS | tuned | −0,001 | 116/56/136 | 252 | 0,84 | — | — | Empate sob Holm |
| KNN+SS vs SBS | tuned | +0,002 | 102/105/101 | 203 | 0,84 | — | — | Empate sob Holm |

Duas leituras da Tabela 2 merecem destaque.

A primeira é que o número de empates mede a sensibilidade de forma direta. Trocar o Baseline pelo StandardScaler mantém o mesmo algoritmo recomendado em 233 dos 308 datasets no RF, em todos os 308 no Ridge e no KNN e em apenas 32 no MLP `tuned`. A diferença entre "invariante" e "sensível" aparece na contagem antes de aparecer no p-valor.

A segunda é que o MLP sem padronização, embora perca para o SBS (p_Holm = 3,2×10⁻⁶), é **claramente melhor que a escolha aleatória** (224 vitórias contra 82 derrotas). A afirmação do relatório anterior de que o MLP sem padronização seria "indistinguível do acaso" não se sustenta com os dados corrigidos. A formulação correta é "pior que a heurística estática".

---

## 3. Análise por meta-modelo

### 3.1 Ridge e KNN: invariância exata a transformações afins

Ridge e KNN produziram resultados **idênticos**, até a última casa decimal, com BL, SS, MM e RS nos dois regimes. Nos dois casos, a invariância decorre da forma do modelo, e não do acaso:

- **Ridge.** Sob uma transformação afim do alvo, y′ = a·y + b, a solução de mínimos quadrados regularizados reescala os coeficientes por *a* e desloca o intercepto (não penalizado) por *b*. Como a penalidade escala por a² junto com o erro, o mínimo é o mesmo, e a inversão após a predição reconstrói exatamente a saída original.
- **KNN.** Os vizinhos dependem só das meta-features (X), e a predição é uma média, ponderada ou não, dos alvos desses vizinhos. Uma média comuta com qualquer transformação afim aplicada coluna a coluna.

A única transformação capaz de alterar esses modelos é a não linear. O QuantileTransformer reduz a lacuna fechada do Ridge de 0,07 para −0,18 no `default` (p_Holm = 0,051 no regret) e piora o Spearman do Ridge (Δ = −0,045, p_Holm = 0,006) e do KNN (Δ = −0,024, p_Holm = 0,026). No regime `tuned`, nenhuma diferença no regret do KNN é significativa (Friedman p = 0,86).

### 3.2 SVR: o ganho atribuído ao escalonamento era um efeito do `epsilon`

No regime `default`, todas as transformações centradas melhoram o SVR de forma significativa: o RobustScaler aumenta o F1 recomendado em 0,010 (149 vitórias contra 86 derrotas, p_Holm < 0,001, r_rb = +0,38). Essa era a evidência central do relatório anterior a favor do RobustScaler.

O ajuste de hiperparâmetros mostra que o efeito vem da **interação entre a escala do alvo e o `epsilon`**. A função de perda do SVR ignora erros menores que `epsilon`, que é medido na unidade do alvo. Com o F1 bruto (desvio de cerca de 0,2), o `epsilon = 0,1` padrão cria um tubo de largura comparável às diferenças entre algoritmos num mesmo dataset, e o modelo deixa de aprender justamente as diferenças que definem a recomendação. Com o alvo padronizado (desvio 1), o mesmo `epsilon` equivale a 0,1 desvio-padrão e deixa de ser limitante.

A validação cruzada interna confirma o mecanismo. Para o alvo bruto, ela escolhe `epsilon = 0,01` em 14 dos 15 folds. Para o alvo padronizado, mantém `epsilon = 0,1` em 13 dos 15. Com o `epsilon` ajustado, a diferença no regret desaparece: Friedman p = 0,18, todos os Wilcoxon não significativos e P(equivalente) = 1,00 para todas as transformações. Na MAE ainda resta uma diferença (Friedman p = 5×10⁻⁴, com o MinMax ligeiramente pior, +0,0014, p_Holm = 0,002), de modo que o correto é dizer que **o ganho na recomendação desaparece**, e não que não há diferença alguma.

### 3.3 Random Forest: robustez a transformações afins

O Random Forest é o meta-modelo mais estável e também o melhor em termos absolutos. No regime `tuned`, o Friedman do regret dá p = 0,98, e o teste bayesiano atribui P(equivalente) = 1,00 a todas as transformações. A explicação está no critério de divisão. Uma árvore de regressão escolhe divisões que minimizam a variância residual do alvo, e a variância apenas se multiplica por a² sob y′ = a·y + b, o que não altera o arg min. Logo, SS, MM e RS não mudam a estrutura das árvores.

Sob transformações não lineares, a variância não se preserva. No `default`, o QuantileTransformer é a única transformação que piora o regret do RF de forma significativa (Δ = +0,002, p_Holm = 0,031) e piora o Spearman nos dois regimes (p_Holm = 0,019 e 0,035). O Friedman significativo do RF no `default` (p = 0,016) vem do Quantile e das transformações por linha, não dos scalers lineares.

### 3.4 MLP: o único efeito que sobrevive ao ajuste

O MLP é o único meta-modelo em que o escalonamento continua importando depois do ajuste de hiperparâmetros. No regime `tuned`, o StandardScaler reduz o regret em 0,008 (168 vitórias contra 108 derrotas, p_Holm < 0,001), com probabilidade de 0,99 de ser praticamente melhor que o Baseline. O RobustScaler produz efeito equivalente (Δ = −0,008, p_Holm < 0,001). Nenhum outro par meta-modelo × transformação apresenta empates tão raros (32 de 308): a escolha da transformação altera a recomendação em quase todos os datasets.

O mecanismo é o deslocamento do alvo. Os F1-macro têm média positiva alta (cerca de 0,65 a 0,75), enquanto a inicialização padrão dos pesos pressupõe saídas centradas em zero (Glorot e Bengio, 2010; LeCun et al., 2012). Sem centralização, a perda quadrática é dominada pelo ajuste desse deslocamento constante, e o gradiente fica pouco sensível às diferenças relativas entre algoritmos, que são o que define o ranking. O StandardScaler e o RobustScaler removem o deslocamento.

O MinMaxScaler não resolve o problema, porque apenas contrai o alvo para [0, 1] e mantém a média positiva. Os seus resultados são estatisticamente iguais aos do Baseline nos dois regimes (p_Holm = 0,49 no `default` e 1,00 no `tuned`). O ajuste da taxa de aprendizado e da regularização atenua o colapso (a lacuna do Baseline passa de −0,77 para −0,40), mas não o elimina, o que indica que o efeito no MLP não é apenas um artefato de hiperparâmetros, como no SVR.

Mesmo padronizado e ajustado, o MLP empata com o SBS (−0,001, p_Holm = 0,84) e não supera nenhum dos outros quatro meta-modelos. Com cerca de 250 datasets de treino por fold, ele não é uma escolha competitiva de meta-modelo.

---

## 4. Normalização por dataset: melhora o ranking, mas não a recomendação

As transformações por linha (Row-MinMax e Row-Z) normalizam o desempenho dentro de cada dataset, de modo que o meta-modelo aprende o desempenho relativo dos algoritmos em vez do absoluto. Elas melhoram o Spearman de forma significativa no MLP (+0,13 no `tuned`, p_Holm < 0,001) e de forma não significativa no Ridge e no RF (+0,01 a +0,02). Isso indica que ordenam melhor o meio do ranking.

O regret, que depende apenas de acertar o primeiro colocado, não melhora em relação ao StandardScaler em nenhum meta-modelo. No RF `tuned`, o Row-Z é a pior opção: lacuna fechada de 0,22 contra 0,33 do StandardScaler, com 66 derrotas e 70 vitórias contra o Baseline, sem significância. Como essas transformações não são invertíveis para a escala original, a MAE não é reportada para elas.

**Resposta:** normalizar por dataset não é melhor que padronizar por coluna para recomendar algoritmos. O ganho no Spearman não se converte em ganho no algoritmo escolhido.

---

## 5. Sensibilidade: as conclusões não dependem da métrica base

O pipeline foi reexecutado no regime `tuned` com a **acurácia balanceada** como meta-alvo. O padrão se repete: apenas o MLP apresenta diferenças significativas no regret após Holm (SS: −0,005, p_Holm = 0,002; RS: −0,004, p_Holm = 0,001; RM: −0,003, p_Holm < 0,001). Ridge e KNN voltam a ser idênticos sob as transformações afins (lacuna fechada de 0,29 em ambos), e o RF com StandardScaler volta a ser a melhor configuração (lacuna fechada de 0,37).

A concordância no ordenamento das transformações entre F1 e acurácia balanceada (Spearman) vai de **0,52 (KNN)** a **0,93 (MLP)**: Ridge 0,87, SVR 0,68 e RF 0,61. Os valores baixos aparecem justamente nos modelos em que as transformações diferem por menos de 0,001 de regret. A baixa concordância reflete, portanto, reordenações de diferenças desprezíveis, e não inversões relevantes.

---

## 6. Consistência dos achados

**Tabela 3.** Consistência dos achados entre regimes, meta-alvos e o relatório anterior (FINAL.ipynb, 198 datasets). ✓ = observado; ✗ = não observado; Parcial = observado em parte das métricas; — = não avaliado.

| Fenômeno observado | Default | Tuned | Acur. bal. (tuned) | Relatório anterior | Avaliação |
|---|---|---|---|---|---|
| Ridge invariante a transformações afins | ✓ | ✓ | ✓ | ✓ | Mantida |
| KNN invariante a transformações afins | ✓ | ✓ | ✓ | — | Nova |
| RF insensível a transformações afins | ✓ | ✓ | ✓ | ✓ | Mantida |
| SVR melhora com padronização (regret) | ✓ | ✗ | ✗ | ✓ | **Revista**: efeito do `epsilon` |
| MLP melhora com SS/RS (regret) | ✓ | ✓ | ✓ | ✓ | Mantida, atenuada no `tuned` |
| MinMax não ajuda o MLP | ✓ | ✓ | ✓ | ✓ | Mantida |
| QT degrada o ranking (Spearman) | Parcial (Ridge, RF, KNN) | Parcial (RF) | — | ✓ | Mantida em parte |
| Normalização por dataset supera SS no regret | ✗ | ✗ | ✗ | — | Nova (negativa) |
| SS nunca é significativamente pior que BL | ✓ | ✓ | ✓ | — | Nova |
| MLP sem padronização ≈ escolha aleatória | ✗ | — | — | ✓ | **Refutada** |

---

## 7. Lições aprendidas

- **O efeito do escalonamento do meta-alvo depende mais dos hiperparâmetros que do escalonamento em si.** Os padrões dos meta-modelos sensíveis à escala (`epsilon` do SVR, inicialização, taxa de aprendizado e regularização do MLP) pressupõem um alvo padronizado. Quando esses hiperparâmetros são ajustados, o efeito some no SVR e diminui à metade no MLP.
- **Ajustar hiperparâmetros vale mais que escolher a transformação.** No Ridge, o ajuste do `alpha` triplica a lacuna fechada (0,07 → 0,23), enquanto as transformações lineares não alteram nenhum resultado.
- **Ridge, KNN e RF são invariantes a transformações afins por construção**, e a invariância pode ser demonstrada analiticamente. Só transformações não lineares (Quantile, por linha) os afetam, e sempre para pior ou de forma neutra.
- **O MLP é o único caso em que o escalonamento importa mesmo com ajuste**, e o MinMaxScaler não serve: a centralização em zero é a propriedade que importa.
- **A normalização por dataset melhora o Spearman, mas não o algoritmo recomendado.**
- **O ganho prático é pequeno.** A melhor configuração supera o SBS em 0,008 de F1, e as diferenças entre transformações no regime `tuned` (fora o MLP) ficam abaixo de 0,003.

---

## 8. Conclusão

Este estudo avaliou se a transformação do meta-alvo influencia a qualidade da recomendação de algoritmos. Foram usados 308 datasets curados e deduplicados do OpenML, 7 algoritmos base, 76 meta-features do PyMFE, 5 meta-modelos e 7 transformações (5 por coluna e 2 por dataset), em dois regimes de hiperparâmetros e com validação cruzada 3×5.

Os resultados permitem avaliar cada hipótese:

- **H1 é confirmada apenas sob hiperparâmetros padrão.** Os meta-modelos sensíveis à escala do alvo (SVR e MLP) apresentam diferenças significativas no regime `default` (Friedman p < 10⁻⁹ em ambos). Com ajuste, o efeito desaparece no SVR (p = 0,18) e persiste no MLP (p < 10⁻⁶).
- **H2 é confirmada.** O Random Forest é insensível a transformações afins (Friedman p = 0,98 no `tuned`) e só é afetado por transformações não lineares.
- **H3 é revista.** Nenhuma técnica é a melhor em todos os meta-modelos, mas existe uma escolha segura: o StandardScaler nunca foi significativamente pior que o Baseline em nenhum meta-modelo, regime, métrica (regret, Spearman, MAE) ou meta-alvo.
- **H4 (nova) é confirmada.** O efeito do escalonamento diminui com o ajuste de hiperparâmetros, e no SVR o efeito era inteiramente explicado pelo `epsilon`.
- **H5 (nova) é refutada.** Normalizar por dataset não supera a padronização por coluna na recomendação.

A recomendação, portanto, é **padronizar o meta-alvo com centralização em zero (StandardScaler, ou o RobustScaler, que é equivalente)**. Ela não decorre de a padronização maximizar o desempenho em todos os modelos, mas de ser uma salvaguarda sem custo: torna o SVR e o MLP utilizáveis com hiperparâmetros padrão e não altera Ridge, KNN e RF. O MinMaxScaler não é um substituto, porque mantém o deslocamento positivo que prejudica o MLP. Quando há orçamento para ajustar hiperparâmetros, esse ajuste deve vir antes da escolha da transformação, porque é ele que produz os maiores ganhos.

---

## Notas para edição (não fazem parte do texto)

1. **Números calculados fora do pipeline.** As colunas W/E/D e n_ef da Tabela 2 e toda a Família 2 (comparações contra o SBS e o aleatório, com Holm m = 9) foram calculadas à parte, a partir de `resultados/predicoes_por_fold*.parquet`, com a mesma agregação de `NM.per_dataset`. Os demais números vêm de `resumo_nivel_meta_e_base.csv`, `wilcoxon_holm.csv`, `friedman.csv`, `resumo_sensibilidade_balanced_acc.csv` e do `RESULTADOS.md`. Para que o notebook reproduza tudo, essas contas precisam virar uma célula ou uma função em `estatistica.py`.
2. **Inconsistências corrigidas em relação ao notebook:**
   - a concordância mínima entre F1 e acurácia balanceada é 0,52 (KNN), não 0,61;
   - são 5 meta-modelos, não 4 (títulos das seções 4 e 5.3 do notebook).
3. **Hipóteses.** H1–H3 seguem a redação do relatório anterior; H4 e H5 são as propostas no `PLANO_REVISAO_RELATORIO.md`. Conferir a redação exata antes de levar o texto ao `.tex`.
4. **Figuras sugeridas** (no máximo duas no corpo do texto):
   - `resultados/figuras/heatmap_delta_regret_default.png` e `heatmap_delta_regret_tuned.png` lado a lado, numa única figura, como evidência visual da Seção 3;
   - opcional: um gráfico de dispersão com a sensibilidade (amplitude do regret entre transformações) no eixo x, a lacuna fechada no eixo y e uma seta de `default` para `tuned` por meta-modelo. As amplitudes já calculadas são, no `default` e no `tuned`: Ridge 0,006 → 0,002, SVR 0,010 → 0,003, RF 0,002 → 0,003, MLP 0,019 → 0,008 e KNN 0,002 → 0,001.
   - Os diagramas CD, os boxplots e as tabelas de rank médio ficam no apêndice ou só no notebook.
5. **Ressalvas** (o relatório não tem seção de limitações; decidir se entram no texto):
   - o `alpha` do Ridge foi escolhido no limite da grade (100);
   - o MLP usa uma única semente;
   - a grade do `epsilon` tem só dois valores (0,01 e 0,1).
