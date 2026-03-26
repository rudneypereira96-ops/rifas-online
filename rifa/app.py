from flask import Flask, render_template, request, redirect, jsonify
import sqlite3
import random

app = Flask(__name__)

def conectar():
    return sqlite3.connect("database.db")

def criar_tabelas():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS numeros (
        numero INTEGER PRIMARY KEY,
        nome TEXT
    )
    """)

    for i in range(1, 3001):
        cursor.execute("INSERT OR IGNORE INTO numeros (numero) VALUES (?)", (i,))

    conn.commit()
    conn.close()

@app.route('/')
def index():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM numeros")
    numeros = cursor.fetchall()
    conn.close()
    return render_template("index.html", numeros=numeros)

@app.route('/comprar', methods=['POST'])
def comprar():
    numero = request.form['numero']
    nome = request.form['nome']

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT nome FROM numeros WHERE numero=?", (numero,))
    existente = cursor.fetchone()

    if existente[0] is not None:
        return "Número já vendido!"

    cursor.execute("UPDATE numeros SET nome=? WHERE numero=?", (nome, numero))
    conn.commit()
    conn.close()

    return redirect('/')

@app.route('/sortear', methods=['POST'])
def sortear():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT numero, nome FROM numeros WHERE nome IS NOT NULL")
    vendidos = cursor.fetchall()

    conn.close()

    if vendidos:
        vencedor = random.choice(vendidos)
        return jsonify({
            "numero": vencedor[0],
            "nome": vencedor[1]
        })

    return jsonify({"erro": "Nenhum número vendido"})

@app.route('/admin')
def admin():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM numeros WHERE nome IS NOT NULL")
    vendidos = cursor.fetchall()
    conn.close()
    return render_template("admin.html", vendidos=vendidos)

if __name__ == "__main__":
    criar_tabelas()
    app.run(debug=True)