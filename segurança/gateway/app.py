from flask import Flask
import requests

app = Flask(__name__)

# Gateway de produtos
@app.route('/products')
def products():

    response = requests.get(
        'http://localhost:5002/products'
    )

    return response.json()

if __name__ == '__main__':

    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )