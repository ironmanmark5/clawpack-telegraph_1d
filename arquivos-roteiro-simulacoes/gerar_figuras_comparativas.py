#!/usr/bin/env python3
"""Monta as comparações dos Casos 2–8 a partir de simulações já concluídas.

Cria uma pasta figuras_comparativas dentro do diretório de dados. Não executa
simulações e não inclui o estudo de convergência do Caso 1.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
from pathlib import Path

from executar_casos import ROOT, cases, complete, read_amplitudes, read_frame, run_id


ZERO = (0, 0, 200, 0)
CASE4 = [ZERO, (1, 0, 200, 0), (0, 1, 200, 0), (1, 1, 200, 0)]
CASE5 = [(1, b, 200, 0) for b in (-1, 0, 1)]
CASE6 = (0.5, -1, 25, 0.5)
CASE6_SHIFT_COMPARISON = (1, -1, 200, 0.5)
FRAMES = (16, 32, 48, 64)


def path_for(data_dir: Path, params: tuple[float, float, float, float]) -> Path:
    return data_dir / run_id(params)


def frame_data(data_dir: Path, params: tuple[float, float, float, float], frame: int):
    time, x, q = read_frame(path_for(data_dir, params), frame)
    if not math.isclose(time, frame*.8/64, rel_tol=0., abs_tol=1e-11):
        raise ValueError(f'Tempo divergente em {run_id(params)}, quadro {frame}')
    return time, x, [row[0] for row in q]


def check_same_grid(time, x, other_time, other_x) -> None:
    if (len(x) != len(other_x)
            or not math.isclose(time, other_time, rel_tol=0., abs_tol=1e-11)
            or any(not math.isclose(a, b, rel_tol=0., abs_tol=1e-11)
                   for a, b in zip(x, other_x))):
        raise ValueError('Curvas em malhas/tempos diferentes nao podem ser subtraidas.')


def run_label(params: tuple[float, float, float, float], *, detail: str = 'ab') -> str:
    a, b, beta, x0 = params
    if detail == 'full':
        return rf'$a={a:g},\ b={b:g},\ \beta={beta:g},\ x_0={x0:g}$'
    if detail == 'beta':
        return rf'$\beta={beta:g}$'
    if detail == 'initial':
        return rf'$\beta={beta:g},\ x_0={x0:g}$'
    return rf'$a={a:g},\ b={b:g}$'


def save(fig, destination: Path, name: str) -> None:
    fig.savefig(destination / f'{name}.png', dpi=220, bbox_inches='tight')
    fig.savefig(destination / f'{name}.pdf', bbox_inches='tight')
    import matplotlib.pyplot as plt
    plt.close(fig)


PRIMEIRO_TEMPO_AMPLITUDE = 0.05
"""As curvas de A(t) começam depois da separação inicial dos pulsos.

