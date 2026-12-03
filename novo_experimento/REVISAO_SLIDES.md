# Slides em texto — IC-ML 2026

Espelho em texto do deck no Canva: https://www.canva.com/design/DAHcbaOBxMQ (25 páginas).
Tirado da versão salva em 2026-12-01. Gráficos e diagramas são imagens e aparecem só como [indicação].

---

## Página 1 — Capa

**The Effect of Meta-Target Scaling on the Performance of Meta-Learning Systems for Algorithm Selection**

Lael de Lima Santa Rosa
Desenvolvedor · Centro de Inovação EDGE

> **Notas:** Abertura (~20 s). Leia o título e traduza a ideia em uma pergunta: em meta-aprendizagem, todo mundo escalona as meta-features, mas quase ninguém pensa no alvo que o meta-modelo aprende. Esta fala responde se isso importa, quando e por quê.

---

## Página 2 — Quem fala

**Quem fala**

Lael de Lima Santa Rosa
Desenvolvedor · Centro de Inovação EDGE

Trabalho com desenvolvimento de software de missão crítica para indústria, contribuo na aplicação de ML para pesquisas no Instituto de Física (UFAL) e desenvolvo esta pesquisa em meta-aprendizagem sob orientação do Prof. Dr. Lucas Amorim, expandindo o trabalho dele do nível base para o nível meta.

llsr@ic.ufal.br · linkedin.com/in/laelsantarosa

[Foto com o rótulo "class: speaker 0.99"]

> **Notas:** (~25 s) Apresente-se rapidamente: desenvolvedor no EDGE, com ML aplicado no Instituto de Física. A pesquisa é orientada pelo Prof. Lucas Amorim e leva o trabalho dele sobre escalonamento do nível base para o nível meta.

---

## Página 3 — Seção 01

**01 · Meta-aprendizagem**

Aprender a aprender: usar o que já sabemos de tarefas anteriores para resolver as novas.

> **Notas:** Transição (~10 s). A ideia em uma frase: aprender a aprender. Em vez de começar cada problema do zero, reaproveitar o que já se sabe de problemas anteriores. O próximo slide traz a definição formal.

---

## Página 4 — Definição

DEFINIÇÃO
**O que é meta-aprendizagem?**

"Meta-aprendizagem é o estudo de métodos que exploram meta-conhecimento para obter modelos e soluções eficientes adaptando processos de aprendizagem de máquina."

P. Brazdil et al. (2022). *Metalearning: Applications to Automated Machine Learning and Data Mining*. Springer.

Na prática, a forma mais clássica de **adaptar o processo** é decidir **qual algoritmo usar** em cada novo problema.

> **Notas:** (~25 s) Definição do livro de referência da área. Destaque duas palavras: meta-conhecimento (o histórico de como os algoritmos se saíram em tarefas anteriores) e adaptar (usar isso numa tarefa nova). E qual é a forma mais direta de adaptar o processo? Decidir qual algoritmo usar — que é onde entramos agora.

---

## Página 5 — Seleção de algoritmos

DA DEFINIÇÃO À NOSSA TAREFA · RICE (1976)
**Adaptar o processo: qual algoritmo escolher?**

Nenhum classificador vence em todos os datasets e testar todos do zero é caro. Rice (1976) modelou essa decisão com um seletor **S**:

[Diagrama: x → f(x) → S → α → y]

Aqui entra a **meta-aprendizagem**: usar o meta-conhecimento de datasets passados para treinar o seletor **S**.

> **Notas:** (~50 s) Como essa definição abstrata vira um problema real? Diante de um dataset novo, nenhum classificador vence sempre, e testar todos toda vez custa caro.
> Lá em 1976, Rice desenhou exatamente essa escolha: de um problema x, extraímos características f(x); um seletor S olha só para elas e escolhe o algoritmo α que deve dar o maior desempenho y.
> Onde entra a meta-aprendizagem que acabamos de definir? Ela usa o histórico de experimentos passados — o nosso meta-conhecimento — para aprender esse seletor S. No nosso caso: dataset novo, 76 meta-features, meta-modelo, 7 classificadores candidatos e nota F1-macro. E como construímos esse S na prática? É o próximo slide.

---

## Página 6 — Como construir o seletor S

COMO CONSTRUIR O SELETOR S
**Prever notas em vez de só apontar um vencedor**

- **Por que não classificar direto?** Prever apenas o nome do algoritmo campeão ignora *por quanto* ele venceu e força escolhas arbitrárias em empates técnicos.
- **Seleção via regressão:** a partir da ficha numérica do dataset (**X**, *meta-features*), o meta-modelo estima a nota de cada candidato (**Y**, *meta-alvo*).
- **Escolha e ranking de uma vez:** recomendamos o algoritmo de maior nota prevista e ganhamos a ordem completa de todos os candidatos (regressão multi-saída).

**Caixa (Na prática):** 1 dataset = 1 exemplo de treino
Entrada (**X**): 76 medidas do dataset *(linhas, classes, correlações...)*.
Saída (**Y**): as 7 notas de desempenho — recomendamos a maior.

