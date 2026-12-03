# Plano de revisão do relatório (versão em inglês)

**Arquivo alvo:** `docs/latex-report-en/relatorio-sbc.tex`
**Fonte dos novos números:** `novo_experimento/RESULTADOS.md`, `novo_experimento/resultados/*.csv` e `novo_experimento/resultados/figuras/`
**Restrições que continuam valendo:** comentários C1–C6 do professor (`RESPONSE.md`), voz impessoal e a decisão de não ter a seção de limitações (commit `0573e05`).

---

## 0. Decisão que vem antes de tudo

O relatório atual se apoia nos Experimentos 1–4. O `novo_experimento` mostrou que esses experimentos tinham problemas de método: datasets duplicados vazando entre os folds, one-hot e imputação globais antes da CV, recorte das predições em [0,1] antes do ranking e Wilcoxon sem correção. Algumas conclusões **mudaram**, como a do RobustScaler no SVR e a recomendação geral.

**Recomendação:** o novo experimento passa a ser a **evidência principal** do relatório. Os Experimentos 1–4 ficam num parágrafo curto (ou numa tabela "antes × agora"), apresentados como estudo preliminar cujas conclusões foram reavaliadas. Não dá para manter as duas versões como evidência do mesmo peso, porque elas se contradizem em pontos centrais.

> Se a escolha for outra, por exemplo manter os Exps. 1–4 e acrescentar um "Exp. 5", as seções 3 e 4 abaixo mudam de escopo, mas os itens de "conclusões que mudaram" continuam obrigatórios.

---

## 1. Conclusões que mudaram (precisam ser corrigidas em todo o texto)

| Afirmação atual no relatório | O que os novos resultados mostram | Onde aparece |
|---|---|---|
| RobustScaler é o padrão mais seguro | Recomendar **padronização centrada** (StandardScaler ≈ RobustScaler), com o Standard um pouco à frente no MLP. O Standard nunca ficou significativamente pior que o Baseline em nenhum modelo, regime, métrica ou meta-alvo | Resumo, último parágrafo da Conclusão |
| SVR + RobustScaler tem o maior F1 do estudo e reduz o erro em 9,6% | O ganho no SVR é **artefato do `epsilon` padrão** (0,1 diante de um alvo com desvio de ~0,2). Com o `epsilon` ajustado (CV aninhada), a diferença **no regret** some: Friedman p = 0,18, todos os Wilcoxon do regret n.s. e P(equivalente) = 1,0. Na MAE ainda há diferença no `tuned` (Friedman p = 5×10⁻⁴; o MinMax fica pior, +0,0014, p_Holm = 0,002), então escrever "o ganho na recomendação some", não "não há diferença alguma" | Resumo, §4.3 item 1, §4.5 SVR, Conclusão, H1 |
| Single Best = Random Forest (0,732) | Single Best = **XGBoost** em **todos os 15 folds** (SBS = 0,7053, escolhido nos folds de treino); VBS = 0,7281; aleatório = 0,6604; lacuna SBS→VBS de só 0,023 | §2.4, §4.1, §4.3, Tabelas 2 e 4 |
| MLP sem padronização é indistinguível da escolha aleatória | **Não se sustenta (verificado).** O pipeline não testava contra o aleatório; o teste foi feito à parte (Wilcoxon pareado por dataset, N = 308). MLP default/Baseline: F1 0,6879 contra 0,6604 do aleatório, **melhor que o aleatório** (224 vitórias × 82 derrotas, p = 8,5×10⁻²¹) e **pior que o SBS** (p = 9,6×10⁻⁸). O MinMax dá o mesmo (p = 1,6×10⁻²¹ contra o aleatório). Reformular para "pior que o Single Best", e remover "no better than random guessing" | Resumo, Contribuição 2, §4.3 item 2, §4.5 MLP, Conclusão |
| Quantile degrada o ranking na maioria dos modelos | **Mantida em parte**: piora o Spearman no RF (nos dois regimes) e no Ridge (default); no SVR e no MLP melhora em relação ao Baseline no `default`, mas nunca supera o Standard (no MLP `tuned` a melhora do regret não é significativa: Δ = −0,001, p_Holm = 1,0). O "Quantile melhor no MLP com PyMFE" deixa de ser destaque | §4.6 inteira, Tabela 8, Conclusão |
| MLP: padronização é obrigatória | **Mantida**, e é o único efeito que sobrevive ao ajuste de hiperparâmetros (tuned: Standard −0,0078 de regret, p_Holm = 2,6×10⁻⁴, P(melhor) = 0,99) | §4.5 MLP, Conclusão |
| Ridge e RF invariantes | **Mantida para scalers lineares.** Ridge identicamente invariante; RF tuned com Friedman (regret) p = 0,98. Atenção: no `default` o Friedman do regret é significativo no RF (p = 0,016) e, no `tuned`, no Ridge (p = 0,007), puxado pelo Quantile e pelas transformações por linha. A frase deve ser "invariante a transformações afins", não "invariante a qualquer transformação" | §4.5 |
| PyMFE "tornou detectável" o efeito no Ridge/SVR | Deixa de ser contribuição: todos os modelos agora usam as meta-features do PyMFE | §4.4, penúltimo parágrafo da Conclusão, Contribuição 5 |
| 78 meta-features do PyMFE | **81 extraídas, 76 usadas** pelos meta-modelos (`prepare_meta_dataset` remove as que têm < 80% de valores ou são constantes). No texto, citar 76 e explicar o filtro. (o `RESULTADOS.md` já foi corrigido) | Resumo, §3.1, §3.2, Conclusão |

