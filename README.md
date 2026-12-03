# cgmacros-glicose-ag-rna

Sistema de recomendação em saúde que usa uma **Rede Neural Artificial (RNA)** e um **Algoritmo Genético (AG)** para sugerir alimentação e atividade física que reduzam a glicose, a partir do dataset [CGMacros](https://physionet.org/content/cgmacros/1.0.0/) (PhysioNet, v1.0.0).

Projeto final da disciplina de Introdução à Inteligência Artificial.

## Alunas

- Larissa Vilasboas Gondim (20250017317)
- Laura Morais Tiné de Oliveira (20250017335)
- Maria Luiza Uchoa Cavalcanti (20250018118)

## A ideia

A partir de 6 dias de dados de um participante (D1 a D6), o sistema recomenda um comportamento para os 3 dias seguintes (D7 a D9) com o objetivo de reduzir a glicose no último dia.

- **RNA (simulador):** uma MLP que prevê a glicose média de um dia a partir dos dias anteriores, do comportamento daquele dia e dos dados clínicos do participante.
- **AG (recomendador):** busca o plano de alimentação e atividade para D7 a D9 que leva à menor glicose prevista no D9, sem se afastar demais dos hábitos da pessoa.

Como os seis dias observados entram no sistema:

- **Hábito:** média de D1 a D6 de cada variável de comportamento (decisão 010). É dele que saem os limites dos genes do AG.
- **Glicose:** a rede vê a média dos 3 dias anteriores ao dia que prevê, então no D7 ela usa D4 a D6 (decisão 012). Cada dia anterior a mais custa um exemplo por participante, e o teste com 2 e 3 dias mostrou que 3 já ancoram o encadeamento até o D9.
- **Participantes:** o dataset tem 45. Ficam 42 depois da EDA (sem 007, 018 e 026, por falhas no arquivo ou no sensor; ver [docs/eda_relatorio.md](docs/eda_relatorio.md)) e 40 na RNA (sem 016 e 019, com fibra impossível; decisão 001).

## Progresso atual

> **Para ver os resultados de uma vez:** [notebooks/07_resultados.ipynb](notebooks/07_resultados.ipynb) junta os números principais, os gráficos com a interpretação de cada um, um seletor para ver cada participante e as conclusões. As decisões do projeto, com alternativas e justificativas, estão em [docs/decisoes/](docs/decisoes/README.md).

### ✅ Análise exploratória (EDA)

Notebook em [notebooks/01_eda.ipynb](notebooks/01_eda.ipynb) e relatório em [docs/eda_relatorio.md](docs/eda_relatorio.md).

| Decisão | Escolha |
|---|---|
| Sensor de glicose | Dexcom (~2,7× mais medições reais que o Libre) |
| Dia válido | Dexcom com valor em ≥ 90% dos minutos do dia |
| Participante válido | ≥ 9 dias válidos seguidos |
| Exclusões | 007, 018 e 026 |
| Grupo clínico | HbA1c, pelos cortes da ADA |
| Dataset final | 42 participantes (14 por grupo) e 378 dias válidos |

Principais achados: cerca de 90% da variação da glicose diária vem de quem é a pessoa, e o efeito do carboidrato se inverte quando se compara cada pessoa com ela mesma (paradoxo de Simpson). Por isso a rede precisa receber o histórico de cada participante, e a validação precisa separar participantes.

### ✅ Pré-processamento

Notebook em [notebooks/02_preprocessamento.ipynb](notebooks/02_preprocessamento.ipynb), funções em [src/dados.py](src/dados.py) e relatório em [docs/preprocessamento_relatorio.md](docs/preprocessamento_relatorio.md).

| Decisão | Escolha |
|---|---|
| Entrada da rede | glicose dos dias anteriores + comportamento do dia + dados do participante (as tabelas guardam média, desvio, pico e % > 140; pela decisão 011, a rede usa só a média) |
| Comportamento (genes do AG) | carboidratos, proteína, gordura, fibra, atividade e horário da última refeição |
| Dados do participante | idade, sexo, IMC, HbA1c e glicemia de jejum |
| Carboidrato acima de 500 g | limitado a 500 g (5 dias) |
| Dia sem Fitbit (participante 033) | média de atividade do próprio participante |
| Dias anteriores | duas versões, com 2 e 3 dias; o treino da RNA escolheu 3 (decisão 012) |

Tabelas geradas em `data/processed/`: `dias.csv` (493 dias), `blocos_d1_d9.csv` (os 9 dias de cada participante), `dataset_rna_2.csv` (294 exemplos) e `dataset_rna_3.csv` (252 exemplos). As tabelas têm 42 participantes; a partir da RNA, o 16 e o 19 são tirados na leitura (`filtrar_excluidos`, decisão 001), e ficam 40.

### ✅ RNA

Notebook em [notebooks/03_rna.ipynb](notebooks/03_rna.ipynb), funções em [src/rna.py](src/rna.py).

| Decisão | Escolha |
|---|---|
| Participantes | 40 (sem o 16 e o 19, fibra impossível; decisão 001) |
| Validação | um participante de fora por vez, normalização só no treino |
| Modelo | conjunto de 5 MLPs (8 ou 16 neurônios, ReLU, `lbfgs`, `alpha=10`) |
| Hiperparâmetros | busca aninhada: escolhidos só com os participantes de treino |
| Dias anteriores | 3 (só a média da glicose) |

MAE em mg/dL: persistência 8,04, regressão linear 7,34 e RNA 7,40. A rede bate a persistência, mas empata com a regressão linear; encadeando até o D9, o erro sobe para cerca de 10 mg/dL.

### ✅ Backpropagation

Notebook em [notebooks/04_backprop.ipynb](notebooks/04_backprop.ipynb): a mesma rede escrita do zero em numpy (passo para a frente, perda, backpropagation e Adam), com o gradiente conferido pela derivada numérica. Validada como no `03_rna`, erra 7,41 mg/dL contra 7,40 do `MLPRegressor`. Relatório em [docs/backprop_relatorio.md](docs/backprop_relatorio.md).

### ✅ AG e avaliação

Notebooks [05_ag.ipynb](notebooks/05_ag.ipynb) e [06_avaliacao.ipynb](notebooks/06_avaliacao.ipynb), funções em [src/ag.py](src/ag.py) e relatório da RNA, do AG e da avaliação em [docs/rna_ag_relatorio.md](docs/rna_ag_relatorio.md). Cada notebook tem também o seu relatório: [docs/ag_relatorio.md](docs/ag_relatorio.md) e [docs/avaliacao_relatorio.md](docs/avaliacao_relatorio.md).

| | saudável | pré-diabetes | DM2 | todos |
|---|---|---|---|---|
| D9 habitual previsto (mg/dL) | 122,3 | 135,8 | 169,3 | 143,2 |
| D9 recomendado previsto | 112,7 | 123,1 | 158,3 | 132,1 |
| Efeito previsto | −9,6 | −12,7 | −11,0 | −11,1 |

A fitness é o D9 previsto mais uma penalidade pela distância ao hábito (10 mg/dL), e com ela 61% dos genes terminam nos limites (sem a penalidade, 97%). O plano aumenta proteína e atividade e reduz carboidrato e gordura. A fibra quase não muda (−10% em média), mas a última refeição ainda atrasa cerca de 0,6 h, uma direção contraintuitiva. Travar fibra e horário no hábito leva o efeito para −10,2 mg/dL. A mudança se concentra no D9 (distância ao hábito de 0,43, contra cerca de 0,25 em D7 e D8), então o plano ainda não é uma rotina estável para os três dias.

O tamanho do efeito depende do X dos limites e do peso da penalidade: com metade do X, seria −5,1 mg/dL; sem a penalidade, −12,0 (`06_avaliacao`, seção 7). O efeito é previsto, não causal.

### ✅ Resultados

Notebook em [notebooks/07_resultados.ipynb](notebooks/07_resultados.ipynb): resume a RNA, o AG e a avaliação num lugar só, interpreta cada resultado, tem um seletor de participante e termina com as conclusões, as limitações e os próximos passos. As figuras ficam salvas em `results/figures/resultados_*.png`. Relatório em [docs/resultados_relatorio.md](docs/resultados_relatorio.md).

Para apresentar: [notebooks/08_apresentacao.ipynb](notebooks/08_apresentacao.ipynb) mostra só os resultados e as conclusões, na ordem da apresentação, com um texto curto explicando cada tabela e figura. Ele só lê as tabelas e as redes já geradas (roda depois de `make`).

## O que falta

- [x] Revisar os X dos limites, os parâmetros do AG e as penalidades da fitness (decisões 007 e 008)
- [ ] **Bônus:** usar o AG para otimizar os hiperparâmetros da RNA
- [ ] **Apresentação**

## Estrutura

```
data/        dados do CGMacros (fora do git); brutos em data/raw/, tabelas prontas em data/processed/
notebooks/   01_eda, 02_preprocessamento, 03_rna, 04_backprop, 05_ag, 06_avaliacao, 07_resultados
src/         código reaproveitável (dados.py, rna.py, ag.py, graficos.py)
results/     figuras (figures/), tabelas (tabelas/) e redes treinadas (modelos/, fora do git)
docs/        relatórios e decisões do projeto (decisoes/)
Makefile     roda os notebooks em ordem
```

## Como rodar

**Recebeu o zip da entrega?** Os dados já estão em `data/`. Basta descompactar, entrar na pasta e rodar:

```bash
cd cgmacros-glicose-ag-rna
make
```

O `make` cria o ambiente (`.venv`), instala as dependências e roda os notebooks em ordem: RNA → backprop → AG → avaliação → resultados. Na primeira vez leva cerca de 5 minutos, contando a instalação. No fim, abra [notebooks/07_resultados.ipynb](notebooks/07_resultados.ipynb) para ver o resumo de tudo.

**Clonou do GitHub?** Os dados não fazem parte do repositório:

1. Baixe o CGMacros no PhysioNet e extraia as pastas `CGMacros-0XX` e os arquivos `bio.csv` e `DataDictionary_*.csv` em `data/raw/`. Integrantes do grupo podem, em vez disso, descompactar o `cgmacros_dados.zip` na pasta raiz do projeto: ele já traz `data/raw/` (sem as fotos) e as tabelas prontas em `data/processed/`.
2. Rode `make`, como acima. Sem dados prontos em `data/processed/`, ele também roda o pré-processamento.

O `requirements.txt` fixa as versões usadas nos resultados (Python 3.12). Com outras versões do scikit-learn, os números da rede podem mudar um pouco.

**Sem o `make`**, crie o ambiente à mão e rode os notebooks em ordem:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

Ordem: `01_eda`, `02_preprocessamento` (gera as tabelas em `data/processed/`), `03_rna` (treina e salva as redes em `results/modelos/`, ~2 min), `04_backprop` (a rede em numpy), `05_ag`, `06_avaliacao` e `07_resultados` (resumo de tudo, com um seletor de participante).

**Outros comandos do `make`** (cada etapa só roda de novo se o notebook, o código em `src/` ou a etapa anterior mudarem):

```bash
make rna        # só até a RNA (também: make dados, make backprop, make ag, make avaliacao, make resultados, make eda)
make completo   # roda TODOS os notebooks do zero, do 01 ao 07 (precisa de data/raw/)
make limpar     # apaga as redes, as tabelas e as figuras de resultados geradas
```

## Dados e licença

Os dados são do [CGMacros](https://physionet.org/content/cgmacros/1.0.0/) (PhysioNet, v1.0.0, acesso aberto), distribuído sob a licença [Creative Commons Attribution-NonCommercial-ShareAlike 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) (CC BY-NC-SA 4.0). Os dados brutos não fazem parte deste repositório e são usados apenas para fins acadêmicos. As datas do dataset foram deslocadas pelo PhysioNet para anonimização, então as datas das tabelas não são as datas reais da coleta.

**Licenças deste repositório:**

- **Código** (`src/`, `notebooks/`, `Makefile`): MIT, ver [LICENSE](LICENSE).
- **Resultados** (`results/`): CC BY-NC-SA 4.0, ver [results/LICENSE.md](results/LICENSE.md). As tabelas e figuras derivam do CGMacros (por exemplo, a glicose média real de cada participante por dia), então seguem a licença do dataset: uso não comercial, com atribuição e com a mesma licença.

**Como citar o dataset** (conforme a página do PhysioNet):

- Gutierrez-Osuna, R., Kerr, D., Mortazavi, B., & Das, A. (2025). CGMacros: a scientific dataset for personalized nutrition and diet monitoring (version 1.0.0). *PhysioNet*. RRID:SCR_007345. https://doi.org/10.13026/3z8q-x658
- Das, A., Kerr, D., Glanz, N., Bevier, W., Santiago, R., Gutierrez-Osuna, R., & Mortazavi, B. CGMacros: a scientific dataset for personalized nutrition and diet monitoring. *Scientific Data* (em revisão, segundo a página do PhysioNet).
- Pollard, T., Moody, B. E., Lehman, L., Gow, B., Fernandes, C., Xie, C., Johnson, A., Mark, R. G., & Heldt, T. (2026). PhysioNet as a global platform for biomedical research. *Nature Health*. https://doi.org/10.1038/s44360-026-00096-z
