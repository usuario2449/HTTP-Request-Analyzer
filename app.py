"""Punto de entrada de HTTP Request Analyzer. Ejecutar solo en localhost."""
from flask import Flask, jsonify, render_template, request
from demo_api import bp
from http_client import send_request
import database

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 64 * 1024
app.config['TRUSTED_HOSTS'] = ['127.0.0.1', 'localhost']
app.register_blueprint(bp)


@app.get('/')
def index():
    return render_template('index.html')


@app.post('/api/send')
def send():
    # El navegador debe enviar JSON desde la propia interfaz, no un formulario ajeno.
    if not request.is_json:
        return jsonify(error='Yêu cầu phải có định dạng JSON.'), 415
    try:
        result = send_request(request.get_json(silent=True))
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    try:
        database.save(result)
    except OSError:
        result['warning'] = 'Không lưu được lịch sử.'
    except database.sqlite3.Error:
        result['warning'] = 'Không lưu được lịch sử.'
    return jsonify(result)


@app.get('/history')
def history():
    return render_template('history.html', entries=database.list_history())


@app.post('/api/history/clear')
def clear():
    if not request.is_json:
        return jsonify(error='Yêu cầu phải có định dạng JSON.'), 415
    database.clear_history()
    return jsonify(ok=True)


@app.errorhandler(413)
def too_large(_error):
    return jsonify(error='Dữ liệu yêu cầu quá lớn (64 KiB).'), 413


if __name__ == '__main__':
    # threaded permite que el cliente HTTP consulte la API de demostración local.
    app.run(host='127.0.0.1', port=5000, debug=False, threaded=True)