**Achados novos que precisam entrar:**
- **Ajustar hiperparâmetros pesa mais que escalonar o alvo.** No Ridge, o `alpha` ajustado leva a lacuna fechada de 0,07 para 0,23, enquanto nenhum scaler linear muda nada.
- **Normalização por dataset (Row-MinMax, Row-Z)** melhora um pouco o Spearman, mas não melhora o regret. No RF tuned, o Row-Z é o pior (lacuna de 0,22 contra 0,33).
- **Ganho prático pequeno.** O melhor sistema (RF, qualquer transformação) fecha ~33% da lacuna (+0,008 de F1 sobre o SBS). No regime tuned, fora o MLP, as diferenças entre transformações ficam abaixo de 0,002, dentro do ROPE de ±0,005.
- **Sensibilidade com acurácia balanceada.** O padrão se repete; a concordância no ordenamento vai de 0,52 (KNN) a 0,93 (MLP).

---

## 2. Alterações por seção

### Resumo
- [ ] Reescrever por completo: 308 datasets curados do OpenML, 7 algoritmos base, 81 meta-features, 5 meta-modelos (Ridge, SVR, RF, MLP, **KNN**) × 7 transformações × 2 regimes (default/tuned), CV 3×5.
- [ ] Mensagem central: o efeito existe sobretudo porque os hiperparâmetros padrão de modelos sensíveis à escala pressupõem alvo padronizado; padronizar é uma salvaguarda barata que nunca prejudica; o ganho em nível base é pequeno diante da lacuna SBS→VBS.
- [ ] Remover os números antigos (51,8%, 36,3%, 9,6%) e a frase "RobustScaler emerges as the safest".

### 1. Introdução
- [ ] **Problema:** acrescentar as perguntas novas: (a) o efeito sobrevive ao ajuste de hiperparâmetros? (b) normalizar por dataset é melhor que por coluna?
- [ ] **Hipóteses:** revisar H1 (dizer que se refere a modelos sensíveis à escala *com hiperparâmetros padrão*), manter H2 e H3, e criar **H4** (o efeito diminui com ajuste de hiperparâmetros). Opcionalmente, **H5** sobre normalização por linha.
- [ ] **Contribuições:**
  - Contribuição 2 ("informative or no better than random"): ajustar conforme a reverificação do item da Seção 1.
  - Contribuição 3: reformular em termos de regret e lacuna fechada, com Holm.
  - Contribuição 5 ("progressively realistic scenarios" e "richer meta-features"): substituir por "protocolo com curadoria e deduplicação, CV aninhada e dois regimes de hiperparâmetros".
  - Nova contribuição: mostrar que parte do efeito atribuído ao escalonamento é interação com hiperparâmetros (o mecanismo do `epsilon` no SVR).
  - Nova contribuição (opcional): comparar normalização por coluna e por dataset.

