import importlib
import os
import tempfile
import unittest


class SQLiteModuleTests(unittest.TestCase):
    def setUp(self):
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        os.environ['BIBLIOTECA_DB_PATH'] = self.temp_db.name
        import sqlite_db
        importlib.reload(sqlite_db)
        self.sqlite_db = sqlite_db

    def tearDown(self):
        if os.path.exists(self.temp_db.name):
            os.remove(self.temp_db.name)
        os.environ.pop('BIBLIOTECA_DB_PATH', None)

    def test_inicializar_banco_e_executar_queries(self):
        self.sqlite_db.inicializar_banco()

        self.sqlite_db.executar_query(
            """
            INSERT INTO livros (id, isbn, titulo, autor, genero, ano_lancamento, plataforma, classificacao, status, localizacao)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            params=(
                'L001',
                '9788535902779',
                'Dom Casmurro',
                'Machado de Assis',
                'Romance',
                1899,
                'Livro',
                'Clássico',
                'disponivel',
                'Prateleira A'
            ),
            commit=True,
        )

        livro = self.sqlite_db.executar_query(
            'SELECT titulo FROM livros WHERE isbn = ?',
            params=('9788535902779',),
            fetch='one',
        )

        self.assertEqual(livro[0], 'Dom Casmurro')


if __name__ == '__main__':
    unittest.main()
