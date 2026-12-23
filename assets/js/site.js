(function () {
  'use strict';
  var html = document.documentElement;
  var alt = document.querySelector('link[rel=alternate][hreflang="pt-BR"]');
  var english = html.lang === 'en';

  // Links antigos usavam ?lang=pt-br para trocar o idioma na mesma página.
  var asked = new URLSearchParams(location.search).get('lang');
  if (english && alt && asked && /^pt/i.test(asked)) {
    location.replace(new URL(alt.href).pathname + location.hash);
    return;
  }

  var KEY = 'lang-bar-closed';
  function closed() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  var bar = document.getElementById('lang-bar');
  if (bar && english && /^pt/i.test(navigator.language || '') && !closed()) {
    bar.hidden = false;
    bar.addEventListener('click', function (e) {
      if (!e.target.closest('a,button')) return;
      try { localStorage.setItem(KEY, '1'); } catch (err) { /* armazenamento bloqueado */ }
      bar.hidden = true;
    });
  }

  document.querySelectorAll('.slides').forEach(function (fig) {
    var img = fig.querySelector('img');
    var input = fig.querySelector('input');
    var label = fig.querySelector('figcaption');
    var list = JSON.parse(fig.dataset.slides);
    input.addEventListener('pointerenter', function () {
      list.forEach(function (s) { new Image().src = s[0]; });
    }, { once: true });
    input.addEventListener('input', function () {
      var s = list[input.value];
      img.src = s[0];
      img.alt = s[2];
      label.textContent = s[1];
      input.setAttribute('aria-valuetext', s[1]);
    });
  });
})();
