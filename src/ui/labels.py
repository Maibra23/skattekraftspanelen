"""Authoritative Swedish user-facing label dictionary and number formatters.

SWEDISH_LABELS is the single source of truth for every string visible to
readers.  Code that hardcodes Swedish text in component logic is
rejected in code review, always import from here.

Also provides number formatting helpers:
  format_sek(value)              - integer SEK with narrow no-break space thousands separator
  format_pct(value, decimals)    - percentage with comma decimal and % suffix
  format_signed_pct(value, decimals) - signed percentage with explicit + or - sign
  format_index_points(value)     - signed movement in index points

and the position bands that replaced the risk-class quintiles at the T1.2
cutover: POSITION_BANDS and classify_position.
"""

from typing import NamedTuple

# ---------------------------------------------------------------------------
# Swedish labels
# ---------------------------------------------------------------------------

SWEDISH_LABELS = {
    # Brand and navigation
    "brand_mark": "SKP",
    "brand_title": "Skattekraftspanelen",
    "brand_sub": "Läge och förflyttning",
    "nav_landing": "Startsida",
    "nav_national": "Riksöversikt",
    "nav_kommun": "Kommunjämförelse",

    # ------------------------------------------------------------------
    # Kommunbladet: one search field that answers with a sentence
    # ------------------------------------------------------------------
    "nav_answer": "Din kommun",
    "nav_method": "Så räknas det",
    "answer_search": "Sök kommun",
    "answer_filter": "Avgränsa listan",
    "answer_headline": "{kommun} ligger på plats {rank} av {total}.",
    "answer_lead_same": (
        "Skattekraften är {kr} kronor per invånare. Det är ungefär som i den "
        "genomsnittliga kommunen."
    ),
    "answer_lead_over": (
        "Skattekraften är {kr} kronor per invånare. Det är {pct} över den "
        "genomsnittliga kommunen."
    ),
    "answer_lead_under": (
        "Skattekraften är {kr} kronor per invånare. Det är {pct} under den "
        "genomsnittliga kommunen."
    ),
    "answer_strip_aria": "{kommun} ligger på {value} på en skala från {low} till {high}",
    "answer_trend_same": "Läget är nästan detsamma som för fem år sedan",
    "answer_trend_up": "Kommunen har stärkts sedan {since}",
    "answer_trend_down": "Kommunen har tappat sedan {since}",
    "answer_trend_text": (
        "Förändringen är {d5} enheter på fem år och {d10} på tio år. Skalan i "
        "diagrammet är inzoomad."
    ),
    "answer_trend_mean": "100 snitt",
    "answer_tab_index": "Läge",
    "answer_tab_kronor": "Kronor",
    "answer_terms": "Begrepp",
    "answer_why_partial": "Modellen förklarar bara en del av läget",
    "answer_why_top": "{driver} väger tyngst",
    "driver_edu_share": "Utbildningsnivån",
    "driver_unemployment_rate": "Arbetslösheten",
    "driver_dependency_ratio": "Försörjningskvoten",
    "driver_population_growth_pct": "Befolkningstillväxten",
    "answer_why_text": (
        "Avståndet till genomsnittet, uppdelat på det som modellen kan skilja "
        "ut. Samma index som ovan, men för {year}."
    ),
    "answer_why_sum": "Summa",
    "answer_peers": "Fem kommuner på samma nivå",
    "answer_peer_row": "{lan}, {drift} sedan {since}",
    "answer_peers_table": "Visa tabellen",
    "answer_forecast_unsure": "Riktningen till {target} är osäker",
    "answer_forecast_up": "Läget väntas stärkas till {target}",
    "answer_forecast_down": "Läget väntas försvagas till {target}",
    "answer_forecast_text": (
        "Prognosen är {value} enheter från {origin}. Prognosintervallet på "
        "{coverage} procent går från {interval}."
    ),
    "answer_forecast_both_ways": (
        "Prognosen är {value} enheter från {origin}. Prognosintervallet på "
        "{coverage} procent går från {interval}, så den kan gå åt båda håll."
    ),
    "answer_forecast_flat": "Oförändrat läge",
    "answer_forecast_falls": "Tappar",
    "answer_forecast_rises": "Stärks",
    "answer_county": "Plats {rank} av {total} i {lan}",
    "answer_county_top": "Högst i {lan}",
    "answer_county_last": "Lägst i {lan}",
    "answer_county_only": "Ensam kommun i {lan}",
    "answer_county_text": "{above} av länets kommuner når upp till genomsnittet 100.",
    "answer_county_none": "Ingen av länets kommuner når upp till genomsnittet 100.",
    "answer_county_all": "Alla länets kommuner når upp till genomsnittet 100.",
    "answer_county_only_text": "Länet har bara en kommun, så här finns inget att jämföra med.",
    "answer_facts": "Kommunen i siffror",
    "age_title_fewer": "Fler över 80 och färre i arbetsför ålder till {target}",
    "age_title_same": "Fler över 80 men lika många i arbetsför ålder till {target}",
    "age_title_more": "Fler över 80 och fler i arbetsför ålder till {target}",
    "age_title_other": "Så ändras åldrarna till {target}",
    "age_text": (
        "Förändring av antalet invånare från {base} till {target} enligt "
        "SCB:s framskrivning."
    ),
    "age_young": "0 till 19 år",
    "age_work": "20 till 64 år",
    "age_older": "65 till 79 år",
    "age_oldest": "80 år och äldre",
    "age_meaning_title": "Åldern i sig säger lite om skattekraften",
    "age_meaning_share": (
        "I dag är {now} procent av invånarna 65 år eller äldre. År {target} "
        "väntas det vara {then} procent."
    ),
    "age_meaning_text": (
        "Kommuner med många äldre har ofta lägre skattekraft. Men när "
        "utbildning och arbetslöshet räknas med syns ingen säker effekt av "
        "åldern. Den märks mer i vad kommunen behöver göra: fler över 80 "
        "betyder mer omsorg, och den utförs av dem som är i arbetsför ålder."
    ),
    "age_more_link": "Så har vi räknat",
    "age_method_intro": (
        "Det sägs ofta att en äldre befolkning urholkar skattekraften. Så här "
        "långt räcker siffrorna för att pröva det."
    ),
    "age_method_raw": (
        "Sambandet finns. Den femtedel av kommunerna som har lägst andel "
        "äldre ligger i snitt på index {few}, och den femtedel som har högst "
        "andel ligger på {many}. Men de kommunerna skiljer sig också i "
        "utbildning och arbetslöshet. Raderna visar vad som återstår av "
        "ålderns betydelse när det räknas med."
    ),
    "age_method_value": "{effect} ({interval})",
    "age_method_unit": (
        "Indexenheter per standardavvikelse i andelen äldre, med 95 procents "
        "konfidensintervall inom parentes."
    ),
    "age_method_row_raw": "Bara andelen som är 65 år eller äldre",
    "age_method_row_adjusted": "Med utbildning, arbetslöshet och befolkningstillväxt",
    "age_method_verdict": (
        "I den andra raden omsluter intervallet noll. Då går det inte att "
        "säga att åldern i sig sänker skattekraften, bara att den ofta följer "
        "med annat som gör det."
    ),
    "age_method_income": (
        "De som är 65 år eller äldre har i snitt {ratio} procent av "
        "inkomsten för dem mellan 20 och 64 år. Barn har ingen inkomst alls. "
        "Till {target} blir de äldre fler och barnen färre. Om varje ålder "
        "behöll inkomsten från {year} skulle inkomsten per invånare därför "
        "öka med {effect} procent, trots en äldre befolkning. "
        "Försörjningskvoten går från {dep_now} till {dep_then}."
    ),
    "age_method_pressure": (
        "Trycket finns på andra håll. Antalet som är 80 år eller äldre "
        "väntas öka med {oldest} procent i landet, medan antalet mellan 20 "
        "och 64 år ökar med {work} procent. I {fewer} av {total} kommuner "
        "blir de i arbetsför ålder färre."
    ),
    "age_method_limits": (
        "Det här ingår inte. Inkomsten är räknad före avdrag, och äldre har "
        "ett förhöjt grundavdrag, så den verkliga ökningen är mindre. "
        "Utjämningen mellan kommuner fyller på för dem som har låg "
        "skattekraft och för dem som har många äldre, och den syns inte i "
        "skattekraften. Kostnaden för omsorg visas inte. En framskrivning är "
        "en beräkning av vad som händer om dagens mönster fortsätter, inte "
        "ett facit."
    ),
    "fact_population": "Invånare {year}",
    "fact_kronor": "Skattekraft per invånare {year}",
    "fact_education": "Eftergymnasialt utbildade {year}",
    "fact_unemployment": "Öppen arbetslöshet {year}",
    "fact_dependency": "Försörjningskvot {year}",
    "fact_index": "Vårt index {year}",
    "fact_index_scb": "SCB:s eget index {year}",
    "answer_footer_title": "100 betyder den genomsnittliga kommunen, inte landet som helhet.",
    "answer_footer_text": (
        "Varje kommun väger lika i jämförelsen, stor som liten. Därför ligger "
        "{below} av {total} under 100. Källa är SCB, med uppgifter till och med "
        "{position_year} för skattekraften och {analysis_year} för modellen."
    ),

    # Page eyebrows and titles
    "eyebrow_landing": "SKATTEKRAFT I SVERIGES KOMMUNER",
    "eyebrow_national": "NATIONELL VY",
    "eyebrow_kommun": "KOMMUNDETALJ",
    "title_landing": "Skattekraftens utveckling i Sveriges 290 kommuner",
    "title_national": "Riksöversikt",
    "title_kommun": "Kommunjämförelse",

    "label_position_filter": "Kommunens läge",

    # Position bands (replaced the risk-class quintiles at the T1.2 cutover)
    "band_low": "Under 90",
    "band_mid": (
        "90 till 110"
    ),
    "band_high": "Över 110",
    "band_legend_note": "Kommunens skattekraft i procent av den genomsnittliga kommunens.",
    "label_kommun_select": "VÄLJ KOMMUN",

    # Chart axes and titles
    "axis_year": "År",
    "axis_skattekraft": "Skattekraft per invånare (kr)",
    "axis_kommuner_count": "Antal kommuner",
    "chart_historical": "Historisk skattekraft",

    "th_kommun": "Kommun",
    "th_lan": "Län",
    "th_skattekraft": "Skattekraft (kr)",
    "th_unemployment": "Arbetslöshet (%)",
    "th_education": "Utbildning (%)",

    # Variable display names
    "var_unemployment": "Öppen arbetslöshet",
    "var_dependency": "Försörjningskvot",
    "var_population": "Befolkningstillväxt",
    "var_education": "Utbildningsnivå",
    "var_residual": "Oförklarat",

    # Map
    "map_click_hint": "Klicka på en kommun i kartan för att få en länk till den.",
    "map_click_link": "Visa {kommun} på första sidan",
    "map_heading_position": "{n} av de tio högsta ligger i {lan}",
    "map_heading_drift": "{up} har stigit mest på fem år, {down} har sjunkit mest",
    "hist_heading_position": "{n} av {total} kommuner ligger under 100",
    "hist_heading_drift": "{n} av {total} kommuner har sjunkit på fem år",
    "hist_empty": "Ingen kommun i urvalet",
    "national_heading": "Skillnaderna mellan kommuner är stora och ändras långsamt",
    "figures_expander": "Vad betyder talen?",

    # Buttons and actions
    "btn_download_csv": "Ladda ned som CSV",

    # Footer
    "footer_source_label": "Källa",
    "footer_source": "SCB (OE0101, BE0101, AA0003, UF0506, BE0401, HE0110)",

    # Methodology callouts
    "method_model_name": "Två modeller, två olika frågor",
    "method_period": (
        "Period: 2010 till 2027 (modellen skattas på 2010 till 2024)"
    ),
    "method_units": (
        "290 kommuner, 18 år, 5 220 observationer. Skattekraft finns till och med "
        "2027, befolkning och utbildning till 2025 och arbetslöshet till 2024. "
        "Modellen använder de år där alla variabler finns."
    ),
    "landing_lead": (
        "Var står din kommun mot den genomsnittliga kommunen, och åt vilket håll "
        "rör den sig? Skillnaderna mellan kommuner är stora, trögrörliga och "
        "mätbara. Modellen förklarar dem, den förutsäger dem inte."
    ),
    "landing_stat_kommuner": "Kommuner",
    "landing_stat_panel": "År med data",
    "landing_stat_vars": "Variabler i modellen",
    "landing_stat_identified": "Variabler med säker effekt",
    # The stat strip is four numbers and four one-word labels. "2 mätbara
    # drivkrafter" beside "4 strukturvariabler" is the single most important
    # fact about the model, and it was left for the reader to notice.
    "landing_stats_explanation": (
        "{kommuner} kommuner är samtliga kommuner i Sverige, ingen är utelämnad. "
        "{years} år med data betyder att underlaget sträcker sig från "
        "{first_year} till {last_year}. {n_vars} strukturvariabler matas in i "
        "modellen: öppen arbetslöshet, försörjningskvot, befolkningstillväxt och "
        "utbildningsnivå. Av dem är det bara {n_identified} vars effekt går att "
        "mäta säkert när kommuner jämförs med varandra, nämligen utbildningsnivån "
        "och arbetslösheten. Övriga ingår som kontroller, och deras effekt kan "
        "mycket väl vara noll."
    ),
    "landing_model_title": "{n} av {total} variabler har en säker effekt",
    "landing_pipeline_title": "Så blir statistiken till siffrorna på sidan",
    "landing_nav_title": "Se resultatet",
    "landing_sources_title": "Alla siffror kommer från SCB",
    # Four bare table codes. A reader could not tell which number came from
    # which source, or that the oldest unemployment years are a saved copy.
    "landing_sources_explanation": (
        "Koderna är SCB:s egna namn på tabellerna, så att den som vill kan hämta "
        "samma underlag själv."
    ),
    "source_oe0101": (
        "Beskattningsbar inkomst per invånare, alltså skattekraften, och SCB:s "
        "eget index."
    ),
    "source_be0101": (
        "Folkmängden, som ger både befolkningstillväxt och försörjningskvot."
    ),
    "source_aa0003": (
        "Den öppna arbetslösheten. De äldsta åren finns inte längre kvar hos SCB "
        "och läses från en sparad kopia i projektet."
    ),
    "source_uf0506": "Utbildningsnivån i befolkningen.",
    "source_be0401": (
        "SCB:s framskrivning av befolkningen, som avsnittet om ålder bygger på."
    ),
    "source_he0110": "Inkomst efter ålder, som också används i avsnittet om ålder.",

    # Landing page — section explanations (collapsible)
    "landing_model_explanation": (
        "Fyra strukturvariabler matas in i modellen, men de bär inte lika "
        "mycket. Mellan kommuner går bara två av dem att särskilja: "
        "utbildningsnivå, som är den klart starkaste, och öppen arbetslöshet. "
        "Försörjningskvot och befolkningstillväxt ingår som kontroller. Deras "
        "effekt går inte att skilja från noll när kommuner jämförs med "
        "varandra. Resultatet är en förklaring av kommunens läge, inte en "
        "prognos för nästa år."
    ),
    "landing_vars_explanation": (
        "Varje punkt är effekten av en variabel, mätt i indexenheter per "
        "standardavvikelse. Strecket genom punkten är ett 95-procentigt "
        "konfidensintervall. Rör strecket den streckade nollinjen går "
        "effekten inte att skilja från slumpen, och variabeln redovisas som "
        "kontroll snarare än som drivkraft."
    ),
    "landing_vars_example": (
        "**Ett scenario**"
        "\n\n"
        "Du är ekonomichef i en kommun som ligger på index 84, alltså 16 "
        "indexenheter under den genomsnittliga kommunen. Du vill veta vad den "
        "skillnaden består av innan du tar den vidare till nämnden. Diagrammet "
        "svarar på precis den frågan, men inte på frågan om vad som skulle hända "
        "om ni ändrade något."
        "\n\n"
        "**Så läser du diagrammet**"
        "\n\n"
        "Punkten är effekten av en variabel och strecket genom den är ett "
        "95-procentigt konfidensintervall."
        "\n\n"
        "Den streckade nollinjen avgör tolkningen. Ligger hela strecket på ena "
        "sidan av linjen skiljer variabeln kommuner åt. Rör strecket linjen går "
        "effekten inte att skilja från noll, och punkten ritas grå. En grå "
        "variabel finns kvar i modellen som kontroll, men den förklarar inte "
        "varför en kommun ligger högre än en annan."
        "\n\n"
        "Effekten mäts per standardavvikelse i stället för per enhet. Det behövs "
        "för att de fyra variablerna ska gå att jämföra med varandra: en "
        "försörjningskvot rör sig mellan 0,5 och 1,2 medan utbildningsandelen rör "
        "sig mellan 6 och 61 procent, så råa koefficienter säger ingenting om "
        "vilken variabel som betyder mest."
        "\n\n"
        "**Vad diagrammet säger just nu**"
        "\n\n"
        "Utbildningsandelen ligger på +10,9 indexenheter per standardavvikelse, "
        "med intervallet +6,9 till +15,0. Hela strecket ligger klart över noll. "
        "Öppen arbetslöshet ligger på -2,9 med intervallet -4,2 till -1,7, alltså "
        "helt under noll."
        "\n\n"
        "Försörjningskvoten ligger på -0,7 med intervallet -2,7 till +1,3, som "
        "omsluter noll. Räknat i råa koefficienter ser försörjningskvoten störst "
        "ut av alla fyra. Räknat i verklig effekt mellan kommuner går den inte "
        "att skilja från ingenting."
        "\n\n"
        "**Två färdiga uträkningar**"
        "\n\n"
        "Filipstad ligger 17,8 indexenheter under den genomsnittliga kommunen. "
        "Modellen hänför 14,1 till utbildningsnivån och 4,3 till arbetslösheten. "
        "Tillsammans är det 0,6 mer än hela avståndet, och de 0,6 är den "
        "oförklarade delen."
        "\n\n"
        "Danderyd ligger 108,6 enheter över, och där förklarar samma modell "
        "knappt hälften. Sambandet är starkast i mitten av fördelningen och "
        "svagast i toppen, så för de allra rikaste kommunerna ska dekomponeringen "
        "läsas med försiktighet."
        "\n\n"
        "**Det viktigaste förbehållet**"
        "\n\n"
        "Utbildningsandelen samvarierar 0,81 med skattekraften, på en skala där 1 "
        "vore ett perfekt samband och 0 inget samband alls. Sambandet är robust, "
        "men det ligger nära en omskrivning av samma sak: en befolkning med höga "
        "inkomster och en befolkning med lång utbildning är i stor utsträckning "
        "samma befolkning. Punktens läge säger alltså inte hur mycket skattekraft "
        "en utbildningssatsning skulle ge."
    ),
    "landing_vars_expander": (
        "Hur läser jag diagrammet? Med exempel"
    ),
    "landing_nav_explanation": "Två andra sidor visar resultatet.",
    "landing_nav_national_desc": (
        "Karta och tabell över alla 290 kommuner, med läge och förflyttning över "
        "fem och tio år."
    ),
    "landing_nav_kommun_desc": (
        "En kommun i taget: läget, vad som förklarar det, vilka som ligger på "
        "samma nivå och vart det väntas gå."
    ),
    # The four step boxes rendered with no heading and no explanation at all,
    # so "Rensning" and "Estimering" were labels a reader had to guess at.
    "landing_pipeline_explanation": (
        "Ingen siffra på sidan är inmatad för hand. Underlaget går genom fyra "
        "steg varje gång det uppdateras."
    ),
    "landing_step_1": "Datainsamling",
    "landing_step_2": "Rensning",
    "landing_step_3": "Estimering",
    "landing_step_4": "Förklaring",
    "landing_step_1_text": "Statistiken hämtas direkt från SCB:s öppna API.",
    "landing_step_2_text": (
        "Källorna läggs ihop till en tabell med en rad per kommun och år. "
        "Kommuner som slagits ihop eller delats sedan {first_year} rättas."
    ),
    "landing_step_3_text": (
        "Modellen skattas, och varje kommuns läge mot den genomsnittliga kommunen "
        "räknas fram."
    ),
    "landing_step_4_text": (
        "Läget delas upp på de variabler som modellen kan mäta. Den del som inte "
        "går att förklara redovisas öppet."
    ),

    # Riksöversikt
    "chart_ranking_title": "Alla {total} kommuner i ordning",
    "table_scroll_note": (
        "På en liten skärm går det att dra tabellen i sidled. Kommunens namn står "
        "kvar."
    ),

    # Kommunjämförelse
    "chart_national_avg": "Genomsnittlig kommun",
    "chart_peers_title": "Jämförbara kommuner",
    "subtitle_national": (
        "Alla 290 kommuners läge mot den genomsnittliga kommunen och deras "
        "förflyttning"
    ),

    # Choropleth tooltip
    "tooltip_population": "Befolkning",

    # SVG diagram labels (landing page)
    "svg_regression_model": "Regressionsmodell",
    "svg_decomposition": "Dekomponering av läget",
    # The flow diagram must not draw four equal drivers: two of the four are
    # not separately identified between kommuner (T1.2).
    "svg_identified_heading": "Säker effekt mellan kommuner",
    "svg_controls_heading": "Kontroller, effekten kan vara noll",
    "svg_cross_section": "Tvärsnittsmodell",
    "svg_position": "Kommunens läge",

    # ---- Position and drift: the descriptive spine (T1.1, rendered by T1.2) ----
    "position_index": "Vårt index",
    "position_index_short": "Index",
    "position_scb_index": "SCB:s index",
    "drift_5y": "Förflyttning 5 år",
    "drift_10y": "Förflyttning 10 år",
    "unit_index_points": "indexenheter",

    # Choropleth layer toggle
    "map_layer_label": "Vad kartan visar",
    "map_layer_position": "Nuvarande position",
    "map_layer_drift": "Förflyttning 5 år",
    "map_legend_position": "100 är den genomsnittliga kommunen · grönt = över, lila = under",
    "map_legend_drift": "Indexenheter, 5 år · orange = sjunkit, blått = stigit",
    "map_legend_position_full": (
        "Kommunens skattekraft i procent av den genomsnittliga kommunens. Skalan "
        "vänder vid 100: grönt betyder att kommunen ligger över genomsnittet, "
        "lila att den ligger under, och den ljusa mitten att den ligger nära. "
        "Färgen byter också vid 90 och 110, samma gränser som filtret. Att ligga "
        "under genomsnittet är ett läge, inte ett omdöme: måttet säger var "
        "kommunen står, inte om den är illa ställd. Skalan är beskuren vid 80 och "
        "130, eftersom mediankommunen ligger på 97 och den högsta på 211. En "
        "obeskuren skala skulle ge nio kommuner av tio samma färg."
    ),
    "map_legend_drift_full": (
        "Förändring i indexenheter de senaste fem åren. Orange betyder att "
        "kommunens index har sjunkit, alltså att kommunen vuxit långsammare "
        "än övriga kommuner. Det betyder inte att skattekraften minskat: en "
        "kommun kan växa i kronor varje år och ändå sjunka i index. Blått "
        "betyder att indexet stigit, alltså att kommunen vuxit snabbare än "
        "övriga. Skalan är centrerad på noll och beskuren vid fyra "
        "indexenheter åt vardera hållet."
    ),
    "index_compare_title": "Två mått på samma sak",
    "index_compare_higher": "Vårt index ligger alltid högre än SCB:s",
    "index_compare_expander": "Varför skiljer sig talen åt?",
    "index_compare_explanation": (
        "Båda mäter kommunen mot ett genomsnitt, men inte mot samma. Vårt är den "
        "genomsnittliga kommunen, SCB:s är landet som helhet."
        "\n\n"
        "**Oviktat (vårt):** medelvärdet av de 290 kommunernas värden, där varje "
        "kommun räknas en gång. Bjurholms 2 359 invånare väger lika tungt som "
        "Stockholms 995 574. För 2024 blir snittet 230 660 kr."
        "\n\n"
        "**Viktat (SCB:s riksmedelvärde):** all beskattningsbar inkomst delad med "
        "hela befolkningen, där varje invånare räknas en gång, så folkrika "
        "kommuner dominerar. För 2024 blir snittet 251 655 kr, 9,1 procent högre, "
        "eftersom de stora kommunerna är rikare än de små."
        "\n\n"
        "Större nämnare hos SCB ger lägre index för varje kommun: skillnaden är i "
        "snitt 8 indexenheter och positiv för alla 290 av 290. Men "
        "rangkorrelationen mellan måtten 0,999 säger att ordningen är nästan "
        "identisk. Det är en nivåförskjutning, inte en oenighet om vem som är "
        "rik."
        "\n\n"
        "Vi visar båda: SCB:s är den kända, citerbara siffran, men den är "
        "avrundad till hela tal och därför för trubbig för att mäta rörelse. Vårt "
        "är oavrundat, och det är det som gör förflyttning mätbar."
        "\n\n"
        "**Jämför aldrig ett tal från det ena måttet med ett tal från det "
        "andra.** 97 hos oss och 89 hos SCB är inte ett fall på 8 enheter."
    ),
    "index_compare_ours": "Vårt index (oviktat)",
    "index_compare_scb": "SCB:s index (viktat)",

    # Pick specific kommuner by name, alongside the band pills
    "kommun_filter_label": "Välj kommuner",
    "kommun_filter_placeholder": "Alla kommuner",
    "kommun_filter_help": (
        "Sök och välj en eller flera kommuner för att visa bara dem i "
        "tabellen. Lämna tomt för att visa alla."
    ),
    "kommun_filter_active": (
        "Visar {shown} av {total} kommuner. Rensa valet för att se alla."
    ),

    # Riksöversikt KPI row after the cutover
    "kpi_index_spread": "Högsta / lägsta index",
    "kpi_largest_fall_10y": "Största fall, 10 år",
    "kpi_largest_rise_10y": "Största ökning, 10 år",
    "kpi_index_spread_tooltip": (
        "Den högsta och den lägsta kommunens index, där den genomsnittliga "
        "kommunen är 100. Avståndet mellan talen visar hur olika kommunerna är: "
        "den högsta har mer än dubbelt så stor skattekraft per invånare som den "
        "lägsta."
    ),
    "kpi_largest_fall_tooltip": (
        "Den kommun vars index sjunkit mest på tio år, mätt i indexenheter. Ett "
        "fall betyder att kommunen vuxit långsammare än genomsnittet, inte att "
        "skattekraften minskat."
    ),
    "kpi_largest_rise_tooltip": (
        "Den kommun vars index stigit mest på tio år, mätt i indexenheter. "
        "Kommunen har alltså vuxit snabbare än genomsnittet."
    ),
    "kpi_cross_r2": "Modellens förklaringsgrad",
    "kpi_cross_r2_tooltip": (
        "Andel av skillnaderna i skattekraft mellan kommuner som de fyra "
        "strukturvariablerna förklarar, i tvärsnittet för {year}. Det är ett "
        "annat mått än panelmodellens R² inom kommuner, som är lågt av "
        "konstruktion och redovisas för sig på sidan Så räknas det."
    ),
    # This is where most readers meet the word "index" for the first time:
    # the glossary sits on the landing page, and a reader can arrive here
    # directly. Both the unit and the thing it is measured against are stated
    # in the sentence itself, and the two correlations now say what kind of
    # correlation they are and what scale they live on. "Sambandet är 0,99"
    # invited reading a rank correlation as a percentage.
    "national_position_summary": (
        "Index är kommunens skattekraft i procent av genomsnittet för alla 290 "
        "kommuner, där genomsnittet är 100. {high_name} ligger på {high:.0f} och "
        "har alltså {high:.0f} procent av genomsnittskommunens skattekraft per "
        "invånare, {low_name} på {low:.0f}. Rangordningen är i praktiken låst: "
        "jämför man kommunernas inbördes ordning ett år med ordningen året därpå "
        "blir rangkorrelationen 0,99, på en skala där 1 betyder exakt samma "
        "ordning och 0 betyder slumpmässig. Över tio år är den 0,93. Det som rör "
        "sig gör det långsamt, och därför visas förflyttning över fem och tio år, "
        "inte över ett."
    ),
    # "index 92 av riksgenomsnittet" left the unit implicit and read as a
    # fraction with a missing denominator. The comparison is now spelled out.
    "kommun_position_lead": (
        "{kommun} ligger på index <strong>{position}</strong>, alltså "
        "{position} procent av genomsnittet för alla 290 kommuner. Sedan "
        "{since} har kommunen flyttat sig <strong>{drift} "
        "indexenheter</strong>."
    ),
    "kommun_position_lead_no_drift": (
        "{kommun} ligger på index <strong>{position}</strong>, alltså "
        "{position} procent av genomsnittet för alla 290 kommuner."
    ),
    "kommun_kpi_explanation": (
        "De fyra talen hör ihop två och två. De första två är samma sak mätt "
        "på två sätt, och i båda är 100 genomsnittet: vårt index jämför med "
        "genomsnittet av de 290 kommunerna, SCB:s med riksmedelvärdet där "
        "varje invånare väger lika mycket. De sista två är förflyttning, "
        "alltså hur många indexenheter kommunen flyttat sig på fem "
        "respektive tio år. Ett minustal betyder att kommunen vuxit "
        "långsammare än genomsnittet, inte att skattekraften minskat."
    ),
    "chart_position_history": "Position över tid",
    "chart_position_history_note": (
        "Linjen visar vårt oviktade index, samma mått som det första "
        "nyckeltalet ovanför. SCB:s index ligger något lägre och ritas inte "
        "här."
    ),
    "explain_position_history_expander": "Hur läser jag diagrammet?",
    "explain_position_history_text": (
        "Linjen är kommunens skattekraft i procent av genomsnittet av de 290 "
        "kommunerna, ett år i taget. Den tunna linjen vid 100 är det "
        "genomsnittet, och den ligger på 100 varje år av konstruktion. Diagrammet "
        "visar alltså inte om kommunen fått mer pengar, utan om den flyttat sig "
        "i förhållande till de andra kommunerna."
        "\n\n"
        "**Exempel**: en linje som ligger stilla på 92 betyder att kommunen legat "
        "8 indexenheter under genomsnittet hela perioden, alltså på 92 procent "
        "av det, även om skattekraften i kronor stigit varje år. En linje som "
        "lutar nedåt betyder att kommunen vuxit långsammare än de andra. "
        "Diagrammet under fliken Kronor visar samma kommun i kronor, och de två "
        "kan mycket väl peka åt olika håll."
    ),
    "axis_index": "Index (genomsnittet av 290 kommuner = 100)",

    # Decomposition of the position gap (T2.2)
    "decomp_position_title": "Vad förklarar kommunens läge?",
    "decomp_controls_title": "Ingår i modellen, går inte att särskilja",
    "decomp_controls_explanation": (
        "Försörjningskvot och befolkningstillväxt ingår i modellen som "
        "kontrollvariabler, men mellan kommuner går deras effekt inte att "
        "skilja från noll: konfidensintervallen omsluter noll i varje år 2021 "
        "till {year}. De visas därför som siffror, inte som staplar. En "
        "stapel skulle påstå en säkerhet som inte finns."
    ),
    "decomp_residual_note": (
        "Modellen är linjär och träffar sämst i toppen av fördelningen. För de "
        "allra rikaste kommunerna är en stor del av avvikelsen oförklarad."
    ),

    # Coefficients shown on a comparable scale (T2.1)
    "landing_vars_scale_note": (
        "Effekterna visas per standardavvikelse, inte per enhet. Råa "
        "koefficienter går inte att jämföra med varandra när variablerna mäts "
        "i olika enheter. En försörjningskvot rör sig mellan 0,5 och 1,2 "
        "medan utbildningsandelen rör sig mellan 6 och 61 procent."
    ),
    "axis_beta_sd": "Effekt i indexenheter per standardavvikelse",
    "vars_table_ci": "Effekt per standardavvikelse, 95 % KI",
    "vars_table_effect": "Effekt",
    "vars_table_interval": "Intervall (95 %)",
    "decomp_contribution_col": "Bidrag för kommunen (indexenheter)",
    "vars_table_identified": "Går att särskilja",
    "identified_yes": "Ja",
    "identified_no": (
        "Nej, intervallet omsluter noll"
    ),
    "vintage_note": (
        "Läge och förflyttning går till {position_year}. Utbildning, arbetslöshet "
        "och de andra variablerna går till {analysis_year}, eftersom "
        "arbetslösheten inte finns för senare år."
    ),
    "col_with_year": "{label} ({year})",

    "index_scatter_note": (
        "Varje punkt är en kommun. Den streckade linjen är där måtten skulle "
        "sammanfalla. Alla 290 ligger ovanför den. Skillnaden är systematisk "
        "och beror på nämnaren, inte på att någon av dem är fel."
    ),
    "index_diff": "Skillnad",
    "axis_our_index": "Vårt index (oviktat)",
    "axis_scb_index": "SCB:s index (viktat)",

    # The forecast and its track record (T3.2, T3.3).  The panel is permanent
    # and needs no interaction: a dashboard that shows its own hit rate is
    # worth more than one showing an untested number, and it is the standing
    # defence against this project repeating its own history.
    "forecast_title": "Prognos: förflyttning {horizon} år framåt",
    "forecast_lead": (
        "Hur många indexenheter kommunen väntas flytta sig de närmaste "
        "{horizon} åren, utifrån strukturvariablerna som de ser ut i dag. "
        "Intervallet rymmer utfallet i ungefär {coverage} fall av 100, och "
        "bygger på hur fel prognosen faktiskt haft när den prövats mot "
        "verkliga år, inte på en teoretisk formel. Rymmer intervallet noll "
        "vet vi inte åt vilket håll kommunen är på väg."
    ),
    "forecast_col": "Prognos {horizon} år",
    "forecast_interval_col": "Intervall",
    "backtest_title": "Prognosens träffsäkerhet",
    "forecast_heading": "Prognosen är bättre än en gissning, men inte mycket",
    "backtest_lead": (
        "Prognosen är testad mot utfall som den inte fått se: modellen skattas "
        "om vid varje startår och jämförs med vad som faktiskt hände "
        "{horizon} år senare. {origins} startår, {n} kommunår."
    ),
    "backtest_spearman": "Hur väl ordningen stämmer",
    "backtest_rmse": "Medelfel (RMSE)",
    "backtest_naive": "Jämförelse: gissa genomsnittet",
    "backtest_persistence": "Jämförelse: anta att trenden fortsätter",
    "backtest_coverage_sentence": (
        "Intervallets träffsäkerhet: i efterhandstestet hamnade det verkliga "
        "utfallet inom intervallet i {measured} av fallen, mot de {nominal} "
        "intervallet är byggt för. Ligger de två talen nära varandra lovar "
        "intervallet ungefär så mycket som det håller."
    ),
    "backtest_spearman_tooltip": (
        "Hur väl prognosens ordning mellan kommuner stämmer med den verkliga "
        "ordningen, på en skala från 0 till 1. 1 betyder exakt rätt ordning, "
        "0 betyder att ordningen var slumpmässig."
    ),
    "backtest_rmse_tooltip": (
        "Genomsnittligt fel i indexenheter när prognosen jämförs med vad som "
        "faktiskt hände. Lägre är bättre, och talet säger ingenting ensamt: det "
        "ska läsas mot de två jämförelserna."
    ),
    "backtest_naive_tooltip": (
        "Samma fel för den enklaste tänkbara prognosen: att varje kommun rör "
        "sig lika mycket som genomsnittet av alla kommuner gjorde senast. "
        "Slår modellen inte det här talet är den inte värd att använda."
    ),
    "backtest_persistence_tooltip": (
        "Samma fel för prognosen att kommunens rörelse de senaste fem åren "
        "upprepas de kommande fem. Det är den svårare av de två "
        "jämförelserna."
    ),
    # The verdict is where the numbers above are put in proportion. Four
    # scores and a coverage figure mean nothing to a reader who does not know
    # how large a five-year movement usually is, so the comparison is made
    # here instead of left to them.
    "backtest_verdict_better": (
        "Modellen slår båda jämförelserna, men marginalen är liten och talen "
        "ska läsas med det i minnet. Medelfelet är {rmse} indexenheter medan "
        "den typiska kommunen bara flyttar sig {typical} indexenheter på fem "
        "år: felet är alltså större än rörelsen det ska mäta. "
        "Rangkorrelationen {rho} säger samma sak om ordningen, som till stor "
        "del förblir oförutsägbar, och för {spans_zero} av {total} kommuner "
        "rymmer intervallet noll, alltså vet vi inte ens åt vilket håll de är "
        "på väg. Använd prognosen för att skilja de tydliga fallen från "
        "varandra, inte som ett tal att planera mot."
    ),
    "backtest_caveat": (
        "Den tidigare prognosen i det här projektet redovisades aldrig mot "
        "utfall. När den till slut testades hamnade korrelationen på 0,02, där +1 "
        "vore en perfekt träff och 0 ingen alls. Medelfelet blev 1,51 "
        "procentenheter, mot 0,97 för att bara gissa genomsnittet, och de tre "
        "klasserna skilde sig inte åt i utfallet: låg 4,74 %, medel 4,52 %, hög "
        "4,68 %. Måttet är borttaget från sidorna. Därför står de här talen "
        "alltid med: om prognosen försämras syns det här."
    ),

    "within_section_guide_expander": "Hur läser jag tabellen? Med exempel",
    "within_section_guide": (
        "**Ett scenario**"
        "\n\n"
        "Du är controller och har sett att kommunens öppna arbetslöshet steg "
        "med en procentenhet förra året. Frågan du får är vad det betyder för "
        "skattekraften. Tabellen här svarar på den frågan, och det är en "
        "annan fråga än den som resten av sidan svarar på."
        "\n\n"
        "**Så läser du tabellen**"
        "\n\n"
        "Koefficienten säger hur skattekraftstillväxten förändras när "
        "variabeln ändras med en enhet i just den här kommunen, jämfört med "
        "kommunens egen normalnivå. Variablerna mäts året före tillväxten, "
        "eftersom sambandet är starkast med ett års fördröjning."
        "\n\n"
        "**Vad tabellen säger just nu**"
        "\n\n"
        "Arbetslösheten har koefficienten -0,106. En procentenhets högre "
        "arbetslöshet ett år hänger alltså ihop med ungefär 0,11 "
        "procentenheters lägre skattekraftstillväxt året därpå, inom samma "
        "kommun. Det är det starkaste och mest tillförlitliga sambandet i "
        "tabellen."
        "\n\n"
        "Försörjningskvoten har koefficienten -3,80, men den mäts som en kvot "
        "och inte i procent. En förändring på 0,1 motsvarar därför ungefär "
        "0,38 procentenheters lägre tillväxt, inte 3,8."
        "\n\n"
        "**Kolumnen Signifikans**"
        "\n\n"
        "Stjärnorna säger hur säkert sambandet är. Tre stjärnor betyder att "
        "ett samband så starkt skulle uppstå av ren slump i mindre än ett "
        "fall av tusen, två stjärnor i mindre än ett av hundra och en stjärna "
        "i mindre än fem av hundra. Står det ej sign. går sambandet inte att "
        "skilja från noll, och raden ska läsas som att vi inte vet."
        "\n\n"
        "**Varför den här tabellen inte kan rangordna kommuner**"
        "\n\n"
        "Modellen räknar bort allt som ligger fast för en kommun: geografi, "
        "näringsliv, historia. Kvar blir hur kommunen avviker från sig själv "
        "över tid. Eftersom 98 procent av skillnaderna i skattekraft ligger "
        "mellan kommuner och inte inom dem, är det just den variation som "
        "räknas bort här. Rangordningen kommer i stället från "
        "tvärsnittsmodellen högre upp på sidan."
        "\n\n"
        "Modellen förklarar 3,6 procent av variationen inom kommuner. Det "
        "låter lite och är förväntat: det mesta som händer med en kommuns "
        "skattekraft ett enskilt år är nationell konjunktur, och även den är "
        "borträknad."
    ),
    "decomp_guide_expander": "Hur läser jag diagrammet? Med exempel",
    "decomp_guide": (
        "**Ett scenario**"
        "\n\n"
        "Din kommun ligger under den genomsnittliga kommunen och nämnden vill "
        "veta varför. Diagrammet delar upp avståndet i de delar modellen kan "
        "hänföra till en orsak, och redovisar öppet hur stor del den inte kan "
        "förklara."
        "\n\n"
        "**Så läser du diagrammet**"
        "\n\n"
        "Staplarna mäts i indexenheter, samma enhet som kommunens läge. Lägg ihop "
        "dem och du får hela avståndet till den genomsnittliga kommunen. Den grå "
        "stapeln är det oförklarade: den del som de fyra variablerna inte "
        "förklarar."
        "\n\n"
        "**En färdig uträkning**"
        "\n\n"
        "Östra Göinge ligger 13,5 indexenheter under den genomsnittliga kommunen. "
        "Modellen hänför 9,2 till utbildningsnivån och 4,8 till arbetslösheten. "
        "Tillsammans är det knappt en halv enhet mer än hela avståndet, och den "
        "skillnaden är den oförklarade delen. Nästan hela avståndet går alltså "
        "att peka på."
        "\n\n"
        "**Vad du inte kan läsa ut**"
        "\n\n"
        "Att utbildningsstapeln är lång betyder inte att en utbildningssatsning "
        "ger motsvarande skattekraft. Utbildningsnivå och skattekraft är till "
        "stor del två mätningar av samma sak."
        "\n\n"
        "Modellen är dessutom linjär och träffar sämst i toppen av fördelningen. "
        "För de allra rikaste kommunerna är en stor del av avvikelsen residual, "
        "och då säger uppdelningen mindre."
    ),
    "forecast_guide_expander": "Vad betyder prognosen för min kommun?",
    "forecast_guide": (
        "**Ett scenario**"
        "\n\n"
        "Du planerar på fem års sikt och vill veta om kommunen är på väg att "
        "sjunka i förhållande till andra kommuner. Prognosen ger ett svar, och "
        "lika viktigt ger den ett intervall som säger hur säkert svaret är."
        "\n\n"
        "**Så läser du prognosen**"
        "\n\n"
        "Talet är hur många indexenheter kommunen väntas flytta sig på fem år. "
        "Intervallet rymmer utfallet i ungefär fyra fall av fem, och det bygger "
        "på hur fel prognosen faktiskt haft tidigare, inte på en teoretisk "
        "formel."
        "\n\n"
        "**Två kommuner som skiljer sig åt**"
        "\n\n"
        "Solna har prognosen +4,7 med intervallet +2,2 till +6,9. Hela "
        "intervallet ligger över noll, så riktningen är tydlig."
        "\n\n"
        "Högsby har prognosen +0,2 med intervallet -2,4 till +2,4. Intervallet "
        "omsluter noll. Den ärliga slutsatsen är att vi inte vet åt vilket håll "
        "Högsby är på väg, och det är värt att veta innan man planerar som om man "
        "visste."
        "\n\n"
        "**Hur bra är prognosen?**"
        "\n\n"
        "Rangkorrelationen 0,31 betyder att den får ordningen ungefär rätt, men "
        "långt ifrån helt rätt. Den slår båda jämförelserna: medelfelet är 2,1 "
        "mot 2,3 för att gissa genomsnittet och 2,9 för att anta att trenden "
        "fortsätter. Använd den som en av flera ingångar, inte som ett facit."
    ),
    "peers_guide_expander": "Vad visar kolumnerna?",
    "peers_guide": (
        "**Vad tabellen visar**"
        "\n\n"
        "De fem kommuner som ligger närmast din i skattekraft. Urvalet görs "
        "enbart på läge, inte på storlek, geografi eller näringsliv. Poängen är "
        "att se hur kommuner på samma nivå kan ha hamnat där av olika skäl."
        "\n\n"
        "**Kolumnerna**"
        "\n\n"
        "**Kommun** och **Län** anger vilken kommun raden gäller."
        "\n\n"
        "**Index ({position_year})** är kommunens skattekraft i procent av den "
        "genomsnittliga kommunens. Talet är från {position_year}, det senaste år "
        "skattekraften finns."
        "\n\n"
        "**Förflyttning 5 år** är hur många indexenheter kommunen flyttat sig de "
        "senaste fem åren. Plus betyder att kommunen stigit i förhållande till de "
        "andra, minus att den sjunkit."
        "\n\n"
        "**Arbetslöshet ({analysis_year})** och **Utbildning ({analysis_year})** "
        "är två av de strukturvariabler som förklarar läget. De är från "
        "{analysis_year} därför att arbetslöshetsstatistiken inte finns för "
        "senare år, medan skattekraften gör det."
        "\n\n"
        "**Så använder du tabellen**"
        "\n\n"
        "Om grannarna har samma index men klart högre utbildningsandel står din "
        "kommun på samma nivå av andra skäl än de gör. Det är en bra öppning för "
        "en jämförelse, inte ett svar i sig."
    ),

    # Within-time inference panel (METHODOLOGY §13.4).
    # The two-way FE model answers a different question than the ranking and
    # must be shown under its own heading, physically separated from it.
    "within_section_title": "Samband inom kommuner över tid",
    "within_section_lead": (
        "Panelmodellen med kommun- och årseffekter svarar på en annan fråga än "
        "jämförelsen mellan kommuner: när förhållandena i en enskild kommun "
        "förändras över tid, hur hänger det samman med kommunens "
        "skattekraftstillväxt? Kommunens egna, tidsoberoende egenskaper och "
        "alla nationella konjunktursvängningar är borträknade."
    ),
    "within_section_spec": (
        "Variablerna mäts året före tillväxten. Sambandet är genomgående starkare "
        "så: för arbetslösheten är korrelationen inom kommuner -0,50 med ett års "
        "fördröjning, mot -0,18 när båda mäts samma år. Det beror på att "
        "skattekraften publiceras med två års eftersläpning. Modellen som mäter "
        "allt samma år används som kontroll."
    ),
    "within_section_caveat": (
        "Koefficienterna jämför varje kommun med sig själv över tid. De kan "
        "inte rangordna kommuner och förklarar inte varför en kommun ligger "
        "högre än en annan. 98 % av skillnaderna i skattekraft finns mellan "
        "kommuner, och just den variationen räknar den här modellen bort."
    ),
    "footer_updated": "Senast uppdaterad",
    "help_aria": "Ord och begrepp i det här avsnittet",

    # Units (use these everywhere)
    "unit_sek": "kr",

    # Concept explanation (landing page, collapsible)
    # One expander where there were two. "Vad är skattekraft" and "Hur
    # använder jag sidorna" are halves of the same first question, and a
    # reader had to open both to get an answer. The four persona scenarios
    # went with the merge: they restated the same point four times.
    "concept_skattekraft_expander": "Vad är skattekraft, och hur använder jag sidorna?",
    "concept_skattekraft_text": (
        "**Skattekraft** är den beskattningsbara förvärvsinkomsten per invånare, "
        "alltså underlaget kommunen tar ut sin skatt på. Den avgör i praktiken "
        "vad kommunen har råd att erbjuda sina invånare."
        "\n\n"
        "Skillnaderna är enorma: 2027 hade Danderyd 542 000 kr per invånare medan "
        "Högsby, den lägsta kommunen, hade 207 000 kr, alltså index 211 "
        "respektive 81. Utjämningssystemet kompenserar delvis, men den "
        "underliggande skattekraften avgör kommunens handlingsutrymme."
        "\n\n"
        "### Så använder du sidorna"
        "\n\n"
        "**Din kommun** tar en kommun i taget: läget över tid, vad som förklarar "
        "det och vilka kommuner som ligger på samma nivå. **Riksöversikt** visar "
        "alla 290 kommuner på karta och i tabell, med läge och förflyttning. **Så "
        "räknas det**, den här sidan, visar modellen, variablerna och hur "
        "statistiken blir till siffrorna."
        "\n\n"
        "Filtret **Kommunens läge** på Riksöversikt begränsar vyn till ett "
        "indexintervall: under 90, 90 till 110, eller över 110. Det är ett "
        "observerat läge, inte en prognos, så antalet kommuner i varje band "
        "ändras när verkligheten gör det."
        "\n\n"
        "Frågetecknet bredvid en rubrik förklarar de ord just det avsnittet "
        "använder. På första sidan står samma förklaringar under Begrepp."
        "\n\n"
        "**Vad sidorna inte gör:** de rangordnar inte kommuner efter förväntad "
        "kris. De visar var kommunerna står, åt vilket håll de rört sig, och vad "
        "som statistiskt förklarar skillnaderna. Femårsprognosen redovisas alltid "
        "tillsammans med sitt eget träffsäkerhetstest."
    ),
    "vars_table_variable": "Variabel",
    "vars_table_coef": "Koefficient",
    "vars_table_sig": "Signifikans",

    # Graph explanations (collapsible, standardized)
    "explain_choropleth_expander": "Hur läser jag kartan?",
    "explain_choropleth_text": (
        "Kartan visar alla 290 kommuner. Vad färgen betyder beror på vilket lager "
        "du valt ovanför kartan. Båda skalorna vänder på mitten, men de vänder "
        "vid olika tal och i olika färger, så att du ser vilket lager som är på "
        "skärmen. Nuvarande position är en nivå och vänder vid 100: grönt över "
        "den genomsnittliga kommunen, lila under, ljust nära. Skalan är beskuren "
        "vid 80 och 130 eftersom mediankommunen ligger på 97 och den högsta på "
        "211. Förflyttning 5 år är en förändring med ett tecken och vänder vid "
        "noll: orange betyder att kommunens index sjunkit i förhållande till de "
        "andra, blått att det stigit."
        "\n\n"
        "Exempel: i positionslagret framträder Stockholmsregionen grön och delar "
        "av inlandet lila, nivåskillnader som ligger fast över decennier. I "
        "förflyttningslagret ser samma karta helt annorlunda ut, eftersom en "
        "kommun kan ligga lågt och ändå stiga i index. Håll muspekaren över en "
        "kommun för att se båda talen."
    ),
    "explain_histogram_expander": "Hur läser jag fördelningen?",
    "explain_histogram_text": (
        "Histogrammet visar samma storhet som kartan och byter när du byter "
        "lager. Varje stapel är ett intervall, och höjden anger hur många av de "
        "290 kommunerna som hamnar där. Staplarna har samma färger som kartan, så "
        "en stapel och de kommuner den räknar har samma nyans. Den streckade "
        "linjen markerar den genomsnittliga kommunen: index 100 för en nivå, noll "
        "för en förflyttning. Den heldragna gröna linjen markerar medianen, "
        "alltså den mittersta kommunen."
        "\n\n"
        "Exempel: i positionslagret är fördelningen kraftigt högerskev. De flesta "
        "kommuner ligger tätt mellan 85 och 110, och en tunn svans sträcker sig "
        "upp mot 211. Därför ligger medianen under 100 fastän medelvärdet är 100 "
        "per konstruktion, och därför är färgskalan beskuren. Utan beskärning "
        "skulle nio kommuner av tio få samma färg. Kommuner utanför skalan räknas "
        "in i ytterstaplarna, som säger det när du håller muspekaren över dem."
    ),
    # Histogram bin labels.  The end bins also hold every kommun outside
    # the scale, so they are named for what they contain rather than for
    # the interval they happen to span.
    "hist_bin_range": "{low} till {high}",
    "hist_bin_low": "{high} och lägre",
    "hist_bin_high": "{low} och högre",
    "hist_median": "Median {value}",
    "explain_trend_expander": "Hur läser jag trenddiagrammet?",
    # The span was written as "2010 till 2024" and the chart has plotted to
    # 2027 since skattekraft gained two years. It is formatted from the panel.
    "explain_trend_text": (
        "Linjediagrammet visar den valda kommunens skattekraft per invånare i "
        "kronor, från {first_year} till {last_year}, jämfört med genomsnittet av "
        "alla kommuner (streckad linje). Här är talen kronor och inte index, så "
        "diagrammet visar den faktiska nivån och inte kommunens placering. Ligger "
        "kommunens linje under den streckade har den lägre skattekraft per "
        "invånare än en genomsnittskommun."
        "\n\n"
        "Talen är nominella och inte inflationsjusterade, så en del av lutningen "
        "är prisökningar snarare än ökad köpkraft: genomsnittet av kommunerna "
        "steg 58 procent mellan 2010 och 2027. Diagrammet under fliken Läge är "
        "däremot opåverkat av inflation, eftersom kommunen och genomsnittet "
        "alltid räknas om i samma års kronor."
        "\n\n"
        "**Exempel**: om linjen lutar uppåt men inte lika brant som den "
        "streckade, växer kommunen men långsammare än de andra. Då stiger "
        "kronorna samtidigt som indexet sjunker, och det är just därför de två "
        "diagrammen på sidan kan peka åt olika håll."
    ),

    "explain_ranking_expander": "Hur läser jag tabellen?",
    "explain_ranking_text": (
        "Tabellen listar alla 290 kommuner sorterade efter position, högst först. "
        "Den visar båda indexmåtten, skillnaden mellan dem, förflyttningen över "
        "fem och tio år samt femårsprognosen med sitt intervall."
        "\n\n"
        "Exempel: en kommun med index 88 och förflyttning -2,4 ligger under den "
        "genomsnittliga kommunen och har sjunkit ytterligare de senaste fem åren. "
        "En kommun med index 88 och +1,1 ligger lika lågt men rör sig uppåt. "
        "Samma nivå, olika riktning, och det är skillnaden tabellen finns för att "
        "visa. Klicka på en kolumnrubrik för att sortera om."
    ),
    "compare_label": "Jämför med andra kommuner",
    "compare_placeholder": "Välj en eller flera kommuner",

    # Coefficient table — significance label for non-significant results
    "sig_not_significant": "ej sign.",

    # Choropleth — missing GeoJSON warning
    "choropleth_missing_geojson": (
        "GeoJSON-fil saknas. Kör scripts/download_geojson.py för att "
        "ladda ned kommunkartan."
    ),

}

