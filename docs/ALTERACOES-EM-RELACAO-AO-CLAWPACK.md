# O que foi feito, onde e por quê

Este documento descreve, arquivo por arquivo, o que foi alterado em relação ao
*Clawpack*, para que qualquer leitor da monografia consiga reproduzir o
trabalho. Ele corresponde, em forma resumida, ao Apêndice A da monografia.

## Ponto de partida

O trabalho parte do exemplo `classic/examples/acoustics_1d_example1`,
distribuído com o *Clawpack* (versão 5.14.0, árvore `v5.14.0-17-gc5b4fbe`),
que resolve um sistema acústico linear de duas ondas com um solucionador de
Riemann próprio. Esse exemplo foi adaptado para a equação do telegrafista,
escrita como um sistema de primeira ordem com três componentes e três ondas
(velocidades $-c$, $0$ e $c$).

As cópias não modificadas dos arquivos de origem estão em
[`referencia-upstream/`](../referencia-upstream/LEIA-ME.md), e as diferenças
linha a linha estão em
[`docs/DIFERENCAS-EM-RELACAO-AO-UPSTREAM.diff`](DIFERENCAS-EM-RELACAO-AO-UPSTREAM.diff).

## Duas versões do mesmo programa

| Versão | Onde está | O que resolve | Resultados |
| --- | --- | --- | --- |
| Raiz do repositório | `./` | caso $a = b = 0$, equivalente à equação da onda | verificação e séries de refinamento com $N = 128$ a $2048$ |
| Bateria do roteiro | `arquivos-roteiro-simulacoes/` | equação completa, com $a$, $b$, $\beta$ e $x_0$ configuráveis | Casos 2 a 8, sensibilidade e autoconvergência |

As duas compartilham as rotinas numéricas do *Clawpack* e diferem na leitura de
parâmetros, na condição inicial, no termo fonte e no solucionador de Riemann,
conforme a tabela a seguir.

## Alterações, arquivo por arquivo

| Arquivo | Origem | Alteração | Motivo |
| --- | --- | --- | --- |
| `setrun.py` (raiz) | `acoustics_1d_example1/setrun.py` | número de equações e de ondas igual a três; limitador MC; separação da fonte; 64 intervalos de saída mais o estado inicial | adequar o exemplo acústico ao sistema do telegrafista |
| `setprob.f90` (raiz) | `acoustics_1d_example1/setprob.f90` | **sem alteração**: lê $\rho$, $K$ e $\beta$ e calcula $c = \sqrt{K/\rho}$ | manter a formulação acústica, em que $a = b = 0$ |
| `qinit.f90` (raiz) | `acoustics_1d_example1/qinit.f90` | $q_1 = e^{-\beta x^2}$, $q_2 = 0$, $q_3 = -2\beta x\,e^{-\beta x^2}$ | definir a condição inicial gaussiana centrada na origem |
| `src1.f90` (raiz) | `classic/src/1d/src1.f90` | somente $q_1 \leftarrow q_1 + \Delta t\,q_2$ | avançar $u$ por meio de $u_t$, já que o termo $b q_1 - a q_2$ se anula |
| `solver-referencia/rp1_telegraph.f90` | `riemann/src/rp1_acoustics.f90` | três ondas, com autovalores $-c$, $0$ e $c$, e autovetores do sistema do telegrafista; parâmetros $\rho$ e $K$ | resolver o problema de Riemann do sistema; precisa ser copiado para `$CLAW/riemann/src/` |
| `arquivos-roteiro-simulacoes/setprob.f90` | versão da raiz | leitura de $c$, $a$, $b$, $\beta$ e $x_0$; bloco comum `/cparam/ c,a,b` | incorporar amortecimento, reação e o centro do pulso |
| `arquivos-roteiro-simulacoes/qinit.f90` | versão da raiz | $z = x - x_0$ na gaussiana e em sua derivada | permitir o pulso deslocado (Caso 6) e a variação de largura (Caso 7) |
| `arquivos-roteiro-simulacoes/src1.f90` | versão da raiz | usa o mesmo estado após a etapa hiperbólica para atualizar $q_1$ e $q_2$ por Euler explícito: incrementos $\Delta t\,q_2$ e $\Delta t\,(b q_1 - a q_2)$ | resolver a equação completa, com os dois termos do modelo |
| `arquivos-roteiro-simulacoes/rp1_telegraph.f90` | `solver-referencia` | parâmetros $c$, $a$ e $b$ no lugar de $\rho$ e $K$ | alinhar o solucionador à formulação do telegrafista; o `Makefile` da bateria compila esta cópia **na própria pasta**, sem precisar copiá-la para `$CLAW/riemann/src/` |
| `arquivos-roteiro-simulacoes/setrun.py` | `setrun.py` da raiz | parâmetros $c$, $a$, $b$, $\beta$, $x_0$ e número de células como argumentos, com valores padrão | executar os casos do roteiro sem editar o arquivo |
| `arquivos-roteiro-simulacoes/executar_casos.py` | novo | executa cada configuração de parâmetros, verifica as saídas e registra os metadados | automatizar e tornar reprodutível a bateria de casos |
| `arquivos-roteiro-simulacoes/gerar_figuras_comparativas.py` | novo | comparações lado a lado entre configurações e casos | produzir as figuras dos Casos 2 a 8 |
| `arquivos-roteiro-simulacoes/autoconvergencia.py` | novo | executa as sete malhas, restringe a solução fina à grossa e calcula erros e ordens | estudar a convergência com $a=b=1$ |
| `arquivos-roteiro-simulacoes/test_autoconvergencia.py` | novo | testes sintéticos da rotina de erro e ordem | verificar a automação independentemente do solver |

