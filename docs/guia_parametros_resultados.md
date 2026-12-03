# Guia de estudo – parâmetros e resultados explicados do zero

Este guia parte do zero: não supõe que você saiba o que é rede neural, algoritmo genético, MAE ou qualquer outra sigla. Ele explica o projeto, cada termo, cada parâmetro (o que é, para que serve, como funciona e qual valor usamos) e os resultados.

Se uma palavra travar a leitura, procure no glossário (seção 2).

## 1. O projeto em uma página

O projeto usa uma rede neural para prever a glicose de uma pessoa e um algoritmo genético para achar a mudança de alimentação e atividade que mais baixaria essa glicose. O resultado principal: o plano encontrado reduz a glicose média prevista em **11,1 mg/dL (7,9%)**, e a redução aparece nos 40 participantes.

### O problema

Temos dados de 40 pessoas que usaram um sensor de glicose colado no braço por cerca de 10 dias. Elas anotaram o que comeram, e um relógio mediu a atividade física. A pergunta é: **se essa pessoa mudasse um pouco o que come e o quanto se mexe, quanto a glicose dela cairia?**

### A ideia em duas peças

1. **A RNA (rede neural) é o simulador.** Ela aprende com os dados a responder: "com esse comportamento hoje, qual vai ser a glicose média do dia?". É como uma calculadora treinada com exemplos.
2. **O AG (algoritmo genético) é o recomendador.** Ele testa milhares de planos de comportamento, pergunta à RNA qual seria a glicose com cada um e vai ficando com os melhores, até achar o plano com a menor glicose prevista.

```
 dados das pessoas ──► RNA aprende a prever a glicose ──► AG testa planos usando a RNA ──► melhor plano
                          (o simulador)                      (o recomendador)               + efeito previsto
```

O AG não sabe nada de biologia. Ele só confia no que a RNA diz. Por isso a qualidade da RNA importa tanto.

### Os dias D1 a D9

Cada participante tem 9 dias seguidos de dados bons, numerados de D1 a D9:

- **D1 a D6:** o que a pessoa realmente fez. Servem para calcular o **hábito** dela (a média do que ela costuma comer e se mexer).
- **D7, D8 e D9:** os dias do plano. O AG escolhe o comportamento desses três dias.
- **D9:** o dia que conta. O objetivo é a menor glicose média prevista no D9.

O **efeito** do plano é a diferença entre duas previsões: a glicose do D9 se a pessoa seguir o plano, menos a glicose do D9 se ela mantiver o hábito. Número negativo significa que a glicose caiu.

### Onde está cada coisa

| Etapa | Notebook | O que faz |
|---|---|---|
| Olhar os dados | `01_eda` | entende os dados e decide quem e o que usar |
| Preparar os dados | `02_preprocessamento` | transforma os dados minuto a minuto em uma linha por dia |
| Treinar a RNA | `03_rna` | treina e testa a rede e escolhe os parâmetros dela |
| RNA por dentro | `04_backprop` | a mesma rede escrita à mão, para mostrar como ela aprende |
| Rodar o AG | `05_ag` | acha o plano de cada participante |
| Avaliar | `06_avaliacao` | mede o efeito e testa o quanto confiar nele |
| Resumo | `07_resultados` | junta tudo, com gráficos e conclusões |

Os valores dos parâmetros ficam no código: `src/rna.py` e `src/dados.py` (RNA) e `src/ag.py` (AG).

## 2. Glossário: cada sigla e cada termo

### Saúde e glicose

| Termo | O que significa |
|---|---|
| Glicose | O açúcar no sangue, a energia do corpo. Sobe depois de comer, principalmente carboidrato. |
| mg/dL | Miligramas por decilitro: a unidade da glicose. Em jejum, uma pessoa saudável fica perto de 70 a 100 mg/dL. |
| Glicose média do dia | A média de todas as medições de um dia. É o número que a rede prevê. |
| Pico | O valor mais alto da glicose no dia. |
| % > 140 | A porcentagem do tempo do dia em que a glicose ficou acima de 140 mg/dL, um valor considerado alto. |
| CGM | *Continuous Glucose Monitor*, monitor contínuo de glicose: um sensor colado no braço que mede a glicose a cada poucos minutos. |
| Dexcom e Libre | As duas marcas de sensor do estudo. O projeto usa o Dexcom, que mede a cada 5 minutos (o Libre mede a cada 15). |
| Fitbit | O relógio que mediu a atividade física (calorias gastas, batimentos). |
| DM2 | Diabetes mellitus tipo 2: o corpo não consegue controlar bem a glicose, que fica alta. |
| Pré-diabetes | Glicose acima do normal, mas ainda abaixo do diabetes. |
| Saudável | Glicose normal. |
| HbA1c | Hemoglobina glicada: um exame de sangue que mostra a média da glicose dos últimos 2 a 3 meses, em %. Abaixo de 5,7% é saudável, de 5,7% a 6,4% é pré-diabetes e a partir de 6,5% é DM2. Os grupos do projeto foram definidos assim. |
| ADA | *American Diabetes Association*. Os cortes de HbA1c acima são dela. |
| IMC | Índice de massa corporal: peso dividido pela altura ao quadrado. |
| Glicemia de jejum | A glicose medida de manhã, antes de comer. |
| Macronutrientes | Carboidrato, proteína e gordura, os nutrientes que dão energia, medidos em gramas. |
| Fibra | Parte dos vegetais que o corpo não digere. Costuma ajudar a controlar a glicose. |
| kcal | Quilocalorias: a unidade de energia (da comida ou gasta na atividade). |

### Inteligência artificial

