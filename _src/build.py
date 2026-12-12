"""Build machulu.com: static pages with numbered, linked citations.

Run:  python3 _src/build.py      (from the repo root)
Deploy: npx wrangler deploy (Cloudflare Workers static assets; .assetsignore keeps _src out).
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://machulu.com"
UPDATED = "2026-12-10"

# ---------------------------------------------------------------- sources
S = {
 "gaz1890": ("Gazetteer of Kashmir and Ladak (1890), entry “MACHALU”, p. 578; Saltoro entry pp. 714–715", "https://archive.org/stream/dli.ministry.08174/GR168_djvu.txt"),
 "gaz1890pop": ("Gazetteer of Kashmir and Ladak (1890), Khapalu population table, pp. 487–488", "https://archive.org/stream/dli.ministry.08174/GR168_djvu.txt"),
 "thomson": ("Thomas Thomson, Western Himalaya and Tibet (1852), p. 209", "https://archive.org/details/westernhimalayaa42146gut"),
 "vigne": ("G. T. Vigne, Travels in Kashmir, Ladak, Iskardo, vol. 2 (1842)", "https://archive.org/details/travelsinkashmir02vign"),
 "doam": ("Department of Archaeology & Museums, Pakistan: Khanqah-e-Moallah Machulo, site 8198", "https://doam.gov.pk/public/sites/8198"),
 "icimod": ("ICIMOD (2022), Building resilience to water-induced hazards in Gilgit-Baltistan, Disaster Profile of Khaplu", "https://adaptationataltitude.org/wp-content/uploads/2023/08/himaldoc2022_ib_buildingresiliencetowater-inducedhazardsingb_1.pdf"),
 "undp": ("UNDP GLOF-II project, 2022 flood report, Annex B", "https://www.adaptation-undp.org/sites/default/files/resources/glof-ii-flood_report.pdf"),
 "lurralde": ("Barbier, Rico & Izagirre, Lurralde 47 (2024), pp. 101–134 (in Basque)", "https://ingeba.org/lurralde/lurranet/lur47/04_Lurralde-47-2024_URKO%20BARBIER_IBAI%20RICO_ENAUT%20IZAGIRRE.pdf"),
 "ffb2017": ("Felix Foundation Baltistan, Report on content training phase II (2017)", "https://d3ayyz93zozlya.cloudfront.net/uploaded-files/organizationfile/report-on-content-training-phase-ii-felix-foundation-5b02550069da1.pdf"),
 "ffb2015": ("Felix Foundation Baltistan, Success stories (2015)", "https://d3ayyz93zozlya.cloudfront.net/uploaded-files/organizationfile/success-stories-5b0254570d87a.pdf"),
 "ffbabout": ("Felix Foundation Baltistan, About", "https://felixbaltistan.com/about/"),
 "zehra": ("Nazeen Zehra, Mujeres del Valle de Hushe (Baltistan Fundazioa, 2014)", "https://biblioteca.hegoa.ehu.eus/downloads/20047/%2Fsystem%2Fpdf%2F3618%2FMUJERES_del_Valle_de_Hushe_Pakistan.pdf"),
 "dawn2006": ("Dawn, 11 December 2006: Machulu climbing school and climbers", "https://www.dawn.com/news/222837"),
 "dawn2015": ("Dawn, 18 April 2015: travel feature on Machlu", "https://www.dawn.com/news/1176091"),
 "hj78": ("Bernadette McDonald, “Days of joy and sorrow”, Himalayan Journal 78 (2023)", "https://www.himalayanclub.org/hj/78/5/days-of-joy-and-sorrow/"),
 "pt2016": ("Javed Machlovi, “The tale of ruined school building in Machulu village of Mashabrum”, Pamir Times, 6 November 2016", "https://pamirtimes.net/2016/11/06/the-tale-of-ruined-school-building-in-machulu-village-of-mashabrum/"),
 "pturdu2019": ("Pamir Times Urdu, 15 March 2019: AIOU exam centre demanded for Ghanche", "https://urdu.pamirtimes.net/2019/03/15/ghanche-aiou-examination-center-demanded/"),
 "herald2017": ("Herald (Dawn), 2017 travelogue", "http://herald.dawn.com/news/1153704"),
 "wiki_ghanche": ("Wikipedia: Ghanche District (uncited muhallah list)", "https://en.wikipedia.org/wiki/Ghanche_District"),
 "wiki_khaplu": ("Wikipedia: Khaplu", "https://en.wikipedia.org/wiki/Khaplu"),
 "wiki_mla": ("Wikipedia: Machulo La", "https://en.wikipedia.org/wiki/Machulo_La"),
 "wiki_chaqchan": ("Wikipedia: Chaqchan Mosque", "https://en.wikipedia.org/wiki/Chaqchan_Mosque"),
 "wiki_dogra": ("Wikipedia: Zorawar Singh (Dogra general), Baltistan campaign", "https://en.wikipedia.org/wiki/Zorawar_Singh_(Dogra_general)#Baltistan_campaign"),
 "tns2017": ("The News on Sunday (2017), “Kingdom in the high mountains”", "https://www.thenews.com.pk/tns/detail/564312-kingdom-high-mountains"),
 "francke": ("A. H. Francke, Antiquities of Indian Tibet, vol. 2, p. 207: commentary on the chiefs of Skardu", "https://dsr.nii.ac.jp/toyobunko/VII-8-5/V-2/page-hr/0207.html.en"),
 "noorb": ("Eng. Nazir Hussain, “Sufism and Noorbakhshiat in History of Gilgit Baltistan”, noorbakhshia.com, 1 June 2018", "https://www.noorbakhshia.com/en/?p=1308"),
 "noorb2018": ("Jamia Islamia Sufia Imamia Noorbakhshia, Karachi: list of graduates, noorbakhshia.com, 16 February 2018 (in Urdu)", "https://www.noorbakhshia.com/archives/1796"),
 "lydekker": ("R. Lydekker, Records of the Geological Survey of India, vol. XIV (1881), pp. 7–8", "https://archive.org/details/recordsgeologic11indigoog"),
 "gsi1938": ("Geological Survey of India, Geographical Index (1938): “Machilu (52 A/8; 35° 15′ : 76° 24′)”", "https://archive.org/details/dli.pahar.2688"),
 "adair": ("F. E. S. Adair, A Summer in High Asia (1899), pp. 47–51, 81–82", "https://archive.org/details/cu31924023017738"),
 "workman": ("F. B. and W. H. Workman, Two Summers in the Ice-Wilds of Eastern Karakoram (1917), pp. 46–47, 72", "https://archive.org/details/twosummersinicew00work"),
 "hj1938": ("J. O. M. Roberts, “The Attempt on Masherbrum, 1938”, Himalayan Journal 11 (1939)", "https://www.himalayanclub.org/hj/11/3/the-attempt-on-masherbrum-1938"),
 "schuh": ("Dieter Schuh, “Machulu”, Tibet-Encyclopaedia (2012), citing B. G. Afridi, Baltistan in History (1988), p. 276 (in German)", "http://www.tibet-encyclopaedia.de/machulu-baltistan.html"),
 "schuh_talis": ("Dieter Schuh, “Talis”, Tibet-Encyclopaedia (in German)", "http://www.tibet-encyclopaedia.de/talis-baltistan.html"),
 "census1931": ("Census of India 1931, Jammu and Kashmir, Part I (no village tables)", "https://archive.org/details/in.ernet.dli.2015.105679"),
 "swift1982": ("Hugh Swift, The Trekker’s Guide to the Himalaya and Karakoram (1982)", "https://archive.org/details/trekkersguidetot00swif"),
 "lp1987": ("Lonely Planet, Pakistan: a travel survival kit (1987)", "https://archive.org/details/pakistantravelsu00sant"),
 "lp1993": ("Lonely Planet, Pakistan (1993)", "https://archive.org/details/pakistantravelsu00king"),
 "fodors1990": ("Fodor’s Himalayan Countries (1990)", "https://archive.org/details/fodorshimalayanc0000coxk"),
 "ngs1979": ("National Geographic Society, Research Reports (1979)", "https://archive.org/details/isbn_0870445723"),
 "handbook1996": ("Pakistan Handbook (1996), p. 498", "https://archive.org/details/pakistanhandbook0000unse"),
 "mock2002": ("John Mock and Kimberley O’Neil, Trekking in the Karakoram & Hindukush (2002)", "https://archive.org/details/trekkinginkarako0000mock"),
 "aijaz2025": ("F. S. Aijazuddin, “Trojan traditions”, Dawn, 1 May 2025", "https://www.dawn.com/news/1907676/trojan-traditions"),
 "osm_pass": ("OpenStreetMap: “Machulo La pass (4300m)”", "https://www.openstreetmap.org/node/9772909018"),
 "osm_village": ("OpenStreetMap: Machulo / مچلو village node", "https://www.openstreetmap.org/node/13300730356"),
 "osm_school": ("OpenStreetMap: Boys High School Machulo (from GB Planning & Development data)", "https://www.openstreetmap.org/node/13533056688"),
 "osm_bhu": ("OpenStreetMap: Basic Health Unit Machulo", "https://www.openstreetmap.org/way/1450151885"),
 "whatschool": ("whatschool.ai: Boys High School Machulo and nearby schools (from OpenStreetMap)", "https://whatschool.ai/en/pk/school/boys-high-school-machulo"),
 "pt_hussain2019": ("Pamir Times Urdu, 3 January 2019: Muhammad Hussain (“Little Hussain”) in his own words (in Urdu)", "https://urdu.pamirtimes.net/2019/01/03/asd-1392/"),
 "dawn2014": ("Dawn, 26 July 2014: Pakistani climbers who have summited K2", "https://www.dawn.com/news/1121781"),
 "aaj2005": ("American Alpine Journal 2005: K2, ascents in the anniversary year", "https://americanalpineclub.org/publications/aaj/asia-pakistan-karakoram-baltoro-muztagh-k2-various-ascents-and-records-in-the-anniversary-year/"),
 "pt_power1": ("Pamir Times Urdu, 20 July 2018: Saling and Machulo residents block road over power cuts (in Urdu)", "https://urdu.pamirtimes.net/2018/07/20/asd-841/"),
 "pt_power2": ("Pamir Times Urdu, 22 July 2018: Balegon power house, UC Machulo (in Urdu)", "https://urdu.pamirtimes.net/2018/07/22/asd-855/"),
 "pt2015": ("Pamir Times, 15 May 2015: Khaplu seminar on five-year education improvement project", "https://pamirtimes.net/2015/05/15/khaplu-dissemination-seminar-of-five-year-long-educational-improvement-project-held/"),
 "pt_edu2018": ("Pamir Times Urdu, 20 January 2018: UC Machulo education committee and parents protest (in Urdu)", "https://urdu.pamirtimes.net/2018/01/20/a54673/"),
 "pt_graft2018": ("Pamir Times, 25 July 2018: University of Baltistan uses drones to study glacier grafting", "https://pamirtimes.net/2018/07/25/baltistan-university-using-drones-to-study-glacier-grafting/"),
 "pt_graft2023": ("Pamir Times Urdu, 13 September 2023: UNDP and glacier grafting in Baltistan (in Urdu)", "https://urdu.pamirtimes.net/2023/09/13/asd-2826/"),
 "npr2023": ("NPR (via KUNC), 3 September 2023: In Pakistan, residents return to ancient practices to deal with melting glaciers", "https://www.kunc.org/2023-09-03/in-pakistan-residents-are-returning-to-ancient-practices-to-deal-with-melting-glaciers"),
 "gbfwp2024": ("Gilgit-Baltistan Forest, Wildlife & Environment Dept., Ibex and Blue Sheep Rut Season Survey 2023–24, Table 4", "https://fwegb.gov.pk/wp-content/uploads/2024/08/GB-FWP-Ibex-Bluesheep-LowRes-2024-07-19.pdf"),
 "fst": ("Four Season Treks: team page (company self-description)", "https://fourseasontreks.com/fourseasonteam/"),
 "pt_msc2018": ("Pamir Times, 12 November 2018: Mashabrum Student Community (Machulo) clean-up hike", "https://pamirtimes.net/2018/11/12/mashabrum-student-community-machulo-organizes-clean-up-hike-2018/"),
 "baltistan_eus": ("Baltistan Fundazioa: history (snippet: FIFBM founded 2002, succeeding the Machulo Green Mountain School)", "https://www.baltistan.eus/en/about-ur/history"),
 "wiki_haldi": ("Wikipedia: Haldi, Baltistan", "https://en.wikipedia.org/wiki/Haldi,_Baltistan"),
 "indica": ("Encyclopaedia Indica wiki: Khaplu Kingdom", "https://indicaonline.miraheze.org/wiki/Khaplu_Kingdom"),
 "commons_cat": ("Wikimedia Commons: Category Machulu Village", "https://commons.wikimedia.org/wiki/Category:Machulu_Village"),
 "visitin": ("Visit In Pakistan (2022), Things to do in Machulo (travel site, unverified)", "https://visitinpakistan.com/things-to-do-in-machulo-skardu-baltistan/"),
 "akdn": ("AKDN: Conservation and development in Gilgit-Baltistan", "https://the.akdn/en/where-we-work/south-asia/pakistan/conservation-and-development-in-gilgit-baltistan-pakistan"),
 "apricot_la": ("Apricot Tours: Machulo La trek (tour operator)", "https://www.apricottours.pk/tours/machulo-la-trek/"),
 "apricot_day": ("Apricot Tours: Machulo valley tour (tour operator)", "https://www.apricottours.pk/tours/machulo-valley-tour/"),
 "machulocompk": ("Machulo Treks & Tours: Machulo La trek (local operator, Skardu)", "https://machulo.com.pk/destinations/machulo-la-trek/"),
 "jasmine": ("Jasmine Tours: Machulu Top La trek (tour operator)", "https://www.jasminetours.com/tour/machulu-top-la-trek"),
 "pktraveler": ("Pakistan Traveler: Machulo La trek", "https://pakistantraveler.com/machulo-la-trek"),
 "frogs": ("Ze Wandering Frogs (2018), Machollo: a traditional village in Baltistan (travel blog)", "https://www.zewanderingfrogs.com/skardu/machollo-a-traditional-pakistani-village-in-baltistan-hushe-valley"),
 "swisssherpa": ("Swiss Sherpa Foundation: education of high porters, Hushe valley (2017)", "https://www.swiss-sherpa.org/project/education-of-high-porters-hushe-valley-pakistan-may-2017"),
 "mayfung_dawn": ("Dawn: Mayfung festival in Baltistan", "https://www.dawn.com/news/1962560"),
 "balti": ("Wikipedia: Balti language", "https://en.wikipedia.org/wiki/Balti_language"),
 "prince": ("The Prince Organization (2018), villages of Ghanche (blog)", "https://www.theprinceorganization.com/2018/09/ghanche-kharmang-village-mehdiabad.html"),
 "photos": ("Husam Machlovi, photographs of Machulu, July 2017", "https://husammachlovi.com/"),
 "everest2021": ("Everest Mountain blog, “Muhammad Machulo – Gasherbrum 2 summit”, 20 July 2021", "https://everestmountain.co.uk/muhammad-machulo-gasherbrum-2-summit"),
 "dawn2026": ("Dawn, 30 August 2026: “GB sees rise in foreign climbers, trekkers despite Mideast tensions”", "https://www.dawn.com/news/2026057"),
 "trekkk": ("Trek Karakoram: Machulo La K2 viewpoint trek guide (tour operator, Skardu)", "https://trekkarakoram.com/treks/machulo-la-k2-viewpoint-trek/guide"),
 "cknp2026": ("CKNP visitor guide: permits, season and logistics (6 May 2026)", "https://www.cknp.org/visiting-cknp-permits-season-logistics/"),
 "srtm": ("SRTM 30 m elevation model via OpenTopoData, at the OpenStreetMap village and pass points (queried December 2026)", "https://api.opentopodata.org/v1/srtm30m?locations=35.2421015,76.3983431|35.2711695,76.3439999"),
 "wiki_hushe": ("Wikipedia: Hushe (infobox: union council Machulo)", "https://en.wikipedia.org/wiki/Hushe"),
 "wiki_ghanche": ("Wikipedia: Ghanche District (villages and muhallahs table)", "https://en.wikipedia.org/wiki/Ghanche_District"),
 "wiki_cones": ("Wikipedia: Haldi Cones", "https://en.wikipedia.org/wiki/Haldi_Cones"),
 "family": ("Machlovi family (family-provided information)", "https://machlovi.com/"),
 "swift1990": ("Hugh Swift, Trekking in Pakistan and India (1990)", "https://archive.org/details/trekkinginpakist00swif"),
 "schuh_haldi": ("Dieter Schuh, “Haldi”, Tibet-Encyclopaedia, drawing on the Shigar Nama (in German)", "http://www.tibet-encyclopaedia.de/haldi-baltistan.html"),
 "adp2425": ("Gilgit-Baltistan Planning & Development Department, Annual Development Programme 2024–25", "https://gilgitbaltistan.gov.pk/storage/downloads/4nonp7fFzXr2JYG4bT57xZqONdxNHI-metaQURQIDIwMjQtMjUucGRm-.pdf"),
 "adp2324": ("Gilgit-Baltistan Planning & Development Department, Annual Development Programme 2023–24", "https://www.pnd.gog.pk/storage/downloads/xUG5cAyJsT7n8m8L2d26XyOsOQ10IH-metaQURQIDIwMjMtMjQtTWVyZ2VkLnBkZg==-.pdf"),
 "adp2021": ("Gilgit-Baltistan Planning & Development Department, Annual Development Programme 2020–21", "https://www.pnd.gog.pk/storage/downloads/fEUa71BFHvFpDn3eVe3u6hir6vxdbs-metaQURQIDIwMjAtMjEgKEZpbmFsIEZvciBQcmludCkucGRm-.pdf"),
 "osm_glacier": ("OpenStreetMap: glacier mapping in the Hushe valley (example way)", "https://www.openstreetmap.org/way/1283817556"),
 "wwf2025": ("WWF-Pakistan on X, August 2025: Haldi bridge collapse and displaced families", "https://x.com/WWFPak/status/1959918940383310122"),
 "pt_flood2025": ("Pamir Times Urdu, 19 August 2025: flood damage in Ghanche (in Urdu)", "https://urdu.pamirtimes.net/2025/08/19/asd-3080/"),
 "mtoutlaw": ("Bay Stephens, “Giving voice to a quiet revolution”, Mountain Outlaw, 4 December 2024", "https://www.mtoutlaw.com/culture-giving-voice-to-a-quiet-revolution/"),
 "geonames": ("GeoNames: Machlu, feature 1169988 (alternate name Muchilu Bowari)", "https://www.geonames.org/1169988/machlu.html"),
 "dawnnews_urdu": ("Syed Mehdi Bukhari, Ghanche travelogue, DawnNews Urdu (2015) (in Urdu)", "https://www.dawnnews.tv/news/1019794"),
 "moro": ("Simone Moro, La montagna nuda (book; seen as a search snippet)", "https://archive.org/details/la-montagna-nuda-la-prima-ascensione-invernale"),
 "kordan": ("Daniel Kordan: Karakoram photography tour, April 2026 itinerary", "https://danielkordan.com/portfolio-item/karakoram-photography-tour/"),
 "skardutrekkers": ("Skardu Trekkers: Machulo La trek (tour operator)", "https://skardutrekkers.com/trip/machulo-la-trek-202/"),
 "realpk": ("Real Pakistan, Machulu Valley travel guide (2025; travel site, unverified)", "https://realpakistan.com.pk/machulu-valley/"),
 "dawn_visa2026": ("Dawn, February 2026: trekking visas and permits through tour operators", "https://www.dawn.com/news/1970289"),
 "yt_khanqah": ("YouTube, November 2024: “مچلو خانقاہ تکمیل کے اخری مراحل میں” (Machulo khanqah in its final stages)", "https://www.youtube.com/watch?v=o3MsYznkOeA"),
 "sagaster": ("Ulrike Sagaster, Die Baltis (1989) (in German; seen as a search snippet)", "https://archive.org/details/diebaltiseinberg0000saga"),
 "spectrum": ("Spectrum Guide to Pakistan (1989) (seen as a search snippet)", "https://archive.org/details/spectrumguidetop0000unse"),
 "osm_places": ("OpenStreetMap: positions of Skardu, Khaplu, Saling, Hushe, Masherbrum and K2", "https://www.openstreetmap.org/"),
 "gbglance": ("Gilgit-Baltistan Planning & Development Department, GB at a Glance 2025", "https://www.pnd.gog.pk/storage/downloads/AiRIlDEcscWPC1s58oXIgpjlVAS7jd-metaR0IgQVQgR2xhbmNlIDIwMjUuMS5wZGY=-.pdf"),
}

# ---------------------------------------------------------------- pages
NAV = [("/history/", "History"), ("/khanqah-e-mualla/", "Khanqah"), ("/mountaineering/", "Climbers"),
       ("/today/", "Today"), ("/visit/", "Visit"), ("/photos/", "Photos")]
FOOTNAV = [("/faq/", "Questions"), ("/sources/", "Sources"), ("/about/", "About this site")]

# ---- locator map (schematic; positions from OpenStreetMap)
MAP_PTS = {  # name: (lat, lon, label anchor, dx, dy, class)
 "Khaplu": (35.1635, 76.3442, "end", -10, 16, "town"),
 "Saling": (35.1885, 76.3710, "start", 10, 10, "minor"),
 "Machulu": (35.2421, 76.3983, "start", 12, 6, "here"),
 "Machulo La": (35.2712, 76.3440, "end", -10, -6, "pass"),
 "Hushe": (35.4502, 76.3581, "start", 10, 4, "minor"),
 "Masherbrum": (35.6434, 76.3081, "end", -12, 4, "peak"),
 "K2": (35.8817, 76.5135, "start", 12, 4, "peak"),
}
SKARDU = (35.2871, 75.6553)  # off the left edge; drawn as an arrow
def _xy(lat, lon, k=640):
    return round(30 + (lon - 75.95) * 0.814 * k, 1), round(24 + (35.93 - lat) * k, 1)
def locator_map():
    P = {n: _xy(la, lo) for n, (la, lo, *_) in MAP_PTS.items()}
    line = lambda a, b, c: f'<line x1="{P[a][0]}" y1="{P[a][1]}" x2="{P[b][0]}" y2="{P[b][1]}" class="{c}"/>'
    out = ['<svg class="locmap" viewBox="0 0 420 560" role="img" aria-labelledby="map-t map-d">',
           '<title id="map-t">Where Machulu is</title>',
           '<desc id="map-d">Schematic map: the road runs east from Skardu to Khaplu, crosses the Shyok at Saling and climbs north to Machulu and on to Hushe. A trek leads west from Machulu to the Machulo La pass, which looks north to K2. Masherbrum stands at the head of the Hushe valley.</desc>',
           f'<line x1="22" y1="{_xy(*SKARDU)[1]}" x2="{P["Khaplu"][0]}" y2="{P["Khaplu"][1]}" class="road"/>',
           f'<path d="M8,{_xy(*SKARDU)[1]} l12,-7 v14 Z" class="m-town"/><text x="12" y="{_xy(*SKARDU)[1]-14}" class="t-minor">Skardu, about 4 h by road</text>',
           line("Khaplu", "Saling", "road"), line("Saling", "Machulu", "road"),
           line("Machulu", "Hushe", "road"), line("Machulu", "Machulo La", "trek"), line("Machulo La", "K2", "sight")]
    for n, (la, lo, anc, dx, dy, c) in MAP_PTS.items():
        x, y = P[n]
        mark = (f'<path d="M{x-7},{y+6} L{x},{y-7} L{x+7},{y+6} Z" class="m-{c}"/>' if c == "peak"
                else f'<circle cx="{x}" cy="{y}" r="{8 if c == "here" else 5 if c == "town" else 4}" class="m-{c}"/>')
        out.append(mark + f'<text x="{x+dx}" y="{y+dy}" text-anchor="{anc}" class="t-{c}">{n}</text>')
    sx, sy = 30, 540; px = round(20 / 111 * 640, 1)
    out.append(f'<line x1="{sx}" y1="{sy}" x2="{sx+px}" y2="{sy}" class="scale"/><text x="{sx}" y="{sy-8}" class="t-minor">20 km</text>')
    out.append('<text x="395" y="44" text-anchor="middle" class="t-minor">N</text><path d="M395,18 L389,32 L401,32 Z" class="m-peak"/>')
    mx, my = (P["Machulo La"][0] + P["K2"][0]) / 2, (P["Machulo La"][1] + P["K2"][1]) / 2
    out.append(f'<text x="{mx+8}" y="{my}" class="t-note">view of K2</text>')
    out.append('</svg>')
    return "".join(out)

def pic(name, alt, w=1200, h=800, cls="", lazy=True, pos=""):
    st = f' style="object-position:{pos}"' if pos else ""
    load = 'loading="lazy" ' if lazy else 'fetchpriority="high" '
    return (f'<img class="{cls}" src="/photos/{name}-700.webp" srcset="/photos/{name}-700.webp 700w, /photos/{name}-1200.webp 1200w, /photos/{name}-2000.webp 2000w" '
            f'sizes="(max-width: 760px) 100vw, 760px" alt="{html.escape(alt + '. Photo by Husam Machlovi')}" width="{w}" height="{h}" {load}decoding="async"{st} />')

PAGES = []
def page(path, title, desc, h1, lede, body, hero=None, schema=None, og=None, kind="WebPage"):
    PAGES.append(dict(path=path, title=title, desc=desc, h1=h1, lede=lede, body=body, hero=hero, schema=schema or [], og=og, kind=kind))

# ---- home
page("/", "Machulu, Ghanche: a village in Gilgit-Baltistan | machulu.com",
 "Machulu (Machulo, Machlu) is a Balti village near Khaplu in Ghanche District, Gilgit-Baltistan, Pakistan. Its history, Khanqah-e-Mualla, climbers, photos and sources, compiled with citations.",
 "Machulu",
 "A Balti village of terraced fields and apricot orchards in the lower Hushe valley, Ghanche District, Gilgit-Baltistan, Pakistan. Also written Machulo, Machlu and مچلو, and in colonial records Machilu.",
 """
