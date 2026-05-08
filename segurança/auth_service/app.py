from flask import Flask, request, jsonify
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required
)
from flask_bcrypt import Bcrypt
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

import sqlite3
import pyotp
import logging

app = Flask(__name__)

# Chave JWT
app.config['JWT_SECRET_KEY'] = 'segredo_super_seguro'

jwt = JWTManager(app)
bcrypt = Bcrypt(app)

# Proteção DDoS / Brute Force
limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["5 per minute"]
)

# Logs de segurança
logging.basicConfig(
    filename='../logs/security.log',
    level=logging.INFO,
    format='%(asctime)s %(message)s'
)

# Banco de dados
def init_db():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            password TEXT,
            otp_secret TEXT
        )
    ''')

    conn.commit()
    conn.close()

init_db()

# Registro de usuário
@app.route('/register', methods=['POST'])
def register():

    data = request.json

    username = data['username']
    password = data['password']

    # Hash da senha
    hashed = bcrypt.generate_password_hash(password).decode('utf-8')

    # Segredo MFA
    otp_secret = pyotp.random_base32()

    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()

    cursor.execute(
        'INSERT INTO users(username, password, otp_secret) VALUES (?, ?, ?)',
        (username, hashed, otp_secret)
    )

    conn.commit()
    conn.close()

    logging.info(f'Usuário registrado: {username}')

    return jsonify({
        'message': 'Usuário criado',
        'otp_secret': otp_secret
    })

# Login com MFA
@app.route('/login', methods=['POST'])
@limiter.limit("5 per minute")
def login():

    data = request.json

    username = data['username']
    password = data['password']
    otp = data['otp']

    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()

    cursor.execute(
        'SELECT * FROM users WHERE username=?',
        (username,)
    )

    user = cursor.fetchone()

    conn.close()

    if not user:
        logging.warning(f'Usuário inexistente: {username}')
        return jsonify({'error': 'Usuário inválido'}), 401

    stored_password = user[2]
    otp_secret = user[3]

    # Verifica senha
    if not bcrypt.check_password_hash(stored_password, password):
        logging.warning(f'Senha incorreta: {username}')
        return jsonify({'error': 'Senha inválida'}), 401

    # Verifica MFA
    totp = pyotp.TOTP(otp_secret)

    if not totp.verify(otp):
        logging.warning(f'OTP inválido: {username}')
        return jsonify({'error': 'OTP inválido'}), 401

    # Cria token JWT
    token = create_access_token(identity=username)

    logging.info(f'Login realizado: {username}')

    return jsonify({
        'token': token
    })

# Área protegida
@app.route('/protected')
@jwt_required()
def protected():

    return jsonify({
        'message': 'Área protegida acessada'
    })

if __name__ == '__main__':

    app.run(
        host='0.0.0.0',
        port=5001,
        debug=True
    )