| Termo | O que significa |
|---|---|
| IA | Inteligência artificial: programas que aprendem ou resolvem problemas de um jeito que parece inteligente. |
| RNA | Rede neural artificial: um modelo matemático inspirado (de longe) nos neurônios do cérebro, que aprende a prever um número a partir de exemplos. Explicada na seção 4. |
| MLP | *Multilayer Perceptron*, perceptron de múltiplas camadas: o tipo de RNA usado aqui, com camadas de neurônios ligadas em sequência. |
| `MLPRegressor` | A RNA pronta da biblioteca scikit-learn. "Regressor" porque prevê um número, e não uma categoria. |
| AG | Algoritmo genético: um método de busca inspirado na evolução das espécies. Explicado na seção 6. |
| Modelo | Qualquer "máquina de prever": recebe entradas e devolve uma previsão. A RNA e a regressão linear são modelos. |
| Entrada | O que o modelo recebe para fazer a previsão (por exemplo, quanto carboidrato a pessoa comeu). |
| Alvo | O que o modelo tenta prever. Aqui, a glicose média do dia. |
| Treino | A fase em que o modelo vê exemplos com a resposta certa e se ajusta para errar menos. |
| Teste | A fase em que o modelo prevê exemplos que nunca viu, para medir o erro de verdade. |
| Overfitting (sobreajuste) | Quando o modelo decora o treino em vez de aprender o padrão. Vai bem no treino e mal no teste. |
| Peso | Os números internos da RNA, que ela ajusta sozinha no treino. São eles que guardam o que ela aprendeu. |
| Parâmetro (hiperparâmetro) | Uma configuração que **nós** escolhemos antes de treinar ou rodar: tamanho da rede, tamanho da população do AG etc. Diferente dos pesos, que o modelo aprende. Em aprendizado de máquina, o nome técnico é "hiperparâmetro". |
| Semente (*seed*) | Um número que fixa o sorteio aleatório do computador. Com a mesma semente, o resultado sai igual toda vez. O projeto usa as sementes 0, 1, 2, 3 e 4. |
| Regressão linear | Um modelo simples que prevê com uma soma: cada entrada vezes um peso, mais uma constante. Serve de comparação. |
| Persistência | O palpite mais simples possível: "a glicose de hoje vai ser igual à de ontem". Serve de comparação. |
| Baseline | Um modelo simples usado como régua. Se a RNA não bate o baseline, ela não serve para nada. |
| scikit-learn, numpy, pandas | Bibliotecas de Python: o scikit-learn tem modelos prontos, o numpy faz contas com matrizes e o pandas trabalha com tabelas. |
| Notebook | Arquivo `.ipynb` que mistura código, resultados e texto. |

### Medidas de erro

| Termo | O que significa |
|---|---|
| Erro | Previsto menos real. Se a rede previu 120 e a glicose foi 110, errou 10 mg/dL. |
| MAE | *Mean Absolute Error*, erro médio absoluto: a média dos erros sem o sinal. "MAE de 7,40 mg/dL" quer dizer que a rede erra, em média, 7,40 mg/dL para mais ou para menos. Quanto menor, melhor. É a medida principal do projeto. |
| RMSE | *Root Mean Squared Error*, raiz do erro quadrático médio. Parecido com o MAE, mas pune mais os erros grandes. |
| Viés | A média dos erros **com** sinal. Mostra se o modelo tende a prever para cima (positivo) ou para baixo (negativo). |
| Desvio padrão (dp) | O quanto os valores se espalham em torno da média. Desvio pequeno quer dizer valores parecidos entre si. |
| Correlação | Um número de −1 a 1 que diz se duas coisas sobem juntas (positivo), em sentidos opostos (negativo) ou não têm relação (perto de 0). |
| Percentil | O percentil 1 é o valor abaixo do qual ficam 1% dos dados; o percentil 99, o valor abaixo do qual ficam 99%. Servem para deixar de fora os casos extremos. |

### Termos do projeto

| Termo | O que significa |
|---|---|
| EDA | *Exploratory Data Analysis*, análise exploratória de dados: a primeira olhada nos dados (notebook `01_eda`). |
| CGMacros | O nome do conjunto de dados (*dataset*) usado. |
| D1 a D9 | Os 9 dias de cada participante (seção 1). |
| Hábito | A média de D1 a D6 de cada variável de comportamento: o que a pessoa costuma fazer. |
| Plano | O comportamento que o AG propõe para D7, D8 e D9. |
| Cenário habitual | A glicose do D9 prevista se a pessoa mantiver o hábito. |
| Cenário recomendado | A glicose do D9 prevista se a pessoa seguir o plano. |
| Efeito | Recomendado menos habitual. Negativo é redução. |
| Encadear | Usar a previsão de um dia como entrada do dia seguinte: o D7 previsto entra para prever o D8, e assim por diante. |
| Participante (pid) | Uma pessoa do estudo. `pid` é o número dela (001, 002…). |
| Decisão 001, 002… | Documentos em `docs/decisoes/` que explicam cada escolha do projeto e o porquê. |

## 3. Os dados

O dataset **CGMacros** tem 45 participantes, cada um acompanhado por cerca de 10 dias, com uma linha por minuto. Depois da limpeza, ficaram **40**:

- 3 saíram na EDA (007, 018 e 026) por falhas no arquivo ou no sensor no meio do período;
- 2 saíram antes da RNA (016 e 019) porque tinham valores de fibra impossíveis (decisão 001).

Os 40 se dividem em **13 saudáveis, 13 pré-diabetes e 14 DM2**.

Os dados minuto a minuto viraram **uma linha por dia**. Cada linha usada para treinar a rede é um **exemplo**: as entradas daquele dia e a resposta certa (a glicose média do dia). São **240 exemplos** (6 por participante).

