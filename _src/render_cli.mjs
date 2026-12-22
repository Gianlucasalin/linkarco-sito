import fs from 'fs';
import { news, italia, archive, article, itemId } from './render.mjs';
const [, , i18nPath, newsPath] = process.argv;
const L = JSON.parse(fs.readFileSync(i18nPath, 'utf8'));
const data = JSON.parse(fs.readFileSync(newsPath, 'utf8'));
const all = [...(data.items || []), ...(data.italia || [])];
const out = {};
for (const lang of ['it', 'en', 'fr', 'de']) {
  out[lang] = {
    news: news(L, data, lang), italia: italia(L, data.italia, lang), archive: archive(L, { items: all }, lang),
    articles: all.map((it) => ({ id: itemId(it), title: (it[lang] || it.en).title, desc: (it[lang] || it.en).text, html: article(L, it, lang, data.items) })),
  };
}
process.stdout.write(JSON.stringify(out));
