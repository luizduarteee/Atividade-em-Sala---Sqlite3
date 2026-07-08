import importlib
import os
import tempfile
import unittest


class AppSQLitePersistenceTests(unittest.TestCase):
    def setUp(self):
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        os.environ['BIBLIOTECA_DB_PATH'] = self.temp_db.name
        import app as app_module
        import sqlite_db
        importlib.reload(sqlite_db)
        importlib.reload(app_module)
        self.app = app_module.app
        self.client = self.app.test_client()
        self.sqlite_db = sqlite_db

    def tearDown(self):
        if os.path.exists(self.temp_db.name):
            os.remove(self.temp_db.name)
        os.environ.pop('BIBLIOTECA_DB_PATH', None)

    def test_novo_livro_persiste_no_sqlite(self):
        response = self.client.post(
            '/novo-livro',
            data={
                'isbn': '9788535902779',
                'titulo': 'Dom Casmurro',
                'autor': 'Machado de Assis',
                'genero': 'Romance',
                'ano_lancamento': '1899',
                'plataforma': 'Livro',
                'classificacao': 'Clássico',
                'status': 'disponivel',
                'localizacao': 'Prateleira A',
            },
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        livro = self.sqlite_db.buscar_livro_por_isbn('9788535902779')
        self.assertIsNotNone(livro)
        self.assertEqual(livro['titulo'], 'Dom Casmurro')


if __name__ == '__main__':
    unittest.main()
