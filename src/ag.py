"""
AG (recomendador): hábito, limites dos genes, simulador do D9 e evolução.

Decisões aplicadas (docs/decisoes/):
- 003: a fitness é a glicose média prevista no D9, mais a penalidade de distância
  ao hábito (008); o AG minimiza.
- 007: limite de cada gene = ±X% do hábito ∩ faixa observada (treino) ∩ limite físico.
- 008: 18 genes reais (COMPORTAMENTO × D7 a D9), torneio, elitismo,
  cruzamento aritmético e mutação gaussiana; valores cortados nos limites.
- 009: sementes fixas; uma execução por semente.
- 010: hábito = média de D1 a D6 de cada variável.
- 011: encadeamento só com a glicose média: o previsto de D7 entra em D8, etc.

Ordem dos genes: (dia, variável), ou seja, as 6 variáveis de D7, depois as de D8,
depois as de D9. O gene k é o dia k // 6 e a variável COMPORTAMENTO[k % 6].

Funções:
- habito(bloco): média de D1 a D6 de cada variável de comportamento.
- faixa_observada(treino): percentis 1 e 99 de cada variável nos dados de treino.
- limites(hab, faixa): limites inferior e superior dos 18 genes.
- Simulador: prevê D7, D8 e D9 de uma população inteira de planos, encadeando os dias.
- distancia_habito / criar_fitness: a penalidade e a fitness (D9 previsto + penalidade).
- evoluir(fitness, inf, sup, semente): o AG.
- genes_no_limite(plano, inf, sup): quais genes terminaram encostados num limite.
"""

import numpy as np
import pandas as pd

from src.dados import BIO, COMPORTAMENTO, colunas_entrada

N_DIAS_PLANO = 3                      # D7, D8 e D9
N_GENES = N_DIAS_PLANO * len(COMPORTAMENTO)
DIAS_OBSERVADOS = range(1, 7)         # D1 a D6

# --- parâmetros do AG ---

# ±X% do hábito (horário em ±horas, não em %)
X_PCT = {'carbs': 0.30, 'proteina': 0.50, 'gordura': 0.40, 'fibra': 0.60, 'atividade': 0.15}
X_HORAS = {'hora_ultima_refeicao': 1.2}

# limites físicos
FISICO = {'carbs': (0, np.inf), 'proteina': (0, np.inf), 'gordura': (0, np.inf),
          'fibra': (0, np.inf), 'atividade': (0, np.inf), 'hora_ultima_refeicao': (0, 24)}

PERCENTIS = (1, 99)

POPULACAO = 100
GERACOES = 200
TORNEIO = 3
ELITE = 2
P_CRUZAMENTO = 0.8
P_MUTACAO = 0.1          # por gene
SIGMA_MUTACAO = 0.10     # fração da amplitude (sup − inf) do gene

# penalidade por distância ao hábito (decisão 008): a fitness soma
# PESO_DISTANCIA × distância média normalizada, em mg/dL. Levar todos os genes
# do hábito até o limite custa cerca de PESO_DISTANCIA / 2, então uma mudança só
# compensa se a rede prever ganho maior que esse custo. Teste em 06_avaliacao (seção 7).
PESO_DISTANCIA = 10.0

# coloca o hábito como um dos indivíduos iniciais: o AG parte de "não mudar nada"
# e, com o elitismo, nunca termina com um plano previsto pior que o habitual
INCLUIR_HABITO = True


def habito(bloco):
    """Média de D1 a D6 de cada variável de COMPORTAMENTO (decisão 010)."""
    obs = bloco[bloco['dia'].isin(DIAS_OBSERVADOS)]
    assert len(obs) == len(DIAS_OBSERVADOS), 'o bloco precisa ter D1 a D6'
    return obs[COMPORTAMENTO].mean()


