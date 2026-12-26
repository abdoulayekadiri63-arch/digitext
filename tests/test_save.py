"""Teste Enregistrer / Ouvrir / Enregistrer sous avec un Android simulé (le Java n'est pas exécuté)."""
import pathlib
from playwright.sync_api import sync_playwright

MOCK = """
window.confirm = () => true;
const disk = () => JSON.parse(localStorage.disk || '{}'), keep = d => localStorage.disk = JSON.stringify(d);
window.picks = []; window.cancel = false;
window.Capacitor = { isNativePlatform: () => true, nativePromise: async (p, m, o) => {
  const d = disk();
  if (m === 'create' || m === 'open') {
    picks.push(m);
    if (cancel) throw { code: 'CANCELLED' };
    const uri = m === 'open' ? Object.keys(d)[0] : 'content://' + Object.keys(d).length;
    if (m === 'create') { d[uri] = { name: o.name, data: '', modified: 1 }; keep(d); }
    return { uri, name: d[uri].name, modified: d[uri].modified };
  }
  if (m === 'pending' || m === 'bars') return {};
  if (!d[o.uri]) throw { code: 'NOT_FOUND' };
  if (m === 'write') { d[o.uri].data = o.data; d[o.uri].modified++; keep(d); }
  return d[o.uri];
}};
"""
url = (pathlib.Path(__file__).parent.parent / 'www/index.html').resolve().as_uri()
results = []

def check(label, ok):
    results.append(ok)
    print('OK   ' if ok else 'ÉCHEC', label)

with sync_playwright() as p:
    g = p.chromium.launch().new_page()
    errors = []
    g.on('pageerror', lambda e: errors.append(str(e)))
    g.add_init_script(MOCK)
    g.goto(url); g.wait_for_timeout(2000)
    click = lambda i: (g.evaluate(f"document.getElementById('{i}').click()"), g.wait_for_timeout(1200))
    fmt = lambda: (g.evaluate("document.querySelector('dialog.ask[open] button[value=txt]')?.click()"), g.wait_for_timeout(1200))
    files = lambda: g.evaluate("Object.values(JSON.parse(localStorage.disk||'{}')).map(f=>[f.name,decodeURIComponent(escape(atob(f.data)))])")
    picks = lambda: g.evaluate("picks.length")
    def write(t):
        g.click('#pages .page'); g.keyboard.press('Control+End'); g.keyboard.type(t); g.wait_for_timeout(600)

    g.evaluate("document.querySelector('[data-h=new]').click()"); g.wait_for_timeout(1500)
    write('Bonjour'); click('saveB'); fmt()
    f = files()
    check('premier enregistrement : sélecteur, fichier écrit', picks() == 1 and len(f) == 1 and 'Bonjour' in f[0][1])
    write(' suite'); click('saveB')
    check('Enregistrer : même fichier, sans sélecteur', picks() == 1 and len(files()) == 1 and 'suite' in files()[0][1])
    original = files()[0]
    write(' copie'); click('saveAsB'); fmt()
    check('Enregistrer sous : copie créée, original intact', len(files()) == 2 and files()[0] == original and 'copie' in files()[1][1])
    write(' encore'); click('saveB')
    check('ensuite, Enregistrer vise la copie', 'encore' in files()[1][1] and files()[0] == original)
    g.evaluate("cancel = true"); click('saveAsB'); fmt()
    check('annulation : aucun fichier ajouté', len(files()) == 2)
    g.reload(); g.wait_for_timeout(2500)
    g.evaluate("document.querySelector('[data-h=new]')"); click('openB')
    g.wait_for_timeout(1500)
    g.evaluate("document.querySelectorAll('dialog[open]').forEach(d=>d.close())")
    g.evaluate("document.body.dataset.view='edit'")
    write(' rouvert'); before = picks(); click('saveB')
    f = files()
    check('réouverture puis Enregistrer : original mis à jour', picks() == before and len(f) == 2 and 'rouvert' in f[0][1])
    g.evaluate("const d=JSON.parse(localStorage.disk),k=Object.keys(d)[0];d[k].data=btoa('externe');localStorage.disk=JSON.stringify(d);window.confirm=()=>false")
    write('y'); click('saveB')
    check('conflit refusé : version externe conservée', files()[0][1] == 'externe')
    g.evaluate("window.confirm=()=>true")
    g.evaluate("localStorage.disk='{}'"); write('x'); click('saveB')
    check('fichier supprimé : pas de plantage', files() == [])
    g.evaluate("cancel = false")
    for ext in ('docx', 'odt', 'html'):
        g.evaluate("localStorage.disk='{}'; document.querySelector('[data-h=new]').click()"); g.wait_for_timeout(1500)
        write('Format ' + ext); click('saveAsB')
        g.evaluate(f"document.querySelector('dialog.ask[open] button[value={ext}]').click()"); g.wait_for_timeout(1500)
        raw = lambda: g.evaluate("Object.values(JSON.parse(localStorage.disk))[0].data")
        first = raw(); click('openB'); g.wait_for_timeout(1500)
        g.evaluate("document.querySelectorAll('dialog[open]').forEach(d=>d.close())")
        shown = g.inner_text('#pages'); write(' plus'); click('saveB')
        check(ext + ' : enregistrement, réouverture, mise à jour', 'Format ' + ext in shown and len(files_count := g.evaluate("Object.keys(JSON.parse(localStorage.disk))")) == 1 and raw() != first)
    for ext in ('docx', 'odt', 'html'):
        back = g.evaluate('''async k => { const d = JSON.parse('[{"id":7,"k":"texte","t":"Libre é","r":30}]');
          let base = '<p>x</p>';
          if (k !== 'html') { base = Uint8Array.from([80,75,5,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]); }
          const out = await dtPack(k, base, d);
          const u = typeof out === 'string' ? new TextEncoder().encode(out) : out;
          return dtUnpack('a.' + k, u); }''', ext)
        check(ext + ' : éléments libres conservés', bool(back) and back[0]['t'] == 'Libre é' and back[0]['r'] == 30)
    g.evaluate("localStorage.disk='{}'; document.querySelector('[data-h=new]').click()"); g.wait_for_timeout(1500)
    g.evaluate("[...document.querySelectorAll('#p-ins button')].find(b=>b.textContent==='Bloc de texte libre').click()")
    g.fill('dialog.fx textarea', 'Bloc gardé'); g.click('dialog.fx [data-ok]'); write('t')
    click('saveAsB'); g.evaluate("document.querySelector('dialog.ask[open] button[value=docx]').click()"); g.wait_for_timeout(1500)
    g.evaluate("document.querySelector('[data-h=new]').click()"); g.wait_for_timeout(800)
    click('openB'); g.wait_for_timeout(2000)
    g.evaluate("document.querySelectorAll('dialog[open]').forEach(d=>d.close())")
    check('docx : bloc libre retrouvé à la réouverture', 'Bloc gardé' in g.evaluate("[...document.querySelectorAll('.dts')].map(e=>e.textContent).join()"))
    check('aucune erreur JavaScript', not errors)
    if errors:
        print(errors[:3])
raise SystemExit(0 if all(results) else 1)
