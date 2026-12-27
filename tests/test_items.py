import os
import tempfile
import unittest

from database import set_db_path, init_db, get_db   # 👈 adicionado get_db
from services import item_service
from services.item_service import (
    listar_itens, listar_sem_preco, obter_item,
    criar_item, atualizar_item, excluir_item,
)
from utils.formatters import calcular_prioridade


class BaseItemTest(unittest.TestCase):
    def setUp(self):
        fd, path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        os.unlink(path)
        self.db_path = path
        set_db_path(path)
        init_db()

        # Limpa a carga inicial para os testes serem determinísticos
        with get_db() as conn:
            conn.execute("DELETE FROM mochila")
            conn.execute("DELETE FROM itens")

    def tearDown(self):
        set_db_path(None)
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)


class TestPrioridade(unittest.TestCase):
    def test_limites(self):
        casos = [
            (None, "Sem preço"),
            (0,    "Deixa"),
            (299,  "Deixa"),
            (300,  "Se sobrar espaço"),
            (999,  "Se sobrar espaço"),
            (1000, "Pega"),
            (1365, "Pega"),
        ]
        for preco, esperado in casos:
            with self.subTest(preco=preco):
                self.assertEqual(calcular_prioridade(preco), esperado)


class TestCRUD(BaseItemTest):
    def test_criar_item(self):
        item = criar_item("Teste X", "Armas", 500, "obs")
        self.assertIsNotNone(item.id)
        self.assertEqual(item.preco, 500)
        self.assertEqual(item.prioridade, "Se sobrar espaço")

    def test_nome_obrigatorio(self):
        with self.assertRaises(ValueError):
            criar_item("   ", "Diversos", 100)

    def test_nome_duplicado_case_insensitive(self):
        criar_item("Item Duplicado", "Diversos", 100)
        with self.assertRaises(ValueError):
            criar_item("item duplicado", "Diversos", 200)
        with self.assertRaises(ValueError):
            criar_item("  ITEM DUPLICADO  ", "Diversos", 300)

    def test_categoria_invalida(self):
        with self.assertRaises(ValueError):
            criar_item("Novo", "Categoria Fantasma", 100)

    def test_preco_invalido(self):
        with self.assertRaises(ValueError):
            criar_item("Preço Ruim", "Diversos", "1.365")
        with self.assertRaises(ValueError):
            criar_item("Preço Negativo", "Diversos", -10)

    def test_preco_vazio_vira_none(self):
        item = criar_item("Sem Preço Teste", "Diversos", "")
        self.assertIsNone(item.preco)
        self.assertEqual(item.prioridade, "Sem preço")

    def test_editar_item(self):
        item = criar_item("Editável", "Diversos", 100)
        atualizar_item(item.id, "Editado", "Armas", 1500, "nova obs")
        atual = obter_item(item.id)
        self.assertEqual(atual.nome, "Editado")
        self.assertEqual(atual.categoria, "Armas")
        self.assertEqual(atual.preco, 1500)
        self.assertEqual(atual.prioridade, "Pega")

    def test_excluir_item(self):
        item = criar_item("Excluir", "Diversos", 100)
        excluir_item(item.id)
        self.assertIsNone(obter_item(item.id))

    def test_excluir_inexistente(self):
        with self.assertRaises(LookupError):
            excluir_item(999999)


class TestPesquisaFiltroOrdenacao(BaseItemTest):
    def test_pesquisa_parcial_case_insensitive(self):
        criar_item("AKM Rifle", "Armas", 1000)
        criar_item("akm magazine", "Munição", 300)
        criar_item("Outro", "Diversos", 500)
        achados = listar_itens(filtro_nome="akm")
        self.assertEqual(len(achados), 2)

    def test_filtro_categoria(self):
        criar_item("A1", "Armas", 100)
        criar_item("M1", "Munição", 200)
        armas = listar_itens(filtro_categoria="Armas")
        self.assertEqual([i.nome for i in armas], ["A1"])

    def test_filtros_combinados(self):
        criar_item("Rifle X", "Armas", 100)
        criar_item("Rifle Y", "Munição", 200)
        achados = listar_itens(filtro_nome="Rifle", filtro_categoria="Armas")
        self.assertEqual([i.nome for i in achados], ["Rifle X"])


class TestSemPreco(BaseItemTest):
    def test_lista_apenas_null(self):
        criar_item("Pago", "Diversos", 100)
        criar_item("Sem P", "Diversos", None)
        sem = listar_sem_preco()
        self.assertEqual([i.nome for i in sem], ["Sem P"])
