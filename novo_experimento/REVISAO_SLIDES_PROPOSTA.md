# Slides em texto: proposta para a parte de Resultados em diante

Proposta para comparar com `REVISAO_SLIDES.md`. **As páginas 1–16 ficam iguais**; aqui estão só as páginas 17 em diante, refeitas no estilo do relatório (`relatorio-sbc.tex`):

- o **título de cada slide é o achado**, não o tema;
- cada resultado vem com o **porquê** (mecanismo), numa frase no slide e explicado nas notas;
- o slide traz **poucos números**, e os que ficam são os que sustentam o título; os testes estatísticos vão para a nota ou para uma linha de rodapé;
- uma **tabela de consistência** liga os resultados ao trabalho do Amorim (slide 8);
- a conclusão **retoma H1–H3** do slide 11.

## O que mudou em relação à versão atual

| Página atual | Nesta proposta | Por quê |
|---|---|---|
| 17 Seção 05 | 17: com roteiro das três perguntas | situa o público antes dos gráficos |
| 18 Panorama | 18: título vira o achado | o título antigo ("Panorama…") não dizia nada |
| 19 Invariantes | 19: entra a contagem de "mesma escolha" (308/308, 233/308) | mostra a invariância sem p-valor |
| 20 SVR | 20: mini-tabela default × tuned + `epsilon` escolhido | o mecanismo fica visível, não só narrado |
| 21 MLP | 21: **corrigido**: o MLP ajustado **empata** com o SBS (não "fica abaixo"); Standard > Robust sem ajuste | a afirmação antiga não sobrevive ao teste (p_Holm = 0,84) |
| 22 Heatmap | 22: default e tuned lado a lado | o contraste é a mensagem; com um só painel ele some |
| 23 Outras perguntas | 23: enxugado; o ganho prático vai para o 24 | havia quatro assuntos num slide |
| — | **24 (novo)**: nível base × nível meta | fecha o arco aberto no slide 8 |
| 24 Conclusões | 25: H3 reformulada com o que foi testado | "nenhuma superou o Standard" agora está verificado diretamente |
| 25 Mensagem | 26: recomenda o Standard (não "Standard ou Robust") | sem ajuste, o Robust perde para o Standard no MLP |
| 26 Encerramento | 27: perguntas prováveis atualizadas | — |

Tempo: a versão atual tem ~9 min de resultados à conclusão; esta tem ~10 min (1 slide a mais). Se faltar tempo, o slide 23 pode virar só nota do 22.

---

## Página 17 — Seção 05

**05 · Resultados**

Três perguntas: escalonar o alvo muda a escolha? Por quê? O que recomendar?

> **Notas:** Transição (~15 s). Vamos responder em três passos: primeiro, se o escalonamento muda a recomendação; depois, por que muda em alguns modelos e não em outros; e, no fim, o que fazer na prática.

---

## Página 18 — Panorama

VISÃO GERAL · LACUNA FECHADA (`0` = XGBoost fixo, `1` = oráculo)
**Sem ajuste, o alvo bruto derruba SVR e MLP. Com ajuste, só o MLP continua dependendo da escala.**

[Gráfico: lacuna fechada por meta-modelo (Ridge, KNN, RF, SVR, MLP); cinza = alvo bruto, verde = StandardScaler; painéis `default` e `tuned`]

- **Ridge, KNN e RF:** cinza e verde praticamente iguais nos dois painéis.
- **SVR:** abaixo de zero com o alvo bruto sem ajuste (`−0,20`); com ajuste, recupera-se mesmo sem escalonar (`0,15`).
- **MLP:** `−0,77` → `+0,07` com Standard sem ajuste; com ajuste, ainda depende dele (`−0,40` → `−0,05`).

> **Notas:** (~1 min) Este gráfico resume a história. No eixo vertical está a lacuna fechada: zero é empatar com o XGBoost fixo, um é acertar sempre como o oráculo. Cinza é o alvo bruto; verde é o alvo padronizado.
> À esquerda, sem ajuste de hiperparâmetros: em Ridge, KNN e Random Forest as barras são iguais. Já SVR e MLP, com o alvo bruto, caem abaixo de zero, ou seja, recomendam pior do que usar sempre o XGBoost. Com o StandardScaler, todos sobem para cima do zero.
> À direita, com hiperparâmetros ajustados: o SVR se recupera sozinho, mesmo com o alvo bruto; o MLP continua precisando da padronização.
> São três comportamentos diferentes, e os próximos três slides explicam o porquê de cada um.

