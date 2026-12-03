# Resultados – CGMacros: o que fizemos e por quê

## 1. Objetivo

O notebook `07_resultados.ipynb` é o resumo do projeto. Ele não treina nada nem roda o AG de novo: só lê as tabelas geradas pelos notebooks `03_rna`, `04_backprop`, `05_ag` e `06_avaliacao` e as redes salvas em `results/modelos/`, e junta tudo num lugar, com gráficos, interpretação e conclusões. É o notebook para quem quer ver os resultados de uma vez.

Ele está dividido em seis partes:

1. resumo em números;
2. RNA: quão bem a rede prevê a glicose;
3. AG: o que o plano muda;
4. avaliação: o efeito previsto por grupo;
5. um participante de perto (com um seletor para ver qualquer um dos 40);
6. conclusões.

## 2. Organização do código

| Origem | O que o notebook lê |
|---|---|
| `03_rna` | `rna2_previsoes.csv`, `rna3_previsoes.csv` (um dia à frente) e `rna2_encadeado.csv`, `rna3_encadeado.csv` (D7 → D8 → D9) |
| `04_backprop` | `rna3_numpy_previsoes.csv` |
| `05_ag` | `ag_planos.csv`, `ag_genes_no_limite.csv` |
| `06_avaliacao` | `avaliacao_por_pid.csv`, `avaliacao_sensibilidade.csv` |
| `02_preprocessamento` | `blocos_d1_d9` (D1 a D9 de cada participante) |

Os gráficos são feitos por funções de `src/graficos.py` (`erro_rna`, `genes_no_limite`, `cenarios_e_efeito`, `trajetoria`), para manter o notebook curto e o estilo igual em todas as figuras. A função `num` formata os números no padrão brasileiro (vírgula decimal e sinal de menos).

## 3. Resumo em números

| | Valor |
|---|---|
| Erro da RNA, um dia à frente (MAE) | 7,40 mg/dL |
| Erro da persistência, "hoje = ontem" | 8,04 mg/dL |
| Erro da regressão linear | 7,34 mg/dL |
| Erro da mesma rede em numpy, com backpropagation próprio | 7,41 mg/dL |
| Erro da RNA encadeada até o D9 | 10,13 mg/dL |
| Efeito previsto do plano no D9 (média) | −11,1 mg/dL (−7,9%) |
| Participantes com redução prevista | 40 de 40 |
| Efeito sem a penalidade de distância ao hábito | −12,0 mg/dL |
| Efeito com fibra e horário travados no hábito | −10,2 mg/dL |
| Efeito do mesmo plano segundo a regressão linear | −16,2 mg/dL |
| Genes que terminam num limite | 61% |

**Em uma frase:** a rede prevê a glicose do dia seguinte melhor que "hoje = ontem", mas empata com a regressão linear. O plano do AG reduz a glicose média prevista do D9 em todos os participantes, e esse efeito é **previsto pela rede, não medido**.

## 4. RNA: quão bem a rede prevê a glicose

A rede prevê a glicose média de um dia a partir da glicose média dos 3 dias anteriores, do comportamento do dia (carboidrato, proteína, gordura, fibra, atividade e horário da última refeição) e de 5 dados clínicos do participante. É um conjunto de 5 MLPs (ReLU, otimizador lbfgs, `alpha=10`), e a previsão é a média das 5.

Cada participante é previsto por modelos treinados **sem** os dados dele, e a comparação é com dois modelos simples: a **persistência** ("a glicose de hoje é igual à de ontem") e a **regressão linear** com as mesmas entradas. O erro é o MAE (erro médio absoluto) em mg/dL; em negrito, o menor de cada linha.

| Versão | Grupo | Persistência | Regressão linear | RNA |
|---|---|---|---|---|
| 2 dias | todos | 8,43 | **7,38** | 7,58 |
| | saudável | 6,46 | 4,47 | **4,35** |
| | pré-diabetes | 7,21 | **6,88** | 6,94 |
| | DM2 | 11,40 | **10,55** | 11,17 |
| 3 dias | todos | 8,04 | **7,34** | 7,40 |
| | saudável | 5,82 | 4,21 | **4,14** |
| | pré-diabetes | 6,53 | 6,17 | **6,13** |
| | DM2 | 11,49 | **11,34** | 11,61 |

![Erro da RNA, um passo e encadeado](../results/figures/resultados_rna.png)

*À esquerda, o erro um dia à frente; à direita, o erro no D9 encadeando D7 → D8 → D9 com o comportamento real.*

