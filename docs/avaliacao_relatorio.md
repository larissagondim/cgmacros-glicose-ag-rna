# Avaliação – CGMacros: o que fizemos e por quê

## 1. Objetivo

O `05_ag` encontrou um plano de comportamento para D7 a D9 de cada participante. O notebook `06_avaliacao.ipynb` responde: **quanto esse plano reduz a glicose prevista, e o quanto dá para confiar nesse número?**

Ele mede o efeito por participante e por grupo clínico, verifica se o hábito é um bom ponto de comparação, olha o que o plano muda em cada variável e em cada dia, e testa o quanto o efeito depende das escolhas do AG (limites, penalidade e as duas variáveis de direção estranha).

## 2. Como o efeito é medido

O efeito é a diferença entre duas previsões **da mesma rede** para a glicose média do D9 (decisão 006):

```
efeito = D9 previsto com o plano do AG − D9 previsto com o hábito
```

Valor negativo é redução. A rede é a treinada sem o participante. O D9 real entra só como referência.

Por que não comparar o plano com o D9 real? Porque a rede, encadeando três dias, erra o D9 em cerca de 10 mg/dL, o mesmo tamanho do efeito que queremos medir. Comparar o plano com o real misturaria o efeito do plano com o erro da rede. Comparando duas previsões da mesma rede, o erro dela aparece dos dois lados e em boa parte se cancela.

Os resultados saem por participante e por grupo, com média ± desvio entre as 5 execuções do AG (decisão 009).

**O efeito é previsto, não causal.** A rede aprendeu associações de dados observacionais, e o AG procura o plano que ela prevê como melhor. Por isso o notebook faz duas checagens do otimismo, avaliando o mesmo plano com modelos que o AG não usou na busca:

- **regressão linear:** um modelo diferente, treinado com os mesmos dados (sem o participante);
- **redes de outras sementes:** um conjunto de 5 redes com a mesma configuração, mas com sementes que o AG não viu (`SEMENTES + 100`).

## 3. Os três cenários

Para cada participante:

- **Real:** D9 observado;
- **Habitual:** D9 previsto com o hábito (média de D1 a D6) em D7, D8 e D9;
- **Recomendado:** D9 previsto com o plano do AG (média das 5 execuções).

As 5 execuções do AG dão praticamente o mesmo D9 recomendado: o desvio entre elas é de no máximo **0,06 mg/dL**. A tabela por participante fica em `results/tabelas/avaliacao_por_pid.csv`. As primeiras linhas, como exemplo:

| Participante | Grupo | D9 real | Habitual | Recomendado | Efeito |
|---|---|---|---|---|---|
| 001 | saudável | 113,0 | 114,2 | 106,9 | −7,3 |
| 002 | saudável | 132,5 | 131,5 | 121,4 | −10,1 |
| 003 | DM2 | 115,1 | 127,3 | 115,9 | −11,4 |
| 004 | saudável | 118,5 | 122,0 | 108,7 | −13,3 |
| 005 | DM2 | 148,7 | 157,2 | 145,2 | −12,0 |

## 4. Calibração: o habitual previsto está perto do real?

Para o efeito fazer sentido, o cenário habitual precisa ser um bom resumo do que a pessoa de fato fez. O notebook compara o D9 real com três previsões:

| | MAE vs D9 real (mg/dL) | Viés (previsto − real) |
|---|---|---|
| D9 = D6 (baseline) | 9,13 | +4,17 |
| RNA, comportamento real de D7 a D9 | 10,13 | +1,39 |
| RNA, hábito | 10,20 | +1,45 |

- Prever com o hábito erra quase o mesmo que prever com o comportamento real (10,2 × 10,1). As duas previsões diferem, em média, só **2,2 mg/dL**. **O hábito resume bem o que a pessoa fez.**
- O viés da rede é pequeno (cerca de +1,4 mg/dL).
- O "D9 = D6" tem MAE menor (9,1), mas viés maior (+4,2).

A conclusão é a da decisão 006: o erro da rede no D9 (≈10 mg/dL) tem o mesmo tamanho do efeito, e por isso o efeito precisa ser recomendado − habitual, com a mesma rede.

## 5. Efeito por grupo clínico

| | saudável | pré-diabetes | DM2 | todos |
|---|---|---|---|---|
| participantes | 13 | 13 | 14 | 40 |
| D9 real | 121,1 | 137,7 | 164,5 | 141,7 |
| D9 habitual (RNA) | 122,3 | 135,8 | 169,3 | 143,2 |
| D9 recomendado (RNA) | 112,7 | 123,1 | 158,3 | 132,1 |
| **Efeito (RNA)** | **−9,6** | **−12,7** | **−11,0** | **−11,1** |
| desvio do efeito entre pessoas | 3,4 | 1,6 | 1,9 | 2,7 |
| Efeito (%) | −7,7 | −9,4 | −6,7 | −7,9 |
| com redução | 13 | 13 | 14 | 40 |
| Efeito segundo a regressão linear | −14,4 | −18,7 | −15,6 | −16,2 |
| Efeito segundo redes de outras sementes | −9,5 | −12,7 | −10,9 | −11,0 |