# ---------------------------------------------------------------------------
# Glossary
#
# Terms like indexenheter, förflyttning and konfidensintervall appear dozens of
# times across the app.  They used to be defined in one expander on one page,
# which meant a reader who met "försörjningskvot" under a chart had to leave
# the chart to find out what it was.  Each term now travels to the sections
# that use it, behind a '?' beside the heading (components.help_badge).
#
# The idiom "tappa mark" stays retired here as everywhere else: it reads as
# losing territory or as the tax base shrinking, and it means neither.
# ---------------------------------------------------------------------------

class Term(NamedTuple):
    """One glossary entry: the word, and what it means without jargon."""

    title: str
    text: str

GLOSSARY: dict[str, Term] = {
    "framskrivning": Term(
        "Framskrivning",
        "SCB:s beräkning av hur många invånare det blir i varje ålder om "
        "mönstren för födda, döda och flyttningar fortsätter. Den är säkrare "
        "för hela landet än för en liten kommun, och säkrare för dem som "
        "redan är födda än för barnen.",
    ),
    "skattekraft": Term(
        "Skattekraft",
        "den beskattningsbara förvärvsinkomsten per invånare. Det är "
        "underlaget kommunen tar ut sin kommunalskatt på, och därmed grunden "
        "för vad den har råd med.",
    ),
    "index": Term(
        "Index och indexenheter",
        "för att kunna jämföra kommuner räknas skattekraften om till ett "
        "index där genomsnittet är 100. En kommun med index 80 har 80 procent "
        "av genomsnittets skattekraft. Skillnaden mellan två indextal mäts i "
        "indexenheter: från 80 till 84 är fyra indexenheter.",
    ),
    "forflyttning": Term(
        "Förflyttning",
        "hur mycket kommunens index har ändrats under en period, mätt i "
        "indexenheter. Ett minustal betyder att kommunen vuxit långsammare än "
        "genomsnittet. Det betyder inte att skattekraften har minskat: en kommun "
        "kan öka sin skattekraft i kronor varje år och ändå sjunka i index, om "
        "övriga kommuner ökar mer.",
    ),
    "tva_genomsnitt": Term(
        "Två genomsnitt som inte är samma sak",
        "vårt index jämför med genomsnittet av de 290 kommunerna, där varje "
        "kommun väger lika mycket. SCB:s index jämför med riksmedelvärdet, "
        "där varje invånare väger lika mycket, så folkrika kommuner drar upp "
        "det. Därför ligger vårt tal alltid något högre. Ett tal från det ena "
        "måttet ska aldrig jämföras med ett tal från det andra.",
    ),
    "arbetsloshet": Term(
        "Öppen arbetslöshet",
        "andelen av invånarna i arbetsför ålder som är inskrivna som "
        "arbetslösa utan att delta i något program. Ordet öppen betyder just "
        "att program inte räknas med.",
    ),
    "forsorjningskvot": Term(
        "Försörjningskvot",
        "antalet invånare under 20 år plus antalet över 64 år, delat med "
        "antalet mellan 20 och 64. Kvoten 1,0 betyder att det går en person "
        "utanför arbetsför ålder på varje person i arbetsför ålder.",
    ),
    "befolkningstillvaxt": Term(
        "Befolkningstillväxt",
        "hur många procent folkmängden ändrats sedan året innan.",
    ),
    "utbildning": Term(
        "Andel eftergymnasialt utbildade",
        "andelen av invånarna 25 till 64 år som har minst tre års utbildning "
        "efter gymnasiet.",
    ),
    "standardavvikelse": Term(
        "Standardavvikelse",
        "ett mått på hur mycket kommunerna skiljer sig åt i en variabel. En "
        "effekt per standardavvikelse betyder: så här mycket skiljer sig "
        "indexet om man jämför en kommun med en annan som ligger ett normalt "
        "kliv högre i just den variabeln. Måttet behövs för att variabler i "
        "olika enheter ska gå att jämföra.",
    ),
    "konfidensintervall": Term(
        "Konfidensintervall",
        "det spann som det sanna värdet rimligen ligger inom. Vi visar "
        "95-procentiga intervall. Innehåller intervallet noll kan vi inte "
        "påstå att effekten finns alls.",
    ),
    "korrelation": Term(
        "Korrelation",
        "hur starkt två tal följer varandra, på en skala från -1 till +1. "
        "Noll betyder inget samband alls. Det är inte procent: 0,81 betyder "
        "inte 81 procent av någonting.",
    ),
    "rangkorrelation": Term(
        "Rangkorrelation",
        "hur lika två rangordningar är, på en skala från 0 till 1. 1 betyder "
        "exakt samma ordning, 0 att ordningen är slumpmässig. Den säger "
        "ingenting om hur stora talen är, bara om vem som kommer före vem.",
    ),
    "kontrollvariabel": Term(
        "Kontrollvariabel",
        "en variabel som finns med i modellen men vars effekt inte går att "
        "skilja från noll. Den redovisas som en siffra i stället för som en "
        "stapel, eftersom en stapel skulle se säkrare ut än den är.",
    ),
    "residual": Term(
        "Oförklarat",
        "den del av kommunens avvikelse som modellen inte förklarar. Är den stor "
        "avgör något annat än de fyra variablerna läget. Kallas också residual.",
    ),
    "prognos": Term(
        "Prognos och intervall",
        "prognosen är hur många indexenheter kommunen väntas flytta sig på "
        "fem år. Intervallet visar hur osäker siffran är, och bygger på hur "
        "fel prognosen faktiskt haft när den testats mot verkliga utfall.",
    ),
    "traffsakerhet": Term(
        "Träffsäkerhet",
        "hur väl prognosen träffat historiskt. Den mäts på två sätt: hur väl "
        "den får ordningen mellan kommuner rätt, och hur stort medelfelet är "
        "jämfört med att bara gissa genomsnittet.",
    ),
}