> **Notas:** (~45 s) Como construímos esse seletor S na prática? Poderíamos tratar como classificação — prever direto qual algoritmo ganha. Só que isso esconde se o primeiro ganhou por muito ou por milésimos, e cria escolhas arbitrárias quando há empate no topo.
> Por isso usamos regressão multi-saída: a partir da ficha técnica do dataset — o nosso X, as meta-features —, o meta-modelo prevê a nota esperada de cada candidato — o nosso Y, o meta-alvo — e recomendamos a maior, o que já entrega o ranking completo.
> Na caixa ao lado fica fácil visualizar: aqui cada dataset inteiro é uma única linha de treino, com 76 medidas entrando no X e 7 notas saindo no Y. Montado esse pipeline, vamos ver na próxima seção o trabalho relacionado que motivou esta pesquisa.

---

## Página 7 — Seção 02

**02 · Trabalho relacionado**

O que já sabemos sobre escalonar entradas no nível base.

> **Notas:** Transição (~10 s). Agora que o pipeline do seletor está claro, vamos olhar primeiro para o estudo no nível base que inspirou esta pesquisa.

---

## Página 8 — Trabalho relacionado

INSPIRAÇÃO · AMORIM, CAVALCANTI E CRUZ (2023)
**No nível base, escalonar as entradas importa**

- **Por que escalonar?** Na classificação comum (nível base), colocamos atributos de unidades diferentes na mesma faixa para que números grandes não dominem o modelo.
- **A escolha importa (e tem risco):** a melhor técnica variou conforme o dataset, e **escolher o escalonador errado pode ser pior do que não escalonar**.
- **Depende da família do modelo:** árvores e seus ensembles quase não mudam; SVM e redes neurais (MLP) são muito sensíveis.

*"The choice of scaling technique matters for classification performance". Applied Soft Computing, 133 (2023).*

**Caixa (Exemplo no nível base):** Análise de crédito
Sem escalonar: **Idade** (`20 a 60` anos) vs. **Renda** (`R$ 1.500 a 15.000`) — a renda domina o cálculo só pela unidade.
Escalonando: ambas vão para `[0, 1]` (**MinMaxScaler**) ou para média `0` e desvio `1` (**StandardScaler**).

> **Notas:** (~55 s) Este é o trabalho do meu orientador, com Cavalcanti e Cruz, que inspirou o meu. Eles estudaram o escalonamento lá no nível base, na classificação comum. Olhem o exemplo na caixa: numa análise de crédito, a idade vai de 20 a 60 anos e a renda de 1.500 a 15.000 reais; sem escalonar, a renda domina o modelo só por estar na casa dos milhares, mesmo sem ser mais informativa. Escalonar coloca as duas na mesma régua — por exemplo, levando ambas para o intervalo de 0 a 1 com o MinMaxScaler, ou para média zero e desvio 1 com o StandardScaler.
> Comparando cinco técnicas — além de não escalonar — em 20 classificadores e 82 datasets, surgiram dois grandes achados. Primeiro: a escolha da técnica importa, a melhor muda de dataset para dataset, e escolher mal pode prejudicar mais do que deixar os dados crus. Segundo: a sensibilidade depende do modelo — árvores e ensembles, como Random Forest e XGBoost, quase não mudam; já SVM e redes neurais mudam muito.
> Só que tudo isso olha para as entradas do nível base. E quando vamos para o nível meta?

---

## Página 9 [nova] — Formulação do problema

**03 · Formulação do problema e o experimento**

Escalonamos as meta-features (X). E o alvo (Y) que o meta-modelo aprende?

> **Notas:** Transição (~10 s). No nível meta, todo mundo já escalona as meta-features de entrada. Agora entramos na pergunta central do trabalho: e o alvo Y que o meta-modelo precisa prever?

---

## Página 10 [antiga 9] — Como é o meta-alvo bruto

ANATOMIA DO ALVO (Y)
**Como é o meta-alvo bruto na prática?**

- O meta-alvo (**Y**) é o **F1** de cada algoritmo em cada dataset: uma nota de acerto entre **0 e 1**.
- **Comprimido e longe de zero:** as notas ficam concentradas no meio da faixa positiva (desvio ~0,2), nunca oscilando em torno de zero.
- **O dataset pesa mais que o algoritmo:** a nota muda muito de um problema fácil para um difícil, mas varia pouco entre os algoritmos no mesmo problema.

**Caixa (Exemplo real do problema):** O sinal útil é pequeno
Dataset A (fácil): **0,90 · 0,92 · 0,95**
Dataset B (difícil): **0,40 · 0,42 · 0,45**
O ranking é o mesmo, mas a diferença bruta está quase toda entre **A** e **B**.

> **Notas:** (~50 s) Antes de mexer no alvo Y, vamos olhar para a cara dele. O nosso Y é o F1 de cada algoritmo em cada dataset — na prática, uma nota de prova de 0 a 1.
> Duas características desse dado chamam atenção logo de cara. Primeira: essas notas vivem espremidas numa faixa estreita e sempre positivas, longe do zero — bem diferente do formato "centrado em zero" que vários algoritmos de aprendizado preferem.
> Segunda — olhem o exemplo na caixa: num dataset fácil A, três algoritmos tiram 0,90, 0,92 e 0,95; num dataset difícil B, tiram 0,40, 0,42 e 0,45. Para escolher o campeão, o que nos interessa são os centésimos de diferença dentro do mesmo dataset. Só que, no número bruto, o salto de A para B é dez vezes maior! Isso motiva testar tanto padronizar cada algoritmo globalmente quanto normalizar as notas dentro de cada dataset.

