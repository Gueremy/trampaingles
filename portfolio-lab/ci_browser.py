import json
from pathlib import Path
from playwright.sync_api import sync_playwright

out=Path('ci-evidence');out.mkdir(exist_ok=True)
sizes=[360,390,768,1024,1440,1920]
results=[]
with sync_playwright() as p:
    browser=p.chromium.launch()
    context=browser.new_context(record_video_dir=str(out/'video'),viewport={'width':1440,'height':1000})
    page=context.new_page();page.goto('http://127.0.0.1:8765')
    page.get_by_role('button',name='Usar notas ficticias').click()
    page.get_by_role('button',name='Resumen y tareas').click()
    page.locator('#result').filter(has_text='ACCIONES').wait_for()
    assert 'revisar' in page.locator('#result').inner_text()
    page.locator('#remember').check();page.reload()
    assert 'portal de servicios' in page.locator('#source').input_value()
    page.locator('#image').set_input_files(out/'synthetic-ocr.png')
    page.get_by_role('button',name='Extraer texto de imagen').click()
    page.locator('#status').filter(has_text='Contenido extraído').wait_for()
    assert 'mobile' in page.locator('#source').input_value().lower()
    for width in sizes:
        page.set_viewport_size({'width':width,'height':1000})
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'),width
        page.screenshot(path=str(out/f'contextai-{width}.png'),full_page=True)
        results.append({'width':width,'horizontal_overflow':False})
    page.get_by_role('button',name='Borrar texto y memoria').click();page.reload()
    assert page.locator('#source').input_value()==''
    context.close();browser.close()
(out/'responsive.json').write_text(json.dumps({'environment':'isolated GitHub CI, not Render','sizes':results,'flow':'example, organize, opt-in memory, reload, real OCR, erase'},indent=2))
print('BROWSER_OK: 6 viewports; organization, memory, real OCR and erase')
