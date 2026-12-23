# SGP017: time zone (tag DF EF 43). Set date/ time with time zone 00, change the time zone with 04-00, then the
# date/ time of 03-02 must be the converted one. Time zones +01:00 to +14:00, +12:45, -01:00 to -12:00, and the
# same with daylight saving time.
# Converted from SGP017.pts. No card needed.
# Corrected in this script only (the Docklight files are unchanged):
# - expected times of the two daylight saving parts (they were shifted by one time zone in SGP017.pts)
# - +12:00/ +13:00/ +14:00 with daylight saving time: sign 2B (+), SGP017.ptp sends 2D (-)
# - +14:00 with daylight saving time: 10:00 is set, SGP017.pts sets 12:15
# The reader keeps the last date/ time and time zone of the test, same as Docklight.

import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

LIMIT_MS = 10000     # response time limit of every command (Docklight: 10000 ms)
CONFIGURATION_OK = "56 69 56 4F 74 65 63 68 32 00 04 00"

# 1999-12-31 is set, 2000-01-01 is expected
PLUS = (    # time zone, time that is set, time after the change
    ("+01:00", "23:59", "00:59"),
    ("+02:00", "23:00", "01:00"),
    ("+03:00", "22:00", "01:00"),
    ("+04:00", "21:00", "01:00"),
    ("+05:00", "20:00", "01:00"),
    ("+06:00", "19:00", "01:00"),
    ("+07:00", "18:00", "01:00"),
    ("+08:00", "17:00", "01:00"),
    ("+09:00", "16:00", "01:00"),
    ("+10:00", "15:00", "01:00"),
    ("+11:00", "14:00", "01:00"),
    ("+12:00", "13:00", "01:00"),
    ("+13:00", "12:00", "01:00"),
    ("+14:00", "11:00", "01:00"),
    ("+12:45", "12:15", "01:00"),
)
PLUS_DST = (    # daylight saving time adds one more hour
    ("+00:00", "23:59", "00:59"),
    ("+01:00", "23:00", "01:00"),
    ("+02:00", "22:00", "01:00"),
    ("+03:00", "21:00", "01:00"),
    ("+04:00", "20:00", "01:00"),
    ("+05:00", "19:00", "01:00"),
    ("+06:00", "18:00", "01:00"),
    ("+07:00", "17:00", "01:00"),
    ("+08:00", "16:00", "01:00"),
    ("+09:00", "15:00", "01:00"),
    ("+10:00", "14:00", "01:00"),
    ("+11:00", "13:00", "01:00"),
    ("+12:00", "12:00", "01:00"),
    ("+13:00", "11:00", "01:00"),
    ("+14:00", "10:00", "01:00"),
)

# 2000-01-01 is set, 1999-12-31 is expected
MINUS = (    # same columns
    ("-01:00", "00:30", "23:30"),
    ("-02:00", "01:00", "23:00"),
    ("-03:00", "02:00", "23:00"),
    ("-04:00", "03:00", "23:00"),
    ("-05:00", "04:00", "23:00"),
    ("-06:00", "05:00", "23:00"),
    ("-07:00", "06:00", "23:00"),
    ("-08:00", "07:00", "23:00"),
    ("-09:00", "08:00", "23:00"),
    ("-10:00", "09:00", "23:00"),
    ("-11:00", "10:00", "23:00"),
    ("-12:00", "11:00", "23:00"),
)
MINUS_DST = (    # daylight saving time adds one more hour
    ("-02:00", "00:30", "23:30"),
    ("-03:00", "01:00", "23:00"),
    ("-04:00", "02:00", "23:00"),
    ("-05:00", "03:00", "23:00"),
    ("-06:00", "04:00", "23:00"),
    ("-07:00", "05:00", "23:00"),
    ("-08:00", "06:00", "23:00"),
    ("-09:00", "07:00", "23:00"),
    ("-10:00", "08:00", "23:00"),
    ("-11:00", "09:00", "23:00"),
    ("-12:00", "10:00", "23:00"),
)

received = ""        # all frames since the last clear_replies()
no_reply_at = None   # start time of a command that got no reply
quiet_until = 0      # NGAT can lose a frame for some time after a command without reply
watch = Stopwatch.StartNew()