# ---------------------------------------------------------------------------
# Number formatting helpers (PRD §9)
# ---------------------------------------------------------------------------

def format_sek(value: float) -> str:
    """Format integer SEK with narrow no-break space thousands separator.

    Args:
        value: Numeric value in SEK.

    Returns:
        Formatted string like '271\u202f000 kr'.
    """
    return f"{int(round(value)):,}".replace(",", "\u202f") + " kr"

def format_change(value: float) -> str:
    """A change in whole percent with its sign, as '+43 %'. Zero has no sign."""
    whole = int(round(value))
    return f"{whole:+d} %" if whole else "0 %"


def format_pct(value: float, decimals: int = 1) -> str:
    """Format percentage with comma decimal separator and % suffix.

    Args:
        value: Numeric percentage value (e.g. 2.3 for 2.3%).
        decimals: Number of decimal places.

    Returns:
        Formatted string like '2,3 %'.
    """
    return f"{value:.{decimals}f}".replace(".", ",") + " %"

def format_signed_pct(value: float, decimals: int = 1) -> str:
    """Format signed percentage with explicit + or - sign.

    Args:
        value: Numeric percentage value.
        decimals: Number of decimal places.

    Returns:
        Formatted string like '+2,3 %' or '-1,8 %'.
    """
    return f"{value:+.{decimals}f}".replace(".", ",") + " %"

