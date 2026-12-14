#!/usr/bin/env python3
"""Reproduz a comparação de amplitudes e a referência amostrada do Caso 3."""

import argparse
import csv
import math
from pathlib import Path

import executar_casos as casos
from gerar_figuras_comparativas import PRIMEIRO_TEMPO_AMPLITUDE, estilo, frame_data


MALHAS = (400, 800, 1024, 1600)
CONFIGURACOES = ((0, -1, 200, 0), (0, 0, 200, 0), (0, 1, 200, 0),
                 (1, -1, 25, 0), (1, -1, 200, 0))


def amostragem(dados, destino):
    # Referência pontual (não é a integral da solução sobre cada célula).
    base = (0, 0, 200, 0)
    _, x, _ = frame_data(dados, base, 0)
    serie = casos.read_amplitudes(dados / casos.run_id(base))
    referencia = []
    with (destino / 'amostragem.csv').open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['t', 'A_numerica', 'A_centros', 'numerica_menos_centros'])
        for t, a in serie:
            exata = max(0.5 * (math.exp(-200*(xi-2*t)**2) + math.exp(-200*(xi+2*t)**2))
                        for xi in x)
            out.writerow([t, a, exata, a-exata])
            if t >= PRIMEIRO_TEMPO_AMPLITUDE:
                referencia.append((t, exata))
    return referencia


def figura(dados, destino, referencia):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    estilo()
    fig, (perfil, amp) = plt.subplots(1, 2, figsize=(9.5, 4.1), layout='constrained')
    for p in casos.cases()[3]:
        _, x, u = frame_data(dados, p, 32)
        serie = casos.read_amplitudes(dados / casos.run_id(p))
        label = f'$b={p[1]:g}$'.replace('.', '{,}')
        perfil.plot(x, u, label=label, lw=1.7)
        amp.plot(*zip(*[(t, a) for t, a in serie if t >= PRIMEIRO_TEMPO_AMPLITUDE]),
                 lw=1.5, label=label)
    amp.plot(*zip(*referencia), '--', color='0.15', lw=1.2,
             label="d’Alembert nos centros ($b=0$)")
    perfil.set(xlabel='$x$', ylabel='$u(x,t)$', xlim=(-2, 2),
               title='Caso 3: perfis em $t=0{,}40$')
    amp.set(xlabel='$t$', ylabel=r'$A(t)=\max_i |u_i(t)|$',
            title='Amplitude máxima a partir de $t=0{,}05$')
    for ax in (perfil, amp):
        ax.grid(alpha=.25)
        for axis in (ax.xaxis, ax.yaxis):
            axis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}'.replace('.', ',')))
    perfil.legend(loc='upper center')
    amp.legend(loc='upper center', bbox_to_anchor=(.5, -.2), ncol=2, fontsize=10)
    fig.savefig(destino / 'fig_caso3_amostragem.pdf', bbox_inches='tight')
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--saida', required=True, type=Path, help='Nova pasta para as simulações')
    args = parser.parse_args()
    raiz = args.saida.resolve()
    raiz.mkdir(parents=True, exist_ok=False)
    exe = casos.ensure_executable()
    origem = casos.build_provenance(exe)
    linhas = []
    for n in MALHAS:
        pasta = raiz / f'malha_{n}'
        pasta.mkdir()
        valores = []
        for p in CONFIGURACOES:
            d = casos.simulate(exe, pasta, p, n, origem)
            valores.append(casos.read_amplitudes(d)[-1][1])
        menos, zero, mais, largo, estreito = valores
        linhas.append([n, *valores, menos-zero, mais-zero, mais-menos, largo-estreito])
        if n == 400:
            # Curva intermediária da figura original, fora da comparação entre malhas.
            casos.simulate(exe, pasta, (0, .5, 200, 0), n, origem)

    resumo = raiz / 'resumo'
    resumo.mkdir()
    with (resumo / 'sensibilidade.csv').open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['N', 'A_bm1', 'A_b0', 'A_b1', 'A_beta25', 'A_beta200',
                      'bm1_menos_b0', 'b1_menos_b0', 'b1_menos_bm1', 'beta25_menos_beta200'])
        out.writerows(linhas)
    dados = raiz / 'malha_400'
    figura(dados, resumo, amostragem(dados, resumo))
    print(f'Resultados: {resumo}')


if __name__ == '__main__':
    main()