No primeiro instante a amplitude vale aproximadamente 1, o pico da condição
inicial. Manter esse ponto comprime a escala e esconde as diferenças de
alguns milésimos que motivam as comparações de b.
"""


def estilo() -> None:
    """Tamanhos de fonte e de figura adequados à largura da monografia.

    As figuras entram no texto com 0,95 da largura da mancha, cerca de 14 cm.
    Com figura de 9 a 10 polegadas, a redução fica em torno de 60%, de modo
    que os rótulos chegam ao papel com aproximadamente 8 pt.
    """
    import matplotlib.pyplot as plt

    plt.rcParams.update({
        'font.size': 13,
        'axes.titlesize': 13,
        'axes.labelsize': 13,
        'xtick.labelsize': 11,
        'ytick.labelsize': 11,
        'legend.fontsize': 11,
        'axes.linewidth': 0.8,
        'figure.dpi': 160,
        'savefig.bbox': 'tight',
    })


def decorate(ax, *, xlabel: str, ylabel: str, title: str) -> None:
    ax.set(xlabel=xlabel, ylabel=ylabel, title=title)
    ax.grid(alpha=0.25)


def comparison(data_dir: Path, destination: Path, group, *, case: int,
               frame: int, name: str, detail: str = 'ab', note: str = '') -> None:
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4), layout='constrained')
    for params in group:
        time, x, u = frame_data(data_dir, params, frame)
        amplitude = read_amplitudes(path_for(data_dir, params))
        label = run_label(params, detail=detail)
        axes[0].plot(x, u, label=label, lw=1.8)
        instantes = [item[0] for item in amplitude if item[0] >= PRIMEIRO_TEMPO_AMPLITUDE]
        valores = [item[1] for item in amplitude if item[0] >= PRIMEIRO_TEMPO_AMPLITUDE]
        axes[1].plot(instantes, valores, label=label, lw=1.8)
    decorate(axes[0], xlabel='$x$', ylabel='$u(x,t)$',
             title=f'Caso {case}: perfis em $t={time:.1f}$')
    decorate(axes[1], xlabel='$t$', ylabel=r'$A(t)=\max_i |u_i(t)|$',
             title=rf'Amplitude máxima a partir de $t={PRIMEIRO_TEMPO_AMPLITUDE:.2f}$'
                   .replace('.', '{,}'))
    axes[0].set_xlim(-2, 2)
    for ax in axes:
        ax.legend(framealpha=0.95)
    if note:
        fig.suptitle(note)
    save(fig, destination, name)


def initial_profiles(data_dir: Path, destination: Path, group, *, name: str,
                     title: str, detail: str) -> None:
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7.5, 4.2), layout='constrained')
    for params in group:
        _, x, u = frame_data(data_dir, params, 0)
        ax.plot(x, u, lw=1.8, label=run_label(params, detail=detail))
    decorate(ax, xlabel='$x$', ylabel='$u(x,0)$', title=title)
    ax.set_xlim(-2, 2)
    ax.legend()
    save(fig, destination, name)


def case6_evolution(data_dir: Path, destination: Path) -> None:
    """Cinco instantes do Caso 6, com rótulos legíveis na largura do TCC."""
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 3, figsize=(9.5, 5.6), sharex=True, sharey=True,
                             layout='constrained')
    fig.get_layout_engine().set(w_pad=0.045, h_pad=0.06,
                                wspace=0.035, hspace=0.06)
    for ax, frame in zip(axes.flat, (0, *FRAMES)):
        time, x, u = frame_data(data_dir, CASE6, frame)
        ax.plot(x, u, color='#0072B2', lw=1.8)
        decorate(ax, xlabel='$x$', ylabel='$u$', title=f'$t={time:.1f}$')
        ax.set(xlim=(-2, 2), ylim=(-0.05, 1.05))
        ax.set_xlabel('$x$', fontsize=14, labelpad=2)
        ax.set_ylabel('$u$', fontsize=14, labelpad=3)
        ax.set_title(f'$t={time:.1f}$', fontsize=14, pad=5)
        ax.set_xticks([-2, -1, 0, 1, 2])
        ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
        ax.tick_params(axis='both', labelsize=12, pad=2)
        ax.tick_params(axis='x', labelbottom=True)
        if frame == 64:
            ax.axvline(2, color='#D55E00', ls='--', lw=1.2)
    axes.flat[-1].axis('off')
    save(fig, destination, 'caso_6_evolucao')


def case8_panels(data_dir: Path, destination: Path, frame: int) -> None:
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(3, 2, figsize=(9.5, 7.8), sharex='col',
                             layout='constrained')
    for row, a in enumerate((0, 1, 2)):
        for b in (-1, 0, 1):
            params = (a, b, 200, 0)
            time, x, u = frame_data(data_dir, params, frame)
            amplitude = read_amplitudes(path_for(data_dir, params))
            color = {-1: '#0072B2', 0: '#E69F00', 1: '#009E73'}[b]
            axes[row, 0].plot(x, u, color=color, lw=1.7,
                              label=rf'$b={b:g}$')
            instantes = [item[0] for item in amplitude if item[0] >= PRIMEIRO_TEMPO_AMPLITUDE]
            valores = [item[1] for item in amplitude if item[0] >= PRIMEIRO_TEMPO_AMPLITUDE]
            axes[row, 1].plot(instantes, valores,
                              color=color, lw=1.7, label=rf'$b={b:g}$')
        decorate(axes[row, 0], xlabel='$x$', ylabel='$u$',
                 title=rf'$a={a:g}$: perfis em $t={time:.1f}$')
        decorate(axes[row, 1], xlabel='$t$', ylabel=r'$A(t)$',
                 title=rf'$a={a:g}$: amplitude máxima')
        axes[row, 0].set_xlim(-2, 2)
        axes[row, 0].legend(framealpha=0.95)
        axes[row, 1].legend(framealpha=0.95)
    fig.suptitle('Caso 8: comparação dos três valores de $b$ para cada $a$')
    save(fig, destination, f'caso_8_por_a_t{time:.1f}'.replace('.', 'p'))


def differences_from_b0(data_dir: Path, destination: Path) -> None:
    """Evidencia o efeito pequeno de b quando curvas completas se sobrepõem."""
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(3, 2, figsize=(9.5, 7), sharex=True,
                             layout='constrained')
    for row, a in enumerate((0, 1, 2)):
        for col, frame in enumerate((32, 64)):
            time, x, baseline = frame_data(data_dir, (a, 0, 200, 0), frame)
            for b, color in ((-1, '#0072B2'), (1, '#009E73')):
                other_time, other_x, u = frame_data(data_dir, (a, b, 200, 0), frame)
                check_same_grid(time, x, other_time, other_x)
                axes[row, col].plot(x, [value - base for value, base in zip(u, baseline)],
                                    label=rf'$b={b:g}$', color=color, lw=1.8)
            axes[row, col].axhline(0, color='0.35', lw=0.8)
            decorate(axes[row, col], xlabel='$x$',
                     ylabel=r'$u_{a,b}(x,t)-u_{a,0}(x,t)$',
                     title=rf'$a={a:g},\ t={time:.1f}$')
            axes[row, col].set_xlim(-2, 2)
            axes[row, col].legend()
    fig.suptitle('Caso 8: alteração do perfil causada por mudar $b$ com $a$ fixo')
    save(fig, destination, 'caso_8_diferencas_vs_b0')


def amplitude_rows(data_dir: Path, group, *, case: int):
    rows = []
    for params in group:
        a, b, beta, x0 = params
        amplitudes = read_amplitudes(path_for(data_dir, params))
        for frame in FRAMES:
            time, amplitude = amplitudes[frame]
            rows.append([case, run_id(params), a, b, beta, x0,
                         f'{time:.1f}', f'{amplitude:.16g}'])
    return rows


def write_amplitudes(data_dir: Path, destination: Path, groups: dict[int, list]) -> None:
    with (destination / 'amplitudes_tempos_comuns.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['caso', 'id', 'a', 'b', 'beta', 'x0', 't', 'A_max_abs_u'])
        for case, group in groups.items():
            writer.writerows(amplitude_rows(data_dir, group, case=case))

    for frame in (32, 64):
        time = 0.8 * frame / 64
        filename = f'caso_8_t{str(time).replace(".", "p")}_matriz.csv'
        with (destination / filename).open('w', newline='') as stream:
            writer = csv.writer(stream, lineterminator='\n')
            writer.writerow(['a \\ b', -1, 0, 1])
            for a in (0, 1, 2):
                writer.writerow([a, *(
                    f'{read_amplitudes(path_for(data_dir, (a, b, 200, 0)))[frame][1]:.16g}'
                    for b in (-1, 0, 1)
                )])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dados', type=Path, default=ROOT / 'resultados',
                        help='Pasta com as simulações completas.')
    parser.add_argument('--destino', type=Path,
                        help='Pasta dos graficos/CSVs; padrao: <dados>/figuras_comparativas.')
    args = parser.parse_args()
    data_dir = args.dados.expanduser().resolve()
    groups = cases()
    required = dict.fromkeys([p for group in groups.values() for p in group])
    missing = [run_id(p) for p in required if not complete(path_for(data_dir, p), p)]
    if missing:
        parser.error('Simulações ausentes ou incompletas: ' + ', '.join(missing))
    resolutions = {json.loads((path_for(data_dir, p) / 'parametros.json').read_text())['num_cells']
                   for p in required}
    if len(resolutions) != 1:
        parser.error('As comparacoes exigem uma mesma resolucao em todas as configuracoes.')

    destination = (args.destino.expanduser().resolve() if args.destino
                   else data_dir / 'figuras_comparativas')
    destination.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault('MPLCONFIGDIR', str(data_dir / '.mplconfig'))
    import matplotlib
    matplotlib.use('Agg')
    estilo()

    for case in (2, 3):
        for frame in (32, 64):
            comparison(data_dir, destination, groups[case], case=case, frame=frame,
                       name=f'caso_{case}_t{str(frame * 0.0125).replace(".", "p")}')

    for frame in (32, 64):
        suffix = str(frame * 0.0125).replace('.', 'p')
        comparison(data_dir, destination, CASE4, case=4, frame=frame,
                   name=f'caso_4_quatro_configuracoes_t{suffix}')
        comparison(data_dir, destination, CASE5, case=5, frame=frame,
                   name=f'caso_5_comparacao_b_t{suffix}')

    initial_profiles(data_dir, destination, [ZERO, CASE6],
                     name='caso_6_condicoes_iniciais',
                     title='Caso 6: pulso deslocado e condição de referência',
                     detail='initial')
    case6_evolution(data_dir, destination)
    comparison(data_dir, destination,
               [(1, -1, 200, 0), CASE6_SHIFT_COMPARISON], case=6,
               frame=32,
               name='caso_6_versus_caso_5_t0p4',
               note='Comparação controlada: a=1, b=-1 e beta=200; somente x0 muda de 0 para 0,5.',
               detail='initial')

    initial_profiles(data_dir, destination, groups[7],
                     name='caso_7_condicoes_iniciais',
                     title='Caso 7: larguras iniciais com a=1 e b=-1',
                     detail='beta')
    for frame in (32, 64):
        comparison(data_dir, destination, groups[7], case=7, frame=frame,
                   name=f'caso_7_beta_t{str(frame * 0.0125).replace(".", "p")}',
                   detail='beta')

    for frame in (32, 64):
        case8_panels(data_dir, destination, frame)
    differences_from_b0(data_dir, destination)
    write_amplitudes(data_dir, destination, groups)
    num_cells = json.loads((path_for(data_dir, ZERO) / 'parametros.json').read_text())['num_cells']
    (destination / 'LEIA-ME.md').write_text(
        '# Figuras comparativas dos Casos 2–8\n\n'
        'Geradas por `gerar_figuras_comparativas.py` a partir das saídas brutas '
        f'do Clawpack, com N={num_cells} células. Cada figura tem versões PNG e PDF. '
        'A tabela `amplitudes_tempos_comuns.csv` usa t=0,2; 0,4; 0,6; 0,8. '
        'As duas matrizes do Caso 8 organizam A(t) por linha a e coluna b.\n\n'
        'As curvas de amplitude começam em t=0,05, inclusive. A Figura 6.4 '
        'com a referência de d’Alembert é gerada por `sensibilidade.py`.\n\n'
        'No Caso 6, a trajetória x=0,5+2t alcança o contorno direito em t=0,75. '
        'Essa estimativa não determina o início de possíveis reflexões. '
        'A comparação adicional do Caso 6 com o Caso 5 mantém a=1, b=-1 e '
        'beta=200, mudando somente x0 de 0 para 0,5.\n\n'
        'O Caso 1 permanece reservado para o estudo de validação e convergência.\n'
    )
    print(f'Figuras e tabelas salvas em {destination}')


if __name__ == '__main__':
    main()
