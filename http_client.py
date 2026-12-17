"""Construcción de solicitudes, manejo de errores y análisis de respuestas."""
import json
import time
from urllib.parse import urlsplit
import requests

METHODS = ('GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'HEAD', 'OPTIONS')
MAX_BYTES = 256 * 1024
SECURITY_HEADERS = {
    'Content-Security-Policy': 'Giới hạn nguồn tài nguyên được phép tải.',
    'X-Frame-Options': 'Giảm nguy cơ clickjacking.',
    'X-Content-Type-Options': 'Hạn chế MIME sniffing.',
    'Strict-Transport-Security': 'Yêu cầu sử dụng HTTPS (chỉ có ý nghĩa trên HTTPS).',
    'Referrer-Policy': 'Kiểm soát thông tin referrer.',
    'Permissions-Policy': 'Giới hạn quyền sử dụng tính năng trình duyệt.',
}


def validate_url(url):
    if not isinstance(url, str) or not url.strip():
        raise ValueError('Vui lòng nhập URL.')
    url = url.strip()
    try:
        parts = urlsplit(url)
        if parts.scheme not in ('http', 'https') or not parts.hostname or parts.username or parts.password:
            raise ValueError()
        _ = parts.port
    except ValueError as exc:
        raise ValueError('URL không hợp lệ. Chỉ sử dụng http:// hoặc https://, không chứa thông tin đăng nhập.') from exc
    return url


def parse_pairs(value, label):
    if not isinstance(value, str):
        raise ValueError(f'{label}: dữ liệu không hợp lệ.')
    if not value.strip():
        return {}
    try:
        result = json.loads(value)
    except json.JSONDecodeError as exc:
        raise ValueError(f'{label}: JSON không hợp lệ.') from exc
    if not isinstance(result, dict) or not all(isinstance(v, str) for v in result.values()):
        raise ValueError(f'{label}: nhập đối tượng JSON có các giá trị dạng chuỗi.')
    return result


def analyze_headers(headers, url):
    normalized = {k.lower(): v for k, v in headers.items()}
    result = []
    for name, description in SECURITY_HEADERS.items():
        applicable = name != 'Strict-Transport-Security' or url.startswith('https://')
        result.append({'name': name, 'value': normalized.get(name.lower(), ''),
                       'state': 'Không áp dụng' if not applicable else ('Có' if name.lower() in normalized else 'Thiếu'),
                       'description': description})
    return result


def send_request(data):
    """Devuelve datos serializables. No sigue redirecciones ni desactiva TLS."""
    if not isinstance(data, dict):
        raise ValueError('Dữ liệu yêu cầu không hợp lệ.')
    url = validate_url(data.get('url', ''))
    method = data.get('method', 'GET')
    if method not in METHODS:
        raise ValueError('Phương thức HTTP không hợp lệ.')
    try:
        timeout = float(data.get('timeout', 5))
        if not 1 <= timeout <= 15:
            raise ValueError()
    except (ValueError, TypeError) as exc:
        raise ValueError('Timeout phải từ 1 đến 15 giây.') from exc
    params = parse_pairs(data.get('params', ''), 'Tham số')
    headers = parse_pairs(data.get('headers', ''), 'Headers')
    # Evita alterar el enrutamiento y el framing HTTP del cliente.
    if any(k.lower() in ('host', 'content-length', 'transfer-encoding', 'connection', 'proxy-authorization') for k in headers):
        raise ValueError('Không cho phép sửa các header điều khiển kết nối.')
    body = data.get('body', '')
    mode = data.get('body_mode', 'none')
    if mode not in ('none', 'json', 'form', 'text') or not isinstance(body, str):
        raise ValueError('Body không hợp lệ.')
    if method in ('GET', 'HEAD', 'OPTIONS') and mode != 'none':
        raise ValueError('Phương thức này không sử dụng Body trong ứng dụng.')
    kwargs = {}
    if mode == 'json':
        try:
            parsed = json.loads(body)
        except json.JSONDecodeError as exc:
            raise ValueError('Body JSON không hợp lệ.') from exc
        # Conserva también valores JSON null, false, números y listas.
        kwargs['data'] = json.dumps(parsed, ensure_ascii=False).encode('utf-8')
        if not any(k.lower() == 'content-type' for k in headers):
            headers['Content-Type'] = 'application/json'
    elif mode == 'form':
        kwargs['data'] = parse_pairs(body, 'Form')
    elif mode == 'text':
        kwargs['data'] = body.encode('utf-8')
        if not any(k.lower() == 'content-type' for k in headers):
            headers['Content-Type'] = 'text/plain; charset=utf-8'
    start = time.perf_counter()
    try:
        with requests.Session() as session:
            session.trust_env = False
            with session.request(method, url, params=params, headers=headers, timeout=timeout,
                                 stream=True, allow_redirects=False, **kwargs) as response:
                content = bytearray()
                truncated = False
                for chunk in response.iter_content(chunk_size=8192):
                    if len(content) + len(chunk) > MAX_BYTES:
                        content.extend(chunk[:MAX_BYTES - len(content)])
                        truncated = True
                        break
                    content.extend(chunk)
                elapsed = round((time.perf_counter() - start) * 1000, 2)
                content_type = response.headers.get('Content-Type', '').lower()
                raw = bytes(content)
                kind = 'text'
                if not raw:
                    display = '(Không có nội dung)'
                elif 'json' in content_type or content_type.startswith('text/') or 'xml' in content_type or 'javascript' in content_type or not content_type:
                    display = raw.decode(response.encoding or 'utf-8', errors='replace')
                    if 'json' in content_type and not truncated:
                        try:
                            display = json.dumps(json.loads(display), ensure_ascii=False, indent=2)
                            kind = 'json'
                        except ValueError:
                            pass
                else:
                    kind = 'binary'
                    display = 'Dữ liệu nhị phân — không hiển thị trực tiếp.'
                return {'status': response.status_code, 'reason': response.reason or '', 'url': response.url,
                        'method': method, 'elapsed_ms': elapsed, 'size_bytes': len(raw), 'truncated': truncated,
                        'headers': dict(response.headers), 'body': display, 'body_kind': kind,
                        'security': analyze_headers(response.headers, response.url)}
    except requests.exceptions.Timeout as exc:
        raise ValueError('Hết thời gian chờ (Timeout).') from exc
    except requests.exceptions.SSLError as exc:
        raise ValueError('Lỗi xác minh chứng chỉ TLS/SSL.') from exc
    except requests.exceptions.ConnectionError as exc:
        msg = 'Hết thời gian chờ (Timeout).' if 'timed out' in str(exc).lower() else 'Không thể kết nối đến máy chủ (DNS hoặc kết nối).'
        raise ValueError(msg) from exc
    except requests.exceptions.RequestException as exc:
        raise ValueError('Không thể gửi yêu cầu HTTP. Kiểm tra URL và headers.') from exc