<dl class="facts">
  <div><dt>Location</dt><dd>Right (west) bank of the lower Hushe, about 15&nbsp;km by road from Khaplu [[gaz1890]] [[swift1990]] [[apricot_day]] [[prince]]</dd></div>
  <div><dt>District</dt><dd>Ghanche, Gilgit-Baltistan, Pakistan; Masherbrum subdivision [[pturdu2019]]; listed under Constituency 24 in the 2024–25 development programme [[adp2425]]</dd></div>
  <div><dt>Coordinates</dt><dd>35.242°&nbsp;N, 76.398°&nbsp;E [[osm_village]]</dd></div>
  <div><dt>Elevation</dt><dd>About 2,600&nbsp;m (8,600&nbsp;ft); terrain data give 2,637&nbsp;m at the village centre [[gaz1890]] [[apricot_la]] [[srtm]]</dd></div>
  <div><dt>People</dt><dd>1,119 (c.&nbsp;1951) and 1,255 (c.&nbsp;1961), census counts quoted by Afridi (1988) [[schuh]]; 4,000 to 5,000 today by informal estimates [[schuh]] [[lurralde]] [[frogs]]</dd></div>
  <div><dt>Language</dt><dd>Balti [[ffb2017]]</dd></div>
  <div><dt>Landmark</dt><dd><a href="/khanqah-e-mualla/">Khanqah-e-Mualla</a>, 19th century [[doam]]</dd></div>