### O que a rede recebe: 14 entradas

| Grupo | Entradas | Quantas |
|---|---|---|
| Glicose dos dias anteriores | glicose média de ontem, de anteontem e de 3 dias atrás | 3 |
| Comportamento do dia | carboidrato (g), proteína (g), gordura (g), fibra (g), atividade (kcal gastas no dia) e horário da última refeição (em horas, 21,4 = 21h24) | 6 |
| Dados do participante | idade, sexo, IMC, HbA1c e glicemia de jejum | 5 |

A saída é **um número**: a glicose média do dia, em mg/dL.

As 6 variáveis de comportamento são as que o AG vai mexer. Os dados do participante estão lá porque, como mostrou a EDA, cerca de 90% da diferença de glicose entre os dias vem de **quem** é a pessoa. Sem saber quem é, a rede misturaria pessoas diferentes e poderia aprender relações erradas.

## 4. A RNA explicada do zero

### 4.1 O neurônio

Um neurônio artificial é uma conta pequena:

1. pega as entradas (por exemplo, carboidrato = 200, proteína = 90…);
2. multiplica cada uma por um **peso** e soma tudo, mais uma constante (o **viés**);
3. passa o resultado por uma **função de ativação**.

A função de ativação usada aqui é a **ReLU**: se o resultado for negativo, vira 0; se for positivo, fica como está. Parece bobo, mas é isso que permite à rede aprender curvas, e não só retas. Sem ela, a rede inteira seria só uma soma ponderada, igual à regressão linear.

### 4.2 As camadas

A rede do projeto tem três partes:

```
 14 entradas  ──►  camada oculta (8 ou 16 neurônios, ReLU)  ──►  1 saída: glicose média do dia
```

- **Camada de entrada:** só recebe as 14 entradas.
- **Camada oculta:** 8 ou 16 neurônios. Cada um recebe todas as entradas e faz a conta da seção 4.1. "Oculta" porque não vemos o que ela produz; é um passo intermediário.
- **Camada de saída:** um neurônio sem ReLU, que soma os resultados da camada oculta (cada um com seu peso) e devolve a glicose prevista.

### 4.3 Como a rede aprende (treino)

No começo, os pesos são sorteados, e a rede chuta qualquer coisa. O treino repete este ciclo muitas vezes:

1. a rede faz a previsão de todos os exemplos de treino (o **passo para a frente**);
2. calcula o quanto errou (a **perda**);
3. descobre, para cada peso, em que direção mexer para errar menos (o **backpropagation**, ou retropropagação: o erro volta da saída para a entrada, e cada peso recebe sua "parte da culpa");
4. mexe um pouco em cada peso nessa direção (o **otimizador** decide quanto).

O notebook `04_backprop` faz exatamente isso à mão, com numpy, e mostra que dá o mesmo resultado que o `MLPRegressor` pronto (7,41 contra 7,40 mg/dL de erro).

### 4.4 Normalização (padronização)

As entradas têm escalas muito diferentes: atividade fica perto de 3000 kcal, e fibra, perto de 7 g. Se a rede recebesse os valores crus, a atividade "gritaria" mais alto só por ter números maiores. Por isso, antes de entrar na rede, cada entrada é **padronizada**: subtrai-se a média e divide-se pelo desvio padrão, e todas passam a ficar em torno de 0, com espalhamento parecido. O alvo (a glicose) também é padronizado durante o treino, e a previsão é convertida de volta para mg/dL no final.

Um detalhe importante: a média e o desvio são calculados **só com os dados de treino**. Usar os dados de teste seria deixar a rede espiar a prova.

### 4.5 Como o erro é medido de forma honesta (validação)

Se a rede fosse testada com dias de uma pessoa que ela já viu no treino, ela acertaria só por "reconhecer" a pessoa, e o erro pareceria menor do que é. Por isso a validação é **um participante de fora por vez** (`LeaveOneGroupOut`):

1. tira o participante 001; treina a rede com os outros 39; prevê os dias do 001;
2. tira o 002; treina com os outros 39; prevê os dias do 002;
3. … repete para os 40.

No fim, cada participante foi previsto por uma rede que **nunca viu os dados dele**. É também essa rede, treinada sem a pessoa, que o AG usa para recomendar o plano dela.

### 4.6 Os dois modelos de comparação (baselines)

- **Persistência:** "hoje = ontem". Se a RNA não bater isso, não serve.
- **Regressão linear:** uma soma ponderada simples, com as mesmas 14 entradas. Mostra se a rede aprende algo que um modelo simples não aprende.

## 5. Parâmetros da RNA

Os valores ficam em `src/rna.py` e `src/dados.py`. Foram escolhidos no notebook `03_rna`.

### 5.1 Tabela resumo

| Parâmetro | Valor usado | Em uma frase |
|---|---|---|
| Neurônios na camada oculta (`hidden_layer_sizes`) | 8 ou 16, escolhido pela busca | o "tamanho do cérebro" da rede |
| Função de ativação (`activation`) | ReLU | o que cada neurônio faz com a soma: zera negativos |
| Otimizador (`solver`) | lbfgs | o método que ajusta os pesos no treino |
| Regularização (`alpha`) | 10 | o quanto a rede é punida por pesos grandes, para não decorar |
| Máximo de iterações (`max_iter`) | 2000 | quantas rodadas de ajuste, no máximo |
| Sementes / redes no conjunto (`SEMENTES`) | 5 (0 a 4) | quantas redes são treinadas e tiram média |
| Dias anteriores (`N_ANTERIORES`) | 3 | quantos dias de glicose passada a rede recebe |
| Medida de glicose dos dias anteriores (`ENTRADA_GLICOSE`) | só a média | a rede recebe só a média de cada dia anterior |
| Normalização | `StandardScaler`, só com o treino | coloca todas as entradas na mesma escala |
| Validação | `LeaveOneGroupOut` (1 participante de fora por vez) | mede o erro em pessoas que a rede nunca viu |
| Busca dos parâmetros | `GroupKFold` interno de 5 grupos | escolhe neurônios e alpha sem olhar o participante de teste |

