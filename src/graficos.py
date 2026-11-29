"""
Gráficos e formatação usados no notebook de resultados (06_resultados).

As contas ficam no notebook; aqui ficam só os desenhos, para que cada figura
seja uma chamada de uma linha.

Funções:
- estilo(): aplica o estilo padrão do matplotlib.
- num(v, casas, sinal): formata um número com vírgula (e sinal, se pedido).
- erro_rna(tab, prev, enc, n): erro por grupo e erro um passo × encadeado.
- genes_no_limite(lados): onde cada gene do melhor plano terminou.
- cenarios_e_efeito(tab_av, av): três cenários por grupo e efeito por participante.
- trajetoria(real, hab, rec, titulo): glicose de D1 a D9 de um participante.
"""

import numpy as np
import matplotlib.pyplot as plt

GRUPOS = ['saudável', 'pré-diabetes', 'DM2']
COR_GRUPO = {'saudável': '#2e8b57', 'pré-diabetes': '#e08a1e', 'DM2': '#c0392b'}
COR = {'persistencia': '#9aa3ad', 'linear': '#6c8ebf', 'rna': '#1f4e79',
       'real': '#555f6b', 'habitual': '#6c8ebf', 'recomendado': '#1f4e79'}
NOME_VAR = {'carbs': 'Carboidrato (g)', 'proteina': 'Proteína (g)', 'gordura': 'Gordura (g)',
            'fibra': 'Fibra (g)', 'atividade': 'Atividade (kcal)',
            'hora_ultima_refeicao': 'Última refeição (h)'}
MODELOS = [('Persistência', COR['persistencia']), ('Regressão linear', COR['linear']), ('RNA', COR['rna'])]


def estilo():
    plt.rcParams.update({'figure.dpi': 110, 'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.grid': True, 'grid.alpha': 0.25, 'axes.axisbelow': True, 'font.size': 10})


def num(v, casas=1, sinal=False):
    """12.345 -> '12,3'; com sinal=True, -12.3 -> '−12,3'."""
    s = f'{abs(v) if sinal else v:.{casas}f}'.replace('.', ',')
    return (('−' if v < 0 else '+') + s) if sinal else s


def _salvar(fig, caminho):
    fig.tight_layout()
    if caminho is not None:
        fig.savefig(caminho, dpi=150, bbox_inches='tight')
    plt.show()


def erro_rna(tab, um_passo, encadeado, n, caminho=None):
    """Esquerda: MAE por grupo e modelo. Direita: MAE um dia à frente × encadeado até o D9.

    - tab: MAE com índice (versão, grupo) e uma coluna por modelo.
    - um_passo / encadeado: dicts {modelo: MAE}.
    """
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={'width_ratios': [1.4, 1]})
    h = 0.26

    ax = axes[0]
    linhas = ['todos'] + GRUPOS
    y = np.arange(len(linhas))
    for k, (nome, cor) in enumerate(MODELOS):
        vals = [tab.loc[(f'{n} dias', g), nome] for g in linhas]
        ax.barh(y + (k - 1) * h, vals, height=h, color=cor, label=nome)
        for yy, v in zip(y + (k - 1) * h, vals):
            ax.text(v + 0.1, yy, num(v, 2), va='center', fontsize=8)
    ax.set_yticks(y, ['Todos'] + GRUPOS)
    ax.invert_yaxis()
    ax.set_xlim(0, tab.loc[f'{n} dias'].to_numpy().max() * 1.12)
    ax.set(xlabel='MAE (mg/dL)', title=f'Erro um dia à frente, {n} dias anteriores')
    ax.legend(loc='upper right', fontsize=8)
    ax.grid(axis='y', visible=False)

    ax = axes[1]
    x = np.arange(2)
    rotulos = {'Persistência': 'Persistência / D9 = D6'}
    for k, (nome, cor) in enumerate(MODELOS):
        vals = [um_passo[nome], encadeado[nome]]
        ax.bar(x + (k - 1) * h, vals, width=h, color=cor, label=rotulos.get(nome, nome))
        for xx, v in zip(x + (k - 1) * h, vals):
            ax.text(xx, v + 0.15, num(v, 1), ha='center', fontsize=8)
    ax.set_xticks(x, ['um dia à frente', 'encadeado até o D9'])
    ax.set(ylabel='MAE (mg/dL)', title='O erro cresce ao encadear 3 dias')
    ax.legend(fontsize=8, loc='upper left')
    ax.grid(axis='x', visible=False)
    _salvar(fig, caminho)


