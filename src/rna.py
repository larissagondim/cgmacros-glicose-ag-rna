"""
RNA (simulador): treino do conjunto de MLPs, validação por participante e baselines.

Decisões aplicadas (docs/decisoes/):
- 002: MLPRegressor em conjunto de sementes; a previsão é a média das redes.
- 003: o alvo é a glicose média do dia (coluna 'alvo').
- 004: validação deixando um participante de fora (LeaveOneGroupOut por pid);
  StandardScaler dentro do Pipeline, ajustado só no treino.
- 005: baselines persistência ("hoje = ontem") e regressão linear; MAE e RMSE.
- 009: sementes fixas, resultados com média ± desvio entre sementes.

Hiperparâmetros (pendência das decisões 002 e 004):
- HIPER_INICIAL: configuração inicial (adam, early_stopping, alpha=0.01).
- GRADE: grade pequena fixada antes de olhar o teste. Em cada rodada, a melhor
  configuração é escolhida só com os participantes de treino (GroupKFold interno),
  então o participante de teste nunca influencia a escolha (busca aninhada).

Funções:
- criar_mlp(semente, **hiper) / criar_linear(): os modelos, já com a normalização.
- Conjunto: redes treinadas com sementes diferentes; prevê pela média.
- escolher_hiper(X, y, grupos, grade): a melhor configuração da grade, por validação
  interna agrupada por participante.
- validar_por_participante(df, colunas, ...): para cada pid, treina o conjunto e a
  regressão linear sem ele e prevê as linhas dele.
- metricas / metricas_sementes: MAE e RMSE, geral ou por grupo.
- salvar_modelos / carregar_modelo: um arquivo joblib por participante.
"""

from pathlib import Path
import warnings

import joblib
import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.compose import TransformedTargetRegressor
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupKFold
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.dados import SEMENTES

MODELOS = Path(__file__).resolve().parent.parent / 'results' / 'modelos'

# configuração inicial da rede, usada como ponto de comparação
HIPER_INICIAL = dict(hidden_layer_sizes=(16,), solver='adam', alpha=0.01,
                        early_stopping=True, max_iter=1000)

# grade da busca aninhada: rede pequena, lbfgs (bom para poucos dados), regularização
# de fraca a forte. Fixada antes de rodar a validação.
GRADE = [dict(hidden_layer_sizes=oculta, solver='lbfgs', alpha=alpha, max_iter=2000)
         for oculta in [(8,), (16,)] for alpha in [1.0, 3.0, 10.0, 30.0]]

N_FOLDS_INTERNO = 5


def criar_mlp(semente, **hiper):
    """MLP com ReLU, entradas normalizadas no Pipeline.

    O alvo também é padronizado (TransformedTargetRegressor): a rede aprende
    (glicose − média) / desvio e a previsão volta para mg/dL. Continua sendo o
    valor direto da glicose média, só numa escala que o otimizador consegue ajustar.
    A média e o desvio do alvo também vêm só do treino.
    """
    hiper = hiper or HIPER_INICIAL
    rede = MLPRegressor(activation='relu', random_state=semente, **hiper)
    return make_pipeline(StandardScaler(),
                         TransformedTargetRegressor(regressor=rede, transformer=StandardScaler()))


def criar_linear():
    """Regressão linear com as mesmas entradas e a mesma normalização da rede."""
    return make_pipeline(StandardScaler(), LinearRegression())


class Conjunto:
    """Várias redes iguais, treinadas com sementes diferentes; prevê pela média.

    Depois do treino, os pesos são copiados para matrizes numpy: o AG chama a
    previsão milhares de vezes e a conta direta (camada a camada) é bem mais
    rápida que o predict do scikit-learn. O resultado é o mesmo.
    """

    def __init__(self, sementes=SEMENTES, hiper=None):
        self.sementes = list(sementes)
        self.hiper = dict(hiper) if hiper else dict(HIPER_INICIAL)
        self.redes = []

    def fit(self, X, y):
        X = np.asarray(X, dtype=float)
        y = np.asarray(y, dtype=float)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', ConvergenceWarning)
            self.redes = [criar_mlp(s, **self.hiper).fit(X, y) for s in self.sementes]
        self._copiar_pesos()
        return self

    def _copiar_pesos(self):
        self._pesos = []
        for pipe in self.redes:
            esc_x, ttr = pipe.steps[0][1], pipe.steps[1][1]
            mlp, esc_y = ttr.regressor_, ttr.transformer_
            self._pesos.append((esc_x.mean_, esc_x.scale_, mlp.coefs_, mlp.intercepts_,
                                esc_y.mean_[0], esc_y.scale_[0]))

    def prever_cada(self, X):
        """Matriz (n_redes, n_linhas) com a previsão de cada rede, em mg/dL."""
        X = np.asarray(X, dtype=float)
        saidas = []
        for mx, sx, W, b, my, sy in self._pesos:
            h = (X - mx) / sx
            for k in range(len(W) - 1):
                h = np.maximum(h @ W[k] + b[k], 0.0)          # ReLU nas camadas ocultas
            saidas.append((h @ W[-1] + b[-1]).ravel() * sy + my)   # saída linear
        return np.vstack(saidas)

    def predict(self, X):
        return self.prever_cada(X).mean(axis=0)


