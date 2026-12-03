# Roteiro de fala – resultados e conclusões

Este roteiro é só sobre **resultados e conclusões**, sem os parâmetros dos algoritmos. Ele está escrito para ser lido em voz alta, em cerca de **10 minutos**.

Cada parte tem:

- **[TELA]**: o que mostrar (figura do projeto ou tabela pronta para colar no slide);
- **o texto da fala**, em linguagem falada;
- **dicas** de ritmo e de onde apontar.

Os trechos marcados com *(pode cortar)* saem sem quebrar a lógica, se o tempo for curto. Sem eles, a fala fica com cerca de 7 minutos.

Todos os números vêm dos notebooks `03_rna`, `04_backprop`, `05_ag`, `06_avaliacao` e `07_resultados`.

---

## Parte 1 – Abertura: o que vamos responder (≈ 40 s)

**[TELA]** Título: "Resultados e conclusões", com as duas perguntas:

1. A rede consegue prever a glicose?
2. O plano do algoritmo genético reduz a glicose?

> "Agora eu vou mostrar o que o projeto encontrou. Os resultados respondem duas perguntas.
>
> A primeira: **a rede neural consegue prever a glicose de uma pessoa?** Isso importa porque a rede é o simulador. Se ela errar muito, tudo o que vem depois perde valor.
>
> A segunda: **o plano que o algoritmo genético encontrou reduz a glicose?** E, se reduz, quanto, e quanto dá para confiar nesse número.
>
> Vou responder uma de cada vez e terminar com as conclusões e as limitações."

---

## Parte 2 – A rede prevê a glicose? (≈ 2 min)

### 2.1 O resultado principal

**[TELA]**

| Modelo | Erro médio (MAE) |
|---|---|
| Persistência: "hoje = ontem" | 8,04 mg/dL |
| Regressão linear | 7,34 mg/dL |
| **Rede neural** | **7,40 mg/dL** |

> "Para saber se a rede é boa, a gente compara com dois modelos simples.
>
> O primeiro é a **persistência**. Ela só diz: 'a glicose de hoje vai ser igual à de ontem'. É o palpite mais simples possível, e qualquer modelo útil precisa ganhar dele.
>
> O segundo é uma **regressão linear**, um modelo clássico, com as mesmas informações que a rede recebe.
>
> A medida é o erro médio, em mg/dL. E, importante: cada pessoa foi prevista por uma rede que **nunca viu os dados dela**. Então esse é o erro numa pessoa nova."

*Dica: aponte para cada linha da tabela enquanto fala.*

> "A rede erra, em média, **7,4 mg/dL**. Isso é **8% melhor que a persistência**, que erra 8,04. Então a rede aprende algo de verdade.
>
> Mas ela **empata com a regressão linear**, que erra 7,34. A diferença é de menos de um décimo de mg/dL.
>
> A explicação é a quantidade de dados: são só 40 pessoas e 240 dias para treinar. Com tão pouco, o que a rede consegue aprender é praticamente uma relação linear, que é exatamente o que a regressão linear faz. Isso não é um problema para o projeto, e a regressão linear vai voltar daqui a pouco como uma checagem do resultado."

### 2.2 Por grupo

**[TELA]** `results/figures/resultados_rna.png` ou:

| Grupo | Persistência | Regressão linear | Rede |
|---|---|---|---|
| Saudável | 5,82 | 4,21 | **4,14** |
| Pré-diabetes | 6,53 | 6,17 | **6,13** |
| DM2 | **11,49** | 11,34 | 11,61 |

> "Separando por grupo, aparece uma diferença grande.
>
> Nos **saudáveis**, a rede erra só **4 mg/dL**. No **pré-diabetes**, 6. No **diabetes tipo 2**, quase **12**.
>
> E no DM2 a rede **não ganha nem da persistência**. Faz sentido: no diabetes, a glicose oscila muito de um dia para o outro, e fica difícil prever qualquer coisa.
>
> Olhando pessoa por pessoa, a rede erra menos que a persistência em **28 dos 40 participantes**."