</dl>

<section class="where">
<h2>Where it is</h2>
<figure class="map">""" + locator_map() + """<figcaption>The road from Skardu reaches Machulu by way of Khaplu and the Saling bridge; a two- to four-day trek climbs to Machulo La for the view of K2. Schematic: positions from OpenStreetMap, routes drawn straight [[osm_places]] [[osm_village]] [[osm_pass]].</figcaption></figure>
</section>

<section>
<h2>The village</h2>
<p>Machulu lies in its own side valley, cut by the Machulo Nallah stream, where it meets the lower Hushe River across the Shyok from Khaplu [[icimod]] [[gaz1890]]. The valley above the village covers about 32.5&nbsp;km² [[lurralde]]. In 1890 the <em>Gazetteer of Kashmir and Ladak</em> described it as “a collection of villages” at the junction of the Saltoro and Hushe streams, with more than two hundred houses together with neighbouring Tallis [[gaz1890]].</p>
<p>Apricot orchards dominate the fields, and the village is known for dried apricots and apricot-kernel oil [[lurralde]] [[frogs]]. A long irrigation channel feeds the terraces [[visitin]], and local farmers built the first greenhouses in the valley [[ffb2015]]. Portering and expedition work on the Karakoram peaks are a major source of income [[prince]] [[dawn2006]].</p>
<p>Machulu is the largest of the Hushe valley’s villages by most accounts. Estimates for the whole valley range from 11,146 people in eight villages (2017) to about 15,000 in eleven (2023), and the village’s share is put at 4,000 to 5,000 [[ffb2017]] [[lurralde]] [[schuh]]. Its people are Balti and, like the whole valley, follow the Noorbakhshi tradition of Islam, recorded in Khaplu as early as the 1830s [[ffb2017]] [[vigne]]. Its neighbourhoods (muhallahs) include Bongri, Teshiri, Marin and Mallon [[noorb2018]] [[wiki_ghanche]]. Machulo is also the name of a union council; Hushe is listed in it [[pt_power2]] [[wiki_hushe]].</p>
<p>Travel sites often call it the “Machlu valley” or “Machulo valley”: the name of the side valley and its stream as well as of the village. From Machulu you can see Masherbrum and the granite Haldi Cones, and the village is the starting point of the Machulo La trek to a view of K2 [[apricot_day]] [[wiki_mla]]. <a href="/faq/">Common questions about Machulu</a>.</p>
<p>In older records the village is the gateway to the Hushe valley: the place where a British officer’s party was ferried across the river on skin rafts in 1894, where the 1938 Masherbrum expedition found its strongest porters, and where trekkers spent their first night in the 1980s [[adair]] [[hj1938]] [[swift1982]]. <a href="/history/">Read the history</a>.</p>
</section>

<section>
<h2>Explore</h2>
<div class="pcards">
  <a href="/history/"><img src="/photos/wooden-gallery-700.webp" srcset="/photos/wooden-gallery-700.webp 700w, /photos/wooden-gallery-1200.webp 1200w" sizes="(max-width: 520px) 100vw, 380px" alt="" width="700" height="467" loading="lazy" decoding="async" /><b>History</b><span>From Thomson’s “Machulu river” in 1847 to the kingdom of Khaplu.</span></a>
  <a href="/khanqah-e-mualla/"><img src="/photos/mosque-beneath-peaks-700.webp" srcset="/photos/mosque-beneath-peaks-700.webp 700w, /photos/mosque-beneath-peaks-1200.webp 1200w" sizes="(max-width: 520px) 100vw, 380px" alt="" width="700" height="467" loading="lazy" decoding="async" /><b>Khanqah-e-Mualla</b><span>The 19th-century khanqah at the heart of the village.</span></a>
  <a href="/mountaineering/"><img src="/photos/village-below-peaks-700.webp" srcset="/photos/village-below-peaks-700.webp 700w, /photos/village-below-peaks-1200.webp 1200w" sizes="(max-width: 520px) 100vw, 380px" alt="" width="700" height="467" loading="lazy" decoding="async" /><b>Climbers</b><span>Machulu’s K2 summiters, rescuers and its climbing school.</span></a>
  <a href="/today/"><img src="/photos/working-the-terraces-700.webp" srcset="/photos/working-the-terraces-700.webp 700w, /photos/working-the-terraces-1200.webp 1200w" sizes="(max-width: 520px) 100vw, 380px" alt="" width="700" height="467" loading="lazy" decoding="async" /><b>Life today</b><span>Water, power, schools, health and the hazards the village lives with.</span></a>
  <a href="/visit/"><img src="/photos/valley-view-700.webp" srcset="/photos/valley-view-700.webp 700w, /photos/valley-view-1200.webp 1200w" sizes="(max-width: 520px) 100vw, 380px" alt="" width="700" height="467" loading="lazy" decoding="async" /><b>Visiting</b><span>Getting there, and the Machulo La trek to a view of K2.</span></a>
  <a href="/photos/"><img src="/photos/covered-lane-700.webp" srcset="/photos/covered-lane-700.webp 700w, /photos/covered-lane-1200.webp 1200w" sizes="(max-width: 520px) 100vw, 380px" alt="" width="700" height="467" loading="lazy" decoding="async" /><b>Photos</b><span>Machulu in July 2017, photographed by Husam Machlovi.</span></a>
</div>
<div class="cards cards-3">
  <a href="/faq/"><b>Questions</b><span>Short, sourced answers: where it is, altitude, how to get there, the K2 trek.</span></a>
  <a href="/sources/"><b>Sources</b><span>The sources behind this site, and how reliable each one is.</span></a>
  <a href="https://machlovi.com/" target="_blank" rel="noopener"><b>The Machlovi name</b><span>The family name that means “from Machulu”, on machlovi.com.</span></a>
</div>
</section>

<section>
<h2>Why this site exists</h2>
<p>Machulu has no Wikipedia article and no community website, and much of what circulates online about it is copied without checking. This site gathers what can be sourced, says plainly where sources disagree, and invites the people of Machulu to add what only they know. It is kept by the <a href="https://machlovi.com/">Machlovi family</a>, whose name means “from Machulu” [[family]]. Its photographs were taken in Machulu by <a href="https://husammachlovi.com/">Husam Machlovi</a> in July 2017 [[photos]]. <a href="/about/">More about this site</a>.</p>
</section>
""",
 hero=("harvest-path-peaks", "A path between harvested fields and fruit trees beneath jagged Karakoram peaks, Machulu"),
 kind="WebPage")

# ---- history
page("/history/", "History of Machulu, Ghanche: from 1847 to today | machulu.com",
 "Dated history of Machulu village in Ghanche, Gilgit-Baltistan: Thomson’s 1847 Machulu river, the 1890 Gazetteer entry, Lydekker’s 1880 survey, Adair’s 1894 visit, the 1938 Masherbrum porters, census counts of c. 1951 and 1961, the kingdom of Khaplu, Dogra rule, 1947 and the modern district, with sources and conflicting dates flagged.",
 "History",
 "What the written record says about Machulu, and the history of the Khaplu region around it. Where sources disagree, both versions are given.",
 """
<section>
<h2>Machulu in the written record</h2>
<ol class="lineage">
  <li><span class="role">1650s – 1680s</span><span class="name">Castles at Haldi and Saling</span>
  <span class="note">The earliest dated events in Machulu’s immediate neighbourhood come from the <em>Shigar Nama</em>, as summarised by Dieter Schuh. In the 1650s Murad Khan of Skardu “hurried on to Haldi and destroyed the castle”, across the river from Machulu. In 1674 Ladakhi troops installed Hatam Khan as ruler of the Hushe and Saltoro valleys, and after 1679 Yakub of Khaplu stormed the castle at Saling, “the border district”, just downstream of Machulu [[schuh_haldi]].</span></li>
  <li><span class="role">c. 1835</span><span class="name">Noorbakhshi Khaplu</span>
  <span class="note">The traveller G.&nbsp;T. Vigne recorded that “the Rajah and inhabitants of Khopalu” followed the doctrines of “a Syud, who came from Kashmir”: the earliest European note of the Noorbakhshi faith that Machulu still follows. He also climbed the ridge behind “Ghortsuh”, Gurtse, across the river from Machulu [[vigne]].</span></li>
  <li><span class="role">November 1847</span><span class="name">The “Machulu river”</span>
  <span class="note">The botanist Thomas Thomson crossed the Shyok and named the combined Saltoro and Hushe stream the “Machulu river”, describing “the wide valley of the Machulu”. This is the earliest dated use of the name found in print [[thomson]].</span></li>
  <li><span class="role">1880</span><span class="name">A geologist at “Machilu”</span>
  <span class="note">Richard Lydekker of the Geological Survey of India wrote: “From the village of Machilu I made a trip up the Hushi valley northwards, to the foot of snowy peak numbered K1”, the peak now called Masherbrum. He placed the village’s rocks “on the right bank of the Hushi stream” [[lydekker]]. The Survey later indexed Machilu on Survey of India map sheet 52&nbsp;A/8 [[gsi1938]].</span></li>
  <li><span class="role">1890</span><span class="name">The Gazetteer’s “MACHALU”</span>
  <span class="note">The <em>Gazetteer of Kashmir and Ladak</em> gives Machalu its own entry: “a collection of villages” at the junction of the Saltoro river and the Hushe stream, at about 8,600&nbsp;ft, with “over two hundred houses” together with Tallis [[gaz1890]]. Its population table for the Khapalu district counts Machulu with Tallis at 250 houses [[gaz1890pop]]. The same entry names the Rajah of Khaplu, “Hatim Khan, a fine-looking man of about 40 … the most influential of the rájas of Baltistán” [[gaz1890pop]]. The Gazetteer contradicts itself on which bank of the Hushe the village stands [[gaz1890]]; surveyors and later writers agree it is the right (west) bank [[lydekker]] [[swift1990]] [[schuh_haldi]].</span></li>
  <li><span class="role">1894</span><span class="name">Barley, apricots and skin rafts</span>
  <span class="note">Captain F.&nbsp;E.&nbsp;S. Adair came down to “the fields of Machilu, the village at the entrance of the Hushe Nalah”, left his stores there, and found the villages growing “apparently only sufficient barley and apricots for their own use”. On his return the Rajah of Kapalu sent an official, Karim, to escort him, and boatmen ferried the party across the Hushe on <em>zaks</em>, rafts of inflated skins. His book includes an illustration titled “Shyok Valley from Machilu” [[adair]].</span></li>
  <li><span class="role">19th century</span><span class="name">Khanqah-e-Mualla</span>
  <span class="note">The khanqah at the centre of the historic settlement is dated to the 19th century by Pakistan’s Department of Archaeology [[doam]]. <a href="/khanqah-e-mualla/">More on the khanqah</a>.</span></li>
  <li><span class="role">June 1938</span><span class="name">Hussein and Rahim</span>
  <span class="note">On the 1938 attempt on Masherbrum, “All the men except the Sherpas and two of the local coolies, Hussein and Rahim—both from a village near Saling Machilu—were completely done up” at Camp 1a. They are the earliest Machulu porters named in any expedition record. The same diary records that by 14 June “Hussein and Rahim were sick and would not move” [[hj1938]].</span></li>
  <li><span class="role">c. 1951 and c. 1961</span><span class="name">Census counts</span>
  <span class="note">Machulu had 1,119 people and then 1,255, the largest place in the Hushe valley; neighbouring Talis had 537 and 571. The figures come from B.&nbsp;G. Afridi’s <em>Baltistan in History</em> (1988), as quoted by Dieter Schuh, who prints the years as 1950 and 1960; Pakistan’s censuses were held in 1951 and 1961 [[schuh]] [[schuh_talis]]. Neighbouring Haldi had 413 and 469 [[schuh_haldi]]. The Census of India volumes for Kashmir from 1911 to 1931 have no village tables [[census1931]].</span></li>
  <li><span class="role">1950s</span><span class="name">The first school</span>
  <span class="note">The scholar Ali Musa founded the primary school at Machulu Marain. It became a middle school in the 1970s and moved to a new building in 1990 [[pt2016]].</span></li>
  <li><span class="role">1979 – 1996</span><span class="name">The first halt up the Hushe</span>
  <span class="note">Guidebooks record a government rest house at Machulu by about 1979, jeeps running from Khaplu by 1987, and the village as “the usual first stop” and “first night halt” for trekkers [[ngs1979]] [[lp1987]] [[swift1982]] [[fodors1990]]. Guides of 1989 list a public-works rest house and a post office in the village [[spectrum]] [[sagaster]]. One guide warned of “a bedbuggy rest house” and named “venerable Haji Hussein” of Machilu as an employer of porters [[swift1990]]. In 1996 a bridge was under construction across the river to Gurtse [[handbook1996]].</span></li>
  <li><span class="role">1997</span><span class="name">A climbing school</span>
  <span class="note">Ibrahim Rustam, Shamshair Ali, Akhon Ibrahim, Rustam Ali and other young men of Machulu began a climbing school “on self-basis” [[ffb2017]]. It is remembered as the Green Mountain School, and was later named after the Basque climber Félix Iñurrategi [[pt_hussain2019]] [[baltistan_eus]].</span></li>
  <li><span class="role">2002 – 2012</span><span class="name">Floods on the Machulo Nallah</span>
  <span class="note">A debris flow in 2002 destroyed eight flour mills and two bridges, and one in 2008 seven flour mills; flash floods in 2011 and 2012 damaged forest and farmland [[icimod]].</span></li>
  <li><span class="role">2004</span><span class="name">K2</span>
  <span class="note">Mohammad Hussain of Machulu, “Little Hussain”, reached the summit of K2 on 27 July 2004 with a Chinese expedition, among the first Balti climbers to do so. His own account and Dawn’s list of summiters agree [[pt_hussain2019]] [[dawn2014]] [[aaj2005]]. A second Machulu man is also reported to have summited [[dawn2006]]. <a href="/mountaineering/">More on Machulu’s climbers</a>.</span></li>
  <li><span class="role">7 August 2010</span><span class="name">Mudflow at Talis</span>
  <span class="note">After rain on 6 August, a mudflow struck neighbouring Talis, about a kilometre north of Machulu, at two in the morning. It killed fifteen people, left five missing and destroyed more than fifty houses [[schuh_talis]].</span></li>
  <li><span class="role">July 2017</span><span class="name">A new school</span>
  <span class="note">Enayatullah Machlovi celebrated the grand opening of his school in Machulu [[family]].</span></li>
  <li><span class="role">July 2018</span><span class="name">Protest over power cuts</span>
  <span class="note">Residents of Saling and Machulo blocked the road over long power cuts [[pt_power1]].</span></li>
  <li><span class="role">29 July 2022</span><span class="name">Flood</span>
  <span class="note">A flood event “Machulo to gamba bagh” was recorded in the UNDP GLOF-II flood report, which marks Machulo as outside the valleys its glacial-lake project monitors [[undp]].</span></li>
  <li><span class="role">2018 – 2024</span><span class="name">A bridge to Haldi</span>
  <span class="note">The Gilgit-Baltistan government approved a 140&nbsp;m concrete bridge over the Hushe River “at Macholu to Haldi” in October 2018. Of its Rs&nbsp;319.1&nbsp;million cost, Rs&nbsp;318.9&nbsp;million had been spent by June 2024 [[adp2021]] [[adp2425]]. No record of its opening has been found.</span></li>
  <li><span class="role">Summer 2025</span><span class="name">Floods across the river</span>
  <span class="note">Floods in the Hushe valley collapsed the Haldi bridge and displaced 67 families in Haldi [[wwf2025]]. A local report of the damage names Haldi, Balegon, Ghursay and Hushe, but not Machulu [[pt_flood2025]].</span></li>