---

## Página 19 — Os invariantes (H2)

RIDGE · KNN · RANDOM FOREST
**O escalonamento linear não muda a escolha desses três modelos**

- **Ridge e KNN, por construção:** reescalar o alvo só reescala a previsão; depois da inversão, a resposta é a mesma. Mesmo algoritmo recomendado em **308 de 308** datasets.
- **Random Forest, na prática:** mesmo algoritmo em **233 de 308**; nos outros, diferenças que se compensam *(ajustado: Friedman p = 0,98; equivalência prática com prob. 1,0)*.
- **A exceção é o não linear:** o `Quantile` piora o ranking da floresta nos dois regimes.

**Caixa (O que pesa mais):** Ajustar > escalonar
Ajustar o `alpha` do Ridge leva a lacuna fechada de `0,07` para `0,23`; no KNN, de `0,01` para `0,10`. Nenhum scaler linear muda um único resultado.

> **Notas:** (~1 min 15 s) Começando pelos que não se importam com a escala.
> No Ridge e no KNN a invariância é matemática. O Ridge é uma reta: se multiplico e desloco o alvo, a reta multiplica e desloca junto, e ao converter de volta a previsão é a mesma. O KNN prevê a média dos vizinhos, e os vizinhos são escolhidos só pelas meta-features: a média de notas reescaladas é a média reescalada. O resultado: o mesmo algoritmo recomendado em todos os 308 datasets.
> Na Random Forest a invariância é prática. A floresta escolhe as divisões somando o erro das sete colunas do alvo; padronizar muda um pouco o peso de cada coluna, mas, como os sete algoritmos têm dispersão parecida, quase nada muda: a escolha é a mesma em 233 dos 308 datasets, e nos demais as diferenças se compensam. O teste bayesiano dá equivalência prática com probabilidade 1.
> A exceção é o Quantile, que entorta a régua, como vimos no slide 15, e piora o ranking da floresta.
> E olhem a caixa: no Ridge e no KNN, ajustar hiperparâmetros triplica ou multiplica por dez o ganho, enquanto escalonar linearmente não muda nada. Essa ideia, ajustar pesa mais que escalonar, volta na conclusão.

---

## Página 20 — SVR

SVR · HIPERPARÂMETRO VS. ESCALA
**SVR: o ganho do escalonamento era o `epsilon` mal calibrado**

| | Alvo bruto | StandardScaler |
|---|---|---|
| Sem ajuste: lacuna fechada | `−0,20` | `0,20` |
| Com ajuste: lacuna fechada | `0,15` | `0,21` |
| `epsilon` escolhido pela validação interna | `0,01` (14 de 15 folds) | `0,1` (13 de 15 folds) |

- O SVR **ignora erros menores que `epsilon`** (padrão `0,1`). No F1 bruto, as diferenças entre algoritmos cabem nessa zona cega.
- Padronizar o alvo estreita a zona cega; **reduzir o `epsilon` faz o mesmo**. Com ajuste, as transformações empatam *(Friedman p = 0,18; equivalência prática com prob. 1,0)*.

> **Notas:** (~1 min 30 s) Este é o resultado mais interessante do ponto de vista metodológico. Sem ajuste, parece que escalonar o alvo faz milagre no SVR: a lacuna fechada sai de −0,20 para +0,20.
> O motivo é o epsilon. O SVR monta um tubo de tolerância e ignora qualquer erro menor que a largura do tubo, que por padrão é 0,1. Lembram do slide 10? As diferenças que decidem o campeão estão nos centésimos. Com o F1 bruto, essas diferenças caem dentro do tubo e o modelo simplesmente não as enxerga. Padronizar o alvo amplia a escala, e o mesmo tubo de 0,1 passa a ser estreito.
> A prova está na última linha da tabela. Quando deixamos a validação interna escolher, ela reduz o epsilon para 0,01 em 14 dos 15 folds com o alvo bruto, e mantém 0,1 em 13 dos 15 com o alvo padronizado. Ou seja, ela corrige sozinha a escala do tubo. Com esse ajuste, todas as transformações empatam.
> Moral: no SVR, escalonar o alvo era só um atalho para consertar um hiperparâmetro padrão pensado para alvos padronizados.

