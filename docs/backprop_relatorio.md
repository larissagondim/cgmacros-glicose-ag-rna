# Backpropagation – CGMacros: o que fizemos e por quê

## 1. Objetivo

O simulador do projeto é o `MLPRegressor` do scikit-learn (notebook `03_rna`). Ele funciona como uma caixa-preta: chamamos `fit` e `predict`, e o aprendizado acontece lá dentro. O notebook `04_backprop.ipynb` abre essa caixa. Ele escreve a mesma rede do zero, só com numpy, para mostrar cada passo do aprendizado:

1. **passo para a frente:** da entrada até a previsão;
2. **perda:** o quanto a previsão errou, mais uma penalidade para pesos grandes;
3. **backpropagation:** o gradiente da perda em relação a cada peso, calculado da saída para a entrada pela regra da cadeia;
4. **atualização:** os pesos andam contra o gradiente (otimizador Adam).

No fim, a rede em numpy passa pela mesma validação do `03_rna` e os erros das duas são comparados. Se baterem, sabemos que entendemos o que o `MLPRegressor` faz, e que o simulador usado pelo AG não esconde nada.

## 2. Os dados

São os mesmos do `03_rna`: a tabela `dataset_rna_3` (3 dias anteriores, decisão 012) sem os participantes 016 e 019 (decisão 001). Ficam **240 exemplos, 14 entradas e 40 participantes**. As 14 entradas são a glicose média dos 3 dias anteriores, as 6 variáveis de comportamento do dia e os 5 dados do participante; o alvo é a glicose média do dia.

## 3. A rede

Uma camada oculta com *H* neurônios e ativação ReLU, e uma saída linear (um número só, a glicose prevista):

```
z = x·W1 + b1          (combinação das entradas em cada neurônio oculto)
h = max(0, z)          (ReLU: zera o que for negativo)
ŷ = h·W2 + b2          (a saída é uma soma ponderada dos neurônios ocultos)
```

- `W1` tem uma linha por entrada e uma coluna por neurônio (14 × 8), `W2` tem uma linha por neurônio (8 × 1), e `b1`, `b2` são os vieses.
- Os pesos começam aleatórios pela inicialização de Glorot, a mesma do scikit-learn: sorteados entre ±√(6 / (entradas + saídas)), o que evita que o sinal cresça ou suma ao passar pelas camadas. Os vieses começam em zero.
- Entradas e alvo são padronizados (média 0, desvio 1) **com a média e o desvio do treino**, como faz o `Pipeline` do `03_rna`. Usar a média do teste seria deixar a rede espiar o participante que ela vai prever.

A perda, para *n* exemplos, é a mesma do `MLPRegressor`:

```
L = (1/2n)·Σ(ŷ − y)²  +  (α/2n)·(‖W1‖² + ‖W2‖²)
```

O primeiro termo é o erro quadrático médio (o ½ só simplifica a derivada). O segundo é a regularização L2: ela cobra pesos grandes e deixa a rede mais "lisa", menos propensa a decorar o treino. O `α` (alpha) é o mesmo hiperparâmetro que a busca aninhada do `03_rna` escolheu: **α = 10**, uma regularização forte. Os vieses não entram na penalidade.

No código, `iniciar` cria os pesos, `para_frente` faz o passo para a frente (e guarda `z` e `h`, que o backpropagation vai usar) e `perda` calcula *L*.

## 4. Backpropagation

Para treinar, precisamos saber em que direção mexer cada peso para a perda cair, ou seja, a derivada de *L* em relação a cada peso. O backpropagation calcula todas essas derivadas de uma vez, aplicando a regra da cadeia da saída para a entrada. Chamando de δ o erro que chega em cada camada:

| Passo | Fórmula |
|---|---|
| erro na saída | δ2 = (ŷ − y) / n |
| pesos da saída | ∂L/∂W2 = hᵀ·δ2 + (α/n)·W2, ∂L/∂b2 = Σ δ2 |
| erro na camada oculta | δ1 = (δ2·W2ᵀ) ⊙ 1[z > 0] |
| pesos da camada oculta | ∂L/∂W1 = xᵀ·δ1 + (α/n)·W1, ∂L/∂b1 = Σ δ1 |

Como ler:

- **δ2** é quanto a previsão errou, dividido por *n* (vem da derivada do erro quadrático).
- O gradiente de **W2** é "quanto cada neurônio oculto estava ativo (h) × quanto a saída errou (δ2)", mais a derivada da penalidade L2 ((α/n)·W2).
- Para chegar à camada oculta, o erro volta pelos pesos **W2** e passa pela derivada da ReLU, que é 1 onde z > 0 e 0 no resto (`⊙` é a multiplicação elemento a elemento). Um neurônio desligado (z ≤ 0) não recebe culpa nenhuma pelo erro.
- O gradiente de **W1** repete a lógica com a entrada **x** no lugar de **h**.

