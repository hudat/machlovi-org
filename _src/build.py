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
 "wiki_dogra": ("Wikipedia: Dogra invasion of Baltistan", "https://en.wikipedia.org/wiki/Dogra_invasion_of_Baltistan"),
 "tns2017": ("The News on Sunday (2017), “Kingdom in the high mountains”", "https://www.thenews.com.pk/tns/detail/564312-kingdom-high-mountains"),
 "francke": ("A. H. Francke, Antiquities of Indian Tibet, vol. 2, Khapalu chronicle", "https://dsr.nii.ac.jp/toyobunko/VII-8-5/V-2/page-hr/0207.html.en"),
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
}

# ---------------------------------------------------------------- pages
NAV = [("/", "Machulu"), ("/history/", "History"), ("/khanqah-e-mualla/", "Khanqah-e-Mualla"),
       ("/mountaineering/", "Climbers"), ("/visit/", "Visiting"), ("/today/", "Today"), ("/photos/", "Photos"),
       ("/faq/", "FAQ"), ("/sources/", "Sources"), ("/about/", "About")]

def pic(name, alt, w=1200, h=800, cls="", lazy=True, pos=""):
    st = f' style="object-position:{pos}"' if pos else ""
    load = 'loading="lazy" ' if lazy else 'fetchpriority="high" '
    return (f'<img class="{cls}" src="/photos/{name}-700.webp" srcset="/photos/{name}-700.webp 700w, /photos/{name}-1200.webp 1200w" '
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
  <div><dt>Location</dt><dd>Right (west) bank of the lower Hushe, about 15&nbsp;km by road from Khaplu [[lydekker]] [[schuh]] [[apricot_day]]</dd></div>
  <div><dt>District</dt><dd>Ghanche, Gilgit-Baltistan, Pakistan; Masherbrum subdivision [[pturdu2019]]</dd></div>
  <div><dt>Coordinates</dt><dd>35.242°&nbsp;N, 76.398°&nbsp;E [[osm_village]]</dd></div>
  <div><dt>Elevation</dt><dd>About 2,600&nbsp;m (8,600&nbsp;ft); terrain data give 2,637&nbsp;m at the village centre [[gaz1890]] [[apricot_la]] [[srtm]]</dd></div>
  <div><dt>People</dt><dd>1,119 (c.&nbsp;1951) and 1,255 (c.&nbsp;1961), census counts quoted by Afridi (1988) [[schuh]]; roughly 5,000 today by informal estimates [[lurralde]] [[frogs]]</dd></div>
  <div><dt>Language</dt><dd>Balti [[ffb2017]]</dd></div>
  <div><dt>Landmark</dt><dd><a href="/khanqah-e-mualla/">Khanqah-e-Mualla</a>, 19th century [[doam]]</dd></div>
</dl>

<section>
<h2>The village</h2>
<p>Machulu lies in its own side valley, cut by the Machulo Nallah stream, where it meets the lower Hushe River across the Shyok from Khaplu [[icimod]] [[gaz1890]]. The valley above the village covers about 32.5&nbsp;km² [[lurralde]]. In 1890 the <em>Gazetteer of Kashmir and Ladak</em> described it as “a collection of villages” at the junction of the Saltoro and Hushe streams, with more than two hundred houses together with neighbouring Tallis [[gaz1890]].</p>
<p>Apricot orchards dominate the fields, and the village is known for dried apricots and apricot-kernel oil [[lurralde]] [[frogs]]. A long irrigation channel feeds the terraces [[visitin]], and local farmers built the first greenhouses in the valley [[ffb2015]]. Portering and expedition work on the Karakoram peaks are a major source of income [[prince]] [[dawn2006]].</p>
<p>Machulu is the largest of the Hushe valley’s villages by most accounts, with an estimated 5,000 of the valley’s roughly 15,000 people [[lurralde]]. Its people are Balti and, like the whole valley, follow the Noorbakhshi tradition of Islam [[ffb2017]]. Its neighbourhoods (muhallahs) include Bongri, Teshiri, Marin and Mallon [[noorb2018]] [[wiki_ghanche]]. Hushe and the other upper-valley villages fall in the Machulo union council [[wiki_hushe]].</p>
<p>Travel sites often call it the “Machlu valley” or “Machulo valley”: the name of the side valley and its stream as well as of the village. From Machulu you can see Masherbrum and the granite Haldi Cones, and the village is the starting point of the Machulo La trek to a view of K2 [[apricot_day]] [[wiki_mla]]. <a href="/faq/">Common questions about Machulu</a>.</p>
<p>In older records the village is the gateway to the Hushe valley: the place where a British officer’s party was ferried across the river on skin rafts in 1894, where the 1938 Masherbrum expedition found its strongest porters, and where trekkers spent their first night in the 1980s [[adair]] [[hj1938]] [[swift1982]]. <a href="/history/">Read the history</a>.</p>
</section>

<section>
<h2>Explore</h2>
<div class="cards">
  <a href="/history/"><b>History</b><span>From Thomson’s “Machulu river” in 1847 to the kingdom of Khaplu.</span></a>
  <a href="/khanqah-e-mualla/"><b>Khanqah-e-Mualla</b><span>The 19th-century khanqah at the heart of the village.</span></a>
  <a href="/mountaineering/"><b>Climbers</b><span>Machulu’s K2 summiters, rescuers and its climbing school.</span></a>
  <a href="/today/"><b>Life today</b><span>Water, power, schools, health and the hazards the village lives with.</span></a>
  <a href="/visit/"><b>Visiting</b><span>Getting there, and the Machulo La trek to a view of K2.</span></a>
  <a href="/photos/"><b>Photos</b><span>Machulu in July 2017, photographed by Husam Machlovi.</span></a>
  <a href="/faq/"><b>Questions</b><span>Short, sourced answers: where it is, altitude, how to get there, the K2 trek.</span></a>
  <a href="/sources/"><b>Sources</b><span>The sources behind this site, and how reliable each one is.</span></a>
  <a href="https://machlovi.com/"><b>The Machlovi name</b><span>The family name that means “from Machulu”, on machlovi.com.</span></a>
</div>
</section>

<section>
<h2>Why this site exists</h2>
<p>Machulu has no Wikipedia article and no community website, and much of what circulates online about it is copied without checking. This site gathers what can be sourced, says plainly where sources disagree, and invites the people of Machulu to add what only they know. It is kept by the <a href="https://machlovi.com/">Machlovi family</a>, whose name means “from Machulu” [[family]]. Its photographs were taken in Machulu by <a href="https://husammachlovi.com/">Husam Machlovi</a> in July 2017 [[photos]]. <a href="/about/">More about this site</a>.</p>
</section>
""",
 hero=("village-among-poplars", "Houses among poplars and orchards in Machulu, beneath the Karakoram"),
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
  <li><span class="role">November 1847</span><span class="name">The “Machulu river”</span>
  <span class="note">The botanist Thomas Thomson crossed the Shyok and named the combined Saltoro and Hushe stream the “Machulu river”, describing “the wide valley of the Machulu”. This is the earliest dated use of the name found in print [[thomson]].</span></li>
  <li><span class="role">1880</span><span class="name">A geologist at “Machilu”</span>
  <span class="note">Richard Lydekker of the Geological Survey of India wrote: “From the village of Machilu I made a trip up the Hushi valley northwards, to the foot of snowy peak numbered K1”, the peak now called Masherbrum. He placed the village’s rocks “on the right bank of the Hushi stream” [[lydekker]]. The Survey later indexed Machilu on Survey of India map sheet 52&nbsp;A/8 [[gsi1938]].</span></li>
  <li><span class="role">1890</span><span class="name">The Gazetteer’s “MACHALU”</span>
  <span class="note">The <em>Gazetteer of Kashmir and Ladak</em> gives Machalu its own entry: “a collection of villages” at the junction of the Saltoro river and the Hushe stream, at about 8,600&nbsp;ft, with “over two hundred houses” together with Tallis [[gaz1890]]. Its population table for the Khapalu district counts Machulu with Tallis at 250 houses [[gaz1890pop]]. The Gazetteer contradicts itself on which bank of the Hushe the village stands [[gaz1890]]; surveyors and later writers agree it is the right (west) bank [[lydekker]] [[swift1982]] [[schuh]].</span></li>
  <li><span class="role">1894</span><span class="name">Barley, apricots and skin rafts</span>
  <span class="note">Captain F.&nbsp;E.&nbsp;S. Adair came down to “the fields of Machilu, the village at the entrance of the Hushe Nalah”, left his stores there, and found the villages growing “apparently only sufficient barley and apricots for their own use”. On his return the Rajah of Kapalu sent an official, Karim, to escort him, and boatmen ferried the party across the Hushe on <em>zaks</em>, rafts of inflated skins. His book includes an illustration titled “Shyok Valley from Machilu” [[adair]].</span></li>
  <li><span class="role">19th century</span><span class="name">Khanqah-e-Mualla</span>
  <span class="note">The khanqah at the centre of the historic settlement is dated to the 19th century by Pakistan’s Department of Archaeology [[doam]]. <a href="/khanqah-e-mualla/">More on the khanqah</a>.</span></li>
  <li><span class="role">June 1938</span><span class="name">Hussein and Rahim</span>
  <span class="note">On the 1938 attempt on Masherbrum, “All the men except the Sherpas and two of the local coolies, Hussein and Rahim—both from a village near Saling Machilu—were completely done up” at Camp 1a. They are the earliest Machulu porters named in any expedition record [[hj1938]].</span></li>
  <li><span class="role">c. 1951 and c. 1961</span><span class="name">Census counts</span>
  <span class="note">Machulu had 1,119 people and then 1,255, the largest place in the Hushe valley; neighbouring Talis had 537 and 571. The figures come from B.&nbsp;G. Afridi’s <em>Baltistan in History</em> (1988), as quoted by Dieter Schuh [[schuh]] [[schuh_talis]]. The Census of India volumes for Kashmir from 1911 to 1931 have no village tables [[census1931]].</span></li>
  <li><span class="role">1950s</span><span class="name">The first school</span>
  <span class="note">The scholar Ali Musa founded the primary school at Machulu Marain. It became a middle school in the 1970s and moved to a new building in 1990 [[pt2016]].</span></li>
  <li><span class="role">1979 – 1996</span><span class="name">The first halt up the Hushe</span>
  <span class="note">Guidebooks record a government rest house at Machulu by about 1979, jeeps running from Khaplu by 1987, and the village as “the usual first stop” and “first night halt” for trekkers [[ngs1979]] [[lp1987]] [[swift1982]] [[fodors1990]]. In 1996 a bridge was under construction across the river to Gurtse [[handbook1996]].</span></li>
  <li><span class="role">1997</span><span class="name">A climbing school</span>
  <span class="note">Young men of Machulu began a climbing school on their own initiative, remembered as the Green Mountain School and later named after the Basque climber Félix Iñurrategi [[ffb2017]] [[dawn2006]] [[pt_hussain2019]].</span></li>
  <li><span class="role">2002 – 2012</span><span class="name">Floods on the Machulo Nallah</span>
  <span class="note">Debris flows in 2002 and 2008 destroyed flour mills and bridges; flash floods in 2011 and 2012 damaged forest and farmland [[icimod]].</span></li>
  <li><span class="role">2004</span><span class="name">K2</span>
  <span class="note">Mohammad Hussain of Machulu reached the summit of K2 on 27 July 2004 with a Chinese expedition, among the first Balti climbers to do so [[dawn2006]] [[dawn2014]] [[aaj2005]]. <a href="/mountaineering/">More on Machulu’s climbers</a>.</span></li>
  <li><span class="role">6 August 2010</span><span class="name">Mudflow at Talis</span>
  <span class="note">A mudflow destroyed more than fifty houses in neighbouring Talis, about a kilometre north of Machulu [[schuh_talis]].</span></li>
  <li><span class="role">July 2017</span><span class="name">A new school</span>
  <span class="note">Enayatullah Machlovi celebrated the grand opening of his school in Machulu [[family]].</span></li>
  <li><span class="role">July 2018</span><span class="name">Protest over power cuts</span>
  <span class="note">Residents of Saling and Machulo blocked the road over long power cuts [[pt_power1]].</span></li>
  <li><span class="role">29 July 2022</span><span class="name">Flood</span>
  <span class="note">A flood event “Machulo to gamba bagh” was recorded in the UNDP GLOF-II flood report, which marks Machulo as outside the valleys its glacial-lake project monitors [[undp]].</span></li>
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
<tr><td>Islam reaches Khaplu; the Chaqchan Mosque</td><td>Dated to 1370 [[wiki_chaqchan]] or 1381 [[noorb]]</td></tr>
<tr><td>Skardu annexes Khaplu</td><td>1820 [[wiki_ghanche]], or about 1825–28 by Vigne’s account [[vigne]]</td></tr>
<tr><td>Dogra conquest</td><td>1839–41 [[wiki_dogra]] [[francke]]</td></tr>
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
<p class="muted">The record files the khanqah as a “tomb”, as it does every khanqah in Ghanche; it is a place of prayer. No conservation work by the Aga Khan Trust for Culture has taken place in Machulu; its Ghanche projects are in Khaplu [[akdn]].</p>
</section>

<section>
<h2>Tradition and leadership</h2>
<p>Villagers told the Tibetologist Dieter Schuh in 2012 that the prayer hall was first built by “Amir Kabeer Syed” [[schuh]]. Amir-e-Kabir is the honorific of Mir Sayyid Ali Hamadani, the 14th-century missionary of Kashmir and Baltistan, so this is a founding tradition rather than a date. North of the khanqah stands a small rebuilt shrine (astana) with the grave of the saint Syed Ibrahim [[schuh]].</p>
<p>The khanqah is led by a Mir Waiz, its chief preacher. A 2018 list of graduates of the Noorbakhshi seminary in Karachi names Syed Munir Hussain, who graduated in 2003, as Mir Waiz of Khanqah-e-Mualla Machulu (خانقاہ معلی مچلو), and as the son of the late Syed Muhammad, Mir Waiz of Machulu [[noorb2018]]. The same list names scholars serving in Machulu’s neighbourhoods, including a teacher at Madrasa-e-Aal-e-Muhammad in Bongri and a Qur’an school teacher in Marin [[noorb2018]]. An earlier list of Noorbakhshi scholars names Shaikh Abdul Kareem Imami Machulu and Syed Muhammad Shah Machulu, without dates [[noorb]].</p>
<p>A travel website describes the khanqah as about 380 years old, extended several times and able to hold more than 6,000 worshippers [[visitin]]. No official or academic source confirms the age or the capacity.</p>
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
<p>In 2006 Dawn reported that Mohammad Khan and Mohammad Hussain of Machulu, with Nisar Hussain of Sadpara, were the first Balti climbers to reach the summit of K2, in 2004 [[dawn2006]]. Dawn’s 2014 list of Pakistani K2 summiters gives “Nisar Hussain and Mohammad Hussain (Chinese Expedition, July 27, 2004)” and “Mohammad Ali and Shaheen Baig (K2 International Expedition, July 28, 2004)”, but no Mohammad Khan [[dawn2014]] [[aaj2005]]. A 2021 climbing blog says that “Muhammad and Hussain (Little Hussain) both from Machulo village” reached the summit of K2 in 2004 [[everest2021]]. Together these suggest that Dawn’s “Mohammad Khan” is Muhammad Ali of Machulu, though no source says so directly. The same report names Ibrahim Rustam, born in Machulu, who had summited Gasherbrum II twice and Muztagh Ata and joined a 1995 Everest expedition [[dawn2006]].</p>
<p>In 2023 the <em>Himalayan Journal</em> profiled Muhammad Hussain of Machulu, known as “Little Hussain”, who has carried out six high-altitude rescues, including on Broad Peak in 2021, and Muhammad Ali Machulu, with some thirty years of high-altitude work and five summits of Gasherbrum II [[hj78]]. In his own account in 2019, Little Hussain says he is from Machulo, trained at the village’s Green Mountain School and climbed with Ibrahim and Rustam [[pt_hussain2019]]; he began by carrying loads for a Korean women’s team on Gasherbrum II [[hj78]]. The 2021 blog identifies him as one of the 2004 K2 summiters [[everest2021]]; no official record confirms it.</p>
<p>Muhammad Ali Machulu, described by the <em>Journal</em> as a school planner, argues that most of the money from Karakoram expeditions goes to Nepali guides and outfitters rather than to the Balti climbers who carry the loads [[hj78]].</p>
</section>

<section>
<h2>The climbing school</h2>
<p>A climbing school was begun in Machulu in 1997 “on self-basis” by Ibrahim Rustam, Shamshair Ali, Akhon Ibrahim, Rustam Ali and others, and was later named after the Basque climber Félix Iñurrategi, who died on Gasherbrum II in 2000 [[ffb2017]] [[zehra]]. By 2006 it had about fifty graduates [[dawn2006]]. Shamshair Ali, one of its founders, later coordinated the Felix Foundation from Machulu, “where I live”, as he wrote in 2010 [[schuh_talis]].</p>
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
<section>
<h2>Getting there</h2>
<p>From Skardu, Machulu is about four hours by road [[machulocompk]]. The road to Khaplu takes three to four hours. From Khaplu the road crosses the Shyok at the Saling bridge into the Hushe valley, and Machulu is about 15&nbsp;km, or half an hour, further on [[apricot_day]] [[jasmine]] [[ffb2017]]. Some sources give about 10&nbsp;km. A 2017 travelogue describes reaching an upper part of the village on foot [[herald2017]].</p>
<p>Tour operators sell day trips from Khaplu for the apricot orchards and views [[apricot_day]]. The Felix Guest House, run by the Felix Foundation, takes visitors and trekkers [[machulocompk]].</p>
</section>

<section>
<h2>A traditional first halt</h2>
<p>For trekkers heading up the Hushe valley, Machulu was for decades the first night’s stop. Guidebooks from 1982 to 1990 call it “the usual first stop” and describe a government rest house there as “your first night halt”, 27&nbsp;km below Hushe [[swift1982]] [[fodors1990]]. The 1987 Lonely Planet listed treks starting from the village, to the Ghandugurup valley and to Chumik Peak [[lp1987]]. Today the road continues past it. In 2025 the writer F.&nbsp;S. Aijazuddin put it this way: “The village of Machlu has more scenic vistas per square inch than the Vatican has churches” [[aijaz2025]].</p>
</section>

<section>
<h2>The Machulo La trek</h2>
<p>Above the village, the Machulo La pass and ridge give a view of K2, Broad Peak, Gasherbrum I–IV, K6, K7 and Masherbrum [[wiki_mla]]. The route climbs through the village’s summer pastures [[apricot_la]] [[machulocompk]].</p>
<div class="tw"><table class="stack">
<thead><tr><th>Height given</th><th>Source</th></tr></thead>
<tbody>
<tr><td>4,300 m (a mapped pass point)</td><td>[[osm_pass]]</td></tr>
<tr><td>4,500 m</td><td>[[pktraveler]]</td></tr>
<tr><td>4,700–4,800 m</td><td>[[machulocompk]]</td></tr>
<tr><td>About 5,000 m</td><td>[[wiki_mla]]</td></tr>
<tr><td>5,071 m</td><td>[[jasmine]]</td></tr>
<tr><td>4,900 m and 5,200 m</td><td>[[apricot_la]]</td></tr>
</tbody></table></div>
<p class="muted">Elevation data at both mapped positions of the pass give about 4,300&nbsp;m [[srtm]]; the higher figures may refer to the ridge-top viewpoint. The heights differ because sources measure the pass, the viewpoint and the camps. The local operator Machulo Treks &amp; Tours says its founders first explored the viewpoint in 1994 [[machulocompk]].</p>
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
<p>The local operator Machulo Treks &amp; Tours does it in two days: up to one camp at Qoli Brangsa (about 4,300&nbsp;m), then the viewpoint (4,700–4,800&nbsp;m) and back, after a night in the Felix Foundation guest house in the village [[machulocompk]]. Apricot Tours rates the trek “moderate to difficult”, needing fitness and acclimatisation, and notes that camps lie close to where Machulu’s people keep their cattle in summer [[apricot_la]].</p>
</section>

<section>
<h2>When to go, permits and guides</h2>
<p>Operators run the trek in summer, June to September, with scheduled departures from late June [[apricot_la]] [[trekkk]]. Day visits to the village are offered all year, with apricot blossom in spring and orchard colour in autumn [[apricot_day]] [[machulocompk]].</p>
<p>Sources disagree on permits. A Skardu operator describes Machulo La as an “open area” with no restricted-zone permit, and Dawn reported in 2026 that foreign tourists in open-zone areas do not need permits [[trekkk]] [[dawn2026]]. But Wikipedia places the pass inside Central Karakoram National Park, the park’s visitor guide says the “Hushe approach to Masherbrum” is in its core zone, where a park fee of about PKR&nbsp;2,000 per foreign trekker applies, and the local operator Machulo Treks &amp; Tours lists a park permit in its package [[wiki_mla]] [[cknp2026]] [[machulocompk]]. Apricot Tours lists a licensed guide as a “government requirement” and says paperwork in Skardu can take up to two days [[apricot_la]]. Rules change: confirm with a licensed operator or the Gilgit-Baltistan tourism department before you go.</p>
</section>

<section>
<h2>Seasons and hazards</h2>
<p>The road can be blocked by landslides above Machulu [[mock2002]]. The Machulo Nallah stream is prone to debris flows and flash floods in summer, recorded in 2002, 2008, 2011, 2012 and 2022 [[icimod]] [[undp]]. Check local conditions before travelling in the monsoon months.</p>
</section>
""",
 hero=("harvest-path-peaks", "A path between harvested fields beneath the Karakoram peaks in Machulu"), kind="Article",
 schema=[{"@type": "TouristAttraction", "@id": SITE + "/visit/#machulo-la", "name": "Machulo La",
   "alternateName": ["Machulu La", "Machulo La K2 viewpoint", "K2 viewpoint (Machulo La)"],
   "description": "Pass and ridge above Machulu village in Central Karakoram National Park, reached on a 2–4 day trek, with a view of K2, Broad Peak, Gasherbrum I–IV, K6, K7 and Masherbrum.",
   "geo": {"@type": "GeoCoordinates", "latitude": 35.2712, "longitude": 76.3440},
   "containedInPlace": {"@type": "Place", "name": "Central Karakoram National Park", "sameAs": "https://en.wikipedia.org/wiki/Central_Karakoram_National_Park"},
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
<p>Machulu stands on the right (west) bank of the lower Hushe, at about 35.242°&nbsp;N, 76.398°&nbsp;E [[osm_village]] [[schuh]]. Talis lies about a kilometre to the north [[schuh_talis]], and the mouth of the Saltoro valley is across the river [[lp1993]]. Machulu is one of the warmer, southern villages of the valley, where apricot orchards dominate, “along with many other fruit trees such as apple and cherry trees” [[lurralde]].</p>
</section>

<section>
<h2>Water</h2>
<p>A new irrigation pipe system has improved the fields, but in 2023–24 running water still did not reach homes: women carried glacier-fed water in jerrycans [[lurralde]]. In summer 2023, NPR found villagers sharing stream water on a rota [[npr2023]].</p>
<p>Machulu is also a site of glacier grafting, an old Balti practice of “planting” ice to store water. In 2018 a University of Baltistan team used drones to study a planted glacier in the village [[pt_graft2018]], and in 2023 UNDP’s coordinator in Baltistan said grafting is carried out in Machulo every year [[pt_graft2023]]. NPR’s report places the most successful grafting in another village, Chunda, so the results in Machulu are not yet clear [[npr2023]].</p>
</section>

<section>
<h2>Power</h2>
<p>In July 2018 residents of Saling and Machulo blocked the road over long power cuts [[pt_power1]]. Local reports then described the old Balegon power house as the only supply for the whole union council of Machulo, which they put at more than 10,000 people [[pt_power2]]. A 2024 study names a hydroelectric station at Marzigon as the source, with frequent outages [[lurralde]]; the two may be the same plant.</p>
</section>

<section>
<h2>Schools and health</h2>
<p>Planning-department data on OpenStreetMap lists a Boys High School Machulo and a Government Model School in Khadi [[osm_school]] [[whatschool]]. The village school traces back to the primary school founded by Ali Musa in the 1950s [[pt2016]]. Four Machulu schools took part in a five-year, Australian-funded school-improvement project of the Aga Khan Foundation and Aga Khan University, which reported its results in 2015 [[pt2015]]. In January 2018 the union council’s education committee and parents protested that teachers were not holding winter classes [[pt_edu2018]]. Munawar Public School and a women’s training centre were set up with the Felix Foundation [[zehra]] [[ffb2017]].</p>
<p>The village has a government Basic Health Unit [[osm_bhu]]. In 2023–24 a doctor attended two or three times a week, and there is no hospital in the valley [[lurralde]].</p>
</section>

<section>
<h2>Community</h2>
<p>A village welfare association, Anjuman Falah o Behbood Machulo, has had Facho Sharif Khan as its general secretary since 2021 [[fst]]. Students from the village in Islamabad organise as the Mashabrum Student Community (Machulo), which ran a clean-up hike in 2018 [[pt_msc2018]].</p>
</section>

<section>
<h2>Hazards</h2>
<p>Machulu’s recorded disasters come from its own stream, not from glacial lakes: debris flows and flash floods on the Machulo Nallah in 2002, 2008, 2011 and 2012, and a flood in July 2022 [[icimod]] [[undp]]. No glacier or lake is mapped in its catchment [[osm_village]]. Researchers were told that the valley’s western slope, where most villages and the road stand, is the most unstable [[lurralde]], and the road can be blocked by landslides above Machulu [[mock2002]]. In August 2010 a mudflow destroyed more than fifty houses in neighbouring Talis [[schuh_talis]].</p>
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
    figs.append(f'<figure{c}{idattr}><a class="zoom" href="/photos/{n}-1200.webp">{pic(n, alt, w, h)}</a><figcaption>{html.escape(cap).replace("Husam Machlovi", HUSAM)}</figcaption></figure>')
page("/photos/", "Photos of Machulu, Ghanche, Gilgit-Baltistan (2017) | machulu.com",
 "Photographs of Machulu village in Ghanche, Gilgit-Baltistan, taken by Husam Machlovi in July 2017: Khanqah-e-Mualla, terraced fields, houses, lanes, valleys and family.",
 "Photos",
 'Machulu in July 2017, photographed by <a href="https://husammachlovi.com/">Husam Machlovi</a>.',
 '<section><div class="gallery">' + "\n".join(figs) + '''</div><p class="muted">All photos on this site were taken by <a href="https://husammachlovi.com/">Husam Machlovi</a> in Machulu in July 2017 [[photos]]. Photos © Husam Machlovi. Please ask before reusing them; credit “Husam Machlovi / machulu.com”.</p></section>
<section><h2>More images elsewhere</h2><ul>
<li>Freely licensed photos of Machulu on Wikimedia Commons [[commons_cat]].</li>
<li>“Shyok Valley from Machilu”, an illustration in Captain Adair’s <em>A Summer in High Asia</em> (1899), out of copyright [[adair]].</li>
</ul><p class="muted">Have older photos of Machulu? <a href="/about/">Please share them</a>.</p></section>''',
 hero=None, kind="CollectionPage",
 schema=[{"@type": "Person", "@id": "https://machlovi.com/#husam", "name": "Husam Machlovi", "url": "https://husammachlovi.com/", "sameAs": ["https://husammachlovi.com/"]}] +
        [{"@type": "ImageObject", "contentUrl": SITE + f"/photos/{n}-1200.webp", "name": cap, "description": alt,
          "creator": {"@id": "https://machlovi.com/#husam"}, "copyrightHolder": {"@id": "https://machlovi.com/#husam"},
          "creditText": "Husam Machlovi", "copyrightNotice": "© Husam Machlovi", "dateCreated": "2017-07",
          "contentLocation": {"@id": SITE + "/#machulu"}} for n, cap, alt, *_ in PHOTOS])

# ---- faq
FAQ = [
 ("where", "Where is Machulu?",
  "Machulu is a village in the lower Hushe valley of Ghanche District, Gilgit-Baltistan, Pakistan, at about 35.242° N, 76.398° E. It sits on the right (west) bank of the Hushe River, about 15&nbsp;km by road from Khaplu, the district headquarters [[osm_village]] [[apricot_day]] [[schuh]]."),
 ("spelling", "Are Machlu, Machulo and Machulu the same place?",
  "Yes. The same village is written Machulu, Machulo, Machlu, Machollo and Machalu in English, Machilu in colonial records and مچلو in Urdu. Dawn uses Machlu; Pakistan’s archaeology department and OpenStreetMap use Machulo [[dawn2015]] [[doam]] [[osm_village]] [[gaz1890]]. This site uses Machulu, as Thomson did in 1847. It is not Machil (Machhal) valley in Kupwara, Indian-administered Kashmir, nor the village of Machulo in Kachin State, Myanmar."),
 ("valley", "Is Machulu a valley?",
  "Machulu is a village, but it lies in its own side valley, cut by the Machulo Nallah stream where it meets the Hushe River. Travel sites call this the “Machlu valley” or “Machulo valley”. It covers about 32.5&nbsp;km² and is part of the larger Hushe valley [[icimod]] [[lurralde]] [[apricot_day]]."),
 ("getting", "How do I get to Machulu from Skardu?",
  "By road, in about four hours. Drive from Skardu to Khaplu (three to four hours), cross the Shyok River at the Saling bridge into the Hushe valley, and continue about 15&nbsp;km, or half an hour, to Machulu [[machulocompk]] [[apricot_day]] [[ffb2017]]. Skardu has flights from Islamabad. <a href=\"/visit/\">Visiting Machulu</a>."),
 ("altitude", "What is the altitude of Machulu?",
  "About 2,600&nbsp;m (8,600&nbsp;ft) above sea level. The 1890 Gazetteer of Kashmir and Ladak gives 8,600&nbsp;ft, a tour operator gives 2,600&nbsp;m, and satellite terrain data give 2,637&nbsp;m at the village centre [[gaz1890]] [[apricot_la]] [[srtm]]. Fields and houses climb the slope above that."),
 ("k2", "Can you see K2 from Machulu?",
  "Not from the village itself. K2 is seen from Machulo La, the pass and ridge above Machulu, two to four days’ walk up and back. From there trekkers see K2, Broad Peak, Gasherbrum I–IV, K6, K7 and Masherbrum. From the village you can see Masherbrum and the Haldi Cones [[wiki_mla]] [[apricot_la]] [[apricot_day]]."),
 ("trek", "How long and how hard is the Machulo La trek?",
  "Two to four days on foot from Machulu, or 9 to 12 days as a package from Islamabad. Camps are at Khadi Broq (about 3,800&nbsp;m) and Qouli Brangsa (4,150–4,300&nbsp;m). Stated heights for the viewpoint range from 4,300 to 5,200&nbsp;m. One operator rates it “moderate to difficult” and acclimatisation matters [[apricot_la]] [[machulocompk]] [[srtm]]. <a href=\"/visit/#how-long\">Day by day</a>."),
 ("when", "When is the best time to visit Machulu?",
  "For the Machulo La trek, summer: operators run it from June to September, with departures from late June. For the village, spring brings apricot blossom and autumn turns the orchards gold and red. Summer, the monsoon season, also brings a risk of flash floods and debris flows on the Machulo Nallah, and landslides can block the road [[apricot_la]] [[trekkk]] [[machulocompk]] [[icimod]] [[mock2002]]."),
 ("permit", "Do you need a permit to trek Machulo La?",
  "Sources disagree. A Skardu operator calls Machulo La an “open area” with no restricted-zone permit, and Dawn reported in 2026 that foreigners need no permit in open-zone areas. But the pass is placed inside Central Karakoram National Park, where a park fee of about PKR&nbsp;2,000 per foreign trekker applies in the core zone, and operators include a park permit and a licensed guide in their packages. Confirm with a licensed operator or the Gilgit-Baltistan tourism department [[trekkk]] [[dawn2026]] [[wiki_mla]] [[cknp2026]] [[machulocompk]] [[apricot_la]]."),
 ("stay", "Where can you stay in Machulu?",
  "The Felix Guest House, run by the Felix Foundation in the village, is the usual base for visitors and Machulo La trekkers. Many visitors stay in Khaplu, 15&nbsp;km away, and come for the day [[machulocompk]] [[apricot_day]]."),
 ("known", "What is Machulu known for?",
  "Apricot orchards, dried apricots and apricot-kernel oil; the 19th-century Khanqah-e-Mualla; its mountaineers and porters, including some of the first Balti climbers to summit K2 (2004); and the Machulo La trek to a view of K2 [[lurralde]] [[doam]] [[dawn2006]] [[wiki_mla]]."),
 ("people", "What language do people speak in Machulu, and what is their religion?",
  "Balti, a Tibetic language. Like the rest of the Hushe valley, the village follows the Noorbakhshi tradition of Islam, and its religious centre is the Khanqah-e-Mualla [[ffb2017]] [[noorb2018]]."),
 ("population", "What is the population of Machulu?",
  "The last published counts are 1,119 people at the census of about 1951 and 1,255 in about 1961. Recent informal estimates put it at roughly 5,000, making it the largest village in the Hushe valley. No recent census figure for the village has been published [[schuh]] [[lurralde]] [[frogs]]."),
 ("khanqah", "What is the Khanqah-e-Mualla in Machulu?",
  "A 19th-century Noorbakhshi khanqah (a prayer and gathering hall) of stone and timber at the centre of the old village. Pakistan’s Department of Archaeology &amp; Museums lists it as site 8198 [[doam]]. <a href=\"/khanqah-e-mualla/\">Read more</a>."),
 ("climbers", "Have climbers from Machulu summited K2?",
  "Yes, two by most accounts, both in July 2004: Muhammad Hussain, known as “Little Hussain”, and Muhammad Ali. Dawn reported in 2006 that two Machulu men were among the first Balti climbers to summit K2; Dawn’s 2014 list gives Mohammad Hussain (27 July 2004) and Mohammad Ali (28 July 2004), and a 2021 climbing blog names both as from Machulo. Dawn’s 2006 article calls the second man Mohammad Khan. The village has had a climbing school since 1997 [[dawn2006]] [[dawn2014]] [[everest2021]]. <a href=\"/mountaineering/\">Machulu’s climbers</a>."),
 ("hazards", "Is Machulu prone to floods?",
  "Yes, in summer. The Machulo Nallah has had debris flows and flash floods in 2002, 2008, 2011, 2012 and 2022. A 2010 mudflow also struck neighbouring Talis [[icimod]] [[undp]] [[schuh_talis]]. <a href=\"/today/\">Life in Machulu today</a>."),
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
<p>The site is kept by the Machlovi family. The family name was created by Enayatullah Machlovi and means “from Machulu”; the story of the name is at <a href="https://machlovi.com/">machlovi.com</a> [[family]]. Photos on this site were taken by <a href="https://husammachlovi.com/">Husam Machlovi</a> in July 2017.</p>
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
CSS_VER = "2"
def render(p):
    used = []
    def cite(m):
        k = m.group(1)
        if k not in used: used.append(k)
        n = used.index(k) + 1
        return f'<sup class="ref"><a href="#ref-{n}" aria-label="Source {n}">{n}</a></sup>'
    body = re.sub(r"\s+\[\[", "[[", p["body"])
    body = re.sub(r"\[\[(\w+)\]\]", cite, body)
    body = re.sub(r"</sup> <sup", "</sup><sup", body)
    refs = "".join(f'<li id="ref-{i+1}"><a href="{html.escape(S[k][1])}" rel="noopener">{html.escape(S[k][0])}</a></li>' for i, k in enumerate(used))
    refs_html = f'<section class="refs"><h2>Sources</h2><ol>{refs}</ol></section>' if used else ""

    url = SITE + p["path"]
    hero_html, og_img = "", SITE + "/photos/village-among-poplars.jpg"
    if p["hero"]:
        n, alt = p["hero"]
        hero_html = f'<div class="hero-image">{pic(n, alt, lazy=False)}</div>'
        og_img = SITE + f"/photos/{n}-1200.webp"
        if n in ("village-among-poplars", "mosque-beneath-peaks"):
            og_img = SITE + f"/photos/{n}.jpg"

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
      <a class="brand" href="/">machulu<span>.com</span></a>
      <button id="theme-toggle" type="button" aria-label="Switch to dark theme">
        <svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>
        <svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
      </button>
    </div>
    <nav class="sitenav" aria-label="Site">{nav}</nav>
  </header>
  <main id="content">
    {hero_html}
    <div class="intro">
      {crumbs}
      <h1>{html.escape(p["h1"])}</h1>
      <p class="lede">{p["lede"]}</p>
    </div>
    {body}
    {refs_html}
  </main>
  <footer class="site">
    <div>machulu.com: Machulu’s community and heritage site, kept by the Machlovi family. Updated {UPDATED}.</div>
    <div><a href="https://machlovi.com/">machlovi.com</a> &middot; the story of the Machlovi name</div>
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
