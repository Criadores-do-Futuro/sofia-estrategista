"""Sombra da legenda do motion-editorial (`motion-vox/lib/captions.py`).

Texto branco: a sombra unica e fraquinha que o dono pediu. Palavra na cor
escolhida (o bloco tem `cor`): contato duro (>= 80% de preto) mais halo largo,
que e o que o site confere contra a cor do texto.
"""
import sys
import unittest
from pathlib import Path

LIB = Path(__file__).resolve().parents[1] / "plugin/skills/motion-vox/lib"
sys.path.insert(0, str(LIB))

try:
    from PIL import Image, ImageDraw
    import captions
except Exception as erro:  # pragma: no cover - ambiente sem PIL ou sem voxlab
    captions = None
    MOTIVO = str(erro)


@unittest.skipIf(captions is None, "captions.py precisa de PIL e voxlab")
class SombraDaLegenda(unittest.TestCase):
    def setUp(self):
        self.tinta = Image.new("RGBA", (400, 200), (0, 0, 0, 0))
        ImageDraw.Draw(self.tinta).rectangle((100, 80, 300, 120), fill=(255, 255, 255, 255))

    @staticmethod
    def _maximo(img):
        return max(img.getchannel("A").getdata())

    def test_palavra_branca_leva_a_sombra_fraquinha(self):
        forca = self._maximo(captions._sombra(self.tinta, False)) / 255
        self.assertAlmostEqual(forca, 0.40, delta=0.02)

    def test_palavra_com_cor_leva_o_contato_forte(self):
        forca = self._maximo(captions._sombra(self.tinta, True)) / 255
        self.assertGreaterEqual(forca, 0.85)
        contato = self._maximo(captions._camada(self.tinta, 3, 3, 0.85)) / 255
        self.assertAlmostEqual(contato, 0.85, delta=0.02)

    def test_o_halo_e_largo_e_a_sombra_colorida_alcanca_mais_longe(self):
        branca = captions._sombra(self.tinta, False).getchannel("A")
        colorida = captions._sombra(self.tinta, True).getchannel("A")
        # 25 px abaixo da borda da tinta so o halo largo ainda chega
        self.assertGreater(colorida.getpixel((200, 145)), branca.getpixel((200, 145)))

    def test_draw_escolhe_a_sombra_pelo_bloco(self):
        # o draw usa `cor` do bloco para escolher o regime: a pagina inteira, com boil
        branco = captions.draw({"txt": "teste", "enf": True}).getchannel("A")
        colorido = captions.draw({"txt": "teste", "enf": True, "cor": (255, 216, 61)}).getchannel("A")
        self.assertEqual(branco.size, (captions.W, captions.H))
        self.assertGreater(sum(colorido.getdata()), sum(branco.getdata()))


if __name__ == "__main__":
    unittest.main()