---

## Página 11 [antiga 10] — A pesquisa

A LACUNA CIENTÍFICA
**Escalonar o meta-alvo importa?**

* Existe diferença relevante?
* Há uma recomendação geral que funcione para qualquer meta-modelo?

**Caixa (Pergunta de pesquisa):** Escalonar o meta-alvo
Melhora a escolha do algoritmo?

> **Notas:** (~1 min 10 s) Juntando tudo o que acabamos de ver: na prática, todo mundo padroniza o X do seletor, mas entrega o Y cru. Olhando para a caixa à direita, queremos saber se escalonar esse Y melhora a escolha do algoritmo — e, quando muda, se é efeito da escala mesmo ou só falta de ajuste de hiperparâmetros.
> As nossas três hipóteses nascem direto dos dois slides anteriores:
> H1 (os sensíveis): lá no nível base, SVM e redes neurais já eram os mais sensíveis à escala; e acabamos de ver que o F1 vive espremido entre 0 e 1, longe de zero. Modelos que dependem de margens e distâncias no espaço do alvo, como o SVR, ou de descida de gradiente, como o MLP, devem sentir essa escala — esperamos diferenças estatisticamente significativas entre as técnicas.
> H2 (os invariantes): numa árvore, quem define as divisões é só o X — o Y entra apenas na média das folhas. Se trocarmos uma nota de 0–1 por 0–10 e convertermos de volta no fim, a recomendação é a mesma. Isso vale para transformações lineares; as não lineares, como a Quantile, ficam fora dessa garantia.
> H3 (sem bala de prata): como no nível base nenhuma técnica venceu sempre — e aqui temos tanto o problema de centralizar em zero quanto o salto entre datasets fáceis e difíceis — apostamos que não haveria uma transformação campeã universal. Vamos ver no experimento o que aconteceu.

---

## Página 12 [antiga 11] — Seção 04 [EXCLUIR]

**04 · Experimento**

Como testar 7 transformações do alvo de forma justa.

> **Notas:** Transição (~10 s). Para testar essas hipóteses sem viés, montamos um protocolo cuidadoso contra vazamento de dados e falta de ajuste.

---

## Página 13 [antiga 12] — Configuração experimental

CONFIGURAÇÃO EXPERIMENTAL
**308 datasets, 5 meta-modelos**

- **Base de problemas:** 308 datasets de classificação do OpenML, curados e sem duplicatas.
- **Gerar o meta-alvo (Y):** 7 classificadores *(KNN, Árvore, RF, Naive Bayes, SVM, Reg. Logística e XGBoost)* em validação 5-fold → nota **F1-macro**.
- **Extrair as entradas (X):** 76 *meta-features* do PyMFE, padronizadas dentro de cada fold.
- **Treinar o seletor:** 5 meta-modelos de famílias distintas — **linear (Ridge), vizinhos (KNN), árvores (Random Forest), kernel (SVR - RBF) e rede neural (MLP)** — avaliados em validação cruzada repetida.

> **Notas:** (~1 min) Nossa configuração experimental segue exatamente os blocos do seletor. Começamos com 308 datasets do OpenML curados e deduplicados — versões repetidas do Iris, por exemplo, vazariam informação entre treino e teste. No nível base, rodamos 7 classificadores com pré-processamento dentro da validação cruzada para gerar o F1-macro, que é o nosso Y. Do lado das entradas, extraímos 76 meta-features com o PyMFE. E como seletor testamos 5 meta-modelos de famílias bem diferentes de propósito: linear (Ridge), vizinhos (KNN), árvores (Random Forest), kernel (SVR) e rede neural (MLP).
> Na caixa ao lado está uma peça central do trabalho: rodamos tudo tanto com a configuração de fábrica (`default`) quanto ajustando hiperparâmetros separadamente para cada transformação (`tuned`, via validação aninhada de 3 folds otimizando Spearman). Se um efeito aparece no `default` e some no `tuned`, descobrimos que o problema era falta de ajuste, e não o alvo bruto.

---

## Página 14 [antiga 13] — Transformações do meta-alvo

TRANSFORMAÇÕES DO META-ALVO
**7 formas de tratar o Y**

- **Alvo bruto (`Baseline`):** o F1 entra sem transformação (referência).
- **Lineares por algoritmo/coluna (3):** **StandardScaler** *(média 0, desvio 1)*, **RobustScaler** *(mediana e intervalo entre quartis, resistente a extremos)* e **MinMaxScaler** *(leva para `[0, 1]`)*.
- **Não linear por coluna (1):** **QuantileTransformer** *(força formato de curva normal, distorcendo distâncias)*.
- **Relativas por dataset/linha (2):** **Row-MinMax** e **Row-Z** *(comparam os 7 algoritmos só dentro do mesmo dataset; não são invertíveis)*.

> **Notas:** (~1 min) Testamos sete formas de entregar o Y ao meta-modelo, divididas em quatro ideias. Primeiro, o alvo bruto sem mexer em nada. Segundo, as três lineares por coluna — isto é, padronizando cada algoritmo ao longo dos datasets de treino: Standard e Robust centralizam em torno de zero e ampliam a escala; já o MinMax quase não muda nada porque o F1 já mora entre 0 e 1, e guardem esse detalhe. Terceiro, o Quantile, que também é por coluna mas entorta a escala para forçar uma distribuição normal. E quarto, duas normalizações por linha, muito usadas na literatura para remover aquela diferença entre dataset fácil e difícil que vimos antes: elas medem só o desempenho relativo entre os 7 candidatos e não têm inversão para o F1 original.
> Cuidado contra vazamento: tudo que é por coluna aprende média e desvio exclusivamente no treino de cada fold; e o que é por linha olha só para o próprio dataset de treino, sem tocar no teste.

---

## Página 15 [nova] — Exemplo das transformações

TRANSFORMAÇÕES NA PRÁTICA
**O que cada uma faz com as mesmas notas**

**Meta-alvo bruto (F1):**


|              | KNN  | SVM      | XGBoost |
| -------------- | ------ | ---------- | --------- |
| A (fácil)   | 0,95 | 0,97     | 1,00    |
| B (difícil) | 0,40 | 0,42     | 0,45    |
| C            | 0,60 | **0,70** | 0,65    |

**Esquerda — Por coluna (a coluna do KNN):**


|          | A    | B          | C      |
| ---------- | ------ | ------------ | -------- |
| Bruto    | 0,95 | 0,40       | 0,60   |
| Standard | 1,54 | −1,25     | −0,24 |
| Robust   | 1,16 | −0,66     | 0,00   |
| MinMax   | 0,95 | 0,39       | 0,60   |
| Quantile | 1,32 | **−1,58** | 0,01   |

*Lineares: mudam a régua, mantêm as proporções. Quantile: a distância B→C era a menor e vira a maior.*

**Direita — Por linha (Row-MinMax):**


|   | KNN | SVM | XGBoost |
| --- | ----- | ----- | --------- |
| A | 0   | 0,4 | 1       |
| B | 0   | 0,4 | 1       |
| C | 0   | 1   | 0,5     |

*A e B ficam **idênticos**: só sobra quem ganha dentro de cada dataset (Row-Z faz o mesmo).*

**Caixa (Em uma frase):** Coluna × linha
Por coluna, cada algoritmo é comparado consigo mesmo nos vários datasets; por linha, os algoritmos são comparados entre si dentro de um dataset.

> **Notas:** (~1 min) Para ficar concreto, vamos usar três datasets e três algoritmos. A e B são aqueles do slide 10, o fácil e o difícil; no C, quem ganha é o SVM.
> À esquerda, pegamos só a coluna do KNN. Standard e Robust centralizam em zero e ampliam a escala, mas mantêm as proporções: o que estava mais longe continua mais longe. O MinMax quase não mexe, porque o F1 já vai praticamente de 0 a 1. Já o Quantile entorta a régua: de B para C a distância era de 0,20, a menor, e depois dele vira a maior. É isso que significa "não linear".
> À direita, normalizamos cada linha. Olhem A e B: viraram exatamente a mesma linha. A diferença entre dataset fácil e difícil sumiu, e só ficou a ordem dos algoritmos dentro de cada dataset. Por isso essas transformações não têm volta para o F1 original.
> (Se perguntarem: os valores por coluna foram calculados com os scalers ajustados na coluna real do KNN do nosso meta-alvo.)

---

## Página 16 [antiga 14] — Como medir

COMO MEDIR
**O que conta é a escolha final**

- **Regret (métrica principal):** quanto F1 perdemos em relação ao **oráculo** *(acertar sempre o melhor algoritmo real de cada dataset)*.
- **Lacuna fechada:** quanto o seletor avança entre o **SBS** *(usar sempre o mesmo algoritmo fixo)* e o **oráculo** (`1` = oráculo, `0` = SBS, `< 0` = pior que não usar meta-aprendizagem).
- **Métricas secundárias:** **Spearman** *(qualidade do ranking completo dos 7 algoritmos)* e **MAE** *(erro numérico na previsão do F1)*.

> **Notas:** (~1 min 15 s) Como o objetivo do seletor é recomendar um algoritmo, nossa métrica principal é o regret — quanto de F1 deixamos na mesa em relação ao oráculo, que seria acertar sempre o campeão real de cada dataset.
> Para colocar esse número em perspectiva, olhem a caixa: escolher sempre o XGBoost fixo em tudo — o nosso SBS, Single Best Solver — já entrega F1 médio de 0,705; e o oráculo chega a 0,728. Ou seja, toda a margem possível entre não fazer meta-aprendizagem e ser perfeito é 0,023 de F1. A lacuna fechada traduz isso numa régua fácil: 0 é empatar com o XGBoost fixo, 1 é atingir o oráculo, e negativo significa que o seletor atrapalhou. Detalhe curioso: a margem é estreita não porque o XGBoost ganhe sempre — ele vence em 91 dos 308 datasets, quase empatado com a Regressão Logística (88) —, mas porque quando perde costuma ficar perto do líder.
> Spearman e MAE entram como apoio. E na estatística, além de Wilcoxon com correção de Holm, usamos um teste bayesiano com zona de empate prático, o ROPE: variações menores que meio centésimo de F1 (0,005) contam como equivalentes na vida real.

