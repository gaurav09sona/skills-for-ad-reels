# Planet Cinema (planetcinema.co.il) JSON API

Public, unauthenticated, no rate limiting observed. Plain GET requests, no Chrome
needed. Verified live 2026-08-02.

`movies.planetcinema.co.il` does **not** resolve. The site is
`https://www.planetcinema.co.il`, a Cineworld-group property, so it uses the
standard Cineworld "quickbook" data API. Group id is `10100`.

```
BASE=https://www.planetcinema.co.il/il/data-api-service/v1/quickbook/10100
```

Send a normal browser `User-Agent`. The origin sits behind Cloudflare.

## Endpoints

### 1. Cinemas

```
GET $BASE/cinemas/with-event/until/{YYYY-MM-DD}?attr=&lang=he_IL
```

Returns every branch with id, display name, address, lat/long, and site link.

| id | branch |
|---|---|
| `1025` | פלאנט אילון (רמת גן) |
| `1070` | פלאנט חיפה |
| `1072` | פלאנט ראשון לציון |
| `1073` | פלאנט ירושלים |
| `1074` | פלאנט באר שבע |
| `1075` | פלאנט זכרון יעקב |

### 2. Open booking window for a cinema

```
GET $BASE/dates/in-cinema/{cinemaId}/until/{YYYY-MM-DD}?attr=&lang=he_IL
```

`{"body":{"dates":["2026-08-02", ...]}}` and nothing else, roughly 230 bytes.
The cheapest way to detect that a new week went on sale.

**Quirk:** `attr` is silently **ignored** here. `attr=imax` returns the identical
date list as `attr=`. Treat this as a coarse window check only, never as an
"IMAX plays on these days" answer.

### 3. Films and screenings on one date (the workhorse)

```
GET $BASE/film-events/in-cinema/{cinemaId}/at-date/{YYYY-MM-DD}?attr={attr}&lang=he_IL
```

Returns `{body: {films: [...], events: [...]}}`. Here `attr` **does** filter, and
it matters: for cinema 1072 on one date, `attr=` returned 125,619 bytes while
`attr=imax` returned 4,297 bytes. Always pass an attribute when you can.

Film object: `id`, `name`, `length`, `posterLink`, `videoLink`, `link`,
`releaseDate`, `attributeIds`.

Event object:

```json
{
  "id": "296190",
  "filmId": "7460s2r",
  "cinemaId": "1072",
  "businessDay": "2026-08-02",
  "eventDateTime": "2026-08-02T11:00:00",
  "attributeIds": ["imax", "2d", "subbed", "original-lang-en", "..."],
  "bookingLink": "https://tickets5.planetcinema.co.il/api/order/296190?lang=he",
  "bookingRouterLaunchLink": "https://www.planetcinema.co.il/il/booking-router/launch/296190?lang=he",
  "soldOut": false,
  "availabilityRatio": 0.967,
  "auditorium": "אולם 5 IMAX",
  "auditoriumTinyName": "5"
}
```

`availabilityRatio` is the live fraction of seats still **free**, so it falls as a
screening fills and `1.0` means empty. Verified on 2026-08-02 at cinema 1072:
median 0.911 same-day vs 0.982 four days out, busiest IMAX/VIP halls near 0.07.
Do not read it as "how full" - that inverts the meaning. Note `soldOut` was
`false` on all 795 events sampled, so treat `availabilityRatio` as the reliable
signal and `soldOut` as a rarely-set extra.

### 4. Does not exist

`$BASE/film-events/in-cinema/{cinemaId}/at-film/{filmId}` returns **404**. There
is no per-film endpoint. To follow one film you fan out over the dates from
endpoint 2 and filter client-side on `filmId`.

## Quirks that cause bugs

- **Midnight screenings belong to the previous business day.** A show at
  `2026-08-03T00:00:00` is listed under `businessDay: 2026-08-02`. Always dedupe
  by event `id`, never by a date+time key.
- **`eventDateTime` is already local Israel time** and carries no timezone
  offset. Do not convert it. Slice the string.
- **`attr` works on `film-events`, not on `dates`.** See above.
- **Neither booking link field is tappable. Build the URL yourself.** This one
  cost a round of broken alerts, so read carefully:
  - `bookingLink` is `tickets5.planetcinema.co.il/api/order/{id}`. A GET returns
    **404**, because that path only accepts **POST**. The payload admits it is
    stale: the same URL appears in `compositeBookingLink` as `obsoleteBookingUrl`.
  - `bookingRouterLaunchLink` returns 200, which makes it look correct, but the
    body is a form that auto-submits by JavaScript to
    **`tickets.rel.planetcinema.co.il`**, a staging host that **403s**. A status
    check passes here while a real user gets "Sorry, you have been blocked".
  - The URL that actually works on a plain GET is the non-`/api/` path, which is
    where the POST ultimately lands:
    **`https://tickets5.planetcinema.co.il/order/{eventId}?lang=he-IL`**
    It serves the real Nuxt booking app (RTL Hebrew, ~420KB, embeds the event id).

  Lesson: for this site, an HTTP status code does not prove a link is usable.
  Check where it actually ends up and what the body contains.
