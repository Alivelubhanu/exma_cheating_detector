const samples = {
  clean: `The water cycle is when water moves around the earth continuously. First, water from oceans gets heated by the sun and turns into vapor, this is called evaporation. Then the vapor rises up and cools down to form clouds, which is condensation. After that the water falls back as rain or snow, called precipitation. I think this is really important because it shows how water keeps getting recycled on our planet and nothing is wasted.`,

  suspicious: `Photosynthesis is the process by which plants make their own food using sunlight. The process involves chlorophyll absorbing light energy, which is then utilized in the conversion of carbon dioxide and water into glucose and oxygen. Plants need this to grow and survive. The light-dependent reactions occur in the thylakoid membrane, while the Calvin cycle takes place in the stroma. I learned about this in class and it is pretty interesting how plants basically make their own energy from sunlight.`,

  cheating: `The mitochondria serve as the primary site of aerobic respiration in eukaryotic cells, facilitating the biochemical oxidation of substrates via the tricarboxylic acid cycle and oxidative phosphorylation. The inner mitochondrial membrane houses the electron transport chain, wherein a series of redox reactions culminate in the chemiosmotic synthesis of adenosine triphosphate through ATP synthase. This bioenergetic process is fundamental to cellular homeostasis, with an estimated 30 to 32 ATP molecules generated per molecule of glucose oxidized under standard physiological conditions.`,

  ai: `It is important to note that climate change is one of the most pressing issues facing humanity today. Furthermore, the greenhouse effect plays a vital role in regulating Earth's temperature. In summary, it can be observed that carbon dioxide emissions have increased significantly over the past century. Moreover, it is worth mentioning that renewable energy sources are a key aspect of addressing this challenge. That being said, all things considered, it is crucial to understand that collective action is essential for meaningful progress in the realm of environmental sustainability.`
};

// Verdict config including AI Generated
const verdictConfig = {
  'Likely Authentic':  { cls: 'verdict-safe',   icon: '✓', label: 'Likely Authentic',  sub: 'No significant indicators of academic dishonesty.' },
  'Suspicious':        { cls: 'verdict-warn',   icon: '⚠', label: 'Suspicious',         sub: 'Mixed signals — follow-up examination recommended.' },
  'Cheating Detected': { cls: 'verdict-danger', icon: '✕', label: 'Cheating Detected',  sub: 'Strong indicators of plagiarism or copied content.' },
  'AI Generated':      { cls: 'verdict-ai',     icon: '🤖', label: 'AI Generated Text', sub: 'Answer is highly likely to be written by an AI tool (ChatGPT, Gemini, etc.).' },
};

let selectedFile = null;

function loadSample(type) {
  document.getElementById('answerText').value = samples[type];
  updateWordCount();
  hideError();
}

function updateWordCount() {
  const txt   = document.getElementById('answerText').value.trim();
  const words = txt ? txt.split(/\s+/).length : 0;
  document.getElementById('wordCount').textContent = words + ' words';
}

function clearAll() {
  document.getElementById('answerText').value = '';
  document.getElementById('studentName').value = '';
  document.getElementById('subject').value = '';
  updateWordCount();
  resetResults();
  hideError();
}

function clearImage() {
  selectedFile = null;
  document.getElementById('imageFile').value = '';
  document.getElementById('imagePreview').style.display = 'none';
  document.getElementById('imageError').style.display = 'none';
  document.getElementById('uploadZone').classList.remove('has-file');
}

function resetResults() {
  document.getElementById('resultsArea').style.display = 'none';
  document.getElementById('placeholder').style.display = 'block';
  document.getElementById('savedNotice').style.display = 'none';
  document.getElementById('extractedNotice').style.display = 'none';
}

function hideError() {
  document.getElementById('errorMsg').style.display = 'none';
}

function showError(msg) {
  const e = document.getElementById('errorMsg');
  e.textContent = msg;
  e.style.display = 'block';
}

function showImageError(msg) {
  const e = document.getElementById('imageError');
  e.textContent = msg;
  e.style.display = 'block';
}

function setLoading(loading) {
  const btn = document.getElementById('analyzeBtn');
  const txt = document.getElementById('btnText');
  btn.disabled = loading;
  txt.innerHTML = loading ? '<span class="spinner"></span>Analyzing...' : 'Analyze Answer';
}

function setImageLoading(loading) {
  const btn = document.getElementById('analyzeImageBtn');
  const txt = document.getElementById('imgBtnText');
  btn.disabled = loading;
  txt.innerHTML = loading ? '<span class="spinner"></span>Extracting & Analyzing...' : 'Analyze Image';
}

function switchInputTab(name, btn) {
  document.querySelectorAll('.input-tab').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.input-section').forEach(s => s.style.display = 'none');
  btn.classList.add('active');
  document.getElementById('input-' + name).style.display = 'block';
  resetResults();
}

function switchTab(name, btn) {
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
  if (btn) btn.classList.add('active');
  const el = document.getElementById('tab-' + name);
  if (el) el.classList.add('active');
}

// ── Image upload handlers ────────────────────────────────────────────────
function handleFileSelect(input) {
  if (input.files && input.files[0]) {
    setImageFile(input.files[0]);
  }
}

function handleDragOver(e) {
  e.preventDefault();
  e.stopPropagation();
  document.getElementById('uploadZone').classList.add('drag-over');
}

