const el = id => document.getElementById(id);
const archivo = el('archivo'), vista = el('vista'), form = el('reporte');
const boton = el('enviar'), etiqueta = boton.innerHTML;
let url;
function limpiar() {
  if (url) URL.revokeObjectURL(url);
  archivo.value = '';
  vista.hidden = true;
  el('zona').hidden = false;
  el('error').textContent = '';
}
el('quitar').onclick = limpiar;
archivo.onchange = () => {
  const f = archivo.files[0];
  if (!f) return limpiar();
  if (!['image/png', 'image/jpeg'].includes(f.type) || f.size > 5242880) {
    limpiar();
    el('error').textContent = 'Selecciona un PNG o JPG de hasta 5 MB.';
    return;
  }
  el('error').textContent = '';
  url = URL.createObjectURL(f);
  vista.querySelector('img').src = url;
  vista.querySelector('span').textContent = f.name;
  vista.hidden = false;
  el('zona').hidden = true;
};
function leer(f) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result.split(',')[1]);
    reader.onerror = () => reject(new Error('No se pudo leer el archivo.'));
    reader.readAsDataURL(f);
  });
}
form.onsubmit = async event => {
  event.preventDefault();
  const asunto = el('asunto').value.trim(), detalle = el('detalle').value.trim();
  const f = archivo.files[0];
  if (!asunto) {
    el('error').textContent = 'Escribe un asunto.';
    return;
  }
  el('error').textContent = '';
  boton.disabled = true;
  boton.textContent = 'Enviando…';
  try {
    const imagen = f ? await leer(f) : null;
    const res = await fetch('/tickets', {method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({asunto, detalle, imagen})});
    const resultado = await res.json();
    if (!res.ok) throw new Error(resultado.error);
    el('numero').textContent = 'Ticket #' + resultado.id;
    el('resumen').textContent = asunto + (f ? ' · Captura adjunta' : '');
    form.hidden = true;
    el('exito').hidden = false;
    el('otro').focus();
  } catch (error) {
    el('error').textContent = error.message || 'No se pudo confirmar el envío.';
  } finally {
    boton.disabled = false;
    boton.innerHTML = etiqueta;
  }
};
el('otro').onclick = () => {
  form.reset();
  limpiar();
  el('exito').hidden = true;
  form.hidden = false;
  el('asunto').focus();
};