#: How many decimals each displayed quantity carries.  Collected here because
#: the same number was previously shown three different ways: relative position
#: appeared as "79,9" on one card, "80" in a selector and "208.1" in a table,
#: and the effect chart said "-2,9" where the table beside it said "-2,93".
#: More decimals than the measurement supports reads as false precision.
DISPLAY_DECIMALS = {
    "index": 0,         # an index point is the meaningful unit; SCB rounds too
    "index_points": 1,  # movements are small, so the first decimal is signal
    "effect": 1,        # same unit as the index; the interval denies more
    "rate": 1,          # unemployment, education share
    "correlation": 2,   # 0,33 against 0,3 matters at this scale
    "error": 1,         # RMSE; 2,11 implies precision the backtest lacks
    "share": 0,         # R2 and coverage, shown as whole percent
}

def format_index(value: float) -> str:
    """Format a position index for display: whole numbers, no sign.

    Args:
        value: Index where the unweighted national mean is 100.

    Returns:
        Formatted string like '208'.
    """
    return f"{value:.{DISPLAY_DECIMALS['index']}f}"

def format_index_fine(value: float) -> str:
    """Format a position index with one decimal.

    Whole numbers hide the difference between neighbours: five kommuner around
    the middle all read 101. Used where kommuner are compared one by one.
    """
    return f"{value:.1f}".replace(".", ",")


