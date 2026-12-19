"""Bounded guest probes. Only status summaries leave the container."""
import json
from pathlib import Path
import sqlite3
import sys
import urllib.error
import urllib.request
from uuid import uuid4

APP_FILE = '/app/deployment/phase19/ui.py'
CHECK = 'probe_start'


def checking(name):
    global CHECK
    CHECK = name


def readiness_observation(ready):
    # These exposed observations do not cover every predicate in /ready.
    assert ready['status'] == 'unavailable' and ready['stopped'] is False
    assert ready['unsettled'] is False and ready['audit_full'] is False
    assert ready['publication'] == 'idle' and ready['worker'] == 'IDLE'
    return dict(api_readiness='UNRESOLVED', ready_http_status=503,
        identity_limitation='EXPECTED_UNAVAILABLE', worker_outcome='IDLE', publication='idle',
        stopped=False, unsettled=False, audit_full=False,
        unverified_readiness_predicates=['security_authority', 'governance', 'admission',
            'identity_jwks', 'pilot_control', 'actions', 'worker_liveness_and_heartbeat'])


def get(url, status, headers=None):
    client = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        response = client.open(urllib.request.Request(url, headers=headers or {}), timeout=5)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        if response.code != status:
            raise ValueError('Unexpected HTTP status')
        return response.read(65536)


def api():
    checking('api_liveness')
    assert json.loads(get('http://127.0.0.1:8001/health', 200))['status'] == 'alive'
    checking('api_readiness_observation')
    ready = json.loads(get('http://127.0.0.1:8001/ready', 503))
    observation = readiness_observation(ready)
    checking('authority_file_integrity')
    from deployment.phase19.storage import preflight
    preflight(Path('/state'))
    checking('api_authentication_denial')
    for headers in ({}, {'Authorization': 'Bearer malformed-local-rehearsal'}):
        get('http://127.0.0.1:8001/documents/operator/context', 401, headers)
    checking('api_to_ui')
    get('http://ui:8501/_stcore/health', 200)
    checking('redis_read_write')
    import redis
    client = redis.Redis(host='redis', socket_connect_timeout=3, socket_timeout=3)
    key = 'local-rehearsal:' + uuid4().hex
    try:
        assert client.ping() and client.set(key, b'synthetic', ex=60)
        assert client.get(key) == b'synthetic'
        client.delete(key)
    finally:
        client.close()
    checking('chroma_read_write')
    get('http://chroma:8000/api/v2/heartbeat', 200)
    import chromadb
    import httpx
    vectors = chromadb.HttpClient(host='chroma', port=8000)
    vectors._server._session.timeout = httpx.Timeout(5)
    name = 'local_rehearsal_' + uuid4().hex
    try:
        collection = vectors.create_collection(name)
        collection.upsert(ids=['synthetic'], embeddings=[[1.0, 0.0, 0.0]], documents=['synthetic'])
        assert collection.get(ids=['synthetic'])['ids'] == ['synthetic']
    finally:
        vectors.delete_collection(name)
    checking('empty_execution_ledgers')
    for database, table in [('governance.sqlite', 'reservations'),
                            ('admission.sqlite', 'inference_calls'), ('pilot.sqlite', 'operations')]:
        with sqlite3.connect(f'file:/state/private/{database}?mode=ro', uri=True) as db:
            assert db.execute('SELECT COUNT(*) FROM ' + table).fetchone()[0] == 0
    print(json.dumps(dict(observation, api_liveness=True, authority_file_integrity=True,
        anonymous_and_malformed_denied=True, api_to_ui=True, redis_read_write=True,
        chroma_read_write=True, inference_call_rows=0, reservations=0, operations=0)))


def ui():
    checking('ui_to_api')
    get('http://api:8001/health', 200)
    get('http://api:8001/documents/operator/context', 401)
    # Native app rendering, no fake user and no login/token injection. This is
    # supplementary to HTTP/TLS checks, not an authenticated browser acceptance.
    checking('documents_login_gate')
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_file(APP_FILE).run(timeout=20)
    assert not app.exception and any(b.label == 'Log in' for b in app.button)
    checking('chat_login_gate')
    app.radio[0].set_value('Chat').run(timeout=20)
    assert not app.exception and any(b.label == 'Log in' for b in app.button)
    assert not app.chat_input
    print(json.dumps(dict(ui_to_api=True, native_documents_login_gate=True,
                          native_chat_login_gate=True, authenticated_browser='BLOCKED_IDENTITY')))


def main(kind):
    try:
        {'api': api, 'ui': ui}[kind]()
    except Exception as error:
        # Never serialize exception text, app exceptions, HTTP bodies or tokens.
        reason = ('assertion_failed' if isinstance(error, AssertionError) else
                  'http_status_mismatch' if isinstance(error, ValueError)
                  and str(error) == 'Unexpected HTTP status' else
                  'connection_or_io_failed' if isinstance(error, OSError) else 'probe_exception')
        print(json.dumps(dict(probe_failure=dict(check=CHECK, reason=reason))))
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1]))
