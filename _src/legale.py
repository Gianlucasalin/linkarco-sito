#!/usr/bin/env python3
"""Chi siamo, note legali e indicazioni sui filmati, in IT, EN, FR, DE.
Uso: python3 _src/legale.py   (riscrive solo le parti interessate nelle pagine già pronte)"""
import html, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V_OLD, V = "5.5", "5.6"
LANGS = ["it", "en", "fr", "de"]
ABOUT = {"it": "chi-siamo", "en": "en/about", "fr": "fr/a-propos", "de": "de/ueber-uns"}
PRIV = {"it": "privacy", "en": "en/privacy", "fr": "fr/privacy", "de": "de/privacy"}
N0 = {"it": "rivista/n0", "en": "en/magazine/n0", "fr": "fr/magazine/n0", "de": "de/magazin/n0"}
PARTNER = {"it": "partner", "en": "en/partners", "fr": "fr/partenaires", "de": "de/partner"}
NLIT = {"it": "Per ora solo per i lettori in Italia.", "en": "For now, readers in Italy only.", "fr": "Pour l&#x27;instant, uniquement pour les lecteurs en Italie.", "de": "Derzeit nur für Leser in Italien."}
HOME = {"it": "", "en": "en", "fr": "fr", "de": "de"}
LEGAL = {"it": "Note legali e privacy", "en": "Legal notice and privacy", "fr": "Mentions légales et confidentialité", "de": "Impressum und Datenschutz"}
# Scritta in inglese, uguale in tutte le lingue: resta nei primi quattro secondi del film.
FILM = "AI content"
# Il cartello che tutti conoscono, davanti al futuro. L'ultima frase del film e il titolo della prima pagina coincidono.
HERO = {"it": ("Domani", "si costruisce qui."), "en": ("Tomorrow", "under construction."), "fr": ("Avenir,", "travaux en cours."), "de": ("Baustelle", "Zukunft.")}
ECHO = {"it": "E domani, in altre mani.", "en": "And tomorrow, other hands.", "fr": "Et demain, entre d'autres mains.", "de": "Und morgen in anderen Händen."}
# Scene del film, dal 1932 al 2040: la prima e' nella pagina, le altre le carica site.js una alla volta, senza fine.
SCENES = ("disegno", "ponte", "strada", "galleria", "pioggia", "ufficio", "alba", "arcata")
def hero_bg():
    n = SCENES[0]
    return f'<img class="bg b-{n} on" data-film="{" ".join(SCENES)}" src="/assets/film/{n}-1600.jpg" srcset="/assets/film/{n}-1000.jpg 1000w, /assets/film/{n}-1600.jpg 1600w" sizes="100vw" alt="" width="1600" height="900" fetchpriority="high" decoding="async">'
# Sul film non ci sono piu' frasi: si leggono solo sotto, anche in inglese.
CUES_EN = [[1, 4.4, "The man who drew this bridge"], [4.4, 9, "never saw it finished."], [9.8, 11.8, "So he passed it on."], [27.4, 29.6, "No one let it fall."], [30.9, 34.9, "Every great work is carried by many hands."], [36.9, 40.6, "Today, it's in ours."], [43.6, 46.6, "And tomorrow, other hands."]]
def cues(lang, c):
    if lang == "en": c = CUES_EN
    return [x for x in c if x[0] < 54] + [[54.4, 61, " ".join(HERO[lang])]]
STILLS = {
 "it": "Immagini del film, realizzato con intelligenza artificiale.",
 "en": "Stills from the film, made with artificial intelligence.",
 "fr": "Images du film, réalisé avec l'intelligence artificielle.",
 "de": "Bilder aus dem Film, erstellt mit künstlicher Intelligenz."}
ISSUE = {
 "it": "Illustrazioni e filmati di questo numero sono realizzati con intelligenza artificiale e non ritraggono luoghi reali.",
 "en": "Illustrations and clips in this issue are made with artificial intelligence and do not show real places.",
 "fr": "Les illustrations et les vidéos de ce numéro sont réalisées avec l'intelligence artificielle et ne montrent pas de lieux réels.",
 "de": "Illustrationen und Filme dieser Ausgabe wurden mit künstlicher Intelligenz erstellt und zeigen keine realen Orte."}
NOTE = {
 "it": "Fotografie delle notizie: Unsplash, immagini d'archivio scelte per il tema, non sempre del luogo esatto. Ogni notizia porta il link alla sua fonte.",
 "en": "News photographs: Unsplash, archive images chosen for the subject, not always of the exact place. Every story links to its source.",
 "fr": "Photographies des articles : Unsplash, images d'archives choisies pour le sujet, pas toujours du lieu exact. Chaque article renvoie à sa source.",
 "de": "Fotos zu den Meldungen: Unsplash, Archivbilder passend zum Thema, nicht immer vom genauen Ort. Jede Meldung verlinkt ihre Quelle."}

