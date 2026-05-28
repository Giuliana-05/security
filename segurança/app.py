from flask import Flask, render_template, request
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
import random
import logging

app = Flask(__name__)

# Usuário de teste
usuarios = {
    "admin": "123456"
}

# Armazena os códigos MFA
codigos_mfa = {}

# Configuração dos logs
logging.basicConfig(
    filename='seguranca.log',
    level=logging.INFO,
    format='%(asctime)s - %(message)s'
)

# Página inicial
@app.route('/')
def home():
    return render_template('login.html')


# Login
@app.route('/login', methods=['POST'])
def login():

    usuario = request.form['usuario']
    senha = request.form['senha']

    logging.info(f'Tentativa de login: {usuario}')

    if usuario in usuarios and usuarios[usuario] == senha:

        codigo = random.randint(100000, 999999)

        codigos_mfa[usuario] = codigo

        print(f'\nCódigo MFA do usuário {usuario}: {codigo}\n')

        logging.info(f'Código MFA enviado para {usuario}')

        return render_template('mfa.html', usuario=usuario)

    logging.warning(f'Login inválido: {usuario}')

    return """
    <h1>Login inválido</h1>
    <p>Usuário ou senha incorretos.</p>
    """


# Verificação MFA
@app.route('/verificar-mfa', methods=['POST'])
def verificar_mfa():

    usuario = request.form['usuario']
    codigo = int(request.form['codigo'])

    if codigos_mfa.get(usuario) == codigo:

        logging.info(f'Usuário autenticado com MFA: {usuario}')

        # Criptografia AES
        chave = get_random_bytes(16)

        mensagem = b'Dados financeiros protegidos'

        cipher = AES.new(chave, AES.MODE_EAX)

        texto_criptografado, tag = cipher.encrypt_and_digest(mensagem)

        print("\nDados criptografados:")
        print(texto_criptografado)

        return """

        <html>

        <head>

            <title>Área Segura</title>

            <style>

                body {

                    font-family: Arial;
                    background-color: #f4f4f4;

                    display: flex;
                    justify-content: center;
                    align-items: center;

                    height: 100vh;
                }

                .painel {

                    background: white;

                    padding: 40px;

                    border-radius: 10px;

                    box-shadow: 0px 0px 10px rgba(0,0,0,0.2);

                    text-align: center;

                    width: 400px;
                }

                h1 {

                    color: green;
                }

                p {

                    margin-top: 15px;
                    font-size: 18px;
                }

            </style>

        </head>

        <body>

            <div class="painel">

                <h1>Login realizado com sucesso!</h1>

            </div>

        </body>

        </html>

        """

    logging.warning(f'Falha no MFA: {usuario}')

    return """
    <h1>Código MFA inválido</h1>
    """


# Executar aplicação com HTTPS
if __name__ == '__main__':

    app.run(
        debug=True,
        ssl_context=('cert.pem', 'key.pem')
    )