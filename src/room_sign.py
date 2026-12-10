#!/usr/bin/env python3
"""PocketCHIP meeting-room door sign in the Sento brand.

Shows whether the room is free, about to be used or busy, who booked it, who is
invited and when it ends. TAB cycles through the layouts and colour themes, ENTER keeps the one on
screen for the next start-up. Run with --demo to see sample bookings (ESC quits then).
"""
import datetime
import json
import os
import sys
import threading
import time
import tkinter as tk
import tkinter.font
import urllib.request

HOME = os.path.expanduser("~")
URL_FILE, CACHE_FILE, VIEW_FILE = HOME + "/.room_sign_url", HOME + "/.room_sign_cache.json", HOME + "/.room_sign_view"
WARN_SECONDS, REFRESH_SECONDS, STALE_SECONDS = 10 * 60, 60, 5 * 60
NAVY, SAGE, OCHRE, WHITE, MIST, MUTED = "#1D2F3E", "#98A386", "#C3884C", "#FFFFFF", "#EEF0EA", "#66737E"  # brand manual palette plus two neutrals
GREY, BLACK = "#979797", "#000000"  # the other two backgrounds the brand manual allows for the white logo
THEMES = {  # page, card, text on the page, secondary text on the page, text on cards, secondary text on cards, logo, colour of each state
    "Claro": (WHITE, MIST, NAVY, MUTED, NAVY, MUTED, "navy", (NAVY, OCHRE, SAGE)),
    "Azul noche": (NAVY, "#2A4154", WHITE, "#A9BBCB", WHITE, "#A9BBCB", "white", (WHITE, OCHRE, SAGE)),
    "Negro": (BLACK, "#1E1E1E", WHITE, "#A8A8A8", WHITE, "#A8A8A8", "white", (WHITE, OCHRE, SAGE)),
    "Salvia": (SAGE, WHITE, NAVY, NAVY, NAVY, MUTED, "white", (NAVY, OCHRE, WHITE)),
    "Gris": (GREY, WHITE, NAVY, NAVY, NAVY, MUTED, "white", (NAVY, OCHRE, WHITE)),
    "Ocre": (OCHRE, WHITE, NAVY, NAVY, NAVY, MUTED, "navy", (NAVY, WHITE, WHITE)),
}
DAYS = ("lun", "mar", "mié", "jue", "vie", "sáb", "dom")
MONTHS = ("ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic")
FONT = "Visby CF"
LOGO_NAVY = "iVBORw0KGgoAAAANSUhEUgAAAHMAAAAYCAYAAADJcMJ/AAANk0lEQVR42u1af2yd1Xl+nvec7zoOSWmDYhqwzY9BNRniGC7VoMS+tB39kcHYP7erhNpNXdG20oqtaze2dbq7o5tQpXVrVZWWbUWr0Nb1VmxdYV2LoLlx0tKWW2IHXEqBkfgmATNCUiCO73fO++6P77vX17FjOwFti7ZXOrqS/Z1z3vP+fp9ziIwIwADg7OGr+nrYcy1om01tHVYimop4CTE+uH9yxz2oVATVqs5/UBGgqiiVfP9hu16ANwO2VrFKIk3oyFS/sPfR+uOL11/I//mXvfU8hb3XTN8Fw8/DcBYIb0CLwHMkJ2D4BoHa3on64Q5/XeucPXxVXwHJn3StS5w8GYQMrfCpg1O79gFGgLZILgD6h96xgcncL5PYZoYRwDYBWAtDBPEiyJ/SuEOp/9zcveOHAIBy2aFWi90b+g7D5bIbeOL5WwG7GcJNJEFZBctqEJ9AYiCAe7B9uwBoC0eAqm7aPHp5coRfhPAKMpOLOwmZUDxSm/s2gMcxNcUlFVkq+YHD+ISafpiUs0CBwdo6BoEekoOgDJK43kxv7d9S+mRzonpXxie0vZYoNkjBfRivkkjCoF8GsA/4047BZYqoxk3F4loX1n2UnLuJlMGMT4OZtU8mIPuYjaup/NjAltL9kfrnB2q17+Z8dw4pQIWbisW1g0/MfNN5/0kSm0yDaghxVUPjnIY0gjy68CgVAWDnjoxd7J17gCJXWIxx1et2Rkw1pFGAdCl5Zfxft3bwMP7N+aQC4CyNIZpGnZdKbhZmZhpUY1CAFzrvvzSwZeyzABTlcse+KE6zfUPUEMLJ8zw/TxzCAo5zjxrcPHp5Etf9wHt/G4FB06CmQc3UcDzTqqoxRMAScW6bp9s1MDx2W2aAFbYjhwBV9ekZd0qSXBvDXMvMDKCg7UKnSuWptpV/SsS9XmPaAumyAeK1oEqFQFVdeuQu8V38kw4gYRZhFrp+FSBBipmqpmnqfOEj/VvGfh+1WiwWi24V7ibz5+gMWaVQHGq1ODBc2mrObQflkpCmaUfmi3nOBgzZmQANaTRVdUnyif7hsbuAqqJcFgD0546MbSPlxtiaCyALbXMgRSCrCIZmTryHzsXeBR5Tq8ULLn3b2QHhHRpTA5jMW76Xk0g9TsQjja1kkYVXq3FgZPQGkeQ9MW2l3fwDQvHet0N1O+1pDO0/CAjG0Iokb+u/rHRPo1F/CgBMozBJkqXZWeTwAEmKWyQsIRHS1ANAsXivazQaYXB49AIIvg5gvcUQyFwuZgpSxCeLeDZTWIyxY0iAxZC2fFL49f7h0eeatdqtKJedp9rvwNG6vMUojhr1ABieWrn+QdRAZ7QfAwD6+ixz/apFpudSZG1mefPeqDE8DGJ2VXkHUDUIgecBAENDmSRr2a8ZPpatb5KnPCMdzfTlGMPdpD1kxp8R1meUtwtZNoBo82Rm4nwhhnAzgN/NSi7/immsG0wImsGIzKXVYG8i5Y0djZKE6gtGeyz/LuebpiC9i0cAYN26dZaZAv7OidugIQ0gfVtb4ryoxqMxhm8ANm6GZ0msAXgJwevEJ5u7DJEAkpjOBXH+DwY2j903XauNs3949EVSXp9ZsxnF0VR/YGlrW3PqoUOnGP8EqOrg5tHL4aRh86ZMABoTO//Aw+PTryLACgA9b0vp/Gj2BImkXQjk2eGgRnt3c8+OPcdPHBgZvQGQf4JZ0i54KEKL8cnpN8gQ6vXYKVSWoMEtY3fQ+d/SkIYsyCROQ/q16cnx8omjazu8jl0v3v/rIkV6Lxr1Aady8zN7vvOTpeb3PzHz2wQ/DZhDblwwi+K9izHsbE6Mj3kSr8t5JwyRdF4R725OPXRoU7G49pzjCo/Z2VkCwNTGjYp6XReUncsIYUEJHWx9sVhMjhw5ImeeeeaqupRGoxG6qkGiVkNEHHE+STSECNLBTOm8i2n8eHPPjj246F09OHc2oq/PMDNDPN8n07trX+8fHv2C88ktuVCdqRLABYOH4uA+4OncWBbS0JDH1FQwIFki4XsAgmLRodGIx9f77WhisI+gO0qZRTrvNOqOaf/yu9FopCiVfCfCzcxk39Vq2gQ+NzhSeg7kV00tq7xJpzGaUK4e2Dy21Rv4CsH1bYWaKQheh3L5joO12tGDK3sgulqRVdGxnsILje/vTE/ZL/NDislgLhfLPczFkB52It8EIHjy31t4ssvAymWHqYoYHvhHU70lL1wIQOmct2jnAHg6N5aFStm4UfNz2pL9E6C48EKi0dBFUaRa1YHL3nIOIreqKvN9DaRAdRYh/QAmckXW62HJbDNULuzbXav1bxn9snPJ+zvebaYU54zhvR6wCYpcbaqWWWk0irxz4CfPPozh0Skwa306GZKYJfhEpHx7/+7qRHfYWzn9Zb+FY+nfDAyPvtTd7C9XYcF5WtDbm3t27EGlIti+PfuPYF1XqjdQCHB/BgYsQbVaJnQr7VeLc4T0tNNLHpjOwGtNeRRhTC6nk16NnSgSxCc+hvS+5mPffWoZRWbGMoUIQETxGWN8X7u6Bcnc2bd6qHyewq2WoQ2SYTpqdG6ElJET8eg03j44Uvqa2txHmxMP7T8OSVlWqc7561cPqmSggeqxfwCwpxs0MDW3MCASoLWOR4WO8yD4iKCCFETP6hLDq6A8ihhxcZ7P7biK9/7VIUw1BWDr4hsffYnPTVNk0EwVgJgZDDhfmnvqX1GN35Kk4A3WaldLplE1pGGpEUMazIwU/x6yZ9c5w1vflCtyVS1H1lQvvfaiEUNLQwhGtl5jMRP/nWS2YcGWBM0MkWgCsKwLWMGqAU5N1VogDoLMW7Dc4In1AgCJpe/XECa9LxSyvGkBdoKwSQizSowaWqmIO08g9/RfeWXv/4iQ/p8WlPh8evJ7MwKUYoh/CzB1PvFygpE3/O0eK9GQpi5JLuFs8psAFKXSikiDeO9kmT0WDOcL4r2nWeG0ljR5aEGEtayNcoZ+AOxUrstHEhsaKhdgOCdzyjZKR5jhJd8GmPOi4abBka1/ZYptCruEhnXHe5uZnSfOXWGqWYlNSIaD4tcAfAb1ekS5T1A7cbiIMdxLw0kUQEZT7uuABisf/H8P5eGThp/mUZEL7ynsWgB3rqKSEqBmL7uDmymuv50vAShJgdkzvjseo1yWfbXaFICp5ZYdGB67W5y7Ma/MxMwI4qILh6/a+PTk92ZOIOx2f2WtNclNM99/8LlTEk61qiiV5LRRZlZBw1z6I4t+FpTerPKm0xhMKL/UP1S6qFmvP7l8awKHKbRUeIsTR8suNwRmRkeYYty3bx6AagaRlUp+6Pk+AR5Db2/vAq85ACQHG42jMHwV5I0drzIDDGvSyPUAZlY635q51lnFYvHQKYMGpxcpKhWZrlYP9A+P7nTiflFj0Lw9iXCuF4l+qVgsvr1Rry8NGtTrEVO11sDw6K9S3Pvy+b4N/KuqAfyKzwRUzYVUBerQZdwy7b/yyl6b5QetO2SQMOBoXJMcWc3pgudLjYcbKf6vUN5OCeyzIK/tqjmcxaDO+dGZuO5b511a+tDeev3xRfNLJT/4on3IKH/ZQX9yBCmH88abk+O7fP+lozdK4j9oMcYM91shg81yUIQXmsb8qski6QiNjx9s1P8TgMyX2cYlWgGRFu7p3zK6aqCddKLQ32vu3vHDbtDgNAq1EZWK7KtW7+3fMvag88nbOggOKRqDivNvVac/6h8u3QtgXCwejOLWEHYJD9t19P5SWwi0W1bCADT5IwDmSbnYeXeNms0XR8uWIwZTne8pDUqRRGO4M7ciQa2mAKBSeBaWzhEsdN/piPNXnNTrC/GIsbWx28pPO6pWM8AE/A3T2KC4DaZxgUJB9jrvywDKgEOnoDGFtnPkvCJTl/QUQjh2e3Ny506Uy05AzOUvBloaQ1xpdFVRZrCWJIUkpumun3uD/D0AyRO4olKR5sSD+2EYF+cJszCP3AS1GOLqRkw1hhO9NDi9cme5LHsn6s+YhhsM+Jk472FIOzgtYBrSNqDSAVZMo+bwXXZ5DZjzSSGmrbuaEzv/ML+VUTkFJMPaN/beFwoawoQkVq5nV0ddlphFSaV8XDXOifPJ/O35a1TIZA9mIoAIQ34rv0rQv/19Z77FLPWv+K5HO3PyeaDpqsNtueymJ3ftjKrXmNmjLkkSUphddWYX1Lm3us4viHxPiE8cRSSG8GfTkzs+AFTakdAEhjXivRNxhayZX2a4zhASL2qMf330WDq6rzF+sH370KVNBSo8MFHfbSG+U81+3DXfrbhXZ7hEvHcKJEsoZI34xIm4nuy7xAFcv6IeVUnydfkeXpwriE+W3mPRlra2s6dk8wCecVL5s1x2ByZ3PJK6l34hxvjHZraX4oXiXaZYHveKQUS8dyBbqnpvgL5leqJeyZ/9dK4evcIeijF+UWNU6DJvWbK7E4rgKMApodz/zCPf2bv8rUlVgYo0H63Wzx4efnMPN/yKASMw7T2J6GQQ0hP/0QENhoYM9ToA26kxfE4tKiIIBQ1orrRiIcy9cqyn59OMoZBFCTMoxAufXvCaoZuuuUZRr8OU98WQvqBZ3UALKc04ecJ5J1IoKnKwUT0K4C8GN2+9wyjXE7rNzC4DsAmwtQZGmh2C2ZORrJP4l+lHtj98oqeW/wXnNbAwacsE7gAAAABJRU5ErkJggg=="
LOGO_WHITE = "iVBORw0KGgoAAAANSUhEUgAAAHMAAAAYCAYAAADJcMJ/AAAH/UlEQVR42u2af4xcVRXHP2fm7ZYtlJASQBFb0FJJapPagCSwxF9p1Eot/1RNiBp/EBMU8RcaBaPRxDQYf0CKYFEbksYQMBVjmwgYImybkLSiQC0NUKTYHxShRWoXuzPzvv6x55rD9c3M2+kW3ehJbu6bN/eee+655/d9BiDJzEz+fDqwDFgMnER/KIEGcJ+ZbZDUMLMy/Zl+SyqAFcAFwGzqgwADbjGznTn+CvrnAx8C3gOcB5wKFMAEcAB4GPg1cKeZvRjxJTzOg6/7umn9qUKad72ZPRNpjHzx57nA+4HlwBLgtc6jDnAIeAJ4APilmW31OU0z65AzIv0p6VpJ+zQY3OR4ikiw90slbdWxwfJEZxf6C0nflPR8TXy7JH0sozP152n64K0Rd9yDpNmSrpO0uyauCUmbJF2UcKb9E17MlnRPmNSR1K7Z/uH9d+NhpoUknSvpkONtD9AmvF+WH6bjr6K/7XsoM2aU/r4T3t0YhDkd5sKwbmtAutO8pZmgNIOAb8943ovmdvb+2/mBJlVf66Z1ws1DY0DTEiGZleuBUxx309ux4o5rlMC6jP60Rgdoh7709w1/bgFXSfqym6xmjTUbYR+pNWrZXTeNkkaB3wGLnIbI80hzagTaOk77dZLW+f4nD1TScj/pViYNU4U1wdwl03eGpCOOr5xOMxv6lcEE1aW/DH1b0lFJCwLdx8PMDrklOUfSCxU87/TB087oPurPqxM/CuBzmZNPz/uAXTUELkn0Y9l8Aa9zR54HEduAl2tqXwqw/hrwx/5LQbLj+n8H1gMPAi8BpwPvAlZlgY2AYeDTZvZ5P9AjwP2OM40zp2Uh8JqwvgEvAH/K9pjm/S399uDqp8Bc174i2+O4B2djwLPACa69l3pAGvEOOY6vSNpkZmMEf1YGm/2gR1gDQRb4KNPMjqTXH4ttDfjPDhoZ/eEeSYu7zF3pfr6T7fnxaFV6rH1z0Krkx+7sZ169X9FDI38r6U3d5kv6jO81+tW0/pgkK4CTg4R1XFrWm9lBSbPdpr/CTwVpiimCYujdB+ZIGgq+qw60A/5EwxKX0GQdSu+vMbNHJc3y/5I0N8zsV5JuAa52yU7+9Rxgnpk9FSPPAIWPH6r6z+c0g49LTr0MWnxVZqUS3Q8A7zWzVsgG4rjSzNZIOgDcEXx/08ddDIwi6aXMLkvSb/IUoJuGVG28hmaecYyamSLmzwZJT/gPSTrl38L2ELFKujDTitSPVqU/2Zq3Vmjmhh7zEi/OlDSe8aP0d2/M07o8/ZI07M+3ZdqdaLip8CT64hAFCng3sE3SjuBXkrS8DDwO3GNmD+cJcK/IM/S3Sjqc4e6XfK92bYvCc1LFuL1m9mI3XF7A2AscBWb5vETDiUw/pH0vBUaCNiafucnMdkkqzKzdJWRPAtcAbgA+HKLbhH+0AH4EjPoijcDgJd66wWpJvwC+YGZ7ax5oWnzFAEz5OfBoFmRUWY+JvCqUHTjOyJYf5vGGRO+5GQ0J7u3np4OplaTtwF+AeSFwAji7AdwO3B1KXgqRW7tHM+ADwBZJC13iGzU32OmDO7aJ0B8PJr9aMLfL+ntc6NQnoZYL6ASwv0Iw5iTmfwR4xEN0Cwl2t6S58HEtYD6wQdJILK/9H159aHgV5TngbcBP/ICKHq0RJGLIxy8CPuVmtk4VpdlnjdiGQz+T4WAXk3+WK0C/lChdAgwDZ1ZYl8OFm0fzoOEKST/w6v2iEGDESfOB82O471r8UUk3BN/bK6DZCEw1AHqmImSfCZD290QX877MzNZKfbO6hiYHLQbOCv4y9U8X0R57HrYD2NFHStYDl2dB0wLgNDN7roupjRWXK8zswIDF2Kn45v+mw3zIM4GRLHN4n6QFZvZkt4jW+dk0swlJV4eaQLSSY+lm419RrFdBhr0NZS3dQ95R4YBPAObU3OCpjm9WxRrd2oz0xUn4zGwfsNl5VoYgcwT4maQhM2s7/wvPiYuUe/pBftDTkjKUAtOB3l5URFK90ouWBzqfrDAZ46EO2Q8Om1nrfyg2SXy60W93FGKHErgEuFvSlWa2s6pgIelK4HtBEGIFaQzYUki63A+n7hXQPOANwVR0HPlOM3vetVwVh21BkjZImmqh/YtmtnWGmdiknR3Xzo2S7gPeGYoGye+9A3hI0kY/nP1Zof3NFe4q8flrZqbCk9m3T5G+mKyWHtWuDYeVtPtZr7QMZ4HL+QPw5LT/UH44fc5z0lV8Avh9dnPSCCZ3lbeq3DwWdVrO19VmtllSs+HM7nhS3qnRymCnJ/wgtwC3ufS1g5/Y61KWctcoDJ2arRX6mWtn/RLZzJ4GVjJ5LVdkl9OquFBvhwsECxcHw8A6M/uq14TLxoDRWbLbw17bXZXfFgRJvMYFZigckKYxUqwStrpVqLypplUaaE03t00z2+zWcLvzxcItVCrKNENP9sVBA/iWmX3c3U5pZmq4XW76wTRrtgaTX439ELjEzPaHTziiJJqZ/dEL949NAX9sQ6HPIdE+K4ybUzMgOTkwbLjHGjnMDmumeSdO0X82zewPwIXAtcDu8DmKVdCa/pvwHP0iM/tGik9SDbpg8ib+x5kf7JW8j3seeq+Z7e51axLM7f2SLgAu8+L9yACfLP45/E4atBlYEyyFAXtq4DwCfD/48mTmnupSDI9R/iYmvyyIaz7SY16vgGgc+I6km5m8fFgOvIVXfmp5EHiSyS8f7jKzbd0+tfwno1eu1n9yOjQAAAAASUVORK5CYII="

