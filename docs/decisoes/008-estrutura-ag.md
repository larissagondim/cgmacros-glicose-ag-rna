# 008 – Estrutura do AG

- **Status:** decidida (aprovada em 27/11/2026), a confirmar com a equipe
- **Afeta:** implementação do recomendador (notebook do AG)

---

## Decisão

| Componente | Escolha                                                                    |
|------------|----------------------------------------------------------------------------|
| Genes      | 18 reais (6 variáveis × D7 a D9)                                           |
| Seleção    | Torneio                                                                    |
| Elitismo   | Sim                                                                        | 
| Cruzamento | Aritmético                                                                 |
| Mutação    | Gaussiana                                                                  |
| Limites    | Decisão 007 (valores cortados nos limites)                                 |
| Fitness    | Glicose prevista no D9 + 10 × distância ao hábito - o AG minimiza          |

- As 6 variáveis são as de `COMPORTAMENTO`: carboidrato, proteína,
  gordura, fibra, atividade e horário da última refeição.
- Uma execução do AG **por participante**, usando o conjunto de redes
  treinado sem os dados dele (decisão 004).

---

## Por que

- Os genes são números contínuos, então a codificação real é a mais natural.
- O torneio não depende da escala da fitness. Aqui as diferenças entre
  planos são de poucos mg/dL numa glicose de cerca de 130 mg/dL.
- O elitismo garante que o melhor plano encontrado não se perde.
- O cruzamento aritmético faz uma mistura dos pais, e a mistura
  de dois valores dentro dos limites continua dentro dos limites.
- A mutação gaussiana faz ajustes pequenos e frequentes ao redor
  do valor atual.

---

## Alternativas

**Codificação binária**
- Prós: operadores clássicos e simples.
- Contras: precisão limitada pelo número de bits; convergência mais lenta
  para 18 variáveis contínuas.

**Seleção por roleta**
- Prós: clássica.
- Contras: com diferenças pequenas de fitness, fica quase aleatória
  e exige reescalar a fitness.

**Cruzamento uniforme**
- Prós: troca genes inteiros entre os pais.
- Contras: não cria valores intermediários, então o ajuste fino
  depende só da mutação.

**Mutação não uniforme**
- Prós: o passo diminui ao longo das gerações, o que ajuda no ajuste fino.
- Contras: mais um parâmetro. Pode entrar depois, se a gaussiana não bastar.

**Sem elitismo**
- Prós: um parâmetro a menos.
- Contras: pode perder o melhor plano de uma geração para a outra.

---

## Impacto

- São 40 execuções (uma por participante), repetidas com várias
  sementes (decisão 009). O resultado é a média e o desvio do efeito.
- Avaliar a população inteira de uma vez na rede, encadeando D7, D8 e D9,
  deve manter cada execução rápida. O tempo exato fica por medir.
- A fitness usa a glicose média prevista no D9 (decisão 003).

---

## Riscos

- Como a rede costuma responder de forma simples, o AG tende a empurrar
  os genes para os limites. Isso é esperado e deve ser relatado.
- Convergência prematura com população pequena.
- O AG explora os erros da rede (ver decisões 006 e 007).

---

## Pendências

Resolvidas em 30/11/2026 (`06_avaliacao`, seção 7; relatório, seção 5.3):

1. ~~População e gerações~~: 100 e 200. População 30 dá o mesmo efeito, e
   com 100 gerações o efeito fica a 0,05 mg/dL; mantidos porque custam 27 s.
2. ~~Taxas~~: cruzamento 0,8, mutação 0,1 por gene, desvio de 10% da amplitude.
   Sem cruzamento ou com mutação 0,3, o efeito é o mesmo.
3. ~~Torneio e elitismo~~: 3 e 2.
4. ~~Parada~~: 200 gerações fixas (99% da melhora até a geração 67, na mediana).
5. ~~Penalidades~~: **distância ao hábito**, com peso 10 mg/dL
   (`ag.PESO_DISTANCIA`). Distância = média, nos 18 genes, de
   |gene − hábito| / largura do limite.

   | Peso | Efeito (mg/dL) | Genes no limite |
   |------|----------------|-----------------|
   |  0   |     −12,0      |       97%       |
   |  5   |     −11,8      |       79%       |
   | **10** |   **−11,1**    |     **61%**     |
   |  20  |      −9,6      |       40%       |

   Com ela, a fibra deixa de ir ao mínimo e quase não muda (−10%, só no D9). O jantar mais
   tarde continua (+0,6 h). A penalidade por **discordância entre as redes**
   foi testada e descartada: as 5 redes quase não discordam (≈0,3 mg/dL).

---

## Registro da decisão

- [x] Genes reais, torneio, elitismo, cruzamento aritmético, mutação gaussiana;
      penalidade de distância ao hábito com peso 10 (30/11/2026)
- [ ] Codificação binária
- [ ] Seleção por roleta
- [ ] Cruzamento uniforme