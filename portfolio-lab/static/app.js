const $ = s => document.querySelector(s);
const source = $('#source'), result = $('#result'), status = $('#status');
let busy = false;
function remember() {
  try { if ($('#remember').checked) sessionStorage.setItem('contextai:text', source.value); else sessionStorage.removeItem('contextai:text'); } catch { status.textContent = 'El navegador no permite memoria local.'; }
}
try { const saved = sessionStorage.getItem('contextai:text'); if (saved) { source.value = saved; $('#remember').checked = true; } } catch {}
source.addEventListener('input', remember); $('#remember').addEventListener('change', remember);
async function api(path, body) {
  const response = await fetch(path, body instanceof FormData ? {method:'POST', body} : {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)});
  const data = await response.json();
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Revisa los datos ingresados.');
  return data;
}
async function run(action) {
  if (busy) return;
  busy = true; document.querySelectorAll('button').forEach(b => b.disabled = true); status.textContent = 'Procesando…';
  try { await action(); remember(); } catch (error) { status.textContent = error.message; }
  finally { busy = false; document.querySelectorAll('button').forEach(b => b.disabled = false); }
}
function upload(id, endpoint, max) {
  return run(async () => {
    const file = $(id).files[0];
    if (!file) throw new Error('Selecciona un archivo primero.');
    if (file.size > max) throw new Error('El archivo supera el tamaño permitido.');
    const form = new FormData(); form.append('file', file);
    const data = await api(endpoint, form); source.value = data.text;
    status.textContent = (data.text ? 'Contenido extraído' : 'No se detectó contenido') + ' · ' + data.engine;
    $(id).value = '';
  });
}
$('#ocr').onclick = () => upload('#image', '/api/ocr', 8*1024*1024);
$('#transcribe').onclick = () => upload('#audio', '/api/transcribe', 10*1024*1024);
$('#organize').onclick = () => run(async () => {
  const data = await api('/api/organize', {text:source.value});
  result.textContent = 'RESUMEN\n' + data.summary.map(x=>'• '+x).join('\n') + '\n\nACCIONES\n' + (data.actions.map(x=>'• '+x).join('\n') || 'Sin acciones explícitas.') + '\n\n' + data.words + ' palabras · ' + data.engine;
  status.textContent = 'Información organizada.';
});
for (const [button, action] of [['#translate','translate'],['#explain','explain']]) $(button).onclick = () => run(async () => {
  if (source.value.length > 4000) throw new Error('El LLM local admite hasta 4.000 caracteres. Selecciona un fragmento más breve.');
  const data = await api('/api/llm', {text:source.value, action}); result.textContent = data.text; status.textContent = data.engine;
});
$('#example').onclick = () => { source.value = 'Proyecto: portal de servicios comunitarios.\nObjetivo: mejorar navegación y accesibilidad.\nTarea: revisar el menú móvil.\nResponsable: equipo de diseño.\nPendiente: enviar informe el viernes.'; remember(); status.textContent = 'Notas ficticias cargadas. Puedes editarlas.'; };
$('#clear').onclick = () => { source.value = ''; result.textContent = 'El resultado aparecerá aquí.'; $('#remember').checked = false; $('#image').value = ''; $('#audio').value = ''; remember(); status.textContent = 'Texto y memoria borrados.'; };
fetch('/health').then(r=>{if(!r.ok) throw new Error();return r.json();}).then(d => {
  const c = d.capabilities;
  $('#capabilities').textContent = `Organizador disponible · OCR: ${c.ocr || 'no instalado'} · Audio: ${c.audio ? 'Whisper local' : 'modelo no disponible'} · LLM: ${c.llm ? 'habilitado; requiere Ollama' : 'desactivado'}`;
}).catch(() => { $('#capabilities').textContent = 'No se pudo comprobar el servidor. Intenta recargar.'; });
