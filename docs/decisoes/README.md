# Decisões do projeto

Registro das decisões do recomendador de glicose (RNA + AG) com o CGMacros.
Cada decisão tem um arquivo próprio, com alternativas, prós e contras.

- **Branch:** `feat/decisoes-recomendacao`

---

## Índice

| Nº                                   | Título                                  |  Status  |
|--------------------------------------|-----------------------------------------|----------|
| [001](001-tratamento-fibra.md)       | Fibra dos participantes 16 e 19         | decidida |
| [002](002-modelo-rna.md)             | Modelo da RNA: MLPRegressor em conjunto | decidida |
| [003](003-alvo-D9.md)                | Alvo do D9: glicose média               | decidida |
| [004](004-validacao-normalizacao.md) | Validação e normalização                | decidida |
| [005](005-baselines-metricas.md)     | Baselines e métricas                    | decidida |
| [006](006-avaliacao-final.md)        | Avaliação final: efeito previsto        | decidida |
| [007](007-limites-ag.md)             | Limites dos genes do AG                 | decidida |
| [008](008-estrutura-ag.md)           | Estrutura do AG                         | decidida |
| [009](009-reprodutibilidade.md)      | Reprodutibilidade                       | decidida |
| [010](010-habito.md)                 | Hábito de cada participante             | decidida |
| [011](011-encadeamento.md)           | Encadeamento D7 → D8 → D9               | decidida |
| [012](012-dias-anteriores.md)        | Dias anteriores: 3                      | decidida |

---

## Como ler o status

- **decidida:** aprovada.
- **aberta:** depende de um teste. Hoje nenhuma decisão está aberta.

---

## Formato dos documentos

Decisão, por que, alternativas (prós e contras), impacto,
riscos, pendências e registro (opção escolhida, data e quem decidiu).

---

## Pendências sem documento próprio

Cada uma aparece na seção "Pendências" do documento de origem.
Situação depois de construir a RNA e o AG (29/11/2026, `docs/rna_ag_relatorio.md`):

| Pendência | Situação |
|---|---|
| Hiperparâmetros da rede (002, 004) | **feito:** busca aninhada, só com os participantes de treino; escolheu alpha = 10 |
| Critério de sucesso da RNA (005) | **atendido:** MAE 7,40 × 8,04 da persistência (provisório: bater a persistência) |
| Avaliação do plano com outra rede (006) | **feito:** regressão linear (−16,2) e redes de outras sementes (−11,0) |
| Teste de sensibilidade 42 × 40 participantes (001) | **feito:** muda o erro em menos de 0,1 mg/dL |
| Regra para o hábito fora da faixa (007) | **implementada:** fixa no valor mais próximo da faixa; não ocorreu |
| Valor de X dos limites e faixa observada (007) | **revisado:** X da variação diária típica, mantido; efeito proporcional ao X (relatório, seção 5.3) |
| Parâmetros do AG e execuções (008, 009) | **revisado:** mantidos; população menor ou outras taxas dão o mesmo efeito; converge na geração ~67 |
| Penalidades da fitness (008) | **feito:** distância ao hábito, peso 10 mg/dL (efeito −11,1; 61% dos genes no limite). Discordância entre redes testada e descartada |
| Coerência entre D7, D8 e D9 (007) | aberta: dias independentes; com a penalidade, a mudança se concentra no D9 (relatório, seção 5.2) |
| Alvo valor ou diferença (002) | aberta: só o valor direto foi testado na versão final |
| Regressão linear simples ou Ridge (005) | simples (`LinearRegression`) |
| Dias atípicos e faixas do dicionário (001, 010) | aberta: mantido o teto de 500 g |