/* Contact form handler.
 *
 * The template's forms posted to Webflow's form service under the original
 * site's ID, so they are detached from it. Set ONE of these before going live:
 *   FORM_ENDPOINT  a URL that accepts a POST of form data (Formspree, Getform, your own API)
 *   CONTACT_EMAIL  fallback that opens the visitor's mail app addressed to this inbox
 * Until then the form says plainly that it is not connected.
 */
(function () {
  var FORM_ENDPOINT = '';
  var CONTACT_EMAIL = '';

  function setup(form) {
    var wrap = form.closest('.mwg044-form');
    var done = wrap && wrap.querySelector('.w-form-done');
    var fail = wrap && wrap.querySelector('.w-form-fail');
    var failText = fail && fail.querySelector('.k-form-fail');
    var defaultFail = failText ? failText.textContent : '';

    function ok() {
      form.style.display = 'none';
      if (done) done.style.display = 'block';
      if (fail) fail.style.display = 'none';
    }

    function bad(message) {
      if (failText) failText.textContent = message || defaultFail;
      if (fail) fail.style.display = 'block';
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (form.reportValidity && !form.reportValidity()) return;
      var data = new FormData(form);

      if (FORM_ENDPOINT) {
        fetch(FORM_ENDPOINT, { method: 'POST', body: data, headers: { Accept: 'application/json' } })
          .then(function (r) { if (r.ok) ok(); else bad(); })
          .catch(function () { bad(); });
      } else if (CONTACT_EMAIL) {
        var body = 'Name: ' + (data.get('name') || '') + '\nEmail: ' + (data.get('Email') || '');
        window.location.href = 'mailto:' + CONTACT_EMAIL +
          '?subject=' + encodeURIComponent('Enquiry from sanjaikatari portfolio') +
          '&body=' + encodeURIComponent(body);
        ok();
      } else {
        bad('The contact form is not connected yet.');
      }
    });
  }

  document.querySelectorAll('form[data-k-contact]').forEach(setup);
})();
