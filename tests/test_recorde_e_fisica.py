import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import settings as S
from recorde import Recorde


class TestRecorde(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.caminho = os.path.join(self.dir.name, "recorde.json")

    def tearDown(self):
        self.dir.cleanup()

    def test_comeca_em_zero(self):
        self.assertEqual(Recorde([self.caminho]).valor, 0)

    def test_salva_e_recarrega(self):
        r = Recorde([self.caminho])
        self.assertTrue(r.registrar(120))
        self.assertEqual(Recorde([self.caminho]).valor, 120)

    def test_nao_regride(self):
        r = Recorde([self.caminho])
        r.registrar(300)
        self.assertFalse(r.registrar(200))
        self.assertFalse(r.registrar(300))
        self.assertEqual(Recorde([self.caminho]).valor, 300)

    def test_arquivo_corrompido_nao_quebra(self):
        with open(self.caminho, "w") as f:
            f.write("{lixo")
        self.assertEqual(Recorde([self.caminho]).valor, 0)

    def test_pasta_sem_permissao_usa_proximo_caminho(self):
        ruim = os.path.join(self.dir.name, "nao_existe", "r.json")
        r = Recorde([ruim, self.caminho])
        r.registrar(77)
        with open(self.caminho) as f:
            self.assertEqual(json.load(f)["recorde"], 77)


def simular_pulo(k=1.0):
    """Altura (em k) do corpo a cada frame de um pulo completo."""
    y, vy, alturas = 0.0, -S.VELOCIDADE_PULO * k, []
    while True:
        vy += S.GRAVIDADE * k
        y -= vy
        if y <= 0:
            return alturas
        alturas.append(y)


class TestFisica(unittest.TestCase):
    def test_todo_grupo_e_pulavel(self):
        alturas = simular_pulo()
        folga_vertical = (S.FOGUEIRA_HIT[1] - 0.01) * 720       # quanto o dino precisa subir
        janela = sum(1 for h in alturas if h > folga_vertical)  # frames acima da fogueira
        base = (S.DINO_HIT[0] + S.FOGUEIRA_HIT[0]) * 720
        pior_espaco = S.ESPACO_GRUPO[1] * 720
        # (velocidade, fogueiras no grupo): duplas valem a partir do inicio, triplas de ~11k em diante
        casos = [(S.VELOCIDADE_INICIAL, 1), (S.VELOCIDADE_INICIAL, 2), (S.VELOCIDADE_MAXIMA, 2),
                 (11.0, 3), (S.VELOCIDADE_MAXIMA, 3)]
        for v, n in casos:
            frames_precisos = (base + (n - 1) * pior_espaco) / v
            self.assertGreaterEqual(janela - frames_precisos, 6,
                                    f"grupo de {n} fogueiras apertado demais a velocidade {v}")

    def test_intervalo_minimo_cobre_um_pulo(self):
        self.assertGreater(S.INTERVALO_MIN, len(simular_pulo()) + 10)


if __name__ == "__main__":
    unittest.main()