### 5.2 Cada parâmetro em detalhe

**Neurônios na camada oculta: 8 ou 16**
- *O que é:* quantos neurônios a camada do meio tem.
- *Para que serve:* mais neurônios permitem aprender relações mais complicadas.
- *Como funciona:* cada neurônio é uma soma ponderada das 14 entradas, seguida de ReLU. Com 8 neurônios, a rede tem 14 × 8 + 8 + 8 + 1 = 129 pesos para ajustar.
- *Por que esse valor:* temos só 240 exemplos. Uma rede grande decoraria os exemplos (overfitting). A busca testou 8 e 16, e os dois ficaram quase empatados.

**Função de ativação: ReLU**
- *O que é:* a regra que transforma a soma de cada neurônio: max(0, soma).
- *Para que serve:* dá à rede a capacidade de aprender curvas. Sem ela, a rede seria linear.
- *Por que esse valor:* é a escolha padrão em redes modernas, simples e rápida.

**Otimizador: lbfgs**
- *O que é:* o algoritmo que decide como mexer nos pesos a cada rodada do treino.
- *Para que serve:* levar os pesos até onde o erro é mínimo.
- *Como funciona:* além de olhar para que lado o erro cai (o gradiente), o lbfgs estima a "curvatura" do erro, o que deixa os passos mais certeiros. O outro otimizador comum, o **Adam**, anda em passinhos que se adaptam aos gradientes recentes e é melhor para muitos dados.
- *Por que esse valor:* o lbfgs funciona bem com poucos dados. A configuração inicial com Adam errou mais (seção 8.2).

**Regularização: alpha = 10**
- *O que é:* uma multa na perda, proporcional ao tamanho dos pesos. A rede passa a minimizar "erro + alpha × tamanho dos pesos".
- *Para que serve:* evitar que a rede decore o treino. Pesos menores deixam a rede mais "lisa" e mais cuidadosa.
- *Como funciona:* quanto maior o alpha, mais forte a multa e mais simples a rede fica.
- *Por que esse valor:* a busca testou 1, 3, 10 e 30 e escolheu **10 em todas as rodadas**. É uma regularização forte, o que mostra que, com poucos dados, a rede precisa ser contida. Um efeito disso: a rede fica quase linear.

**Máximo de iterações: 2000**
- *O que é:* o número máximo de rodadas de ajuste dos pesos.
- *Para que serve:* garantir que o treino termine. O lbfgs costuma parar antes, quando o erro para de cair.

**Conjunto de 5 redes (sementes 0 a 4)**
- *O que é:* em vez de uma rede, treinamos 5 iguais, cada uma com uma semente diferente (pesos iniciais sorteados de jeitos diferentes). A previsão final é a **média das 5**.
- *Para que serve:* uma rede sozinha pode ter dado sorte ou azar no sorteio inicial. A média é mais estável.
- *Resultado:* as 5 redes concordam muito (o erro varia só 0,02 a 0,03 mg/dL entre elas).

**Dias anteriores: 3**
- *O que é:* quantos dias de glicose passada entram como entrada.
- *Para que serve:* a glicose de ontem é a melhor pista para a de hoje, e o histórico diz quem é a pessoa.
- *Como foi escolhido:* testamos 2 e 3 dias. Com 3, a rede errou menos, principalmente ao encadear D7 → D8 → D9 (10,13 contra 10,76 mg/dL). Decisão 012.

**Só a média da glicose dos dias anteriores**
- *O que é:* poderíamos dar à rede média, desvio, pico e % > 140 de cada dia anterior. Damos só a média.
- *Por que:* ao encadear os dias, a rede prevê só a média. Se precisasse do pico de ontem, não teria como, porque o pico de D7 não é previsto. Testamos com as quatro medidas e o erro ficou até um pouco maior (7,63 × 7,40). Decisão 011.

**Validação e busca aninhada**
- *O que é:* para escolher neurônios e alpha sem roubar, a busca acontece **dentro** de cada rodada da validação, só com os 39 participantes de treino.
- *Como funciona:* em cada rodada, os 39 são divididos em 5 grupos de pessoas (`GroupKFold`); cada combinação da grade (2 tamanhos × 4 alphas = 8) é testada nesses grupos; a melhor é usada para treinar as 5 redes, que então preveem o participante de fora.
- *Para que serve:* garantir que o participante de teste nunca influencie a escolha dos parâmetros. Se influenciasse, o erro medido sairia otimista.

## 6. O AG explicado do zero

### 6.1 A ideia: evolução

Na natureza, os indivíduos mais adaptados sobrevivem e têm filhos, os filhos misturam características dos pais, às vezes surge uma mutação, e a população melhora com as gerações. O AG copia isso para resolver um problema de busca:

| Na natureza | No AG do projeto |
|---|---|
| Indivíduo | um plano de comportamento para D7, D8 e D9 |
| Genes | os 18 números do plano |
| População | 100 planos ao mesmo tempo |
| Adaptação (*fitness*) | quão boa é a glicose prevista para o plano |
| Seleção natural | os planos melhores têm mais chance de virar pais |
| Reprodução (cruzamento) | um plano filho mistura dois planos pais |
| Mutação | uma mudança pequena e aleatória em um gene |
| Geração | uma rodada completa de seleção, cruzamento e mutação |

