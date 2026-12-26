const fs = require('fs');
const dir = 'android/app/src/main/java/com/moussadg/digitext';
if (!fs.existsSync('android')) throw new Error('Lancez d’abord : npx cap add android');
fs.mkdirSync(dir, { recursive: true });
for (const f of fs.readdirSync('native')) fs.copyFileSync(`native/${f}`, `${dir}/${f}`);
console.log('Accès aux fichiers Android installé.');

const manifest = 'android/app/src/main/AndroidManifest.xml';
let xml = fs.readFileSync(manifest, 'utf8');
if (!xml.includes('android.intent.action.VIEW')) {
  const types = ['application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'application/vnd.oasis.opendocument.text', 'text/plain', 'text/html'];
  const filter = `    <intent-filter>
                <action android:name="android.intent.action.VIEW" />
                <action android:name="android.intent.action.EDIT" />
                <category android:name="android.intent.category.DEFAULT" />
${types.map(t => `                <data android:scheme="content" android:mimeType="${t}" />`).join('\n')}
            </intent-filter>
        </activity>`;
  if (!xml.includes('</activity>')) throw new Error('Manifeste inattendu');
  fs.writeFileSync(manifest, xml.replace('</activity>', filter));
}

// icône et écran de démarrage
const res = 'android/app/src/main/res';
for (const d of fs.readdirSync('android-res')) if (d !== 'splash.png') fs.cpSync(`android-res/${d}`, `${res}/${d}`, { recursive: true });
for (const d of fs.readdirSync(res)) if (fs.existsSync(`${res}/${d}/splash.png`)) fs.copyFileSync('android-res/splash.png', `${res}/${d}/splash.png`);
