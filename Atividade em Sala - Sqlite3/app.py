from flask import Flask, request, jsonify, render_template, redirect, url_for
import dados
import sqlite_db

app = Flask(__name__, template_folder='.')

@app.route('/', methods=['GET'])
def home():
    biblioteca = dados.carregar_do_arquivo()
    return render_template('index.html', meuhtml=biblioteca)

@app.route('/biblioteca')
def biblio():
    biblioteca = dados.carregar_do_arquivo()
    return render_template('biblioteca.html', meuhtml=biblioteca)

@app.route('/novo-livro', methods=['GET', 'POST'])
def novo_livro():
    if request.method == 'POST':
        biblioteca = dados.carregar_do_arquivo()
        novo_livro = {
            'id': f"L{len(biblioteca) + 1:03d}",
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

        if not novo_livro['isbn'] or not novo_livro['titulo']:
            return render_template('form.html', erro='ISBN e título são obrigatórios.', dados=request.form)

        biblioteca.append(novo_livro)
        dados.salvar_no_arquivo(biblioteca)
        try:
            sqlite_db.salvar_livro(novo_livro)
        except Exception:
            pass
        return redirect(url_for('biblio'))

    return render_template('form.html')


@app.route('/editar/<isbn>', methods=['GET', 'POST'])
def editar_livro(isbn):
    biblioteca = dados.carregar_do_arquivo()
    livro = next((item for item in biblioteca if item.get('isbn') == isbn), None)
    if not livro:
        return render_template('biblioteca.html', meuhtml=biblioteca, erro='Livro não encontrado.')

    if request.method == 'POST':
        livro['titulo'] = request.form.get('titulo', '').strip()
        livro['autor'] = request.form.get('autor', '').strip()
        livro['genero'] = request.form.get('genero', '').strip()
        livro['ano_lancamento'] = int(request.form.get('ano_lancamento', '0') or 0)
        livro['plataforma'] = request.form.get('plataforma', '').strip()
        livro['classificacao'] = request.form.get('classificacao', '').strip()
        livro['status'] = request.form.get('status', '').strip().lower()
        livro['localizacao'] = request.form.get('localizacao', '').strip()

        dados.salvar_no_arquivo(biblioteca)
        try:
            sqlite_db.salvar_livro(livro)
        except Exception:
            pass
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


@app.route('/api/biblioteca', methods=['GET', 'POST'])
@app.route('/api/biblioteca/<isbn>', methods=['GET', 'DELETE', 'PUT'])
def func_biblioteca(isbn=None):
    biblioteca = dados.carregar_do_arquivo()

    if request.method == 'GET':
        if isbn:
            livro = next((item for item in biblioteca if item.get('isbn') == isbn), None)
            return jsonify(livro or {}), (200 if livro else 404)
        return jsonify(biblioteca)

    if request.method == 'POST':
        novo_livro = request.get_json(silent=True)
        if not novo_livro or 'isbn' not in novo_livro:
            return jsonify({'erro': 'Payload inválido'}), 400
        if any(item.get('isbn') == novo_livro['isbn'] for item in biblioteca):
            return jsonify({'erro': 'ISBN já existe'}), 409

        biblioteca.append(novo_livro)
        dados.salvar_no_arquivo(biblioteca)
        return jsonify(novo_livro), 201

    if request.method == 'PUT':
        if not isbn:
            return jsonify({'erro': 'ISBN necessário'}), 400
        atualizacao = request.get_json(silent=True) or {}
        livro = next((item for item in biblioteca if item.get('isbn') == isbn), None)
        if not livro:
            return jsonify({'erro': 'Livro não encontrado'}), 404

        livro.update(atualizacao)
        dados.salvar_no_arquivo(biblioteca)
        return jsonify(livro)

    if request.method == 'DELETE':
        if not isbn:
            return jsonify({'erro': 'ISBN necessário'}), 400
        nova_biblioteca = [item for item in biblioteca if item.get('isbn') != isbn]
        if len(nova_biblioteca) == len(biblioteca):
            return jsonify({'erro': 'Livro não encontrado'}), 404

        dados.salvar_no_arquivo(nova_biblioteca)
        return jsonify({'mensagem': 'Livro removido'}), 200

    return jsonify({'erro': 'Método não suportado'}), 405

if __name__ == '__main__':
    app.run(debug=True)