### 6.2 O indivíduo: 18 genes

Cada plano tem 6 variáveis × 3 dias = **18 números**:

```
       carbo  proteína  gordura  fibra  atividade  última refeição
 D7  [ 179     133        63      7.5    3226       21.4 ]
 D8  [ 180     135        63      7.5    3244       21.4 ]
 D9  [ 126     123        63      7.4    3485       22.6 ]
```

(Esse é o plano real do participante 001.)

### 6.3 A fitness: a nota de cada plano

A fitness é o número que diz quão bom é o plano. O AG quer o **menor** valor:

```
fitness = glicose do D9 prevista pela RNA + 10 × distância ao hábito
```

- **Glicose do D9 prevista:** o simulador pega a glicose real de D4, D5 e D6, o comportamento do D7 do plano e prevê o D7. Depois usa o D7 previsto para prever o D8, e os dois para prever o D9 (encadeamento).
- **Distância ao hábito:** quanto o plano se afasta do que a pessoa costuma fazer. Vale 0 se o plano for igual ao hábito e cerca de 0,5 se todos os genes estiverem no limite. É a **penalidade**: mudar custa.

Sem a penalidade, o AG mandava quase tudo para os extremos, porque para a rede "mais mudança = menos glicose". Com ela, só vale mudar se o ganho previsto pagar o custo.

### 6.4 O ciclo do AG

1. **População inicial:** 99 planos sorteados dentro dos limites, mais o próprio hábito ("não mudar nada").
2. **Avaliação:** calcula a fitness de cada plano (a RNA prevê o D9 de todos de uma vez).
3. **Elitismo:** os 2 melhores passam direto para a próxima geração, sem mudança.
4. **Seleção por torneio:** para escolher cada pai, sorteiam-se 3 planos e vence o de menor fitness.
5. **Cruzamento:** dois pais geram um filho que fica "entre" eles.
6. **Mutação:** alguns genes do filho levam um empurrãozinho aleatório.
7. **Corte nos limites:** se um gene saiu do limite, volta para a borda.
8. Repete do passo 2, por **200 gerações**. No fim, o melhor plano encontrado é a recomendação.

## 7. Parâmetros do AG

Os valores ficam em `src/ag.py`, linhas 36 a 64, e aparecem impressos na primeira célula de código do notebook `05_ag`.

### 7.1 Tabela resumo

| Parâmetro | Nome no código | Valor | Em uma frase |
|---|---|---|---|
| Número de genes | `N_GENES` | 18 | 6 variáveis × 3 dias |
| Tamanho da população | `POPULACAO` | 100 | quantos planos existem ao mesmo tempo |
| Número de gerações | `GERACOES` | 200 | quantas rodadas de evolução |
| Tamanho do torneio | `TORNEIO` | 3 | quantos planos disputam cada vaga de pai |
| Elitismo | `ELITE` | 2 | quantos melhores passam intactos |
| Probabilidade de cruzamento | `P_CRUZAMENTO` | 0,8 | chance de o filho misturar dois pais |
| Probabilidade de mutação | `P_MUTACAO` | 0,1 por gene | chance de cada gene sofrer mutação |
| Desvio da mutação | `SIGMA_MUTACAO` | 0,10 | tamanho do empurrão: 10% da largura do limite |
| Limites (X) | `X_PCT`, `X_HORAS` | ver 7.2 | o quanto cada variável pode se afastar do hábito |
| Faixa observada | `PERCENTIS` | percentis 1 e 99 | não deixa o plano sair do que já se viu nos dados |
| Peso da penalidade | `PESO_DISTANCIA` | 10 mg/dL | o "preço" de se afastar do hábito |
| Incluir o hábito | `INCLUIR_HABITO` | sim | o hábito entra na população inicial |
| Execuções | `SEMENTES` | 5 por participante | o AG roda 5 vezes, com sementes diferentes |

### 7.2 Cada parâmetro em detalhe

**Genes: 18 números reais**
- *O que é:* cada gene é o valor de uma variável num dia (por exemplo, "carboidrato no D8").
- *Por que reais:* as variáveis são contínuas (gramas, kcal, horas). Não faz sentido codificar em 0 e 1.
- *Por que 3 dias e não só o D9:* a glicose de um dia influencia o seguinte, então o comportamento de D7 e D8 também afeta o D9.

**Tamanho da população: 100**
- *O que é:* quantos planos o AG mantém em cada geração.
- *Para que serve:* uma população grande explora mais possibilidades ao mesmo tempo, mas custa mais contas.
- *Teste:* com só 30, o resultado foi o mesmo. 100 dá folga e ainda é rápido.

**Número de gerações: 200**
- *O que é:* quantas vezes o ciclo de seleção, cruzamento e mutação se repete.
- *Para que serve:* dar tempo para a população melhorar.
- *Teste:* o AG chega a 99% da melhora final na geração 67 (mediana) e, no pior caso, na 149. Com 100 gerações, o efeito fica a 0,05 mg/dL do de 200. Então 200 sobra.

**Torneio de 3**
- *O que é:* para escolher um pai, sorteiam-se 3 planos e o de menor fitness vence.
- *Para que serve:* dar mais chance aos bons sem eliminar os outros de cara. Um plano ruim ainda pode ser pai se cair num torneio com planos piores, o que mantém a variedade.
- *Como funciona:* quanto maior o torneio, mais "exigente" a seleção. 3 é um meio-termo comum.
- *Vantagem:* só importa a ordem dos planos (quem é melhor que quem), não o tamanho da diferença. Funciona mesmo quando as fitness diferem por décimos de mg/dL.

