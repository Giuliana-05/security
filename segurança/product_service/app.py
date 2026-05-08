from flask import Flask, jsonify

app = Flask(__name__)

products = [

    {
        'id': 1,
        'name': 'Notebook Gamer',
        'price': 5000
    },

    {
        'id': 2,
        'name': 'Mouse RGB',
        'price': 200
    },

    {
        'id': 3,
        'name': 'Teclado Mecânico',
        'price': 350
    }
]

@app.route('/products')
def get_products():

    return jsonify(products)

if __name__ == '__main__':

    app.run(
        host='0.0.0.0',
        port=5002,
        debug=True
    )