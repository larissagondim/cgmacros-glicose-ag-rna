# RNA, AG e avaliação – CGMacros: o que fizemos e por quê

## 1. Objetivo

Esta etapa constrói as duas partes do recomendador:

- **RNA (simulador):** prevê a glicose média de um dia a partir da glicose média dos dias anteriores, do comportamento do dia e dos dados do participante;
- **AG (recomendador):** procura o comportamento de D7 a D9 que leva à menor glicose média prevista no D9, sem se afastar demais do hábito da pessoa.

Depois, avaliamos o efeito previsto do plano por grupo clínico. As regras seguem as decisões 001 a 012 (`docs/decisoes/`).

## 2. Organização do código

| Arquivo | Conteúdo |
|---|---|
| `src/dados.py` | constantes (`EXCLUIR_FIBRA`, `SEMENTES`, `N_ANTERIORES`, `ENTRADA_GLICOSE`), `colunas_entrada`, `filtrar_excluidos` |
| `src/rna.py` | modelos, `Conjunto` de redes, busca aninhada, validação por participante, métricas |
| `src/ag.py` | hábito, limites, `Simulador` do D7 ao D9, `evoluir` (o AG) |
| `src/graficos.py` | figuras do notebook de resultados |
| `notebooks/03_rna.ipynb` | treino, baselines, escolha de 2 ou 3 dias, verificações |
| `notebooks/04_backprop.ipynb` | a mesma rede em numpy, com backpropagation escrito à mão |
| `notebooks/05_ag.ipynb` | AG por participante e por semente, convergência, genes nos limites |
| `notebooks/06_avaliacao.ipynb` | cenários real × habitual × recomendado, checagens do otimismo |
| `notebooks/07_resultados.ipynb` | resumo de tudo, interpretação e conclusões |

Os resultados ficam em `results/tabelas/` e `results/figures/`. As redes de cada participante ficam em `results/modelos/`, que está fora do git porque o notebook 03 as gera de novo.

Versões usadas: scikit-learn 1.9.1, numpy 2.5.5, pandas 3.1.1.

## 3. Dados

Os 16 e 19 saem logo depois da leitura (decisão 001). Ficam 40 participantes (13 saudáveis, 13 pré-diabetes, 14 DM2), com 280 exemplos na versão de 2 dias anteriores e 240 na de 3. A rede recebe só a média da glicose dos dias anteriores (decisão 011), o comportamento do dia e os 5 dados do participante: 13 ou 14 entradas.

## 4. RNA

### 4.1 Validação

Cada participante é previsto por modelos treinados com os outros 39 (`LeaveOneGroupOut`). A normalização das entradas fica dentro do `Pipeline`, ajustada só no treino. O alvo também é padronizado dentro do modelo (`TransformedTargetRegressor`). A rede continua prevendo a glicose média em mg/dL; só a escala interna muda, e isso ajuda o otimizador a convergir.

### 4.2 A configuração inicial não bastou

Com uma configuração inicial comum para MLPs pequenas (16 neurônios, Adam, `alpha=0.01`, `early_stopping`), a rede errou 8,51 mg/dL (2 dias) e **não bateu a persistência** (8,43). A regressão linear ficou em 7,38.

### 4.3 Busca aninhada

Para ajustar os hiperparâmetros sem usar o participante de teste (pendência da decisão 004):

1. fixamos antes uma grade pequena: 8 ou 16 neurônios, `alpha` de 1, 3, 10 ou 30, otimizador `lbfgs`;
2. em cada rodada, só com os 39 de treino, um `GroupKFold` interno (5 grupos, por participante) escolhe a configuração;
3. o conjunto de 5 sementes é treinado com ela e prevê o participante de fora.

A busca escolheu `alpha=10` em todas as rodadas, uma regularização forte.

### 4.4 Resultados (MAE em mg/dL)

| | 2 dias | 3 dias |
|---|---|---|
| Persistência | 8,43 | 8,04 |
| Regressão linear | 7,38 | 7,34 |
| RNA, configuração inicial | 8,51 | 8,43 |
| **RNA com busca aninhada** | **7,58** | **7,40** |

- A RNA bate a persistência, mas **empata com a regressão linear**. Com cerca de 240 exemplos, o que a rede aprende é quase linear.
- O desvio entre sementes é pequeno (0,02 a 0,03), e o conjunto é estável.
- Por grupo (3 dias): 4,1 no saudável, 6,1 no pré-diabetes e 11,6 no DM2. No DM2, a rede não bate a persistência (11,5).
- A RNA erra menos que a persistência em 28 dos 40 participantes.

### 4.5 2 ou 3 dias anteriores (decisão 012)

Nas mesmas linhas D4 a D9, 3 dias erra 7,40 ± 0,03 e 2 dias erra 7,45 ± 0,02. Encadeando D7 → D8 → D9 com o comportamento real, o erro no D9 é de 10,13 com 3 dias e 10,76 com 2 dias. Ficamos com **3 dias**.

O erro encadeado (≈10 mg/dL) é maior que o de um passo. Pelo MAE, o "D9 = D6" (9,13) erra menos que a rede encadeada; pelo RMSE, a rede é melhor (15,7 × 16,9).

### 4.6 Verificações

- **Quatro medidas de glicose × só a média:** com as quatro, o erro é um pouco maior (7,63 × 7,40). A decisão 011 não custa nada.
- **Treinar com 42 × 40 participantes:** o erro nos 40 em comum muda menos de 0,1 mg/dL. A exclusão do 16 e do 19 protege o AG, não a qualidade da rede.

## 5. AG

### 5.1 Configuração

- 18 genes reais, ordem (dia, variável);
- hábito = média de D1 a D6;
- limites = ±X% do hábito ∩ percentis 1 e 99 do treino ∩ limite físico. X: carboidrato 30%, proteína 50%, gordura 40%, fibra 60%, atividade 15%, horário ±1,2 h;
- população 100, 200 gerações, torneio de 3, elitismo de 2, cruzamento aritmético (0,8), mutação gaussiana (0,1 por gene, desvio de 10% da amplitude);
- fitness = D9 previsto + 10 × distância ao hábito (minimizar). A distância é a média, nos 18 genes, de |gene − hábito| dividido pela largura do limite: levar todos os genes a um limite custa cerca de 5 mg/dL;
- o hábito entra na população inicial, e com o elitismo o plano final nunca é previsto pior que o habitual;
- 5 execuções por participante (uma por semente): 200 execuções em cerca de 27 s.

Nenhuma interseção de limites ficou vazia.

### 5.2 Comportamento

- Converge cedo: 99% da melhora até a geração 67 (mediana) e até a 149 no pior caso.
- As 5 sementes chegam ao mesmo plano (o D9 recomendado varia no máximo 0,06 mg/dL).
- **61% dos genes terminam num limite** (97% sem a penalidade):

| Variável | Para onde vai |
|---|---|
| carboidrato | limite inferior (74%) |
| proteína | limite superior (94%) |
| gordura | meio (59%), mudando sobretudo no D9; limite inferior (41%) |
| fibra | meio (85%); quase não muda, só no D9 (−10% em média) |
| atividade | limite superior (92%) |
| horário da última refeição | meio (52%); limite superior, mais tarde (45%) |

Carboidrato ↓, gordura ↓, proteína ↑ e atividade ↑ fazem sentido clínico e batem com a EDA. Sem a penalidade, a fibra ia ao mínimo em 97% dos genes; com ela, quase não muda (−10% em média, só no D9), porque a relação da fibra com a glicose é fraca e a mudança não compensa o custo. O **jantar mais tarde** continua (+0,6 h em média) e é provavelmente um artefato: uma refeição tarde joga parte da subida da glicose para depois da meia-noite, e no D9 esse dia seguinte não é medido.

**A mudança se concentra no D9:** distância ao hábito de 0,43, contra 0,25 em D7 e 0,26 em D8. O horário quase não muda em D7 (0,13) e vai quase ao limite no D9 (0,47); o carboidrato também muda mais no D9 (0,49 × 0,33), e gordura e fibra praticamente só mudam no D9. Proteína e atividade mudam igual nos três dias. A penalidade cobra cada mudança do mesmo jeito, e o AG prefere gastá-la no dia que a fitness mede. O plano não é uma rotina estável, e o jantar tarde concentrado no D9 reforça a hipótese de artefato do horizonte.

### 5.3 Revisão dos limites, dos parâmetros e da penalidade

Teste em `06_avaliacao` (seção 7), com uma semente por participante:

