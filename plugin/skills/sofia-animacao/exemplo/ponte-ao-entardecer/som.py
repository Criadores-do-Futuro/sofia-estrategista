"""Foley e ambiente de "Ponte ao Entardecer" (8 s), sem música.
uso: SOFIA_SOM=<pasta som/ da skill> python3 som.py <pasta do filme>/som/foley.wav

A música vem da biblioteca de sons do site (som/trilha.wav, pelo mixar.mjs). Aqui: vento do carro, motor (longe no
plano aberto, perto dentro do carro), o sopro antes do corte, a roupa no aceno e no toque, o riso e as gaivotas.
"""
import os
import sys

sys.path.insert(0, os.environ.get('SOFIA_SOM', os.path.dirname(os.path.abspath(__file__))))
from sintetizador import Mesa, gaivota, motor, respiro, sopro, tecido, vento  # noqa: E402

DUR = 8.0
CUE = {'cut1': 3.2, 'wave': 3.55, 'reach': 5.0, 'cut2': 5.6, 'touch': 5.78, 'smile': 6.4}
m = Mesa(DUR)

# ambiente e efeitos
m.cama(0, DUR, vento, 0.4, entra=0.8, sai=1.2)
m.cama(0, CUE['cut1'] + 0.2, motor, 0.1, entra=0.8, sai=0.3)
m.cama(CUE['cut1'], DUR, motor, 0.22, entra=0.1, sai=1.2)
m.efeito(CUE['cut1'] - 0.35, sopro(0.8, True), 0.5)
m.efeito(CUE['wave'], tecido(0.5), 0.35, pan=-0.5)
m.efeito(CUE['wave'] + 0.15, respiro(0.5, riso=True), 0.3, pan=-0.4)
m.efeito(CUE['reach'], tecido(0.6, semente=21), 0.3, pan=0.1)
m.efeito(CUE['touch'], tecido(0.25, semente=22), 0.25, pan=0.2)
for k in range(2):
    m.efeito(0.9 + k * 0.9, gaivota(0.3, semente=30 + k), 0.25, pan=-0.6 + k * 0.3)

m.gravar(sys.argv[1] if len(sys.argv) > 1 else 'foley.wav', sai=1.0)
