# Roteiro de fala – parâmetros e resultados

O roteiro está escrito para ser lido em voz alta, em cerca de **7 minutos**. Cada parte tem:

- **[TELA]**: o que mostrar (figura do projeto ou tabela);
- **o texto da fala**, em linguagem falada;
- uma **dica** de onde respirar, apontar ou ir mais devagar.

Se o tempo for menor, as partes marcadas como *(pode cortar)* podem sair sem quebrar a lógica.

---

## Parte 1 – Abertura (≈ 30 s)

**[TELA]** Título: "Parâmetros e resultados"

> "Agora eu vou mostrar como configuramos os dois algoritmos e o que eles encontraram.
>
> Só para lembrar a ideia: a rede neural, a RNA, é o nosso **simulador**. Ela aprende a prever a glicose média de um dia a partir do que a pessoa comeu, do quanto ela se mexeu e da glicose dos dias anteriores.
>
> O algoritmo genético, o AG, é o **recomendador**. Ele testa milhares de planos de comportamento, pergunta para a rede qual seria a glicose com cada um, e fica com o melhor.
>
> Vou começar pelos parâmetros da rede."

---

## Parte 2 – Parâmetros da RNA (≈ 1 min 30 s)

**[TELA]** Tabela:

| Parâmetro | Valor |
|---|---|
| Entradas | 14 (glicose de 3 dias anteriores, 6 de comportamento, 5 do participante) |
| Camada oculta | 8 ou 16 neurônios, ReLU |
| Otimizador | lbfgs |
| Regularização (alpha) | 10 |
| Conjunto | 5 redes (sementes 0 a 4), previsão = média |
| Validação | um participante de fora por vez |

> "A rede recebe **14 entradas**: a glicose média dos 3 dias anteriores, as 6 variáveis de comportamento do dia (carboidrato, proteína, gordura, fibra, atividade e horário da última refeição) e 5 dados clínicos da pessoa, como idade e HbA1c.
>
> Ela tem **uma camada oculta com 8 ou 16 neurônios**, com ativação **ReLU**, e uma saída: a glicose média do dia.
>
> A rede é pequena de propósito. Temos só 40 participantes e 240 exemplos de treino, e uma rede grande ia **decorar** os exemplos em vez de aprender.
>
> Pelo mesmo motivo, usamos uma **regularização forte, alpha igual a 10**. O alpha é uma multa para pesos grandes: ele obriga a rede a ser mais simples. E o otimizador é o **lbfgs**, que funciona melhor que o Adam quando há poucos dados."

*Dica: aponte para "alpha = 10" na tabela.*

> "Esses valores não foram chutados. A gente fez uma **busca aninhada**: testou 8 e 16 neurônios com alpha 1, 3, 10 e 30, e a escolha foi feita **só com os participantes de treino**. O alpha 10 ganhou em todas as rodadas.
>
> Para dar estabilidade, treinamos **5 redes iguais com sementes diferentes** e usamos a média delas.
>
> E para medir o erro de forma honesta, cada participante é previsto por redes que **nunca viram os dados dele**: tiramos uma pessoa, treinamos com as outras 39 e prevemos essa pessoa, e repetimos isso para todas."

---

## Parte 3 – Resultados da RNA (≈ 1 min)

**[TELA]** `results/figures/resultados_rna.png` ou a tabela:

| Modelo | Erro médio (MAE) |
|---|---|
| Persistência ("hoje = ontem") | 8,04 mg/dL |
| Regressão linear | 7,34 mg/dL |
| **RNA** | **7,40 mg/dL** |

> "Para saber se a rede é boa, comparamos com dois modelos simples. O primeiro é a **persistência**, que só diz: 'a glicose de hoje vai ser igual à de ontem'. O segundo é uma **regressão linear**, com as mesmas entradas.
>
> A medida é o **MAE**, o erro médio, em mg/dL.
>
> A rede erra, em média, **7,4 mg/dL**. É **8% melhor que a persistência**, então ela aprende algo útil. Mas ela **empata com a regressão linear**, 7,34.
>
> Isso tem uma explicação: com poucos dados e regularização forte, o que a rede consegue aprender é praticamente linear. Por isso a regressão linear virou a nossa checagem dos resultados, que eu mostro daqui a pouco."

