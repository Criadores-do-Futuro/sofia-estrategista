"""Som do filme. uso: SOFIA_SOM=<pasta som/ da skill> python3 som.py <saida.wav>"""
import os
import sys

sys.path.insert(0, os.environ.get('SOFIA_SOM', os.path.dirname(os.path.abspath(__file__))))
from sintetizador import Mesa, kalimba, nota, vento  # noqa: E402

DUR = 10.0
m = Mesa(DUR)
m.acordes([(0.2, 5, 'D', 'add9'), (5, 5, 'G', 'maj7')], volume=0.3)
for k, n in enumerate(['F#5', 'A5', 'B5', 'A5']):
    m.musica(0.6 + k * 0.7, kalimba(nota(n)), 0.2)
m.cama(0, DUR, vento, 0.3)
m.gravar(sys.argv[1] if len(sys.argv) > 1 else 'som.wav')
