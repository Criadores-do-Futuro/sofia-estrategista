"""Foley e ambiente do filme: o som do personagem e do lugar, sem música.

A música e os efeitos vêm da biblioteca de sons do site (som_buscar, som_salvar_video e mixar.mjs: som/trilha.wav).
Aqui entra só o que a biblioteca não tem, preso aos tempos-chave (CUE) do animation.js: roupa, respiração, riso,
passos, vento, motor. O juntar.mjs põe este arquivo por baixo da trilha (--foley).

uso: SOFIA_SOM=<pasta som/ da skill> python3 som.py <pasta do filme>/som/foley.wav
"""
import os
import sys

sys.path.insert(0, os.environ.get('SOFIA_SOM', os.path.dirname(os.path.abspath(__file__))))
from sintetizador import Mesa, tecido, vento  # noqa: E402

DUR = 10.0
CUE = {'gesto': 1.2}
m = Mesa(DUR)
m.cama(0, DUR, vento, 0.3)
m.efeito(CUE['gesto'], tecido(0.5), 0.35)
m.gravar(sys.argv[1] if len(sys.argv) > 1 else 'foley.wav')