def escolher_hiper(X, y, grupos, grade=GRADE, n_folds=N_FOLDS_INTERNO, semente=SEMENTES[0]):
    """Escolhe a configuração da grade com menor MAE numa validação interna
    agrupada por participante (GroupKFold). Só recebe os dados de treino.

    Usa uma semente só para ficar barato. Devolve (melhor, tabela com o MAE de cada uma).
    """
    X, y, grupos = np.asarray(X, float), np.asarray(y, float), np.asarray(grupos)
    folds = list(GroupKFold(n_splits=n_folds).split(X, y, grupos))
    linhas = []
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', ConvergenceWarning)
        for i, hiper in enumerate(grade):
            erro = 0.0
            for tr, va in folds:
                m = criar_mlp(semente, **hiper).fit(X[tr], y[tr])
                erro += np.abs(m.predict(X[va]) - y[va]).sum()
            linhas.append({'config': i, **hiper, 'MAE_interno': erro / len(y)})
    tabela = pd.DataFrame(linhas)
    melhor = grade[int(tabela['MAE_interno'].idxmin())]
    return melhor, tabela


def _rodada(df, colunas, pid, sementes, hiper, grade):
    treino = df[df['pid'] != pid]
    teste = df[df['pid'] == pid]
    Xtr, ytr = treino[colunas].to_numpy(float), treino['alvo'].to_numpy(float)
    Xte = teste[colunas].to_numpy(float)

    escolhido = hiper
    if grade is not None:
        escolhido, _ = escolher_hiper(Xtr, ytr, treino['pid'].to_numpy(), grade)

    conj = Conjunto(sementes, escolhido).fit(Xtr, ytr)
    linear = criar_linear().fit(Xtr, ytr)

    cada = conj.prever_cada(Xte)
    p = teste[['pid', 'data', 'grupo', 'alvo']].copy()
    p['prev_persistencia'] = teste['glic_media_ant1'].to_numpy()
    p['prev_linear'] = linear.predict(Xte)
    p['prev_rna'] = cada.mean(axis=0)
    for s, linha in zip(sementes, cada):
        p[f'prev_rna_s{s}'] = linha
    return pid, p, {'rna': conj, 'linear': linear, 'hiper': escolhido, 'colunas': list(colunas)}


def validar_por_participante(df, colunas, sementes=SEMENTES, hiper=None, grade=None, n_jobs=-1):
    """Deixa um participante de fora por vez (decisão 004).

    Para cada pid: treina o conjunto de redes e a regressão linear com as linhas
    dos outros participantes e prevê as linhas dele. A persistência não treina:
    é a glicose média do dia anterior.

    - hiper: configuração fixa da rede (padrão: HIPER_INICIAL).
    - grade: se informada, a configuração é escolhida em cada rodada só com os
      participantes de treino (busca aninhada); `hiper` é ignorado.

    Devolve (previsões, modelos):
    - previsões: identificação, 'alvo', 'prev_persistencia', 'prev_linear',
      'prev_rna' (média do conjunto) e 'prev_rna_s<semente>'.
    - modelos: {pid: {'rna': Conjunto, 'linear': Pipeline, 'hiper': dict, 'colunas': list}}.
    """
    hiper = hiper or HIPER_INICIAL
    pids = sorted(df['pid'].unique())
    res = Parallel(n_jobs=n_jobs)(
        delayed(_rodada)(df, colunas, pid, sementes, hiper, grade) for pid in pids)
    prev = pd.concat([p for _, p, _ in res], ignore_index=True)
    modelos = {pid: m for pid, _, m in res}
    return prev, modelos


def _mae(erro):
    return float(np.mean(np.abs(erro)))


def _rmse(erro):
    return float(np.sqrt(np.mean(np.square(erro))))


def metricas(prev, colunas_prev, por=None, alvo='alvo'):
    """MAE e RMSE de cada coluna de previsão. Com `por` (ex.: 'grupo'), um resultado por valor."""
    def calc(d):
        linhas = []
        for c in colunas_prev:
            erro = d[c].to_numpy(float) - d[alvo].to_numpy(float)
            linhas.append({'modelo': c, 'MAE': _mae(erro), 'RMSE': _rmse(erro), 'n': len(d)})
        return pd.DataFrame(linhas)

    if por is None:
        return calc(prev)
    partes = []
    for valor, d in prev.groupby(por, observed=True):
        m = calc(d)
        m.insert(0, por, valor)
        partes.append(m)
    return pd.concat(partes, ignore_index=True)


def metricas_sementes(prev, sementes=SEMENTES, por=None):
    """MAE e RMSE de cada rede individual, resumidos em média ± desvio entre sementes."""
    cols = [f'prev_rna_s{s}' for s in sementes]
    m = metricas(prev, cols, por=por)
    if por:
        return m.groupby(por, observed=True)[['MAE', 'RMSE']].agg(['mean', 'std'])
    return m[['MAE', 'RMSE']].agg(['mean', 'std'])


def salvar_modelos(modelos, nome, pasta=MODELOS):
    """Um arquivo por participante: results/modelos/<nome>_pid<XXX>.joblib."""
    pasta.mkdir(parents=True, exist_ok=True)
    for pid, m in modelos.items():
        joblib.dump(m, pasta / f'{nome}_pid{pid:03d}.joblib')


def carregar_modelo(pid, nome, pasta=MODELOS):
    """{'rna': Conjunto, 'linear': Pipeline, 'hiper', 'colunas'} treinados sem `pid`.

    Atenção: joblib usa pickle, e abrir um arquivo adulterado executa código.
    Carregue só redes geradas pelo próprio 03_rna, nunca arquivos recebidos prontos.
    """
    return joblib.load(pasta / f'{nome}_pid{pid:03d}.joblib')