---

## Página 17 [nova] — Como avaliamos

COMO AVALIAMOS
**Ajuste justo, três métricas e um teste por comparação**

**1 · Ajuste dos meta-modelos**
Para cada transformação, os hiperparâmetros do meta-modelo são escolhidos por uma **validação cruzada interna** (3 folds), feita só nos dados de treino. Cada transformação recebe o seu melhor ajuste, e nenhuma sai em vantagem por usar a configuração padrão.

**2 · Métricas** (o ganho é sempre da transformação em relação ao alvo bruto; **positivo = melhor**)

- **MAE:** erro médio na previsão das notas dos algoritmos. *Acerta os valores?*
- **Spearman:** concordância entre o ranking previsto e o real dos 7 algoritmos. *Acerta a ordem?*
- **Regret:** quanto F1 se perde em relação ao oráculo, que sempre acerta o melhor algoritmo. *A escolha foi boa?* **(métrica principal)**

As transformações por dataset (`Row-MinMax`, `Row-Z`) não voltam para a escala do F1, por isso não têm MAE.

**3 · Teste estatístico**
**Wilcoxon pareado**: compara cada transformação com o alvo bruto, dataset a dataset (308 pares). Usa **correção de Holm** porque cada modelo faz várias comparações por métrica. `*` = diferença significativa (p < 0,05 após Holm).

**Significativo não quer dizer grande:** o `*` mostra que a diferença se repete entre os datasets. Se ela for menor que `0,005` (MAE e regret) ou `0,02` (Spearman), conta como **empate na prática**.

> **Notas:** (~1 min 15 s) Antes do resultado, três coisas sobre como avaliamos.
> Primeiro, o ajuste. Não comparamos os modelos com a configuração de fábrica, porque um hiperparâmetro mal calibrado para uma escala poderia parecer efeito da transformação. Para cada transformação, uma validação interna, só no treino, escolhe os hiperparâmetros. Cada opção compete com o seu melhor ajuste.
> Segundo, as métricas. A MAE pergunta se o modelo acerta as notas; o Spearman, se acerta a ordem dos algoritmos; e o regret, a principal, se a escolha final foi boa: quanto de F1 deixamos na mesa em relação a um oráculo que sempre acerta. Na tabela seguinte, tudo aparece como ganho sobre o alvo bruto: positivo é melhor. As duas transformações por dataset não têm MAE, porque não dá para voltar delas para o F1 original.
> Terceiro, o teste. O Wilcoxon compara cada transformação com o alvo bruto, dataset a dataset, nos 308 datasets. Como cada modelo faz seis comparações por métrica (quatro na MAE), aplicamos a correção de Holm, que fica mais exigente quanto mais testes fazemos. O asterisco indica que a diferença sobreviveu a essa correção. Ele não diz se ela é grande: diferenças muito pequenas contam como empate na prática, mesmo com asterisco.

---

## Página 18 [nova] — Resultado por transformação

RESULTADO · CADA TRANSFORMAÇÃO VS. ALVO BRUTO
**Só no MLP o escalonamento muda a escolha do algoritmo**

*Layout: duas tabelas lado a lado ocupando o slide inteiro, com o título numa linha e a legenda numa linha de rodapé. Fonte igual nas duas tabelas; células coloridas conforme o guia de cores abaixo.*

**Tabela da esquerda**


| Meta-modelo       | Escalonador                | MAE            | Spearman       | Regret         |
| ------------------- | ---------------------------- | ---------------- | ---------------- | ---------------- |
| **Ridge**         | Standard / MinMax / Robust | 0 (idênticos) | 0 (idênticos) | 0 (idênticos) |
|                   | Quantile                   | **+0,0042\***  | −0,004        | −0,0017       |
|                   | Row-MinMax                 | —             | +0,019         | −0,0024       |
|                   | Row-Z                      | —             | +0,018         | −0,0020       |
| **KNN**           | Standard / MinMax / Robust | 0 (idênticos) | 0 (idênticos) | 0 (idênticos) |
|                   | Quantile                   | +0,0011        | −0,016        | +0,0005        |
|                   | Row-MinMax                 | —             | +0,004         | −0,0001       |
|                   | Row-Z                      | —             | +0,001         | −0,0001       |
| **Random Forest** | Standard                   | **+0,0012\***  | +0,005         | +0,0004        |
|                   | MinMax                     | +0,0007        | +0,001         | +0,0001        |
|                   | Robust                     | −0,0004       | +0,001         | +0,0004        |
|                   | Quantile                   | ≈ 0           | **−0,021\***  | +0,0006        |
|                   | Row-MinMax                 | —             | +0,009         | −0,0005       |
|                   | Row-Z                      | —             | +0,014         | −0,0022       |

