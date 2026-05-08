from flask import Flask, request, jsonify

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

import hashlib
import base64

app = Flask(__name__)

# Chave AES
KEY = hashlib.sha256(
    b'minha_chave_super_segura'
).digest()

# Função de criptografia
def encrypt_data(data):

    cipher = AES.new(KEY, AES.MODE_CBC)

    encrypted = cipher.encrypt(
        pad(data.encode(), AES.block_size)
    )

    encrypted_data = base64.b64encode(
        cipher.iv + encrypted
    ).decode()

    return encrypted_data

# Processamento de pagamento
@app.route('/payment', methods=['POST'])
def payment():

    data = request.json

    card = data['card']

    # Criptografa cartão
    encrypted_card = encrypt_data(card)

    return jsonify({

        'message': 'Pagamento processado',

        'encrypted_card': encrypted_card
    })

if __name__ == '__main__':

    app.run(
        host='0.0.0.0',
        port=5003,
        debug=True
    )