</ol>
<p class="muted">Before 1947 the village was usually written “Machilu” in English, which is why it is easy to miss in older records. No record has been found of Machulu during the wars of 1947–48 and 1971. Family papers, the khanqah’s records and the memories of elders can fill those gaps; <a href="/about/">please share what you know</a>.</p>
</section>

<section>
<h2>The Khaplu region around Machulu</h2>
<p class="muted">Machulu’s wider history is the history of the kingdom of Khaplu. Dates for the region differ between sources; this table gives each version.</p>
<div class="tw"><table class="stack">
<thead><tr><th>Event</th><th>What sources say</th></tr></thead>
<tbody>
<tr><td>Origins of the Yabgo rulers of Khaplu</td><td>About 800 AD [[tns2017]], or after the 10th century [[wiki_khaplu]]</td></tr>
<tr><td>Islam reaches Baltistan; the Chaqchan Mosque</td><td>The mosque is dated to 1370, on weak sources [[wiki_chaqchan]]; 1381 (783 AH) is the traditional date of Mir Sayyid Ali Hamadani’s mission to Baltistan [[noorb]]</td></tr>
<tr><td>Skardu rules Khaplu</td><td>Annexed in 1820 by one account [[wiki_ghanche]]; in the 1820s Vigne describes a Skardu force attacking “Khopalu, then in a state of rebellion”, which implies earlier rule [[vigne]]</td></tr>
<tr><td>Ladakhi invasion of Khaplu</td><td>1670 [[gaz1890pop]]; 1674 in the <em>Shigar Nama</em> [[schuh_haldi]]</td></tr>
<tr><td>Dogra conquest</td><td>1839–41, under Zorawar Singh [[wiki_dogra]] [[francke]]</td></tr>
<tr><td>Khaplu Palace built</td><td>1840 [[tns2017]] [[akdn]]</td></tr>
<tr><td>Part of Pakistan</td><td>After the 1947–48 war [[wiki_ghanche]]</td></tr>
<tr><td>End of Khaplu’s princely rule</td><td>1972 [[tns2017]]</td></tr>
<tr><td>Ghanche District</td><td>Created 1974, merged into Skardu, re-created 1989 [[wiki_ghanche]]</td></tr>
</tbody></table></div>
<p>The Gazetteer often names Machulu together with neighbouring Tallis [[gaz1890]]. Traditions differ on where the Yabgo rulers first held court before Khaplu: one account names Talis, another Haldi, across the river from Machulu [[indica]] [[wiki_haldi]]. Neither is settled by the standard histories.</p>
</section>
""",
 hero=("river-valley", "The wide river valley below Machulu"), kind="Article")

# ---- khanqah
page("/khanqah-e-mualla/", "Khanqah-e-Mualla, Machulu: 19th-century khanqah | machulu.com",
 "Khanqah-e-Mualla (Khanqah-e-Moallah Machulo) is a 19th-century khanqah of stone and timber at the centre of Machulu, Ghanche, Gilgit-Baltistan, listed by Pakistan’s Department of Archaeology. Record, photos and open questions.",
 "Khanqah-e-Mualla",
 "The khanqah at the heart of Machulu, also written Khanqah-e-Moallah. It is the village’s only listed historic monument.",
 """
<section>
<h2>The official record</h2>
<p>Pakistan’s Department of Archaeology and Museums lists the khanqah as site 8198, “Khanqah-e-Moallah Machulo” [[doam]]:</p>
<blockquote>“This Khanqah is situated on a slope in the center of the historic settlement of Machulo, and is primarily built of stone, timber and concrete. The building is square-shaped, with a verandah on its eastern and southern sides.”</blockquote>
<dl class="facts">
  <div><dt>Period</dt><dd>19th century CE [[doam]]</dd></div>
  <div><dt>Ownership</dt><dd>Private [[doam]]</dd></div>
  <div><dt>Legal protection</dt><dd>Not protected [[doam]]</dd></div>
  <div><dt>Record’s reference</dt><dd>A. H. Dani, <em>History of Northern Areas of Pakistan</em> (2001) [[doam]]</dd></div>
</dl>
<p>The record’s description closely matches the one made by the archaeologist A.&nbsp;H. Dani in the 1980s: a square building with four columns and verandahs to the east and south. By May 2012 it had become a large hall on nine columns, its south side still unfinished [[schuh]]. The record therefore describes the older building, not today’s.</p>
<p class="muted">The record’s map coordinates (35.2663,&nbsp;76.3896) fall about 2.8&nbsp;km north of the village, almost exactly on Talis, so they should not be used to locate the khanqah [[doam]] [[osm_village]]. The record cites Dani’s 2001 book; its description most likely comes from his 1980s survey, but that is an inference. The record files the khanqah as a “tomb”, as it does every khanqah in Ghanche; it is a place of prayer. No conservation work by the Aga Khan Trust for Culture has taken place in Machulu; its Ghanche projects are in Khaplu [[akdn]].</p>
</section>

<section>
<h2>Tradition and leadership</h2>
<p>According to information given locally and published by the Tibetologist Dieter Schuh around 2012, the prayer hall was first built by “Amir Kabbeer Syed” [[schuh]]. Amir-e-Kabir is the honorific of Mir Sayyid Ali Hamadani, the 14th-century missionary of Kashmir and Baltistan, so this is a founding tradition rather than a date. Mir Mukhtar Akhyar (died 1719) is credited with building more than 22 khanqahs in Baltistan and Ladakh, but no source names Machulu among them [[noorb]]. North of the khanqah stands a small rebuilt shrine (astana) with the grave of the saint Syed Ibrahim [[schuh]].</p>
<p>The khanqah is led by a Mir Waiz, its chief preacher. A 2018 list of graduates of the Noorbakhshi seminary in Karachi names Syed Munir Hussain, who graduated in 2003, as Mir Waiz of Khanqah-e-Mualla Machulu (خانقاہ معلی مچلو), and as the son of the late Syed Muhammad, Mir Waiz of Machulu [[noorb2018]]. He also works in the education department. The same list names other Machulu clergy: Maulana Ghulam Hassan (graduated 2005), who also teaches in government schools; Maulana Noor Ali (2013); Akhund Muhammad Ibrahim, prayer leader at the Madrasa-e-Aal-e-Muhammad mosque in Bongri; and a Qur’an school teacher in Marin [[noorb2018]]. Another list of Noorbakhshi scholars, published four months later, names Shaikh Abdul Kareem Imami Machulu and Syed Muhammad Shah Machulu, without dates [[noorb]].</p>
<p>A travel website describes the khanqah as about 380 years old and extended three times by 2022, says it “has more than 6000 people”, and reports a fourth extension, “80% almost concrete”, planned for about 9,000 [[visitin]]. A video from November 2024 shows the khanqah in “the final stages of completion” [[yt_khanqah]]. No official or academic source confirms the age or the capacity.</p>
<p>The khanqah’s founding, its building phases and the lives of its leaders are best recorded by the community itself. <a href="/about/">If you can help, please get in touch</a>.</p>
</section>

<section>
<h2>Photos</h2>
<div class="gallery">
  <figure class="wide"><a href="/photos/#khanqah">""" + pic("mosque-beneath-peaks", "Khanqah-e-Mualla in Machulu with its carved wooden tower, beneath the Karakoram peaks") + """</a><figcaption>Khanqah-e-Mualla beneath the peaks, July 2017</figcaption></figure>
  <figure><a href="/photos/">""" + pic("wooden-gallery", "A carved wooden gallery laid with prayer rugs, open to the valley, Machulu") + """</a><figcaption>A carved wooden gallery with prayer rugs</figcaption></figure>
  <figure><a href="/photos/">""" + pic("hillside-mosque", "A small whitewashed mosque on the hillside, Machulu") + """</a><figcaption>A small mosque on the hillside</figcaption></figure>
</div>
<p class="muted">Photos by <a href="https://husammachlovi.com/">Husam Machlovi</a>, July 2017 [[photos]].</p>
</section>
""",
 hero=("mosque-beneath-peaks", "Khanqah-e-Mualla in Machulu beneath the Karakoram peaks"), kind="Article",
 schema=[{"@type": ["PlaceOfWorship", "LandmarksOrHistoricalBuildings"], "@id": SITE + "/khanqah-e-mualla/#khanqah",
          "name": "Khanqah-e-Mualla", "alternateName": ["Khanqah-e-Moallah Machulo", "Khanqah-e-Moallah", "خانقاہ معلی مچلو"],
          "description": "A khanqah of stone, timber and concrete on a slope at the centre of the historic settlement of Machulu, dated to the 19th century by Pakistan's Department of Archaeology and enlarged from four to nine columns between the 1980s and 2012.",
          "containedInPlace": {"@id": SITE + "/#machulu"}, "sameAs": "https://doam.gov.pk/public/sites/8198",
          "image": SITE + "/photos/mosque-beneath-peaks.jpg"}])

# ---- mountaineering
page("/mountaineering/", "Machulu’s climbers: K2, rescues and a climbing school | machulu.com",
 "Machulu, in Ghanche, Gilgit-Baltistan, has a strong mountaineering tradition: climbers reported among the first Balti K2 summiters in 2004, high-altitude rescuers, and a climbing school started in 1997.",
 "Climbers of Machulu",
 "Machulu’s best-documented modern story is in the mountains: high-altitude climbers, rescuers and a village climbing school.",
 """