**Tabela da direita**


| Meta-modelo | Escalonador | MAE            | Spearman     | Regret        |
| ------------- | ------------- | ---------------- | -------------- | --------------- |
| **SVR**     | Standard    | +0,0010        | +0,013       | +0,0012       |
|             | MinMax      | **−0,0014\*** | −0,004      | −0,0008      |
|             | Robust      | −0,0003       | +0,005       | +0,0018       |
|             | Quantile    | +0,0014        | −0,008      | +0,0001       |
|             | Row-MinMax  | —             | +0,016       | +0,0004       |
|             | Row-Z       | —             | +0,003       | +0,0001       |
| **MLP**     | Standard    | **+0,0127\***  | **+0,107\*** | **+0,0078\*** |
|             | MinMax      | −0,0010       | +0,012       | +0,0006       |
|             | Robust      | **+0,0114\***  | **+0,088\*** | **+0,0077\*** |
|             | Quantile    | +0,0015        | **+0,063\*** | +0,0010       |
|             | Row-MinMax  | —             | **+0,134\*** | **+0,0052\*** |
|             | Row-Z       | —             | **+0,126\*** | **+0,0056\*** |

*Ganho sobre o alvo bruto (positivo = melhor). `*` = Wilcoxon + Holm, p < 0,05. — = sem MAE (não invertível). Azul = melhor, vermelho = pior; a intensidade é relativa a cada coluna, e no Regret satura em ±0,005 (empate prático).*

> **Notas:** (~1 min 30 s) Este é o resultado principal. Cada linha compara uma transformação com o alvo bruto, e positivo é melhor. A coluna que decide é a do regret, que mede a escolha final.
> Na tabela da esquerda, Ridge e KNN: as três transformações lineares dão resultados idênticos ao bruto, por construção, porque reescalar o alvo só reescala a previsão. Só o Quantile e as transformações por dataset mexem em algo, e nada disso chega ao regret. Na Random Forest, os dois asteriscos estão na MAE e no Spearman, e são milésimos. Um deles é uma piora: o Quantile atrapalha o ranking da floresta.
> Na tabela da direita, o SVR tem um único asterisco, uma piora pequena na MAE com o MinMax; no regret, nada. E o MLP é a única linha com asteriscos no regret: Standard, Robust e as duas por dataset melhoram a escolha, e o ganho de Standard e Robust, 0,008 de F1, passa do nosso limite de empate prático de 0,005. Reparem no MinMax do MLP: nenhum asterisco. Como o F1 já vai de 0 a 1, ele praticamente não muda o alvo; as transformações que ajudam são as que de fato mudam a escala ou a posição das notas.

**Guia de cores para montar no Canva** (fundo da célula / cor do texto; não faz parte do slide)

*Tabela da esquerda*


| Meta-modelo   | Escalonador                | MAE                   | Spearman              | Regret                |
| --------------- | ---------------------------- | ----------------------- | ----------------------- | ----------------------- |
| Ridge         | Standard / MinMax / Robust | `#dcdcdc` / `#666666` | `#dcdcdc` / `#666666` | `#dcdcdc` / `#666666` |
|               | Quantile                   | `#86b8ee` / `#191919` | `#efe6e6` / `#191919` | `#ed7c7c` / `#191919` |
|               | Row-MinMax                 | sem cor / `#666666`   | `#c4d8ee` / `#191919` | `#ec4f50` / `#ffffff` |
|               | Row-Z                      | sem cor / `#666666`   | `#c6daee` / `#191919` | `#ed696a` / `#ffffff` |
| KNN           | Standard / MinMax / Robust | `#dcdcdc` / `#666666` | `#dcdcdc` / `#666666` | `#dcdcdc` / `#666666` |
|               | Quantile                   | `#d2e0ef` / `#191919` | `#eec6c6` / `#191919` | `#ceddef` / `#191919` |
|               | Row-MinMax                 | sem cor / `#666666`   | `#e4e9ef` / `#191919` | `#efe8e8` / `#191919` |
|               | Row-Z                      | sem cor / `#666666`   | `#ebedef` / `#191919` | `#efe6e6` / `#191919` |
| Random Forest | Standard                   | `#d0dfef` / `#191919` | `#e4e9ef` / `#191919` | `#d7e3ef` / `#191919` |
|               | MinMax                     | `#dce5ef` / `#191919` | `#ebedef` / `#191919` | `#e6eaef` / `#191919` |
|               | Robust                     | `#efe3e3` / `#191919` | `#ebedef` / `#191919` | `#d7e3ef` / `#191919` |
|               | Quantile                   | `#efeeee` / `#191919` | `#eebbbc` / `#191919` | `#cbdcef` / `#191919` |
|               | Row-MinMax                 | sem cor / `#666666`   | `#dae4ef` / `#191919` | `#eed1d1` / `#191919` |
|               | Row-Z                      | sem cor / `#666666`   | `#ceddef` / `#191919` | `#ec5c5d` / `#ffffff` |

*Tabela da direita*


