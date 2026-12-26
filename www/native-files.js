/* Android : reproduit l’API « File System Access » avec le Storage Access Framework. */
(function () {
  const C = window.Capacitor;
  if (!C || !C.isNativePlatform || !C.isNativePlatform()) return; // navigateur : API du navigateur
  const MIME = { docx: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', odt: 'application/vnd.oasis.opendocument.text', html: 'text/html', txt: 'text/plain', json: 'application/json' };
  const call = (m, o) => C.nativePromise('DtFiles', m, o || {}).catch(e => {
    const name = { CANCELLED: 'AbortError', NOT_FOUND: 'NotFoundError' }[e.code] || 'Error';
    throw new DOMException(e.message || 'Erreur fichier', name);
  });
  const b64 = blob => new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(r.result.split(',')[1] || ''); r.onerror = no; r.readAsDataURL(blob); });
  const sum = async d => Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(d)))).join('.');
  const ext = n => (n.split('.').pop() || '').toLowerCase();

  function handle(f) {
    const h = {
      uri: f.uri, name: f.name, hash: f.hash,
      async getFile() {
        const r = await call('read', { uri: h.uri });
        h.hash = await sum(r.data);
        return new File([Uint8Array.from(atob(r.data), c => c.charCodeAt(0))], h.name);
      },
      async createWritable() {
        const now = await call('read', { uri: h.uri });
        if (h.hash && await sum(now.data) !== h.hash && !confirm('Ce fichier a été modifié par une autre application. Le remplacer ?'))
          throw new DOMException('Annulé', 'AbortError');
        let data = new Blob([]);
        return {
          async write(b) { data = b; },
          async close() { const d = await b64(data); await call('write', { uri: h.uri, data: d }); h.hash = await sum(d); },
          async abort() {}
        };
      }
    };
    return h;
  }

  function chooseFormat(keys) {
    return new Promise(ok => {
      const d = document.createElement('dialog');
      d.className = 'ask';
      d.innerHTML = '<form method="dialog"><p>Format du fichier</p>' + keys.map(k => `<button value="${k}">.${k}</button> `).join('') + '<button value="">Annuler</button></form>';
      d.onclose = () => { d.remove(); ok(d.returnValue); };
      document.body.append(d);
      d.showModal();
    });
  }

  window.showSaveFilePicker = async ({ suggestedName = 'document.docx' } = {}) => {
    let name = suggestedName;
    if (/\.docx$/i.test(name)) {
      const k = await chooseFormat(['docx', 'odt', 'html', 'txt']);
      if (!k) throw new DOMException('Annulé', 'AbortError');
      name = name.replace(/docx$/i, k);
    }
    return handle(await call('create', { name, mime: MIME[ext(name)] || 'application/octet-stream' }));
  };
  window.showOpenFilePicker = async () => [handle(await call('open'))];

  // « Ouvrir avec DIGITEXT » depuis le gestionnaire de fichiers
  const pending = async () => { const f = await call('pending'); if (f.uri && window.dtOpen) await window.dtOpen(handle(f)); };
  const check = () => pending().catch(e => console.warn(e));
  addEventListener('load', () => setTimeout(check, 2500));
  document.addEventListener('visibilitychange', () => { if (!document.hidden) setTimeout(check, 500); });

  window.DTFiles = {
    pack: r => r && r.h ? { name: r.name, warn: r.warn, h: { uri: r.h.uri, name: r.h.name, hash: r.h.hash } } : r,
    unpack: r => r && r.h && r.h.uri ? { ...r, h: handle(r.h) } : r
  };

  // Exports et sauvegardes (liens « download ») : même sélecteur natif.
  const click = HTMLAnchorElement.prototype.click;
  HTMLAnchorElement.prototype.click = function () {
    if (!this.download || !this.href.startsWith('blob:')) return click.call(this);
    const name = this.download;
    fetch(this.href).then(r => r.blob()).then(async blob => {
      const h = await call('create', { name, mime: MIME[ext(name)] || blob.type || 'application/octet-stream' });
      await call('write', { uri: h.uri, data: await b64(blob) });
    }).catch(e => { if (e.name !== 'AbortError') alert('Export impossible : ' + e.message); });
  };
  window.print = () => { call('print').catch(e => alert(e.message)); };
})();
