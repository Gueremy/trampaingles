"""Smoke and responsive QA of isolated/public academic deployments."""
import json
import time
from pathlib import Path
import httpx
from playwright.sync_api import sync_playwright

OUT=Path('portfolio-public-evidence'); OUT.mkdir(exist_ok=True)
SALMO='https://gbdev-salmotrack-demo.onrender.com'
API='https://gbdev-salmotrack-api.onrender.com'
NEURO='https://neuroscan-ai-zvx1.onrender.com'
DISPO='https://dispodocente-demo-9wlz.onrender.com'
TERRA='https://gbdev-terra-lab.onrender.com'
client=httpx.Client(timeout=100,follow_redirects=True)
report={'checks':[],'responsive':[],'environment':'public HTTPS deployments'}

def ready(base,path='/health'):
    for attempt in range(6):
        try:
            r=client.get(base+path)
            if r.status_code==200 and r.headers.get('content-type','').startswith('application/json'):
                report['checks'].append({'url':base+path,'status':r.status_code,'health':r.json()})
                return
        except httpx.HTTPError:
            pass
        time.sleep(10)
    raise AssertionError('Not ready: '+base)

for base in [API,NEURO,DISPO,TERRA]: ready(base)
ready(DISPO,'/ready')
r=client.post(API+'/auth/login',data={'username':'demo@example.invalid','password':'DemoSoloLectura2026!'})
assert r.status_code==200,r.status_code
headers={'Authorization':'Bearer '+r.json()['access_token']}
items=client.get(API+'/api/v2/items/',headers=headers)
assert items.status_code==200 and items.json()['total']==2
for item in items.json()['items']: assert '[DEMO]' in item['nombre']
denied=client.post(API+'/api/v2/items/',headers=headers,json={'codigo':'QA-DENIED','nombre':'Synthetic denied write','unidad_medida':'kg','categoria':'demo'})
assert denied.status_code==403,denied.status_code
assert client.get(API+'/api/v2/items/').status_code==401
report['checks'].append({'app':'salmotrack','login':200,'items':2,'anonymous':401,'read_only_write':403})
sample=Path('neuro/evidencias/ejemplos/Te-gl_10.jpg')
with sample.open('rb') as f:
    pred=client.post(NEURO+'/predict',files={'file':('public-dataset-example.jpg',f,'image/jpeg')})
assert pred.status_code==200,pred.status_code
prediction=pred.json()
assert len(prediction['puntuaciones'])==4
report['checks'].append({'app':'neuroscan','public_dataset_prediction':prediction,'status':200})

with sync_playwright() as p:
    browser=p.chromium.launch()
    ctx=browser.new_context(record_video_dir=str(OUT/'video'),viewport={'width':1440,'height':1000})
    page=ctx.new_page()
    page.set_default_timeout(30000)
    page.goto(SALMO,timeout=100000)
    page.get_by_label('Correo electrónico').fill('demo@example.invalid')
    page.get_by_label('Contraseña').fill('DemoSoloLectura2026!')
    page.get_by_role('button',name='Ingresar',exact=True).click()
    page.get_by_text('Fiordo Azul - Datos ficticios',exact=True).wait_for()
    page.get_by_role('heading',name='Dashboard Ejecutivo Gerencial',exact=True).wait_for()
    page.get_by_role('link',name='Lugares',exact=True).click()
    page.get_by_role('link',name='Centro Experimental Fiordo Azul',exact=False).click()
    page.get_by_role('heading',name='Centro Experimental Fiordo Azul [DEMO]',exact=True).wait_for()
    page.reload()
    page.get_by_role('heading',name='Centro Experimental Fiordo Azul [DEMO]',exact=True).wait_for()
    for width in [360,390,768,1024,1440,1920]:
        page.set_viewport_size({'width':width,'height':1000})
        overflow=page.evaluate('document.documentElement.scrollWidth > window.innerWidth')
        page.screenshot(path=str(OUT/f'salmotrack-{width}.png'),full_page=True)
        report['responsive'].append({'app':'salmotrack','width':width,'overflow':overflow})
    page.get_by_role('button',name='PONTON-01',exact=False).click()
    page.get_by_role('button',name='2D',exact=True).click()
    page.get_by_text('SILO-ALIM-01',exact=False).first.wait_for()
    page.screenshot(path=str(OUT/'salmotrack-zone.png'),full_page=True)
    page.goto(NEURO,timeout=100000)
    page.locator('#file').set_input_files(sample)
    page.locator('#consent').check()
    page.locator('#analyze').click()
    page.locator('#result').wait_for(state='visible')
    assert page.locator('#prediction').inner_text().strip()
    for width in [360,390,768,1024,1440,1920]:
        page.set_viewport_size({'width':width,'height':1000})
        overflow=page.evaluate('document.documentElement.scrollWidth > window.innerWidth')
        page.screenshot(path=str(OUT/f'neuroscan-{width}.png'),full_page=True)
        report['responsive'].append({'app':'neuroscan','width':width,'overflow':overflow})
    page.get_by_role('button',name='Limpiar',exact=True).click()
    page.locator('#waiting').wait_for(state='visible')
    page.goto(DISPO+'/login.html',timeout=100000)
    page.locator('#login-email').fill('juan.estudiante@universidad.cl')
    page.locator('#login-password').fill('est123')
    page.get_by_role('button',name='Ingresar',exact=True).click()
    page.wait_for_url('**/estudiante.html')
    for width in [360,390,768,1024,1440,1920]:
        page.set_viewport_size({'width':width,'height':1000})
        overflow=page.evaluate('document.documentElement.scrollWidth > window.innerWidth')
        page.screenshot(path=str(OUT/f'dispodocente-{width}.png'),full_page=True)
        report['responsive'].append({'app':'dispodocente','width':width,'overflow':overflow})
    report['checks'].append({'app':'dispodocente','student_login':True,'page':page.url,'scope':'read-only browsing; no messages or tickets sent'})
    page.goto(TERRA,timeout=100000)
    page.get_by_role('button',name='Simular asignación',exact=True).click()
    page.locator('#result').filter(has_text='100 unidades ficticias').wait_for()
    for width in [360,390,768,1024,1440,1920]:
        page.set_viewport_size({'width':width,'height':1000})
        overflow=page.evaluate('document.documentElement.scrollWidth > window.innerWidth')
        page.screenshot(path=str(OUT/f'terra-{width}.png'),full_page=True)
        report['responsive'].append({'app':'terra_lab','width':width,'overflow':overflow})
    page.get_by_role('button',name='Borrar simulación',exact=True).click()
    assert 'El resultado aparecerá aquí.' in page.locator('#result').inner_text()
    report['checks'].append({'app':'terra_lab','simulation':True,'no_financial_transaction':True,'clear':True})
    ctx.close();browser.close()
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
assert not any(row['overflow'] for row in report['responsive']), 'Horizontal overflow found; see report'
print('PORTFOLIO_PUBLIC_QA_OK')
