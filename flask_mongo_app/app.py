from flask import Flask, jsonify, request
from routes.web_test.vulnerability import scan

app = Flask(__name__)

@app.route('/VulnerabilityScanner', methods=['POST'])
def vulnerability_scanner():
    data = request.get_json()
    result = scan(data)
    return jsonify(result), 200

@app.route('/NetworkScanner', methods=['POST'])
def vulnerability_scanner():
    data = request.get_json()
    result = scan(data)
    return jsonify(result), 200

if __name__ == '__main__':
    app.run(debug=True, port=8000)