<section>
<h2>The first named porters</h2>
<p>Machulu’s mountain story is older than its summits. On the 1938 British attempt on Masherbrum, when the other local porters were exhausted at Camp 1a, two men were not: “Hussein and Rahim—both from a village near Saling Machilu” [[hj1938]].</p>
</section>

<section>
<h2>K2 and the high peaks</h2>
<p>In 2006 Dawn reported that two men of Machulu, with Nisar Hussain of Sadpara, were the first Balti climbers to reach the summit of K2, in 2004. By then, Dawn added, ten of the village climbing school’s fifty or so graduates had climbed 8,000&nbsp;m peaks [[dawn2006]].</p>
<div class="people">
<article class="person">
  <h3>Muhammad Hussain</h3>
  <p class="aka">“Little Hussain” · high-altitude climber and rescuer</p>
  <dl class="stats">
    <div><dt>K2</dt><dd>27 July 2004</dd></div>
    <div><dt>Other summits</dt><dd>Masherbrum 1998, Broad Peak 2002, Gasherbrum II 2004</dd></div>
    <div><dt>Rescues</dt><dd>Six, and seven body recoveries</dd></div>
  </dl>
  <p>His K2 summit is well attested: Dawn’s 2014 list of Pakistani summiters gives “Nisar Hussain and Mohammad Hussain (Chinese Expedition, July 27, 2004)” [[dawn2014]] [[aaj2005]]. In his own account in 2019 he describes leaving the top camp at 11&nbsp;pm and reaching the summit at 7:30&nbsp;am with the China–Tibet anniversary expedition. He began as an assistant cook in 1992, trained at the village’s Green Mountain School and climbed Masherbrum with “Ibrahim and Rustam” of Machulu. He was on the 2007 Broad Peak rescue team, on K2 with a Serbian team during the 2008 disaster, recovered a body from K2 in 2014 and fixed ropes for the 2018 K2 ski descent [[pt_hussain2019]]. The <em>Himalayan Journal</em> counts six high-altitude rescues, including on Broad Peak in 2021, and seven body recoveries, and dates his start to 1998 with a Korean women’s team on Gasherbrum II [[hj78]].</p>
</article>
<article class="person">
  <h3>Muhammad Ali Machulu</h3>
  <p class="aka">Also reported as Mohammad Khan · high-altitude climber</p>
  <dl class="stats">
    <div><dt>K2</dt><dd>2004, probably 28 July</dd></div>
    <div><dt>Gasherbrum II</dt><dd>Five summits, 1998 to 2021</dd></div>
    <div><dt>Career</dt><dd>About thirty years</dd></div>
  </dl>
  <p>Dawn’s 2006 report calls the second Machulu summiter Mohammad Khan; its 2014 list has no Mohammad Khan, but gives “Mohammad Ali and Shaheen Baig (K2 International Expedition, July 28, 2004)” [[dawn2006]] [[dawn2014]]. A 2021 climbing blog says “Muhammad and Hussain (Little Hussain) both from Machulo village” reached the summit in 2004, and credits this Muhammad with Gasherbrum II summits in 1998, 1999, 2007, 2013 and 2021, the recovery of the Austrian climber Markus Kronthaler’s body from Broad Peak in 2007, and two winter attempts on Nanga Parbat with Ali Sadpara [[everest2021]]. The <em>Himalayan Journal</em>’s Muhammad Ali Machulu also has five Gasherbrum II summits [[hj78]], and the Italian climber Simone Moro names a “Muhammad Khan, di Machulu” on a winter Nanga Parbat team [[moro]]. The evidence points to one man known by both names, but no source says so outright.</p>
  <p>Described by the <em>Journal</em> as a school planner, he argues that most of the money from Karakoram expeditions goes to Nepali guides and outfitters rather than to the Balti climbers who carry the loads [[hj78]].</p>
</article>
<article class="person">
  <h3>Ibrahim Rustam</h3>
  <p class="aka">Climber · co-founder of the climbing school</p>
  <dl class="stats">
    <div><dt>Everest</dt><dd>Pakistani expedition, 1995</dd></div>
    <div><dt>Summits</dt><dd>Gasherbrum II twice, Muztagh Ata</dd></div>
  </dl>
  <p>Born in Machulu, he joined a Pakistani expedition to Everest in 1995 and saw a climbing school in Kathmandu that inspired the one at home [[ffb2017]]. By 2006 he had summited Gasherbrum II twice and Muztagh Ata [[dawn2006]].</p>
</article>
</div>
</section>

<section>
<h2>The climbing school</h2>
<p>A climbing school was begun in Machulu in 1997 “on self-basis” by Ibrahim Rustam, Shamshair Ali, Akhon Ibrahim, Rustam Ali and others, and was later named after the Basque climber Félix Iñurrategi, who died on Gasherbrum II in 2000 [[ffb2017]] [[zehra]]. By 2006 it had about fifty graduates, trained by the Spanish instructor Tasio Alwaro among others [[dawn2006]]. Shamshair Ali, one of its founders, later coordinated the Felix Foundation from Machulu, “where I live”, as he wrote in 2010 [[schuh_talis]].</p>
<p>The Felix Foundation Baltistan, based in Machulu and supported from the Basque Country, grew out of that friendship. It has run teacher training, a women’s training centre opened in 2007, higher-education grants and a guest house [[ffbabout]] [[zehra]] [[ffb2017]]. In 2017 the Swiss Sherpa Foundation trained porters from the Hushe valley [[swisssherpa]].</p>
</section>
""",
 hero=("valley-view", "Looking down the long mountain valley from Machulu"), kind="Article")

# ---- visit
page("/visit/", "Visiting Machulu and the Machulo La K2 viewpoint trek | machulu.com",
 "How to reach Machulu from Skardu and Khaplu, and the Machulo La trek to a view of K2, Broad Peak, the Gasherbrums and Masherbrum, with altitudes as given by different sources.",
 "Visiting Machulu",
 "Machulu is reached by road from Khaplu, and it is the starting point of the Machulo La trek, sold as the easiest way to see K2.",
 """
<section class="plan" aria-labelledby="plan-h">
<h2 id="plan-h">Plan your trip</h2>
<div class="glance">
  <div><h3>When to go</h3><p>Apricot blossom in early April; the Machulo La trek June to September. Summer storms can bring flash floods and block the road [[kordan]] [[apricot_la]] [[trekkk]] [[icimod]]. <a href="#when">More</a></p></div>
  <div><h3>Getting there</h3><p>Fly Islamabad to Skardu (flights depend on weather), then about four hours by road via Khaplu [[apricot_la]] [[machulocompk]]. <a href="#getting-there">Route</a></p></div>
  <div><h3>Where to stay</h3><p>The Felix Foundation guest house in the village, or a hotel in Khaplu, 15&nbsp;km away [[ffb2017]] [[machulocompk]] [[apricot_day]].</p></div>
  <div><h3>What it costs</h3><p>Operators charge USD&nbsp;1,100–1,600 for a Machulo La package, and USD&nbsp;130–150 for a guided day in the village from Khaplu [[skardutrekkers]] [[apricot_la]] [[apricot_day]].</p></div>
  <div><h3>Permits and guides</h3><p>Disputed. Some sources say no permit is needed; others list a park fee and a licensed guide. <a href="#permits">What each source says</a></p></div>
  <div><h3>Money and signal</h3><p>No reliable source covers mobile coverage or card payments. One 2025 travel guide advises carrying cash and says mobile internet is limited [[realpk]].</p></div>
  <div><h3>Health</h3><p>A government Basic Health Unit is in the village; in 2023–24 a doctor attended two or three days a week [[osm_bhu]] [[lurralde]].</p></div>
  <div><h3>Respect</h3><p>Machulu is a Noorbakhshi Muslim village. A travel site says non-Muslims are not admitted inside the khanqah; ask before entering [[ffb2017]] [[visitin]].</p></div>
</div>
</section>

<section id="getting-there">
<h2>Getting there</h2>
<p>From Skardu, Machulu is about four hours by road [[machulocompk]]. The road to Khaplu takes three to four hours. From Khaplu the road crosses the Shyok at the Saling bridge into the Hushe valley, and Machulu is about 15&nbsp;km, or half an hour, further on [[apricot_day]] [[jasmine]] [[ffb2017]]. Some sources give about 10&nbsp;km. A 2017 travelogue describes reaching an upper part of the village on foot [[herald2017]].</p>
<p>Flights from Islamabad to Skardu are often cancelled in bad weather; operators then fall back on a long drive via Chilas [[apricot_la]]. Tour operators sell day trips from Khaplu for the apricot orchards and views [[apricot_day]]. The Felix Foundation runs a guest house in the village that takes visitors and trekkers [[ffb2017]] [[machulocompk]].</p>
</section>

<section>
<h2>A traditional first halt</h2>
<p>For trekkers heading up the Hushe valley, Machulu was for decades the first night’s stop. Guidebooks from 1982 to 1990 call it “the usual first stop” and describe a government rest house there as “your first night halt”, 27&nbsp;km below Hushe [[swift1982]] [[fodors1990]]. The 1987 Lonely Planet listed treks starting from the village, to the Ghandugurup valley and to Chumik Peak [[lp1987]]. Today the road continues past it. In 2025 the writer F.&nbsp;S. Aijazuddin put it this way: “The village of Machlu has more scenic vistas per square inch than the Vatican has churches” [[aijaz2025]].</p>
</section>

<section>
<h2>The Machulo La trek</h2>
<p>Above the village, the Machulo La pass and ridge give a view of K2, Broad Peak, the Gasherbrums, K6 and K7; Masherbrum comes into view by walking along the ridge to the southeast. Wikipedia also lists Nanga Parbat, which this site doubts [[wiki_mla]]. The route climbs through the village’s summer pastures [[apricot_la]] [[machulocompk]]. Machulo Treks &amp; Tours, a local operator, says its founders Shamshair Ali and Akhon Ibrahim explored the viewpoint in 1994 and first led visitors there in 1995 [[machulocompk]].</p>
<div class="tw"><table class="stack">
<thead><tr><th>Height given</th><th>Source</th></tr></thead>
<tbody>
<tr><td>4,300 m (a mapped pass point)</td><td>[[osm_pass]]</td></tr>
<tr><td>4,100 m and 5,200 m</td><td>[[trekkk]]</td></tr>
<tr><td>4,500 m (from a page that also routes the trek into Ladakh’s Nubra Valley, so unreliable)</td><td>[[pktraveler]]</td></tr>
<tr><td>4,700–4,800 m</td><td>[[machulocompk]]</td></tr>
<tr><td>About 5,000 m</td><td>[[wiki_mla]]</td></tr>
<tr><td>5,071 m</td><td>[[jasmine]]</td></tr>
<tr><td>4,900 m and 5,200 m</td><td>[[apricot_la]]</td></tr>
</tbody></table></div>
<p class="muted">No surveyed height has been published. OpenStreetMap and Wikipedia place the pass about 2.3&nbsp;km apart, and terrain data give about 4,300&nbsp;m at both points [[osm_pass]] [[wiki_mla]] [[srtm]]; the higher figures probably refer to the ridge-top viewpoint. GeoNames lists the pass as “Muchilu La” [[geonames]].</p>
</section>

<section id="how-long">
<h2>How long is the Machulo La trek?</h2>
<p>From Machulu to the viewpoint and back takes two to four days on foot, depending on the operator. Package tours from Islamabad run 9 to 12 days because they include the flight or drive to Skardu, the road to Machulu and spare days for weather [[apricot_la]] [[machulocompk]]. One operator’s itinerary:</p>
<div class="tw"><table class="stack">
<thead><tr><th>Day</th><th>Stage</th><th>Height given</th></tr></thead>
<tbody>
<tr><td>1</td><td>Machulu village to Camp&nbsp;I, Khadi Broq, about three hours</td><td>2,600&nbsp;m to 3,800&nbsp;m</td></tr>
<tr><td>2</td><td>Camp&nbsp;II, Qouli Brangsa</td><td>4,150&nbsp;m</td></tr>
<tr><td>3</td><td>Machulo La viewpoint</td><td>4,900–5,200&nbsp;m</td></tr>
<tr><td>4</td><td>Back down to Machulu, about six hours</td><td>2,600&nbsp;m</td></tr>
</tbody></table></div>
<p>The local operator Machulo Treks &amp; Tours does it in two days: up to one camp at Qoli Brangsa (about 4,300&nbsp;m), then the viewpoint (4,700–4,800&nbsp;m) and back, after a night in the Felix Foundation guest house in the village [[machulocompk]]. Apricot Tours rates the trek “moderate to difficult”, needing fitness and acclimatisation, and notes that its second camp lies close to where Machulu’s people keep their cattle in summer [[apricot_la]].</p>
</section>

<section id="when">
<h2>When to go</h2>
<p>Operators run the trek in summer, June to September, with scheduled departures from late June [[apricot_la]] [[trekkk]]. Village day tours are priced separately for winter, spring, summer and autumn [[apricot_day]]. The apricot blossom comes in early April: a 2026 photography tour scheduled “sunrise among apricot blossoms” in Machulu on 3 April [[kordan]]. Autumn turns the orchards gold and red [[machulocompk]].</p>
</section>

