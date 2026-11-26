"""Cenários do núcleo que complementam os testes fornecidos."""
import unittest

from simes.arquivos.estruturas import ErroSA
from simes.arquivos.simulador import montar_sistema
from simes.es.escalonadores import SCAN, SSTF
from simes.es.requisicao import Requisicao
from simes import parametros as P


class TesteEscalonadoresAdicionais(unittest.TestCase):
    def test_empate_e_cilindro_atual(self):
        fila = [Requisicao(i, 0, "P", "L", c * P.BLOCOS_POR_CILINDRO)
                for i, c in enumerate((60, 40, 50))]
        self.assertEqual(SSTF().escolher(fila[:2], 50, +1, 0, 99)[0], 0)
        self.assertEqual(SSTF().escolher(fila, 50, -1, 0, 99), (2, -1, []))
        self.assertEqual(SCAN().escolher(fila, 50, -1, 0, 99), (2, -1, []))

    def test_fila_vazia(self):
        for escalonador in (SSTF(), SCAN()):
            with self.assertRaisesRegex(ValueError, "fila vazia"):
                escalonador.escolher([], 50, +1, 0, 99)


class TesteSistemaArquivosAdicional(unittest.TestCase):
    def setUp(self):
        self.sa = montar_sistema("contigua", total_blocos=100)
        self.sa.mkdir("P1", "/d")
        self.sa.create("P1", "/d/f", 4096)

    def test_unlink_com_duas_aberturas_e_recriacao(self):
        self.sa.open("P1", "/d/f", "rw", "h")
        self.sa.open("P2", "/d/f", "r", "h")
        antigo = self.sa.resolver("/d/f")
        livres = self.sa.alocador.bitmap.livres()
        self.sa.unlink("P1", "/d/f")
        self.sa.create("P3", "/d/f", 8192)
        self.assertIsNot(self.sa.resolver("/d/f"), antigo)
        self.assertEqual(self.sa.alocador.bitmap.livres(), livres - 2)
        self.sa.write("P1", "h", 10)
        self.sa.close("P1", "h")
        self.assertIn(antigo.id, self.sa.fcbs)
        self.assertEqual(self.sa.read("P2", "h", 20), 20)
        self.sa.close("P2", "h")
        self.assertNotIn(antigo.id, self.sa.fcbs)
        self.assertEqual(self.sa.alocador.bitmap.livres(), livres - 1)

    def test_escrita_vazia_apos_seek_nao_altera_tamanho(self):
        self.sa.open("P1", "/d/f", "w", "h")
        self.sa.seek("P1", "h", 10000)
        antes = self.sa.camada.acessos
        self.assertEqual(self.sa.write("P1", "h", 0), 0)
        self.assertEqual(self.sa.camada.acessos, antes)
        self.assertEqual(self.sa.resolver("/d/f").tamanho, 4096)

    def test_caminho_relativo_e_descritor_inexistente(self):
        with self.assertRaises(ErroSA) as caminho:
            self.sa.resolver("d/f")
        self.assertEqual(caminho.exception.codigo, "EINVAL")
        with self.assertRaises(ErroSA) as handle:
            self.sa.read("P2", "inexistente", 1)
        self.assertEqual(handle.exception.codigo, "EBADF")