A função `gradientes` implementa exatamente essa tabela, com matrizes: cada linha é um exemplo, e as somas sobre os exemplos saem das multiplicações `h.T @ d2` e `X.T @ d1`.

### 4.1 Conferindo as contas

Um erro de sinal ou de transposição no backpropagation não dá erro de execução: a rede só aprende pior, e é difícil perceber. Por isso conferimos o gradiente analítico contra a **derivada numérica**, calculada peso a peso:

```
∂L/∂w ≈ [L(w + ε) − L(w − ε)] / 2ε,   com ε = 10⁻⁶
```

Para cada peso, o notebook soma e subtrai ε, recalcula a perda e compara com o que a função `gradientes` devolveu. O teste usa 8 neurônios e α = 10, como no simulador:

| Parâmetro | Diferença relativa máxima |
|---|---|
| W1 | 4,3 × 10⁻¹⁰ |
| b1 | 4,2 × 10⁻¹⁰ |
| W2 | 1,6 × 10⁻¹⁰ |
| b2 | 2,8 × 10⁻¹⁰ |

Diferenças dessa ordem são só arredondamento numérico. Se a regra da cadeia estivesse errada em qualquer passo, a diferença seria da ordem de 1.

## 5. Treino

O otimizador é o **Adam**. Em cada passo, cada peso anda contra o gradiente, mas o tamanho do passo se adapta:

- `m` guarda uma média móvel dos gradientes recentes (o "momento", que suaviza a direção);
- `v` guarda uma média móvel dos gradientes ao quadrado (o tamanho típico do gradiente daquele peso);
- o passo é `taxa × m / (√v + ε)`: pesos com gradiente grande e instável andam com mais cuidado, e pesos com gradiente pequeno andam mais;
- `m` e `v` começam em zero, e a correção `m / (1 − β1ᵗ)` e `v / (1 − β2ᵗ)` desfaz esse viés inicial nos primeiros passos.

Usamos β1 = 0,9, β2 = 0,999, taxa 0,01 e 3000 passos, com todos os exemplos de treino em cada passo (gradiente em lote, sem mini-lotes, porque são poucos exemplos).

A classe `RedeNumpy` embrulha tudo com a mesma interface do scikit-learn (`fit` e `predict`): no `fit`, calcula a média e o desvio das entradas e do alvo só com o treino, padroniza e treina; no `predict`, padroniza com esses mesmos valores e desfaz a padronização da saída, devolvendo mg/dL.

Treinando uma vez com todos os participantes, só para ver a curva, a perda cai de **0,986 para 0,071** (em escala padronizada). A queda é rápida no começo e depois estabiliza, o comportamento esperado.

## 6. Comparação com o `MLPRegressor`

A rede em numpy passa pela mesma validação do `03_rna`:

- para cada participante, um conjunto de 5 redes (uma por semente de `SEMENTES`) é treinado com os outros 39;
- a previsão é a média das 5 redes;
- a arquitetura é a escolhida no `03_rna`: 8 neurônios e α = 10.

As previsões do `MLPRegressor`, da persistência e da regressão linear vêm de `results/tabelas/rna3_previsoes.csv`, e as da rede em numpy são salvas em `results/tabelas/rna3_numpy_previsoes.csv`.

| Modelo | MAE (mg/dL) | RMSE (mg/dL) |
|---|---|---|
| Persistência | 8,04 | 11,46 |
| Regressão linear | 7,34 | 10,59 |
| RNA (`MLPRegressor`) | 7,40 | 10,94 |
| **RNA em numpy (este notebook)** | **7,41** | **10,96** |

A correlação entre as previsões das duas redes é **1,000**.

## 7. Conclusões

- **O backpropagation está certo:** o gradiente da regra da cadeia bate com a derivada numérica em todos os pesos, com diferença relativa da ordem de 10⁻¹⁰.
- **A rede em numpy reproduz o `MLPRegressor`:** erra 7,41 mg/dL contra 7,40, e as previsões das duas são praticamente as mesmas. A pequena diferença vem do otimizador (Adam aqui, lbfgs no scikit-learn) e do sorteio dos pesos iniciais.
- **Usar o `MLPRegressor` no simulador do AG não muda o resultado.** Ele foi escolhido por ser mais rápido e testado; este notebook mostra o que ele faz por dentro.
- A rede em numpy herda as conclusões do `03_rna`: bate a persistência, mas empata com a regressão linear. Com α = 10 e cerca de 240 exemplos, a rede aprende uma relação quase linear.

## 8. Limites

- A comparação é feita só com a configuração final (8 neurônios, α = 10, 3 dias). A busca de hiperparâmetros não foi refeita em numpy.
- A rede em numpy usa Adam e o `MLPRegressor` usa lbfgs, então os pesos finais não são iguais; o que bate são as previsões.
- A conferência numérica do gradiente foi feita na rede com pesos iniciais, sem treino. Como as fórmulas não dependem dos valores dos pesos, isso basta para validar as contas.
