# 012 – Dias anteriores: 2 ou 3

- **Status:** decidida pelo teste (notebook `03_rna`, 29/11/2026)
- **Afeta:** tabela de exemplos, entradas da rede e o encadeamento do AG
- **Pergunta:** quantos dias anteriores de glicose a rede deve ver
  para prever o dia atual?

---

## O dilema

- **Mais dias:** mais histórico para a rede.
- **Menos dias:** mais exemplos, porque cada dia a mais custa
  um exemplo por participante (cerca de 14% da tabela).

| Dias anteriores | Exemplos | Entradas |
|-----------------|----------|----------|
|        2        |   280    |    13    |
|        3        |   240    |    14    |

- Exemplos: 40 participantes (decisão 001).
- Entradas: só a média dos dias anteriores (decisão 011).

---

## Opções

**2 dias**
- Prós: mais exemplos (7 por participante) e menos entradas.
- Contras: no D9, as duas entradas de glicose são previstas (D7 e D8).

**3 dias**
- Prós: mais histórico; no D9, uma das três entradas é observada (D6),
  o que ancora a previsão.
- Contras: menos exemplos (6 por participante) e mais entradas
  para ajustar.

---

## Como decidir

Com a validação de um participante por vez (decisão 004):

1. Comparar o erro (MAE e RMSE) nas **mesmas linhas de teste**, D4 a D9,
   que existem nas duas versões.
2. O baseline nessas linhas é a persistência: **8,04 mg/dL** (decisão 005).
3. Usar média e desvio entre sementes (decisão 009).
4. Critério sugerido: ficar com **2 dias**, a não ser que 3 dias tenha erro
   menor por mais que o desvio entre sementes.
5. Repetir o teste do encadeamento (descrito na decisão 011) nas duas versões,
   porque o erro acumulado no D9 muda com o número de dias.

---

## O que muda no código

- Constante `N_ANTERIORES` em `src/dados.py` (valor provisório: 2).
- As tabelas `dataset_rna_2` e `dataset_rna_3` já existem.
  Não precisa reprocessar.
- Usar só as colunas `glic_media_ant*` (decisão 011) e filtrar
  `EXCLUIR_FIBRA` (decisão 001).

---

## Riscos

- A diferença entre as versões pode ficar dentro do ruído entre sementes.
- Cada participante tem poucas linhas de teste (6 a 7).
- O melhor resultado em um passo pode não ser o melhor no encadeamento.

---

## Resultado do teste

Notebook `notebooks/03_rna.ipynb`, 40 participantes, rede com a busca aninhada
de hiperparâmetros, MAE em mg/dL:

|                           | 2 dias        | 3 dias        |
|---------------------------|---------------|---------------|
| Um passo, linhas D4 a D9  | 7,45 ± 0,02   | 7,40 ± 0,03   |
| Encadeado até o D9        | 10,76         | 10,13         |
| Persistência (D4 a D9)    | 8,04          | 8,04          |

- Em um passo, 3 dias erra 0,05 mg/dL a menos, mais que o desvio entre sementes.
  Pelo critério acima, fica 3 dias. A diferença é pequena.
- No encadeamento, que é o que o AG usa, a vantagem é maior (0,6 mg/dL):
  com 3 dias, uma das entradas do D9 ainda é observada (D6).
- `N_ANTERIORES = 3` em `src/dados.py`. O código continua funcionando com 2.

---

## Registro da decisão

- [ ] 2 dias
- [x] 3 dias (critério do teste; 29/11/2026)