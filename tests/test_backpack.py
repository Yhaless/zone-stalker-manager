import os
import tempfile
import unittest

from database import set_db_path, init_db, get_db
from services import item_service, backpack_service
from services.item_service import criar_item


class TestMochila(unittest.TestCase):
    def setUp(self):
        fd, path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        os.unlink(path)
        self.db_path = path
        set_db_path(path)
        init_db()
        # limpar base inicial para os testes
        with get_db() as conn:
            conn.execute("DELETE FROM itens")
            conn.execute("DELETE FROM mochila")
        backpack_service.definir_capacidade(20)

    def tearDown(self):
        set_db_path(None)
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_adicionar_e_remover(self):
        a = criar_item("A", "Diversos", 100)
        b = criar_item("B", "Diversos", 200)
        backpack_service.adicionar_item(a.id)
        backpack_service.adicionar_item(b.id)
        self.assertEqual(len(backpack_service.listar_mochila()), 2)

        backpack_service.remover_item(a.id)
        self.assertEqual(len(backpack_service.listar_mochila()), 1)

    def test_adicionar_item_inexistente(self):
        with self.assertRaises(LookupError):
            backpack_service.adicionar_item(999999)

    def test_duplicar_adicao_e_idempotente(self):
        a = criar_item("A", "Diversos", 100)
        backpack_service.adicionar_item(a.id)
        backpack_service.adicionar_item(a.id)  # não deve duplicar
        self.assertEqual(len(backpack_service.listar_mochila()), 1)

    def test_valor_total_ignora_sem_preco(self):
        a = criar_item("A", "Diversos", 1000)
        b = criar_item("B", "Diversos", 500)
        c = criar_item("C", "Diversos", None)  # ignorado no total
        for it in (a, b, c):
            backpack_service.adicionar_item(it.id)
        self.assertEqual(backpack_service.calcular_valor_total(), 1500)

    def test_indicadores(self):
        backpack_service.definir_capacidade(5)
        a = criar_item("A", "Diversos", 1000)
        b = criar_item("B", "Diversos", 500)
        backpack_service.adicionar_item(a.id)
        backpack_service.adicionar_item(b.id)

        ind = backpack_service.indicadores()
        self.assertEqual(ind["capacidade"], 5)
        self.assertEqual(ind["ocupados"], 2)
        self.assertEqual(ind["livres"], 3)
        self.assertEqual(ind["valor_total"], 1500)

    def test_ordem_descarte(self):
        deixa    = criar_item("Deixa",    "Diversos", 100)
        deixa2   = criar_item("Deixa2",   "Diversos", 200)
        sobra    = criar_item("Sobra",    "Diversos", 500)
        pega     = criar_item("Pega",     "Diversos", 1500)
        sem      = criar_item("SemPreco", "Diversos", None)

        for it in (pega, sobra, deixa, deixa2, sem):
            backpack_service.adicionar_item(it.id)

        ordem = [i.nome for i in backpack_service.listar_mochila()]
        self.assertEqual(ordem, ["Deixa", "Deixa2", "Sobra", "Pega", "SemPreco"])

    def test_capacidade_persistente(self):
        backpack_service.definir_capacidade(42)
        self.assertEqual(backpack_service.obter_capacidade(), 42)

    def test_capacidade_negativa(self):
        with self.assertRaises(ValueError):
            backpack_service.definir_capacidade(-1)

    def test_indicadores_sem_preco(self):
        backpack_service.definir_capacidade(5)
        a = criar_item("A", "Diversos", 1000)
        b = criar_item("B", "Diversos", None)  # sem preço
        backpack_service.adicionar_item(a.id)
        backpack_service.adicionar_item(b.id)

        ind = backpack_service.indicadores()
        self.assertEqual(ind["sem_preco"], 1)
        self.assertEqual(ind["valor_total"], 1000)
