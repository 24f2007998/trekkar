from flask import Flask, jsonify, request
from flask_cors import CORS


app = Flask(__name__)

CORS(app)

@app.route("/get_data")
def get_data():
    data = {
        "name": "John Doe", 
        "age": 30,
        "city": "New York"
        }
    return jsonify(data)
if __name__== "__main__":
    app.run(debug = True)