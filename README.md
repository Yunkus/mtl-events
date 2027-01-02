# Montreal Events calendar

Scrapes upcoming events from a list of Montreal venues twice a day (4:43 a.m. and 3:43 p.m., Montreal time) and publishes:

- `docs/index.html` – a filterable web page
- one calendar feed per tab (the page no longer has a Subscribe button; add a feed's URL to Google / Apple / Outlook Calendar by hand):
  `music.ics` (Music), `jazz.ics` (Jazz), `other.ics` (Socials), `bars.ics` (Bar), `city.ics` (City), `classical.ics` (Classical), `oysters.ics` (Oysters), `museums.ics` (Exhibitions), `classes.ics` (Classes), `movies.ics` (Film).
  `calendar.ics` is the original feed and still has Music, Jazz and Socials together.

On the page you can also tick individual events (tap showtimes for movies). The bar at the bottom then
downloads just those as a `.ics` file (opens in Apple Calendar / Outlook, or import into Google Calendar),
or gives one "Add to Google Calendar" link per event. Selections are saved in your browser only.

## Free events

Events are marked **FREE** when the source says so: a price of zero, a free flag (Eventbrite, Luma,
Laugh It Off, Universe), "GRATUIT // FREE" (Turbo Haüs), a museum page whose prices are all free or that says
"free of charge", or a title that says free / gratuit. Paid events show their price when the source has it.
Le Red Room, Le Belmont, Favourite Library and the cinemas don't publish prices in a readable form.

## Cleanup, neighbourhoods and filters

Every source goes through a cleanup step (`clean_events` in `scrape.py`):

- festival passes / ticket bundles ("Pass du Festival", "Forfait billet") are dropped
- titles lose a trailing date ("… - December 2", "… on November 30") and a trailing "@ venue" when it names the venue
- Laugh It Off and SAT list some nights twice at the same time and place (a series entry plus the dated show); only one is kept
- a venue listing the same lineup twice on one day under different wording (e.g. one copy at 8:00 AM) keeps one:
  the copy with a price, else the one at a normal show time. Identical titles at different times are kept
  (separate showings).
- dates that can't be right are dropped (a show more than 18 months out, or ending before it starts).
  Long-running exhibitions keep their real opening date (the Planétarium's *Aurorae* has run since 2015).

Genres (`GENRES` in `scrape.py`) aren't shown any more, but they still feed the search box, the Tonight cards and the
no-image art. They come from keywords in the title and, for Théâtre Fairmount and Bar Le Ritz, the
show description; Resident Advisor's own genre tags; who presents the show (`PRESENTER_GENRES`: Extensive Enterprise
→ Metal, Blue Skies Turn Black → Rock & Indie…); and, only for venues that book one kind of night, a venue default
(`VENUE_GENRES`: Stereo, New City Gas and the other clubs → Electronic, Turbo Haüs → Punk and Rock). Live-band rooms
(Casa del Popolo, Fairmount, Le Ritz, Quai des Brumes) get no default, so a show with no clue stays untagged rather
than guessed.

Stand-up shows billed under a name only are caught by the presenter (Outback, Juste pour rire…), comedy words in
the description, or `COMEDIANS` in `scrape.py` (add a name there if one lands in Music).

In Exhibitions, the views are On now / Coming up / Events, and Museums vs Galleries can be
switched separately (Musées Montréal counts as museums, except the galleries it lists: Galerie de l'UQAM, Stewart Hall, L'Artothèque, PHI; the rest are galleries and art centres).

On the page: Tonight, This weekend, Early shows / Late night (10 pm+), Free / Under $20 (events with no
known price stay listed, marked "price unknown"), and an **Area** row on every tab: the neighbourhoods with events
there, the 8 biggest, the rest behind "More". Each event also shows its neighbourhood. Every count, including
the counts on the tabs, follows the other active filters and the search box, so a combination with no results
shows 0 before you tap it. Filters reset on the first visit of each new day (Montreal time); saved events, the
open tab and the list / map choice are kept. Venues with nothing upcoming
get no button.

## Oysters tab

Discounted oyster nights, by hand in `OYSTER_DEALS` in `scrape.py`: place, address, days, hours, price per
oyster, conditions, and where the deal was confirmed. Only deals confirmed by the place itself or a 2026 source
are listed (checked 2026-11-26); each repeats for the next 3 weeks. Deals change with the season and supply
(an Atlantic oyster parasite pushed prices up in 2026), so re-check them every few months.

## Neighbourhoods

Each event's venue gets coordinates (`place_events` in `scrape.py`): fixed ones for the main venues
(`VENUE_COORDS`), everything else looked up once on OpenStreetMap (at most 1 request a second, remembered in
`docs/geo_cache.json`). The point is then placed in the City of Montreal's 91 "quartiers de référence en habitation"
(`data/quartiers.json`, from donnees.montreal.ca, CC BY 4.0) and given the name people use (`HOOD_NAMES`: Saint-Louis
→ Plateau, Montagne → Downtown, Saint-Édouard → Little Italy…). The Quartier Latin and the Village share one city
quartier, split at Saint-Hubert; Griffintown and Little Burgundy likewise. Places outside Montreal proper are named
by town (Westmount, Outremont…), the West Island towns together. An event whose place can't be found has no
neighbourhood and only shows when no Area is ticked.

## Classes tab

Ateliers & Saveurs (cooking, cocktail, wine classes), Les Affûtés (woodworking, sewing, cooking, renovation…),
Petite Révolution's salsa and bachata classes, and any class or workshop from the Socials, Music and City
sources (`CLASS_TITLES`: "atelier de…", "cours de…", "workshop", "masterclass"; not "Class of 91", a band).

## Jazz tab

Jazz and blues, split out of Music (`is_jazz`): everything at the jazz / blues clubs (`JAZZ_ROOMS`: Upstairs Jazz,
Dièse Onze, Bistro à Jojo's evening bands), the concert halls' jazz nights (the Classical tab's "Jazz" type), and
Music events that say jazz or blues and are tagged with nothing else musical (a "jazz-house" DJ stays in Music),
and Bootlegger's jazz nights (Wednesday and Sunday; its DJ nights stay in Bar). Jojo's free 5 pm sets stay in Bar
under "Performance", and jazz jams in Bar under "Open Mic". The tab id and feed is `jazz` / `jazz.ics`; `calendar.ics` still carries these nights.

## Classical tab

(Called "Traditional" before December 2026; its tab id and feed are still `classical` / `classical.ics`.)

Concert halls and the opera, with kinds of concert (`CLASSICAL_TYPES`: Orchestral, Chamber Music, Opera, Choral &
Vocal, Solo & Recitals, Early Music, Contemporary, Film in Concert, Jazz, Family, Holiday Season) instead of genres:

- **Opéra de Montréal**: the season page (`/en/programs`) and each production's page (every performance with its
  time, the hall, the lowest price). School shows and postponed productions are left out.
- **Salle Bourgie**: the Bourgie Hall concert list (`mbam.qc.ca/en/bourgie-hall/calendar/`) and each concert's page
  (date and time, general-public price, description). Talks are left out.
- **McGill Schulich**: the School of Music calendar page (`mcgill.ca/music/events/calendar`), which holds the whole
  season in one page. Talks, colloquia, masterclasses and auditions are left out; student recitals and class
  concerts are marked free. Only that one page is read: McGill's other listings and event pages sit behind a bot
  check when asked for many at once, so these events have no picture or description.
- **Place des Arts**: every event page in the site's sitemap. Each page has its discipline in a small data block;
  only classical music and opera are kept (not classical ballet), and Festival de Lanaudière concerts outside
  Montreal are dropped. This is how the **OSM** and the **Orchestre Métropolitain** come in (osm.ca itself has a
  bot check). Pages are read at most once a day and remembered in `docs/pda_cache.json`.

The same performance from two of these (an Opéra production also sold by Place des Arts) is listed once, from the
organizer (`dedupe_concerts`, order in `CLASSICAL_PRIORITY`).

## Alerts

Room names are tidied through `ROOM_NAMES` in `scrape.py` (raw value → one clean name, e.g. "Casa Del Popolo" → "Casa del Popolo", "ESC, H2X 2T3" → "ESC, 2023 boul. Saint-Laurent", "SAT – SAT Space" → "SAT"); add a line when a new spelling shows up.

A source empty for 8 updates in a row (2 days) also opens an issue once, unless it's in `QUIET_OK` in
`scrape.py` (sources checked by hand and known to be quiet, like McCord After Hours between dates).

If a source fails two updates in a row, or a venue that usually has 3+ events finds none two updates in a
row, the update opens a GitHub issue (you get an email). Venues that are simply quiet (Boiler Room, Eastern
Bloc, L'Escogriffe, Le Marché Vintage) don't trigger it.

## Images, details, picks and the app

- **Images**: taken from each source's own data where it has one (RA flyers, Squarespace, Eventbrite, Luma,
  Universe, museums, montreal.ca, cinema posters, Casa del Popolo cards), otherwise from the event page's share
  image (`og:image`). Page lookups are remembered in `docs/image_cache.json`, at most 250 new pages per update.
  The update then downloads each image once and saves a 480 px wide WebP copy in `docs/img/` (about 20 KB each),
  so the page never depends on a venue's server; copies nothing uses any more are deleted. Images that can't be
  downloaded keep their original address and are retried after 3 days (`docs/img/failed.json`).
- **No image**: events without one (or whose image fails to load) get amber-on-black art with the venue's name;
  the pattern is chosen by genre, so all the techno nights match.
- **Detail panel**: tapping an event shows its image, time, place, price, neighbourhood and a short description (the
  source's own text, RA's event text, or the event page's `og:description`; site-wide taglines and text that only
  repeats the title are skipped), with Tickets, Map, Add to calendar, Share and "Listen": one row per act on the
  bill (split at +, /, w/, with, x, &, b2b and commas; "presents", tour and album-launch wording dropped), each
  with YouTube / Spotify / Bandcamp searches.
  Shared links look like `…/mtl-events/#e/<id>`.
- **Tonight**: up to 4 picture cards on top of Music, Socials and City. Favoured: `EDITOR_PICKS` in
  `scrape.py` (title fragments; those events also get an "Editor's pick" badge), then newly listed events.
- **New**: `docs/first_seen.json` keeps the day each event first appeared; the page marks anything added since
  your previous visit, and a "New" filter shows only those.
- **Phones**: the header is compact (Choose date sits top right and opens the one-day view, the tabs are a 5 × 2 grid and the filters fold into one button), so Tonight shows without scrolling.
- **App**: `manifest.webmanifest` + `sw.js` make it installable (Add to Home Screen) and usable offline,
  including the images seen recently.
  Link previews use `og-image.jpg`.
- Past events are hidden by the visitor's own clock, not the time of the last update.

## Music vs Socials

Each event in the venue list below goes to **Music** unless:

- its source is in `OTHER_SOURCES` in `scrape.py` (MTL Cookbook Club, Soft Studio Days, Favourite Library, MBAM La Buvette, McCord After Hours,
  Le Marché Vintage, 5 à Set), or
- its title matches `OTHER_TITLES` (comedy, stand-up, roast, podcast, quiz, trivia, readings, conferences…),
  which catches the non-music nights at music venues.

"Closed" and "private event" placeholders are dropped.

## Sources (Music and Socials tabs)

| Venue | How it's fetched |
|---|---|
| SAT | SAT's own events API (cms.sat.qc.ca) – "Concerts & DJs" category only |
| Favourite Library | homepage "Shows" section |
| Casa del Popolo (+ Sala Rossa, Sotterenea, P'tit Ours, Toscadura) | homepage event list |
| Le Red Room | /evenements page (dates only, no times) |
| Vino Disco | Resident Advisor promoter 133188 (what their site embeds) |
| Bar Datcha | Resident Advisor venue 94451 |
| Barbossa | Resident Advisor venue 179148 (its own site is a Facebook page; Fever lists no events). Few nights are posted at a time, so it is in `QUIET_OK`. |
| LATEX. | latexrave.com sells tickets through Ticket Tailor: the organizer's box office (tickettailor.com/events/slataprod) and each event page's schema.org data (times, venue, ticket prices, flyer). The `tickettailor()` reader works for any Ticket Tailor organizer. In `QUIET_OK` (nothing listed between editions). |
| 5 à Set | Eventbrite organizer page |
| Le Marché Vintage | Eventbrite organizer page (vintage pop-up markets) |
| Stereo | Resident Advisor venue 828 (Tixr blocks automated access) |
| Salon Daomé | Resident Advisor venue 153067 (ra.co/clubs/153067) |
| Turbo Haüs | /calendrier month pages, next 3 months |
| Le Belmont | /evenements (Wix events) |
| MTL Cookbook Club | Luma calendar page (luma.com/mtlcookbookclub) |
| Soft Studio Days | Luma host profile (what their /events page links to) |
| Newspeak | Universe ticket links on newspeakmtl.com, dates from Universe |
| Boiler Room | boilerroom.tv/city/montreal (page data). It lists past shows too; only upcoming ones appear. |
| Bar Le Ritz PDB, Théâtre Fairmount | each site's Squarespace events (`?format=json`); name from each event's heading, price range from its Universe ticket types |
| Système | Resident Advisor venue 201918 (what systememtl.com links to) |
| New City Gas | newcitygas.com/en/events, then each event page's schema.org data (times). No prices: the pages show a placeholder and Tixr blocks automated access. |
| Eastern Bloc | Resident Advisor venue 147287 (parties, Sight+Sound). It mostly announces on Instagram, which can't be read automatically. |
| L'Escogriffe | Live Nation venue page (schema.org data for the shows Live Nation / evenko sell there) plus RA venue 124247 for the odd club night (same show from both is merged). Its own site is a Facebook page; Songkick lists more of its shows but refuses requests from GitHub's servers, so it isn't used. In `QUIET_OK`. |
| Dièse Onze | dieseonze.com calendar page (plain http only): every show with time, line-up (as the description) and cover |
| Bistro à Jojo | the bar's public Google Calendar (what its site's calendar widget shows), next 3 weeks; 5 pm acoustic sets marked free (tips), as the bar says. `google_calendar()` works for any venue with a public Google Calendar. The free 5 pm sets are listed in Bar under "Performance" (`FREE_TO_BARS`, `is_performance`); the evening bands stay in Music. |
| Brutopia | brutopia.net/entertainment: one act a night as "Friday Nov 27" + name (no year; the weekday must match the guessed year). Every show at 10 pm, no cover (the site says so), so all marked free. Everything goes to the Bar tab: the bands under "Performance" (`is_performance`), the Sunday open mic under "Open Mic", the Monday trivia under "Trivia" (`bar_type`). "Fermé / Closed" nights skipped. |
| Rave.ca | Each night is listed under its venue (Exhibit A, Breakglass Studio…), not "Rave.ca"; only secret-location parties keep that name. The calendar pages for **this month and next** (rave.ca/en/calendar/<year>/<month>/1/all/canada/), worked out from today's date on every run, up to 31 days ahead. Montreal listings only; off-island venues skipped. Each event page (time, address, description, price) is read once and remembered for 3 days in `docs/rave_cache.json`. Most of its nights are already on the site from the venues' own sources, so `dedupe_aggregator()` drops a Rave.ca listing when another source has the same night: same venue starting within 2 hours (or sharing a title word), the same street number, or two title words in common. What's left is venues with no source of their own (Breakglass, Exhibit A, Error 403, Cabaret Berlin, NWHR…). |
| Bootlegger | barbootlegger.com/event (WP Event Manager): weekly series with a date range (jazz Wednesdays and Sundays, DJs Fridays & Saturdays, free entry); each series page's schema.org data gives the first night, repeated weekly to the range's end. Its Tuesday stand-up is Laugh It Off's and already comes from Laugh It Off's site, so it's skipped here. Its jazz nights go to the Jazz tab; the DJ nights are listed in Bar under "Performance" (`is_performance`). |
| Igloofest 2027 | by hand (`IGLOOFEST_2027` in `scrape.py`): all 12 nights, Jan 14 – Feb 6, line-up by stage with set times from igloofest.ca, GA from $49 + tax |
| Ausgang Plaza | Resident Advisor venue 158331 |
| Quai des Brumes | quaidesbrumes.ca/calendrier (Modern Events Calendar list; year from each entry's CSS class) |
| StereoBar | Resident Advisor venue 138829 (its Tixr page blocks automated access) |
| Sans Soleil | Resident Advisor venue 203475 (its own site is an Instagram page) |
| Blue Room | Resident Advisor venue 290582 (its own site is an Instagram page) |
| White Wall Studio | Resident Advisor venue 270118 (4532 av. Laval; ambient / experimental release parties, about one a month) |
| Brasserie Beaubien | Resident Advisor venue 98180 (73 rue Beaubien E; a DJ night every few months, none listed since May 2026, so it's in `QUIET_OK`) |
| La Récré | Resident Advisor venue 280806 (5860 De Lorimier) |
| Union Française | Resident Advisor venue 141219 (429 Viger E) |
| Upstairs Jazz | upstairsjazz.com/calendar-2/: a schema.org Event per show for the next couple of months (start written like "2026-12-18T19:00-5:00"); "Closed" days skipped. Its Wednesday jam session stays here with the shows. |
| Le Verre Bouteille | verrebouteille.com/shows.php: cards with title, artist and "5 Décembre à 20h" (no year); titles cut with "..." fall back to the artist. Price from each show's page ("Billets: 15$", "Billet Gratuit"). Its karaoke and jam nights go to Bar (`BAR_NIGHTS_AT`). |
| Club Balattou | balattou.com/concerts-a-l-annee (Wix events), Thursday to Sunday at 9 PM; $15 a night (its home page says so). Titles typed in capitals are tidied. |

### Exhibitions tab (`docs/museums.ics`)

| Source | How it's fetched |
|---|---|
| Musées Montréal | museesmontreal.org listing API. Dated events plus temporary/upcoming exhibitions; permanent exhibitions have no dates and are skipped. In the feed, each exhibition appears twice: on its opening day (if it hasn't opened yet) and on its last day. |
| DARE-DARE | dare-dare.org program list (start date + 'start — end'); calls for projects and the season umbrella skipped |
| Occurrence | occurrence.ca `/expositions` and `/les-ineluctables` (the small gallery): dates from the titles ('06.11.-12.12.2026') or the text, one vernissage per opening night; events from the date in their text |
| Fais-moi l'art | faismoilart.org/en-cours: 'Du 4 au 19 décembre 2026' blocks → exhibitions, 'Vernissage le …' → events |
| FOIL (Finer Objects in Life) | homepage events list (English or French date + title per row; time, text and picture from each row's detail panel). 'until january 6' rows are exhibitions |
| Espace Transmission | espacetransmission.ca/événements ('14.11.24. …' entries; currently only past ones) and, for its parties, Resident Advisor venue 235410 (Music) |
| MBAM (La Buvette) — Socials tab | each date has its own page (`/activities/la-buvette-DD-MM-YY/`), found through the museum's calendar pages (`/en/calendar/?page=N`; the sitemap took ~50 s and stopped listing them); date from its schema.org data, time / length / price from its text. `mbam_series()` can follow other series. |
| McCord After Hours — Socials tab | the page's "Next event" spot; nothing is listed until it shows a date (now: "Stay tuned!") |
| Montreal Art Center | montrealartcenter.com/our-events (Wix events), which includes the film club; each event links to its own page. Film screenings go to the Film tab; exhibitions and events here. |

### Film tab (`docs/movies.ics`)

| Source | How it's fetched |
|---|---|
| Cinéma Beaubien, Cinéma du Parc, Cinéma du Musée | cinemacinema.ca `/fr/horaire?date=…`, next 14 days |
| Cinéma Moderne | the homepage's "À l'affiche" list, which has every announced showtime; running time and synopsis from each film page |
| Cinémathèque québécoise | tickets modals on `/en/program/` and `/en/cinema/` (about 2–3 weeks ahead); running time and synopsis from each film page |

The movies feed has every showtime (several hundred). Subscribe to it only if you want that in your calendar.

### Bar tab (`docs/bars.ics`)

| Source | How it's fetched |
|---|---|
| Trivia Nights, Comedy Open Mics, Karaoke Nights | badslava.com Montreal listings (trivia, comedy open mics, karaoke). The site shows one week; nights its detail page marks "Weekly" are repeated for 4 weeks. No links, since these are bar nights. Free/price comes from the detail page's "Event Cost". |
| Trivia Nights (more bars) | trivianearme.net/montreal: about 30 weekly bar quizzes, repeated for 4 weeks, with the venue's note (rounds, team size, entry fee) as the description. A bar already listed by badslava or by hand on the same night is skipped (matched by street address), so Honey Martin keeps its 9:30 start. Left out: quizzes held every other week (the listing doesn't say which weeks) and bars off the island (Laval, Saint-Hubert). |
| Laugh It Off | the site's own events feed (comedy shows in bars, via Eventbrite), next 60 days only |
| Music Open Mics | badslava.com's music open mics for Montreal, same reader as above. Under "Open Mic" in Bar. Venues whose own site already lists the night (Upstairs, Brutopia: `OWN_LISTING`) are skipped. |
| Jam-In | jam-in.net's public events API (`/api/events/public?city=Montréal`; its robots.txt allows it): jams and open mics with weekday, time, address and how often they run, but no dates. Only the weekly ones are listed, for 4 weeks; every-other-week and monthly ones are left out (no way to tell which weeks), and outdoor ones (a street corner, not an address) November to April. Prices aren't read from its notes (they mix in street numbers); only "free"/"gratuit" is. A bar also listed by badslava that night shows once (badslava's), and venues whose own site lists the jam (Upstairs, Brutopia, Turbo Haüs, Dièse Onze: `OWN_LISTING_JAMS`) are skipped. Jams go under "Open Mic" in Bar. |
| Added by hand | `WEEKLY_BY_HAND` in `scrape.py`: weekly nights with no website (Tuesday trivia at Honey Martin, 9:30 PM, free). Add a line there to add another. `MONTHLY_BY_HAND`: nights on set weeks of the month (PALA Jam at Le Belmont, 2nd and 4th Tuesdays, from openmicmtl.com). |
| Added by hand (one-off) | `ONE_OFF_BY_HAND` in `scrape.py`: single events from organizers whose pages can't be read automatically (e.g. Heures ouvrables on Instagram / Zeffy). The tab follows the source name; past dates drop off. |
| Ville de Montréal — **City tab** (`docs/city.ics`) | montreal.ca/evenements, next 14 days, everything put on by the City: every Maison de la culture event; adult cultural library events (talks, author meetings, readings, concerts, screenings; no storytime, homework help, chess…); and shows, concerts, talks, workshops and park events at other city venues (cultural and community centres, halls, parks). Left out: council meetings, fitness classes, conversation groups, kids'/teen activities, postponed events. Sold-out shows are marked. (biblio.montreal.ca itself sits behind a bot check.) |
| Marchés publics — Socials | marchespublics-mtl.com events: each weekend range ('4 - 6 décembre 2026') is one multi-day entry; toddler workshops skipped |
| Ateliers & Saveurs — Classes | the public agenda pages (cooking, cocktail, wine): Montreal branches, next 14 days, classes with places left. Their JSON feed answers 403, so it isn't used. |
| Les Affûtés — Classes | the workshop list's own "load more" request (`admin-ajax.php?action=affutes_acuity_get_more_classes`, allowed in its robots.txt; the plain list pages only show 20), 50 classes a page in date order, next 14 days. Mile-Ex and Village workshops only (Toronto skipped); full classes skipped. Price is the card's "$99 + txs". |
| Petite Révolution — Classes / Socials | its Eventbrite organizer page (`eventbrite_organizer`). Salsa and bachata nights (a class, then social dancing) go to Classes; board games, language exchanges, karaoke and parties to Socials. |
| Holiday markets — City | `SEASONAL_BY_HAND` in `scrape.py` (Grand Marché de Noël, Village de Noël at Atwater; dates from mtl.org). Multi-day entries show under "Ongoing". |

**Not included: Jeudis du MAC** (macm.org sits behind Cloudflare's bot check), **Heures ouvrables** (Linktree refuses requests from GitHub's servers), **Vidéographe** (its program loads from a data service that refuses automated requests), **Supersystème** (a graphic design studio's portfolio, not a venue), **Aire Commune.** Its site has no dated events, and its Tixr page blocks automated access.

If a site can't be read (a layout change, a timeout, "too many requests"), that one source fails and the others keep working. The same goes for a source that suddenly finds under 30% of the 10+ nights it had still to come (`collapsed()`): probably a redesign. Its listings from the last good update stay up (`previous_listings()` in `scrape.py`), so nothing disappears until a successful read no longer shows it; past events still drop off by date. The web page only crosses a failed source out when it has nothing kept from before.

## One-time setup (GitHub, free)

1. Create a new **public** repository on github.com (for example `mtl-events`). Tick "Add a README file".
2. In the repository, click **Add file → Upload files**. Drag in `scrape.py`, `requirements.txt`, `README.md`,
   and the `docs` and `.github` folders, then click **Commit changes**.
   (Don't upload the `.claude` folder. It only holds local preview settings.)
3. On GitHub, open **Settings → Pages**. Set *Source* to **Deploy from a branch**, branch `main`, folder `/docs`. Save.
4. Open **Settings → Actions → General → Workflow permissions**, choose **Read and write permissions**, and save.
5. Open **Actions → Update events → Run workflow** to run it once now.

Your page will be at `https://<you>.github.io/mtl-events/`. Each tab's feed is at `<page URL>/<tab>.ics`.
Google Calendar re-checks subscribed feeds every 12–24 hours, so new events can take that long to appear.

## Run locally

```
pip install -r requirements.txt
python scrape.py
```

## Adding a venue

Write a function in `scrape.py` that returns a list of `Ev(...)` and add it to `EVENT_SOURCES`
(or to the museums/movies entry in `TABS`).
If the venue is on Resident Advisor, you only need one line: `lambda: ra_events("venue", "<id>", "<Name>")`.