- A RNA erra menos que a persistência em **28 de 40** participantes e menos que a regressão linear em **22 de 40**.
- No **DM2**, a RNA erra 11,61 e a persistência 11,49 mg/dL. É o grupo em que a glicose mais varia de um dia para o outro, e o único em que a rede não bate a persistência.
- A mesma rede escrita do zero em numpy (`04_backprop`) erra 7,41 mg/dL, praticamente o mesmo que o `MLPRegressor`.
- **3 dias anteriores** foi a versão escolhida (decisão 012): erra menos em um passo e, principalmente, no encadeamento (10,13 × 10,76 mg/dL no D9).
- Ao encadear D7 → D8 → D9, o erro de todos os modelos sobe para 9 a 10,5 mg/dL. É esse erro que o AG enfrenta ao prever o D9.

## 5. AG: o que o plano muda

Para cada participante, o AG escolhe o comportamento de D7, D8 e D9 (6 variáveis × 3 dias = 18 genes) que leva à menor glicose média prevista no D9, dentro de limites em torno do hábito (média de D1 a D6), com uma penalidade pela distância ao hábito.

Mudança média do plano em relação ao hábito (D7 a D9):

| | Carboidrato | Proteína | Gordura | Fibra | Atividade | Última refeição |
|---|---|---|---|---|---|---|
| DM2 | −21% | +50% | −16% | −9% | +15% | +0,6 h |
| pré-diabetes | −27% | +49% | −23% | −13% | +15% | +0,7 h |
| saudável | −20% | +44% | −13% | −8% | +12% | +0,5 h |
| **todos** | **−23%** | **+48%** | **−17%** | **−10%** | **+14%** | **+0,6 h** |

Os limites são ±30% do hábito no carboidrato, ±50% na proteína, ±40% na gordura, ±60% na fibra, ±15% na atividade e ±1,2 h no horário. As mudanças são parecidas entre os grupos.

![Onde cada variável termina em relação aos limites](../results/figures/resultados_limites.png)

Sem a penalidade, o AG levava 97% dos genes até um dos limites, porque a rede responde de forma quase linear a cada variável. Com a penalidade (10 mg/dL), são 61%: o AG só vai ao limite quando o ganho previsto compensa o custo.

- **Proteína ↑, atividade ↑, carboidrato ↓, gordura ↓:** direções com sentido clínico, que batem com a EDA (dentro da mesma pessoa, mais carboidrato sobe a glicose e mais atividade a reduz).
- **Fibra:** quase não muda (−10% em média, só no D9). Sem a penalidade, ia ao mínimo, uma direção contraintuitiva. A relação da fibra com a glicose é fraca nesses dados, e mudar não compensa.
- **Última refeição mais tarde:** ainda acontece em 45% dos genes. Uma refeição tarde joga parte da subida da glicose para depois da meia-noite, e o dia seguinte ao D9 não entra na conta.
- O AG converge cedo (99% da melhora até a geração 67, na mediana), e as 5 sementes chegam ao mesmo plano.

## 6. Avaliação: o efeito previsto por grupo

**Efeito = D9 previsto com o plano − D9 previsto com o hábito**, com a mesma rede (decisão 006). Negativo é redução.

| | saudável | pré-diabetes | DM2 | todos |
|---|---|---|---|---|
| participantes | 13 | 13 | 14 | 40 |
| D9 real | 121,1 | 137,7 | 164,5 | 141,7 |
| D9 habitual (previsto) | 122,3 | 135,8 | 169,3 | 143,2 |
| D9 recomendado (previsto) | 112,7 | 123,1 | 158,3 | 132,1 |
| **Efeito RNA** | **−9,6** | **−12,7** | **−11,0** | **−11,1** |
| Efeito (%) | −7,7 | −9,4 | −6,7 | −7,9 |
| Com redução | 13 de 13 | 13 de 13 | 14 de 14 | 40 de 40 |
| Fibra e horário no hábito | −8,8 | −11,7 | −10,1 | −10,2 |
| Redes de outras sementes | −9,5 | −12,7 | −10,9 | −11,0 |
| Regressão linear | −14,4 | −18,7 | −15,6 | −16,2 |

![Cenários por grupo e efeito por participante](../results/figures/resultados_efeito.png)

- **À esquerda:** nos três grupos, o D9 habitual previsto fica perto do D9 real, e o recomendado fica abaixo dos dois. O pré-diabetes tem a maior redução (12,7 mg/dL, 9,4%). O DM2 tem a menor em porcentagem (6,7%), porque parte de uma glicose mais alta.
- **À direita:** todos os pontos estão à esquerda do zero, ou seja, há redução prevista em todos os participantes. A regressão linear (quadrados) prevê um efeito ainda maior para os mesmos planos, e travar fibra e horário (círculos vazios) reduz o efeito em cerca de 0,9 mg/dL. Nos saudáveis, o efeito varia mais entre pessoas (de −2,0 a −13,3 mg/dL).

## 7. Um participante de perto: o 001