### 2. Abordagem proposta
- [ ] **2.2 Pipeline:** atualizar a figura TikZ para incluir a CV aninhada (bloco de tuning interno) e deixar claro que os scalers do alvo são ajustados só no treino.
- [ ] **2.3 Técnicas:** acrescentar Row-MinMax e Row-Z, com fórmula aplicada por linha de $Y$ (por dataset). Explicar que **não são invertíveis para a escala original**, por isso a MAE não é reportada para elas (vem NaN no CSV) e elas são avaliadas só por ranking e regret.
- [ ] **2.3:** trocar "mean remains around 0.65" pela média real do novo meta-alvo: **0,66** (desvio de 0,21; já calculada em `dados/meta_target.csv`).
- [ ] **2.4 Métricas:**
  - Acc@1 **com empates** (tol. 1e-6) e versão prática (δ = 0,005).
  - Definir formalmente **VBS**, **SBS** (escolhido nos folds de treino) e **lacuna fechada** (ASlib): $(\text{F1}_{sel} - \text{SBS}) / (\text{VBS} - \text{SBS})$.
  - Regret passa a ser a métrica principal, MAE fica como secundária.
  - Corrigir "Single Best ... Random Forest" para "o algoritmo com maior média nos folds de treino (XGBoost em todos os folds)".
  - Manter a terminologia de C4/C6 (nível base × nível meta, algoritmo base × meta-modelo).

### 3. Metodologia experimental
- [ ] **3.1 Datasets:** substituir os Exps. 1–4 por um único protocolo: critérios de curadoria (padrão OpenML-CC18: sem regressões binarizadas nem dados artificiais; 100–5000 instâncias, 3–100 atributos, classe minoritária ≥ 10), deduplicação (nome normalizado + impressão digital de conteúdo) e 308 datasets finais. Citar `curadoria_excluidos.csv` e `datasets_excluidos.csv` para dizer quantos saíram e por quê.
- [ ] **Tabela 1 (perfil):** recalcular a partir de `dados/manifest_datasets.csv` e `dados/meta_features.csv`.
- [ ] **3.2 Meta-features:** 81 do PyMFE (mesmos 4 grupos). Remover o conjunto de 8 (subconjunto, conforme C5). Imputação e qualquer pré-processamento de X **dentro** da CV.
- [ ] **3.3 Algoritmos base:** 7 (KNN, DT, RF, GNB, SVM, **Regressão Logística**, **XGBoost**), em `Pipeline` com imputação + one-hot + StandardScaler dentro da CV. Atualizar a versão do scikit-learn (`requirements.txt`).
- [ ] **3.4 Meta-modelos:** descrever os dois regimes. `default` = hiperparâmetros do relatório anterior. `tuned` = grades da CV aninhada (`alpha` do Ridge; `C` e `epsilon` do SVR; os do RF; `alpha` e taxa de aprendizado do MLP; `n_neighbors` ∈ {3, 5, 10, 20} e `weights` do KNN), com grade interna de 3 folds **por transformação**. As grades estão em `GRIDS`, em `src/nivel_meta.py` (não em `src/config.py`). Dizer explicitamente que a CV interna **otimiza o Spearman médio por linha**, não o regret.
- [ ] **3.5 Validação:** CV 3×5 repetida no nível meta; aninhada no regime tuned.
- [ ] **3.6 Testes estatísticos:** substituir pela bateria nova:
  - Wilcoxon pareado de cada transformação contra o Baseline com correção de Holm (teste principal) + rank-biserial;
  - teste do sinal bayesiano com ROPE ±0,005 (P(melhor), P(equivalente), P(pior));
  - Friedman só como omnibus; diagrama CD só como visual (justificar com Benavoli et al. 2016);
  - métricas testadas: regret, Spearman e MAE.
  - Remover a lógica antiga de "duas famílias com m = 6".

