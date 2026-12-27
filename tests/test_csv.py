import os
import tempfile
import unittest

from database import set_db_path, init_db, get_db
from services.csv_service import exportar_itens, importar_itens
from services.item_service import criar_item, listar_itens


class TestCSV(unittest.TestCase):
    def setUp(self):
        fd, path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        os.unlink(path)
        self.db_path = path
        set_db_path(path)
        init_db()
        with get_db() as conn:
            conn.execute("DELETE FROM mochila")
            conn.execute("DELETE FROM itens")

    def tearDown(self):
        set_db_path(None)
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_export_import_roundtrip(self):
        criar_item("Item A", "Armas", 1000, "obs A")
        criar_item("Item B", "Munição", None, "")

        csv_path = self.db_path + ".csv"
        try:
            n = exportar_itens(csv_path)
            self.assertEqual(n, 2)

            with get_db() as conn:
                conn.execute("DELETE FROM itens")

            res = importar_itens(csv_path)
            self.assertEqual(res["criados"], 2)
            self.assertEqual(res["erros"], 0)
            self.assertEqual(res["ignorados"], 0)

            itens = listar_itens()
            self.assertEqual(len(itens), 2)
            nomes = {i.nome for i in itens}
            self.assertEqual(nomes, {"Item A", "Item B"})
        finally:
            if os.path.exists(csv_path):
                os.unlink(csv_path)

    def test_import_skips_duplicates(self):
        criar_item("Item A", "Armas", 1000, "")
        csv_path = self.db_path + ".csv"
        try:
            exportar_itens(csv_path)
            res = importar_itens(csv_path)
            self.assertEqual(res["criados"], 0)
            self.assertEqual(res["ignorados"], 1)
            self.assertEqual(res["erros"], 0)
        finally:
            if os.path.exists(csv_path):
                os.unlink(csv_path)
