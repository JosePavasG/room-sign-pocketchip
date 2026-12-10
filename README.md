# Room sign (PocketCHIP)

Meeting-room door sign for a PocketCHIP (480×272 screen), in the Sento brand.
It reads the bookings of one Google Calendar room and shows whether the room is
free, about to be used or busy, who booked it, who is invited and when it ends.

| Cards | Timeline | Ring |
| --- | --- | --- |
| ![Cards](docs/screenshots/cards.png) | ![Timeline](docs/screenshots/timeline.png) | ![Ring](docs/screenshots/ring.png) |

| Clock | Agenda | Week |
| --- | --- | --- |
| ![Clock](docs/screenshots/clock.png) | ![Agenda](docs/screenshots/agenda.png) | ![Week](docs/screenshots/week.png) |

| Focus | Long text |
| --- | --- |
| ![Focus](docs/screenshots/focus.png) | ![Long text](docs/screenshots/cards_long_text.png) |

Screenshots were taken from the board's frame buffer with sample bookings.
An ePaper version of the same sign lives in
[room-sign-epaper](https://github.com/JosePavasG/room-sign-epaper).

## Board

| Part | Detail |
| --- | --- |
| Board | Next Thing Co. PocketCHIP (Allwinner R8, 512 MB RAM, 8 GB NAND) |
| System | Debian 10 from [ddtdanilo/pocketchip-debian](https://github.com/ddtdanilo/pocketchip-debian) v0.1.0, kernel 4.4.13-ntc-mlc |
| Runtime | Python 3.7 with `python3-tk`; Visby CF installed in `~/.fonts/` |

## Layout

| Path | What it is |
| --- | --- |
| `src/room_sign.py` | The sign. One file, Python 3.7 + Tkinter, no other dependencies. |
| `calendar_feed/room_sign_feed.gs` | Google Apps Script web app that publishes the room bookings as JSON. |
| `deploy/crontab.txt` | Crontab of user `chip`: starts the sign at boot. |
| `assets/logo/` | SENTO wordmark (navy and white). The sign embeds both, these are the sources. |
| `assets/fonts/` | Visby CF. Licensed font, **not committed**; copy it to `~/.fonts/` on the board. |
| `docs/screenshots/` | The seven dashboards. |

## Keys

| Key | Action |
| --- | --- |
| Tab | Next dashboard |
| Enter | Keep the dashboard on screen for the next start-up |

Esc only quits in `--demo` mode: at the door the sign cannot be closed.

## Long text

Text is never cut. It wraps onto the lines the layout allows, then shrinks (never
below 12 px), and as a last resort is shown in balanced pages of whole words that
take turns every four seconds. Title and guest list share their box: the title
gives up size until every guest fits.

## Kiosk set-up on the board

- `deploy/crontab.txt` (user `chip`): starts the sign as soon as the screen is up,
  disables screen blanking and restarts the sign if it ever stops.
- `deploy/room-sign-reboot.cron` (copy to `/etc/cron.d/room-sign-reboot`): restarts
  the board every night at 22:00.
- WiFi networks are saved in NetworkManager on the board, never in this repository.

## Dashboards

Cards (white), Timeline (navy), Ring (ochre), Clock (sage), Agenda (black),
Week (grey) and Focus (colour of the state). The week view shows bookings that
last whole days.

## Connecting the calendar

1. In Google Calendar add the room to "Other calendars".
2. Create a project at script.google.com, paste `calendar_feed/room_sign_feed.gs`, set `KEY`.
3. Run `testFeed` once and accept the permissions.
4. Deploy > New deployment > Web app, execute as me, access: anyone.
5. On the board: `echo 'https://script.google.com/macros/s/.../exec?key=YOUR_KEY' > ~/.room_sign_url`

The sign refreshes every minute, keeps the last answer in `~/.room_sign_cache.json`
and says so on screen when the data is more than five minutes old.

## Feed contract

```json
{"room": "SALA TECH", "events": [{"title": "...", "start": 1796900000, "end": 1796903600, "organizer": "...", "guests": ["..."]}]}
```

`start` and `end` are Unix seconds. Whole-day bookings run from midnight to midnight.

## Trying it without a calendar

`python3 src/room_sign.py --demo`