<section id="permits">
<h2>Permits and guides</h2>
<p>Sources disagree on permits. A Skardu operator describes Machulo La as an “open area” with no restricted-zone permit, and Dawn reported in 2026 that foreign tourists in open-zone areas do not need permits [[trekkk]] [[dawn2026]]. But Wikipedia places the pass inside Central Karakoram National Park, and the local operator Machulo Treks &amp; Tours lists a park permit in its package [[wiki_mla]] [[machulocompk]]. No official park map confirming this has been found. A park visitor guide of uncertain authorship says the “Hushe approach to Masherbrum” is in the core zone; that the permit itself is free, with a fee of about PKR&nbsp;2,000 per foreign trekker and half that for Pakistanis, paid at the Hushe checkpoint; and that solo trekking is not allowed there [[cknp2026]]. Dawn reported in February 2026 that trekking visas are issued only after permits are obtained through Pakistani tour operators [[dawn_visa2026]]. Apricot Tours lists a licensed guide as a “government requirement” and says paperwork in Skardu can take up to two days [[apricot_la]]. Rules change: confirm with a licensed operator or the Gilgit-Baltistan tourism department before you go.</p>
</section>

<section>
<h2>Seasons and hazards</h2>
<p>The road can be blocked by landslides above Machulu [[mock2002]]. The Machulo Nallah stream is prone to debris flows and flash floods in summer, recorded in 2002, 2008, 2011, 2012 and 2022 [[icimod]] [[undp]]. Check local conditions before travelling in the monsoon months.</p>
</section>
""",
 hero=("harvest-path-peaks", "A path between harvested fields beneath the Karakoram peaks in Machulu"), kind="Article",
 schema=[{"@type": "TouristAttraction", "@id": SITE + "/visit/#machulo-la", "name": "Machulo La",
   "alternateName": ["Machulu La", "Machulo La K2 viewpoint", "K2 viewpoint (Machulo La)"],
   "description": "Pass and ridge above Machulu village, reached on a 2–4 day trek, with a view of K2, Broad Peak, the Gasherbrums, K6 and K7, and of Masherbrum from further along the ridge.",
   "geo": {"@type": "GeoCoordinates", "latitude": 35.2712, "longitude": 76.3440},
   "containedInPlace": {"@id": SITE + "/#machulu"},
   "sameAs": ["https://en.wikipedia.org/wiki/Machulo_La", "https://www.openstreetmap.org/node/9772909018"],
   "touristType": "Trekkers", "url": SITE + "/visit/"}])

# ---- today
page("/today/", "Life in Machulu today: water, power, schools, health and hazards | machulu.com",
 "Machulu village today, with sources: where it sits on the Hushe, its orchards, water and glacier grafting, power supply, schools, health unit, community groups, wildlife and natural hazards.",
 "Life today",
 "What recent research and news say about daily life in Machulu: land and water, power, schools and health, and the hazards the village lives with.",
 """
<section>
<h2>Land and orchards</h2>
<p>Machulu stands on the right (west) bank of the lower Hushe, at about 35.242°&nbsp;N, 76.398°&nbsp;E [[osm_village]] [[gaz1890]] [[swift1990]]. Talis lies about a kilometre to the north [[schuh_talis]], and the mouth of the Saltoro valley is across the river [[lp1993]]. Machulu is one of the warmer, southern villages of the valley, where apricot orchards dominate, “along with many other fruit trees such as apple and cherry trees” [[lurralde]].</p>
</section>

<section>
<h2>Water</h2>
<p>A new irrigation pipe system has improved the fields, but in 2023–24 running water still did not reach homes: women carried glacier-fed water in jerrycans [[lurralde]]. In summer 2023, NPR found villagers sharing stream water on a rota [[npr2023]].</p>
<p>Machulu is also a site of glacier grafting, an old Balti practice of “planting” ice to store water. In 2018 a University of Baltistan team used drones to study a planted glacier in the village [[pt_graft2018]], and in 2023 UNDP’s Baltistan coordinator, Rashid Ahmed, said grafting is carried out “with UNDP support” every year in Machulo, Chanda, Kwardu and Hussainabad [[pt_graft2023]]. NPR’s 2023 report, which featured grafting in Chunda, found Machulo’s villagers still rationing stream water; one elder hoped to try building an ice stupa that autumn [[npr2023]]. No independent study has yet confirmed how well grafting works in Machulu.</p>
</section>

<section>
<h2>Power</h2>
<p>In July 2018 residents of Saling and Machulo blocked the road over long power cuts [[pt_power1]]. Local reports then described the Balegon power house, its machines “dilapidated”, as the only supply for the whole union council of Machulo, which they put at more than 10,000 people [[pt_power2]]. A 2024 study names a hydroelectric station at Marzigon as the source, with frequent outages [[lurralde]]; the two may be the same plant.</p>
</section>

<section>
<h2>Schools and health</h2>
<p>Planning-department data on OpenStreetMap lists a Boys High School Machulo (school ID 63015, start date 1980) and a Government Model School in Khadi [[osm_school]] [[whatschool]]. The village school traces back to the primary school founded by Ali Musa in the 1950s [[pt2016]]. The provincial development programme funds the upgrade of the middle school to a high school (approved 2019) and of High School Machulu to a higher secondary school (approved 2022) [[adp2425]]; these may be different schools, and the dates do not yet fit together. The high school teaches girls as well as boys for the matriculation exams [[pt_edu2018]]. Four Machulu schools took part in a five-year, Australian-funded school-improvement project of the Aga Khan Foundation and Aga Khan University, which reported its results in 2015 [[pt2015]]. In January 2018 the union council’s education committee and parents protested that the high school had not arranged winter tuition for its grade 9 and 10 pupils [[pt_edu2018]]. Teachers from Munawar Public School Machulo took part in the Felix Foundation’s training [[ffb2017]]. In 2023 a US charity, Iqra Fund, began a partnership with a government school in Machulu [[mtoutlaw]].</p>
<p>The village has a government Basic Health Unit [[osm_bhu]]. In 2023–24 a doctor attended two or three times a week, and there is no hospital in the valley. One interviewee credited ultrasound machines, introduced around 2018–19, with ending child and maternal deaths; that is a personal account, not audited data [[lurralde]]. A small dispensary at “Khari Machulu” is proposed but not yet approved [[adp2425]].</p>
</section>

<section>
<h2>Public works</h2>
<p>The Gilgit-Baltistan government’s annual development programmes name Machulu, under four spellings, in at least ten schemes [[adp2425]]:</p>
<div class="tw"><table class="stack">
<thead><tr><th>Scheme</th><th>Status in the 2024–25 programme</th></tr></thead>
<tbody>
<tr><td>140&nbsp;m concrete bridge over the Hushe River, Machulu to Haldi</td><td>Approved October 2018, Rs&nbsp;319.1&nbsp;m; Rs&nbsp;318.9&nbsp;m spent by June 2024</td></tr>
<tr><td>Middle school upgraded to high school</td><td>Approved February 2019</td></tr>
<tr><td>High School Machulu upgraded to higher secondary</td><td>Approved November 2022, Rs&nbsp;20&nbsp;m; Rs&nbsp;7&nbsp;m spent</td></tr>
<tr><td>Women’s vocational centre at Macholo</td><td>Approved May 2023, shared with five other villages</td></tr>
<tr><td>Flood protection bund for Talis, Machulu, Balegon and other villages</td><td>Approved October 2022, Rs&nbsp;17&nbsp;m; Rs&nbsp;6.5&nbsp;m spent</td></tr>
<tr><td>Irrigation channel from Machulu through Khaney towards Balegon, and its feasibility study</td><td>Proposed, not yet approved</td></tr>
<tr><td>Dispensary at Khari Machulu</td><td>Proposed, not yet approved</td></tr>
<tr><td>Link road “Macholu Lah and Ghursay”</td><td>Approved September 2016</td></tr>
<tr><td>Tehsil offices at Macholo-Talis</td><td>Listed under Constituency 24 by the Chief Minister’s directive</td></tr>
</tbody></table></div>
<p class="muted">A further scheme builds 3&nbsp;km of road from the Saling bridge to Macholo [[adp2324]]. What “Macholu Lah” refers to, and whether a tehsil has been created at Machulu, are not yet known.</p>
</section>

<section>
<h2>Community</h2>
<p>The Felix Foundation Baltistan, a local partner of Basque supporters, runs a teacher-training centre in the village, the Professional Development Center Machulo, which hosted an eleven-day course for 24 teachers from ten schools in 2017, and a guest house [[ffb2017]]. The Basque Baltistan Fundazioa began women’s committees in 2006 and created the Machulo Women’s Training Centre from a 2007 project; by 2014 there were centres in eight valley villages, and its local partner ran free buses for students [[zehra]].</p>
<p>A village welfare association, Anjuman Falah o Behbood Machulo, has had Facho Sharif Khan as its general secretary since 2021 [[fst]]. Students from the village in Islamabad organise as the Mashabrum Student Community (Machulo), which ran a clean-up hike in 2018 [[pt_msc2018]].</p>
</section>

<section>
<h2>Hazards</h2>
<p>Machulu’s recorded disasters come from its own stream, not from glacial lakes: debris flows and flash floods on the Machulo Nallah in 2002, 2008, 2011 and 2012, and a flood in July 2022 [[icimod]] [[undp]]. Mapped glaciers in the valley lie well to the north, and the UNDP glacial-lake project lists the 2022 event outside its monitored valleys [[osm_glacier]] [[undp]]. Researchers were told that the valley’s western slope, where most villages and the road stand, is the most unstable [[lurralde]], and the road can be blocked by landslides above Machulu [[mock2002]]. On 7 August 2010 a mudflow in neighbouring Talis killed fifteen people and destroyed more than fifty houses [[schuh_talis]]. In summer 2025 floods collapsed the Haldi bridge across the river; a local damage report did not name Machulu [[wwf2025]] [[pt_flood2025]].</p>
</section>

