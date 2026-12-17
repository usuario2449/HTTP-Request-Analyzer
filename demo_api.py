"""Servidor de práctica integrado: datos ficticios y respuestas reproducibles."""
import time
from flask import Blueprint, jsonify, redirect, request

bp = Blueprint('demo', __name__, url_prefix='/demo')


@bp.get('/get')
def get_example():
    response = jsonify(message='GET thành công', args=request.args.to_dict(flat=False),
                       test_header=request.headers.get('X-Test', ''))
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Content-Security-Policy'] = "default-src 'none'"
    return response


@bp.post('/items')
def create_item():
    data = request.get_json(silent=True) if request.is_json else request.form.to_dict()
    if not isinstance(data, dict) or not data.get('name'):
        return jsonify(error='Thiếu trường name'), 400
    return jsonify(id=1, received=data, message='Tạo dữ liệu mẫu'), 201


@bp.route('/items/1', methods=['PUT', 'PATCH', 'DELETE'])
def item():
    if request.method == 'DELETE':
        return '', 204
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data.get('name'):
        return jsonify(error='Thiếu trường name'), 400
    return jsonify(id=1, received=data, message='Cập nhật dữ liệu mẫu')


@bp.get('/text')
def text_example():
    return 'Xin chào! Đây là phản hồi văn bản HTTP.', 200, {'Content-Type': 'text/plain; charset=utf-8'}


@bp.get('/binary')
def binary_example():
    return bytes(range(256)), 200, {'Content-Type': 'application/octet-stream'}


@bp.get('/error')
def error_example():
    return jsonify(error='Lỗi máy chủ mô phỏng'), 500


@bp.get('/slow')
def slow_example():
    time.sleep(3)
    return jsonify(message='Phản hồi sau 3 giây')


@bp.get('/redirect')
def redirect_example():
    # Respuesta 302 con cabecera Location: el cliente la muestra sin seguirla.
    return redirect('/demo/get', code=302)


@bp.get('/large')
def large_example():
    # 300 KiB de texto: supera el límite de lectura del cliente (256 KiB).
    return 'a' * (300 * 1024), 200, {'Content-Type': 'text/plain; charset=utf-8'}