![Os três cenários por grupo e o efeito por participante](../results/figures/avaliacao_efeito.png)

*À esquerda, os três cenários por grupo. À direita, o efeito de cada participante segundo a RNA usada na busca (pontos coloridos), as redes de outras sementes (círculos vazios) e a regressão linear (×).*

**O plano reduz a glicose média prevista do D9 em 11,1 mg/dL (−7,9%)**, com redução nos 40 participantes. Em porcentagem, o pré-diabetes ganha mais (−9,4%) e o DM2 menos (−6,7%), porque parte de uma glicose mais alta.

Como ler esses números:

- **Estabilidade:** as 5 execuções do AG chegam ao mesmo efeito, e as 5 redes do conjunto concordam (efeito médio de −11,0 a −11,2; todas preveem redução nos 40; desvio mediano entre elas de 0,16 mg/dL por participante).
- **Redes de outras sementes (−11,0):** quase idêntico. Mas é uma checagem fraca: mesmos dados e mesma configuração, então tendem a errar do mesmo jeito.
- **Regressão linear (−16,2):** um modelo diferente prevê um efeito ainda **maior**. O efeito não é um artefato de uma curva estranha da rede; vem de associações quase lineares que os dois modelos aprendem.
- **Tamanho:** a EDA sugeria uma redução de poucos mg/dL, e saiu mais. O AG mexe em várias variáveis ao mesmo tempo (seção 6). Cada mudança é plausível sozinha; todas juntas, menos.
- **Não é causal.** A previsão de que a glicose cairia 11 mg/dL não foi testada em ninguém.

## 6. O que o plano muda em relação ao hábito

Mudança média de cada variável, de D7 a D9 (média das 5 execuções). Nutrientes e atividade em %, horário em horas:

| | carboidrato | proteína | gordura | fibra | atividade | última refeição |
|---|---|---|---|---|---|---|
| saudável | −20% | +44% | −13% | −8% | +12% | +0,5 h |
| pré-diabetes | −27% | +49% | −23% | −13% | +15% | +0,7 h |
| DM2 | −21% | +50% | −16% | −9% | +15% | +0,6 h |
| **todos** | **−23%** | **+48%** | **−17%** | **−10%** | **+14%** | **+0,6 h** |

As direções são as mesmas nos três grupos. Para a proporção de genes encostados nos limites, ver `docs/ag_relatorio.md`, seção 6.

### 6.1 A mudança se concentra no D9

Distância média ao hábito em cada dia, em fração da largura do limite (0 = hábito; 0,5 ≈ limite):

| Variável | D7 | D8 | D9 |
|---|---|---|---|
| carboidrato | 0,33 | 0,33 | 0,49 |
| proteína | 0,49 | 0,49 | 0,47 |
| gordura | 0,12 | 0,12 | 0,42 |
| fibra | 0,00 | 0,00 | 0,24 |
| atividade | 0,45 | 0,45 | 0,50 |
| horário da última refeição | 0,13 | 0,17 | 0,47 |
| **todas** | **0,25** | **0,26** | **0,43** |

- Proteína e atividade mudam igual nos três dias.
- Carboidrato muda mais no D9; gordura e fibra praticamente só mudam no D9.
- O horário quase não muda em D7 e vai quase ao limite no D9.

A penalidade cobra cada mudança do mesmo jeito, qualquer que seja o dia, e o AG prefere gastá-la no dia que a fitness mede. Duas consequências:

- o plano **não é uma rotina estável** para os três dias. Falta uma regra de coerência entre D7, D8 e D9;
- o jantar mais tarde aparece justamente no D9, o que reforça a hipótese de **artefato do horizonte**: a subida da glicose de uma refeição tarde cai depois da meia-noite, fora do dia medido.

## 7. Referência: pico e % > 140 no D9 real

A rede prevê só a média do dia (decisão 003), então pico e % do tempo acima de 140 mg/dL só existem para o D9 real, e não para o plano:

| | glicose média | pico | % > 140 |
|---|---|---|---|
| saudável | 121,1 | 183,2 | 17,2% |
| pré-diabetes | 137,7 | 211,7 | 37,1% |
| DM2 | 164,5 | 260,3 | 67,5% |

## 8. Sensibilidade

### 8.1 Travando fibra e horário

Sem a penalidade, duas direções do plano eram contraintuitivas: **menos fibra** e **última refeição mais tarde**. Para medir quanto do efeito depende delas, o AG roda de novo com esses dois genes travados no hábito (limite inferior = superior = hábito) nos três dias. As outras quatro variáveis seguem livres.

