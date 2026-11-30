# Roda o projeto inteiro: make (ou make tudo)
# Cada etapa só roda de novo se o notebook, o código em src/ ou a etapa anterior mudarem.
#
#   make ambiente        cria o .venv e instala as dependências
#   make dados           02_preprocessamento -> data/processed/ (só se faltar)
#   make dados-de-novo   refaz o pré-processamento (precisa de data/raw/)
#   make rna             03_rna              -> results/modelos/, results/tabelas/rna_*
#   make backprop        04_backprop         -> a rede em numpy, com backpropagation escrito à mão
#   make ag              05_ag               -> results/tabelas/ag_planos.csv
#   make avaliacao       06_avaliacao        -> results/tabelas/avaliacao_*
#   make resultados      07_resultados       -> resumo de tudo + results/figures/resultados_*.png
#   make tudo            dados + rna + backprop + ag + avaliacao + resultados (padrão)
#   make eda             01_eda (só figuras; não entra no "tudo")
#   make completo        roda TODOS os notebooks do zero, 01 a 07 (precisa de data/raw/)
#   make limpar          apaga as redes e as tabelas geradas (não mexe em data/)

VENV    := .venv
PY      := $(VENV)/bin/python
JUPYTER := $(VENV)/bin/jupyter
RODAR   := $(JUPYTER) nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=900

NB   := notebooks
TAB  := results/tabelas
PROC := data/processed

# um arquivo de cada etapa marca que ela já rodou
DADOS_OK     := $(PROC)/dataset_rna_3.csv
RNA_OK       := results/modelos/rna3_pid001.joblib
AG_OK        := $(TAB)/ag_planos.csv
AVALIACAO_OK := $(TAB)/avaliacao_por_grupo.csv
RESULTADOS_OK := results/figures/resultados_efeito.png
BACKPROP_OK  := $(NB)/.backprop_ok

.PHONY: resultados backprop tudo completo ambiente eda dados dados-de-novo rna ag avaliacao limpar

tudo: backprop resultados

ambiente: $(VENV)/bin/activate

$(VENV)/bin/activate:
	python3 -m venv $(VENV)
	$(VENV)/bin/pip install --upgrade pip
	$(VENV)/bin/pip install -r requirements.txt

eda: $(VENV)/bin/activate
	$(RODAR) $(NB)/01_eda.ipynb

# o pré-processamento só roda se as tabelas não existirem (quem usa o zip do grupo
# já as tem e talvez não tenha os dados brutos); para refazer: make dados-de-novo
dados: $(DADOS_OK)
$(DADOS_OK): | $(VENV)/bin/activate
	$(RODAR) $(NB)/02_preprocessamento.ipynb

dados-de-novo: | $(VENV)/bin/activate
	$(RODAR) $(NB)/02_preprocessamento.ipynb

rna: $(RNA_OK)
$(RNA_OK): $(NB)/03_rna.ipynb src/rna.py src/ag.py src/dados.py $(DADOS_OK)
	$(RODAR) $<
	touch $@

ag: $(AG_OK)
$(AG_OK): $(NB)/05_ag.ipynb src/ag.py $(RNA_OK)
	$(RODAR) $<
	touch $@

avaliacao: $(AVALIACAO_OK)
$(AVALIACAO_OK): $(NB)/06_avaliacao.ipynb src/ag.py $(AG_OK)
	$(RODAR) $<
	touch $@

completo: | $(VENV)/bin/activate
	$(MAKE) limpar
	$(MAKE) eda
	$(MAKE) dados-de-novo
	touch $(DADOS_OK)
	$(MAKE) tudo

resultados: $(RESULTADOS_OK)
$(RESULTADOS_OK): $(NB)/07_resultados.ipynb $(AVALIACAO_OK) $(BACKPROP_OK)
	$(RODAR) $<
	touch $@

backprop: $(BACKPROP_OK)
$(BACKPROP_OK): $(NB)/04_backprop.ipynb $(RNA_OK)
	$(RODAR) $<
	touch $@

limpar:
	rm -rf results/modelos $(TAB) results/figures/resultados_*.png $(BACKPROP_OK)
