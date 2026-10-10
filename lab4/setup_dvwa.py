"""Initialize ONLY the dedicated disposable LAB4 DVWA database."""
from lab4.client import Client
import time
from urllib.error import URLError

if __name__ == '__main__':
    client = Client('http://127.0.0.1:4280')
    for attempt in range(40):
        try:
            status, body = client.request('/setup.php')
            if status == 200 and client.token(body):
                break
        except (URLError, ConnectionError):
            pass
        time.sleep(0.5)
    else:
        raise RuntimeError('Dedicated local DVWA did not become ready')
    _, result = client.request('/setup.php', {'create_db': 'Create / Reset Database', 'user_token': client.token(body)})
    client.dvwa_login()
    print('Dedicated local DVWA initialized; login verified.')