<section>
<h2>Wildlife</h2>
<p>The Hushe valley’s community-controlled hunting area counted 435 Himalayan ibex in the 2023–24 survey, the most of any such area in Ghanche [[gbfwp2024]]. No source yet places Machulu’s own pastures inside a particular conservation area.</p>
</section>
""",
 hero=("terraced-fields-orchard", "Terraced fields at harvest edged with fruit trees, Machulu"), kind="Article")

# ---- photos
PHOTOS = [
 ("mosque-beneath-peaks","Khanqah-e-Mualla beneath the peaks","Khanqah-e-Mualla in Machulu with its carved wooden tower, beneath the Karakoram peaks",1200,800,"wide","khanqah"),
 ("harvest-path-peaks","A path between the harvested fields","A path between harvested fields and fruit trees beneath jagged Karakoram peaks, Machulu",1200,800,"",""),
 ("village-among-poplars","Houses among the poplars","Flat-roofed houses among poplar and fruit trees, Machulu",1200,800,"",""),
 ("flat-rooftops","Flat earthen rooftops","Flat earthen rooftops of village houses seen from above, Machulu",1200,800,"",""),
 ("terraced-fields-orchard","Terraced fields at harvest","Terraced fields at harvest edged with fruit trees, Machulu",1200,800,"",""),
 ("working-the-terraces","Working the terraces","A person working the terraced fields in summer, Machulu",1200,800,"",""),
 ("village-below-peaks","The village below the peaks","Houses and poplars below snow-dusted peaks, Machulu",800,1200,"tall",""),
 ("covered-lane","A covered lane","A narrow covered lane between dry-stone houses, roofed with timber beams, Machulu",800,1200,"tall",""),
 ("wooden-gallery","A carved wooden gallery","A carved wooden gallery laid with prayer rugs, open to the valley, Machulu",1200,800,"",""),
 ("hillside-mosque","A small mosque on the hillside","A small whitewashed mosque with a little tower on a rocky hillside, Machulu",1200,800,"",""),
 ("house-red-balcony","A house with a red balcony","A two-storey stone house with a red wooden balcony, Machulu",1200,800,"",""),
 ("stone-timber-house","A house of stone and timber","A house built of stone and timber with wooden window frames, Machulu",1200,800,"",""),
 ("river-valley","The river valley below","A wide braided river valley between bare mountains, seen from Machulu",1200,800,"wide",""),
 ("lamb","A lamb","Close-up of a brown and white lamb, Machulu",1200,800,"",""),
 ("calf","A calf in its stall","A young calf looking up from its stall, Machulu",800,1200,"",""),
 ("green-valley-slopes","Green slopes beneath bare mountains","Green poplars and fields on slopes beneath bare mountains, Machulu",1200,800,"",""),
 ("valley-view","Looking down the valley","Looking down a long mountain valley under cloud, Machulu",1200,800,"",""),
 ("river-and-orchards","Orchards along the river","Orchards and green fields along a broad river, Machulu",1200,800,"",""),
 ("mountain-and-river","A mountain spur above the river plain","A rocky mountain spur above the river plain, Machulu",1200,800,"",""),
 ("enayatullah-machlovi-school-opening-machulu","Enayatullah Machlovi at the grand opening of his school, July 2017","Enayatullah Machlovi at the grand opening of his school in Machulu, with students and families gathered under a vine-covered pergola, July 2017",1200,900,"wide",""),
 ("enayatullah-machlovi-machulu","Enayatullah Machlovi","Enayatullah Machlovi on a hillside above the river valley in Machulu, 2017",1200,800,"",""),
 ("husam-machlovi-machulu","Husam Machlovi","Husam Machlovi on a ridge above the river valley in Machulu, 2017",1200,800,"",""),
]
HUSAM = '<a href="https://husammachlovi.com/">Husam Machlovi</a>'
figs = []
for n, cap, alt, w, h, cls, anchor in PHOTOS:
    idattr = f' id="{anchor}"' if anchor else ""
    c = f' class="{cls}"' if cls else ""
    figs.append(f'<figure{c}{idattr}><a class="zoom" href="/photos/{n}-2000.webp">{pic(n, alt, w, h)}</a><figcaption>{html.escape(cap).replace("Husam Machlovi", HUSAM)}</figcaption></figure>')
page("/photos/", "Photos of Machulu, Ghanche, Gilgit-Baltistan (2017) | machulu.com",
 "Photographs of Machulu village in Ghanche, Gilgit-Baltistan, taken by Husam Machlovi in July 2017: Khanqah-e-Mualla, terraced fields, houses, lanes, valleys and family.",
 "Photos",
 'Machulu in July 2017, photographed by <a href="https://husammachlovi.com/">Husam Machlovi</a>. Free to reuse with credit, under <a href="#reuse">CC BY 4.0</a>.',
 '<section><div class="gallery">' + "\n".join(figs) + '''</div><p class="muted" id="reuse">All photos on this site were taken by <a href="https://husammachlovi.com/">Husam Machlovi</a> in Machulu in July 2017 [[photos]]. You are free to reuse them, including commercially, under a <a href="https://creativecommons.org/licenses/by/4.0/" rel="license">Creative Commons Attribution 4.0 (CC BY 4.0)</a> licence, as long as you credit “Photo: Husam Machlovi / machulu.com”. Click any photo for a larger version.</p></section>
<section><h2>More images elsewhere</h2><ul>
<li>Freely licensed photos of Machulu on Wikimedia Commons [[commons_cat]].</li>
<li>“Shyok Valley from Machilu”, an illustration in Captain Adair’s <em>A Summer in High Asia</em> (1899), out of copyright [[adair]].</li>
</ul><p class="muted">Have older photos of Machulu? <a href="/about/">Please share them</a>.</p></section>''',
 hero=None, kind="CollectionPage",
 schema=[{"@type": "Person", "@id": "https://machlovi.com/#husam", "name": "Husam Machlovi", "url": "https://husammachlovi.com/", "sameAs": ["https://husammachlovi.com/"]}] +
        [{"@type": "ImageObject", "contentUrl": SITE + f"/photos/{n}-2000.webp", "thumbnailUrl": SITE + f"/photos/{n}-700.webp", "name": cap, "description": alt,
          "creator": {"@id": "https://machlovi.com/#husam"}, "copyrightHolder": {"@id": "https://machlovi.com/#husam"},
          "creditText": "Photo: Husam Machlovi / machulu.com", "copyrightNotice": "© 2017 Husam Machlovi, CC BY 4.0", "license": "https://creativecommons.org/licenses/by/4.0/", "acquireLicensePage": SITE + "/photos/#reuse", "dateCreated": "2017-07",
          "contentLocation": {"@id": SITE + "/#machulu"}} for n, cap, alt, *_ in PHOTOS])

# ---- faq
FAQ = [
 ("where", "Where is Machulu?",
  "Machulu is a village in the lower Hushe valley of Ghanche District, Gilgit-Baltistan, Pakistan, at about 35.242° N, 76.398° E. It sits on the right (west) bank of the Hushe River, about 15&nbsp;km by road from Khaplu, the district headquarters [[osm_village]] [[gaz1890]] [[apricot_day]]."),
 ("spelling", "Are Machlu, Machulo and Machulu the same place?",
  "Yes. The same village is written Machulu, Machulo, Machlu, Machollo and Machalu in English, Machilu in colonial records and مچلو in Urdu. Dawn uses Machlu, and its Urdu service writes مچلو; Pakistan’s archaeology department and OpenStreetMap use Machulo [[dawn2015]] [[dawnnews_urdu]] [[doam]] [[osm_village]] [[gaz1890]]. This site uses Machulu, as Thomson did in 1847. It is not Machil (Machhal) valley in Kupwara, Indian-administered Kashmir, nor the village of Machulo in Kachin State, Myanmar."),
 ("valley", "Is Machulu a valley?",
  "Machulu is a village, but it lies in its own side valley, cut by the Machulo Nallah stream where it meets the Hushe River. Travel sites call this the “Machlu valley” or “Machulo valley”. It covers about 32.5&nbsp;km² and is part of the larger Hushe valley [[icimod]] [[lurralde]] [[apricot_day]]."),
 ("getting", "How do I get to Machulu from Skardu?",
  "By road, in about four hours. Drive from Skardu to Khaplu (three to four hours), cross the Shyok River at the Saling bridge into the Hushe valley, and continue about 15&nbsp;km, or half an hour, to Machulu [[machulocompk]] [[apricot_day]] [[ffb2017]]. Skardu has flights from Islamabad. <a href=\"/visit/\">Visiting Machulu</a>."),
 ("altitude", "What is the altitude of Machulu?",
  "About 2,600&nbsp;m (8,600&nbsp;ft) above sea level. The 1890 Gazetteer of Kashmir and Ladak gives 8,600&nbsp;ft, a tour operator gives 2,600&nbsp;m, and satellite terrain data give 2,637&nbsp;m at the village centre [[gaz1890]] [[apricot_la]] [[srtm]]. Fields and houses climb the slope above that."),
 ("k2", "Can you see K2 from Machulu?",
  "Not from the village itself. K2 is seen from Machulo La, the pass and ridge above Machulu, two to four days’ walk up and back. From there trekkers see K2, Broad Peak, the Gasherbrums, K6 and K7, and Masherbrum from further along the ridge. From the village you can see Masherbrum and the Haldi Cones [[wiki_mla]] [[apricot_la]] [[apricot_day]]."),
 ("trek", "How long and how hard is the Machulo La trek?",
  "Two to four days on foot from Machulu, or 9 to 12 days as a package from Islamabad. Camps are at Khadi Broq (about 3,800&nbsp;m) and Qouli Brangsa (4,150–4,300&nbsp;m). Terrain data put the mapped pass at about 4,300&nbsp;m; operators quote 4,100 to 5,200&nbsp;m for the pass or viewpoint. Packages cost about USD&nbsp;1,100–1,600. One operator rates it “moderate to difficult” and acclimatisation matters [[apricot_la]] [[machulocompk]] [[srtm]] [[trekkk]] [[skardutrekkers]]. <a href=\"/visit/#how-long\">Day by day</a>."),
 ("when", "When is the best time to visit Machulu?",
  "For the Machulo La trek, summer: operators run it from June to September, with departures from late June. For the village, the apricot blossom comes in early April and autumn turns the orchards gold and red [[kordan]]. Summer, the monsoon season, also brings a risk of flash floods and debris flows on the Machulo Nallah, and landslides can block the road [[apricot_la]] [[trekkk]] [[machulocompk]] [[icimod]] [[mock2002]]."),
 ("permit", "Do you need a permit to trek Machulo La?",
  "Sources disagree. A Skardu operator calls Machulo La an “open area” with no restricted-zone permit, and Dawn reported in 2026 that foreigners need no permit in open-zone areas. But Wikipedia places the pass inside Central Karakoram National Park, though no official map confirms it. A park visitor guide says the permit is free and the core-zone fee is about PKR&nbsp;2,000 per foreign trekker (half for Pakistanis), and operators include a park permit and a licensed guide in their packages. Confirm with a licensed operator or the Gilgit-Baltistan tourism department [[trekkk]] [[dawn2026]] [[wiki_mla]] [[cknp2026]] [[machulocompk]] [[apricot_la]]."),
 ("stay", "Where can you stay in Machulu?",
  "The Felix Foundation runs a guest house in the village, the usual base for visitors and Machulo La trekkers. Many visitors stay in Khaplu, 15&nbsp;km away, and come for the day [[ffb2017]] [[machulocompk]] [[apricot_day]]. <a href=\"/visit/\">Plan your trip</a>."),
 ("known", "What is Machulu known for?",
  "Apricot orchards, dried apricots and apricot-kernel oil; the 19th-century Khanqah-e-Mualla; its mountaineers and porters, including some of the first Balti climbers to summit K2 (2004); and the Machulo La trek to a view of K2 [[lurralde]] [[doam]] [[dawn2006]] [[wiki_mla]]."),
 ("people", "What language do people speak in Machulu, and what is their religion?",
  "Balti, a Tibetic language. Like the rest of the Hushe valley, the village follows the Noorbakhshi tradition of Islam, and its religious centre is the Khanqah-e-Mualla [[ffb2017]] [[noorb2018]]."),
 ("population", "What is the population of Machulu?",
  "The last published counts are 1,119 people at the census of about 1951 and 1,255 in about 1961. Recent informal estimates put it at 4,000 to 5,000, making it the largest village in the Hushe valley. No recent census figure for the village has been published; Ghanche District had 157,822 people in 2023 [[schuh]] [[lurralde]] [[frogs]] [[gbglance]]."),
 ("khanqah", "What is the Khanqah-e-Mualla in Machulu?",
  "A 19th-century Noorbakhshi khanqah (a prayer and gathering hall) of stone and timber at the centre of the old village. Pakistan’s Department of Archaeology &amp; Museums lists it as site 8198 [[doam]]. <a href=\"/khanqah-e-mualla/\">Read more</a>."),
 ("climbers", "Have climbers from Machulu summited K2?",
  "Yes. Muhammad Hussain, known as “Little Hussain”, reached the summit on 27 July 2004 with a Chinese expedition; Dawn’s list of Pakistani summiters and his own account agree. Dawn reported in 2006 that a second Machulu man, Mohammad Khan, also summited, among the first Balti climbers to do so. He is probably the Mohammad Ali on Dawn’s 2014 list (28 July 2004), but no source says so outright. The village has had a climbing school since 1997 [[dawn2014]] [[pt_hussain2019]] [[dawn2006]] [[everest2021]] [[ffb2017]]. <a href=\"/mountaineering/\">Machulu’s climbers</a>."),
 ("hazards", "Is Machulu prone to floods?",
  "Yes, in summer. The Machulo Nallah has had debris flows and flash floods in 2002, 2008, 2011, 2012 and 2022. A 2010 mudflow killed fifteen people in neighbouring Talis, and 2025 floods collapsed the Haldi bridge across the river [[icimod]] [[undp]] [[schuh_talis]] [[wwf2025]]. <a href=\"/today/\">Life in Machulu today</a>."),
 ("machlovi", "What does the surname Machlovi mean?",
  "“From Machulu”. Machlovi is a family name taken from the village. The family’s story is on <a href=\"https://machlovi.com/\">machlovi.com</a> [[family]]."),
]
def _plain(s):
    s = re.sub(r"\s*\[\[\w+\]\]", "", s)
    s = re.sub(r"\s*<a [^>]*>[^<]*</a>\.?", "", s)
    s = re.sub(r"<[^>]+>", "", s)
    return html.unescape(s.replace("&nbsp;", " ")).strip()
page("/faq/", "Machulu FAQ: where it is, altitude, getting there, K2 view | machulu.com",
 "Short, sourced answers to common questions about Machulu (Machulo, Machlu): location, spellings, altitude, how to get there from Skardu, the Machulo La K2 viewpoint trek, permits, population and more.",
 "Questions about Machulu",
 "Short answers to the questions people most often ask about Machulu, each with its sources. The other pages go into more detail.",
 '<nav class="toc" aria-label="Questions"><ol>' + "".join(f'<li><a href="#{i}">{html.escape(q)}</a></li>' for i, q, a in FAQ) + "</ol></nav>\n"
 + "\n".join(f'<section id="{i}">\n<h2>{html.escape(q)}</h2>\n<p>{a}</p>\n</section>' for i, q, a in FAQ),
 hero=("terraced-fields-orchard", "Terraced fields at harvest edged with fruit trees, Machulu"),
 kind="FAQPage",
 schema=[])
PAGES[-1]["faq"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": _plain(a)}} for i, q, a in FAQ]

# ---- about
page("/about/", "About machulu.com | Machulu’s community and heritage site",
 "machulu.com is a community and heritage site about Machulu village, kept by the Machlovi family. How facts are sourced, and how to contribute history, photos or corrections.",
 "About this site",
 "machulu.com gathers what is known about Machulu, with a numbered source on each fact, and invites the village’s people to add what only they know.",
 """
