# Simulações dos Casos 2 a 8

Esta pasta reúne a bateria paramétrica, a sensibilidade das amplitudes e a
autoconvergência. Para reproduzir também o Caso 1 e conferir os quatro estudos
com um comando, veja o [guia de reprodução](../COMO-REPRODUZIR.md).

## Proveniência e licença

`qinit.f90` e `setrun.py` foram adaptados do exemplo Classic correspondente da árvore do [Clawpack](https://github.com/clawpack/clawpack), projeto dos Clawpack Developers. O código-fonte original é distribuído sob a licença BSD 3-Clause; uma cópia dos avisos e termos está em [`LICENSE-CLAWPACK.txt`](LICENSE-CLAWPACK.txt). As rotinas específicas da equação do telégrafo foram fornecidas pela orientadora ou desenvolvidas/adaptadas para este projeto.

## Como executar

Após a instalação descrita no guia, execute a partir da raiz do repositório:

```bash
cd arquivos-roteiro-simulacoes
python3 executar_casos.py --dry-run
python3 executar_casos.py --saida resultados/reproducao_nova
python3 gerar_figuras_comparativas.py --dados resultados/reproducao_nova
```

Requisitos: `gfortran`, `make`, Python 3.9+, `matplotlib` 3.6+ e a árvore completa do Clawpack. Configure `CLAW` e `PYTHONPATH` como no [guia](../COMO-REPRODUZIR.md). A localização dentro da árvore permite descoberta automática. Também é possível compilar separadamente com `make .exe`. Um teste isolado pode ser feito com `python3 executar_casos.py --casos 2 --saida resultados/teste_novo`.

Para repetir todos os casos com 1024 células e preservar a bateria original de 400 células:

```bash
python3 executar_casos.py --celulas 1024 --saida resultados/malha_1024
python3 gerar_figuras_comparativas.py --dados resultados/malha_1024
```

O executor registra a resolução em `parametros.json` e `resumo.csv` e a confere no frame inicial antes de reutilizar uma execução.

O comando direto `python3 setrun.py` usa 1024 células. O executor dos Casos 2–8 mantém 400 como padrão e passa explicitamente o valor escolhido por `--celulas`.

Cada chamada de simulação recompila o executável `xclaw` a partir dos fontes Classic Clawpack e das rotinas desta pasta. Cada conjunto único de parâmetros é executado uma única vez por bateria. Novas saídas registram hashes dos fontes, do binário e dos dados. Uma execução só é reutilizada quando essas identificações e as validações dos quadros coincidem. Saídas históricas sem proveniência suficiente continuam disponíveis para análise, mas o executor exige outra `--saida` em vez de presumir que vieram do código atual. Não se apagam dados nem se completam manifestos antigos retrospectivamente. Não é necessário editar `setrun.py` entre casos.

Dentro do destino de `--saida`, cada configuração tem uma pasta com os quadros
`fort.*`, entradas, metadados, amplitudes, perfis e log. `casos.json` relaciona
os casos às configurações e `resumo.csv` registra as amplitudes em 0,4 e 0,8.
`figuras/` contém gráficos de cada caso. Consulte o
[dicionário de dados](../docs/DADOS-E-NOMENCLATURA.md) para os formatos.

O último comando lê a bateria completa e grava os gráficos e tabelas em
`<dados>/figuras_comparativas/`. Para reanalisar sem substituir esses produtos,
acrescente `--destino outra_pasta`. O gerador confere tempos, geometria,
resolução e amplitudes; ele precisa dos quadros brutos produzidos pelo executor.

## Sensibilidade da amplitude e amostragem de d'Alembert

Nesta pasta, escolha um destino novo. O programa recompila o executável e
valida as saídas pelo mesmo procedimento de `executar_casos.py`:

```bash
python3 sensibilidade.py --saida output_sensibilidade
```

Para cada malha (400, 800, 1024 e 1600 células), são comparados os valores de
`b = -1, 0, 1` com `a = 0, beta = 200` e de `beta = 25, 200` com `a = 1, b = -1`.
O centro é `x0 = 0`. A execução adicional com `b = 0.5` e 400 células completa
a figura do Caso 3. Em `resumo/`, `sensibilidade.csv` contém os máximos de
`|u|` em `t = 0.8` e suas diferenças antes do arredondamento. `amostragem.csv`
compara o máximo numérico com o da solução de d'Alembert nos centros das
células em cada uma das 65 saídas de `a = b = 0`. A figura em PDF mostra
as séries a partir de `t = 0.05`. Os [resultados de referência](../resultados/sensibilidade/)
incluem esses três arquivos.

## Teste do solucionador de Riemann

O teste abaixo deve imprimir `rp1: OK`. Ele não executa o Clawpack.

```bash
mkdir -p ../reproducoes/testes
gfortran -fcheck=all -ffpe-trap=invalid,zero,overflow ../tests/test_rp1.f90 rp1_telegraph.f90 -o ../reproducoes/testes/test_rp1
../reproducoes/testes/test_rp1
```

## Parâmetros

Todos os casos usam c=2, domínio [-2,2], N=400 por padrão (ou o valor de `--celulas`), tempo final 0,8, 64 intervalos de saída, correção hiperbólica de segunda ordem com limitador MC, `source_split=1` e contornos por extrapolação. A fonte permanece ativa até quando a=b=0 porque também atualiza u por u_t. Os nomes a, b, beta e x0 aparecem nos diretórios para rastrear cada execução.

| Caso | a | b | beta | x0 |
| --- | --- | --- | --- | --- |
| 2 | 0; 0,5; 1; 2 | 0 | 200 | 0 |
| 3 | 0 | 0; 0,5; 1 | 200 | 0 |
| 4 | 1 | 1 | 200 | 0 |
| 5 | 1 | -1 | 200 | 0 |
| 6 | 0,5 | -1 | 25 | 0,5 |
| 7 | 1 | -1 | 25; 50; 100; 200 | 0 |
| 8 | 0; 1; 2 | -1; 0; 1 | 200 | 0 |

São 16 configurações únicas, incluindo uma execução auxiliar para comparar
com o Caso 5 alterando somente o centro: `a=1`, `b=-1`, `beta=200`, `x0=0`
e `x0=0,5`. O Caso 6 do roteiro usa `z=x-x0` na gaussiana e na derivada
espacial. A trajetória `x=0,5+2t` chega à fronteira direita em `t=0,75`;
isso não determina o início da influência do contorno.

O script mede `A(t)=max_i |u_i(t)|`, máximo discreto das aproximações de médias celulares representadas nos centros. Não calcula a solução analítica para a e b não nulos. As figuras diretas e as figuras comparativas têm finalidades distintas; as comparativas também isolam configurações dos Casos 4 a 6.

## Autoconvergência e resumo expandido

O experimento combinado de erros e ordem de convergência possui automação própria, separada dos Casos 2–8. Usa sete malhas (`32,64,128,256,512,1024,2048`) e compara médias celulares por restrição conservativa, com `c=2`, `a=1`, `b=1`, `beta=200` e `x0=0`.

- [Metodologia, verificações e comandos de reprodução](AUTOCONVERGENCIA.md).
- [Relatório com os resultados calculados](resultados_autoconvergencia/RELATORIO.md).
- [Tabela de erros e ordens em CSV](resultados_autoconvergencia/autoconvergencia.csv).
- [Resumo expandido em PDF e LaTeX para a orientação](resumo_autoconvergencia/README.md).

As saídas brutas e os executáveis permanecem locais; o repositório inclui os resultados agregados, figuras e metadados. Em um clone novo, execute a autoconvergência para gerar as sete simulações antes de usar `--somente-analisar`. Qualquer branch pode ser usada; seu nome é apenas registrado como procedência. Comentários revisados mudam os hashes dos fontes: use uma pasta nova para uma nova bateria e preserve o arquivo histórico.