function handleDrop(e) {
  e.preventDefault();
  e.stopPropagation();
  document.getElementById('uploadZone').classList.remove('drag-over');
  const file = e.dataTransfer.files[0];
  if (file && file.type.startsWith('image/')) {
    setImageFile(file);
  } else {
    showImageError('Please drop an image file (JPG, PNG, BMP).');
  }
}

function setImageFile(file) {
  selectedFile = file;
  document.getElementById('imageError').style.display = 'none';
  document.getElementById('uploadZone').classList.add('has-file');

  const reader = new FileReader();
  reader.onload = e => {
    document.getElementById('previewImg').src = e.target.result;
    document.getElementById('imageName').textContent = '📎 ' + file.name + ' (' + (file.size / 1024).toFixed(1) + ' KB)';
    document.getElementById('imagePreview').style.display = 'block';
  };
  reader.readAsDataURL(file);
}

async function analyzeImage() {
  if (!selectedFile) { showImageError('Please select an image first.'); return; }
  document.getElementById('imageError').style.display = 'none';
  setImageLoading(true);

  const formData = new FormData();
  formData.append('image', selectedFile);
  formData.append('student_name', document.getElementById('studentName').value.trim() || 'Anonymous');
  formData.append('subject', document.getElementById('subject').value.trim() || 'General');

  try {
    const res  = await fetch('/analyze-image', { method: 'POST', body: formData });
    const data = await res.json();
    if (!res.ok) { showImageError(data.error || 'Analysis failed.'); setImageLoading(false); return; }

    renderResults(data);

    if (data.extracted_text) {
      document.getElementById('extractedNotice').style.display = 'block';
      document.getElementById('extractedText').textContent = data.extracted_text;
    }
  } catch (err) {
    showImageError('Could not connect to server. Is Flask running?');
  } finally {
    setImageLoading(false);
  }
}

// ── Text analyze ─────────────────────────────────────────────────────────
async function analyze() {
  const text        = document.getElementById('answerText').value.trim();
  const studentName = document.getElementById('studentName').value.trim();
  const subject     = document.getElementById('subject').value.trim();
  hideError();

  if (text.split(/\s+/).length < 15) {
    showError('Please enter at least 15 words for a meaningful analysis.');
    return;
  }

  setLoading(true);

  try {
    const res  = await fetch('/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, student_name: studentName, subject })
    });
    const data = await res.json();
    if (!res.ok) { showError(data.error || 'Analysis failed.'); setLoading(false); return; }
    renderResults(data);
    document.getElementById('extractedNotice').style.display = 'none';
  } catch (err) {
    showError('Could not connect to server. Is Flask running?');
  } finally {
    setLoading(false);
  }
}

// ── Render results ───────────────────────────────────────────────────────
function renderResults(data) {
  document.getElementById('placeholder').style.display = 'none';
  document.getElementById('resultsArea').style.display = 'block';

  const v = verdictConfig[data.verdict] || verdictConfig['Likely Authentic'];
  document.getElementById('verdictBox').className = 'verdict-box ' + v.cls;
  document.getElementById('verdictBox').innerHTML = `
    <div class="verdict-icon">${v.icon}</div>
    <div class="verdict-label">${v.label}</div>
    <div class="verdict-sub">${v.sub}</div>
    <div style="margin-top:8px;font-size:13px;font-weight:600">Overall Suspicion: ${data.suspicion_score}/100</div>`;

  setScore('susp',  data.suspicion_score, data.verdict);
  setScore('ai',    data.ai_score,        data.verdict);
  setScore('plag',  data.plagiarism_risk, data.verdict);
  setScore('style', data.style_score,     data.verdict);

  // Signals
  document.getElementById('signalsList').innerHTML = data.signals.map(s => {
    const cls = s.level === 'danger' ? 'sig-danger' : s.level === 'warning' || s.level === 'warn' ? 'sig-warn' : 'sig-safe';
    return `<li><span class="sig-dot ${cls}"></span>${s.text}</li>`;
  }).join('');

  // Report
  document.getElementById('reportText').textContent = data.report;

  // Linguistics
  document.getElementById('statsGrid').innerHTML = [
    ['Word Count',       data.word_count],
    ['Sentences',        data.sentence_count],
    ['Avg Sent Length',  data.avg_sentence_len + ' words'],
    ['Type-Token Ratio', data.ttr + '%'],
    ['Flesch-Kincaid',   data.flesch_kincaid],
    ['Sent Variance',    data.sentence_variance],
  ].map(([k, v]) => `<div class="stat-item"><div class="stat-name">${k}</div><div class="stat-value">${v}</div></div>`).join('');

  document.getElementById('savedNotice').style.display = 'block';
  switchTab('signals', document.querySelector('.tab'));
}

function setScore(id, val, verdict) {
  let cls, fill;
  if (verdict === 'AI Generated') {
    cls  = 'ai-text';
    fill = 'fill-ai';
  } else {
    cls  = val >= 55 ? 'danger-text' : val >= 22 ? 'warn-text' : 'safe-text';
    fill = val >= 55 ? 'fill-danger'  : val >= 22 ? 'fill-warn'  : 'fill-safe';
  }
  document.getElementById('sc-' + id).textContent = val + '/100';
  document.getElementById('sc-' + id).className   = 'score-val ' + cls;
  const bar = document.getElementById('bar-' + id);
  bar.className = 'bar-fill ' + fill;
  setTimeout(() => { bar.style.width = val + '%'; }, 50);
}