| Cenário | Efeito (mg/dL) | Distância ao hábito | Genes no limite |
|---|---|---|---|
| X × 0,5 | −5,1 | 0,23 | 43% |
| **X × 1, peso 10 (usado)** | **−11,1** | **0,31** | **61%** |
| X × 1,5 | −16,0 | 0,35 | 68% |
| peso 0 (sem penalidade) | −12,0 | 0,50 | 97% |
| peso 5 | −11,8 | 0,41 | 79% |
| peso 20 | −9,6 | 0,21 | 40% |
| canto pelo sinal da derivada, sem AG (peso 0) | −11,9 | 0,50 | 100% |

- **X:** o efeito cresce quase na proporção do X. Mantivemos os X da decisão 007, que vêm da variação diária típica de cada pessoa (percentis 10 a 90). O efeito deve ser lido em relação a eles.
- **Penalidade:** o peso 10 perde 8% do efeito e deixa o plano bem mais perto do hábito. Penalizar a discordância entre as 5 redes também foi testado e não muda nada: as redes quase não discordam (≈0,3 mg/dL), porque `alpha=10` as deixa parecidas.
- **Parâmetros do AG:** população 30, sem cruzamento ou com mutação de 0,3 dão o mesmo efeito; com 100 gerações, o efeito fica a 0,05 mg/dL do de 200. Mantivemos 100 × 200, que custa 27 s no total.
- **Por que o AG:** sem penalidade, mandar cada gene para o limite indicado pela derivada no hábito chega a −11,9, quase o −12,0 do AG, porque a rede é quase linear. Com a penalidade, o ótimo deixa de ser um canto, e o AG passa a ser necessário.

## 6. Avaliação

Efeito = D9 previsto com o plano − D9 previsto com o hábito, com a mesma rede (decisão 006).

| | saudável | pré-diabetes | DM2 | todos |
|---|---|---|---|---|
| D9 real | 121,1 | 137,7 | 164,5 | 141,7 |
| D9 habitual previsto | 122,3 | 135,8 | 169,3 | 143,2 |
| D9 recomendado previsto | 112,7 | 123,1 | 158,3 | 132,1 |
| **Efeito (RNA)** | **−9,6** | **−12,7** | **−11,0** | **−11,1** |
| Efeito (%) | −7,7 | −9,4 | −6,7 | −7,9 |
| Efeito, fibra e horário travados no hábito | −8,8 | −11,7 | −10,1 | −10,2 |
| Efeito segundo a regressão linear | −14,4 | −18,7 | −15,6 | −16,2 |
| Efeito segundo redes de outras sementes | −9,5 | −12,7 | −10,9 | −11,0 |

- Há redução prevista nos 40 participantes, e as 5 redes do conjunto concordam em todos.
- **Calibração:** o D9 habitual previsto erra o real em 10,2 mg/dL, quase o mesmo que a previsão com o comportamento real (10,1). O hábito resume bem o que a pessoa fez.
- **Otimismo:** redes de outras sementes dão o mesmo efeito, mas essa é uma checagem fraca (mesmos dados e mesma configuração). A regressão linear prevê um efeito ainda maior. O efeito não é uma curva estranha da rede; vem de associações quase lineares que os dois modelos aprendem.
- **Tamanho:** maior que os "poucos mg/dL" esperados, porque o AG mexe em várias variáveis ao mesmo tempo, nos 3 dias. Na prática, o efeito é decidido pelo X de cada variável e pelo peso da penalidade (seção 5.3).
- Travando fibra e horário, o efeito cai só 0,9 mg/dL (−10,2). O grosso vem das quatro variáveis com direção plausível.
- Pico e % > 140 só existem para o D9 real (a rede prevê a média): 183, 212 e 260 mg/dL de pico e 17%, 37% e 68% do tempo acima de 140 por grupo.

**O efeito é previsto, não causal.** Ele vem de associações em dados observacionais, tem o mesmo tamanho do erro da rede no D9 (≈10 mg/dL) e não foi testado em ninguém.

## 7. Limites e pendências

1. A RNA empata com a regressão linear e não bate a persistência no DM2.
2. A grade da busca da RNA foi fixada sem uma busca sistemática. Os X dos limites, os parâmetros do AG e o peso da penalidade foram revisados com o teste da seção 5.3, mas o efeito continua dependendo deles.
3. O jantar mais tarde ainda aparece no plano com a penalidade. Travar o horário no hábito é o próximo passo.
4. Coerência entre D7, D8 e D9: os três dias do plano são independentes, e com a penalidade a mudança se concentra no D9 (seção 5.2). Exigir coerência é o próximo passo, e deve reduzir também o jantar tarde.
5. Bônus: AG para os hiperparâmetros da RNA (não feito).
