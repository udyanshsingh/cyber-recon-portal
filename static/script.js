// static/script.js - client for /scan stream and Save/Export
document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('scan-form');
  const status = document.getElementById('status');
  const geoDiv = document.getElementById('geo');
  const whoisDiv = document.getElementById('whois');
  const sslDiv = document.getElementById('ssl');
  const stopBtn = document.getElementById('stop-btn');
  const liveIndicator = document.getElementById('live-indicator');
  const table = document.getElementById('results-table');
  const tbody = document.getElementById('results-body');
  const saveBtn = document.getElementById('save-report');
  const csvBtn = document.getElementById('export-csv');
  const pdfBtn = document.getElementById('export-pdf');
  const saveMsg = document.getElementById('save-msg');

  let controller = null;
  let collected = [];
  let meta = null;

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    tbody.innerHTML = '';
    collected = [];
    meta = null;
    geoDiv.textContent = '';
    whoisDiv.textContent = '';
    sslDiv.textContent = '';
    saveBtn.disabled = true; csvBtn.disabled = true; pdfBtn.disabled = true; saveMsg.textContent = '';

    const target = document.getElementById('target').value.trim();
    const start = document.getElementById('start').value.trim();
    const end = document.getElementById('end').value.trim();

    const payload = { target: target };
    if (start && end) { payload.start_port = parseInt(start); payload.end_port = parseInt(end); }
    else { payload.start_port = 1; payload.end_port = 1024; }
    payload.max_workers = 120;

    startStream(payload);
  });

  stopBtn.addEventListener('click', () => {
    if (controller) {
      controller.abort();
      status.textContent = 'Canceled';
      liveIndicator.classList.remove('on'); liveIndicator.classList.add('off');
      stopBtn.disabled = true;
    }
  });

  saveBtn.addEventListener('click', async () => {
    if (!meta) return;
    saveBtn.disabled = true; saveMsg.textContent = 'Saving...';
    const payload = { target: meta.target, resolved_ip: meta.resolved_ip, geo: meta.geo, whois: meta.whois, ssl: meta.ssl, timestamp: Date.now(), results: collected };
    try {
      const r = await fetch('/save-report', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload) });
      const j = await r.json();
      if (j.ok) saveMsg.innerHTML = `Saved — <a href="${j.download_url}" target="_blank">Download</a>`;
      else saveMsg.textContent = 'Save failed';
    } catch (err) {
      saveMsg.textContent = 'Save error';
    } finally { saveBtn.disabled = false; }
  });

  csvBtn.addEventListener('click', async () => {
    if (!meta) return;
    csvBtn.disabled = true; saveMsg.textContent = 'Preparing CSV...';
    const payload = { target: meta.target, resolved_ip: meta.resolved_ip, geo: meta.geo, results: collected };
    try {
      const r = await fetch('/export/csv', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload) });
      if (!r.ok) { saveMsg.textContent = 'CSV export failed'; csvBtn.disabled = false; return; }
      const blob = await r.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a'); a.href = url; a.download = `${meta.target}_scan.csv`; document.body.appendChild(a); a.click(); a.remove();
      URL.revokeObjectURL(url);
      saveMsg.textContent = 'CSV downloaded';
    } catch (err) {
      saveMsg.textContent = 'CSV error';
    } finally { csvBtn.disabled = false; }
  });

  pdfBtn.addEventListener('click', async () => {
    if (!meta) return;
    pdfBtn.disabled = true; saveMsg.textContent = 'Preparing PDF...';
    const payload = { target: meta.target, resolved_ip: meta.resolved_ip, geo: meta.geo, results: collected };
    try {
      const r = await fetch('/export/pdf', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload) });
      if (!r.ok) { const j = await r.json(); saveMsg.textContent = 'PDF error: ' + (j.error||r.statusText); pdfBtn.disabled=false; return; }
      const blob = await r.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a'); a.href = url; a.download = `${meta.target}_scan.pdf`; document.body.appendChild(a); a.click(); a.remove();
      URL.revokeObjectURL(url);
      saveMsg.textContent = 'PDF downloaded';
    } catch (err) {
      saveMsg.textContent = 'PDF error';
    } finally { pdfBtn.disabled = false; }
  });

  function startStream(payload) {
    controller = new AbortController(); const signal = controller.signal;
    status.textContent = 'Connecting...'; liveIndicator.classList.remove('off'); liveIndicator.classList.add('on'); stopBtn.disabled = false;
    fetch('/scan', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload), signal })
      .then(resp => {
        if (!resp.ok) {
          resp.text().then(t => { status.textContent = 'Error: ' + t; liveIndicator.classList.remove('on'); stopBtn.disabled = true; });
          return;
        }
        const reader = resp.body.getReader(); const decoder = new TextDecoder(); let buffer = '';
        const read = () => reader.read().then(({done,value}) => {
          if (done) { status.textContent = 'Finished'; liveIndicator.classList.remove('on'); stopBtn.disabled = true; if (collected.length) { saveBtn.disabled=false; csvBtn.disabled=false; pdfBtn.disabled=false } return; }
          buffer += decoder.decode(value, {stream:true});
          let idx;
          while ((idx = buffer.indexOf("\n\n")) !== -1) {
            const chunk = buffer.slice(0, idx).trim(); buffer = buffer.slice(idx+2);
            const lines = chunk.split(/\r?\n/);
            for (const line of lines) {
              if (line.startsWith('data:')) {
                const payloadText = line.slice(5).trim();
                try {
                  const obj = JSON.parse(payloadText);
                  handleEvent(obj);
                } catch (e) { console.warn('Non-json SSE', payloadText); }
              }
            }
          }
          return read();
        }).catch(err => {
          if (err.name === 'AbortError') status.textContent = 'Canceled'; else status.textContent = 'Stream error';
          liveIndicator.classList.remove('on'); stopBtn.disabled = true;
        });
        read();
      }).catch(err => { status.textContent = 'Fetch error'; liveIndicator.classList.remove('on'); stopBtn.disabled = true; });
  }

  function handleEvent(obj) {
    if (!obj.event) return;
    if (obj.event === 'meta') {
      meta = { target: obj.target, resolved_ip: obj.resolved_ip, geo: obj.geo, whois: obj.whois, ssl: obj.ssl };
      status.textContent = `Scanning ${obj.target} → ${obj.resolved_ip} (${obj.requested_ports} ports)`;
      geoDiv.textContent = meta.geo && meta.geo.country ? `${meta.geo.country} • ${meta.geo.city} • ${meta.geo.isp}` : `IP: ${meta.resolved_ip}`;
      whoisDiv.textContent = meta.whois && meta.whois.domain ? `WHOIS: ${meta.whois.domain} • ${meta.whois.registrar}` : '';
      sslDiv.textContent = meta.ssl && meta.ssl.subject_common_name ? `SSL CN: ${meta.ssl.subject_common_name} • Valid: ${meta.ssl.notBefore} → ${meta.ssl.notAfter}` : '';
      table.style.display = '';
    } else if (obj.event === 'port') {
      const r = obj.result;
      collected.push(r);
      addRow(r);
      status.textContent = `Scanning ${meta ? meta.target : ''} — ${obj.scanned}/${obj.total}`;
    } else if (obj.event === 'done') {
      status.textContent = `Done — scanned ${obj.scanned} ports`;
      liveIndicator.classList.remove('on'); stopBtn.disabled = true;
      if (collected.length) { saveBtn.disabled = false; csvBtn.disabled = false; pdfBtn.disabled = false; }
    } else if (obj.event === 'error') {
      status.textContent = 'Error: ' + (obj.message||'');
      liveIndicator.classList.remove('on'); stopBtn.disabled = true;
    }
  }

  function addRow(r) {
    const tr = document.createElement('tr');
    const td1 = document.createElement('td'); td1.textContent = r.port;
    const td2 = document.createElement('td'); td2.textContent = r.status; td2.className = (r.status==='Open') ? 'open' : 'closed';
    const td3 = document.createElement('td'); td3.textContent = r.service || r.service_name || '';
    const td4 = document.createElement('td'); td4.textContent = r.banner || '';
    tr.appendChild(td1); tr.appendChild(td2); tr.appendChild(td3); tr.appendChild(td4);
    tbody.appendChild(tr);
  }

});