### 2.3 Prevendo três dias seguidos

**[TELA]**

| | Erro no D9 |
|---|---|
| Prevendo 1 dia à frente | 7,4 mg/dL |
| Prevendo D7 → D8 → D9 em sequência | 10,1 mg/dL |

> "Tem mais um detalhe. O algoritmo genético não pede para a rede prever só o dia seguinte. Ele pede o **D7**, usa essa previsão para prever o **D8**, e usa as duas para prever o **D9**.
>
> A cada passo, o erro acumula. Prevendo os três dias em sequência, o erro no D9 sobe para cerca de **10 mg/dL**.
>
> Guardem esse número, **10 mg/dL**, porque ele vai ser importante para entender o resultado do algoritmo genético."

*(pode cortar)*
> "Também testamos dar à rede 2 ou 3 dias de histórico. Com 3 dias, o erro na sequência foi menor, 10,1 contra 10,8, e ficamos com 3.
>
> E escrevemos a mesma rede do zero, à mão, para mostrar como ela aprende por dentro. Ela chegou ao mesmo erro, 7,41. Isso confirma que entendemos o que a biblioteca faz."

**Frase de transição:**
> "Então a primeira resposta é: **sim, a rede prevê a glicose**, melhor que o palpite simples, mas com um erro que cresce quando prevemos vários dias. Agora, o que o algoritmo genético fez com essa rede."

---

## Parte 3 – O plano reduz a glicose? (≈ 2 min 30 s)

### 3.1 Como medimos

**[TELA]**

```
efeito = glicose do D9 prevista com o plano − glicose do D9 prevista com o hábito
```

> "Primeiro, como a gente mede o resultado.
>
> Para cada pessoa, a rede faz duas previsões para o D9. Uma com a pessoa mantendo o **hábito**, que é a média do que ela fez nos 6 primeiros dias. Outra com a pessoa seguindo o **plano** do algoritmo genético. A diferença entre as duas é o **efeito**. Número negativo quer dizer que a glicose caiu.
>
> Por que não comparar com a glicose real? Lembram dos 10 mg/dL? A rede erra o D9 em cerca de 10, e o efeito que queremos medir tem mais ou menos esse tamanho. Comparar com o real misturaria as duas coisas. Comparando duas previsões da **mesma** rede, o erro dela aparece dos dois lados e se cancela em boa parte."

*(pode cortar)*
> "E o hábito é uma boa comparação? Sim. Prevendo o D9 com o hábito, a rede erra 10,2. Prevendo com o que a pessoa realmente fez, erra 10,1. As duas previsões ficam a só 2 mg/dL uma da outra. O hábito resume bem o que a pessoa faz."

### 3.2 O resultado principal

**[TELA]** `results/figures/resultados_efeito.png` ou:

| | Saudável | Pré-diabetes | DM2 | Todos |
|---|---|---|---|---|
| D9 real | 121,1 | 137,7 | 164,5 | 141,7 |
| D9 previsto com o hábito | 122,3 | 135,8 | 169,3 | 143,2 |
| D9 previsto com o plano | 112,7 | 123,1 | 158,3 | 132,1 |
| **Efeito** | **−9,6** | **−12,7** | **−11,0** | **−11,1** |
| Efeito (%) | −7,7% | −9,4% | −6,7% | −7,9% |
| Com redução | 13 de 13 | 13 de 13 | 14 de 14 | 40 de 40 |

*Dica: pare um segundo antes de dizer o número principal.*

> "E o resultado: o plano **reduz a glicose média prevista do D9 em 11,1 mg/dL**, cerca de **8%**.
>
> E essa redução aparece **em todos os 40 participantes**. Nenhum ficou igual ou pior.
>
> Por grupo: **9,6** nos saudáveis, **12,7** no pré-diabetes e **11,0** no diabetes tipo 2.
>
> O pré-diabetes é o grupo que mais ganha, também em porcentagem, 9,4%. O DM2 tem a menor queda em porcentagem, 6,7%, porque parte de uma glicose bem mais alta.
>
> Olhem também a linha do D9 real e a do D9 com o hábito: elas ficam próximas nos três grupos. A rede está bem calibrada."