A = {
"it": {
 "h": "Chi siamo", "claim": "Le grandi opere, dalla parte di chi le decide e le costruisce.",
 "lead": "LINKARCO è il mensile digitale su grandi opere, project management, investimenti, gestione immobiliare e tecnologia in cantiere. Ogni mattina, gli investimenti e le idee che cambiano le nostre città.",
 "facts": [("Ogni mattina", "le notizie"), ("Ogni mese", "la rivista"), ("4 lingue", "italiano, inglese, francese, tedesco")],
 "mh": "La missione", "mp": "Mettere in fila i fatti che contano. Chiari anche per chi non è del mestiere, brevi per rispetto di chi legge.",
 "who": ["Committenti", "Investitori", "Imprese", "Professionisti", "Pubblica amministrazione"],
 "dh": "Il direttore", "role": "Gianluca Salin · Ideatore e direttore",
 "bio": ["Ingegnere civile, da sempre dalla parte del committente: sviluppo immobiliare, program e construction management, gare e contratti, gestione degli asset.",
         "Con LINKARCO racconta le grandi opere come le vede chi le decide e chi le paga: numeri veri, persone, soluzioni che funzionano."],
 "ch": "Il codice editoriale",
 "code": [("Fonti in chiaro", "Ogni notizia porta alla sua origine. Basta un clic."), ("Il nostro sguardo", "Scegliamo, colleghiamo, spieghiamo perché conta."), ("Numeri veri", "Un dato senza fonte non esce."), ("Indipendenza", "Le notizie non si comprano. I partner sono sempre dichiarati. La politica resta fuori."), ("Errori", "Ce li segnali, li correggiamo. In fretta."), ("Immagini", "Foto d'archivio per raccontare il tema, non sempre il luogo esatto. Il film di apertura è realizzato con intelligenza artificiale.")],
 "kh": "Scrivici", "kp": "Segnalazioni, correzioni, proposte.",
 "desc": "LINKARCO è il mensile digitale su grandi opere, project management, investimenti e gestione immobiliare, in quattro lingue. La missione, il direttore e il codice editoriale."},
"en": {
 "h": "About us", "claim": "Major projects, from the side of those who decide and build.",
 "lead": "LINKARCO is the digital monthly on major projects, project management, investment, real estate management and construction technology. Every morning, the investments and ideas changing our cities.",
 "facts": [("Every morning", "the news"), ("Every month", "the magazine"), ("4 languages", "Italian, English, French, German")],
 "mh": "Our mission", "mp": "To set out the facts that matter. Clear even outside the trade, brief out of respect for the reader.",
 "who": ["Clients", "Investors", "Contractors", "Professionals", "Public authorities"],
 "dh": "The editor", "role": "Gianluca Salin · Founder and editor",
 "bio": ["A civil engineer, always on the client side: real estate development, programme and construction management, tenders and contracts, asset management.",
         "LINKARCO shows major projects as seen by those who decide on them and pay for them: real numbers, people, solutions that work."],
 "ch": "Our editorial code",
 "code": [("Open sources", "Every story leads to its origin. One click away."), ("Our own view", "We select, connect and explain why it matters."), ("Real numbers", "No source, no figure."), ("Independence", "News is not for sale. Partners are always declared. Politics stays out."), ("Mistakes", "Tell us and we correct them. Fast."), ("Images", "Archive photos that tell the subject, not always the exact place. The opening film is made with artificial intelligence.")],
 "kh": "Write to us", "kp": "Tips, corrections, proposals.",
 "desc": "LINKARCO is the digital monthly on major projects, project management, investment and real estate management, in four languages. Mission, editor and editorial code."},
"fr": {
 "h": "À propos", "claim": "Les grands projets, du côté de ceux qui décident et construisent.",
 "lead": "LINKARCO est le mensuel numérique des grands projets, du project management, des investissements, de la gestion immobilière et des technologies de chantier. Chaque matin, les investissements et les idées qui changent nos villes.",
 "facts": [("Chaque matin", "l'actualité"), ("Chaque mois", "le magazine"), ("4 langues", "italien, anglais, français, allemand")],
 "mh": "Notre mission", "mp": "Mettre en ordre les faits qui comptent. Clairs même hors du métier, brefs par respect pour le lecteur.",
 "who": ["Maîtres d'ouvrage", "Investisseurs", "Entreprises", "Professionnels", "Administrations"],
 "dh": "Le directeur", "role": "Gianluca Salin · Fondateur et directeur",
 "bio": ["Ingénieur civil, toujours du côté du maître d'ouvrage : développement immobilier, gestion de programmes et de travaux, appels d'offres et contrats, gestion d'actifs.",
         "Avec LINKARCO, il raconte les grands projets tels que les voient ceux qui les décident et les financent : de vrais chiffres, des personnes, des solutions qui fonctionnent."],
 "ch": "Notre code éditorial",
 "code": [("Sources ouvertes", "Chaque article mène à son origine. En un clic."), ("Notre regard", "Nous choisissons, relions et expliquons pourquoi cela compte."), ("De vrais chiffres", "Pas de source, pas de chiffre."), ("Indépendance", "L'actualité ne s'achète pas. Les partenaires sont toujours déclarés. La politique reste dehors."), ("Erreurs", "Signalez-les, nous les corrigeons. Vite."), ("Images", "Des photos d'archives pour raconter le sujet, pas toujours le lieu exact. Le film d'ouverture est réalisé avec l'intelligence artificielle.")],
 "kh": "Écrivez-nous", "kp": "Signalements, corrections, propositions.",
 "desc": "LINKARCO est le mensuel numérique des grands projets, du project management, des investissements et de la gestion immobilière, en quatre langues. Mission, directeur et code éditorial."},
"de": {
 "h": "Über uns", "claim": "Großprojekte aus der Sicht derer, die entscheiden und bauen.",
 "lead": "LINKARCO ist das digitale Monatsmagazin für Großprojekte, Projektmanagement, Investitionen, Immobilienmanagement und Bautechnologie. Jeden Morgen die Investitionen und Ideen, die unsere Städte verändern.",
 "facts": [("Jeden Morgen", "die Nachrichten"), ("Jeden Monat", "das Magazin"), ("4 Sprachen", "Italienisch, Englisch, Französisch, Deutsch")],
 "mh": "Unser Auftrag", "mp": "Die Fakten ordnen, die zählen. Klar auch für Fachfremde, kurz aus Respekt vor den Lesern.",
 "who": ["Bauherren", "Investoren", "Unternehmen", "Fachleute", "Verwaltungen"],
 "dh": "Der Herausgeber", "role": "Gianluca Salin · Gründer und Herausgeber",
 "bio": ["Bauingenieur, stets auf der Seite des Bauherrn: Projektentwicklung, Programm- und Baumanagement, Ausschreibungen und Verträge, Asset-Management.",
         "LINKARCO zeigt Großprojekte so, wie sie diejenigen sehen, die über sie entscheiden und sie bezahlen: echte Zahlen, Menschen, Lösungen, die funktionieren."],
 "ch": "Unser redaktioneller Kodex",
 "code": [("Offene Quellen", "Jede Meldung führt zu ihrem Ursprung. Ein Klick genügt."), ("Unser Blick", "Wir wählen aus, verknüpfen und erklären, warum es zählt."), ("Echte Zahlen", "Ohne Quelle keine Zahl."), ("Unabhängigkeit", "Nachrichten sind nicht käuflich. Partner werden stets genannt. Politik bleibt draußen."), ("Fehler", "Schreiben Sie uns, wir korrigieren. Schnell."), ("Bilder", "Archivfotos, die das Thema zeigen, nicht immer den genauen Ort. Der Eröffnungsfilm wurde mit künstlicher Intelligenz erstellt.")],
 "kh": "Schreiben Sie uns", "kp": "Hinweise, Korrekturen, Vorschläge.",
 "desc": "LINKARCO ist das digitale Monatsmagazin für Großprojekte, Projektmanagement, Investitionen und Immobilienmanagement, in vier Sprachen. Auftrag, Herausgeber und Kodex."},
}

