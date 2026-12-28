# Dossier LINKARCO: temi, testi, numeri e tappe in IT, EN, FR, DE.
# Numeri e tappe sono scelti a mano dagli articoli pubblicati (il codice è quello dell'articolo).
# L'elenco delle notizie, invece, si aggiorna da solo secondo la regola "rule".
def L(it, en, fr, de): return {"it": it, "en": en, "fr": fr, "de": de}

DOS_PATH = L("/dossier/", "/en/dossiers/", "/fr/dossiers/", "/de/dossiers/")
DOS_NAV = L("Dossier", "Dossiers", "Dossiers", "Dossiers")

TX = {
 "title": L("Dossier · LINKARCO", "Dossiers · LINKARCO", "Dossiers · LINKARCO", "Dossiers · LINKARCO"),
 "desc": L("I temi che LINKARCO segue nel tempo: numeri chiave, tappe e tutte le notizie, raccolti in un solo luogo.",
           "The subjects LINKARCO follows over time: key figures, milestones and every story, gathered in one place.",
           "Les sujets que LINKARCO suit dans la durée : chiffres clés, étapes et tous les articles, réunis en un seul lieu.",
           "Die Themen, die LINKARCO langfristig begleitet: Kennzahlen, Meilensteine und alle Nachrichten an einem Ort."),
 "h": L("I grandi temi, seguiti nel tempo.", "The great subjects, followed over time.", "Les grands sujets, suivis dans la durée.", "Die großen Themen, langfristig begleitet."),
 "p": L("Una notizia dura un giorno, un'opera dura anni. Ogni dossier riunisce i numeri, le tappe e tutti gli articoli di un tema.",
        "A story lasts a day, a project lasts for years. Each dossier brings together the figures, the milestones and every article on a subject.",
        "Une nouvelle dure un jour, un ouvrage dure des années. Chaque dossier réunit les chiffres, les étapes et tous les articles d'un sujet.",
        "Eine Nachricht lebt einen Tag, ein Bauwerk viele Jahre. Jedes Dossier vereint Zahlen, Meilensteine und alle Artikel zu einem Thema."),
 "open": L("Apri il dossier", "Open the dossier", "Ouvrir le dossier", "Dossier öffnen"),
 "num_k": L("In cifre", "In figures", "En chiffres", "In Zahlen"),
 "num_h": L("I numeri chiave", "The key figures", "Les chiffres clés", "Die Kennzahlen"),
 "time_k": L("Il calendario", "The calendar", "Le calendrier", "Der Zeitplan"),
 "time_h": L("Le tappe", "The milestones", "Les étapes", "Die Meilensteine"),
 "time_p": L("Date annunciate dalle fonti. Possono cambiare, come in ogni cantiere.", "Dates announced by the sources. They may change, as on any site.",
             "Dates annoncées par les sources. Elles peuvent évoluer, comme sur tout chantier.", "Von den Quellen genannte Termine. Sie können sich ändern, wie auf jeder Baustelle."),
 "news_k": L("Gli articoli", "The articles", "Les articles", "Die Artikel"),
 "news_h": L("Tutte le notizie del dossier", "Every story in this dossier", "Tous les articles du dossier", "Alle Nachrichten des Dossiers"),
 "count1": L("notizia", "story", "article", "Nachricht"), "countN": L("notizie", "stories", "articles", "Nachrichten"),
 "more": L("Mostra altre notizie", "Show more stories", "Afficher plus d'articles", "Weitere Nachrichten zeigen"),
 "arch": L("Cerca nell'archivio", "Search the archive", "Rechercher dans les archives", "Im Archiv suchen"),
 "other": L("Gli altri dossier", "The other dossiers", "Les autres dossiers", "Die anderen Dossiers"),
}

MLD_E = L("mld €", "bn €", "Md €", "Mrd. €"); MLD_D = L("mld $", "bn $", "Md $", "Mrd. $"); MLN_E = L("mln €", "m €", "M €", "Mio. €")

