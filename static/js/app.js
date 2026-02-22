(function () {
  const form = document.getElementById('analyze-form');
  const emailText = document.getElementById('email-text');
  const submitBtn = document.getElementById('submit-btn');
  const inputError = document.getElementById('input-error');
  const resultsSection = document.getElementById('results-section');
  const resultsContainer = document.getElementById('results-container');
  const loadingSection = document.getElementById('loading-section');

  const SAMPLE_PHISHING = `Subject: Urgent - Your account has been suspended

Dear Valued Customer,

We have detected unusual activity on your account. Your access has been temporarily suspended for your security.

To restore your account immediately, please verify your identity by clicking the link below:

https://secure-login-verify.com/account

You must complete this within 24 hours or your account will be permanently closed.

Do not ignore this message. Click here to confirm your password and unlock your account.

Best regards,
Security Team`;

  const SAMPLE_LEGIT = `Subject: Receipt for your order #2847

Hi,

Thanks for your order. Your payment has been received.

Order summary:
- Item: Wireless mouse
- Total: $29.99

We'll send a tracking number when the package ships. You can check status anytime in your account under Orders.

Questions? Reply to this email or visit our help page.

— Support`;

  function showError(msg) {
    inputError.textContent = msg;
    inputError.hidden = false;
  }

  function clearError() {
    inputError.textContent = '';
    inputError.hidden = true;
  }

  function setLoading(loading) {
    loadingSection.hidden = !loading;
    submitBtn.disabled = loading;
    if (loading) resultsSection.hidden = true;
  }

  function escapeHtml(s) {
    if (s == null) return '';
    const div = document.createElement('div');
    div.textContent = s;
    return div.innerHTML;
  }

  function renderResult(data) {
    const isPhishing = data.classification === 'Phishing';
    const clsClass = isPhishing ? 'phishing' : (data.classification === 'Legitimate' ? 'legitimate' : 'unknown');
    const cardClass = isPhishing ? 'highlight-phishing' : 'highlight-legit';
    const confidencePct = Math.round((data.confidence || 0) * 100);

    let html = '';

    html += `
      <div class="result-card ${cardClass}" data-index="0">
        <h3>Classification</h3>
        <div class="value ${clsClass}">${escapeHtml(data.classification)}</div>
        <div class="meta">Confidence: ${confidencePct}%</div>
        <div class="confidence-bar-wrap">
          <div class="confidence-bar" style="width: 0%; background: var(--${isPhishing ? 'danger' : 'safe'});" data-width="${confidencePct}"></div>
        </div>
      </div>
    `;

    html += `
      <div class="result-card" data-index="1">
        <h3>Detected intent</h3>
        <div class="value">${escapeHtml(data.intent)}</div>
        <div class="meta">Confidence: ${Math.round((data.intent_confidence || 0) * 100)}%</div>
        ${data.intent_evidence && data.intent_evidence.length ? `
          <ul class="indicators-list">
            ${data.intent_evidence.slice(0, 5).map(function (e) { return '<li>' + escapeHtml(e) + '</li>'; }).join('')}
          </ul>
        ` : ''}
      </div>
    `;

    if (data.trigger_indicators && data.trigger_indicators.length) {
      html += `
        <div class="result-card" data-index="2">
          <h3>Psychological triggers</h3>
          <ul class="indicators-list">
            ${data.trigger_indicators.map(function (t) {
              const badgeClass = (t.trigger || '').toLowerCase().replace(/\s+/g, '');
              const phrases = (t.phrases || []).slice(0, 4).join(', ');
              return '<li><span class="badge ' + badgeClass + '">' + escapeHtml(t.trigger) + '</span> ' + escapeHtml(phrases) + '</li>';
            }).join('')}
          </ul>
        </div>
      `;
    }

    if (data.rule_highlights && data.rule_highlights.length) {
      html += `
        <div class="result-card" data-index="3">
          <h3>Rule / pattern matches</h3>
          <ul class="indicators-list">
            ${data.rule_highlights.slice(0, 12).map(function (r) {
              return '<li><strong>' + escapeHtml(r.rule_id) + '</strong>: ' + escapeHtml(r.description || r.matched_text) + '</li>';
            }).join('')}
          </ul>
        </div>
      `;
    }

    html += `
      <div class="result-card" data-index="4">
        <h3>Summary</h3>
        <div class="reason-summary">${escapeHtml(data.reason_summary || 'No summary.')}</div>
      </div>
    `;

    if (data.error_message) {
      html += '<div class="result-card highlight-phishing" data-index="5"><div class="reason-summary">' + escapeHtml(data.error_message) + '</div></div>';
    }

    resultsContainer.innerHTML = html;
    resultsSection.hidden = false;

    requestAnimationFrame(function () {
      var cards = resultsContainer.querySelectorAll('.result-card');
      cards.forEach(function (card, i) {
        card.style.animationDelay = (i * 0.08) + 's';
      });
      var bar = resultsContainer.querySelector('.confidence-bar[data-width]');
      if (bar) {
        var w = bar.getAttribute('data-width') || '0';
        requestAnimationFrame(function () {
          bar.style.width = w + '%';
        });
      }
      resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    clearError();
    const text = (emailText.value || '').trim();
    if (!text) {
      showError('Please enter or paste email content.');
      return;
    }
    setLoading(true);
    fetch('/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email_text: text })
    })
      .then(function (res) { return res.json(); })
      .then(function (data) {
        setLoading(false);
        renderResult(data);
      })
      .catch(function () {
        setLoading(false);
        showError('Request failed. Please try again.');
      });
  });

  document.getElementById('sample-phishing').addEventListener('click', function () {
    emailText.value = SAMPLE_PHISHING;
    clearError();
    emailText.focus();
  });

  document.getElementById('sample-legit').addEventListener('click', function () {
    emailText.value = SAMPLE_LEGIT;
    clearError();
    emailText.focus();
  });

  var themeToggle = document.getElementById('theme-toggle');
  if (themeToggle) {
    themeToggle.addEventListener('click', function () {
      var html = document.documentElement;
      var isLight = html.classList.toggle('theme-light');
      try {
        localStorage.setItem('phishing-detector-theme', isLight ? 'light' : 'dark');
      } catch (e) {}
    });
  }
})();