P = {
"it": [
 ("Chi pubblica", "LINKARCO (www.linkarco.com) è pubblicato da Gianluca Salin, Roma, Italia, che è anche il titolare del trattamento dei dati. Contatto unico per ogni richiesta: editor@linkarco.com. Il sito è ospitato da Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, Stati Uniti."),
 ("Responsabilità editoriale", "Gianluca Salin, direttore di LINKARCO, ha la responsabilità editoriale di ciò che pubblichiamo. Dal 29 dicembre 2026 ogni notizia esce solo dopo la sua lettura e la sua approvazione."),
 ("Cookie e statistiche", "Nessun cookie di profilazione e nessuna pubblicità. Il browser ricorda soltanto, fino alla chiusura della scheda, che hai già visto il film di apertura. Contiamo le visite in forma aggregata: pagina, lingua, Paese, sito di provenienza e tipo di visitatore (persona o robot), senza salvare l'indirizzo IP e senza riconoscere chi legge. Per i lettori fuori da Spazio economico europeo, Regno Unito e Svizzera, Cloudflare può misurare anche la velocità delle pagine, senza cookie."),
 ("Quali dati usiamo, e perché", "Newsletter: indirizzo email, lingua, Paese e data di iscrizione, per inviarti LINKARCO. Per ora è riservata a chi si iscrive dall'Italia. La base è il tuo consenso, che puoi ritirare quando vuoi. Messaggi: se ci scrivi, usiamo il tuo indirizzo per risponderti, nel nostro legittimo interesse a gestire la corrispondenza. Dati tecnici, come l'indirizzo IP: servono a Cloudflare per consegnare le pagine e difendere il sito, nel nostro legittimo interesse alla sicurezza. Dare i dati è facoltativo: senza email, semplicemente, non riceverai la newsletter. Nessuna decisione automatica, nessuna profilazione."),
 ("Con chi e dove", "I dati non si vendono e non si cedono. Li trattano per nostro conto solo i fornitori che fanno funzionare il sito e la posta. Alcuni, come Cloudflare, possono trattarli anche fuori dall'Unione europea, con le garanzie previste dal regolamento europeo (GDPR), come le clausole contrattuali tipo. Puoi chiederci una copia di queste garanzie."),
 ("Per quanto tempo", "Iscrizione: finché non ti cancelli. Messaggi: il tempo necessario a gestire la richiesta. Dati tecnici: pochi giorni. Conteggio delle visite: circa tre mesi."),
 ("I tuoi diritti", "Puoi chiedere di vedere, correggere, cancellare, limitare o trasferire i tuoi dati, opporti al loro uso e ritirare il consenso. Scrivi a editor@linkarco.com: rispondiamo entro un mese. Puoi anche rivolgerti al Garante per la protezione dei dati personali (www.garanteprivacy.it) o all'autorità del tuo Paese."),
 ("Lettori da tutto il mondo", "Gli stessi diritti valgono per tutti, ovunque tu legga, compresi Regno Unito, Svizzera, Stati Uniti e Brasile. Non vendiamo né condividiamo dati personali per pubblicità. Non seguiamo i lettori tra un sito e l'altro, quindi il sito si comporta allo stesso modo con o senza i segnali Do Not Track e Global Privacy Control. LINKARCO non si rivolge ai minori di 16 anni."),
 ("Film e illustrazioni", "Il film di apertura, le immagini tratte dal film, i filmati e le illustrazioni del Numero 0 sono realizzati con intelligenza artificiale. Persone e luoghi sono immaginari: ogni somiglianza con persone reali è casuale. L'indicazione risponde all'articolo 50 del regolamento (UE) 2024/1689."),
 ("Fonti e diritti d'autore", "Testi, grafici, immagini e impaginazione di LINKARCO sono protetti. Marchi e nomi citati appartengono ai rispettivi titolari. Se ritieni che un contenuto violi un tuo diritto, scrivi a editor@linkarco.com indicando la pagina e il motivo: lo esaminiamo subito e, se serve, lo rimuoviamo."),
 ("Informazione, non consulenza", "Le notizie hanno solo scopo informativo. Non sono consulenza finanziaria, legale o tecnica, né un invito a investire."),
 ("Aggiornamento", "28 dicembre 2026.")],
"en": [
 ("Publisher", "LINKARCO (www.linkarco.com) is published by Gianluca Salin, Rome, Italy, who is also the data controller. Single contact for any request: editor@linkarco.com. The site is hosted by Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, United States."),
 ("Editorial responsibility", "Gianluca Salin, editor of LINKARCO, holds editorial responsibility for what we publish. From 29 December 2026 every story is published only after he has read and approved it."),
 ("Cookies and statistics", "No profiling cookies and no advertising. Your browser only remembers, until you close the tab, that you have already seen the opening film. We count visits in aggregate form: page, language, country, referring site and type of visitor (person or robot), without storing the IP address or recognising the reader. For readers outside the European Economic Area, the United Kingdom and Switzerland, Cloudflare may also measure page speed, without cookies."),
 ("What data we use, and why", "Newsletter: email address, language, country and date of subscription, to send you LINKARCO. For now it is only open to people subscribing from Italy. The legal basis is your consent, which you can withdraw at any time. Messages: if you write to us, we use your address to reply, in our legitimate interest in handling correspondence. Technical data, such as the IP address: Cloudflare needs it to deliver pages and protect the site, in our legitimate interest in security. Giving your data is optional: without an email address you will simply not receive the newsletter. No automated decisions, no profiling."),
 ("Who and where", "Data is never sold or passed on. Only the providers that run the site and the mail process it on our behalf. Some, such as Cloudflare, may also process it outside the European Union, with the safeguards required by the European regulation (GDPR), such as standard contractual clauses. You can ask us for a copy of these safeguards."),
 ("How long", "Subscription: until you unsubscribe. Messages: as long as needed to handle the request. Technical data: a few days. Visit counts: about three months."),
 ("Your rights", "You can ask to see, correct, delete, restrict or transfer your data, object to its use and withdraw consent. Write to editor@linkarco.com: we reply within one month. You can also contact the Italian data protection authority (www.garanteprivacy.it) or the authority in your country."),
 ("Readers around the world", "The same rights apply to everyone, wherever you read, including the United Kingdom, Switzerland, the United States and Brazil. We do not sell or share personal data for advertising. We do not follow readers from one site to another, so the site behaves the same way with or without Do Not Track and Global Privacy Control signals. LINKARCO is not aimed at children under 16."),
 ("Film and illustrations", "The opening film, the stills taken from it, and the clips and illustrations in Issue 0 are made with artificial intelligence. People and places are fictional: any resemblance to real people is coincidental. This notice responds to Article 50 of Regulation (EU) 2024/1689."),
 ("Sources and copyright", "LINKARCO's texts, charts, images and layout are protected. Trademarks and names mentioned belong to their owners. If you believe any content infringes your rights, write to editor@linkarco.com stating the page and the reason: we will look at it promptly and remove it if necessary."),
 ("Information, not advice", "News is for information only. It is not financial, legal or technical advice, nor an invitation to invest."),
 ("Last updated", "28 December 2026.")],
"fr": [
 ("Éditeur", "LINKARCO (www.linkarco.com) est publié par Gianluca Salin, Rome, Italie, directeur de la publication et responsable du traitement des données. Contact unique pour toute demande : editor@linkarco.com. Le site est hébergé par Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, États-Unis."),
 ("Responsabilité éditoriale", "Gianluca Salin, directeur de LINKARCO, assume la responsabilité éditoriale de ce que nous publions. Depuis le 29 décembre 2026, chaque article ne paraît qu'après sa lecture et son approbation."),
 ("Cookies et statistiques", "Aucun cookie de profilage et aucune publicité. Votre navigateur retient seulement, jusqu'à la fermeture de l'onglet, que vous avez déjà vu le film d'ouverture. Nous comptons les visites sous forme agrégée : page, langue, pays, site de provenance et type de visiteur (personne ou robot), sans enregistrer l'adresse IP ni reconnaître le lecteur. Pour les lecteurs hors de l'Espace économique européen, du Royaume-Uni et de la Suisse, Cloudflare peut aussi mesurer la vitesse des pages, sans cookies."),
 ("Quelles données, et pourquoi", "Newsletter : adresse e-mail, langue, pays et date d'inscription, pour vous envoyer LINKARCO. Pour l'instant, elle est réservée aux inscriptions depuis l'Italie. La base est votre consentement, que vous pouvez retirer à tout moment. Messages : si vous nous écrivez, nous utilisons votre adresse pour vous répondre, dans notre intérêt légitime à gérer la correspondance. Données techniques, comme l'adresse IP : elles servent à Cloudflare pour afficher les pages et protéger le site, dans notre intérêt légitime à la sécurité. Fournir vos données est facultatif : sans e-mail, vous ne recevrez simplement pas la newsletter. Aucune décision automatisée, aucun profilage."),
 ("Avec qui et où", "Les données ne sont ni vendues ni cédées. Seuls les prestataires qui font fonctionner le site et la messagerie les traitent pour notre compte. Certains, comme Cloudflare, peuvent aussi les traiter hors de l'Union européenne, avec les garanties prévues par le règlement européen (RGPD), comme les clauses contractuelles types. Vous pouvez nous demander une copie de ces garanties."),
 ("Pendant combien de temps", "Inscription : jusqu'à votre désinscription. Messages : le temps nécessaire pour traiter la demande. Données techniques : quelques jours. Comptage des visites : environ trois mois."),
 ("Vos droits", "Vous pouvez demander à consulter, corriger, effacer, limiter ou transférer vos données, vous opposer à leur utilisation et retirer votre consentement. Écrivez à editor@linkarco.com : nous répondons sous un mois. Vous pouvez aussi saisir l'autorité italienne (www.garanteprivacy.it) ou celle de votre pays, en France la CNIL."),
 ("Lecteurs du monde entier", "Les mêmes droits valent pour tous, où que vous lisiez, y compris au Royaume-Uni, en Suisse, aux États-Unis et au Brésil. Nous ne vendons ni ne partageons de données personnelles à des fins publicitaires. Nous ne suivons pas les lecteurs d'un site à l'autre : le site se comporte donc de la même façon avec ou sans les signaux Do Not Track et Global Privacy Control. LINKARCO ne s'adresse pas aux moins de 16 ans."),
 ("Film et illustrations", "Le film d'ouverture, les images qui en sont tirées, ainsi que les vidéos et les illustrations du Numéro 0 sont réalisés avec l'intelligence artificielle. Personnages et lieux sont fictifs : toute ressemblance avec des personnes réelles est fortuite. Cette mention répond à l'article 50 du règlement (UE) 2024/1689."),
 ("Sources et droits d'auteur", "Les textes, graphiques, images et la mise en page de LINKARCO sont protégés. Les marques et noms cités appartiennent à leurs titulaires. Si vous estimez qu'un contenu porte atteinte à vos droits, écrivez à editor@linkarco.com en indiquant la page et le motif : nous l'examinons rapidement et le retirons si nécessaire."),
 ("Information, pas conseil", "Les articles ont un but purement informatif. Ils ne constituent ni un conseil financier, juridique ou technique, ni une invitation à investir."),
 ("Mise à jour", "28 décembre 2026.")],
"de": [
 ("Herausgeber", "LINKARCO (www.linkarco.com) wird von Gianluca Salin, Rom, Italien, herausgegeben, der auch für den Inhalt und die Datenverarbeitung verantwortlich ist. Kontakt für alle Anfragen: editor@linkarco.com. Die Website wird gehostet von Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, USA."),
 ("Redaktionelle Verantwortung", "Gianluca Salin, Herausgeber von LINKARCO, trägt die redaktionelle Verantwortung für alles, was wir veröffentlichen. Seit dem 29. Dezember 2026 erscheint jede Meldung erst, nachdem er sie gelesen und freigegeben hat."),
 ("Cookies und Statistik", "Keine Profiling-Cookies und keine Werbung. Ihr Browser merkt sich nur bis zum Schließen des Tabs, dass Sie den Eröffnungsfilm bereits gesehen haben. Wir zählen Besuche in zusammengefasster Form: Seite, Sprache, Land, verweisende Website und Art des Besuchers (Mensch oder Roboter), ohne die IP-Adresse zu speichern oder Leser zu erkennen. Bei Lesern außerhalb des Europäischen Wirtschaftsraums, des Vereinigten Königreichs und der Schweiz kann Cloudflare auch die Ladegeschwindigkeit messen, ohne Cookies."),
 ("Welche Daten, und wozu", "Newsletter: E-Mail-Adresse, Sprache, Land und Datum der Anmeldung, um Ihnen LINKARCO zu senden. Derzeit ist er nur für Anmeldungen aus Italien verfügbar. Grundlage ist Ihre Einwilligung, die Sie jederzeit widerrufen können. Nachrichten: Wenn Sie uns schreiben, nutzen wir Ihre Adresse für die Antwort, in unserem berechtigten Interesse an der Bearbeitung der Korrespondenz. Technische Daten wie die IP-Adresse: Cloudflare benötigt sie, um Seiten auszuliefern und die Website zu schützen, in unserem berechtigten Interesse an der Sicherheit. Die Angabe ist freiwillig: Ohne E-Mail-Adresse erhalten Sie lediglich keinen Newsletter. Keine automatisierten Entscheidungen, kein Profiling."),
 ("Mit wem und wo", "Daten werden weder verkauft noch weitergegeben. Nur die Dienstleister, die Website und E-Mail betreiben, verarbeiten sie in unserem Auftrag. Einige, wie Cloudflare, können sie auch außerhalb der Europäischen Union verarbeiten, mit den Garantien der europäischen Verordnung (DSGVO), etwa Standardvertragsklauseln. Eine Kopie dieser Garantien können Sie bei uns anfordern."),
 ("Wie lange", "Anmeldung: bis Sie sich abmelden. Nachrichten: so lange, wie die Bearbeitung es erfordert. Technische Daten: wenige Tage. Besuchszählung: etwa drei Monate."),
 ("Ihre Rechte", "Sie können Auskunft, Berichtigung, Löschung, Einschränkung oder Übertragung Ihrer Daten verlangen, der Nutzung widersprechen und Ihre Einwilligung widerrufen. Schreiben Sie an editor@linkarco.com: Wir antworten innerhalb eines Monats. Sie können sich auch an die italienische Datenschutzbehörde (www.garanteprivacy.it) oder an die Behörde Ihres Landes wenden."),
 ("Leser aus aller Welt", "Dieselben Rechte gelten für alle, wo immer Sie lesen, auch im Vereinigten Königreich, in der Schweiz, in den USA und in Brasilien. Wir verkaufen oder teilen keine personenbezogenen Daten für Werbung. Wir verfolgen Leser nicht über mehrere Websites hinweg; die Website verhält sich daher mit und ohne die Signale Do Not Track und Global Privacy Control gleich. LINKARCO richtet sich nicht an Kinder unter 16 Jahren."),
 ("Film und Illustrationen", "Der Eröffnungsfilm, die daraus entnommenen Bilder sowie die Filme und Illustrationen der Ausgabe 0 wurden mit künstlicher Intelligenz erstellt. Personen und Orte sind fiktiv: Ähnlichkeiten mit realen Personen sind zufällig. Dieser Hinweis entspricht Artikel 50 der Verordnung (EU) 2024/1689."),
 ("Quellen und Urheberrecht", "Texte, Grafiken, Bilder und Layout von LINKARCO sind geschützt. Genannte Marken und Namen gehören ihren Inhabern. Wenn Sie meinen, dass ein Inhalt Ihre Rechte verletzt, schreiben Sie an editor@linkarco.com und nennen Sie Seite und Grund: Wir prüfen ihn umgehend und entfernen ihn, falls nötig."),
 ("Information, keine Beratung", "Die Meldungen dienen nur der Information. Sie sind keine Finanz-, Rechts- oder technische Beratung und keine Aufforderung zu Investitionen."),
 ("Stand", "28. Dezember 2026.")],
}

