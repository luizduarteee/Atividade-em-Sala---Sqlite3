from flask import Flask, request, render_template, redirect, url_for
import dados
import sqlite_db

app = Flask(__name__, template_folder='.')

@app.route('/')
def home():
    livros = dados.carregar_do_arquivo()
    return render_template('index.html', meuhtml=livros)

@app.route('/biblioteca')
def biblio():
    livros = dados.carregar_do_arquivo()
    return render_template('biblioteca.html', meuhtml=livros)

@app.route('/novo-livro', methods=['GET', 'POST'])
def novo_livro():
    if request.method == 'POST':
        livros = dados.carregar_do_arquivo()
        livro = {
            'id': f"L{len(livros) + 1:03d}",
            'isbn': request.form.get('isbn', '').strip(),
            'titulo': request.form.get('titulo', '').strip(),
            'autor': request.form.get('autor', '').strip(),
            'genero': request.form.get('genero', '').strip(),
            'ano_lancamento': int(request.form.get('ano_lancamento', '0') or 0),
            'plataforma': request.form.get('plataforma', '').strip(),
            'classificacao': request.form.get('classificacao', '').strip(),
            'status': request.form.get('status', '').strip().lower(),
            'localizacao': request.form.get('localizacao', '').strip(),
        }

        if not livro['isbn'] or not livro['titulo']:
            return render_template('form.html', erro='ISBN e título são obrigatórios.', dados=request.form)

        livros.append(livro)
        dados.salvar_no_arquivo(livros)
        sqlite_db.salvar_livro(livro)
        return redirect(url_for('biblio'))

    return render_template('form.html')

@app.route('/editar/<isbn>', methods=['GET', 'POST'])
def editar_livro(isbn):
    livros = dados.carregar_do_arquivo()
    livro = next((item for item in livros if item.get('isbn') == isbn), None)

    if not livro:
        return render_template('biblioteca.html', meuhtml=livros, erro='Livro não encontrado.')

    if request.method == 'POST':
        livro['titulo'] = request.form.get('titulo', '').strip()
        livro['autor'] = request.form.get('autor', '').strip()
        livro['genero'] = request.form.get('genero', '').strip()
        livro['ano_lancamento'] = int(request.form.get('ano_lancamento', '0') or 0)
        livro['plataforma'] = request.form.get('plataforma', '').strip()
        livro['classificacao'] = request.form.get('classificacao', '').strip()
        livro['status'] = request.form.get('status', '').strip().lower()
        livro['localizacao'] = request.form.get('localizacao', '').strip()

        dados.salvar_no_arquivo(livros)
        sqlite_db.salvar_livro(livro)
        return redirect(url_for('biblio'))

    return render_template('editar.html', dados=livro)

@app.route('/sqlite')
def lista_sqlite():
    livros = sqlite_db.listar_livros()
    return render_template('lista_sqlite.html', livros=livros)

@app.route('/sqlite/alterar/<isbn>', methods=['GET', 'POST'])
def alterar_elemento(isbn):
    livro = sqlite_db.buscar_livro_por_isbn(isbn)

    if not livro:
        return render_template('lista_sqlite.html', livros=sqlite_db.listar_livros(), erro='Livro não encontrado.')

    if request.method == 'POST':
        dados_form = {
            'titulo': request.form.get('titulo', '').strip(),
            'autor': request.form.get('autor', '').strip(),
            'genero': request.form.get('genero', '').strip(),
            'ano_lancamento': int(request.form.get('ano_lancamento', '0') or 0),
            'plataforma': request.form.get('plataforma', '').strip(),
            'classificacao': request.form.get('classificacao', '').strip(),
            'status': request.form.get('status', '').strip().lower(),
            'localizacao': request.form.get('localizacao', '').strip(),
        }
        sqlite_db.atualizar_livro(isbn, dados_form)
        return redirect(url_for('lista_sqlite'))

    return render_template('editar_sqlite.html', dados=livro)

@app.route('/sqlite/excluir/<isbn>', methods=['POST'])
def excluir_livro_sqlite(isbn):
    sqlite_db.excluir_livro(isbn)
    return redirect(url_for('lista_sqlite'))

if __name__ == '__main__':
    app.run(debug=True)