*(pode cortar)*
> "No gráfico da direita, cada ponto é uma pessoa. Todos estão do lado esquerdo do zero, ou seja, todos com redução. Nos saudáveis o efeito varia mais entre pessoas, de 2 até 13 mg/dL."

### 3.3 O AG é confiável?

**[TELA]** `results/figures/ag_convergencia.png`

> "Antes de olhar o que o plano manda fazer: o algoritmo genético dá sempre o mesmo resultado?
>
> Sim. Rodamos o algoritmo **5 vezes para cada pessoa**, com sorteios diferentes. As 5 chegaram ao **mesmo plano**, com diferença de no máximo 0,06 mg/dL. E ele encontra a resposta rápido: na metade das execuções, já tinha 99% da melhora na geração 67 de 200."

---

## Parte 4 – O que o plano manda fazer (≈ 2 min)

### 4.1 As mudanças

**[TELA]** `results/figures/resultados_limites.png` ou:

| Carboidrato | Proteína | Gordura | Fibra | Atividade | Última refeição |
|---|---|---|---|---|---|
| −23% | +48% | −17% | −10% | +14% | +0,6 h |

> "Agora, o que o plano manda a pessoa fazer, em média:
>
> - **23% menos carboidrato**;
> - **17% menos gordura**;
> - **48% mais proteína**;
> - **14% mais atividade física**.
>
> Essas quatro direções **fazem sentido clínico**. E batem com o que vimos lá no começo, na análise dos dados: dentro da mesma pessoa, nos dias em que ela come mais carboidrato, a glicose sobe, e nos dias em que ela se mexe mais, a glicose cai.
>
> As mudanças são parecidas nos três grupos."

### 4.2 Duas direções estranhas

> "Mas tem duas direções que **não** fazem sentido clínico, e é importante falar delas.
>
> A primeira é a **fibra**. Fibra costuma ajudar a controlar a glicose, mas o plano reduz um pouco, 10%. Numa versão anterior, sem uma penalidade para mudanças grandes, o algoritmo cortava a fibra ao mínimo. Nos nossos dados, a relação da fibra com a glicose é muito fraca, e a rede não aprendeu bem o papel dela.
>
> A segunda é o **jantar mais tarde**, cerca de meia hora. A nossa hipótese é que isso é um **artefato**, um efeito colateral do jeito que o problema foi montado. A glicose sobe nas 2 ou 3 horas depois de comer. Se a pessoa janta às 23h, parte dessa subida cai depois da meia-noite, ou seja, no dia seguinte. Como o D9 é o último dia medido, o algoritmo 'esconde' essa subida fora da conta."

**[TELA]**

| | Efeito |
|---|---|
| Plano com as 6 variáveis livres | −11,1 mg/dL |
| Plano com fibra e horário travados no hábito | −10,2 mg/dL |

> "Para saber o quanto essas duas direções pesam, rodamos o algoritmo de novo **sem deixar mexer na fibra nem no horário**. O efeito cai de 11,1 para **10,2**. Menos de 1 mg/dL.
>
> Ou seja: **quase todo o efeito vem das quatro direções que fazem sentido**."

### 4.3 A mudança se concentra no último dia *(pode cortar)*

**[TELA]**

| | D7 | D8 | D9 |
|---|---|---|---|
| Distância ao hábito | 0,25 | 0,26 | **0,43** |

> "Mais um detalhe. O plano muda o comportamento nos três dias, mas **muda bem mais no D9**, o dia que é medido. O jantar mais tarde, por exemplo, aparece quase só no D9.
>
> Isso quer dizer que o plano ainda não é uma rotina estável que a pessoa seguiria igual nos três dias. E reforça a ideia de que o jantar tarde é um artefato."