| Meta-modelo | Escalonador | MAE                   | Spearman              | Regret                |
| ------------- | ------------- | ----------------------- | ----------------------- | ----------------------- |
| SVR         | Standard    | `#d7e3ef` / `#191919` | `#d0dfef` / `#191919` | `#a3c7ee` / `#191919` |
|             | MinMax      | `#eec9c9` / `#191919` | `#efe6e6` / `#191919` | `#eebbbc` / `#191919` |
|             | Robust      | `#efe6e6` / `#191919` | `#e4e9ef` / `#191919` | `#7cb2ee` / `#191919` |
|             | Quantile    | `#cbdcef` / `#191919` | `#efdbdb` / `#191919` | `#e9ecef` / `#191919` |
|             | Row-MinMax  | sem cor / `#666666`   | `#c9dbef` / `#191919` | `#d5e1ef` / `#191919` |
|             | Row-Z       | sem cor / `#666666`   | `#e6eaef` / `#191919` | `#e6eaef` / `#191919` |
| MLP         | Standard    | `#1b64be` / `#ffffff` | `#307ad0` / `#ffffff` | `#1b64be` / `#ffffff` |
|             | MinMax      | `#efd6d6` / `#191919` | `#d2e0ef` / `#191919` | `#cbdcef` / `#191919` |
|             | Robust      | `#256fc7` / `#ffffff` | `#408bde` / `#ffffff` | `#1b64be` / `#ffffff` |
|             | Quantile    | `#c9dbef` / `#191919` | `#5ca2ed` / `#191919` | `#b0ceee` / `#191919` |
|             | Row-MinMax  | sem cor / `#666666`   | `#1b64be` / `#ffffff` | `#1b64be` / `#ffffff` |
|             | Row-Z       | sem cor / `#666666`   | `#226bc4` / `#ffffff` | `#1b64be` / `#ffffff` |

---

## Página 19 [nova] — Nível base × nível meta

DE VOLTA AO NÍVEL BASE · AMORIM ET AL. (2023)
**A sensibilidade de cada família se repete no nível meta, mas existe uma escolha segura**


| Achado no nível base (X)                | No nível meta (Y)                                                                                                                                                                                                                                                                                                    |
| ------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Árvores quase não mudam                | ✓ E os modelos linear e de vizinhos ficam idênticos ao alvo bruto.                                                                                                                                                                                                                                                  |
| SVM é muito sensível                   | ✗ Não ocorre quando a sensibilidade da tolerância de erro do SVR é modificada. Por padrão vem com o valor 0,1 e faz sentido quando o alvo tem desvio perto de 1. Quando calibrada para a escala do F1 (desvio de ~0,2), a tolerância de erro assume o valor de 0,01 e o escalonamento deixa de importar. |
| Redes neurais são muito sensíveis      | ✓ É o único caso em que o escalonamento muda a escolha do algoritmo.                                                                                                                                                                                                                                               |
| Escalonar errado pode piorar o resultado | O Quantile piora o ranking e o MinMax aumenta o erro em alguns modelos, mas nenhuma transformação piora a escolha de forma significativa.                                                                                                                                                                           |
| A melhor técnica muda de caso a caso    | ✗ Não. O StandardScaler nunca piorou a escolha e serve para todos os seletores. Ele só traz melhora significativa onde o seletor é sensível à escala, e procurar a melhor técnica para cada seletor não rendeu ganho além dele                                                                              |

> **Notas:** (~1 min 15 s) Voltando ao trabalho que inspirou este, lá no slide 8. No nível base, Amorim e colegas viram que árvores quase não mudam, que SVM e redes neurais mudam muito e que escolher o escalonador errado pode sair caro.
> No nível meta, as árvores continuam indiferentes, e os modelos linear e de vizinhos ficam até idênticos.
> O SVR é o caso curioso. Ele ignora erros menores que uma tolerância, o epsilon, que de fábrica vale 0,1 e foi pensada para alvos com desvio perto de 1. No F1, com desvio de 0,2, essa tolerância engole as diferenças entre algoritmos. Escalonar o alvo é, no SVR, matematicamente o mesmo que reduzir essa tolerância. Quando a validação interna calibra a tolerância, e ela escolhe 0,01 com o alvo bruto, o escalonamento deixa de fazer diferença.
> A rede neural continua sensível: é o único modelo em que a transformação muda a escolha.
> As duas últimas linhas são a diferença maior. Escolher mal ainda pode custar algo: o Quantile atrapalha o ranking da floresta, e o MinMax aumenta um pouco o erro do SVR, mas nenhuma transformação piorou a escolha do algoritmo. E, ao contrário do nível base, aqui existe uma escolha segura: na escolha do algoritmo, o StandardScaler nunca foi superado.

---

## Página 20 — Conclusões

CONCLUSÕES
**Escalonar o meta-alvo importa?**

**1. Existe diferença relevante? Sim, mas só no MLP.**

- **MLP:** escolhe melhor com o alvo padronizado. A rede para de treinar quando o erro quase não melhora.
- **SVR:** só é sensível se a tolerância de erro (`epsilon`) estiver mal calibrada para a escala do F1. Com ela calibrada, a diferença some.
- **Ridge, KNN e Random Forest:** escalonar linearmente o alvo não muda a escolha.

