# Mapa das figuras e tabelas

Os links abrem os arquivos de referência. Para refazer os cálculos, siga o
[guia de instalação](../COMO-REPRODUZIR.md) e execute `python reproduzir.py`
na raiz do projeto.

**Figura A.1 — [Fluxo de uma simulação da equação do telegrafista no Clawpack](../README.md#fluxo-da-simulação).**
O diagrama acompanha a execução desde a preparação dos dados em Python até a
análise dos quadros gerados pelo Classic em Fortran.

## Parâmetros (Capítulo 5)

| Tabela | Onde conferir |
| --- | --- |
| 5.1 — Configuração numérica | [Caso 1](../setrun.py) e [bateria](../arquivos-roteiro-simulacoes/setrun.py). Os executores especificam o número de células de cada estudo. |
| 5.2 — Casos e coeficientes | [Parâmetros dos Casos 2–8](../arquivos-roteiro-simulacoes/README.md) e [índice das configurações](../arquivos-roteiro-simulacoes/resultados/casos.json). O Caso 1 usa $a=b=0$. |
| 5.3 — Malhas | [Caso 1](../reproduzir.py): 128, 256, 512, 1024, 2048; [sensibilidade](../arquivos-roteiro-simulacoes/sensibilidade.py): 400, 800, 1024, 1600; [autoconvergência](../arquivos-roteiro-simulacoes/autoconvergencia.py): 32 a 2048, dobrando a cada nível. |

## Figuras dos resultados (Capítulo 6)

| Figura | PDF | Dados utilizados |
| --- | --- | --- |
| 6.1 | [Caso 1 em t = 0,20](../resultados/figuras/fig_caso1_t020.pdf) | Cinco malhas e solução de d’Alembert |
| 6.2 | [Caso 1 em t = 0,40](../resultados/figuras/fig_caso1_t040.pdf) | Mesmas malhas e referência |
| 6.3 | [Amortecimento](../arquivos-roteiro-simulacoes/resultados/figuras_comparativas/caso_2_t0p4.pdf) | Caso 2, quatro valores de $a$ |
| 6.4 | [Termo reativo e amostragem](../resultados/sensibilidade/fig_caso3_amostragem.pdf) | Caso 3, três valores de $b$ e [d’Alembert nos centros](../resultados/sensibilidade/amostragem.csv) |
| 6.5 | [Efeitos combinados](../arquivos-roteiro-simulacoes/resultados/figuras_comparativas/caso_4_quatro_configuracoes_t0p4.pdf) | $(a,b)=(0,0),(1,0),(0,1),(1,1)$ |
| 6.6 | [Termo restaurador](../arquivos-roteiro-simulacoes/resultados/figuras_comparativas/caso_5_comparacao_b_t0p4.pdf) | $a=1$ e $b=-1,0,1$ |
| 6.7 | [Condições iniciais A e B](../arquivos-roteiro-simulacoes/resultados/figuras_comparativas/caso_6_condicoes_iniciais.pdf) | Pulsos centrado e deslocado |
| 6.8 | [Evolução do pulso deslocado](../arquivos-roteiro-simulacoes/resultados/figuras_comparativas/caso_6_evolucao.pdf) | Caso 6, quadros 0, 16, 32, 48 e 64 |
| 6.9 | [Efeito do deslocamento](../arquivos-roteiro-simulacoes/resultados/figuras_comparativas/caso_6_versus_caso_5_t0p4.pdf) | Caso 5 e execução auxiliar com $x_0=0{,}5$ |
| 6.10 | [Larguras iniciais](../arquivos-roteiro-simulacoes/resultados/figuras_comparativas/caso_7_condicoes_iniciais.pdf) | Caso 7, quadro inicial |
| 6.11 | [Efeito da largura](../arquivos-roteiro-simulacoes/resultados/figuras_comparativas/caso_7_beta_t0p4.pdf) | $\beta=25,50,100,200$ |
| 6.12 | [Grade de coeficientes](../arquivos-roteiro-simulacoes/resultados/figuras_comparativas/caso_8_por_a_t0p4.pdf) | Nove configurações do Caso 8 |
| 6.13 | [Diferenças de perfis](../arquivos-roteiro-simulacoes/resultados/figuras_comparativas/caso_8_diferencas_vs_b0.pdf) | Para cada $a$, subtrair o perfil com $b=0$ em cada instante |
| 6.14 | [Erros de refinamento](../arquivos-roteiro-simulacoes/resultados_autoconvergencia/erros_loglog.pdf) | Autoconvergência, $a=b=1$ |
| 6.15 | [Perfis de u](../arquivos-roteiro-simulacoes/resultados_autoconvergencia/perfis_u.pdf) | Sete malhas em $t=0{,}8$ |
| 6.16 | [Perfis de u_t](../arquivos-roteiro-simulacoes/resultados_autoconvergencia/perfis_ut.pdf) | Mesmas malhas e instante |

Os geradores leem os quadros `fort.qNNNN` e `fort.tNNNN` produzidos pelo solver:

- [gerar_figuras_caso1.py](../gerar_figuras_caso1.py): 6.1 e 6.2.
- [gerar_figuras_comparativas.py](../arquivos-roteiro-simulacoes/gerar_figuras_comparativas.py): 6.3 e 6.5–6.13. A comparação adicional `caso_3_t0p4.pdf` contém apenas as curvas numéricas.
- [sensibilidade.py](../arquivos-roteiro-simulacoes/sensibilidade.py): 6.4, com a referência amostrada em 400 células. O CSV inclui os 65 instantes; o painel de amplitudes começa em $t=0{,}05$.
- [autoconvergencia.py](../arquivos-roteiro-simulacoes/autoconvergencia.py): 6.14–6.16. A Figura 6.14 usa diferenças entre malhas, não os erros do Caso 1.

## Tabelas dos resultados (Capítulo 6)

| Tabela | Fonte | Como selecionar os dados |
| --- | --- | --- |
| 6.1 | [Convergência do Caso 1](../resultados/convergencia_caso1/convergencia_caso1.csv) | Erros e ordens em $t=0{,}40$ calculados por [convergencia_caso1.py](../convergencia_caso1.py) |
| 6.2 e 6.3 | [Amplitudes nos tempos comuns](../arquivos-roteiro-simulacoes/resultados/figuras_comparativas/amplitudes_tempos_comuns.csv) | Filtrar `caso` por 2 e 3, respectivamente |
| 6.4 | [Resumo da bateria](../arquivos-roteiro-simulacoes/resultados/resumo.csv) | Filtrar `caso=8`, selecionar $(0,0),(1,0),(0,1),(1,1),(1,-1)$ e ler `A_t0p4` e `A_t0p8` |
| 6.5 | [Amplitudes nos tempos comuns](../arquivos-roteiro-simulacoes/resultados/figuras_comparativas/amplitudes_tempos_comuns.csv) | Filtrar `caso=7` e organizar por `beta` e `t` |
| 6.6 e 6.7 | [Matriz em t = 0,40](../arquivos-roteiro-simulacoes/resultados/figuras_comparativas/caso_8_t0p4_matriz.csv) e [em t = 0,80](../arquivos-roteiro-simulacoes/resultados/figuras_comparativas/caso_8_t0p8_matriz.csv) | Linhas: $a$; colunas: $b$ |
| 6.8 | [Sensibilidade](../resultados/sensibilidade/sensibilidade.csv) | Uma linha por malha no CSV, uma coluna por malha na tabela. As diferenças são calculadas antes do arredondamento. |
| 6.9 | [Autoconvergência](../arquivos-roteiro-simulacoes/resultados_autoconvergencia/autoconvergencia.csv) | Na linha `N`, o erro usa duas malhas e a ordem usa três. `NaN` indica um valor indisponível. |

Os CSVs preservam a precisão dos cálculos. Para conferir os valores impressos,
arredonde apenas o resultado final. Consulte também o
[dicionário de dados](DADOS-E-NOMENCLATURA.md).