DOSSIERS = [
 {"key": "rail", "img": "alta-velocita", "slug": L("ferrovie", "railways", "ferroviaire", "bahn"),
  "rule": {"cats": ["rail"], "it": False}, "arch": "?t=infra",
  "h": L("Il mondo su rotaia", "The world on rails", "Le monde sur rails", "Die Welt auf Schienen"),
  "lead": L("Alta velocità, metropolitane e stazioni: chi costruisce, quanto si investe, quando si parte.",
            "High-speed lines, metros and stations: who is building, how much is invested, when services begin.",
            "Grande vitesse, métros et gares : qui construit, combien l'on investit, quand l'on part.",
            "Hochgeschwindigkeit, Metros und Bahnhöfe: wer baut, wie viel investiert wird, wann es losgeht."),
  "intro": L(["La ferrovia è al centro di grandi programmi di investimento. Dall'Italia al Golfo, dalla Germania al Messico, si impegnano cifre che si misurano in decenni, non in esercizi di bilancio.",
              "In questo dossier seguiamo le opere lungo il loro percorso: la gara, l'affidamento, il cantiere, le prove, l'apertura. E anche i rinvii, perché in una grande opera il calendario racconta quanto il progetto."],
             ["Rail is at the heart of major investment programmes. From Italy to the Gulf, from Germany to Mexico, the sums committed are measured in decades, not in financial years.",
              "In this dossier we follow each project along its path: tender, award, construction, testing, opening. And the delays too, because in a great work the calendar says as much as the design."],
             ["Le rail est au cœur de grands programmes d'investissement. De l'Italie au Golfe, de l'Allemagne au Mexique, les sommes engagées se mesurent en décennies, non en exercices budgétaires.",
              "Dans ce dossier, nous suivons les ouvrages tout au long de leur parcours : appel d'offres, attribution, chantier, essais, ouverture. Et les reports aussi, car dans un grand ouvrage le calendrier en dit autant que le projet."],
             ["Die Bahn steht im Zentrum großer Investitionsprogramme. Von Italien bis zum Golf, von Deutschland bis Mexiko geht es um Summen, die in Jahrzehnten gemessen werden, nicht in Haushaltsjahren.",
              "In diesem Dossier begleiten wir die Projekte auf ihrem Weg: Ausschreibung, Vergabe, Bau, Probebetrieb, Eröffnung. Und auch die Verzögerungen, denn bei einem Großprojekt sagt der Zeitplan so viel wie der Entwurf."]),
  "facts": [
   (200, 0, MLD_E, L("Il piano di Ferrovie dello Stato in dieci anni", "The ten-year plan of Italy's Ferrovie dello Stato", "Le plan sur dix ans des Ferrovie dello Stato", "Der Zehnjahresplan der Ferrovie dello Stato"), "1qq6710"),
   (9.2, 1, MLD_D, L("La Gold Line della metro di Dubai, oltre 42 km sotterranei", "Dubai Metro's Gold Line, more than 42 km underground", "La Gold Line du métro de Dubaï, plus de 42 km en souterrain", "Die Gold Line der Metro Dubai, über 42 km unterirdisch"), "0rhwlhf"),
   (350, 0, L("km/h", "km/h", "km/h", "km/h"), L("La velocità di progetto della linea Chongqing-Wanzhou", "The design speed of the Chongqing-Wanzhou line", "La vitesse de conception de la ligne Chongqing-Wanzhou", "Die Entwurfsgeschwindigkeit der Strecke Chongqing-Wanzhou"), "05ophv4"),
   (37, 0, L("km", "km", "km", "km"), L("Il tratto in galleria della Genova-Tortona, su circa 53 km", "The tunnelled section of Genoa-Tortona, out of about 53 km", "La partie en tunnel de Gênes-Tortone, sur environ 53 km", "Der Tunnelanteil der Strecke Genua-Tortona, von rund 53 km"), "1crssb1")],
  "time": [
   (L("Inizio 2027", "Early 2027", "Début 2027", "Anfang 2027"), L("Buenos Aires, avvio atteso dei lavori della linea F: 9,8 km e 12 stazioni", "Buenos Aires, expected start of works on Line F: 9.8 km and 12 stations", "Buenos Aires, démarrage attendu des travaux de la ligne F : 9,8 km et 12 stations", "Buenos Aires, erwarteter Baubeginn der Linie F: 9,8 km und 12 Stationen"), "0l276kv"),
   (L("Febbraio 2029", "February 2029", "Février 2029", "Februar 2029"), L("Arabia Saudita, consegna della stazione di Zulfi", "Saudi Arabia, handover of Zulfi station", "Arabie saoudite, livraison de la gare de Zulfi", "Saudi-Arabien, Übergabe des Bahnhofs Zulfi"), "0kiibvq"),
   (L("2030", "2030", "2030", "2030"), L("Terzo Valico dei Giovi, prima messa in servizio", "Terzo Valico dei Giovi, first entry into service", "Terzo Valico dei Giovi, première mise en service", "Terzo Valico dei Giovi, erste Inbetriebnahme"), "1crssb1"),
   (L("2031", "2031", "2031", "2031"), L("Hong Kong, la linea senza conducente di Kai Tak", "Hong Kong, the driverless Kai Tak line", "Hong Kong, la ligne sans conducteur de Kai Tak", "Hongkong, die fahrerlose Linie Kai Tak"), "0ie5aza"),
   (L("Settembre 2032", "September 2032", "Septembre 2032", "September 2032"), L("Dubai, completamento della Gold Line", "Dubai, completion of the Gold Line", "Dubaï, achèvement de la Gold Line", "Dubai, Fertigstellung der Gold Line"), "0rhwlhf")]},

 {"key": "energy", "img": "rete-elettrica", "slug": L("energia", "energy", "energie", "energie"),
  "rule": {"cats": ["energy", "renewables"], "it": False}, "arch": "?t=energy",
  "h": L("L'energia in cantiere", "Energy under construction", "L'énergie en chantier", "Energie im Bau"),
  "lead": L("Centrali, reti e accumuli: le opere che decidono come ci alimenteremo domani.",
            "Power plants, grids and storage: the works that will decide how we are powered tomorrow.",
            "Centrales, réseaux et stockage : les ouvrages qui décideront de notre alimentation de demain.",
            "Kraftwerke, Netze und Speicher: die Bauwerke, die über unsere Versorgung von morgen entscheiden."),
  "intro": L(["La transizione energetica è prima di tutto un cantiere. Servono dighe, cavi, sottostazioni, reattori e impianti di accumulo, con tempi lunghi e capitali pazienti.",
              "Qui raccogliamo i progetti che contano, grandi e piccoli: dalle reti nazionali al fotovoltaico sulle tribune di uno stadio. Di ognuno guardiamo la potenza, l'investimento e la data di consegna."],
             ["The energy transition is first of all a construction site. It takes dams, cables, substations, reactors and storage plants, with long timescales and patient capital.",
              "Here we gather the projects that matter, large and small: from national grids to solar panels on the stands of a stadium. For each we look at capacity, investment and delivery date."],
             ["La transition énergétique est d'abord un chantier. Il faut des barrages, des câbles, des postes électriques, des réacteurs et des installations de stockage, avec des délais longs et des capitaux patients.",
              "Nous réunissons ici les projets qui comptent, grands et petits : des réseaux nationaux au photovoltaïque sur les tribunes d'un stade. Pour chacun, nous regardons la puissance, l'investissement et la date de livraison."],
             ["Die Energiewende ist zuallererst eine Baustelle. Sie braucht Staudämme, Kabel, Umspannwerke, Reaktoren und Speicher, mit langen Fristen und geduldigem Kapital.",
              "Hier sammeln wir die Projekte, die zählen, große wie kleine: von nationalen Netzen bis zur Photovoltaik auf den Tribünen eines Stadions. Bei jedem betrachten wir Leistung, Investition und Liefertermin."]),
  "facts": [
   (126.6, 1, MLD_D, L("Gli investimenti previsti entro il 2030 per la rete elettrica saudita", "Planned investment in the Saudi power grid by 2030", "Les investissements prévus d'ici 2030 dans le réseau électrique saoudien", "Geplante Investitionen in das saudische Stromnetz bis 2030"), "09tsi6m"),
   (60, 0, L("GW", "GW", "GW", "GW"), L("Le cinque centrali in cascata sullo Yarlung Tsangpo, in Tibet", "The five cascade plants on the Yarlung Tsangpo, in Tibet", "Les cinq centrales en cascade sur le Yarlung Tsangpo, au Tibet", "Die fünf Kaskadenkraftwerke am Yarlung Tsangpo in Tibet"), "17hb75x"),
   (12, 0, MLD_E, L("Le opere civili dei primi sei reattori EPR2 francesi", "The civil works for France's first six EPR2 reactors", "Le génie civil des six premiers réacteurs EPR2 français", "Die Bauarbeiten für die ersten sechs EPR2-Reaktoren Frankreichs"), "05qp7k5"),
   (18000, 0, L("MWh", "MWh", "MWh", "MWh"), L("L'accumulo idroelettrico di Wadi Dayqah, in Oman", "Pumped hydro storage at Wadi Dayqah, in Oman", "Le stockage hydroélectrique de Wadi Dayqah, à Oman", "Der Pumpspeicher Wadi Dayqah im Oman"), "1sm21z0")],
  "time": [
   (L("11 marzo 2027", "11 March 2027", "11 mars 2027", "11. März 2027"), L("Sudafrica, chiudono le candidature per la centrale a gas di Richards Bay", "South Africa, applications close for the Richards Bay gas plant", "Afrique du Sud, clôture des candidatures pour la centrale à gaz de Richards Bay", "Südafrika, Bewerbungsschluss für das Gaskraftwerk Richards Bay"), "01o1qow"),
   (L("30 giugno 2027", "30 June 2027", "30 juin 2027", "30. Juni 2027"), L("Puglia, ultimo giorno per il bando delle comunità energetiche", "Apulia, last day of the call for energy communities", "Pouilles, dernier jour de l'appel pour les communautés énergétiques", "Apulien, letzter Tag der Ausschreibung für Energiegemeinschaften"), "120xzuj"),
   (L("Marzo 2029", "March 2029", "Mars 2029", "März 2029"), L("Francia, primo calcestruzzo dell'edificio reattore di Penly", "France, first concrete for the Penly reactor building", "France, premier béton du bâtiment réacteur de Penly", "Frankreich, erster Beton für das Reaktorgebäude in Penly"), "05qp7k5"),
   (L("Entro il 2030", "By 2030", "D'ici 2030", "Bis 2030"), L("Norvegia, le cinque nuove dighe di Mår", "Norway, the five new dams at Mår", "Norvège, les cinq nouveaux barrages de Mår", "Norwegen, die fünf neuen Staumauern in Mår"), "0f1gl91"),
   (L("Metà 2031", "Mid-2031", "Mi-2031", "Mitte 2031"), L("Scozia, fine del cantiere principale per il cavo delle Ebridi", "Scotland, main works end on the Hebrides cable", "Écosse, fin du chantier principal du câble des Hébrides", "Schottland, Ende der Hauptarbeiten am Hebriden-Kabel"), "02wye17"),
   (L("Inizio 2033", "Early 2033", "Début 2033", "Anfang 2033"), L("Oman, avvio commerciale di Wadi Dayqah", "Oman, commercial start of Wadi Dayqah", "Oman, mise en service commerciale de Wadi Dayqah", "Oman, kommerzieller Start von Wadi Dayqah"), "1sm21z0")]},

 {"key": "italia", "img": "ex-fabbrica", "slug": L("rigenerazione", "regeneration", "regeneration", "erneuerung"),
  "rule": {"cats": ["office", "industrial", "regeneration", "realestate", "hospitality", "heritage", "culture"], "it": True}, "arch": "?t=realestate&a=it",
  "h": L("L'Italia che si rigenera", "Italy, renewed", "L'Italie qui se régénère", "Italien erneuert sich"),
  "lead": L("Uffici, poli logistici, alloggi, palazzi storici: il patrimonio che torna a vivere.",
            "Offices, logistics hubs, housing, historic palaces: a heritage coming back to life.",
            "Bureaux, pôles logistiques, logements, palais historiques : un patrimoine qui reprend vie.",
            "Büros, Logistikzentren, Wohnungen, historische Palazzi: ein Bestand, der wieder auflebt."),
  "intro": L(["Il nostro Paese ha già costruito molto. La sfida di oggi è ridare valore a ciò che esiste: un'officina abbandonata, un edificio pubblico vuoto, un palazzo da restaurare.",
              "Questo dossier segue le operazioni immobiliari e i recuperi che lasciano un segno, con lo sguardo di chi investe, di chi costruisce e di chi poi gestirà l'edificio, giorno dopo giorno."],
             ["Italy has already built a great deal. Today's challenge is to restore value to what exists: an abandoned workshop, an empty public building, a palace in need of restoration.",
              "This dossier follows the property deals and restorations that leave a mark, through the eyes of those who invest, those who build and those who will then manage the building, day after day."],
             ["L'Italie a déjà beaucoup construit. Le défi d'aujourd'hui est de redonner de la valeur à l'existant : un atelier abandonné, un bâtiment public vide, un palais à restaurer.",
              "Ce dossier suit les opérations immobilières et les restaurations qui laissent une trace, avec le regard de ceux qui investissent, de ceux qui construisent et de ceux qui géreront ensuite le bâtiment, jour après jour."],
             ["Italien hat bereits viel gebaut. Die Aufgabe von heute ist es, dem Bestehenden neuen Wert zu geben: einer verlassenen Werkstatt, einem leeren öffentlichen Gebäude, einem Palazzo, der restauriert werden muss.",
              "Dieses Dossier begleitet Immobiliengeschäfte und Sanierungen, die Spuren hinterlassen, mit dem Blick derer, die investieren, die bauen und die das Gebäude danach Tag für Tag betreiben."]),
  "facts": [
   (700, 0, MLN_E, L("Il Piano Casa per recuperare gli alloggi popolari sfitti", "Italy's housing plan to recover vacant social homes", "Le plan logement pour rénover les logements sociaux vacants", "Der Wohnungsplan zur Sanierung leer stehender Sozialwohnungen"), "1evnx4m"),
   (26700, 0, L("m²", "m²", "m²", "m²"), L("Uffici e negozi del Vetra Building, a Milano", "Offices and shops in Milan's Vetra Building", "Bureaux et commerces du Vetra Building, à Milan", "Büros und Läden im Vetra Building in Mailand"), "1tkymyc"),
   (20, 0, MLN_E, L("Il polo logistico nelle ex Officine Romanazzi, a Roma", "The logistics hub in Rome's former Romanazzi works", "Le pôle logistique des anciens ateliers Romanazzi, à Rome", "Das Logistikzentrum in den ehemaligen Romanazzi-Werkstätten in Rom"), "0afh1t1"),
   (10, 0, L("edifici", "buildings", "bâtiments", "Gebäude"), L("Gli immobili pubblici che il Demanio vuole rigenerare", "The public properties the State Property Agency wants to regenerate", "Les biens publics que l'Agence du Domaine veut régénérer", "Die öffentlichen Immobilien, die die Staatsgüteragentur erneuern will"), "1uyb1bz")],
  "time": [
   (L("22 dicembre 2026", "22 December 2026", "22 décembre 2026", "22. Dezember 2026"), L("Bologna, riapre Palazzo Pepoli Campogrande", "Bologna, Palazzo Pepoli Campogrande reopens", "Bologne, réouverture du Palazzo Pepoli Campogrande", "Bologna, Wiedereröffnung des Palazzo Pepoli Campogrande"), "0djcznl"),
   (L("1° febbraio 2027", "1 February 2027", "1er février 2027", "1. Februar 2027"), L("Piano Casa, termine per le candidature di Comuni ed enti", "Housing plan, deadline for municipalities and housing bodies", "Plan logement, date limite pour les communes et les organismes", "Wohnungsplan, Bewerbungsfrist für Gemeinden und Träger"), "1evnx4m"),
   (L("15 aprile 2027", "15 April 2027", "15 avril 2027", "15. April 2027"), L("Demanio, ultimo giorno per proporre una nuova vita ai dieci immobili", "State Property Agency, last day to propose a new life for the ten buildings", "Agence du Domaine, dernier jour pour proposer une nouvelle vie aux dix bâtiments", "Staatsgüteragentur, letzter Tag für Vorschläge zu den zehn Gebäuden"), "1uyb1bz"),
   (L("Entro il 2030", "By 2030", "D'ici 2030", "Bis 2030"), L("Piano Casa, gli alloggi recuperati tornano alle famiglie", "Housing plan, the recovered homes are reassigned", "Plan logement, les logements rénovés sont réattribués", "Wohnungsplan, die sanierten Wohnungen werden neu vergeben"), "1evnx4m")]},
]
