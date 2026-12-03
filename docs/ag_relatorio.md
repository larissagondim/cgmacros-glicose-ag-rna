# AG – CGMacros: o que fizemos e por quê

## 1. Objetivo

A rede neural do `03_rna` sabe prever a glicose média de um dia a partir do comportamento. O algoritmo genético (AG) usa essa rede ao contrário: em vez de perguntar "com esse comportamento, qual vai ser a glicose?", ele procura **o comportamento que leva à menor glicose prevista**.

Para cada participante, o AG escolhe o plano de D7, D8 e D9 que minimiza a glicose média prevista no D9 (decisões 003 e 008), sem se afastar demais do que a pessoa já costuma fazer (decisão 007). O notebook `05_ag.ipynb` roda o AG para os 40 participantes, mostra um caso passo a passo, verifica se ele converge e se dá o mesmo resultado com sementes diferentes, e olha para onde ele empurra cada variável.

## 2. Organização do código

As funções ficam em `src/ag.py`, e os parâmetros (X dos limites, população, gerações etc.) são constantes no topo do arquivo. O notebook só as chama.

| Função | O que faz |
|---|---|
| `habito(bloco)` | média de D1 a D6 de cada variável de comportamento |
| `faixa_observada(treino)` | percentis 1 e 99 de cada variável nos dados de treino |
| `limites(hab, faixa)` | limites inferior e superior dos 18 genes |
| `Simulador` | prevê D7, D8 e D9 de uma população inteira de planos, encadeando os dias |
| `distancia_habito` / `criar_fitness` | a penalidade e a fitness |
| `evoluir(fitness, inf, sup, semente)` | o AG |
| `genes_no_limite(plano, inf, sup)` | quais genes terminaram encostados num limite |

As redes de cada participante são lidas de `results/modelos/` com `rna.carregar_modelo(pid, 'rna3')`, e cada uma foi treinada **sem** o participante (decisão 004).

## 3. Como o AG foi montado

### 3.1 Indivíduo e genes

Cada indivíduo é um plano com **18 números reais**: as 6 variáveis de `COMPORTAMENTO` (carboidrato, proteína, gordura, fibra, atividade e horário da última refeição) nos 3 dias (D7, D8 e D9). A ordem é (dia, variável): primeiro as 6 de D7, depois as de D8, depois as de D9. O gene *k* é o dia `k // 6` e a variável `COMPORTAMENTO[k % 6]`.

Os genes são reais, e não binários, porque as variáveis são contínuas (gramas, kcal, horas).

### 3.2 Hábito

O hábito é a **média de D1 a D6** de cada variável (decisão 010). Ele é o ponto de partida ("não mudar nada") e a referência da penalidade e dos limites. O plano habitual repete esses 6 valores em D7, D8 e D9 (`plano_constante`).

### 3.3 Limites

Cada gene só pode variar dentro da interseção de três faixas (decisão 007):

1. **±X do hábito:** carboidrato ±30%, proteína ±50%, gordura ±40%, fibra ±60%, atividade ±15% e horário ±1,2 h. Os X vêm da variação diária típica das pessoas (percentis 10 a 90);
2. **faixa observada:** percentis 1 e 99 da variável no treino da rede, ou seja, nos outros 39 participantes. A rede não deve ser consultada em valores que ela nunca viu;
3. **limite físico:** nada negativo, e horário entre 0 e 24 h.

Se a interseção ficasse vazia, o gene seria travado no valor da faixa observada mais próximo do hábito. **Nenhuma interseção ficou vazia** nos 40 participantes.

### 3.4 Simulador

O AG precisa da glicose do D9, mas a rede prevê um dia de cada vez a partir dos 3 dias anteriores. O `Simulador` encadeia as previsões (decisão 011):

- **D7:** glicose observada de D4, D5 e D6 + comportamento do D7 do plano;
- **D8:** D5 e D6 observados + **D7 previsto** + comportamento do D8;
- **D9:** D6 observado + **D7 e D8 previstos** + comportamento do D9.

Os 5 dados do participante entram nos três dias. O simulador recebe a população inteira (uma matriz de 100 × 18) e prevê tudo de uma vez, o que deixa o AG rápido.

### 3.5 Fitness

O AG **minimiza**:

```
fitness = D9 previsto + 10 × distância ao hábito
```

