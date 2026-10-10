"""Verify the real DVWA result, then test the same client on a fresh fixed DB.

The protected ephemeral server makes repeated demos independent of an existing
site's 60-second lockout. It runs the same Store/Handler code as the LAB8 image.
"""
import json
from pathlib import Path
import tempfile
import threading
from lab4.client import Client
from lab4.protected import serve


def main():
    vulnerable = Client('http://127.0.0.1:4280')
    vulnerable.dvwa_login()
    candidates = ['wrong-one', 'wrong-two', 'wrong-three', 'password']
    original = vulnerable.run(candidates)
    if not original['found'] or original['blocked']:
        raise RuntimeError('Expected a successful local DVWA demonstration')
    scratch = Path('.tmp')
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='lab4-demo-', dir=scratch) as tmp:
        server = serve('127.0.0.1', 0, Path(tmp)/'demo.sqlite3', 'password')
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            fixed = Client(f'http://127.0.0.1:{server.server_port}').run(candidates)
            if fixed['found'] or not fixed['blocked'] or [r['status'] for r in fixed['attempts']] != [401,401,401,429]:
                raise RuntimeError('Expected protected lockout after three failures')
        finally:
            server.shutdown()
            server.server_close()
            thread.join()
    report = {'dvwa': original, 'protected': fixed, 'comparison_verified': True}
    out = Path('artifacts/labs4-8')
    out.mkdir(parents=True, exist_ok=True)
    for name, data in [('lab4-dvwa.json',original),('lab4-protected.json',fixed),('lab4-comparison.json',report)]:
        (out/name).write_text(json.dumps(data,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__ == '__main__':
    main()