def faixa_observada(treino, percentis=PERCENTIS):
    """Percentis de cada variável de comportamento, só com os dados de treino."""
    q = np.percentile(treino[COMPORTAMENTO].to_numpy(float), percentis, axis=0)
    return pd.DataFrame(q.T, index=COMPORTAMENTO, columns=['inf', 'sup'])


def limites(hab, faixa, fator=1.0):
    """Limites dos 18 genes: ±X do hábito ∩ faixa observada ∩ limite físico (decisão 007).

    `fator` multiplica todos os X (só para o teste de sensibilidade; o padrão é 1).

    Se a interseção de uma variável ficar vazia, o gene é fixado no valor da
    faixa observada mais próximo do hábito. Devolve (inf, sup, avisos), com
    inf e sup de tamanho 18 e avisos = lista das variáveis com interseção vazia.
    """
    inf6, sup6, avisos = [], [], []
    for var in COMPORTAMENTO:
        h = hab[var]
        if var in X_HORAS:
            a, b = h - fator * X_HORAS[var], h + fator * X_HORAS[var]
        else:
            a, b = h * (1 - fator * X_PCT[var]), h * (1 + fator * X_PCT[var])
        lo = max(a, faixa.loc[var, 'inf'], FISICO[var][0])
        hi = min(b, faixa.loc[var, 'sup'], FISICO[var][1])
        if lo > hi:
            v = float(np.clip(h, faixa.loc[var, 'inf'], faixa.loc[var, 'sup']))
            lo = hi = v
            avisos.append(var)
        inf6.append(lo)
        sup6.append(hi)
    return np.tile(inf6, N_DIAS_PLANO), np.tile(sup6, N_DIAS_PLANO), avisos


def plano_constante(valores6):
    """Plano de 18 genes repetindo os mesmos 6 valores em D7, D8 e D9."""
    return np.tile(np.asarray(valores6, float), N_DIAS_PLANO)


def plano_real(bloco):
    """O comportamento observado em D7, D8 e D9, no formato de 18 genes."""
    d = bloco.set_index('dia').loc[[7, 8, 9], COMPORTAMENTO]
    return d.to_numpy(float).ravel()


class Simulador:
    """Prevê D7, D8 e D9 de vários planos de uma vez (decisão 011).

    Com 2 dias anteriores:
    - D7: ant1 = D6, ant2 = D5 (observados) + comportamento de D7 do plano.
    - D8: ant1 = D7 previsto, ant2 = D6 observado.
    - D9: ant1 = D8 previsto, ant2 = D7 previsto.

    `modelo` é qualquer objeto com predict(matriz) na ordem de colunas_entrada:
    o Conjunto de redes ou a regressão linear treinados sem o participante.
    """

    def __init__(self, modelo, bloco, n_anteriores, colunas=None):
        if colunas is not None:
            assert list(colunas) == colunas_entrada(n_anteriores), 'ordem de colunas diferente'
        self.modelo = modelo
        self.n = n_anteriores
        b = bloco.set_index('dia')
        self.glic_obs = b.loc[list(DIAS_OBSERVADOS), 'glic_media'].to_numpy(float)
        self.bio = b.loc[1, BIO].to_numpy(float)

    def prever(self, planos):
        """planos: (P, 18). Devolve (P, 3) com a glicose média prevista em D7, D8 e D9."""
        planos = np.atleast_2d(np.asarray(planos, float))
        P = len(planos)
        historico = [np.full(P, g) for g in self.glic_obs]       # D1..D6, depois os previstos
        saida = []
        nv = len(COMPORTAMENTO)
        for k in range(N_DIAS_PLANO):
            anteriores = [historico[-j] for j in range(1, self.n + 1)]   # ant1 = dia anterior
            X = np.column_stack(anteriores + [planos[:, k * nv:(k + 1) * nv],
                                              np.tile(self.bio, (P, 1))])
            prev = self.modelo.predict(X)
            historico.append(prev)
            saida.append(prev)
        return np.column_stack(saida)

    def d9(self, planos):
        return self.prever(planos)[:, -1]


