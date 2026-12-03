"""Som de "Ponte ao Entardecer" (8 s). uso: SOFIA_SOM=<pasta som/ da skill> python3 som.py <saida.wav>

Ré maior, quente e curto: acorde aberto na ponte, sobe para o IV quando entramos no carro, um sino no toque e outro
no sorriso. Por baixo: vento do carro, motor (longe no plano aberto, perto dentro do carro) e gaivotas.
"""
import os
import sys

sys.path.insert(0, os.environ.get('SOFIA_SOM', os.path.dirname(os.path.abspath(__file__))))
from sintetizador import Mesa, brilho, gaivota, kalimba, motor, nota, respiro, sino, sopro, tecido, vento  # noqa: E402

DUR = 8.0
CUE = {'cut1': 3.2, 'wave': 3.55, 'reach': 5.0, 'cut2': 5.6, 'touch': 5.78, 'smile': 6.4}
m = Mesa(DUR)

# música
prog = [(0.2, CUE['cut1'] - 0.2, 'D', 'add9'), (CUE['cut1'], CUE['cut2'] - CUE['cut1'], 'G', 'maj7'), (CUE['cut2'], DUR - CUE['cut2'], 'D', 'add9')]
m.acordes(prog, volume=0.3)
m.arpejo(prog[1:], passo=0.25, volume=0.1)
for k, (dt, n) in enumerate([(0.0, 'F#5'), (0.6, 'A5'), (1.3, 'B5'), (2.1, 'A5')]):
    m.musica(0.5 + dt, kalimba(nota(n)), 0.22 - k * 0.02)
for k, n in enumerate(['D5', 'F#5', 'A5', 'D6']):
    m.musica(CUE['wave'] + 0.1 + k * 0.11, kalimba(nota(n)), 0.2)
m.musica(CUE['touch'], sino(nota('A5')), 0.34)
m.musica(CUE['touch'] + 0.14, sino(nota('D6')), 0.22)
m.musica(CUE['smile'], sino(nota('F#6'), 3.0), 0.2)
m.musica(CUE['smile'] - 0.1, brilho(1.6), 0.4)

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

m.gravar(sys.argv[1] if len(sys.argv) > 1 else 'som.wav', sai=1.0)