def format_effect(value: float) -> str:
    """Format an effect per standard deviation, signed.

    Args:
        value: Effect in index points.

    Returns:
        Formatted string like '+10,9'.
    """
    return _signed(value, DISPLAY_DECIMALS["effect"])

def format_interval(low: float, high: float) -> str:
    """Format a confidence interval, with no dash between the bounds.

    Args:
        low: Lower bound.
        high: Upper bound.

    Returns:
        Formatted string like '+6,9 till +15,0'.
    """
    return f"{format_effect(low)} till {format_effect(high)}"

def format_index_points(value: float, decimals: int = 1) -> str:
    """Format a signed movement in index points.

    Drift is a difference in index points, not a growth rate — "Filipstad fell
    1,2 indexenheter" is a statement about position relative to the country,
    not about its tax base shrinking (METHODOLOGY §2.7).

    Args:
        value: Movement in index points.
        decimals: Number of decimal places.

    Returns:
        Formatted string like '+1,2' or '-0,4'.
    """
    return _signed(value, decimals)

_NUMBER_WORDS = (
    "noll", "en", "två", "tre", "fyra", "fem", "sex",
    "sju", "åtta", "nio", "tio", "elva", "tolv",
)


def number_word(n: int) -> str:
    """A small count in words, as Swedish text writes it; from 13 in digits."""
    return _NUMBER_WORDS[n] if 0 <= n < len(_NUMBER_WORDS) else str(n)