### 4. Resultados e discussão
- [ ] **4.1 Distribuição do meta-alvo:** nova Tabela 2 com os 7 algoritmos (média, desvio, mediana) e os vencedores por dataset (XGBoost 91, LogReg 88, RF 60, DT 50, SVM 30, GNB 20, KNN 18). Incluir a figura `distribuicao_meta_alvo.png`. Destacar a lacuna estreita SBS→VBS (0,023).
- [ ] **4.2 Resultados gerais:** substituir a Tabela 3 pela **tabela de lacuna fechada** (modelo × regime × 7 transformações), já pronta em `RESULTADOS.md`. Figuras candidatas: `barras_closed_gap_default/tuned.png` ou `heatmap_delta_regret_*.png`.
- [ ] **4.3 Nível base:** refazer a Tabela 4 com `resumo_nivel_meta_e_base.csv` (F1 selecionado, regret e lacuna fechada; referências VBS/SBS/aleatório). Reescrever os quatro itens numerados conforme a Seção 1 deste plano.
- [ ] **Tabela 5 (Wilcoxon):** refazer com `wilcoxon_holm.csv` (delta, p_Holm, r_rb, P_melhor/P_equiv/P_pior). Sugestão: mostrar só o regret, nos dois regimes, e mandar Spearman/MAE para um apêndice ou deixar só no texto.
- [ ] **4.4 Testes de hipótese:** nova Tabela 6 de Friedman com `friedman.csv` (2 regimes × 5 modelos × 3 métricas). Remover a narrativa "PyMFE tornou o efeito detectável".
- [ ] **4.5 Análise por meta-modelo:**
  - *Ridge:* manter a prova da invariância afim e acrescentar o achado do `alpha` (0,07 → 0,23). Mencionar que o `alpha` = 100 caiu no limite da grade.
  - *KNN (novo):* meta-modelo clássico em ranking de algoritmos (linha de Brazdil et al.); justificar a inclusão por isso. Invariante a transformações afins por coluna pelo mesmo argumento do Ridge (vizinhos dependem só de X; a predição é média dos alvos). Nenhum efeito no regret (Friedman p = 0,16 default, 0,86 tuned); só o Quantile piora o Spearman no default (p_Holm = 0,026). O ajuste leva a lacuna fechada de 0,01 para 0,10. Fica abaixo de RF/SVR/Ridge e acima do MLP.
  - *SVR:* **reescrever.** Novo título no sentido de "o efeito é mediado pelo `epsilon`". Evidência: no Baseline, a CV interna escolhe `epsilon` = 0,01 em 14 de 15 folds; no Standard mantém 0,1 em 13 de 15.
  - *RF:* manter o argumento do critério de divisão e atualizar os números (tuned: Friedman p = 0,98; só o Quantile piora o Spearman, p_Holm = 0,035).
  - *MLP:* manter o mecanismo (bias do alvo, inicialização), mostrar que o efeito se atenua mas sobrevive no tuned, e que o MLP fica abaixo do SBS em quase todas as configurações (~250 datasets de treino não bastam). Refazer a Tabela 7 (MLP por experimento) como **MLP default × tuned** ou removê-la.
- [ ] **Nova subseção:** "Column-wise vs. dataset-wise normalization" (Row-MinMax/Row-Z: Spearman ↑, regret não melhora).
- [ ] **4.6 Quantile:** reduzir e corrigir conforme a Seção 1; remover a "exceção do MLP com PyMFE".
- [ ] **Nova subseção:** "Sensitivity to the base-level metric" com `resumo_sensibilidade_balanced_acc.csv` e `wilcoxon_holm_balanced_acc.csv`.
- [ ] **Nova subseção (curta):** "Comparison with the preliminary study", com a tabela "antes × agora" do fim de `RESULTADOS.md`, que substitui a atual Tabela 8 (consistência entre experimentos).

