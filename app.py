from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'uma_chave_secreta_qualquer'  # mude para algo seguro

DB_NAME = 'produtos.db'

def conectar():
    return sqlite3.connect(DB_NAME)

def criar_tabela():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produto (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            preco REAL NOT NULL CHECK (preco >= 0),
            estoque INTEGER NOT NULL DEFAULT 0 CHECK (estoque >= 0)
        )
    """)
    conn.commit()
    conn.close()

# Cria a tabela logo que o app “inicia”
with app.app_context():
    criar_tabela()

@app.route('/')
def index():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM produto")
    produtos = cursor.fetchall()
    conn.close()
    return render_template('index.html', produtos=produtos)

@app.route('/novo', methods=['GET', 'POST'])
def novo_produto():
    if request.method == 'POST':
        nome = request.form.get('nome')
        preco = request.form.get('preco', type=float)
        estoque = request.form.get('estoque', type=int)
        # validação simples
        if not nome or preco is None or estoque is None:
            flash("Por favor, preencha todos os campos corretamente.", "error")
            return redirect(url_for('novo_produto'))
        try:
            conn = conectar()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO produto (nome, preco, estoque) VALUES (?, ?, ?)",
                (nome, preco, estoque)
            )
            conn.commit()
            flash(f'Produto "{nome}" inserido com sucesso.', "success")
        except sqlite3.Error as e:
            flash(f"Erro ao inserir produto: {e}", "error")
        finally:
            conn.close()
        return redirect(url_for('index'))
    # GET
    return render_template('novo.html')

@app.route('/editar/<int:id_produto>', methods=['GET', 'POST'])
def editar_produto(id_produto):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome, preco, estoque FROM produto WHERE id = ?", (id_produto,))
    produto = cursor.fetchone()
    conn.close()

    if produto is None:
        flash("Produto não encontrado.", "error")
        return redirect(url_for('index'))

    if request.method == 'POST':
        novo_preco = request.form.get('preco', type=float)
        novo_estoque = request.form.get('estoque', type=int)
        if novo_preco is None or novo_estoque is None:
            flash("Preço e estoque devem ser informados corretamente.", "error")
            return redirect(url_for('editar_produto', id_produto=id_produto))
        try:
            conn = conectar()
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE produto SET preco = ?, estoque = ? WHERE id = ?",
                (novo_preco, novo_estoque, id_produto)
            )
            conn.commit()
            flash("Produto atualizado com sucesso.", "success")
        except sqlite3.Error as e:
            flash(f"Erro ao atualizar: {e}", "error")
        finally:
            conn.close()
        return redirect(url_for('index'))

    # GET: mostra o formulário com os dados atuais
    return render_template('editar.html', produto=produto)

@app.route('/excluir/<int:id_produto>', methods=['POST'])
def excluir_produto(id_produto):
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM produto WHERE id = ?", (id_produto,))
        conn.commit()
        flash("Produto excluído com sucesso.", "success")
    except sqlite3.Error as e:
        flash(f"Erro ao excluir: {e}", "error")
    finally:
        conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    # Se quiser servir em host externo, use host='0.0.0.0'
    app.run(debug=True)