**Elitismo: 2**
- *O que é:* os 2 melhores planos de cada geração passam para a seguinte sem mudança.
- *Para que serve:* garantir que o melhor plano encontrado nunca se perca por azar no cruzamento ou na mutação.
- *Consequência:* como o hábito está na população inicial e o melhor nunca se perde, **o plano final nunca é previsto pior que o hábito**.

**Cruzamento aritmético, probabilidade 0,8**
- *O que é:* o filho é uma mistura dos pais: filho = a × pai1 + (1 − a) × pai2, com *a* sorteado entre 0 e 1.
- *Exemplo:* pai1 tem 150 g de carboidrato, pai2 tem 200 g e *a* = 0,4. O filho fica com 0,4 × 150 + 0,6 × 200 = 180 g.
- *Para que serve:* combinar planos bons para achar planos ainda melhores "entre" eles.
- *0,8:* em 80% das vezes o filho é uma mistura; nos outros 20%, é uma cópia do pai1 (que ainda pode sofrer mutação).

**Mutação gaussiana: probabilidade 0,1 por gene, desvio 0,10**
- *O que é:* cada gene do filho tem 10% de chance de levar um empurrão aleatório. O empurrão segue uma curva normal (gaussiana): quase sempre pequeno, às vezes maior.
- *Desvio 0,10:* o tamanho típico do empurrão é 10% da largura do limite daquele gene. Se o carboidrato pode ir de 126 a 234 g (108 g de largura), o empurrão típico é de cerca de 11 g.
- *Para que serve:* criar novidade. Sem mutação, a população só misturaria o que já tem e poderia empacar.
- *Teste:* com mutação de 0,3, o efeito foi o mesmo.

**Limites: ±X do hábito ∩ faixa observada ∩ limite físico**

Cada gene só pode variar dentro da **interseção** (∩ quer dizer "a parte comum") de três faixas:

1. **±X do hábito:** o quanto a variável pode se afastar do que a pessoa costuma fazer.

   | Variável | X |
   |---|---|
   | Carboidrato | ±30% |
   | Proteína | ±50% |
   | Gordura | ±40% |
   | Fibra | ±60% |
   | Atividade | ±15% |
   | Horário da última refeição | ±1,2 h |

   Os X vêm da variação de um dia para o outro que as próprias pessoas já têm (percentis 10 a 90). A ideia é propor mudanças do tamanho das que a pessoa já faz naturalmente.
2. **Faixa observada (percentis 1 e 99):** o valor precisa estar dentro do que se viu nos outros 39 participantes. A rede não sabe prever bem valores que nunca viu.
3. **Limite físico:** nada negativo, e horário entre 0 e 24 h.

*Exemplo do participante 001:* hábito de 179,8 g de carboidrato. ±30% dá 125,9 a 233,8 g. A faixa observada é 92 a 470 g, que não corta nada. O limite final é 125,9 a 233,8 g.

**Peso da penalidade: 10 mg/dL**
- *O que é:* quanto a fitness cobra por se afastar do hábito.
- *Como funciona:* levar todos os genes até o limite dá distância ≈ 0,5, que custa 10 × 0,5 = 5 mg/dL. Então o AG só muda uma variável se a rede prever uma queda de glicose maior que o custo da mudança.
- *Para que serve:* gerar planos mais realistas, mais perto do que a pessoa já faz.
- *Teste (seção 9.4):* peso 0 dá efeito de −12,0 com 97% dos genes no limite; peso 10, −11,1 com 61%; peso 20, −9,6 com 40%. O 10 foi escolhido como meio-termo.

**Incluir o hábito na população inicial: sim**
- *Para que serve:* o AG começa sabendo a opção "não mudar nada". Junto com o elitismo, isso garante que ele nunca termine pior que o hábito.

**5 execuções por participante (sementes 0 a 4)**
- *O que é:* o AG tem sorteios (população inicial, torneios, mutações). Rodando com 5 sementes, vemos se o resultado depende da sorte.
- *Resultado:* as 5 execuções chegam ao mesmo plano (o D9 previsto varia no máximo 0,06 mg/dL). São 200 execuções no total (40 × 5), em cerca de 25 segundos.

## 8. Resultados da RNA

### 8.1 O número principal

| Modelo | MAE (mg/dL) | RMSE (mg/dL) |
|---|---|---|
| Persistência ("hoje = ontem") | 8,04 | 11,46 |
| **Regressão linear** | **7,34** | **10,59** |
| RNA (`MLPRegressor`) | 7,40 | 10,94 |
| RNA em numpy (`04_backprop`) | 7,41 | 10,96 |

*Como ler:* a RNA erra, em média, 7,40 mg/dL ao prever a glicose média do dia seguinte. Isso é **8% a menos** que a persistência (8,04), então a rede aprende algo útil. Mas ela **empata com a regressão linear** (7,34). Com só 240 exemplos e o alpha forte, o que a rede aprende é quase uma soma ponderada, que é justamente o que a regressão linear faz.

A rede escrita à mão (`04_backprop`) erra 7,41, praticamente o mesmo. Isso mostra que entendemos o que acontece dentro do `MLPRegressor`.

### 8.2 A configuração inicial não funcionou

A primeira tentativa (16 neurônios, Adam, alpha = 0,01, parada antecipada) errou 8,43 mg/dL com 3 dias, **igual à persistência**. Com poucos dados, a parada antecipada separava só umas 27 linhas para decidir quando parar, e a regularização fraca deixava a rede decorar. A busca de parâmetros (seção 5.2) baixou o erro para 7,40.

### 8.3 Por grupo clínico

