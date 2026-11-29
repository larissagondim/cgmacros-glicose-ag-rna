# 011 – Encadeamento D7 → D8 → D9

- **Status:** decidida
- **Afeta:** entradas da rede, tabelas da RNA e o simulador do AG
- **Pergunta:** que informação dos dias anteriores a rede recebe,
  sabendo que para D7 e D8 só existe a média prevista?

---

## O problema

- A rede recebia, de cada dia anterior, quatro medidas de glicose:
  média, desvio, pico e % do tempo > 140 mg/dL.
- A rede prevê **só a média** do dia (decisão 003).
- O AG prevê D7, depois D8 (que usa D7), depois D9 (que usa D8).
- Para D7 e D8 não existem desvio, pico e % > 140. Só a média prevista.

Exemplo com 2 dias anteriores:

- D7 usa D5 e D6 (observados).
- D8 usa D6 (observado) e D7 (previsto).
- D9 usa D7 e D8 (previstos).

---

## Decisão

A rede recebe **só a média** (`glic_media`) dos dias anteriores.
Desvio, pico e % > 140 deixam de ser entradas.

- O encadeamento é direto: a média prevista de um dia vira
  a entrada do dia seguinte.
- Nada precisa ser inventado.
- Menos entradas para cerca de 280 exemplos.

---

## Como fica a rede

| Dias anteriores | Só a média | Quatro medidas (descartada) |
|-----------------|------------|-----------------------------|
|        2        |     13     |              19             |
|        3        |     14     |              23             |

Entradas = glicose dos dias anteriores + `COMPORTAMENTO` (6) + `BIO` (5).
Quantos dias anteriores: decisão 012 (decidida: 3).

---

## Opções descartadas

**b) Manter as quatro medidas e fixar as três que faltam**
- Prós: mantém a informação nos dias observados.
- Contras: o valor fixo é inventado e incoerente com a média prevista;
  o AG não consegue mudá-lo.

**c) Rede com várias saídas (as quatro medidas)**
- Prós: informação completa; mostraria o efeito em pico e % > 140.
- Contras: mais saídas para ajustar com pouco dado; o erro se acumula
  em 2 ou 3 passos.

---

## O que muda no código

- Constante `ENTRADA_GLICOSE = ['glic_media']` em `src/dados.py`.
- Usar só as colunas `glic_media_ant*` das tabelas `dataset_rna_N`.
  Não precisa reprocessar.
- O simulador do AG usa só a média prevista de D7 e D8
  como entrada de D8 e D9.

---

## Verificação opcional

Para o relatório, não para decidir (validação da decisão 004):

1. **Um passo:** MAE da média do dia com as quatro medidas e só com a média.
   Mostra o que se perde.
2. **Encadeamento:** D1 a D6 observados e comportamento real de D7 a D9,
   encadeando as previsões. Compara o D9 previsto com o D9 real
   (baseline: "D9 = D6") e mede o erro que o AG vai enfrentar.

---

## Riscos

- Perde informação (desvio, pico, % > 140) que poderia ajudar a prever.
- O erro cresce a cada passo do encadeamento (D7, D8, D9).
- O AG aproveita erros da rede (decisões 006 e 007).

---

## Registro da decisão

- [x] a) Só a média
- [ ] b) Quatro medidas, três fixas
- [ ] c) Várias saídas