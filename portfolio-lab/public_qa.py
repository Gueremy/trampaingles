"""Public deployment checks using synthetic input; no credentials or client data."""
import json
import time
from pathlib import Path
import httpx
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

OUT = Path('public-evidence')
OUT.mkdir(exist_ok=True)
URLS = {'contextai': 'https://gbdev-contextai-demo.onrender.com',
        'territorio': 'https://gbdev-territorio-demo.onrender.com'}
report = {'environment': 'public Render deployments', 'checks': [], 'responsive': []}
client = httpx.Client(timeout=100, follow_redirects=True)
for name, base in URLS.items():
    for attempt in range(8):
        try:
            r = client.get(base + '/health')
            if r.status_code == 200 and r.headers.get('content-type', '').startswith('application/json'):
                report['checks'].append({'app': name, 'health': r.json()})
                break
        except httpx.HTTPError:
            pass
        time.sleep(12)
    else:
        raise AssertionError(f'{name}: health unavailable')

image = Image.new('RGB', (1000, 160), 'white')
draw = ImageDraw.Draw(image)
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 38)
draw.text((25, 45), 'Task: review the mobile menu.', fill='black', font=font)
image.save(OUT / 'synthetic-ocr.png')

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(record_video_dir=str(OUT / 'video'), viewport={'width':1440,'height':1000})
    page = ctx.new_page()
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.goto(URLS['contextai'], timeout=100000)
    page.get_by_role('button', name='Usar notas ficticias').click()
    page.get_by_role('button', name='Resumen y tareas').click()
    page.locator('#result').filter(has_text='ACCIONES').wait_for()
    page.locator('#remember').check()
    page.reload()
    assert 'portal de servicios' in page.locator('#source').input_value()
    page.locator('#image').set_input_files(OUT / 'synthetic-ocr.png')
    page.get_by_role('button', name='Extraer texto de imagen').click()
    page.locator('#status').filter(has_text='Contenido extra').wait_for(timeout=30000)
    assert 'mobile' in page.locator('#source').input_value().lower()
    for width in [360, 390, 768, 1024, 1440, 1920]:
        page.set_viewport_size({'width':width,'height':1000})
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'), width
        page.screenshot(path=str(OUT / f'contextai-{width}.png'), full_page=True)
        report['responsive'].append({'app':'contextai','width':width,'overflow':False})
    page.get_by_role('button', name='Borrar texto y memoria').click()
    page.reload()
    assert page.locator('#source').input_value() == ''
    report['checks'].append({'app':'contextai','flow':'organize, memory reload, real OCR, erase','pass':True})
    page.goto(URLS['territorio'], timeout=100000)
    page.locator('#status').filter(has_text='3 propiedades').wait_for(timeout=30000)
    page.locator('#search').fill('Bosque')
    page.get_by_role('button',name='Buscar',exact=True).click()
    page.locator('#status').filter(has_text='1 propiedades').wait_for()
    page.get_by_role('button',name='Ver ficha').click()
    page.get_by_role('button',name='Registrar consulta simulada').click()
    page.locator('#inquiry-status').filter(has_text='registrada').wait_for()
    page.screenshot(path=str(OUT/'territorio-detail.png'),full_page=True)
    page.get_by_role('button',name='Cerrar ficha').click()
    page.locator('#search').fill('')
    page.get_by_role('button',name='Buscar',exact=True).click()
    page.locator('#status').filter(has_text='3 propiedades').wait_for()
    for width in [360, 390, 768, 1024, 1440, 1920]:
        page.set_viewport_size({'width':width,'height':1000})
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'), width
        page.screenshot(path=str(OUT / f'territorio-{width}.png'), full_page=True)
        report['responsive'].append({'app':'territorio','width':width,'overflow':False})
    report['checks'].append({'app':'territorio','flow':'catalog, filter, detail, synthetic inquiry','pass':True})
    assert not errors, errors
    report['page_errors'] = errors
    ctx.close()
    browser.close()
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2), encoding='utf-8')
print('PUBLIC_DEPLOYMENT_QA_OK')