| Grupo | Persistência | Regressão linear | RNA |
|---|---|---|---|
| Saudável | 5,82 | 4,21 | **4,14** |
| Pré-diabetes | 6,53 | 6,17 | **6,13** |
| DM2 | 11,49 | **11,34** | 11,61 |
| Todos | 8,04 | **7,34** | 7,40 |

*Como ler:* a rede acerta melhor nos saudáveis (erra 4 mg/dL) e pior no DM2 (quase 12 mg/dL). No DM2 a glicose varia muito de um dia para o outro, e ali a rede **não bate nem a persistência**. A RNA erra menos que a persistência em **28 dos 40** participantes.

### 8.4 Encadeando até o D9

O AG não precisa só do dia seguinte: ele prevê D7, usa a previsão para prever D8 e depois D9. Cada passo acumula erro. Encadeando com o comportamento real, a rede erra o D9 em **10,13 mg/dL** (com 2 dias anteriores, 10,76). É esse erro, de cerca de 10 mg/dL, que importa para o AG.

## 9. Resultados do AG e da avaliação

### 9.1 Como o efeito é medido (e por que assim)

```
efeito = D9 previsto com o plano − D9 previsto com o hábito     (a mesma rede nas duas)
```

Por que não comparar o plano com a glicose real do D9? Porque a rede erra o D9 em cerca de 10 mg/dL, o mesmo tamanho do efeito. A comparação misturaria o efeito do plano com o erro da rede. Comparando duas previsões da **mesma** rede, boa parte do erro aparece dos dois lados e se cancela.

E o hábito é uma boa comparação? Sim: prevendo o D9 com o hábito, a rede erra 10,20 mg/dL; com o comportamento real de D7 a D9, erra 10,13. As duas previsões diferem só 2,2 mg/dL em média. O hábito resume bem o que a pessoa fez.

### 9.2 O efeito por grupo

| | Saudável | Pré-diabetes | DM2 | Todos |
|---|---|---|---|---|
| Participantes | 13 | 13 | 14 | 40 |
| D9 real (mg/dL) | 121,1 | 137,7 | 164,5 | 141,7 |
| D9 previsto com o hábito | 122,3 | 135,8 | 169,3 | 143,2 |
| D9 previsto com o plano | 112,7 | 123,1 | 158,3 | 132,1 |
| **Efeito (mg/dL)** | **−9,6** | **−12,7** | **−11,0** | **−11,1** |
| Efeito (%) | −7,7% | −9,4% | −6,7% | −7,9% |
| Com redução prevista | 13 de 13 | 13 de 13 | 14 de 14 | 40 de 40 |

*Como ler:* com o plano, a glicose média prevista do D9 cai **11,1 mg/dL (7,9%)** em média, e cai **em todos os 40 participantes**. O pré-diabetes tem a maior queda (−12,7, ou −9,4%). O DM2 tem a menor queda em porcentagem (−6,7%), porque parte de uma glicose mais alta.

Repare também que o "D9 previsto com o hábito" fica perto do "D9 real" em todos os grupos: a rede está bem calibrada.

### 9.3 O que o plano muda

Mudança média em relação ao hábito, de D7 a D9:

| | Carboidrato | Proteína | Gordura | Fibra | Atividade | Última refeição |
|---|---|---|---|---|---|---|
| Todos | −23% | +48% | −17% | −10% | +14% | +0,6 h |

E onde cada variável termina em relação aos limites:

| Variável | No limite de baixo | No meio | No limite de cima |
|---|---|---|---|
| Carboidrato | 74% | 24% | 2% |
| Proteína | 0% | 6% | 94% |
| Gordura | 41% | 59% | 0% |
| Fibra | 15% | 85% | 0% |
| Atividade | 0% | 8% | 92% |
| Última refeição | 2% | 52% | 45% |

*Como ler:*

- **Menos carboidrato, menos gordura, mais proteína e mais atividade.** Essas direções fazem sentido clínico e batem com o que a EDA mostrou (dentro da mesma pessoa, mais carboidrato sobe a glicose e mais atividade a reduz).
- **Fibra quase não muda.** Sem a penalidade, o AG cortava a fibra ao mínimo, o que não faz sentido clínico. A relação da fibra com a glicose nesses dados é fraca, e com a penalidade não compensa mexer nela.
- **Jantar mais tarde (+0,6 h).** Também não faz sentido clínico, e provavelmente é um **artefato** (um efeito colateral do método, não algo real): a glicose sobe nas 2 a 3 horas depois de comer. Um jantar às 23h joga parte dessa subida para depois da meia-noite, ou seja, para o dia seguinte. Como o D9 é o último dia medido, o AG "esconde" a subida fora da conta.
- **61% dos genes terminam num limite** (sem a penalidade, 97%).
- **A mudança se concentra no D9:** a distância ao hábito é 0,43 no D9, contra 0,25 no D7 e 0,26 no D8. O AG gasta a "verba de mudança" no dia que é medido. O plano ainda não é uma rotina estável para os três dias.

### 9.4 O quanto confiar no efeito (checagens)

| Checagem | Efeito | O que mostra |
|---|---|---|
| A RNA usada pelo AG | −11,1 | o resultado principal |
| As 5 execuções do AG | variação de no máximo 0,06 | o resultado não depende da sorte do AG |
| As 5 redes do conjunto, uma a uma | −11,0 a −11,2 | as redes concordam; todas preveem redução nos 40 |
| Redes novas, com outras sementes | −11,0 | o plano não "enganou" só a rede que o AG usou (checagem fraca: mesmos dados) |
| Regressão linear avaliando o mesmo plano | −16,2 | um modelo diferente prevê um efeito ainda maior; o efeito não vem de uma curva estranha da rede |
| Fibra e horário travados no hábito | −10,2 | as duas direções estranhas respondem por só 0,9 mg/dL do efeito |