def _signed(value: float, decimals: int) -> str:
    """Format a signed number, without producing a negative zero.

    A movement that rounds to nothing rendered as "-0,0", which reads as a
    fall that is not there. Zero carries no direction, so it carries no sign.

    Args:
        value: The number to format.
        decimals: Digits after the comma.

    Returns:
        Formatted string like '+1,3', '-0,4' or '0,0'.
    """
    rounded = round(value, decimals)
    if rounded == 0:
        return f"{0:.{decimals}f}".replace(".", ",")
    return f"{rounded:+.{decimals}f}".replace(".", ",")

# ---------------------------------------------------------------------------
# Position bands
# ---------------------------------------------------------------------------

class PositionBand(NamedTuple):
    """One band of relative position, used for filtering and for legends.

    These replaced the risk-class quintiles at the T1.2 cutover. The quintiles
    cut a forecast that scored r = +0.016 against realised growth, and they
    were relative by construction — exactly 58 kommuner were always "hög risk",
    even in a year when every tax base grew. A band is a cut of an observed
    level, so it means what it says and its membership can change.
    """

    key: str
    lower: float
    upper: float
    label: str

#: Contiguous and exhaustive: every kommun falls in exactly one band. The cuts
#: sit at 90 and 110 because the middle band then holds roughly the central
#: two-thirds of kommuner (the median sits at 97).
POSITION_BANDS: tuple[PositionBand, ...] = (
    PositionBand("low", float("-inf"), 90.0, SWEDISH_LABELS["band_low"]),
    PositionBand("mid", 90.0, 110.0, SWEDISH_LABELS["band_mid"]),
    PositionBand("high", 110.0, float("inf"), SWEDISH_LABELS["band_high"]),
)

def classify_position(index: float) -> PositionBand | None:
    """Return the band a relative-position index falls in.

    Args:
        index: Relative position, the unweighted mean of the 290 kommuner = 100.

    Returns:
        The matching band, or None when the value is missing.
    """
    if index is None or index != index:  # NaN
        return None
    for band in POSITION_BANDS:
        if band.lower <= index < band.upper:
            return band
    return None