<section>
<h2>Who keeps it</h2>
<p>The site is kept by the Machlovi family. The family name was created by Enayatullah Machlovi and means “from Machulu”; the story of the name is at <a href="https://machlovi.com/">machlovi.com</a> [[family]]. Photos on this site were taken by <a href="https://husammachlovi.com/">Husam Machlovi</a> in July 2017. They are free to reuse under <a href="https://creativecommons.org/licenses/by/4.0/" rel="license">CC BY 4.0</a>, with the credit “Photo: Husam Machlovi / machulu.com” (<a href="/photos/#reuse">details</a>).</p>
</section>
<section>
<h2>How facts are sourced</h2>
<p>Facts on the site’s pages carry numbered links to their sources; the <a href="/sources/">sources page</a> is a longer research catalog and marks the few points it could not source. Official records, academic work and historical texts are preferred; travel sites and Wikipedia are used only where nothing better exists, and are marked as such on the <a href="/sources/">sources page</a>. Where sources disagree, both versions are given. Information that comes from the family is labelled as family-provided.</p>
</section>
<section>
<h2>Contribute</h2>
<p>Much of Machulu’s history is held in families, not archives: the founding of the khanqah, the muhallahs and their names, old photos and documents, the lives of teachers, scholars and climbers. If you can add to it or correct it, please get in touch through <a href="https://husammachlovi.com/">husammachlovi.com</a>.</p>
</section>
""", kind="AboutPage")

# ---- sources (the full catalog, from _src/sources.md)
import sys
sys.path.insert(0, os.path.join(ROOT, "_src", "_vendor"))
import markdown
_md = open(os.path.join(ROOT, "_src", "sources.md")).read()
_intro, _rest = _md.split("\n\n", 1)
_html = markdown.markdown(_rest, extensions=["tables", "sane_lists"])
TAGS = {"OFF": "Government record", "ACAD": "Academic or historical primary text", "MEDIA": "News outlet or journal",
        "NGO": "NGO's own material", "TOUR": "Tour operator or travel site", "UGC": "User-generated: Wikipedia, maps, blogs, video"}
_html = re.sub(r"(?:(?<=\()|(?<=, )|(?<=; )|(?<=<td>)|(?<=g>)|(?<=\+ ))(OFF|ACAD|MEDIA|NGO|TOUR|UGC)\b(?=[),;<\s])(?![^<]*>)",
               lambda m: f'<abbr class="tag t-{m.group(1).lower()}" title="{TAGS[m.group(1)]}">{m.group(1)}</abbr>', _html)
_html = _html.replace("<table>", '<div class="tw"><table class="stack">').replace("</table>", "</table></div>")
_html = re.sub(r'<a href="(https?://[^"]+)">', r'<a href="\1" rel="noopener">', _html)
_toc = []
def _h2(m):
    t = re.sub("<[^>]+>", "", m.group(1)); slug = re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:40].strip("-")
    _toc.append((slug, t.split(":")[0]))
    return f'</section><section id="{slug}"><h2>{m.group(1)}</h2>'
_html = re.sub(r"<h2>(.*?)</h2>", _h2, _html)
_html = _html.replace("</section>", "", 1) + "</section>"
_key = '<div class="key">' + "".join(f'<span><abbr class="tag t-{k.lower()}">{k}</abbr> {v}</span>' for k, v in TAGS.items()) + "</div>"
_html = _html.replace('</section><section id="five', '<p class="muted">Reliability ratings used below:</p>' + _key + '</section><section id="five', 1)
_toc_html = '<nav class="toc" aria-label="On this page"><b>On this page</b><ol>' + "".join(f'<li><a href="#{a}">{html.escape(t)}</a></li>' for a, t in _toc) + "</ol></nav>"
page("/sources/", "Machulu sources: what the public record says | machulu.com",
 "Every publicly documented fact about Machulu, Ghanche, Gilgit-Baltistan, with its source and a reliability rating, contradictions flagged, open questions, and errors that circulate online.",
 "Sources",
 markdown.markdown(_intro)[3:-4],
 _toc_html + _html, kind="CollectionPage")

# ---------------------------------------------------------------- render
CSS_VER = "6"
def render(p):
    used = []  # one note per distinct cluster of sources
    def cite(m):
        keys = tuple(dict.fromkeys(re.findall(r"\[\[(\w+)\]\]", m.group(0))))
        if keys not in used: used.append(keys)
        n = used.index(keys) + 1
        lab = f"Source {n}" if len(keys) == 1 else f"Sources, note {n}"
        return f'<sup class="ref"><a href="#ref-{n}" aria-label="{lab}">{n}</a></sup>'
    body = re.sub(r"\s+\[\[", "[[", p["body"])
    body = re.sub(r"(?:\[\[\w+\]\]\s*)*\[\[\w+\]\]", cite, body)
    refs = "".join(f'<li id="ref-{i+1}">' + "; ".join(f'<a href="{html.escape(S[k][1])}" rel="noopener">{html.escape(S[k][0])}</a>' for k in ks) + "</li>" for i, ks in enumerate(used))
    refs_html = f'<section class="refs"><h2>Sources</h2><ol>{refs}</ol></section>' if used else ""

    url = SITE + p["path"]
    hero_html, og_img = "", SITE + "/photos/village-among-poplars.jpg"
    if p["hero"]:
        n, alt = p["hero"]
        hero_html = f'<div class="hero-image">{pic(n, alt, lazy=False)}' + f'<p class="photo-credit">Photo: <a href="https://husammachlovi.com/">Husam Machlovi</a> · <a href="/photos/#reuse">CC BY 4.0</a></p>' + '</div>'
        og_img = SITE + f"/photos/{n}-1200.webp"
        if n in ("village-among-poplars", "mosque-beneath-peaks", "harvest-path-peaks"):
            og_img = SITE + f"/photos/{n}.jpg"

    cover = p["path"] == "/"
    if cover:
        n, alt = p["hero"]
        hero_html = ""
        img = pic(n, alt, lazy=False).replace('sizes="(max-width: 760px) 100vw, 760px"', 'sizes="100vw"').replace(f'/photos/{n}-2000.webp 2000w"', f'/photos/{n}-2000.webp 2000w, /photos/{n}-2800.webp 2800w"')
        cover_html = (f'<div class="cover">{img}' + f'<p class="photo-credit">Photo: <a href="https://husammachlovi.com/">Husam Machlovi</a> · <a href="/photos/#reuse">CC BY 4.0</a></p>' +
                      f'<div class="cover-text"><h1>{html.escape(p["h1"])}</h1><p class="lede">{p["lede"]}</p></div></div>')
    else:
        cover_html = ""
    nav = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h == p["path"] else ""}>{t}</a>' for h, t in NAV)

    graph = [{"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "machulu.com", "inLanguage": "en",
              "publisher": {"@id": "https://machlovi.com/#website"}},
             {"@type": p["kind"] if p["kind"] != "Article" else "WebPage", "@id": url + "#webpage", "url": url, "name": p["title"],
              "description": p["desc"], "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#machulu"},
              "dateModified": UPDATED, "inLanguage": "en"}]
    if p.get("faq"): graph[1]["mainEntity"] = p["faq"]
    if p["path"] == "/":
        graph.append({"@type": "Place", "@id": SITE + "/#machulu", "name": "Machulu",
            "alternateName": ["Machulo", "Machlu", "Machalu", "Machilu", "Machollo", "Machlu valley", "Machulo valley", "مچلو"], "url": SITE + "/",
            "description": "A Balti village in the lower Hushe valley, Ghanche District, Gilgit-Baltistan, Pakistan, about 15 km from Khaplu.",
            "address": {"@type": "PostalAddress", "addressLocality": "Machulu", "addressRegion": "Gilgit-Baltistan", "addressCountry": "PK"},
            "geo": {"@type": "GeoCoordinates", "latitude": 35.2421, "longitude": 76.3983, "elevation": "2637 m"},
            "hasMap": "https://www.openstreetmap.org/node/13300730356",
            "containedInPlace": [{"@type": "AdministrativeArea", "name": "Ghanche District", "sameAs": "https://en.wikipedia.org/wiki/Ghanche_District"},
                {"@type": "Place", "name": "Hushe Valley", "sameAs": "https://en.wikipedia.org/wiki/Hushe_Valley"}],
            "containsPlace": [{"@id": SITE + "/khanqah-e-mualla/#khanqah"}, {"@id": SITE + "/visit/#machulo-la"}],
            "touristType": ["Trekkers", "Heritage travellers"],
            "sameAs": ["https://machlovi.com/#machulu"],
            "image": SITE + "/photos/village-among-poplars.jpg"})
    else:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Machulu", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": p["h1"], "item": url}]})
    graph += p["schema"]
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)

    crumbs = "" if p["path"] == "/" else f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Machulu</a> &rsaquo; <span aria-current="page">{html.escape(p["h1"])}</span></nav>'
    intro_html = "" if cover else (f'<div class="intro">{crumbs}<h1>{html.escape(p["h1"])}</h1><p class="lede">{p["lede"]}</p></div>')
    lb = LIGHTBOX if 'class="zoom"' in body else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>{html.escape(p["title"])}</title>
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="description" content="{html.escape(p["desc"])}" />
  <link rel="canonical" href="{url}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <meta name="theme-color" content="#f4f1ea" />
  <link rel="icon" href="/favicon.svg" type="image/svg+xml" />
  <link rel="apple-touch-icon" href="/apple-touch-icon.png" />
  <meta property="og:type" content="{"article" if p["kind"] == "Article" else "website"}" />
  <meta property="og:site_name" content="machulu.com" />
  <meta property="og:url" content="{url}" />
  <meta property="og:title" content="{html.escape(p["title"])}" />
  <meta property="og:description" content="{html.escape(p["desc"])}" />
  <meta property="og:image" content="{og_img}" />
  <meta name="twitter:card" content="summary_large_image" />
  <script type="application/ld+json">
{ld}
  </script>
  <script>try{{if(localStorage.getItem("machlovi-theme")==="dark")document.documentElement.setAttribute("data-theme","dark")}}catch(e){{}}</script>
  <link rel="stylesheet" href="/styles.css?v={CSS_VER}" />
</head>
<body>
  <a class="skip" href="#content">Skip to content</a>
  <header class="site">
    <div class="bar">
      <a class="brand" href="/"{" aria-current=\"page\"" if p["path"] == "/" else ""}>machulu<span>.com</span></a>
      <button id="theme-toggle" type="button" aria-label="Switch to dark theme">
        <svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>
        <svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
      </button>
    </div>
    <nav class="sitenav" aria-label="Site">{nav}</nav>
  </header>
  {cover_html}
  <main id="content"{' class="has-cover"' if cover else ''}>
    {hero_html}
    {intro_html}
    {body}
    {refs_html}
  </main>
  <footer class="site">
    <div>machulu.com: Machulu’s community and heritage site, kept by the Machlovi family. Updated {UPDATED}.</div>
    <nav class="footnav" aria-label="More">{" ".join(f'<a href="{h}">{t}</a>' for h, t in FOOTNAV)} <a href="https://machlovi.com/">The Machlovi name</a></nav>
  </footer>
{lb}
  <script>
  {{
    const root=document.documentElement, btn=document.getElementById("theme-toggle");
    const apply=t=>{{const d=t==="dark";d?root.setAttribute("data-theme","dark"):root.removeAttribute("data-theme");btn.setAttribute("aria-label",d?"Switch to light theme":"Switch to dark theme");try{{localStorage.setItem("machlovi-theme",t)}}catch(e){{}}}};
    let saved="light";try{{saved=localStorage.getItem("machlovi-theme")||"light"}}catch(e){{}}
    apply(saved);
    btn.addEventListener("click",()=>apply(root.getAttribute("data-theme")==="dark"?"light":"dark"));
  }}
  </script>
</body>
</html>
"""

LIGHTBOX = """  <dialog class="lightbox" aria-label="Photo viewer">
    <button type="button" class="lb-close" aria-label="Close">&times;</button>
    <button type="button" class="lb-prev" aria-label="Previous photo">&lsaquo;</button>
    <figure><img alt="" /><figcaption></figcaption></figure>
    <button type="button" class="lb-next" aria-label="Next photo">&rsaquo;</button>
  </dialog>
  <script>
  {
    const links=[...document.querySelectorAll(".gallery a.zoom")], dlg=document.querySelector(".lightbox");
    if(links.length&&dlg&&dlg.showModal){
      const img=dlg.querySelector("img"), cap=dlg.querySelector("figcaption"); let i=0;
      const show=n=>{i=(n+links.length)%links.length;const a=links[i];img.src=a.href;img.alt=a.querySelector("img").alt;cap.textContent=a.parentElement.querySelector("figcaption").textContent};
      links.forEach((a,n)=>a.addEventListener("click",e=>{e.preventDefault();show(n);dlg.showModal()}));
      dlg.querySelector(".lb-close").addEventListener("click",()=>dlg.close());
      dlg.querySelector(".lb-prev").addEventListener("click",()=>show(i-1));
      dlg.querySelector(".lb-next").addEventListener("click",()=>show(i+1));
      dlg.addEventListener("click",e=>{if(e.target===dlg)dlg.close()});
      dlg.addEventListener("keydown",e=>{if(e.key==="ArrowLeft")show(i-1);if(e.key==="ArrowRight")show(i+1)});
    }
  }
  </script>"""

for p in PAGES:
    out = os.path.join(ROOT, p["path"].strip("/"), "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(render(p))

# sitemap
urls = [p["path"] for p in PAGES]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
for u in urls:
    imgs = ""
    if u == "/photos/":
        imgs = "".join(f"<image:image><image:loc>{SITE}/photos/{ph[0]}-1200.webp</image:loc></image:image>" for ph in PHOTOS)
    sm.append(f"  <url><loc>{SITE}{u}</loc><lastmod>{UPDATED}</lastmod>{imgs}</url>")
sm.append("</urlset>")
open(os.path.join(ROOT, "sitemap.xml"), "w").write("\n".join(sm) + "\n")
print("built", len(PAGES), "pages")
