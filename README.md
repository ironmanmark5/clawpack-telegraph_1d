# Equação do telegrafista no Clawpack

Material computacional do TCC de **Diogo Barbosa Ferreira da Silva** (UFLA),
com orientação da **Profa. DSc. Juliana Bertoco**.

O [Classic Clawpack](https://www.clawpack.org/) resolve em Fortran a equação
$u_{tt}+a\,u_t=c^2u_{xx}+b\,u$. Os scripts Python configuram as simulações,
calculam erros e amplitudes e geram as figuras. O [fluxograma](#fluxo-da-simulação)
mostra como essas etapas se conectam. Todo o procedimento pode ser executado
sem acesso ao texto da monografia.

## Consultar os resultados

Os links abaixo abrem os dados de referência sem instalar o Clawpack.
O [mapa de figuras e tabelas](docs/MAPA-DE-FIGURAS.md) identifica o script e
as entradas de cada resultado.

| Estudo | Dados e figuras | Valor para conferência |
| --- | --- | --- |
| Caso 1: comparação com d’Alembert | [Erros e ordens](resultados/convergencia_caso1/convergencia_caso1.csv) · [Perfis](resultados/figuras/) | Ordem de $u$ em $t=0{,}40$: 0,987 entre 1024 e 2048 células |
| Casos 2–8: 16 configurações com 400 células | [Amplitudes](arquivos-roteiro-simulacoes/resultados/figuras_comparativas/amplitudes_tempos_comuns.csv) · [Figuras](arquivos-roteiro-simulacoes/resultados/figuras_comparativas/) | Caso 5: amplitude 0,33414 em $t=0{,}80$ |
| Sensibilidade e amostragem | [Quatro malhas](resultados/sensibilidade/sensibilidade.csv) · [65 instantes](resultados/sensibilidade/amostragem.csv) · [Figura 6.4](resultados/sensibilidade/fig_caso3_amostragem.pdf) | Diferença entre pulsos largo e estreito: 0,007207 → 0,003751 de 400 a 1600 células |
| Autoconvergência com $a=b=1$ | [Erros e ordens](arquivos-roteiro-simulacoes/resultados_autoconvergencia/autoconvergencia.csv) · [Relatório](arquivos-roteiro-simulacoes/resultados_autoconvergencia/RELATORIO.md) | Última trinca de malhas: 0,8454 para $u$ e 2,1573 para $u_t$ |

Entre 400 e 1600 células, a diferença de amplitude entre os pulsos no instante
final caiu cerca de 48%, com um pequeno aumento de 800 para 1024 células.
O passo de tempo também varia com a malha, portanto esse percentual não mede
apenas o erro espacial.

## Reproduzir os resultados

**No GitHub:** se não tiver permissão de escrita, crie um fork e habilite
Actions nele. Em **Actions → Reproduzir resultados → Run workflow**, execute
a [rotina manual](.github/workflows/reproduzir.yml). Ao final, baixe os CSVs
e gráficos em **Artifacts**.

**No Linux:** com Git, Make, gfortran e Python com `venv` (recomendado: 3.14),
comece em uma pasta de trabalho nova, sem espaços no caminho:

```bash
git clone --branch v5.14.0 --recurse-submodules https://github.com/clawpack/clawpack.git
export CLAW="$PWD/clawpack"
export PYTHONPATH="$CLAW${PYTHONPATH:+:$PYTHONPATH}"
git clone https://github.com/ironmanmark5/clawpack-telegraph_1d.git
cd clawpack-telegraph_1d
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n solver-referencia/rp1_telegraph.f90 "$CLAW/riemann/src/"
python reproduzir.py
```

O comando verifica o ambiente, executa **49 simulações** e compara o índice
dos casos e **24 CSVs** com as referências. Procure `OK: casos.json e 24 CSVs`
ao final. Os resultados novos ficam em `reproducoes/completa/`. Para repetir,
use outro destino, por exemplo `python reproduzir.py --saida reproducoes/segunda`.

Veja [Como reproduzir](COMO-REPRODUZIR.md) para executar apenas um estudo,
conferir tolerâncias ou diagnosticar falhas. Os arquivos brutos `fort.*` são
gerados localmente e não acompanham o clone.

## Fluxo da simulação

O fluxograma mostra como o Clawpack avança no tempo e decide quando repetir
um passo ou gravar um quadro para análise.

<p align="center">
  <a href="docs/fluxo-classic.svg">
    <img src="docs/fluxo-classic.svg" width="620" alt="Fluxograma: configuração em Python, inicialização e avanço em Fortran, controle de CFL, gravação dos quadros e análise em Python.">
  </a>
</p>

## Código, dados e citação

- [Parâmetros dos Casos 2–8](arquivos-roteiro-simulacoes/README.md) e [dicionário dos dados](docs/DADOS-E-NOMENCLATURA.md).
- [Adaptações do Clawpack](docs/ALTERACOES-EM-RELACAO-AO-CLAWPACK.md) e [testes de robustez](docs/REVISAO-DE-ROBUSTEZ.md).
- [Resumo expandido do VII CoBICET (2026)](publicacoes/cobicet-2026-resumo-expandido.pdf), de D. B. F. da Silva e J. Bertoco.
- [Como citar o repositório](CITATION.cff) · [Créditos e referência do Clawpack](CREDITS.md) · [Licença BSD de três cláusulas](LICENSE).