def genes_no_limite(lados, caminho=None):
    """Barras 100%: % dos genes de cada variável no mínimo, no meio e no máximo."""
    fig, ax = plt.subplots(figsize=(9, 3.4))
    esq = np.zeros(len(lados))
    partes = [('inferior', 'no mínimo', '#d98c3f'), ('meio', 'no meio', '#c9ced6'),
              ('superior', 'no máximo', '#3f8f6b')]
    for col, nome, cor in partes:
        ax.barh(range(len(lados)), lados[col], left=esq, color=cor, label=nome)
        for i, (l, v) in enumerate(zip(esq, lados[col])):
            if v >= 8:
                ax.text(l + v / 2, i, f'{v:.0f}%', ha='center', va='center',
                        color='white', fontsize=8, fontweight='bold')
        esq += lados[col].to_numpy()
    pct = 100 - lados['meio'].mean()
    ax.set_yticks(range(len(lados)), [NOME_VAR[v] for v in lados.index])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set(xlabel='% dos genes', title=f'Onde cada gene terminou: {pct:.0f}% encostam num limite')
    ax.legend(ncol=3, loc='lower center', bbox_to_anchor=(0.5, -0.42), fontsize=8, frameon=False)
    ax.grid(False)
    _salvar(fig, caminho)


def cenarios_e_efeito(tab_av, av, caminho=None):
    """Esquerda: D9 real, habitual e recomendado por grupo. Direita: efeito por participante."""
    fig, axes = plt.subplots(1, 2, figsize=(13, 6), gridspec_kw={'width_ratios': [1, 1.25]})

    ax = axes[0]
    g = tab_av.loc[GRUPOS]
    x = np.arange(len(GRUPOS))
    w = 0.27
    series = [('D9 real', 'D9 real', COR['real']),
              ('D9 habitual (previsto)', 'Habitual (previsto)', COR['habitual']),
              ('D9 recomendado (previsto)', 'Recomendado (previsto)', COR['recomendado'])]
    for k, (col, nome, cor) in enumerate(series):
        vals = g[col].astype(float)
        ax.bar(x + (k - 1) * w, vals, width=w, color=cor, label=nome)
        for xx, v in zip(x + (k - 1) * w, vals):
            ax.text(xx, v + 1, f'{v:.0f}', ha='center', fontsize=8)
    for i, grupo in enumerate(GRUPOS):
        ax.text(i, 92, f"{num(g.loc[grupo, 'Efeito RNA'], 1, True)} mg/dL", ha='center',
                fontsize=9, fontweight='bold', color='white')
    ax.set_xticks(x, GRUPOS)
    ax.set_ylim(80, None)
    ax.set(ylabel='glicose média do D9 (mg/dL)', title='Os três cenários (eixo começa em 80)')
    ax.legend(fontsize=8, loc='upper left')
    ax.grid(axis='x', visible=False)

    ax = axes[1]
    o = av.sort_values(['grupo', 'efeito_rna']).reset_index(drop=True)
    # um espaço entre os grupos
    ys = np.arange(len(o)) + o['grupo'].cat.codes.to_numpy()
    ax.hlines(ys, o.efeito_linear, o.efeito_rna, color='#d0d5db', lw=1)
    ax.scatter(o.efeito_linear, ys, marker='s', s=18, color=COR['persistencia'],
               label='regressão linear', zorder=2)
    ax.scatter(o.efeito_travado, ys, s=22, facecolors='white', edgecolors='#333', lw=0.8,
               label='fibra e horário no hábito', zorder=3)
    ax.scatter(o.efeito_rna, ys, s=30, c=o.grupo.map(COR_GRUPO).tolist(),
               label='RNA (usada na busca)', zorder=4)
    ax.axvline(0, color='#333', lw=0.8)
    ax.set_yticks(ys, [f'{p:03d}' for p in o.pid], fontsize=6.5)
    ax.invert_yaxis()
    ax.set(xlabel='efeito previsto no D9 (mg/dL)', title='Efeito em cada participante (cor = grupo)')
    ax.legend(fontsize=8, loc='lower left')
    ax.grid(axis='y', visible=False)
    _salvar(fig, caminho)


def trajetoria(real, hab, rec, titulo, caminho=None):
    """Glicose média de D1 a D9 (real) e de D7 a D9 prevista com o hábito e com o plano.

    - real: 9 valores (D1 a D9); hab e rec: 3 valores (D7 a D9).
    """
    fig, ax = plt.subplots(figsize=(9, 3.8))
    dias = np.arange(1, 10)
    ax.axvspan(6.5, 9.4, color='#eef2f7', zorder=0)
    ax.plot(dias, real, 'o-', color=COR['real'], label='real')
    ax.plot([6, 7, 8, 9], [real[5], *hab], 'o--', color=COR['habitual'], label='habitual (previsto)')
    ax.plot([6, 7, 8, 9], [real[5], *rec], 'o-', color=COR['recomendado'], lw=2.2,
            label='recomendado (previsto)')
    ax.text(6.6, ax.get_ylim()[1], ' plano do AG', va='top', fontsize=8, color='#555')
    ax.set_xticks(dias, [f'D{d}' for d in dias])
    ax.set(ylabel='glicose média (mg/dL)', title=titulo)
    ax.legend(fontsize=8, loc='best')
    _salvar(fig, caminho)