### 5. Conclusão
- [ ] Reescrever os itens por meta-modelo (agora cinco, com o KNN).
- [ ] Reavaliar as hipóteses: H1 confirmada só para modelos sensíveis com hiperparâmetros padrão; H2 confirmada; H3 revisar ("depende da arquitetura" continua valendo, mas agora existe uma recomendação que nunca prejudica); H4 nova.
- [ ] Nova recomendação final: padronizar o meta-alvo com StandardScaler (ou Robust); MinMax não substitui; ajustar os hiperparâmetros do meta-modelo traz mais ganho que escolher o scaler.
- [ ] Remover o parágrafo sobre 8 → 78 meta-features.
- [ ] Como não há seção de limitações, decidir se cabe uma frase sobre a lacuna SBS→VBS estreita (ela muda a leitura do "ganho pequeno").

### Bibliografia (`relatorio-sbc.bib`)
Acrescentar o que o novo protocolo usa (as fontes estão em `novo_experimento/research/notes/`):
- [ ] Bischl et al. 2016, **ASlib** (lacuna fechada, SBS/VBS);
- [ ] Bischl et al., **OpenML Benchmarking Suites / CC18** (critério de curadoria);
- [ ] Demšar 2006 (Friedman/Nemenyi, CD);
- [ ] Benavoli, Corani & Mangili 2016, *Should we really use post-hoc tests based on mean-ranks?*;
- [ ] Benavoli et al. 2017, *Time for a change* (teste bayesiano com ROPE);
- [ ] Cawley & Talbot 2010 (CV aninhada / viés de seleção);
- [ ] Nadeau & Bengio 2003 (*Inference for the generalization error*), se a CV repetida for discutida;
- [ ] Rivolli et al. (*Characterizing classification datasets*), complementando o `pymfe2020`;
- [ ] Grandini et al. 2020 (*Metrics for multi-class classification*), para justificar F1-macro e acurácia balanceada;
- [ ] XGBoost (Chen & Guestrin 2016).

---

## 3. Figuras disponíveis (`novo_experimento/resultados/figuras/`)

| Figura | Uso sugerido |
|---|---|
| `distribuicao_meta_alvo.png` | §4.1 |
| `barras_closed_gap_default.png` / `_tuned.png` | §4.2 (principal) |
| `default_vs_tuned_regret.png` | SVR/H4: mostra o efeito sumindo com o ajuste |
| `heatmap_delta_regret_*.png` | Alternativa compacta à Tabela 5 |
| `cd_regret_*.png` | Só como visual (não como teste) |
| `boxplot_regret_*.png`, `heatmap_delta_spearman_*`, `heatmap_delta_mae_*` | Apêndice ou não usar |

Copiar as escolhidas para `docs/latex-report-en/figures/` e usar `\graphicspath`, já que hoje o `.tex` não usa figuras externas. Atenção ao limite de páginas do template SBC.

---

## 4. Ordem de execução sugerida

1. Confirmar a decisão da Seção 0. (O "MLP ≈ aleatório" já foi reverificado e não se sustenta; ver Seção 1.)
2. Métodos (§2–3), que são a base de tudo.
3. Tabelas e figuras de resultados (§4), gerando o LaTeX a partir dos CSVs.
4. Discussão por modelo e subseções novas.
5. Conclusão e hipóteses.
6. Resumo e Introdução por último, alinhados ao que foi escrito.
7. Bibliografia, compilação (`pdflatex` + `bibtex`) e revisão final de terminologia (C1–C6) e voz impessoal.
8. (Fora do relatório) Atualizar `docs/latex-slides/` e o `latex-report-en.zip`, se ainda forem entregues.