### 4.4 Um exemplo real *(pode cortar)*

**[TELA]** Gráfico do participante 001, no notebook `07_resultados`, seção 5

> "Um exemplo: o participante 001, do grupo saudável. Mantendo o hábito, a rede prevê **114** no D9, e o real foi **113**, bem perto. Com o plano, a previsão cai para **107**.
>
> O plano para ele: a proteína sobe de 91 para cerca de 135 gramas já no primeiro dia, a atividade sobe aos poucos, e no D9 o carboidrato cai de 180 para 130 gramas. Gordura e fibra ficam como estavam."

---

## Parte 5 – Quanto dá para confiar no efeito (≈ 1 min 30 s)

**[TELA]**

| Checagem | Efeito |
|---|---|
| Rede usada pelo algoritmo genético | −11,1 |
| Redes novas, treinadas do zero | −11,0 |
| Regressão linear (outro modelo) | −16,2 |

> "Um risco desse tipo de projeto é o algoritmo genético achar um plano que 'engana' a rede: algo que essa rede específica acha ótimo, mas que não é real. Fizemos duas checagens.
>
> Primeira: avaliamos o mesmo plano com **redes novas**, treinadas do zero, que o algoritmo nunca usou. O efeito foi praticamente o mesmo, **−11,0**.
>
> Segunda: avaliamos o plano com a **regressão linear**, um modelo completamente diferente. O efeito foi até **maior**, **−16,2**.
>
> Então o resultado **não é uma peculiaridade da rede**. Os dois modelos aprenderam as mesmas associações nos dados."

**[TELA]**

| Limites para cada variável | Efeito |
|---|---|
| Pela metade | −5,1 |
| **Os usados** | **−11,1** |
| 1,5 vez maiores | −16,0 |

> "Mas tem uma ressalva importante. O tamanho do efeito **depende de quanto deixamos cada variável mudar**. Com limites pela metade, o efeito cai para 5,1. Com limites 50% maiores, sobe para 16.
>
> Os limites que usamos vêm da variação que as próprias pessoas já têm de um dia para o outro. Então o jeito certo de ler o resultado é: **mudanças do tamanho das que a pessoa já faz naturalmente reduzem a glicose prevista em cerca de 11 mg/dL**."

---

## Parte 6 – Conclusões (≈ 1 min)

**[TELA]** Três conclusões:

1. A rede funciona como simulador
2. O algoritmo genético encontra planos consistentes
3. O plano reduz a glicose prevista em todos os grupos

> "Juntando tudo, são três conclusões.
>
> **Primeira: a rede funciona como simulador.** Ela erra 7,4 mg/dL, 8% melhor que o palpite 'hoje = ontem'. Empata com a regressão linear, porque com tão poucos dados o que dá para aprender é quase linear. Ela vai bem nos saudáveis e mal no diabetes tipo 2.
>
> **Segunda: o algoritmo genético encontra planos consistentes.** Ele chega sempre ao mesmo plano, encontra a resposta rápido, e o plano aponta para direções que fazem sentido clínico: menos carboidrato e gordura, mais proteína e atividade.
>
> **Terceira: o plano reduz a glicose prevista em todos os grupos.** Cerca de 11 mg/dL, 8%, nos 40 participantes. O resultado se mantém com redes novas e com outro modelo."

---

## Parte 7 – Limitações e próximos passos (≈ 1 min)

**[TELA]**

| Limitação | Próximo passo |
|---|---|
| Efeito previsto, não medido | testar com pessoas |
| Erro da rede ≈ tamanho do efeito | mais dados |
| Plano concentrado no D9, jantar tarde | exigir o mesmo plano nos 3 dias e travar o horário |
| Rede empata com a regressão linear | prever a variação em relação ao dia anterior |

