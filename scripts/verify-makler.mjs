// Prüft die Render-Funktion des Makler-Bereichs in public/index.html.
// Aufruf: node scripts/verify-makler.mjs
// Kein Test-Framework im Repo: die echten Funktionen werden aus der Datei
// geschnitten und gegen feste Fälle laufen gelassen.
import { readFileSync } from 'node:fs';

const datei = new URL('../public/index.html', import.meta.url);
const text = readFileSync(datei, 'utf8');

const konstante = name => {
  const zeile = text.split('\n').find(z => z.trimStart().startsWith(`const ${name} `));
  if (!zeile) throw new Error(`const ${name} nicht gefunden`);
  return zeile;
};

const funktion = name => {
  const start = text.indexOf(`function ${name}(`);
  if (start < 0) throw new Error(`function ${name} nicht gefunden`);
  let tiefe = 0;
  for (let i = text.indexOf('{', start); i < text.length; i++) {
    if (text[i] === '{') tiefe++;
    else if (text[i] === '}' && --tiefe === 0) return text.slice(start, i + 1);
  }
  throw new Error(`function ${name} unvollständig`);
};

const quellcode = [konstante('mkEsc'), konstante('mkRelLabel'), funktion('mkZeile')].join('\n');
const mkZeile = new Function(`${quellcode}\nreturn mkZeile;`)();

const faelle = [
  { name: 'doppelt unterdrückt', eintrag: { name: 'CS Immobilien', ort: 'Rhein-Sieg-Kreis', gebiet: 'Rhein-Sieg-Kreis', objektarten: 'MFH', relevanz: 'hoch' }, ort: 'Rhein-Sieg-Kreis' },
  { name: 'verschieden beide', eintrag: { name: 'Sieger & Sieger', ort: 'Troisdorf', gebiet: 'Troisdorf, Rhein-Sieg-Kreis', objektarten: 'MFH', relevanz: 'hoch' }, ort: 'Troisdorf · Troisdorf, Rhein-Sieg-Kreis' },
  { name: 'ohne Ort', eintrag: { name: 'Ohne Ort', ort: '', gebiet: 'Bonn', objektarten: 'ETW', relevanz: 'mittel' }, ort: 'Bonn' },
];

let fehler = 0;
for (const f of faelle) {
  const html = mkZeile(f.eintrag);
  const gefunden = html.match(/<div class="mkOrt">([^<]*)<\/div>/)?.[1] ?? null;
  const ok = gefunden === f.ort && html.includes('target="_blank"') && html.includes('mkChip');
  if (!ok) fehler++;
  console.log(`${ok ? '  OK  ' : '  FAIL'}  ${f.name.padEnd(20)} -> ${JSON.stringify(gefunden)}`);
  if (!ok) console.log(`         erwartet ${JSON.stringify(f.ort)}, Link ${html.includes('target="_blank"')}, Chip ${html.includes('mkChip')}`);
}

// Der ausgelieferte Stand muss den Fix ebenfalls enthalten
console.log(`\nErgebnis: ${fehler === 0 ? 'alle Fälle bestanden' : `${fehler} Fehler`}`);
process.exit(fehler === 0 ? 0 : 1);