---

## Página 21 — MLP

MLP · SENSIBILIDADE REAL
**MLP: o único efeito que sobrevive ao ajuste**

- **Sem ajuste:** lacuna fechada de `−0,77` com o alvo bruto e `+0,07` com `StandardScaler`.
- **Com ajuste:** o `StandardScaler` ainda reduz o regret em `0,008` de F1 e muda a escolha em **276 de 308** datasets *(p Holm < 0,001)*.
- **O que importa é centralizar em zero:** o `MinMax` empata com o alvo bruto. O F1 já está em `[0, 1]`, então ele mantém as notas positivas e longe de zero.

**Caixa (Transparência):** ainda não é um bom seletor
Mesmo padronizado e ajustado, o MLP só **empata** com o XGBoost fixo *(p Holm = 0,84)*, abaixo da Random Forest.

> **Notas:** (~1 min 30 s) O MLP é o único em que o escalonamento importa mesmo depois do ajuste. Sem ajuste, com o alvo bruto, ele chega a −0,77 de lacuna fechada: perde para o XGBoost fixo por uma margem maior que a própria lacuna. Com o StandardScaler, sobe para +0,07. Com ajuste, a padronização ainda reduz o regret em 0,008 de F1, e mudar a transformação muda o algoritmo recomendado em 276 dos 308 datasets; nos outros modelos essa troca quase não mexe na escolha.
> Por quê? A rede começa com pesos pequenos, que produzem saídas perto de zero. Se as notas ficam todas em torno de 0,7, o treino gasta o esforço aprendendo esse deslocamento e enxerga pouco das diferenças entre algoritmos, que é o que define o campeão. Centralizar em zero remove o deslocamento.
> E reparem no contraste: o MinMax vai tão mal quanto não escalonar, porque o F1 já mora entre 0 e 1 e ele quase não mexe nos números. Não basta escalonar; é preciso centralizar.
> Por transparência: mesmo padronizado e ajustado, o MLP só empata com o XGBoost fixo. Com cerca de 250 datasets por fold de treino, a rede não é o melhor seletor. Mas, se for usada, padronizar o alvo é obrigatório.

---

## Página 22 — Onde a diferença é significativa

TESTES ESTATÍSTICOS · Δ REGRET CONTRA O ALVO BRUTO
**Com ajuste, só o MLP tem diferença significativa**

[Dois heatmaps lado a lado: `resultados/figuras/heatmap_delta_regret_default.png` (esquerda, "sem ajuste") e `resultados/figuras/heatmap_delta_regret_tuned.png` (direita, "com ajuste")]

Verde = melhor que o alvo bruto. `*` = Wilcoxon com correção de Holm, `p < 0,05`.

- **Sem ajuste:** SVR e MLP cheios de `*`.
- **Com ajuste:** só a linha do MLP. Nos outros quatro, tudo fica abaixo de `0,0025` de F1, dentro da **zona de empate prático (`±0,005`)**.

> **Notas:** (~1 min) Os dois mapas mostram a mesma análise antes e depois do ajuste. Cada célula é quanto a transformação muda o regret em relação ao alvo bruto: verde melhora, vermelho piora, e o asterisco marca significância após correção de Holm.
> À esquerda, sem ajuste, as linhas do SVR e do MLP estão cheias de asteriscos. À direita, com ajuste, a do SVR se apaga e só a do MLP continua. Nos outros quatro modelos, as diferenças ficam abaixo de 0,0025 de F1, metade da nossa zona de empate prático.
> Esse contraste é a evidência central do trabalho: boa parte do efeito do escalonamento era falta de ajuste.

---

## Página 23 — Outras perguntas

OUTRAS PERGUNTAS
**Normalizar por dataset ordena melhor o ranking, mas não escolhe melhor o campeão**

- **Por dataset (`Row-MinMax`, `Row-Z`):** melhora o Spearman, de forma significativa só no MLP, mas **não melhora o regret**. Na RF ajustada, o `Row-Z` fica atrás *(lacuna fechada `0,22` vs. `0,33`; não significativo)*.
- **Não linear (`Quantile`):** nunca supera o `StandardScaler`.
- **Outra métrica base:** com **acurácia balanceada** no lugar do F1, o padrão se repete: só o MLP muda de forma significativa.