*(pode cortar)*
> "Por grupo, a rede acerta muito bem nos saudáveis, com erro de 4 mg/dL, e pior no DM2, com quase 12, porque no diabetes a glicose varia muito de um dia para o outro.
>
> Para o AG, a rede precisa prever três dias em sequência: D7, depois D8 e depois D9. Nesse caso, o erro no D9 sobe para cerca de 10 mg/dL."

---

## Parte 4 – Parâmetros do AG (≈ 1 min 45 s)

**[TELA]** Desenho do indivíduo:

```
       carbo  proteína  gordura  fibra  atividade  última refeição
 D7  [  …       …         …       …       …           …  ]
 D8  [  …       …         …       …       …           …  ]
 D9  [  …       …         …       …       …           …  ]
```

> "Agora o AG. Cada **indivíduo** é um plano de comportamento: as 6 variáveis em 3 dias, D7, D8 e D9. São **18 genes**, todos números reais, porque são gramas, calorias e horas.
>
> O objetivo é ter a **menor glicose média prevista no D9**."

**[TELA]** Tabela:

| Parâmetro | Valor |
|---|---|
| População | 100 planos |
| Gerações | 200 |
| Seleção | torneio de 3 |
| Elitismo | 2 |
| Cruzamento | aritmético, 80% |
| Mutação | gaussiana, 10% por gene |
| Fitness | D9 previsto + 10 × distância ao hábito |

> "O AG trabalha com uma **população de 100 planos**, ao longo de **200 gerações**.
>
> Em cada geração:
> - os **2 melhores passam direto** para a próxima geração, o que chamamos de elitismo;
> - para escolher cada pai, sorteamos 3 planos e o melhor vence, é a **seleção por torneio**;
> - os filhos são uma **média ponderada dos dois pais**, o cruzamento aritmético, com 80% de chance;
> - e cada gene tem **10% de chance de mutação**, um pequeno empurrão aleatório."

*Dica: vá mais devagar aqui. É a parte mais técnica.*

> "Dois cuidados importantes. Primeiro, os **limites**. Cada variável só pode se afastar do hábito da pessoa o quanto ela já varia naturalmente de um dia para o outro: por exemplo, **30% no carboidrato** e **15% na atividade**. O hábito é a média dos seis primeiros dias.
>
> Segundo, a **fitness**, que é a nota de cada plano. Ela é a glicose prevista no D9 **mais uma penalidade de 10 mg/dL** pela distância ao hábito. Sem essa penalidade, o AG mandava tudo para o extremo. Com ela, ele só muda uma variável se o ganho compensar.
>
> Também colocamos o próprio hábito na população inicial. Com o elitismo, isso garante que o plano final **nunca é pior que não mudar nada**."

*(pode cortar)*
> "E testamos esses parâmetros: com população de 30, sem cruzamento ou com mais mutação, o resultado é o mesmo. O AG converge, em média, na geração 67, e as 5 execuções com sementes diferentes chegam ao mesmo plano."

---

## Parte 5 – Resultados do AG (≈ 1 min 30 s)

**[TELA]** `results/figures/resultados_efeito.png` ou a tabela:

| | Saudável | Pré-diabetes | DM2 | Todos |
|---|---|---|---|---|
| D9 com o hábito | 122,3 | 135,8 | 169,3 | 143,2 |
| D9 com o plano | 112,7 | 123,1 | 158,3 | 132,1 |
| **Efeito** | **−9,6** | **−12,7** | **−11,0** | **−11,1** |

> "Para medir o resultado, comparamos **duas previsões da mesma rede**: a glicose do D9 se a pessoa seguir o plano, e se ela mantiver o hábito. A diferença é o efeito.
>
> Não comparamos com a glicose real porque a rede erra o D9 em cerca de 10 mg/dL, o mesmo tamanho do efeito. Comparando duas previsões da mesma rede, esse erro se cancela em boa parte.
>
> O resultado: o plano **reduz a glicose média prevista do D9 em 11,1 mg/dL, cerca de 8%**, e a redução aparece **nos 40 participantes**.
>
> O pré-diabetes tem a maior redução, 12,7. O DM2 tem a menor em porcentagem, porque parte de uma glicose mais alta."