*Dica: essa é a parte que mostra maturidade. Fale com calma, sem pressa de terminar.*

> "E as limitações, que são importantes.
>
> **A principal: o efeito é previsto, não medido.** Ninguém seguiu o plano. A rede aprendeu associações nos dados, e associação não é causa. Por exemplo, talvez quem come mais proteína também durma melhor, e a rede atribua à proteína um efeito que é do sono.
>
> **Segunda:** o erro da rede no D9, cerca de 10 mg/dL, é do mesmo tamanho do efeito. Por isso medimos o efeito entre duas previsões, mas isso não elimina a incerteza.
>
> **Terceira:** o plano concentra a mudança no último dia, e o jantar mais tarde provavelmente é um artefato.
>
> Os próximos passos seriam: exigir que o plano seja o mesmo nos três dias, travar o horário do jantar, testar outras formas de a rede prever, e, o mais importante, **testar o plano com pessoas de verdade**."

---

## Parte 8 – Fechamento (≈ 20 s)

**[TELA]** Uma frase: "Mudanças pequenas, do tamanho das que a pessoa já faz, reduzem a glicose prevista em cerca de 8%."

> "Para fechar: a gente construiu um simulador de glicose com uma rede neural e usou um algoritmo genético para encontrar mudanças de comportamento. O resultado é que **mudanças pequenas, do tamanho das que a pessoa já faz no dia a dia, reduzem a glicose média prevista em cerca de 11 mg/dL, ou 8%, em todos os participantes**. É uma previsão, não uma prova, mas mostra que o método funciona e aponta direções que fazem sentido.
>
> É isso. Agradeço a atenção!"

---

## Perguntas prováveis e respostas

**"Se a rede empata com a regressão linear, por que usar rede?"**
> "Ela ganha do palpite simples e funciona como simulador. Com 240 exemplos, o que dá para aprender é quase linear, então o empate é esperado. E a regressão linear virou a nossa checagem: ela confirma que o plano reduz a glicose."

**"11 mg/dL é muito ou pouco?"**
> "É cerca de 8% da glicose média. Para comparação, a diferença média entre os saudáveis e o pré-diabetes é de 16 mg/dL. Então é uma redução relevante, mas lembrando que é prevista, não medida."

**"Dá para confiar, se a rede erra 10 mg/dL?"**
> "Por isso comparamos duas previsões da mesma rede, e não a previsão com o real. O erro da rede aparece nos dois lados e se cancela em boa parte. Mas a incerteza continua, e confirmar exigiria um teste com pessoas."

**"Por que a rede vai tão mal no diabetes?"**
> "No DM2 a glicose oscila muito de um dia para o outro, e com poucos dias por pessoa fica difícil prever. Nem o palpite 'hoje = ontem' vai bem ali: erra 11,5."

**"Por que o plano manda reduzir fibra?"**
> "A redução é pequena, 10%, e quase só no último dia. Nos nossos dados, a relação da fibra com a glicose é muito fraca. Travando a fibra e o horário, o efeito cai menos de 1 mg/dL, então quase todo o efeito vem das outras variáveis."

**"Por que o jantar mais tarde?"**
> "Provavelmente é um artefato: a subida da glicose de um jantar tarde cai depois da meia-noite, e o D9 é o último dia medido. O algoritmo 'esconde' a subida fora da conta."

**"Por que o efeito é maior no pré-diabetes?"**
> "Em mg/dL, o pré-diabetes e o DM2 ficam perto, 12,7 e 11,0. Em porcentagem, o DM2 ganha menos porque parte de uma glicose bem mais alta. Os saudáveis já têm glicose baixa, então há menos espaço para cair."

**"Vocês provaram que comer menos carboidrato baixa a glicose?"**
> "Não. A gente mostrou que, nos dados, os dias com menos carboidrato tendem a ter glicose mais baixa na mesma pessoa, e que a rede aprendeu isso. Provar causa exigiria um experimento em que as pessoas seguem o plano."