> **Notas:** (~50 s) Três perguntas complementares.
> Primeiro, a normalização por linha, aquela que deixava A e B idênticos no slide 15. Ela ajuda a ordenar os algoritmos do meio do ranking, mas o que importa para recomendar é acertar o primeiro, e nisso ela não ajuda. Uma explicação plausível é que, ao apagar a diferença entre datasets fáceis e difíceis, ela também apaga a informação de magnitude que ajudaria a separar o primeiro do segundo.
> Segundo, o Quantile nunca bate o StandardScaler.
> Terceiro, se trocarmos o F1 pela acurácia balanceada como nota dos algoritmos, as conclusões não mudam: de novo, só o MLP reage.

---

## Página 24 [nova] — Nível base × nível meta

DE VOLTA AO NÍVEL BASE · AMORIM ET AL. (2023)
**No nível meta, a sensibilidade de cada família se repete, mas o risco de escolher mal some**

| Achado no nível base | Nível meta, sem ajuste | Nível meta, com ajuste |
|---|---|---|
| Árvores quase não mudam | ✓ Random Forest | ✓ Random Forest (+ Ridge e KNN) |
| SVM é muito sensível | ✓ SVR | ✗ some com o `epsilon` ajustado |
| Redes neurais são muito sensíveis | ✓ MLP | ✓ MLP |
| Escalonar errado pode ser pior que não escalonar | Em parte: só o `Quantile` | ✗ nenhuma piora significativa |
| A melhor técnica muda de caso a caso | ✗ o `Standard` nunca foi superado | ✗ idem |

**Caixa (Em nível base):** o ganho prático é pequeno
Melhor seletor: **Random Forest**, F1 de `0,713` contra `0,705` do XGBoost fixo (`+0,008`, **~1/3 da lacuna**). A escolha do scaler mexe numa fração disso.

> **Notas:** (~1 min 15 s) Voltando ao trabalho que inspirou este, no slide 8. Lá no nível base, Amorim e colegas viram três coisas: árvores quase não mudam, SVM e redes neurais mudam muito, e escolher o escalonador errado pode ser pior do que não escalonar.
> No nível meta, a sensibilidade por família se repete quando usamos a configuração de fábrica: a floresta não muda, o SVR e o MLP mudam. Mas, com hiperparâmetros ajustados, o SVR deixa de ser sensível; só a rede neural continua.
> A diferença maior está nas duas últimas linhas. No nível base, a melhor técnica variava de dataset para dataset e uma escolha errada podia custar caro. No nível meta, o StandardScaler nunca foi superado, e com ajuste nenhuma transformação piorou o resultado de forma significativa. Ou seja, aqui existe uma escolha segura.
> E a caixa é o retrato honesto do impacto prático: o melhor seletor, a Random Forest, ganha 0,008 de F1 sobre usar sempre o XGBoost, um terço da margem possível. A escolha do scaler mexe numa fração disso.

---

## Página 25 — Conclusões

CONCLUSÕES
**As hipóteses, revisitadas**

H1 · **Em parte (sensíveis):** SVR e MLP reagem sem ajuste, mas só o **MLP** mantém o efeito com ajuste. No **SVR**, era o `epsilon`.
H2 · **Confirmada (invariantes):** a **Random Forest** escolhe o mesmo com qualquer transformação linear, e **Ridge** e **KNN** são idênticos por construção.
H3 · **Refutada:** existe uma escolha segura. Toda diferença significativa contra o **StandardScaler** foi a favor dele, em todos os modelos, regimes e métricas base.

**Ajustar os hiperparâmetros do meta-modelo pesa mais do que escalonar o alvo.**

**Caixa (Recomendação prática):** Padronize o meta-alvo
Use **StandardScaler**. Não use **MinMax** como substituto. E ajuste os hiperparâmetros do meta-modelo antes de se preocupar com o scaler.

> **Notas:** (~1 min 15 s) Voltando às três hipóteses do início.
> H1 se confirma em parte: os dois modelos sensíveis reagem com a configuração de fábrica, mas, depois do ajuste, só o MLP mantém o efeito. No SVR, era o epsilon descalibrado.
> H2 se confirma: a floresta escolhe o mesmo algoritmo com qualquer transformação linear, e Ridge e KNN são invariantes por construção.
> H3 é refutada, e isso é uma boa notícia. Comparamos o StandardScaler com cada uma das outras seis opções, em todos os modelos, nos dois regimes e com as duas métricas base: sempre que a diferença foi significativa, ela foi a favor dele. Ao contrário do nível base, aqui não é preciso escolher um escalonador diferente para cada caso.
> A recomendação: padronize o alvo com o StandardScaler, nunca com o MinMax, e coloque o esforço principal no ajuste de hiperparâmetros.