| | 6 variáveis livres | fibra e horário no hábito |
|---|---|---|
| saudável | −9,6 | −8,8 |
| pré-diabetes | −12,7 | −11,7 |
| DM2 | −11,0 | −10,1 |
| **todos** | **−11,1** | **−10,2** |

As duas direções respondem por só **0,9 mg/dL** do efeito (sem a penalidade, eram 1,4). O grosso vem de proteína ↑, atividade ↑, carboidrato ↓ e gordura ↓, direções que fazem sentido clínico.

### 8.2 X dos limites e peso da penalidade

O AG leva os genes até onde os limites e a penalidade deixam, então o tamanho do efeito depende dessas escolhas. O notebook roda o AG de novo, variando uma de cada vez, com uma semente por participante (as 5 chegam ao mesmo plano):

| Cenário | Efeito (mg/dL) | Distância ao hábito | Genes no limite |
|---|---|---|---|
| X × 0,5 | −5,1 | 0,23 | 43% |
| **X × 1, peso 10 (usado)** | **−11,1** | **0,31** | **61%** |
| X × 1,5 | −16,0 | 0,35 | 68% |
| peso 0 (sem penalidade) | −12,0 | 0,50 | 97% |
| peso 5 | −11,8 | 0,41 | 79% |
| peso 20 | −9,6 | 0,21 | 40% |
| canto pelo sinal da derivada (peso 0, sem AG) | −11,9 | 0,50 | 100% |

O **canto pelo sinal da derivada** é uma regra simples, sem AG: partindo do hábito, para cada gene, testa o limite inferior e o superior mexendo só nele e fica com o que dá o menor D9. É o que funcionaria se a rede fosse linear.

- **O X decide o tamanho do efeito.** Com metade do X, o efeito é −5,1; com 1,5×, −16,0. O efeito cresce quase na proporção do X. Como os X vêm da variação diária típica de cada pessoa (decisão 007), o −11,1 deve ser lido como "o efeito de mudanças do tamanho das que a pessoa já faz de um dia para o outro", e não como um número absoluto.
- **A penalidade troca um pouco de efeito por planos mais perto do hábito.** Com peso 10, o efeito cai de −12,0 para −11,1 (8% a menos), mas a distância ao hábito cai de 0,50 para 0,31 e os genes no limite, de 97% para 61%. Com peso 20, o efeito cai para −9,6. O 10 ficou como meio-termo.
- **Sem penalidade, o AG quase não seria necessário.** O canto pelo sinal da derivada chega a −11,9, contra −12,0 do AG, porque a rede responde de forma quase linear. Com a penalidade, o ótimo deixa de ser um canto, e o AG passa a fazer diferença.

## 9. Resumo

| | saudável | pré-diabetes | DM2 | todos |
|---|---|---|---|---|
| D9 real (mg/dL) | 121,1 | 137,7 | 164,5 | 141,7 |
| D9 habitual previsto | 122,3 | 135,8 | 169,3 | 143,2 |
| D9 recomendado previsto | 112,7 | 123,1 | 158,3 | 132,1 |
| **Efeito (RNA)** | **−9,6** | **−12,7** | **−11,0** | **−11,1** |
| Efeito, fibra e horário no hábito | −8,8 | −11,7 | −10,1 | −10,2 |
| Efeito (regressão linear) | −14,4 | −18,7 | −15,6 | −16,2 |

## 10. Tabelas geradas

| Arquivo | Conteúdo |
|---|---|
| `results/tabelas/avaliacao_por_pid.csv` | uma linha por participante: D9 real, D6 real, pico e % > 140 reais, D9 habitual e recomendado segundo RNA, regressão linear e redes de outras sementes, efeito de cada rede do conjunto e efeito com fibra e horário travados |
| `results/tabelas/avaliacao_por_grupo.csv` | o resumo da seção 5 |
| `results/tabelas/avaliacao_sensibilidade.csv` | a tabela da seção 8.2 |
| `results/figures/avaliacao_efeito.png` | cenários por grupo e efeito por participante |

## 11. Limites e pendências

- O efeito é **previsto, não causal**, e tem o mesmo tamanho do erro da rede no D9 (≈10 mg/dL).
- As checagens de otimismo são parciais: as redes de outras sementes usam os mesmos dados e a mesma configuração, e a regressão linear aprende as mesmas associações. Nenhuma das duas testa se a associação é causal.
- O tamanho do efeito é decidido, na prática, pelo X de cada variável e pelo peso da penalidade (seção 8.2).
- O horário ainda atrasa 0,6 h em média e é o próximo candidato a travar.
- A mudança se concentra no D9. Exigir coerência entre os três dias deve tornar o plano mais realista e reduzir o jantar tarde.
- Pico e % > 140 não são avaliados para o plano, porque a rede prevê só a média.