**[TELA]** `results/figures/resultados_limites.png` ou:

| Carboidrato | Proteína | Gordura | Fibra | Atividade | Última refeição |
|---|---|---|---|---|---|
| −23% | +48% | −17% | −10% | +14% | +0,6 h |

> "E o que o plano manda fazer? **Menos carboidrato, menos gordura, mais proteína e mais atividade.** São direções que fazem sentido clínico.
>
> Tem uma direção estranha: o plano **atrasa o jantar** em cerca de meia hora. A nossa hipótese é que isso é um **artefato**: um jantar tarde joga a subida da glicose para depois da meia-noite, fora do D9, que é o último dia medido. Quando travamos o horário e a fibra no hábito, o efeito cai menos de 1 mg/dL, para −10,2. Ou seja, quase todo o efeito vem das quatro direções que fazem sentido."

---

## Parte 6 – Quanto confiar e encerramento (≈ 45 s)

**[TELA]** Tabela:

| Checagem | Efeito |
|---|---|
| RNA usada pelo AG | −11,1 |
| Redes novas, outras sementes | −11,0 |
| Regressão linear | −16,2 |
| Limites pela metade | −5,1 |

> "Fizemos algumas checagens. Avaliando o mesmo plano com **redes novas**, o efeito é o mesmo, −11,0. Com a **regressão linear**, um modelo diferente, o efeito é até maior, −16,2. Então o resultado não é uma peculiaridade da rede.
>
> Mas o tamanho do efeito **depende dos limites**: com metade dos limites, ele cai para −5,1. Por isso o número deve ser lido como 'o efeito de mudanças do tamanho das que a pessoa já faz'."

*Dica: fale a última frase devagar, olhando para o público.*

> "E o mais importante: esse efeito é **previsto, não medido**. A rede aprendeu associações nos dados, e ninguém seguiu o plano de verdade. Então o resultado mostra que o método funciona e que as recomendações fazem sentido, mas confirmar o efeito exigiria testar com pessoas.
>
> Resumindo: a rede prevê a glicose com erro de 7,4 mg/dL, e o AG encontra planos que reduzem a glicose prevista em cerca de 11 mg/dL, em todos os participantes. É isso!"

---

## Se perguntarem

**"Se a rede empata com a regressão linear, por que usar rede?"**
> "Ela bate a persistência e funciona como simulador. Com 240 exemplos, o que dá para aprender é quase linear. A regressão linear virou a nossa checagem, e ela confirma o efeito."

**"Por que algoritmo genético e não outro método?"**
> "Sem a penalidade, uma regra simples chegava quase ao mesmo resultado, porque a rede é quase linear. Com a penalidade, o melhor plano fica no meio dos limites, e aí o AG é necessário para encontrá-lo. Ele também não precisa da derivada da rede: só pergunta a previsão."

**"Por que 100 de população e 200 gerações?"**
> "Testamos menos: com 30 de população ou 100 gerações, o resultado é o mesmo. O AG converge na geração 67, em média. Deixamos folga, e as 200 execuções levam só 25 segundos."

**"Por que alpha 10?"**
> "Foi a busca que escolheu, em todas as rodadas, entre 1, 3, 10 e 30. Com tão poucos dados, a rede precisa de regularização forte para não decorar."

**"Por que o peso 10 na penalidade?"**
> "Testamos 0, 5, 10 e 20. Com 10, o plano perde só 8% do efeito e fica bem mais perto do hábito: 61% dos genes no limite, contra 97% sem a penalidade."

**"Dá para confiar no efeito, se a rede erra tanto?"**
> "O erro da rede e o efeito têm o mesmo tamanho, cerca de 10 mg/dL. Por isso medimos o efeito entre duas previsões da mesma rede, e não contra o real. Mas é uma previsão: confirmar exigiria um teste com pessoas."

**"Por que o jantar mais tarde?"**
> "Provavelmente é um artefato do horizonte: a subida da glicose de um jantar tarde cai depois da meia-noite, fora do D9. Travando o horário, o efeito cai menos de 1 mg/dL."
