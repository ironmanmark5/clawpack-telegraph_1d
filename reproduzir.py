#!/usr/bin/env python3
"""Reproduz os quatro estudos e compara os CSVs com as referências do repositório."""
import argparse
import csv
import json
import math
import os
from pathlib import Path
import subprocess
import sys

RAIZ = Path(__file__).resolve().parent
BATERIA = Path('arquivos-roteiro-simulacoes')
MALHAS = (128, 256, 512, 1024, 2048)


def executar(saida):
    if saida.exists():
        raise ValueError(f'Destino já existe: {saida}. Escolha outra --saida ou use --somente-conferir.')
    env = dict(os.environ, CLAW_PYTHON=sys.executable, MPLBACKEND='Agg',
               PYTHONDONTWRITEBYTECODE='1')
    env.setdefault('FC', 'gfortran')
    subprocess.run(['./verificar-ambiente.sh'], env=env, cwd=RAIZ, check=True)
    saida.mkdir(parents=True)

    def rodar(script, *args):
        subprocess.run([sys.executable, '-B', script, *args], env=env, cwd=RAIZ, check=True)

    print('1/4 — Verificação com d’Alembert', flush=True)
    dados = saida / 'caso1'
    for n in MALHAS:
        rodar('executar_caso1.py', str(n), '--sem-plots', '--destino', dados)
    series = [dados / f'output_malha_{n}' for n in MALHAS]
    for tempo, nome in [('0.4', 'convergencia_caso1'), ('0.2', 'caso1_t02'), ('0.8', 'caso1_t08')]:
        rodar('convergencia_caso1.py', '--dirs', *series, '--tempo', tempo,
              '--saida', saida / 'resultados' / nome)
    rodar('gerar_figuras_caso1.py', '--dados', dados, '--destino', saida / 'resultados/figuras')

    print('2/4 — Casos 2 a 8', flush=True)
    casos = saida / BATERIA / 'resultados'
    rodar(BATERIA / 'executar_casos.py', '--celulas', '400', '--saida', casos)
    rodar(BATERIA / 'gerar_figuras_comparativas.py', '--dados', casos)

    print('3/4 — Sensibilidade e amostragem', flush=True)
    rodar(BATERIA / 'sensibilidade.py', '--saida', saida / 'sensibilidade')
    print('4/4 — Autoconvergência', flush=True)
    rodar(BATERIA / 'autoconvergencia.py', '--saida', saida / BATERIA / 'resultados_autoconvergencia')


def comparar_csv(referencia, novo):
    with referencia.open(newline='') as f, novo.open(newline='') as g:
        esperado, obtido = list(csv.reader(f)), list(csv.reader(g))
    if not esperado or len(esperado) != len(obtido) or esperado[0] != obtido[0]:
        raise ValueError(f'{novo}: cabeçalho ou número de linhas divergente')
    for i, (a, b) in enumerate(zip(esperado[1:], obtido[1:]), 2):
        if len(a) != len(b) or len(a) != len(esperado[0]):
            raise ValueError(f'{novo}:{i}: número de colunas divergente')
        for coluna, x, y in zip(esperado[0], a, b):
            if x == y:  # Inclui identificadores e campos indisponíveis ("NaN" ou vazios).
                continue
            try:
                if math.isclose(float(x), float(y), rel_tol=1e-8, abs_tol=1e-11):
                    continue
            except ValueError:
                pass
            raise ValueError(f'{novo}:{i}, coluna {coluna}: esperado {x!r}, obtido {y!r}')


def conferir(saida):
    casos = BATERIA / 'resultados'
    indice = casos / 'casos.json'
    grupos = json.loads((RAIZ / indice).read_text())
    ids = {nome for grupo in grupos.values() for nome in grupo}
    if len(ids) != 16 or json.loads((saida / indice).read_text()) != grupos:
        raise ValueError(f'{indice}: configurações divergentes dos Casos 2 a 8')
    arquivos = [
        Path('resultados/convergencia_caso1/convergencia_caso1.csv'),
        casos / 'resumo.csv',
        *(casos / nome / 'amplitude.csv' for nome in sorted(ids)),
        casos / 'figuras_comparativas/amplitudes_tempos_comuns.csv',
        casos / 'figuras_comparativas/caso_8_t0p4_matriz.csv',
        casos / 'figuras_comparativas/caso_8_t0p8_matriz.csv',
        BATERIA / 'resultados_autoconvergencia/autoconvergencia.csv',
    ]
    for arquivo in arquivos:
        comparar_csv(RAIZ / arquivo, saida / arquivo)
    for nome in ('sensibilidade.csv', 'amostragem.csv'):
        comparar_csv(RAIZ / 'resultados/sensibilidade' / nome, saida / 'sensibilidade/resumo' / nome)
    print(f'OK: casos.json e {len(arquivos) + 2} CSVs conferidos em {saida}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--saida', type=Path, default=Path('reproducoes/completa'),
                        help='Pasta nova para os resultados (padrão: reproducoes/completa)')
    parser.add_argument('--somente-conferir', action='store_true',
                        help='Apenas comparar uma reprodução já concluída, sem executar o solver')
    args = parser.parse_args()
    destino = args.saida.expanduser().resolve()
    try:
        if not args.somente_conferir:
            executar(destino)
        conferir(destino)
    except (OSError, ValueError, subprocess.CalledProcessError) as erro:
        parser.exit(1, f'Erro: {erro}\n')