## Resumo histórico das diferenças linha a linha

As contagens e o diff arquivado abaixo descrevem a adaptação anterior à
revisão de robustez. Foram preservados como referência, não regenerados para
reescrever a história. Os ajustes posteriores, sem mudança das instruções
Fortran, estão em [`REVISAO-DE-ROBUSTEZ.md`](REVISAO-DE-ROBUSTEZ.md).

| Arquivo | Linhas alteradas | O que muda, em resumo |
| --- | --- | --- |
| `setrun.py` | +8 / −8 | domínio de $[-1,1]$ para $[-2,2]$; 2048 células; três equações e três ondas; limitador MC nas três famílias; 64 intervalos de saída; `source_split = 1` |
| `setprob.f90` | 0 / 0 | nenhuma alteração; o caso da raiz mantém a leitura de $\rho$, $K$ e $\beta$ |
| `qinit.f90` | +11 / −2 | preenche as três componentes com a gaussiana e sua derivada |
| `setplot.py` | +30 / −6 | rótulos e visualização direta de $u$ e $u_t$ |
| `Makefile` | +6 / −2 | aponta para `rp1_telegraph.f90` em vez de `rp1_acoustics.f90`; a revisão posterior corrige o interpretador para `CLAW_PYTHON ?= python3` |
| `src1.f90` | +12 / −11 | substitui a rotina vazia do pacote pela atualização de $u$ |
| `solver-referencia/rp1_telegraph.f90` | +57 / −34 | solucionador de três ondas, com autovalores $-c$, $0$ e $c$, e cabeçalho comentado atualizado |

O diff unificado completo, com o número de cada linha alterada, está em
[`docs/DIFERENCAS-EM-RELACAO-AO-UPSTREAM.diff`](DIFERENCAS-EM-RELACAO-AO-UPSTREAM.diff).

## Arquivos adicionados ao repositório

Além das adaptações acima, o trabalho reúne arquivos que **não existem** no
pacote original:

| Arquivo | Onde deve ficar | Por quê |
| --- | --- | --- |
| `solver-referencia/rp1_telegraph.f90` | `$CLAW/riemann/src/` | o `Makefile` procura o solucionador fora da pasta do exemplo |
| `gerar_figuras_caso1.py` | raiz | gera as figuras 6.1 e 6.2 a partir das séries `output_malha_*` |
| `convergencia_caso1.py` | raiz | calcula erros e ordens do Caso 1 contra a solução de d'Alembert |
| `arquivos-roteiro-simulacoes/setrun.py` | pasta da bateria | recebe $c$, $a$, $b$, $\beta$ e $x_0$ como argumentos |
| `arquivos-roteiro-simulacoes/{qinit,setprob,src1}.f90` | pasta da bateria | condição inicial deslocada e fonte com os dois coeficientes |
| `arquivos-roteiro-simulacoes/rp1_telegraph.f90` | permanece na pasta da bateria | mesma solução de Riemann, com $c$, $a$ e $b$ lidos do modelo; o `Makefile` local compila este arquivo |
| `arquivos-roteiro-simulacoes/executar_casos.py` | pasta da bateria | executa os Casos 2 a 8 e registra metadados |
| `arquivos-roteiro-simulacoes/gerar_figuras_comparativas.py` | pasta da bateria | gera as figuras 6.3 e 6.5 a 6.13 e os dados das tabelas 6.2 a 6.7 |
| `arquivos-roteiro-simulacoes/sensibilidade.py` | pasta da bateria | gera a figura 6.4 com d’Alembert amostrada e os dados da tabela 6.8 |
| `arquivos-roteiro-simulacoes/autoconvergencia.py` | pasta da bateria | executa as sete malhas e gera as figuras 6.14 a 6.16 e a tabela 6.9 |
| `reproduzir.py` | raiz | executa os quatro estudos e compara os CSVs com os resultados de referência |
| `tests/test_rp1.f90` | pasta de testes | testa diretamente o solucionador de Riemann da bateria |
| `arquivos-roteiro-simulacoes/test_autoconvergencia.py` | pasta da bateria | testes sintéticos da automação |

O mapa entre cada figura e tabela da monografia e o script que a gera está em
[`docs/MAPA-DE-FIGURAS.md`](MAPA-DE-FIGURAS.md).

## O que não foi modificado

As rotinas numéricas do *Clawpack* (`classic/src/1d/*`), as rotinas de
condição de contorno, o formato dos arquivos de saída e a estrutura de
`data`/`setrun`/`setplot` foram utilizados como distribuídos pelo pacote. As
figuras dos resultados foram produzidas por scripts próprios, a partir das
saídas em texto do solver.

## Como reproduzir

Siga o [guia de reprodução](../COMO-REPRODUZIR.md) para instalar o Clawpack,
configurar o solucionador do Caso 1 e executar `python reproduzir.py` na raiz.
O guia também traz os comandos de cada estudo e os destinos das saídas brutas.