A função `mostrar_participante(pid)` desenha a trajetória de D1 a D9: D1 a D6 observados, e de D7 a D9 as previsões da rede (treinada sem esse participante) com o hábito e com o plano do AG, encadeando um dia no outro. O D9 real fica como referência. Abaixo do gráfico, uma tabela mostra o hábito, o plano dia a dia, os limites e onde cada variável parou. A célula seguinte tem um seletor (`ipywidgets`) para ver qualquer um dos 40.

Para o 001 (saudável): D9 real 113,0 · habitual previsto 114,2 · recomendado previsto 106,9 mg/dL.

| Variável | Hábito (D1–D6) | D7 | D8 | D9 | Limite inf. | Limite sup. | Onde parou |
|---|---|---|---|---|---|---|---|
| Carboidrato (g) | 179,8 | 179,3 | 179,6 | 129,9 | 125,9 | 233,8 | meio |
| Proteína (g) | 90,5 | 134,9 | 135,6 | 125,8 | 45,2 | 135,7 | máximo |
| Gordura (g) | 63,0 | 62,9 | 62,9 | 63,0 | 37,8 | 88,2 | meio |
| Fibra (g) | 7,5 | 7,5 | 7,5 | 7,5 | 4,0 | 12,0 | meio |
| Atividade (kcal) | 3030,6 | 3165,9 | 3205,8 | 3484,9 | 2576,0 | 3485,2 | meio |
| Última refeição (h) | 21,4 | 21,4 | 21,4 | 22,6 | 20,2 | 22,6 | meio |

Aqui o plano é a **média das 5 execuções** do AG, por isso os valores diferem um pouco dos do `05_ag`, que mostrava só a primeira semente. A coluna "onde parou" diz "mínimo" ou "máximo" só quando a variável está no limite em pelo menos 2 dos 3 dias.

A glicose observada do 001 fica entre 97 e 113 mg/dL. Mantendo o hábito, a rede prevê 114,2 no D9, perto do real. Com o plano, a previsão cai para 106,9. O plano aumenta a proteína de 91 para cerca de 135 g já no D7, sobe a atividade aos poucos e deixa a maior mudança para o D9: o carboidrato cai de 180 para 130 g, e a última refeição passa para 22,6 h. Gordura e fibra ficam no hábito.

## 8. Conclusões

**A RNA funciona como simulador.** Com 3 dias de histórico, a rede erra a glicose média do dia em 7,40 mg/dL, 8% a menos que a persistência (8,04). Ela empata, porém, com a regressão linear (7,34): com cerca de 240 exemplos, o que a rede consegue aprender é quase linear. A previsão é melhor nos saudáveis (4,1 mg/dL) e pior no DM2 (11,6), grupo em que a glicose varia mais e a rede não supera a persistência. Encadeando três dias, como o AG precisa, o erro sobe para cerca de 10 mg/dL. A mesma rede em numpy, com backpropagation conferido pela derivada numérica, chega ao mesmo erro (7,41).

**O AG encontra planos consistentes.** Converge, na mediana, na geração 67 de 200 e chega ao mesmo plano com as 5 sementes. Com a penalidade, só mexe onde a rede prevê ganho maior que o custo: aumenta proteína e atividade, reduz carboidrato e gordura e mantém a fibra perto do hábito. Sem a penalidade, o ótimo seria um canto da região permitida, que uma regra simples encontra quase tão bem quanto o AG.

**O plano reduz a glicose prevista em todos os grupos.** A glicose média prevista no D9 cai 11,1 mg/dL (7,9%) em relação ao hábito, nos 40 participantes: 9,6 no saudável, 12,7 no pré-diabetes e 11,0 no DM2. O resultado se mantém com redes de outras sementes (−11,0) e com a regressão linear (−16,2). Travando fibra e horário, a redução fica em 10,2 mg/dL; o grosso do efeito vem de carboidrato, gordura, proteína e atividade.

## 9. Limites e próximos passos

- O efeito é uma **previsão** a partir de dados observacionais, não testada nos participantes.
- O erro da rede no D9 (≈10 mg/dL) é da mesma ordem do efeito; por isso o efeito é medido entre duas previsões da mesma rede.
- O tamanho da redução depende dos limites e do peso da penalidade: com metade do X, seria −5,1 mg/dL; sem a penalidade, −12,0.
- O plano concentra a mudança no D9 (distância ao hábito de 0,43, contra cerca de 0,25 em D7 e D8) e não é uma rotina estável.
- O atraso da última refeição aparece justamente no D9 e provavelmente é um artefato do horizonte.

Próximos passos propostos no notebook:

1. exigir coerência entre os três dias do plano (o que deve reduzir também o jantar tarde no D9);
2. travar o horário da última refeição na fitness;
3. testar a rede prevendo a diferença em relação ao dia anterior, em vez da glicose em si;
4. usar o AG para ajustar os hiperparâmetros da RNA.