def distancia_habito(planos, plano_hab, inf, sup):
    """Distância média de cada plano ao hábito, em fração da amplitude de cada gene (0 a 1).

    planos: (P, 18). Genes com amplitude zero (travados) não contam distância.
    """
    planos = np.atleast_2d(np.asarray(planos, float))
    amp = np.asarray(sup, float) - np.asarray(inf, float)
    amp = np.where(amp > 0, amp, np.inf)
    return np.mean(np.abs(planos - np.asarray(plano_hab, float)) / amp, axis=1)


def criar_fitness(sim, plano_hab, inf, sup, peso=PESO_DISTANCIA):
    """Fitness que o AG minimiza: D9 previsto + peso × distância ao hábito (decisão 008)."""
    def fitness(planos):
        return sim.d9(planos) + peso * distancia_habito(planos, plano_hab, inf, sup)
    return fitness


def evoluir(fitness, inf, sup, semente, inicial=None, populacao=POPULACAO, geracoes=GERACOES,
            torneio=TORNEIO, elite=ELITE, p_cruzamento=P_CRUZAMENTO, p_mutacao=P_MUTACAO,
            sigma=SIGMA_MUTACAO):
    """AG com genes reais que MINIMIZA `fitness` (função que recebe (P, G) e devolve (P,)).

    - População inicial sorteada uniformemente dentro dos limites (mais `inicial`, se houver).
    - Seleção por torneio, elitismo, cruzamento aritmético (filho = a·pai1 + (1−a)·pai2,
      com a sorteado em [0, 1]) e mutação gaussiana com desvio proporcional à amplitude.
    - Os genes são cortados nos limites depois da mutação.

    Devolve (melhor plano, fitness do melhor, histórico por geração com o melhor e a média).
    """
    rng = np.random.default_rng(semente)
    inf, sup = np.asarray(inf, float), np.asarray(sup, float)
    G = len(inf)
    amplitude = sup - inf

    pop = rng.uniform(inf, sup, size=(populacao, G))
    if inicial is not None:
        pop[0] = np.clip(inicial, inf, sup)
    f = fitness(pop)

    def selecionar(n):
        competidores = rng.integers(0, populacao, size=(n, torneio))
        vencedor = np.argmin(f[competidores], axis=1)
        return competidores[np.arange(n), vencedor]

    historico = []
    n_filhos = populacao - elite
    for _ in range(geracoes):
        melhores = np.argsort(f)[:elite]

        pai1 = pop[selecionar(n_filhos)]
        pai2 = pop[selecionar(n_filhos)]
        a = rng.uniform(0, 1, size=(n_filhos, 1))
        cruza = rng.random(n_filhos) < p_cruzamento
        filhos = np.where(cruza[:, None], a * pai1 + (1 - a) * pai2, pai1)

        muta = rng.random(filhos.shape) < p_mutacao
        filhos = filhos + muta * rng.normal(0, 1, filhos.shape) * (sigma * amplitude)
        filhos = np.clip(filhos, inf, sup)

        pop = np.vstack([pop[melhores], filhos])
        f = np.concatenate([f[melhores], fitness(filhos)])
        historico.append((f.min(), f.mean()))

    i = int(np.argmin(f))
    return pop[i].copy(), float(f[i]), pd.DataFrame(historico, columns=['melhor', 'media'])


def genes_no_limite(plano, inf, sup, tol=0.01):
    """Para cada gene: -1 no limite inferior, +1 no superior, 0 no meio.

    Encostado = a menos de `tol` da amplitude do limite. Genes com amplitude zero contam 0.
    """
    plano, inf, sup = map(lambda v: np.asarray(v, float), (plano, inf, sup))
    amp = sup - inf
    lado = np.zeros(len(plano), int)
    ok = amp > 0
    lado[ok & (plano - inf <= tol * amp)] = -1
    lado[ok & (sup - plano <= tol * amp)] = 1
    return lado
