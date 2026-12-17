(function () {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  // Tema
  const tb = $('#tema');
  if (tb) tb.onclick = () => {
    const d = document.documentElement, now = d.dataset.theme || (matchMedia('(prefers-color-scheme:dark)').matches ? 'dark' : 'light');
    d.dataset.theme = now === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('tema', d.dataset.theme); } catch (e) {}
  };
  // Toast otomatis hilang
  $$('.toast').forEach(t => setTimeout(() => t.remove(), 4500));
  // Konfirmasi aksi berbahaya
  $$('form[data-confirm]').forEach(f => f.addEventListener('submit', e => { if (!confirm(f.dataset.confirm)) e.preventDefault(); }));
  // Daftar ruang: cari + filter kapasitas
  const q = $('#cari');
  if (q) {
    let min = 0;
    const apply = () => {
      let n = 0;
      $$('[data-ruang]').forEach(c => {
        const ok = c.dataset.nama.toLowerCase().includes(q.value.toLowerCase()) && +c.dataset.kap >= min;
        c.hidden = !ok; n += ok;
      });
      $('#kosong').hidden = n > 0;
    };
    q.oninput = apply;
    $$('[data-min]').forEach(b => b.onclick = () => { min = +b.dataset.min; $$('[data-min]').forEach(x => x.classList.toggle('on', x === b)); apply(); });
  }
  // Reservasi saya: filter status
  $$('[data-status-filter]').forEach(b => b.onclick = () => {
    $$('[data-status-filter]').forEach(x => x.classList.toggle('on', x === b));
    $$('[data-status]').forEach(i => i.hidden = b.dataset.statusFilter !== 'semua' && i.dataset.status !== b.dataset.statusFilter);
  });
  // Form reservasi: pemeriksaan langsung
  const form = $('#form-reservasi');
  if (!form) return;
  const f = n => $('#id_' + n), kap = JSON.parse($('#kapasitas').textContent), url = form.dataset.cek;
  const HM = s => { const [h, m] = s.split(':').map(Number); return h * 60 + m; };
  const A = 7 * 60, Z = 21 * 60, pct = m => Math.max(0, Math.min(100, (m - A) / (Z - A) * 100));
  const rib = $('#ribbon'), st = $('#status'), sug = $('#saran-live'), cm = $('#meter');
  let t, seq = 0;
  function draw(sibuk, cls) {
    rib.innerHTML = '';
    (sibuk || []).forEach(b => { const e = document.createElement('div'); e.className = 'blk'; e.title = b.mulai + '–' + b.selesai;
      e.style.left = pct(HM(b.mulai)) + '%'; e.style.width = (pct(HM(b.selesai)) - pct(HM(b.mulai))) + '%'; rib.append(e); });
    if (f('jam_mulai').value && f('jam_selesai').value && HM(f('jam_selesai').value) > HM(f('jam_mulai').value)) {
      const e = document.createElement('div'); e.className = 'req ' + (cls || '');
      e.style.left = pct(HM(f('jam_mulai').value)) + '%'; e.style.width = (pct(HM(f('jam_selesai').value)) - pct(HM(f('jam_mulai').value))) + '%'; rib.append(e);
    }
  }
  function meter() {
    const k = kap[f('ruang').value], p = +f('jumlah_peserta').value;
    if (!k) { cm.textContent = ''; return; }
    cm.textContent = p ? `${p} dari ${k} kursi` + (p > k ? ' — melebihi kapasitas, kurangi peserta atau pilih ruang lebih besar.' : '') : `Kapasitas ${k} orang`;
    cm.style.color = p > k ? 'var(--bad)' : '';
  }
  async function cek() {
    meter();
    const my = ++seq, p = new URLSearchParams({ ruang: f('ruang').value, tanggal: f('tanggal').value, mulai: f('jam_mulai').value, selesai: f('jam_selesai').value, peserta: f('jumlah_peserta').value });
    if (!f('ruang').value || !f('tanggal').value) { st.className = 'status'; st.textContent = 'Pilih ruang dan tanggal untuk melihat jadwal hari itu.'; draw([]); sug.innerHTML = ''; return; }
    try {
      const d = await (await fetch(url + '?' + p)).json(); if (my !== seq) return;
      draw(d.sibuk, d.status);
      st.className = 'status ' + (d.status || ''); st.textContent = d.pesan || 'Isi jam mulai dan selesai untuk memeriksa bentrok.';
      sug.innerHTML = '';
      if (d.status === 'bentrok') {
        const mk = (label, items, fn) => { if (!items.length) return; const w = document.createElement('div'); w.innerHTML = `<p class="muted" style="margin:.6rem 0 .3rem">${label}</p>`; const c = document.createElement('div'); c.className = 'chips'; items.forEach(i => c.append(fn(i))); w.append(c); sug.append(w); };
        mk('Slot kosong terdekat di ruang ini:', d.slot, s => { const b = document.createElement('button'); b.type = 'button'; b.className = 'chip'; b.textContent = s.mulai + '–' + s.selesai; b.dataset.mulai = s.mulai; b.dataset.selesai = s.selesai; return b; });
        mk('Ruang lain yang kosong di jam ini:', d.ruang, r => { const b = document.createElement('button'); b.type = 'button'; b.className = 'chip'; b.textContent = `${r.nama} (${r.kapasitas})`; b.dataset.ruang = r.id; return b; });
      }
    } catch (e) { st.textContent = 'Pemeriksaan langsung tidak tersedia. Kirim form untuk memeriksa di server.'; }
  }
  const later = () => { clearTimeout(t); t = setTimeout(cek, 250); };
  ['ruang', 'tanggal', 'jam_mulai', 'jam_selesai', 'jumlah_peserta'].forEach(n => { f(n).addEventListener('input', later); f(n).addEventListener('change', later); });
  form.parentElement.addEventListener('click', e => {
    const b = e.target.closest('.chip'); if (!b) return;
    if (b.dataset.mulai) { f('jam_mulai').value = b.dataset.mulai; f('jam_selesai').value = b.dataset.selesai; }
    if (b.dataset.ruang) f('ruang').value = b.dataset.ruang;
    if (b.dataset.dur && f('jam_mulai').value) { const m = HM(f('jam_mulai').value) + +b.dataset.dur; f('jam_selesai').value = String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0'); }
    cek();
  });
  cek();
})();

(function () {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  document.addEventListener("pointerdown", (event) => {
    const target = event.target.closest("nav a, .btn");
    if (!target || target.disabled || target.classList.contains("disabled")) return;

    const rect = target.getBoundingClientRect();
    const size = Math.max(rect.width, rect.height) * 1.4;
    const ripple = document.createElement("span");

    ripple.style.position = "absolute";
    ripple.style.width = `${size}px`;
    ripple.style.height = `${size}px`;
    ripple.style.left = `${event.clientX - rect.left - size / 2}px`;
    ripple.style.top = `${event.clientY - rect.top - size / 2}px`;
    ripple.style.borderRadius = "50%";
    ripple.style.background = "currentColor";
    ripple.style.opacity = "0.18";
    ripple.style.transform = "scale(0)";
    ripple.style.pointerEvents = "none";
    ripple.style.transition = "transform 450ms cubic-bezier(0.22, 1, 0.36, 1), opacity 450ms ease";

    target.appendChild(ripple);

    requestAnimationFrame(() => {
      ripple.style.transform = "scale(1)";
      ripple.style.opacity = "0";
    });

    setTimeout(() => {
      ripple.remove();
    }, 480);
  });
})();