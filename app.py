
from flask import Flask, request, jsonify
import mysql.connector
from mysql.connector import Error
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'apiinlamning'
}


@app.route('/', methods=['GET'])
def index():
    return '''<h1>Dokumentation</h1>
<ul>
<li>GET / — den här sidan: vilka routes som finns och vad de gör</li>
<li>GET /uppgifter — hämtar alla rader från databasen</li>
<li>GET /uppgifter/id — hämtar en rad med angivet id</li>
<li>POST /uppgifter — skapar rad i tabellen uppgift1. JSON: {"first":"...", "second":"..."}</li>
<li>PUT /uppgifter/id — uppdaterar raden med det id. JSON med first och/eller second</li>
<li>POST /users — skapar användare (lösenord sparas hashat). JSON: username, password</li>
<li>POST /login — inloggning. JSON: username, password. </li>
</ul>'''


def get_db_connection():
    return mysql.connector.connect(**db_config)


@app.route('/uppgifter', methods=['GET'])
def get_all_uppgifter():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    sql = "SELECT id, `first`, `second` FROM uppgift1"
    cursor.execute(sql)
    rows = cursor.fetchall()
    return jsonify(rows)


@app.route('/uppgifter/<int:uppgift_id>', methods=['GET'])
def get_one_uppgift(uppgift_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    sql = "SELECT id, `first`, `second` FROM uppgift1 WHERE id = %s"
    cursor.execute(sql, (uppgift_id,))
    row = cursor.fetchone()
    if row is None:
        return jsonify({'message': 'hittades inte'}), 404
    return jsonify(row)


@app.route('/uppgifter', methods=['POST'])
def create_uppgift():
    data = request.get_json(silent=True)
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        sql = "INSERT INTO uppgift1 (`first`, `second`) VALUES (%s, %s)"
        cursor.execute(sql, (data.get('first'), data.get('second')))
        connection.commit()
        new_id = cursor.lastrowid
        return jsonify({'id': new_id, 'first': data.get('first'), 'second': data.get('second')}), 201
    except Exception as err:
        return jsonify({'message': 'Det gick inte att skapa', 'error': str(err)}), 500


@app.route('/uppgifter/<int:uppgift_id>', methods=['PUT'])
def update_uppgift(uppgift_id):
    data = request.get_json(silent=True)
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    sql = "SELECT id, `first`, `second` FROM uppgift1 WHERE id = %s"
    cursor.execute(sql, (uppgift_id,))
    row = cursor.fetchone()
    if row is None:
        return jsonify({'message': 'hittades inte'}), 404

    first = data['first'] if 'first' in data else row['first']
    second = data['second'] if 'second' in data else row['second']

    cursor = connection.cursor()
    sql = "UPDATE uppgift1 SET `first` = %s, `second` = %s WHERE id = %s"
    cursor.execute(sql, (first, second, uppgift_id))
    connection.commit()
    return jsonify({'id': uppgift_id, 'first': first, 'second': second}), 200


@app.route('/users', methods=['POST'])
def create_user():
    data = request.get_json(silent=True)
    try:
        username = data.get('username')
        password = data.get('password')
        hashed = generate_password_hash(password)
        connection = get_db_connection()
        cursor = connection.cursor()
        sql = "INSERT INTO users (username, password) VALUES (%s, %s)"
        cursor.execute(sql, (username, hashed))
        connection.commit()
        uid = cursor.lastrowid
        return jsonify({'id': uid, 'username': username}), 201
    except Exception as err:
        return jsonify({'message': 'Det gick inte att skapa användare', 'error': str(err)}), 500


@app.route('/login', methods=['POST'])
def login():
    data = request.get_json(silent=True)
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'message': 'username and password required'}), 400

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    sql = "SELECT id, username, password FROM users WHERE username = %s"
    cursor.execute(sql, (username,))
    user = cursor.fetchone()

    if user is None or not check_password_hash(user['password'], password):
        return jsonify({'message': 'fel användarnamn eller lösenord'}), 401

    del user['password']
    return jsonify({'message': 'Inloggning lyckades', 'user': user}), 200


if __name__ == '__main__':
    app.run(debug=True)
