"""Visible desktop client. Start app.py separately on loopback before use."""
import io
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
import httpx


class Desktop(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('ContextAI · Productividad'); self.geometry('840x680'); self.minsize(480, 480)
        tk.Label(self, text='ContextAI', font=('Segoe UI', 24, 'bold')).pack(pady=12)
        tk.Label(self, text='Archivos elegidos por ti. Sin escucha de fondo. El historial se borra al cerrar.').pack()
        bar = tk.Frame(self); bar.pack(pady=12)
        tk.Button(bar, text='Imagen → OCR', command=lambda: self.upload('Imagen', '/api/ocr', [('Imágenes', '*.png *.jpg *.jpeg *.webp')])).pack(side='left', padx=4)
        tk.Button(bar, text='Audio WAV → texto', command=lambda: self.upload('Audio', '/api/transcribe', [('WAV', '*.wav')])).pack(side='left', padx=4)
        self.source = tk.Text(self, height=10, wrap='word'); self.source.pack(fill='both', expand=True, padx=18)
        tk.Button(self, text='Organizar notas', command=self.organize).pack(pady=10)
        tk.Button(self, text='Borrar contenido', command=self.clear).pack(pady=4)
        self.output = tk.Text(self, height=10, wrap='word', state='disabled'); self.output.pack(fill='both', expand=True, padx=18)
        self.status = tk.StringVar(value='Servidor local: http://127.0.0.1:8765')
        tk.Label(self, textvariable=self.status).pack(pady=10)

    def task(self, fn):
        self.status.set('Procesando…')
        def worker():
            try:
                value = fn()
                self.after(0, lambda: self.done(value))
            except Exception:
                self.after(0, lambda: messagebox.showerror('ContextAI', 'No se pudo procesar. Comprueba el servidor y el motor local.'))
                self.after(0, lambda: self.status.set('Proceso fallido.'))
        threading.Thread(target=worker, daemon=True).start()

    def clear(self):
        self.source.delete('1.0', 'end')
        self.output.config(state='normal'); self.output.delete('1.0', 'end'); self.output.config(state='disabled')
        self.status.set('Contenido borrado.')

    def done(self, value):
        if 'text' in value: self.source.delete('1.0', 'end'); self.source.insert('1.0', value['text'])
        else:
            self.output.config(state='normal'); self.output.delete('1.0', 'end')
            self.output.insert('1.0', '\n'.join(value['summary']) + '\n\nACCIONES\n' + '\n'.join(value['actions']))
            self.output.config(state='disabled')
        self.status.set('Procesado · ' + value['engine'])

    def upload(self, title, endpoint, types):
        path = filedialog.askopenfilename(title=title, filetypes=types)
        if not path: return
        def request():
            with open(path, 'rb') as f, httpx.Client(timeout=180, trust_env=False) as client:
                r = client.post('http://127.0.0.1:8765' + endpoint, files={'file': f}); r.raise_for_status(); return r.json()
        self.task(request)

    def organize(self):
        text = self.source.get('1.0', 'end').strip()
        def request():
            with httpx.Client(timeout=30, trust_env=False) as client:
                r = client.post('http://127.0.0.1:8765/api/organize', json={'text': text}); r.raise_for_status(); return r.json()
        self.task(request)


if __name__ == '__main__':
    Desktop().mainloop()
