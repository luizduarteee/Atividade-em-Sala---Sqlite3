import os
import tempfile
import importlib

fd, path = tempfile.mkstemp(suffix='.db')
os.close(fd)
os.environ['BIBLIOTECA_DB_PATH'] = path

import sqlite_db
import app as app_module

importlib.reload(sqlite_db)
importlib.reload(app_module)

print('db_path', sqlite_db.get_db_path())


def spy(data):
    print('spy called with', data)
    return sqlite_db.inserir_livro(data)

app_module.sqlite_db.salvar_livro = spy
sqlite_db.salvar_livro = spy

client = app_module.app.test_client()
response = client.post(
    '/novo-livro',
    data={
        'isbn': '9788535902779',
        'titulo': 'Dom Casmurro',
        'autor': 'Machado',
        'genero': 'Romance',
        'ano_lancamento': '1899',
        'plataforma': 'Livro',
        'classificacao': 'Clássico',
        'status': 'disponivel',
        'localizacao': 'Prateleira A',
    },
    follow_redirects=True,
)
print('status', response.status_code)
print('rows', sqlite_db.executar_query('SELECT * FROM livros', fetch='all'))