def E(s): return html.escape(re.sub(r" ([:;?!»])", "\u00a0\\1", s), quote=True)
ARROW = '<svg class="arr" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

def about_inner(l):
    a = A[l]
    facts = "".join(f"<li><b>{E(x)}</b><span>{E(y)}</span></li>" for x, y in a["facts"])
    who = "".join(f"<li>{E(x)}</li>" for x in a["who"])
    code = "".join(f"<li><h3>{E(x)}</h3><p>{E(y)}</p></li>" for x, y in a["code"])
    bio = "".join(f"<p>{E(x)}</p>" for x in a["bio"])
    return f'''<p class="kick">{E(a["h"])}</p><h1>{E(a["claim"])}</h1><p class="lead">{E(a["lead"])}</p>
<ul class="ab-facts">{facts}</ul>
<section class="ab-row"><h2>{E(a["mh"])}</h2><div><p class="ab-big">{E(a["mp"])}</p><ul class="ab-who">{who}</ul></div></section>
<section class="ab-row"><h2>{E(a["dh"])}</h2><div class="about-mini"><img src="/assets/img/gianluca-salin.jpg" alt="Gianluca Salin" width="180" height="180" loading="lazy"><div><p class="role">{E(a["role"])}</p>{bio}</div></div></section>
<section class="ab-code" id="codice"><h2>{E(a["ch"])}</h2><ol>{code}</ol></section>
<section class="ab-row"><h2>{E(a["kh"])}</h2><div><p>{E(a["kp"])}</p><p class="write"><a class="link" href="mailto:editor@linkarco.com">editor@linkarco.com{ARROW}</a> <a class="link" href="https://www.linkedin.com/company/linkarco" rel="noopener" target="_blank">LinkedIn{ARROW}</a></p></div></section>'''