A distância ao hábito é a média, nos 18 genes, de |gene − hábito| dividido pela largura do limite daquele gene. Vale 0 no hábito e cerca de 0,5 quando todos os genes estão num limite (o hábito fica mais ou menos no meio da faixa). Com o peso 10 (`PESO_DISTANCIA`), levar todos os genes a um limite custa cerca de 5 mg/dL.

A penalidade existe porque, sem ela, o AG empurrava 97% dos genes até os limites (seção 6). Com ela, uma mudança só compensa se a rede prever um ganho maior que o custo.

### 3.6 Operadores

| Componente | Escolha | O que significa |
|---|---|---|
| População inicial | 100 planos sorteados dentro dos limites, **mais o hábito** | o AG parte também de "não mudar nada" |
| Seleção | torneio de 3 | sorteiam-se 3 planos e o de menor fitness vira pai |
| Elitismo | 2 | os 2 melhores passam intactos para a geração seguinte |
| Cruzamento | aritmético, probabilidade 0,8 | filho = a·pai1 + (1 − a)·pai2, com *a* sorteado entre 0 e 1 |
| Mutação | gaussiana, 0,1 por gene | soma ao gene um ruído normal com desvio de 10% da largura do limite |
| Limites | corte | depois da mutação, o gene é cortado de volta para dentro do limite |
| Gerações | 200 | |

O torneio não depende da escala da fitness, só da ordem, e por isso funciona bem quando as diferenças entre planos são de décimos de mg/dL. Como o hábito entra na população inicial e o elitismo nunca perde o melhor, **o plano final nunca é previsto pior que o habitual**.

### 3.7 Execuções

Uma execução por semente de `SEMENTES` (decisão 009): 5 por participante, **200 execuções em cerca de 25 s**.

## 4. Um participante, passo a passo: o 001

Antes de rodar para todos, o notebook mostra o participante 001 (saudável).

| Variável | Hábito (D1–D6) | Faixa observada | Limite usado |
|---|---|---|---|
| carboidrato (g) | 179,8 | 92,0 a 470,3 | 125,9 a 233,8 |
| proteína (g) | 90,5 | 42,0 a 226,7 | 45,2 a 135,7 |
| gordura (g) | 63,0 | 27,5 a 159,0 | 37,8 a 88,2 |
| fibra (g) | 7,5 | 4,0 a 47,0 | 4,0 a 12,0 |
| atividade (kcal) | 3030,6 | 1361,1 a 4102,2 | 2576,0 a 3485,2 |
| última refeição (h) | 21,4 | 12,7 a 23,1 | 20,2 a 22,6 |

Na maioria das variáveis, quem decide o limite é o ±X do hábito; a faixa observada quase não corta nada. Na fibra, ela corta o limite inferior (4,0 g, em vez dos 3,0 de −60%).

O plano do AG para o 001:

| | carboidrato | proteína | gordura | fibra | atividade | última refeição |
|---|---|---|---|---|---|---|
| D7 | 179,4 | 132,9 | 63,0 | 7,5 | 3225,6 | 21,4 |
| D8 | 179,7 | 135,4 *(limite sup.)* | 62,9 | 7,5 | 3243,9 | 21,4 |
| D9 | 125,9 *(limite inf.)* | 122,9 | 63,0 | 7,4 | 3485,2 *(limite sup.)* | 22,6 *(limite sup.)* |
| hábito | 179,8 | 90,5 | 63,0 | 7,5 | 3030,6 | 21,4 |

- D9 previsto com o hábito: **114,2 mg/dL**;
- D9 previsto com o plano: **106,9 mg/dL** (efeito de −7,4);
- distância ao hábito: 0,18;
- D9 real: 113,0 mg/dL, perto do previsto com o hábito.

Com a penalidade, o AG só mexe onde o ganho previsto paga o custo. Proteína e atividade sobem já no D7. Carboidrato e horário só mudam no D9, o dia que a fitness mede. Gordura e fibra ficam no hábito.

## 5. Convergência e estabilidade

![Convergência do AG](../results/figures/ag_convergencia.png)

*Média dos 40 participantes × 5 sementes, com a fitness medida em relação ao D9 habitual. A linha tracejada (zero) é o hábito.*

- **Converge cedo:** o melhor plano chega a 99% da melhora final na geração **67** (mediana) e, no pior caso, na **149**. As 200 gerações bastam com folga.
- **As sementes concordam:** o D9 recomendado varia entre as 5 sementes do mesmo participante no máximo **0,06 mg/dL** (mediana 0,009), e os genes praticamente não variam. O resultado não depende da sorte do sorteio.

