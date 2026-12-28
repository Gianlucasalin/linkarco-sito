# Il film "Di mano in mano" e la prima pagina: testi in IT, EN, FR, DE.
def L(it, en, fr, de): return {"it": it, "en": en, "fr": fr, "de": de}
FILM = {
 "name": L("Di mano in mano", "From hand to hand", "De main en main", "Von Hand zu Hand"),
 "watch": L("Guarda il film", "Watch the film", "Voir le film", "Film ansehen"),
 "enter": L("Entra nel sito", "Enter the site", "Entrer sur le site", "Zur Website"),
 "on": L("Attiva l'audio", "Sound on", "Activer le son", "Ton an"),
 "off": L("Togli l'audio", "Sound off", "Couper le son", "Ton aus"),
}
# Le frasi sono già scritte in inglese nelle immagini: qui la traduzione, con i tempi in secondi.
CUES = {
 "it": [[1, 4.4, "L'uomo che disegnò questo ponte"], [4.4, 9, "non lo vide mai finito."], [9.8, 11.8, "Così lo affidò a un altro."], [27.4, 29.6, "Nessuno lo lasciò cadere."], [30.9, 34.9, "Ogni grande opera passa per molte mani."], [36.9, 40.6, "Oggi è nelle nostre."], [43.6, 46.6, "E domani, in altre mani."]],
 "en": [],
 "fr": [[1, 4.4, "L'homme qui dessina ce pont"], [4.4, 9, "ne le vit jamais achevé."], [9.8, 11.8, "Alors il le confia à un autre."], [27.4, 29.6, "Personne ne le laissa tomber."], [30.9, 34.9, "Tout grand ouvrage passe par de nombreuses mains."], [36.9, 40.6, "Aujourd'hui, il est entre les nôtres."], [43.6, 46.6, "Et demain, entre d'autres mains."]],
 "de": [[1, 4.4, "Der Mann, der diese Brücke zeichnete,"], [4.4, 9, "sah sie nie vollendet."], [9.8, 11.8, "Also gab er sie weiter."], [27.4, 29.6, "Niemand ließ sie fallen."], [30.9, 34.9, "Jedes große Werk geht durch viele Hände."], [36.9, 40.6, "Heute liegt es in unseren."], [43.6, 46.6, "Und morgen in anderen."]],
}
YEARS = [
 ("1932", 3.4, L("L'idea", "The idea", "L'idée", "Die Idee"), L("Un uomo disegna un ponte che non vedrà finito.", "A man draws a bridge he will not see finished.", "Un homme dessine un pont qu'il ne verra pas achevé.", "Ein Mann zeichnet eine Brücke, die er nicht vollendet sehen wird.")),
 ("1962", 12, L("Il metodo", "The method", "La méthode", "Die Methode"), L("Un ingegnere porta il disegno in cantiere.", "An engineer takes the drawing to site.", "Un ingénieur porte le dessin sur le chantier.", "Ein Ingenieur bringt die Zeichnung auf die Baustelle.")),
 ("1984", 19.4, L("La fatica", "The effort", "L'effort", "Die Mühe"), L("Sottoterra, il foglio passa tra mani sporche di lavoro.", "Underground, the sheet passes between working hands.", "Sous terre, la feuille passe entre des mains de travailleurs.", "Unter Tage geht das Blatt durch arbeitende Hände.")),
 ("1996", 27.4, L("La tenuta", "The resolve", "La ténacité", "Die Ausdauer"), L("Di notte, sotto la pioggia, nessuno lo lascia cadere.", "At night, in the rain, no one lets it fall.", "La nuit, sous la pluie, personne ne le laisse tomber.", "Nachts, im Regen, lässt es niemand fallen.")),
 ("2005", 30.9, L("La decisione", "The decision", "La décision", "Die Entscheidung"), L("Chi costruisce lo affida a chi decide.", "Those who build hand it to those who decide.", "Ceux qui construisent le confient à ceux qui décident.", "Wer baut, übergibt es denen, die entscheiden.")),
 ("2027", 35.2, L("La responsabilità", "The responsibility", "La responsabilité", "Die Verantwortung"), L("Oggi è nelle nostre mani.", "Today, it is in our hands.", "Aujourd'hui, il est entre nos mains.", "Heute liegt es in unseren Händen.")),
 ("2040", 42.6, L("L'eredità", "The legacy", "L'héritage", "Das Erbe"), L("Qualcuno aprirà quel foglio, e il ponte sarà ancora lì.", "Someone will open that sheet, and the bridge will still be there.", "Quelqu'un ouvrira cette feuille, et le pont sera toujours là.", "Jemand wird das Blatt öffnen, und die Brücke wird noch da sein.")),
]
HANDS = {
 "h": L("Un'opera, sette epoche, molte mani.", "One work, seven eras, many hands.", "Un ouvrage, sept époques, bien des mains.", "Ein Werk, sieben Epochen, viele Hände."),
 "p": L("Le grandi opere durano più di chi le comincia. È la storia che LINKARCO racconta ogni giorno.", "Great works outlast those who begin them. It is the story LINKARCO tells every day.", "Les grands ouvrages survivent à ceux qui les commencent. C'est l'histoire que LINKARCO raconte chaque jour.", "Große Werke überdauern jene, die sie beginnen. Diese Geschichte erzählt LINKARCO jeden Tag."),
}
