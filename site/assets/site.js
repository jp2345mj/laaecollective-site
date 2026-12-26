(function () {
  // Filter chips: type and platform work together
  var sel = { f: 'all', p: 'all' };
  document.querySelectorAll('.filter').forEach(function (b) {
    b.addEventListener('click', function () {
      var k = b.dataset.f ? 'f' : 'p';
      sel[k] = b.dataset[k];
      b.parentNode.querySelectorAll('.filter').forEach(function (c) { c.classList.toggle('on', c === b); c.setAttribute('aria-pressed', c === b); });
      var shown = 0;
      document.querySelectorAll('#apps .card').forEach(function (c) {
        var ok = (sel.f === 'all' || c.dataset.cat === sel.f) && (sel.p === 'all' || c.dataset.plat.split(' ').indexOf(sel.p) >= 0);
        c.hidden = !ok; if (ok) shown++;
      });
      var none = document.getElementById('none'); if (none) none.hidden = shown > 0;
    });
  });
  // Contact form
  var f = document.getElementById('cform');
  if (!f) return;
  var status = document.getElementById('cstatus'), cfg = window.LAAE || {};
  function say(t, bad) { status.textContent = t; status.className = bad ? 'bad' : 'ok'; }
  f.addEventListener('submit', function (ev) {
    ev.preventDefault();
    if (!f.checkValidity()) { say('Please fill in your name, a valid email and a message.', true); f.reportValidity(); return; }
    if (f.botcheck.value) return;
    var d = { name: f.name.value.trim(), email: f.email.value.trim(), app: f.app.value, message: f.message.value.trim() };
    var subject = 'Website contact: ' + d.app;
    if (!cfg.key) {
      // No form service set yet: open the visitor's own email app instead.
      location.href = 'mailto:' + cfg.email + '?subject=' + encodeURIComponent(subject) +
        '&body=' + encodeURIComponent(d.message + '\n\n' + d.name);
      say('Your email app should open with the message ready to send.');
      return;
    }
    var btn = f.querySelector('button'); btn.disabled = true; say('Sending…');
    fetch('https://api.web3forms.com/submit', {
      method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ access_key: cfg.key, subject: subject, from_name: 'LAAE Collective website',
        name: d.name, email: d.email, app: d.app, message: d.message })
    }).then(function (r) { return r.json(); }).then(function (j) {
      if (!j.success) throw new Error();
      f.reset(); say('Thank you! Your message was sent. We will reply by email.');
    }).catch(function () {
      say('Sorry, that did not send. Please email ' + cfg.email + ' instead.', true);
    }).then(function () { btn.disabled = false; });
  });
})();
