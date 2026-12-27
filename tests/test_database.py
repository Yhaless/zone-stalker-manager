import os
import tempfile
import unittest

from database import set_db_path, init_db, get_db, INITIAL_ITEMS


class TestDatabase(unittest.TestCase):
    def setUp(self):
        fd, path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        os.unlink(path)  # forçar criação nova
        self.db_path = path
        set_db_path(path)
        init_db()

    def tearDown(self):
        set_db_path(None)
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_criacao_automatica(self):
        """Banco é criado automaticamente com itens iniciais."""
        with get_db() as conn:
            total = conn.execute("SELECT COUNT(*) FROM itens").fetchone()[0]
        self.assertEqual(total, len(INITIAL_ITEMS))

    def test_nao_duplica_em_reinicializacao(self):
        init_db()
        init_db()
        with get_db() as conn:
            total = conn.execute("SELECT COUNT(*) FROM itens").fetchone()[0]
        self.assertEqual(total, len(INITIAL_ITEMS))

    def test_item_sem_preco_carregado(self):
        with get_db() as conn:
            row = conn.execute(
                "SELECT preco FROM itens WHERE nome = 'Carregador 6L20'"
            ).fetchone()
        self.assertIsNotNone(row)
        self.assertIsNone(row["preco"])  # NULL no banco

    def test_todos_categorias_diversos(self):
        with get_db() as conn:
            cats = conn.execute(
                "SELECT DISTINCT categoria FROM itens"
            ).fetchall()
        self.assertEqual([c["categoria"] for c in cats], ["Diversos"])