**2. Há uma recomendação geral? Sim: padronizar com o StandardScaler.**

- **Por quê:** nenhuma transformação o superou na escolha do algoritmo, em nenhum modelo. Ele ajuda o MLP e não prejudica os outros.
- **Quantile também não:** só ajudou o ranking do MLP, porque amplia a escala das notas, mas o StandardScaler ajuda mais.
-  | Notas do KNN | B      | C (mediana) | A     |
  | -------------- | -------- | ------------- | ------- |
  | F1 bruto     | 0,40   | 0,60        | 0,95  |
  | Quantile     | −1,58 | ≈ 0        | +1,32 |
- **Ajustar não substitui padronizar:** mesmo com os ajustes que testamos, o MLP ainda precisa do alvo padronizado.

> **Notas:** (~1 min 45 s) Vamos voltar às duas perguntas do início.
> Existe diferença relevante? Sim, mas só no MLP. A rede encerra o treino quando o erro quase não melhora, e esse limite é um valor fixo. Com o F1 bruto, os erros já são minúsculos, e ela para antes de aprender as diferenças entre os algoritmos. Padronizar amplia a escala, o treino continua, e o regret cai de 0,032 para 0,024. No SVR, o que parecia efeito do escalonamento era a tolerância de erro mal calibrada para o F1. Em Ridge, KNN e Random Forest, escalonar linearmente não muda a escolha.
> Há uma recomendação geral? Sim: o StandardScaler. Nenhuma transformação o superou na escolha do algoritmo, em nenhum modelo. O MinMax não serve como substituto, porque o F1 já vai de 0 a 1 e ele quase não muda as notas. O Quantile amplia a escala e por isso ajuda o ranking do MLP, mas também distorce a distância entre as notas. E só ajustar os hiperparâmetros não basta: com os ajustes que testamos, o MLP ainda precisa do alvo padronizado.
> Por transparência, o ganho prático do seletor é pequeno: o melhor, a Random Forest, fica 0,008 de F1 acima do XGBoost fixo, um terço da margem disponível.
> (Se perguntarem por que o Quantile não ajuda as árvores: elas não precisam de um alvo com formato de curva normal. E a previsão delas é uma média de notas: feita na escala distorcida, quando volta para o F1, não é mais a média verdadeira. Isso pode inverter dois algoritmos próximos, e é a explicação mais provável para a piora no ranking da Random Forest.)

---

## Página 21 [antiga 25] — Mensagem final

**Padronizar o meta-alvo tem baixo custo computacional e dispensa escolher um escalonador para cada meta-modelo: não degradou a escolha do algoritmo e melhora os modelos sensíveis à escala.**
Mas isso não substitui o ajuste dos hiperparâmetros: os dois se complementam

> **Notas:** (~20 s) A frase para levar para casa. Leia devagar e faça uma pausa. Se alguém só lembrar de uma coisa: StandardScaler no alvo é uma salvaguarda barata, que protege os modelos sensíveis à escala e não custa nada aos outros. E ajustar os hiperparâmetros não substitui essa padronização.

---

## Página 22 [antiga 26] — Encerramento

**Obrigado!**

Informações de Contato
llsr@ic.ufal.br
linkedin.com/in/laelsantarosa

> **Notas:** Encerramento e perguntas (10 min). Deixe este slide na tela.
> Perguntas prováveis:
>
> - Por que não usar log ou logit no F1? Não testado; fica como trabalho futuro.
> - Por que o MLP vai tão mal? Cerca de 250 datasets de treino por fold são poucos para uma rede; o RF é mais adequado nesse regime.
> - O ganho de 0,008 vale a pena? É ~33% da margem disponível (0,023); a margem é pequena porque o XGBoost já é um SBS forte.
> - Por que o Ridge não muda? Transformação afim do alvo só reescala os coeficientes; depois da inversão, a previsão é idêntica.
> - Por que o MLP+Standard ajustado (−0,05) ficou pior que o padrão (+0,07)? Primeiro, a escala: 0,12 de lacuna fechada são só ~0,003 de F1 (0,12 × 0,023), abaixo do ROPE de 0,005. Segundo, a CV interna otimiza Spearman, que de fato melhorou (0,450 → 0,461), não regret; com ~164 datasets nos folds internos, a escolha de hiperparâmetros da rede é ruidosa. Terceiro, o max_iter foi 2000 no padrão e 1000 no ajustado; vamos igualar na versão final.
> - Por que otimizar Spearman na CV interna se a métrica principal é regret? O Spearman usa o ranking inteiro e dá um sinal mais estável que o regret, que depende só do primeiro colocado, em folds internos pequenos.
> - E se o meta-alvo não fosse limitado em [0, 1] (RMSE, tempo de execução)? Bom trabalho futuro: com escalas que variam em ordens de grandeza, o escalonamento tende a pesar mais, inclusive no RF multi-saída, se os desvios entre algoritmos forem muito diferentes.
> - A CV 3×5 repetida inflou o N para 924? Não. Fazemos a média das 3 repetições por dataset antes dos testes, então N = 308 pares.