---

## 5. Ressalvas da verificação (feita contra os CSVs em `resultados/` e `dados/`)

**Confirmado sem ressalva:** VBS/SBS/aleatório (0,7281 / 0,7053 / 0,6604); lacunas fechadas da tabela do `RESULTADOS.md`; MLP `tuned` Standard −0,0078 de regret (p_Holm = 2,6×10⁻⁴, P(melhor) = 0,99); SVR `tuned` regret com Friedman p = 0,18; RF `tuned` p = 0,98; o StandardScaler **nunca** é significativamente pior que o Baseline (F1 e acurácia balanceada, 2 regimes, 5 modelos com o KNN, 3 métricas: todas as diferenças significativas são de melhora); arquivos e figuras citados existem com os nomes do plano; as referências da bibliografia (exceto XGBoost) estão no vault de `research/notes/`.

**Corrigido no corpo deste plano:**
1. "MLP ≈ aleatório" é falso nos dados novos (Seção 1).
2. SBS é XGBoost em 15 de 15 folds, não "quase sempre".
3. 76 meta-features usadas, não 81.
4. Média do meta-alvo: 0,66.
5. Numeração das tabelas do `.tex` atual: 1 perfil, 2 meta-alvo, 3 Exp. 4, 4 nível base, 5 Wilcoxon, 6 Friedman, **7 MLP**, **8 consistência** (o plano dizia 6 e 7).
6. As grades ficam em `src/nivel_meta.py`.
7. SVR `tuned`: o efeito some no regret e no Spearman, não na MAE.

**Ressalvas de conteúdo (decidir antes de escrever):**
- **O que o `tuned` otimiza.** A CV interna escolhe hiperparâmetros pelo Spearman, não pelo regret. "O efeito some com ajuste" deve ser dito com essa condição. Um revisor pode perguntar se o resultado muda com seleção pelo regret.
- **H4 e o MLP.** "O efeito diminui com ajuste" vale para o SVR (some) e para o MLP (cai de −0,019 para −0,008 de regret, mas continua significativo). Formular H4 como "diminui", não "desaparece".
- **"Wilcoxon sem correção" (Seção 0).** No relatório atual, os testes de nível base já usam Holm (duas famílias, m = 6). Sem correção estavam só o post-hoc da MAE do MLP (l. 440 do `.tex`). Ajustar a frase para não atribuir ao relatório um erro maior do que ele tem.
- **"Tuned" do MLP com uma semente.** As diferenças do MLP podem ter parte de variância de inicialização. Como não há seção de limitações, citar isso em meia frase na §3.4 ou §4.5.
- **Escopo × páginas.** O plano acrescenta H4/H5, três subseções, 2–4 figuras e uma bibliografia maior. O template SBC costuma ter limite de páginas: conferir o limite da disciplina antes. Se apertar, cortar primeiro H5, a subseção "por dataset" (vira uma frase) e as figuras de CD.
- **`RESPONSE.md`.** As respostas a C4/C6 citam "Random Forest com 0,734 como melhor baseline estática" e a tabela de nível base antiga. Se o `RESPONSE.md` for reenviado ao professor junto do relatório novo, precisa ser atualizado. Para C5, manter o termo *handcrafted* para o conjunto do PyMFE, mesmo sem o subconjunto de 8.
- **Exps. 1–4 como "estudo preliminar".** Se forem mantidos num parágrafo, dizer em uma frase por que foram reavaliados (duplicatas, vazamento, sem ajuste). Senão, o leitor não entende por que os números mudaram.
- **Bibliografia.** XGBoost (Chen & Guestrin 2016) não está no vault, mas é referência padrão. Nadeau & Bengio só entra se houver teste t corrigido. Hoje não há, então pode sair.
- **Versão em português.** `docs/latex-report-br/` aparece como apagada no `git status` (arquivos em stage para remoção). Se a remoção não foi intencional, recuperar com `git restore --staged --worktree docs/latex-report-br`.
