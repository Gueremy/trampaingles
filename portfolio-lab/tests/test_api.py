import io
import wave
import pytest
from fastapi.testclient import TestClient
from PIL import Image
from app import app, Limits


@pytest.fixture
def client():
    return TestClient(app)


def test_organize_records_explicit_actions(client):
    r = client.post('/api/organize', json={'text': 'Proyecto comunitario.\nTarea: revisar menú.\nPendiente: enviar informe.'})
    assert r.status_code == 200
    assert r.json()['actions'] == ['Tarea: revisar menú.', 'Pendiente: enviar informe.']


@pytest.mark.parametrize('body', [{'text': ''}, {'text': '  '}, {'text': 1}, {'text': 'x'*20001}, {'text': 'a', 'api_key': 'no'}])
def test_invalid_text(client, body):
    assert client.post('/api/organize', json=body).status_code == 422


def test_no_cross_origin_writes(client):
    assert client.post('/api/organize', headers={'origin':'https://evil.invalid'}, json={'text':'test'}).status_code == 403


def test_bad_images(client):
    assert client.post('/api/ocr', files={'file':('x.png', b'not an image')}).status_code == 422


def test_disallowed_image_format(client):
    buf = io.BytesIO(); Image.new('RGB', (10,10)).save(buf, format='BMP')
    assert client.post('/api/ocr', files={'file':('x.bmp',buf.getvalue())}).status_code == 422


def test_image_limit(client):
    assert client.post('/api/ocr', files={'file':('big',b'0'*(8*1024*1024+1))}).status_code == 413


def test_body_limit(client):
    assert client.post('/api/organize', headers={'content-length':str(13*1024*1024)},content=b'{}').status_code == 413


def test_corrupt_audio(client):
    assert client.post('/api/transcribe',files={'file':('x.wav',b'corrupt')}).status_code == 422


def test_long_audio_rejected_before_inference(client):
    buf = io.BytesIO()
    with wave.open(buf,'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(b'\0'*(8000*2*61))
    assert client.post('/api/transcribe',files={'file':('x.wav',buf.getvalue())}).status_code == 422


def test_llm_never_silently_simulates(client, monkeypatch):
    monkeypatch.delenv('ENABLE_LOCAL_LLM', raising=False)
    assert client.post('/api/llm',json={'text':'hello','action':'translate'}).status_code == 503


def test_headers_and_static(client):
    r = client.get('/')
    assert r.status_code == 200
    assert "frame-ancestors 'none'" in r.headers['content-security-policy']
    assert client.get('/static/app.js').status_code == 200
    assert client.get('/static/../../app.py').status_code == 404


def test_rate_limit():
    async def endpoint(scope, receive, send):
        await send({'type':'http.response.start','status':200,'headers':[]})
        await send({'type':'http.response.body','body':b'ok'})
    c = TestClient(Limits(endpoint))
    statuses = [c.get('/health').status_code for _ in range(61)]
    assert statuses[-1] == 429


def test_health_is_honest(client):
    d = client.get('/health').json()
    assert d['capabilities']['organize'] is True
    assert isinstance(d['capabilities']['audio'], bool)