### 9.5 O quanto o efeito depende dos parâmetros (sensibilidade)

| Cenário | Efeito (mg/dL) | Distância ao hábito | Genes no limite |
|---|---|---|---|
| X pela metade (× 0,5) | −5,1 | 0,23 | 43% |
| **Usado: X × 1, peso 10** | **−11,1** | **0,31** | **61%** |
| X × 1,5 | −16,0 | 0,35 | 68% |
| Peso 0 (sem penalidade) | −12,0 | 0,50 | 97% |
| Peso 5 | −11,8 | 0,41 | 79% |
| Peso 20 | −9,6 | 0,21 | 40% |
| Sem AG: cada gene no limite que a rede indica | −11,9 | 0,50 | 100% |

*Como ler:*

- **O X decide o tamanho do efeito.** Com metade do X, o efeito cai para menos da metade; com 1,5 ×, sobe para −16,0. Por isso o −11,1 deve ser lido como "o efeito de mudanças do tamanho das que a pessoa já faz de um dia para o outro", e não como um número absoluto.
- **A penalidade troca um pouco de efeito por realismo.** Com peso 10, perde-se 8% do efeito (−12,0 → −11,1), mas o plano fica bem mais perto do hábito.
- **Por que usar AG.** Sem penalidade, uma regra simples (mandar cada gene para o limite que a rede indica) chega a −11,9, quase o −12,0 do AG, porque a rede é quase linear. Com a penalidade, o melhor plano fica "no meio", e aí o AG é necessário para achá-lo.

## 10. Limitações e como falar disso numa apresentação

### 10.1 Limitações

1. **O efeito é previsto, não medido.** Ninguém seguiu o plano. A rede aprendeu associações em dados observados, e associação não é causa. Exemplo: talvez quem come mais proteína também durma melhor, e a rede atribua à proteína um efeito que é do sono.
2. **O erro da rede no D9 (≈10 mg/dL) é do tamanho do efeito (≈11 mg/dL).** Por isso o efeito é medido entre duas previsões da mesma rede, e não contra a realidade.
3. **A RNA empata com a regressão linear** e não bate a persistência no DM2.
4. **O tamanho do efeito depende das escolhas** de limites (X) e penalidade.
5. **O plano não é uma rotina estável:** concentra a mudança no D9, e o jantar mais tarde é provavelmente um artefato.
6. **Poucos dados:** 40 pessoas, 6 exemplos de treino cada.

### 10.2 Próximos passos

- Exigir que D7, D8 e D9 tenham o mesmo plano (ou planos parecidos).
- Travar o horário da última refeição.
- Testar a rede prevendo a diferença em relação ao dia anterior.
- Usar o AG para escolher os parâmetros da própria RNA (o bônus do trabalho).

### 10.3 Frases prontas

**Sobre os parâmetros:**
- "A RNA é um conjunto de 5 redes com uma camada oculta de 8 ou 16 neurônios, ReLU e otimizador lbfgs. Escolhemos a regularização alpha = 10 por uma busca aninhada, sem olhar o participante de teste."
- "O AG usa 100 planos por 200 gerações, seleção por torneio de 3, elitismo de 2, cruzamento aritmético com 80% de chance e mutação gaussiana com 10% de chance por gene."
- "Os limites deixam cada variável mudar o quanto a pessoa já varia naturalmente, por exemplo ±30% no carboidrato e ±15% na atividade."
- "A fitness é a glicose prevista no D9 mais uma penalidade de 10 mg/dL pela distância ao hábito. Ela impede que o AG mande tudo para os extremos."
- "Testamos os parâmetros: população menor, menos gerações e outra mutação dão o mesmo resultado. O que muda o efeito são os limites e a penalidade."

**Sobre os resultados:**
- "A rede erra 7,4 mg/dL ao prever a glicose do dia seguinte: 8% melhor que 'hoje = ontem', mas igual à regressão linear."
- "O plano reduz a glicose média prevista do D9 em 11,1 mg/dL, cerca de 8%, em todos os 40 participantes."
- "O plano diz: menos carboidrato, menos gordura, mais proteína e mais atividade. Essas direções fazem sentido clínico."
- "O resultado se mantém com outras redes e com a regressão linear, mas é uma previsão, não um teste com pessoas."

**Se perguntarem algo difícil:**
- *"Então a rede não serve, se empata com a regressão linear?"* — "Ela bate a persistência e serve de simulador. Com 240 exemplos, o que dá para aprender é quase linear, e a regressão linear vira a nossa checagem."
- *"Por que não comparar com a glicose real?"* — "Porque a rede erra o D9 em cerca de 10 mg/dL, o mesmo tamanho do efeito. Comparando duas previsões da mesma rede, o erro dela se cancela em boa parte."
- *"Por que o jantar mais tarde?"* — "Provavelmente é um artefato: a subida da glicose de um jantar tarde cai depois da meia-noite, fora do D9. Travando o horário, o efeito cai menos de 1 mg/dL."

## 11. Onde conferir cada número

| Assunto | Notebook | Relatório |
|---|---|---|
| Parâmetros e erro da RNA | `03_rna` | `docs/rna_ag_relatorio.md` |
| Rede escrita à mão | `04_backprop` | `docs/backprop_relatorio.md` |
| Parâmetros e comportamento do AG | `05_ag` | `docs/ag_relatorio.md` |
| Efeito, checagens e sensibilidade | `06_avaliacao` | `docs/avaliacao_relatorio.md` |
| Resumo final | `07_resultados` | `docs/resultados_relatorio.md` |
