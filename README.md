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

O Classic ajusta o passo de tempo para manter a CFL próxima de 0,9. Se a CFL
ultrapassa 1, ele descarta a tentativa e repete o passo com um intervalo menor.
Os 65 quadros são gravados em instantes fixos, de 0 a 0,8.

```mermaid
---
config:
  flowchart:
    curve: rounded
    wrappingWidth: 380
    nodeSpacing: 44
    rankSpacing: 24
    padding: 10
---
flowchart TD
    accTitle: Fluxo da simulação no Classic Clawpack
    accDescr: Python prepara os dados. O Classic inicializa a solução, repete os passos que excedem o limite de CFL e grava os quadros programados. Python analisa as saídas.

    entrada(["<b>Python · setrun.py</b><br/>claw.data e setprob.data"]):::python
    inicio("<b>Classic Clawpack · Fortran</b><br/>setprob lê os parâmetros e qinit inicializa Q<br/>out1 grava o quadro inicial"):::classic
    passo("<b>Avanço de um passo</b><br/>bc1 · condições de contorno<br/>step1 · propagação com rp1 e limitador MC<br/>src1 · integração da fonte"):::classic
    cfl{{"CFL ≤ 1?"}}:::teste
    repetir("<b>Passo rejeitado</b><br/>Restaurar Q e t<br/>Reduzir Δt"):::rejeitado
    retorno(["Retomar o cálculo"]):::classic
    tempo{{"Atingiu o instante de saída?"}}:::teste
    gravar("<b>out1 · Gravar quadro</b><br/>fort.qNNNN e fort.tNNNN"):::classic
    fim{{"Último quadro?"}}:::teste
    analise(["<b>Python · Análise</b><br/>Perfis, amplitudes e convergência"]):::python

    entrada --> inicio --> passo --> cfl
    cfl -->|Sim| tempo
    tempo -->|Sim| gravar --> fim
    fim -->|Sim| analise
    cfl -->|Não| repetir --> retorno
    tempo -->|Não| retorno
    fim -->|Não| retorno
    retorno --> passo

    classDef python fill:#2da44e18,stroke:#2da44e,stroke-width:2px
    classDef classic fill:#388bfd12,stroke:#388bfd,stroke-width:1.5px
    classDef teste fill:#bf870018,stroke:#bf8700,stroke-width:1.5px
    classDef rejeitado fill:#f8514912,stroke:#da3633,stroke-dasharray:5 3
    linkStyle 7,8 stroke:#e5534b,stroke-width:1.5px
    linkStyle 9,10,11 stroke:#388bfd,stroke-width:1.5px
```

## Código, dados e citação

- [Parâmetros dos Casos 2–8](arquivos-roteiro-simulacoes/README.md) e [dicionário dos dados](docs/DADOS-E-NOMENCLATURA.md).
- [Adaptações do Clawpack](docs/ALTERACOES-EM-RELACAO-AO-CLAWPACK.md) e [testes de robustez](docs/REVISAO-DE-ROBUSTEZ.md).
- [Resumo expandido do VII CoBICET (2026)](publicacoes/cobicet-2026-resumo-expandido.pdf), de D. B. F. da Silva e J. Bertoco.
- [Como citar o repositório](CITATION.cff) · [Créditos e referência do Clawpack](CREDITS.md) · [Licença BSD de três cláusulas](LICENSE).
