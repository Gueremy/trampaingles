import socket
import sys
import json
from pathlib import Path
import threading
from tkinter import messagebox
import uvicorn
from app import app
from desktop import Desktop


def main():
    if len(sys.argv) == 3 and sys.argv[1] == '--self-test':
        from fastapi.testclient import TestClient
        with TestClient(app) as client:
            health = client.get('/health')
            organized = client.post('/api/organize', json={'text':'Tarea: revisar menú móvil.'})
            static = client.get('/static/app.js')
            result = {'health':health.status_code,'organize':organized.status_code,'static':static.status_code,
                      'actions':organized.json().get('actions'),'capabilities':health.json().get('capabilities')}
            Path(sys.argv[2]).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
            if health.status_code!=200 or organized.status_code!=200 or static.status_code!=200:
                raise RuntimeError('Self test failed')
        return
    # Own the bound socket; never send uploaded files to another process's port.
    sock = socket.socket()
    try:
        sock.bind(('127.0.0.1', 8765))
    except OSError:
        messagebox.showerror('ContextAI', 'El puerto local 8765 está ocupado. Cierra la otra instancia.')
        return
    server = uvicorn.Server(uvicorn.Config(app, host='127.0.0.1', port=8765, access_log=False, log_config=None, proxy_headers=False))
    thread = threading.Thread(target=lambda: server.run(sockets=[sock]), daemon=True)
    thread.start()
    ui = Desktop()
    try:
        ui.mainloop()
    finally:
        server.should_exit = True
        thread.join(timeout=5)
        sock.close()


if __name__ == '__main__':
    main()
