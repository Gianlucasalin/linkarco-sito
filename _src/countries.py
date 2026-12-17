# Nomi di tutti gli Stati del mondo in IT, EN, FR, DE e regione di appartenenza.
import gettext, pycountry
import pycountry_convert as pc

LANGS = ["it", "en", "fr", "de"]
_tr = {l: gettext.translation("iso3166-1", pycountry.LOCALES_DIR, languages=[l], fallback=True) for l in ["it", "fr", "de"]}

# Nomi brevi e d'uso comune dove quello ufficiale è troppo lungo
OVERRIDE = {
 "US": ("Stati Uniti", "United States", "États-Unis", "USA"),
 "GB": ("Regno Unito", "United Kingdom", "Royaume-Uni", "Großbritannien"),
 "AE": ("Emirati Arabi", "UAE", "Émirats arabes unis", "VAE"),
 "SA": ("Arabia Saudita", "Saudi Arabia", "Arabie saoudite", "Saudi-Arabien"),
 "KR": ("Corea del Sud", "South Korea", "Corée du Sud", "Südkorea"),
 "KP": ("Corea del Nord", "North Korea", "Corée du Nord", "Nordkorea"),
 "RU": ("Russia", "Russia", "Russie", "Russland"),
 "IR": ("Iran", "Iran", "Iran", "Iran"),
 "VE": ("Venezuela", "Venezuela", "Venezuela", "Venezuela"),
 "BO": ("Bolivia", "Bolivia", "Bolivie", "Bolivien"),
 "TZ": ("Tanzania", "Tanzania", "Tanzanie", "Tansania"),
 "VN": ("Vietnam", "Vietnam", "Viêt Nam", "Vietnam"),
 "SY": ("Siria", "Syria", "Syrie", "Syrien"),
 "LA": ("Laos", "Laos", "Laos", "Laos"),
 "MD": ("Moldavia", "Moldova", "Moldavie", "Moldau"),
 "TW": ("Taiwan", "Taiwan", "Taïwan", "Taiwan"),
 "CZ": ("Repubblica Ceca", "Czechia", "Tchéquie", "Tschechien"),
 "CD": ("Congo (RD)", "DR Congo", "RD Congo", "DR Kongo"),
 "CG": ("Congo", "Congo", "Congo", "Kongo"),
 "NL": ("Paesi Bassi", "Netherlands", "Pays-Bas", "Niederlande"),
 "PS": ("Palestina", "Palestine", "Palestine", "Palästina"),
 "MK": ("Macedonia del Nord", "North Macedonia", "Macédoine du Nord", "Nordmazedonien"),
 "TR": ("Turchia", "Türkiye", "Turquie", "Türkei"),
 "VA": ("Città del Vaticano", "Vatican City", "Vatican", "Vatikanstadt"),
 "CN": ("Cina", "China", "Chine", "China"),
 "GL": ("Groenlandia", "Greenland", "Groenland", "Grönland"),
 "BN": ("Brunei", "Brunei", "Brunei", "Brunei"),
 "FM": ("Micronesia", "Micronesia", "Micronésie", "Mikronesien"),
 "CI": ("Costa d'Avorio", "Côte d'Ivoire", "Côte d'Ivoire", "Elfenbeinküste"),
}
MIDDLE_EAST = {"AE", "SA", "QA", "KW", "BH", "OM", "IL", "PS", "JO", "LB", "IQ", "IR", "SY", "YE"}
EUROPE_EXTRA = {"TR", "CY", "GL"}

def region_of(code):
    if code == "IT":
        return "it"
    if code in MIDDLE_EAST:
        return "me"
    if code in EUROPE_EXTRA:
        return "eu"
    try:
        cont = pc.country_alpha2_to_continent_code(code)
    except Exception:
        return "world"
    return {"EU": "eu", "NA": "am", "SA": "am", "AS": "as", "OC": "as", "AF": "af"}.get(cont, "world")

def build():
    names, regions = {}, {}
    for c in pycountry.countries:
        a2 = c.alpha_2
        if a2 in OVERRIDE:
            it, en, fr, de = OVERRIDE[a2]
        else:
            en = getattr(c, "common_name", None) or c.name
            it, fr, de = (_tr[l].gettext(c.name) for l in ["it", "fr", "de"])
        names[a2] = {"it": it, "en": en, "fr": fr, "de": de}
        regions[a2] = region_of(a2)
    names["EU"] = {"it": "Unione europea", "en": "European Union", "fr": "Union européenne", "de": "Europäische Union"}; regions["EU"] = "eu"
    names["WORLD"] = {"it": "Mondo", "en": "World", "fr": "Monde", "de": "Welt"}; regions["WORLD"] = "world"
    return names, regions

COUNTRY, REGION_OF = build()

REGIONS = ["it", "eu", "am", "me", "as", "af"]
REGION_NAME = {
 "all": {"it": "Tutto il mondo", "en": "Whole world", "fr": "Monde entier", "de": "Ganze Welt"},
 "it": {"it": "Italia", "en": "Italy", "fr": "Italie", "de": "Italien"},
 "eu": {"it": "Europa", "en": "Europe", "fr": "Europe", "de": "Europa"},
 "am": {"it": "Americhe", "en": "Americas", "fr": "Amériques", "de": "Amerika"},
 "me": {"it": "Medio Oriente", "en": "Middle East", "fr": "Moyen-Orient", "de": "Naher Osten"},
 "as": {"it": "Asia e Oceania", "en": "Asia and Oceania", "fr": "Asie et Océanie", "de": "Asien und Ozeanien"},
 "af": {"it": "Africa", "en": "Africa", "fr": "Afrique", "de": "Afrika"},
 "world": {"it": "Mondo", "en": "World", "fr": "Monde", "de": "Welt"},
}
