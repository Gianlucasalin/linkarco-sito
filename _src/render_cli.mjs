import fs from 'fs';
import { home, archive } from './render.mjs';
const [, , i18nPath, newsPath] = process.argv;
const L = JSON.parse(fs.readFileSync(i18nPath, 'utf8'));
const data = JSON.parse(fs.readFileSync(newsPath, 'utf8'));
const out = {};
for (const lang of ['it', 'en', 'fr', 'de']) out[lang] = { home: home(L, data, lang), archive: archive(L, data, lang) };
process.stdout.write(JSON.stringify(out));
