import { validateRequest, mexicoToday } from './contact-validation.js';
import { contactTranslator } from './contact-language.js';
const translate = contactTranslator(document.documentElement.lang);

const form = document.querySelector('#quote-form');
if (form) {
  const status = document.querySelector('#quote-status');
  const submit = form.querySelector('[type="submit"]');
  const success = document.querySelector('#quote-success');
  let requestId = crypto.randomUUID();
  let busy = false;
  let lastPayload = null;
  const lang = document.documentElement.lang.startsWith('en') ? 'en' : 'es';
  form.elements.date.min = mexicoToday();

  function showErrors(errors) {
    form.querySelectorAll('[aria-invalid]').forEach(el => el.removeAttribute('aria-invalid'));
    form.querySelectorAll('.field-error').forEach(el => { el.textContent = ''; });
    for (const [key, message] of Object.entries(errors)) {
      const control = form.elements.namedItem(key);
      if (control) control.setAttribute('aria-invalid', 'true');
      const label = document.getElementById(`error-${key}`);
      if (label) label.textContent = translate(message);
    }
  }

  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (busy) return;
    const input = Object.fromEntries(new FormData(form));
    input.consent = form.elements.consent.checked;
    const { data, errors } = validateRequest(input);
    showErrors(errors);
    if (Object.keys(errors).length) {
      status.textContent = translate('Revisa los campos señalados.');
      form.querySelector('[aria-invalid="true"]')?.focus();
      return;
    }
    // Keep the same request ID for an identical retry; a genuinely different
    // enquiry gets a new one. No contact data is stored in browser storage.
    const payload = {...data, lang};
    const fingerprint = JSON.stringify(payload);
    if (lastPayload !== null && fingerprint !== lastPayload) requestId = crypto.randomUUID();
    lastPayload = fingerprint;
    busy = true;
    submit.disabled = true;
    submit.textContent = translate('Enviando…');
    form.setAttribute('aria-busy', 'true');
    status.textContent = translate('Estamos enviando tu solicitud…');
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 20000);
    try {
      const response = await fetch(form.action, {
        method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        body: JSON.stringify({ ...payload, requestId }), signal: controller.signal, credentials: 'omit', cache: 'no-store'
      });
      const result = await response.json().catch(() => null);
      if (!response.ok || result?.received !== true || !/^ROS-[A-F0-9]{10}$/.test(result.receipt ?? '')) {
        if (result?.errors) showErrors(result.errors);
        const message = response.status === 429
          ? (lang === 'en' ? 'You have sent several requests. Please wait 15 minutes or message us on Instagram.' : 'Has enviado varias solicitudes. Espera 15 minutos o escríbenos en Instagram.')
          : translate('No pudimos confirmar el envío. Conservamos tus datos; puedes intentarlo otra vez o escribirnos en Instagram.');
        status.textContent = message;
        const invalid = form.querySelector('[aria-invalid="true"]');
        (invalid || status).focus();
        return;
      }
      document.querySelector('#quote-receipt').textContent = result.receipt;
      form.reset();
      form.hidden = true;
      status.textContent = '';
      success.hidden = false;
      success.focus({ preventScroll: true });
      success.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth', block: 'start' });
    } catch {
      status.textContent = translate('No pudimos confirmar el envío. Tus datos siguen aquí; revisa tu conexión e inténtalo otra vez.');
      status.focus();
    } finally {
      clearTimeout(timer);
      busy = false;
      submit.disabled = false;
      submit.textContent = translate('Iniciar proyecto');
      form.removeAttribute('aria-busy');
    }
  });

  document.querySelector('#quote-another').addEventListener('click', () => {
    requestId = crypto.randomUUID();
    lastPayload = null;
    success.hidden = true;
    form.hidden = false;
    showErrors({});
    form.elements.name.focus();
  });
}