Um detalhe na leitura do gráfico: a curva mostra a **fitness**, e não só o D9. Ela termina cerca de 7,9 mg/dL abaixo do habitual porque inclui a penalidade (10 × 0,31 ≈ 3,1 mg/dL). Descontando a penalidade, o mesmo plano reduz o D9 previsto em 11,1 mg/dL, que é o efeito avaliado no `06_avaliacao`.

**Por que um AG, então?** Sem a penalidade, a rede responde de forma quase linear a cada variável, e o melhor plano fica num canto da caixa dos limites. Uma regra simples, sem AG, chega quase ao mesmo resultado (`06_avaliacao`, seção 7). Com a penalidade, o ótimo fica dentro da caixa, num ponto que equilibra ganho e custo, e encontrá-lo é o trabalho do AG.

## 6. Para onde o AG empurra cada variável

Cada gene do melhor plano termina no limite inferior, no superior ou no meio (a menos de 1% da largura do limite conta como "no limite"). Isso mostra o que a rede "aprendeu" sobre cada variável. A tabela fica em `results/tabelas/ag_genes_no_limite.csv`.

| Variável | Inferior | Meio | Superior |
|---|---|---|---|
| carboidrato | **74%** | 24% | 2% |
| proteína | 0% | 6% | **94%** |
| gordura | 41% | **59%** | 0% |
| fibra | 15% | **85%** | 0% |
| atividade | 0% | 8% | **92%** |
| horário da última refeição | 2% | **52%** | 45% |

**61% dos genes terminam num limite** (sem a penalidade, eram 97%).

- **Proteína ↑ e atividade ↑:** vão ao limite em mais de 90% dos genes, nos três dias. Para a rede, o ganho supera o custo.
- **Carboidrato ↓ e gordura ↓:** fazem sentido clínico e batem com a EDA (dentro da mesma pessoa, mais carboidrato sobe a glicose). O carboidrato vai ao mínimo em 74% dos genes; a gordura muda sobretudo no D9.
- **Fibra:** fica no meio em 85% dos genes e quase não muda. Sem a penalidade, o AG a levava ao mínimo em 97%, uma direção contraintuitiva, já que a fibra costuma ajudar no controle da glicose. A relação da fibra com a glicose nesses dados é fraca (correlação de 0,076 dentro da pessoa, decisão 001), e com a penalidade a mudança deixa de compensar.
- **Última refeição mais tarde:** ainda acontece em 45% dos genes (sem a penalidade, 98%). A hipótese é um **artefato do horizonte**: a glicose sobe nas 2 a 3 horas depois de comer, e uma refeição às 22h–23h joga parte dessa subida para depois da meia-noite, ou seja, para o dia seguinte. No D9, o último dia, esse dia seguinte não é medido, e o AG aproveita.

A penalidade resolveu a fibra, mas não o horário. É o risco previsto nas decisões 006 e 007: o AG encontra o que **a rede prevê** como melhor, e não necessariamente o que é melhor de verdade.

## 7. Tabelas geradas

| Arquivo | Conteúdo |
|---|---|
| `results/tabelas/ag_planos.csv` | 200 linhas (40 participantes × 5 sementes): grupo, D9 habitual e recomendado previstos, distância ao hábito, os 18 genes do melhor plano e os limites de cada um |
| `results/tabelas/ag_genes_no_limite.csv` | % de genes no limite inferior, no meio e no superior, por variável |
| `results/figures/ag_convergencia.png` | curva de convergência |

## 8. Limites e pendências

- O efeito é o que **a rede prevê**. O AG explora as associações que ela aprendeu, inclusive as que não são causais.
- O horário da última refeição ainda atrasa no plano, provavelmente por artefato do horizonte. Travar o horário no hábito é o próximo passo (o efeito de travar está no `06_avaliacao`, seção 6).
- Os três dias do plano são genes independentes, e a mudança se concentra no D9, o dia medido (detalhes no `06_avaliacao`, seção 4). O plano não é uma rotina estável; falta uma regra de coerência entre D7, D8 e D9.
- O tamanho do efeito depende dos X dos limites e do peso da penalidade. A sensibilidade a essas escolhas está no `06_avaliacao`, seção 7.