def send(name, command):
    # Send a command and keep its replies for wait()
    global received, no_reply_at, quiet_until
    start = now_ms()
    DL.SendIOCommand("IDG", command, LIMIT_MS, 1)
    frames = []
    if now_ms() - start < LIMIT_MS:      # else: no reply, NGAT still holds the previous one
        for i in range(10):
            frame = spaced(DL.Get_RXResponse(i))
            if not frame:
                break
            frames.append(frame)
    if frames:
        received += " " + " ".join(frames)
        no_reply_at = None
        quiet_until = 0
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
        no_reply_at = start
        quiet_until = now_ms() + 3000


def wait(name, pattern):
    # 1 = expected reply received, 0 = not. Checks the frames received so far, then listens up to LIMIT_MS.
    # After a command without reply the time already waited counts.
    global received
    end = (now_ms() if no_reply_at is None else no_reply_at) + LIMIT_MS
    while not matches(pattern):
        if now_ms() >= end:
            DL.SetWindowText("Orange", "[%s] not received (%d ms)" % (name, LIMIT_MS))
            return 0
        frame = listen(100)
        if frame:
            received += " " + frame
        else:
            pause(10)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def matches(pattern):
    return re.search(pattern, received) is not None


def listen(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        frame = spaced(DL.GetResponse(ms))
    except Exception:
        frame = ""
    if frame:
        log("RX (no command sent): " + frame)
    return frame


def clear_replies():
    # Frames that arrived before the next command do not count any more
    global received
    for i in range(20):
        if not listen(50):
            break
    received = ""


def spaced(frame):
    # "5669..." or "56 69 ..." => "56 69 ..."
    frame = "".join(str(frame or "").upper().split())
    return " ".join(frame[i:i + 2] for i in range(0, len(frame), 2))


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def step(name, command, expected, pattern):
    # Send one command and check its reply
    clear_replies()
    log("--- " + name)
    send(name, command)
    ok = wait(expected, pattern)
    pause(200)
    return ok


def set_date_time(date, time_text):
    # 04-00 with time zone 00 00 00 00
    command = "04 00 DF EF 43 04 00 00 00 00 9A 03 " + digits(date) + " 9F 21 03 " + digits(time_text) + " 00"
    return step("04-00 Set date & time = " + date + " " + time_text, command, "04-00 OK", CONFIGURATION_OK)


def set_time_zone(zone, dst):
    # Sign 2B = +, 2D = -. Hours and minutes in hex, last byte 01 = daylight saving time
    sign = "2B" if zone[0] == "+" else "2D"
    hour, minute = zone[1:].split(":")
    command = "04 00 DF EF 43 04 %s %02X %02X %02X" % (sign, int(hour), int(minute), dst)
    name = "04-00 Set time zone = " + zone + (" w/ daylight saving time" if dst else "")
    return step(name, command, "04-00 OK", CONFIGURATION_OK)


def check_date_time(date, time_text):
    # 03-02: tag 9A = date, tag 9F 21 = time (the seconds are not checked), up to 8 bytes between them
    pattern = "9A 03 " + digits(date) + " (?:[0-9A-F]{2} ){0,8}9F 21 03 " + digits(time_text)
    expected = date + " " + time_text
    if step("03-02 Get Configuration", "03 02", expected, pattern):
        return 1
    found = re.search("9A 03 (.. .. ..) .*?9F 21 03 (.. .. ..)", received)
    if found:
        log("Expected %s, reader has %s %s" % (expected, found.group(1), found.group(2)))
    return 0


def digits(text):
    # "99-12-31" => "99 12 31", "23:59" => "23 59"
    return text.replace("-", " ").replace(":", " ")


def test_zones(zones, dst, date, new_date):
    # Stops at the first time zone that fails
    for zone, time_text, new_time in zones:
        if not (
            set_date_time(date, time_text)
            and check_date_time(date, time_text)
            and set_time_zone(zone, dst)
            and check_date_time(new_date, new_time)
        ):
            return 0
        log("///////////////////////////////////////////////////////////////////")
    return 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SGP017")
result = (
    test_zones(PLUS, 0, "99-12-31", "00-01-01")
    and test_zones(MINUS, 0, "00-01-01", "99-12-31")
    and test_zones(PLUS_DST, 1, "99-12-31", "00-01-01")
    and test_zones(MINUS_DST, 1, "00-01-01", "99-12-31")
)

# ---------------- RESULT ----------------
if not result:
    fail("Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
