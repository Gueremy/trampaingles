"""Real local-engine checks for an isolated Linux CI runner, synthetic files only."""
import json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from fastapi.testclient import TestClient
from app import app

out=Path('ci-evidence');out.mkdir(exist_ok=True)
image=Image.new('RGB',(1000,240),'white')
ImageDraw.Draw(image).text((35,60),'Review the mobile menu',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',48),fill='black')
image.save(out/'synthetic-ocr.png')
subprocess.run(['espeak','-v','en-us','-s','145','-w',str(out/'synthetic-audio.wav'),'Review the mobile menu and send the report on Friday.'],check=True)
with TestClient(app) as client:
    with (out/'synthetic-ocr.png').open('rb') as f:r=client.post('/api/ocr',files={'file':f})
    assert r.status_code==200,r.text
    ocr=r.json();assert 'mobile' in ocr['text'].lower(),ocr
    with (out/'synthetic-audio.wav').open('rb') as f:r=client.post('/api/transcribe',files={'file':f})
    if r.status_code!=200:
        # CI-only diagnostic using a synthetic file, never private uploads.
        from app import transcribe
        transcribe((out/'synthetic-audio.wav').read_bytes())
    assert r.status_code==200,r.text
    audio=r.json();assert audio['text'].strip(),audio
    r=client.post('/api/llm',json={'text':'Hello','action':'translate'})
    assert r.status_code==200,r.text
    llm=r.json();assert 'hola' in llm['text'].lower(),llm
    (out/'engines.json').write_text(json.dumps({'ocr':ocr,'audio':audio,'llm':llm},ensure_ascii=False,indent=2))
    print('REAL_ENGINES_OK: Tesseract, Faster Whisper, Ollama translation sample')