feed = {"room": "SALA TECH", "events": [], "updated": 0, "error": ""}
ui = {"view": 0, "toast": "", "toast_until": 0, "pressed": 0, "raised": 0}
fonts, fitted = {}, {}


def demo_events():
    """Sample bookings, including one that lasts several days."""
    now, day = time.time(), 86400
    midnight = time.mktime(datetime.date.today().timetuple())
    return [{"title": "Revisión firmware báscula", "start": now - 900, "end": now + 1500, "organizer": "Jose Pavas", "guests": ["Ana", "Carlos", "Laura"]},
            {"title": "Planeación sprint", "start": now + 2400, "end": now + 6000, "organizer": "Ana Gómez", "guests": ["Jose", "Carlos"]},
            {"title": "Auditoría de calidad", "start": midnight + 2 * day, "end": midnight + 5 * day, "organizer": "Laura Ríos", "guests": []},
            {"title": "Demo cliente", "start": midnight + 6 * day + 9 * 3600, "end": midnight + 6 * day + 10.5 * 3600, "organizer": "Carlos Mesa", "guests": ["Jose"]}]


def fetch():
    """Keep the bookings fresh; remember the last good answer so a network cut does not blank the sign."""
    while True:
        try:
            data = json.load(urllib.request.urlopen(open(URL_FILE).read().strip(), timeout=20))
            for event in data["events"]:  # the feed builds names from e-mail addresses, all in lower case
                event["organizer"] = event["organizer"].title()
                event["guests"] = [guest.title() if guest.islower() else guest for guest in event["guests"]]
            feed.update(room=data["room"], events=data["events"], updated=time.time(), error="")
            json.dump(feed, open(CACHE_FILE, "w"))
        except FileNotFoundError:
            feed["error"] = "Falta conectar el calendario"
        except (OSError, ValueError, KeyError):
            feed["error"] = "Sin conexión con el calendario"
        time.sleep(REFRESH_SECONDS)