---

## Página 26 — Mensagem final

**Padronizar o meta-alvo não custa nada e nunca atrapalha.**
Mas o que mais pesa é ajustar o meta-modelo.

> **Notas:** (~20 s) A frase para levar para casa. Leia devagar e faça uma pausa. O StandardScaler no alvo é uma salvaguarda barata: protege os modelos sensíveis à escala e não custa nada aos outros. Mas não substitui o ajuste de hiperparâmetros.

---

## Página 27 — Encerramento

**Obrigado!**

Informações de Contato
llsr@ic.ufal.br
linkedin.com/in/laelsantarosa

> **Notas:** Encerramento e perguntas (10 min). Deixe este slide na tela.
> Perguntas prováveis:
>
> - **StandardScaler ou RobustScaler?** Com ajuste, são equivalentes. Sem ajuste, no MLP, o Standard é significativamente melhor (0,006 de regret a menos, p Holm = 0,002). Por isso a recomendação é o Standard.
> - **A Random Forest é exatamente invariante?** Não. A floresta multi-saída soma o erro das 7 colunas na divisão, e padronizar muda um pouco o peso de cada coluna. Como os desvios dos 7 algoritmos são parecidos, o efeito é desprezível: mesma escolha em 233 de 308 datasets e equivalência prática com probabilidade 1. Exatas são só Ridge e KNN.
> - **Por que o MLP+Standard ajustado (−0,05) ficou abaixo do padrão (+0,07)?** Primeiro, a escala: 0,12 de lacuna fechada são só ~0,003 de F1, abaixo do ROPE de 0,005. Segundo, a validação interna otimiza Spearman, que de fato melhorou (0,450 → 0,461), não o regret; e, com ~164 datasets nos folds internos, a escolha de hiperparâmetros da rede é ruidosa. Terceiro, o `max_iter` foi 2000 no padrão e 1000 no ajustado; isso será igualado na versão final.
> - **Por que otimizar Spearman na validação interna se a métrica principal é o regret?** O Spearman usa o ranking inteiro e dá um sinal mais estável que o regret, que depende só do primeiro colocado, em folds internos pequenos.
> - **O ganho de 0,008 vale a pena?** É ~1/3 da margem disponível (0,023). A margem é pequena porque o XGBoost já é um SBS forte. Além da floresta, só o Ridge ajustado supera o XGBoost fixo de forma significativa (+0,005).
> - **Por que não usar log ou logit no F1?** Não foi testado; fica como trabalho futuro.
> - **E se o meta-alvo não fosse limitado em [0, 1] (RMSE, tempo de execução)?** Bom trabalho futuro: com escalas que variam em ordens de grandeza, o escalonamento tende a pesar mais, inclusive na floresta multi-saída, se os desvios entre algoritmos forem muito diferentes.
> - **A CV 3×5 repetida inflou o N para 924?** Não. Fazemos a média das 3 repetições por dataset antes dos testes, então N = 308 pares.

---

## Notas para conferir antes de passar para o Canva

1. **Números novos** (não estão no notebook nem nos CSVs; calculados a partir de `resultados/predicoes_por_fold*.parquet`):
   - mesma escolha em 308/308 (Ridge, KNN), 233/308 (RF ajustada) e 32/308 (MLP ajustado, o que dá os "276 de 308" que mudam);
   - MLP+Standard ajustado contra o SBS: −0,001, p Holm = 0,84;
   - Ridge ajustado contra o SBS: +0,005, p Holm = 0,021;
   - Standard contra cada transformação (Wilcoxon + Holm, regret): nenhuma o supera, e o Robust perde para ele no MLP sem ajuste.
2. **Slide 22:** a figura do regime `default` já existe (`heatmap_delta_regret_default.png`); basta montar as duas lado a lado no Canva.
3. **Slide 24:** "nenhuma piora significativa com ajuste" vale para o regret. No Spearman, o Quantile ainda piora o ranking da floresta com ajuste (p Holm = 0,035), o que está dito no slide 19.