- **Site showtimes page** (good fallback, and the site's own link format):
  `https://www.planetcinema.co.il/{attr}#/buy-tickets-by-cinema?in-cinema={cinemaId}&at={YYYY-MM-DD}&for-movie={filmId}&view-mode=list`

## There is no "regular" / standard attribute

`attr=regular` and `attr=standard` both return **zero events**, and `attr=2d` is
**byte-identical to unfiltered** (125,622 bytes at cinema 1072 on 2026-08-05), so
it does not filter at all. A standard screening can only be identified
client-side, as one carrying none of `imax`, `4dx`, `screenx`, `vip`.

Filter on the attribute list, never the hall name: at Rishon, `אולם 20` is a 4DX
hall with nothing in its name to say so, and `ScreenX 19` / `אולם 5 IMAX` do
announce themselves. Verified 2026-08-05 at cinema 1072: 119 events split cleanly
into 97 regular and 22 premium, zero leakage.

Cost: the unfiltered payload is ~122KB versus ~4KB, measured at 0.31ms to parse
and filter, so it fits the 10ms Workers CPU budget comfortably.

## The booking API (tickets5)

A second, separate API backs the booking app. Base
`https://tickets5.planetcinema.co.il/api`. No session or cookie needed for the
parts below; send a browser `User-Agent`.

| Call | Gives |
|---|---|
| `GET /presentations/{eventId}` | `venueId`, `seatplanId`, `venueName`, `locationName`, `venueTypeId` |
| `POST /seats/seatplanV2?venueId=&seatplanId=` (body `{}`) | full hall geometry, ~20KB |

The seat plan nests `S` (sections) → `G` (groups) → `R` (rows) → `S` (seats),
each seat carrying `rd.cx`/`rd.cy` coordinates and a seat number. Counting them
gives hall capacity: **IMAX 5 at Rishon is 400 seats over 16 rows** (venueId 65,
seatplanId 1). Multiply by `availabilityRatio` for "63 of 400 free".

**`/presentations/{id}` returns HTTP 200 with an `{error}` body** for a screening
the ticketing system has not loaded yet, so check for `presentation.venueId`
rather than trusting the status code. Another screening in the same hall usually
resolves, so retry per hall, not per screening.

### Off limits: seat occupancy

`GET /seats/seats-status`, `/seats/seats-statusV2` and `/seats/best-available`
all return **403** without a `recaptchaToken`. `best-available` even takes a
`quantity` and returns ranked matches, which would answer "are there N good
seats together" directly. It is bot protection, so **do not automate around it**,
and do not render the seat map in a headless browser to read it visually either;
that is the same circumvention by another route. Capacity plus
`availabilityRatio` is the supported substitute.

## Attribute vocabulary

Observed at cinema 1072. Pass one at a time as `attr=`.

Format and hall: `imax`, `4dx`, `screenx`, `vip`, `2d`
Language: `original-lang-en`, `original-lang-he`, `original-lang-fr`,
`original-lang-it`, `original-lang-nn`, `dubbed`, `dubbed-lang-he`,
`dubbed-lang-ru`, `subbed`, `first-subbed-lang-he`, `second-subbed-lang-en`
Rating: `12-plus`, `14-plus`, `16-plus`, `all`
Genre: `action`, `adventure`, `animation`, `comedy`, `crime`, `documentary`,
`drama`, `family`, `foreign`, `horror`, `israeli`, `musical`, `other`, `romance`,
`sci-fi`, `thriller`, `war`

## Halls at ראשון לציון (1072)

`אולם 5 IMAX` is the only IMAX screen. Also `ScreenX 19`, `VIP 21` through
`VIP 24`, and `אולם 1` through `אולם 20`.

## Currently watched

האודיסאה, film id `7460s2r`,
`https://www.planetcinema.co.il/films/the-odyssey/7460s2r`

## Booking

Build the URL as `https://tickets5.planetcinema.co.il/order/{eventId}?lang=he-IL`.
Do not use `bookingLink` or `bookingRouterLaunchLink` (see quirks above, both are
broken in different ways). There is no public API for seat maps or purchase, and
buying is deliberately out of scope for automation. See SKILL.md.