def clock(stamp):
    return time.strftime("%H:%M", time.localtime(stamp))


def when(stamp, now, is_end=False):
    """Time for today, day and time for any other day, day alone for whole-day bookings."""
    if is_end and time.localtime(stamp)[3:5] == (0, 0):
        stamp -= 1  # a booking that ends at midnight belongs to the day before
    there, here = time.localtime(stamp), time.localtime(now)
    if there[:3] == here[:3]:
        return clock(stamp)
    apart = (datetime.date(*there[:3]) - datetime.date(*here[:3])).days
    day = "mañana" if apart == 1 else "%s %d %s" % (DAYS[there.tm_wday], there.tm_mday, MONTHS[there.tm_mon - 1])
    whole_day = there[3:5] == (0, 0) or (is_end and there[3:5] == (23, 59))
    return day if whole_day else day + " " + clock(stamp)


def period(event, now):
    """Start and end of a booking, without repeating the day when both fall on the same one."""
    start, end = when(event["start"], now), when(event["end"], now, True)
    if time.localtime(event["start"])[:3] == time.localtime(event["end"] - 1)[:3]:
        return start if start == end else "%s – %s" % (start, clock(event["end"]))
    return "%s – %s" % (start, end)


def amount(seconds):
    """A duration as a number and its unit: minutes, then hours, then days."""
    if seconds < 100 * 60:
        return str(int(seconds // 60) + 1), "min"
    if seconds < 36 * 3600:
        return str(round(seconds / 3600)), "h"
    return str(round(seconds / 86400)), "días"


def describe(now, theme):
    """Everything the layouts need to know about this moment, with the colours of the chosen theme."""
    events = sorted((e for e in feed["events"] if e["end"] > now), key=lambda e: e["start"])
    current = next((e for e in events if e["start"] <= now), None)
    coming = next((e for e in events if e["start"] > now), None)
    state = "OCUPADA" if current else "PRONTO" if coming and coming["start"] - now < WARN_SECONDS else "LIBRE"
    shown = current or (coming if state == "PRONTO" else None)
    featured = shown or coming  # a free room still has something to show: its next booking
    after = next((e for e in events if e["start"] > featured["start"]), None) if featured else None
    if current:
        big, unit = amount(current["end"] - now)
        caption = unit + " restantes"
    elif shown:
        big, unit = amount(coming["start"] - now)
        caption = unit + " para iniciar"
    elif coming and time.localtime(coming["start"])[:3] == time.localtime(now)[:3]:
        big, caption = clock(coming["start"]), "próxima reserva hoy"
    elif coming:
        there = time.localtime(coming["start"])
        big, caption = "%d %s" % (there.tm_mday, MONTHS[there.tm_mon - 1]), "próxima reserva\n" + when(coming["start"], now)
    else:
        big, caption = "", "sin reservas próximas"
    stale = feed["updated"] and now - feed["updated"] > STALE_SECONDS
    note = feed["room"] + ("  ·  datos de " + clock(feed["updated"]) if stale else "")
    names = ("page", "card", "ink", "muted", "card_ink", "card_muted", "logo")
    colour = THEMES[theme][7][("OCUPADA", "PRONTO", "LIBRE").index(state)]
    moment = {"now": now, "events": events, "current": current, "coming": coming, "shown": shown, "featured": featured, "after": after, "state": state,
              "colour": colour, "on_colour": NAVY if colour == WHITE else WHITE, "big": big, "caption": caption, "note": note}
    moment.update(zip(names, THEMES[theme]))
    return moment


def card(x1, y1, x2, y2, radius, colour):
    """Rounded rectangle: a smoothed polygon whose corners are doubled control points."""
    points = (x1 + radius, y1, x2 - radius, y1, x2, y1, x2, y1 + radius, x2, y2 - radius, x2, y2,
              x2 - radius, y2, x1 + radius, y2, x1, y2, x1, y2 - radius, x1, y1 + radius, x1, y1)
    return canvas.create_polygon(points, smooth=True, fill=colour, width=0)


def wrap(words, measure, limit):
    """Break words into rows no wider than `limit` pixels."""
    rows = []
    for word in words:
        if rows and measure(rows[-1] + " " + word) <= limit:
            rows[-1] += " " + word
        else:
            rows.append(word)
    return rows


def share(words, count, measure):
    """Split words into `count` consecutive groups of similar width, so no page is left with a stray word."""
    target, groups = measure(" ".join(words)) / count, [[]]
    for word in words:
        if groups[-1] and len(groups) < count and measure(" ".join(groups[-1] + [word])) > target:
            groups.append([])
        groups[-1].append(word)
    return groups


def fit(content, weight, size, limit, lines, height=0):
    """Make text fit a box without ever cutting it.

    First it wraps onto the allowed lines, then it shrinks the type, but never below
    about three quarters of the designed size nor 12 px. Text that still does not fit is
    split into balanced pages of whole words that take turns every four seconds.
    Returns the pages and the type size; the result is remembered because measuring is slow.
    """
    key = (content, weight, size, limit, lines, height)
    if key not in fitted:
        if len(fitted) > 300:
            fitted.clear()
        measure = lambda candidate: fonts.setdefault((weight, candidate), tkinter.font.Font(font=(FONT + " " + weight, -candidate))).measure
        words, floor = content.split(), min(size, max(12, round(size * 0.72)))
        limit *= 0.92  # the canvas draws text a little wider than the font reports
        for candidate in range(size, floor - 1, -1):
            rows = wrap(words, measure(candidate), limit)
            if height:  # a box given in pixels holds more lines of smaller type
                lines = max(1, int(height // (candidate + 3)))
            if len(rows) <= lines:
                fitted[key] = (["\n".join(rows)], candidate)
                break
        else:
            room = limit - 2 * measure(floor)("…")
            for count in range(2, len(words) + 1):
                pages = [wrap(group, measure(floor), room) for group in share(words, count, measure(floor))]
                if all(len(rows) <= lines for rows in pages):
                    break
            fitted[key] = (["\n".join(rows) for rows in pages], floor)
    pages, chosen = fitted[key]
    turn = int(time.time() / 4) % len(pages)
    return ("… " if turn else "") + pages[turn] + (" …" if turn < len(pages) - 1 else ""), chosen


def label(x, y, content, colour=NAVY, weight="Medium", size=13, anchor="nw", width=0, limit=0, lines=1, height=0):
    """Draw text. `width` simply wraps it; `limit` and `lines` define a box the text is fitted into."""
    justify = "center" if anchor in ("n", "center") else "left"
    if limit:
        content, size = fit(content, weight, size, limit, lines, height)
    return canvas.create_text(x, y, text=content, fill=colour, anchor=anchor, width=width, justify=justify, font=(FONT + " " + weight, -size))


def header(m, pill=""):
    """Logo on the left, clock and room name on the right, and optionally the state in a pill between them."""
    canvas.config(bg=m["page"])
    canvas.create_image(16, 18, anchor="nw", image=logos[m["logo"]])
    label(466, 12, clock(m["now"]), m["ink"], "Bold", 22, "ne")
    label(466, 39, m["note"], m["muted"], "Demi Bold", 10, "ne", limit=130)
    if pill:
        card(150, 14, 330, 46, 16, m["colour"])
        label(240, 30, pill, m["on_colour"], "Bold", 11, "center", limit=164)


def people(m, x, title, limit, size, bottom):
    """Who booked the room and who is invited, right under the title; the guests use every line left above `bottom`."""
    event, y = m["featured"], canvas.bbox(title)[3] + 12
    label(x, y, "Reservó", m["card_muted"], "Medium", size)
    label(x + 62, y, event["organizer"], m["card_ink"], "Demi Bold", size, limit=limit - 62)
    names, top = ", ".join(event["guests"]) or "nadie más", y + size + 6
    column = fit(names, "Demi Bold", size, limit - 62, 1, bottom - top)[0]
    if "…" not in column:  # everybody fits beside the "Con" label
        label(x, top, "Con", m["card_muted"], "Medium", size)
        label(x + 62, top, names, m["card_ink"], "Demi Bold", size, limit=limit - 62, height=bottom - top)
    else:  # otherwise the list takes the whole width of the card
        label(x, top, "Con  " + names, m["card_ink"], "Demi Bold", size, limit=limit, height=bottom - top)


def details(m, x, y, limit, size, small, bottom):
    """Title, organiser and guests sharing one box: the title gives up size until the whole guest list fits."""
    event = m["featured"]
    names = ", ".join(event["guests"]) or "nadie más"
    for candidate in range(size, round(size * 0.72) - 1, -1):
        text, chosen = fit(event["title"], "Extra Bold", candidate, limit, 3)
        top = y + (text.count("\n") + 1) * (chosen + 5) + 12 + small + 6
        if "…" not in fit(names, "Demi Bold", small, limit - 62, 1, bottom - top)[0]:
            break
        if "…" not in fit("Con  " + names, "Demi Bold", small, limit, 1, bottom - top)[0]:
            break
    people(m, x, label(x, y, event["title"], m["card_ink"], "Extra Bold", candidate, limit=limit, lines=3), limit, small, bottom)


def following(m):
    after = m["after"]
    return "SIGUE   %s   %s" % (when(after["start"], m["now"]), after["title"]) if after else "Sin más reservas"


def countdown(m):
    """The big figure and its caption on one line: "25 min restantes", "próxima reserva 15 dic"."""
    caption = m["caption"].split("\n")[0]
    return ("%s %s" % ((caption, m["big"]) if caption.startswith("próxima") else (m["big"], caption))).strip()


def view_cards(m):
    """Status panel on the left, booking details on the right."""
    canvas.config(bg=m["page"])
    card(10, 10, 162, 262, 26, m["colour"])
    label(86, 32, m["state"], m["on_colour"], "Extra Bold", 23, "n")
    label(86, 84, m["big"], m["on_colour"], "Extra Bold", 66 if len(m["big"]) < 4 else 36, "n")
    label(86, 176, m["caption"], m["on_colour"], "Demi Bold", 13, "n", 136)
    canvas.create_image(178, 18, anchor="nw", image=logos[m["logo"]])
    label(468, 12, clock(m["now"]), m["ink"], "Bold", 22, "ne")
    label(468, 39, m["note"], m["muted"], "Demi Bold", 10, "ne", limit=130)
    card(176, 60, 470, 222, 20, m["card"])
    featured = m["featured"]
    kicker = "EN CURSO" if m["current"] else "A CONTINUACIÓN" if m["shown"] else "PRÓXIMA RESERVA"
    label(192, 74, kicker + "  ·  " + period(featured, m["now"]) if featured else "DISPONIBLE", m["card_muted"], "Bold", 11, limit=266)
    if featured:
        details(m, 192, 92, 266, 22, 14, 220)
    else:
        label(192, 92, "Sin reservas próximas", m["card_ink"], "Extra Bold", 22, limit=266)
        label(192, 130, "Puedes usarla ahora.", m["card_muted"], "Medium", 14)
    card(176, 232, 470, 262, 15, m["card"])
    label(192, 247, following(m), m["card_muted"], "Demi Bold", 11, "w", limit=264)


def view_agenda(m):
    """The next bookings as a list, the one in progress highlighted."""
    header(m, "%s  ·  %s" % (m["state"], countdown(m)) if m["big"] else m["state"])
    for row, event in enumerate(m["events"][:4]):
        top, active = 58 + row * 52, event is m["current"]
        card(12, top, 468, top + 46, 16, m["colour"] if active else m["card"])
        label(26, top + 8, period(event, m["now"]), m["on_colour"] if active else m["card_muted"], "Bold", 11, limit=280)
        label(26, top + 23, event["title"], m["on_colour"] if active else m["card_ink"], "Extra Bold", 15, limit=430)
        label(456, top + 8, event["organizer"], m["on_colour"] if active else m["card_muted"], "Demi Bold", 11, "ne", limit=140)
    if not m["events"]:
        label(240, 150, "Sin reservas próximas", m["ink"], "Extra Bold", 20, "center")


def view_focus(m):
    """One word that can be read from the end of the corridor, on the colour of the state."""
    inverse = dict(m, page=m["colour"], ink=m["on_colour"], muted=m["on_colour"], logo="navy" if m["colour"] == WHITE else "white")
    header(inverse)
    label(240, 112, m["state"], m["on_colour"], "Extra Bold", 76, "center")
    card(70, 162, 410, 200, 19, m["on_colour"])
    label(240, 181, countdown(m) or m["caption"], WHITE if m["on_colour"] == NAVY else NAVY, "Bold", 15, "center", limit=310)
    shown = m["shown"] or m["coming"]
    label(240, 236, "%s  ·  %s" % (shown["title"], shown["organizer"]) if shown else "", m["on_colour"], "Demi Bold", 14, "center", limit=440, lines=2)


def view_timeline(m):
    """Today from 06:00 to 20:00 as a bar: booked blocks, and a marker for now."""
    header(m, m["state"])
    left, right, first, last = 24, 456, 6, 20
    midnight = time.mktime(datetime.date.today().timetuple())
    place = lambda stamp: left + (right - left) * min(1, max(0, ((stamp - midnight) / 3600 - first) / (last - first)))
    card(left - 8, 96, right + 8, 150, 18, m["card"])
    for event in m["events"]:
        if place(event["end"]) - place(event["start"]) > 1:
            card(place(event["start"]), 104, max(place(event["end"]), place(event["start"]) + 8), 142, 6, m["card_ink"])
    for hour in range(first, last + 1, 2):
        label(place(midnight + hour * 3600), 160, "%02d" % hour, m["muted"], "Demi Bold", 10, "n")
    if first * 3600 <= m["now"] - midnight <= last * 3600:
        canvas.create_line(place(m["now"]), 88, place(m["now"]), 156, fill=OCHRE, width=3, capstyle="round")
    shown, after = m["shown"], m["after"]
    label(24, 190, shown["title"] if shown else "Sala libre", m["ink"], "Extra Bold", 18, limit=432)
    label(24, 216, "%s  ·  %s" % (shown["organizer"], period(shown, m["now"])) if shown else countdown(m) or m["caption"], m["muted"], "Demi Bold", 12, limit=432)
    label(24, 244, following(m) if after and shown else "", m["muted"], "Demi Bold", 11, limit=432)


def view_clock(m):
    """A wall clock first, the state of the room underneath."""
    canvas.config(bg=m["page"])
    canvas.create_image(240, 30, image=logos[m["logo"]])
    label(240, 104, clock(m["now"]), m["ink"], "Extra Bold", 92, "center")
    card(60, 166, 420, 208, 21, m["colour"])
    label(240, 187, "%s  ·  %s" % (m["state"], countdown(m) or m["caption"]), m["on_colour"], "Bold", 15, "center", limit=330)
    shown = m["shown"] or m["coming"]
    label(240, 238, "%s  ·  %s" % (shown["title"], shown["organizer"]) if shown else m["note"], m["muted"], "Demi Bold", 13, "center", limit=440, lines=2)


def view_week(m):
    """Seven days from today, one column each, so bookings that last whole days are visible at a glance."""
    header(m, "%s  ·  %s" % (m["state"], countdown(m)) if m["big"] else m["state"])
    midnight, first, last = time.mktime(datetime.date.today().timetuple()), 6, 20
    for column in range(7):
        day = midnight + column * 86400
        left, there = 12 + column * 66, time.localtime(day + 43200)
        card(left, 58, left + 60, 222, 14, m["card"])
        label(left + 30, 66, "HOY" if column == 0 else DAYS[there.tm_wday].upper(), m["card_muted"], "Bold", 10, "n")
        label(left + 30, 79, str(there.tm_mday), m["card_ink"], "Extra Bold", 18, "n")
        place = lambda stamp: 108 + 106 * min(1, max(0, ((stamp - day) / 3600 - first) / (last - first)))
        for event in m["events"]:
            if place(event["end"]) - place(event["start"]) > 1:
                card(left + 8, place(event["start"]), left + 52, max(place(event["end"]), place(event["start"]) + 8), 5, NAVY if event is not m["current"] else OCHRE)
    coming = m["shown"] or m["coming"]
    label(240, 244, "%s  ·  %s  ·  %s" % (period(coming, m["now"]), coming["title"], coming["organizer"]) if coming else "Sin reservas próximas", m["ink"], "Bold", 12, "center", limit=450, lines=2)


def view_ring(m):
    """A ring that fills as the meeting in progress advances, with the details beside it."""
    canvas.config(bg=m["page"])
    canvas.create_image(16, 18, anchor="nw", image=logos[m["logo"]])
    current = m["current"]
    done = (m["now"] - current["start"]) / (current["end"] - current["start"]) if current else 0
    canvas.create_oval(28, 68, 192, 232, outline=WHITE, width=16)
    if done > 0:
        canvas.create_arc(28, 68, 192, 232, start=90, extent=-359.9 * done, style="arc", outline=NAVY, width=16)
    label(110, 142, m["big"], NAVY, "Extra Bold", 54 if len(m["big"]) < 4 else 26, "center")
    label(110, 180, m["caption"].split("\n")[0], NAVY, "Bold", 11, "center", 110)
    card(214, 12, 470, 260, 24, m["card"])
    label(232, 26, m["state"], m["card_ink"], "Extra Bold", 30)
    label(452, 32, clock(m["now"]), m["card_muted"], "Bold", 16, "ne")
    featured = m["featured"]
    label(232, 74, period(featured, m["now"]) if featured else m["note"], m["card_muted"], "Bold", 11, limit=222)
    if featured:
        details(m, 232, 92, 222, 20, 13, 220)
    else:
        label(232, 92, "Sin reservas próximas", m["card_ink"], "Extra Bold", 20, limit=222)
        label(232, 128, "Puedes usarla ahora.", m["card_muted"], "Medium", 13)
    canvas.create_line(232, 224, 452, 224, fill=MIST, width=2)
    label(232, 241, following(m), m["card_muted"], "Demi Bold", 11, "w", limit=222)


VIEWS = (("Tarjetas", view_cards, "Claro"), ("Línea de tiempo", view_timeline, "Azul noche"), ("Anillo", view_ring, "Ocre"), ("Reloj", view_clock, "Salvia"),
         ("Agenda", view_agenda, "Negro"), ("Semana", view_week, "Gris"), ("Foco", view_focus, "Claro"))  # every layout has its own colour


def draw():
    now = time.time()
    name, view, theme = VIEWS[ui["view"]]
    canvas.delete("all")
    if feed["error"] and not feed["updated"]:  # never had data: say so instead of showing a sign that could be wrong
        canvas.config(bg=NAVY)
        canvas.create_image(16, 18, anchor="nw", image=logos["white"])
        label(240, 130, feed["error"], WHITE, "Extra Bold", 22, "center", 420)
        label(240, 176, "El letrero no puede saber si la sala está ocupada.", WHITE, "Medium", 13, "center", 420)
    else:
        view(describe(now, theme))
    if now < ui["toast_until"]:
        dark = THEMES[theme][0] in (NAVY, BLACK)
        card(70, 230, 410, 264, 17, WHITE if dark else NAVY)
        label(240, 247, ui["toast"], NAVY if dark else WHITE, "Bold", 11, "center", limit=320)
    if now - ui["raised"] > 5:  # nothing else may cover the sign
        root.attributes("-topmost", True)
        root.lift()
        ui["raised"] = now
    root.after(1000 - int(now * 1000) % 1000, draw)


def title_of(index):
    return VIEWS[index][0]


def next_view(_event):
    if time.time() - ui["pressed"] < 0.4:  # a held key repeats; count it once
        return "break"
    ui["pressed"] = time.time()
    ui["view"] = (ui["view"] + 1) % len(VIEWS)
    ui.update(toast="%d/%d  %s  ·  ENTER la deja fija" % (ui["view"] + 1, len(VIEWS), title_of(ui["view"])), toast_until=time.time() + 5)
    return "break"  # keep TAB from moving keyboard focus


def keep_view(_event):
    open(VIEW_FILE, "w").write(str(ui["view"]))
    ui.update(toast="Vista «%s» guardada" % title_of(ui["view"]), toast_until=time.time() + 3)


root = tk.Tk(className="roomsign")
root.attributes("-fullscreen", True, "-topmost", True)
root.config(cursor="none")
canvas = tk.Canvas(root, width=480, height=272, highlightthickness=0)
canvas.pack()
logos = {"navy": tk.PhotoImage(data=LOGO_NAVY), "white": tk.PhotoImage(data=LOGO_WHITE)}
if os.path.exists(VIEW_FILE):
    ui["view"] = int(open(VIEW_FILE).read().strip() or 0) % len(VIEWS)
if "--demo" in sys.argv:
    feed.update(events=demo_events(), room="SALA TECH · DEMO", updated=time.time())
else:
    if os.path.exists(CACHE_FILE):
        feed.update(json.load(open(CACHE_FILE)))
    threading.Thread(target=fetch, daemon=True).start()
root.bind("<Tab>", next_view)
root.bind("<Return>", keep_view)
if "--demo" in sys.argv:  # at the door nobody should be able to close the sign
    root.bind("<Escape>", lambda _event: root.destroy())
draw()
root.mainloop()
