/* quiz.js — lógica de la herramienta Quiz Wooclap */
(function () {
  function showMsg(texto, error) {
    var b = document.getElementById('banner');
    if (!b) return;
    b.textContent = texto;
    b.className = 'banner ' + (error ? 'error' : 'ok');
  }

  document.addEventListener('DOMContentLoaded', function () {
    var input = document.getElementById('file-input');
    if (input) {
      input.addEventListener('change', function () {
        var files = input.files || [];
        Array.prototype.forEach.call(files, function (f) {
          var reader = new FileReader();
          reader.onload = function () {
            var cont = document.getElementById('lista-archivos');
            if (cont) {
              cont.innerHTML += '<div style="padding:6px;border-bottom:1px solid #e5e7eb;">📄 ' + f.name + ' (' + f.size + ' bytes)</div>';
            }
            showMsg('Archivo añadido: ' + f.name, false);
          };
          if (['pdf','docx','doc'].indexOf(f.name.split('.').pop().toLowerCase()) >= 0) {
            reader.readAsArrayBuffer(f);
          } else {
            reader.readAsText(f);
          }
        });
      });
    }

    var btn = document.getElementById('btn-generar');
    if (btn) {
      btn.addEventListener('click', function () {
        var cont = document.getElementById('lista-archivos');
        if (!cont || cont.children.length === 0) {
          showMsg('Sube al menos un documento primero.', true);
          return;
        }
        btn.disabled = true;
        showMsg('Generando preguntas con IA…', false);
        fetch('/api/analizar', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ texto: 'Documento subido', num_preguntas: 5 })
        })
        .then(function (r) { return r.json(); })
        .then(function (data) {
          var res = document.getElementById('resultado-quiz');
          if (res) {
            res.innerHTML = '<div class="quiz-card"><h3>Preguntas generadas</h3><pre style="white-space:pre-wrap;font-size:12px">' + (data.texto || JSON.stringify(data)) + '</pre></div>';
          }
          showMsg('Preguntas generadas.', false);
        })
        .catch(function (e) { showMsg('Error: ' + e.message, true); })
        .finally(function () { btn.disabled = false; });
      });
    }

    var btnExp = document.getElementById('btn-exportar');
    if (btnExp) {
      btnExp.addEventListener('click', function () {
        showMsg('Exportación a Wooclap (.xlsx) disponible próximamente.', false);
      });
    }
  });
})();