def legal_inner(l):
    return f'<p class="kick">LINKARCO</p><h1>{E(LEGAL[l])}</h1>' + "".join(f"<h2>{E(h)}</h2><p>{E(p)}</p>" for h, p in P[l])

def rd(p): return open(os.path.join(ROOT, p), encoding="utf-8").read()
def wr(p, s): open(os.path.join(ROOT, p), "w", encoding="utf-8").write(s)
def one(s, a, b, p):
    assert s.count(a) == 1, (p, s.count(a), a[:70]); return s.replace(a, b)
def main_(s, cls, inner):
    i = s.index("<main"); j = s.index("</main>"); return s[:i] + f'<main id="main" class="{cls}">{inner}' + s[j:]
def film_label(): return f'<p class="iai" lang="en">{E(FILM)}</p>'

if __name__ == "__main__":
    for l in LANGS:
        p = os.path.join(ABOUT[l], "index.html"); s = main_(rd(p), "wrap textpage chis", about_inner(l))
        s = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m[1] + E(A[l]["desc"]), s); wr(p, s)
        p = os.path.join(PRIV[l], "index.html"); s = rd(p); s = main_(s, "wrap narrow textpage", legal_inner(l))
        t = f"{E(LEGAL[l])} · LINKARCO"
        s = re.sub(r"<title>[^<]*", "<title>" + t, s); s = re.sub(r'(property="og:title" content=")[^"]*', lambda m: m[1] + t, s)
        s = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m[1] + E(LEGAL[l]), s); wr(p, s)
        p = os.path.join(HOME[l], "index.html"); s = rd(p)
        if 'class="iai"' not in s:
            s = one(s, "</video></div>\n<div class=\"ifoot\">", "</video>" + film_label() + "</div>\n<div class=\"ifoot\">", p)
            i = s.index('<li class="hhead">'); j = s.index("</li>", i); s = s[:j] + f'<p class="ainote">{E(STILLS[l])}</p>' + s[j:]
            wr(p, s)
        p = os.path.join(HOME[l], "index.html"); s = rd(p); c = HERO[l]
        s = re.sub(r'(/assets/film/di-mano-in-mano(?:-telefono)?\.mp4)(?:\?f=\d+)?"', r'\1?f=2"', s)
        s = re.sub(r'<p class="iai"[^>]*>[^<]*</p>', lambda m: film_label(), s)
        s = re.sub(r'(<div class="hero-pin">\n)(?:<img class="bg[^>]*>)+', lambda m: m[1] + hero_bg(), s)
        s = re.sub(r'(<div class="wrap">\n<p class="kick">[^<]*</p>\n)(?:<p class="echo">[^<]*</p>\n)?<h1>.*?</h1>', lambda m: m[1] + f'<p class="echo">{E(ECHO[l])}</p>\n<h1><span class="l1"><span>{E(c[0])}</span></span> <span class="l2"><span>{E(c[1])}</span></span></h1>', s, count=1)
        # Gianluca, 28/12/2026: nessuna scritta fissa sotto "Guarda il film"; resta "AI content" nel film e la nota nella pagina legale
        s = re.sub(r'<p class="ainote hnote">[^<]*</p>\n?', '', s); s = s.replace(f'<p class="ainote">{E(STILLS[l])}</p>', '')
        s = re.sub(r'(id="lk-film">)(.*?)(</script>)', lambda m: m[1] + json.dumps(cues(l, json.loads(m[2])), ensure_ascii=False) + m[3], s)
        i = s.index('id="chi"'); j = s.index("</h2>", i) + 5; k = s.index('<p class="write">', j)
        s = s[:j] + "".join(f"<p>{E(x)}</p>" for x in A[l]["bio"]) + "\n" + s[k:]; wr(p, s)
        p = os.path.join(PARTNER[l], "index.html"); s = rd(p); x = NLIT[l]
        if x not in s: s = re.sub(r'(<ul class="code"><li><b>[^<]*newsletter[^<]*</b>[^<]*)(</li>)', lambda m: m[1] + " " + x + m[2], s, count=1, flags=re.I)
        assert x in s, p
        wr(p, s)
        p = os.path.join(N0[l], "index.html"); s = rd(p)
        if 'class="ainote"' not in s:
            n = f'<p class="ainote">{E(ISSUE[l])}</p>'
            i = s.index('<div class="btns">', s.index('class="mh-txt"')); j = s.index("</div>", i) + 6; s = s[:j] + n + s[j:]
            i = s.index("</div></section>", s.index('<div class="films">')); s = s[:i] + n + s[i:]; wr(p, s)
    n = 0
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in (".git", ".claude", "_src", "_worker", "assets")]
        for f in files:
            if not f.endswith(".html"): continue
            p = os.path.relpath(os.path.join(base, f), ROOT); s = o = rd(p); l = (re.search(r'<html lang="(..)"', s) or [0, "it"])[1]
            s = s.replace("?v=" + V_OLD, "?v=" + V)
            i = s.find('<footer class="foot">')
            if i >= 0:
                foot = s[i:]; href = "/" + PRIV[l] + "/"
                foot = re.sub(r'(<a href="' + href + r'">)[^<]*', lambda m: m[1] + E(LEGAL[l]), foot)
                foot = re.sub(r'(<p class="note">© 2026 LINKARCO · Gianluca Salin · [^·<]* · )[^<]*', lambda m: m[1] + E(NOTE[l]), foot); s = s[:i] + foot
            if s != o: wr(p, s); n += 1
    print("pagine aggiornate:", n)
