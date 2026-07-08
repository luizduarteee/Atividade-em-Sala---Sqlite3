import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = str(BASE_DIR / "biblioteca.db")


def get_db_path():
    return os.getenv("BIBLIOTECA_DB_PATH", DEFAULT_DB_PATH)


def get_connection():
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    return conn


def inicializar_banco():
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS livros (
            id TEXT PRIMARY KEY,
            isbn TEXT NOT NULL UNIQUE,
            titulo TEXT NOT NULL,
            autor TEXT,
            genero TEXT,
            ano_lancamento INTEGER,
            plataforma TEXT,
            classificacao TEXT,
            status TEXT,
            localizacao TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def executar_query(sql, params=(), commit=False, fetch=None):
    conn = get_connection()
    try:
        cursor = conn.execute(sql, params)
        if commit:
            conn.commit()

        if fetch == "one":
            return cursor.fetchone()
        if fetch == "all":
            return cursor.fetchall()

        return cursor.lastrowid if cursor.lastrowid is not None else None
    finally:
        conn.close()


def listar_livros():
    rows = executar_query("SELECT * FROM livros ORDER BY titulo", fetch="all")
    return [dict(row) for row in rows]


def buscar_livro_por_isbn(isbn):
    row = executar_query("SELECT * FROM livros WHERE isbn = ?", params=(isbn,), fetch="one")
    return dict(row) if row is not None else None


def inserir_livro(dados):
    executar_query(
        """
        INSERT INTO livros (id, isbn, titulo, autor, genero, ano_lancamento, plataforma, classificacao, status, localizacao)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        params=(
            dados.get("id"),
            dados.get("isbn"),
            dados.get("titulo"),
            dados.get("autor"),
            dados.get("genero"),
            dados.get("ano_lancamento"),
            dados.get("plataforma"),
            dados.get("classificacao"),
            dados.get("status"),
            dados.get("localizacao"),
        ),
        commit=True,
    )


def salvar_livro(dados):
    if buscar_livro_por_isbn(dados.get("isbn")):
        atualizar_livro(dados.get("isbn"), dados)
    else:
        inserir_livro(dados)


def atualizar_livro(isbn, dados):
    executar_query(
        """
        UPDATE livros
        SET titulo = ?, autor = ?, genero = ?, ano_lancamento = ?, plataforma = ?, classificacao = ?, status = ?, localizacao = ?
        WHERE isbn = ?
        """,
        params=(
            dados.get("titulo"),
            dados.get("autor"),
            dados.get("genero"),
            dados.get("ano_lancamento"),
            dados.get("plataforma"),
            dados.get("classificacao"),
            dados.get("status"),
            dados.get("localizacao"),
            isbn,
        ),
        commit=True,
    )


def excluir_livro(isbn):
    executar_query("DELETE FROM livros WHERE isbn = ?", params=(isbn,), commit=True)


inicializar_banco()
