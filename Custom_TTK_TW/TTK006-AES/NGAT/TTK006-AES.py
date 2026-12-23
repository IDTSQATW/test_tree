# TTK006-AES: contact reader with AES DUKPT key and data encryption. A card that can not be powered on (fallback to
# MSR), some swipes that can not be read, then a good swipe: the card data must come encrypted.
# A contact transaction must still work after each fallback. The key is loaded again before the second round.
# Converted from TTK006-AES.pts. Cards: Discover, EMV Test Card T=0.

import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# name: (command, timeout in ms), same as in TTK006-AES.txt
COMMANDS = {
    "Erase All Keys": ("83 00", 2000),
    "Load Plaintext KPK Component (the 1st)": ("80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43", 2000),
    "Load DUKPT key (key index 5)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46", 2000),
    "1-use AES to encrypt (C7-32)": ("C7 32 01", 2000),
    "Get account DUKPT encryption type (C7-33)": ("C7 33", 2000),
    "Data Encryption Enable (C7-36)": ("C7 36 03", 2000),
    "05-01 Cancel transaction": ("05 01", 5000),
    "60-10 fallback w/o dfef52 (default = 5)": ("60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", 10000),
    "c7-3a": ("C7 3A", 5000),
    "c7-3b": ("C7 3B", 5000),
    "04-09": ("04 09", 5000),
    "60-11": ("60 11 00 00 78", 10000),
    "60-12": ("60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30", 10000),
}

# Expected replies (?? = any byte)
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "60-xx 63 status": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
    "USE MAGSTRIPE": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 13 1C 02 00 00 00 23 0F",
    "data check": "56 69 56 4F 74 65 63 68 32",
    "TRY MSR AGAIN": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 40 1C 02 00 00 00 9D 7B",
    "LAST MSR TRY": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 41 1C 02 00 00 00 D8 DB",
    "60-10 00 11": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? CA DF EE 25 02 00 07 57 00 5A 00 5F 34 00 5F 20 00 5F 24 00 9F 20 00 5F 25 00 5F 2D 00 50 00 4F 00 84 00",
    "9f39": "9F 39 01 80",
    "df30": "FF EE 01 ?? DF 30 01 0C",
    "dfee26": "DF EE 26 01 CA",
    "dfef4c-4d-1": "DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 30 CB 3F 04 BD 2E BB 21 96 AB DA D6 B0 6D 77 09 8D E2 3A 3E 89 89 F4 4F 0D 5E 2F 63 92 E2 29 EE A9 A3 DD 3C 65 49 8B FD 4F 56 7A 04 83 90 BF 29 34",
    "df4b-1": "DF 4B 81 85 01 01 50 E4 4A CA A5 26 DD 68 74 E0 77 D2 64 97 64 02 AE F9 05 A6 30 FC 7E 1C B8 96 7E 51 88 26 9E CC 27 36 D4 FF E8 BF B9 14 7E BC F9 DC C2 54 87 8F B4 6D 7A 83 2C 49 26 53 B9 CD 61 8E 93 42 58 4F 8E 93 FB B2 57 35 DE A0 75 59 7C 60 BE F0 15 6B 65 30 CB 3F 04 BD 2E BB 21 96 AB DA D6 B0 6D 77 09 8D E2 3A 3E 89 89 F4 4F 0D 5E 2F 63 92 E2 29 EE A9 F5 FD 93 69 15 35 7A BA BB 46 0B 23 3B 21 87 DE 00",
    "df4d-4f": "DF 4D 05 05 00 00 50 00 DF 4F 01 01",
    "df4a-1": "DF 4A 0A 62 99 49 01 2C 00 04 60 00 01",
    "c7-3a resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 00 01 00 02 01 00",
    "c7-3b resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "60-10 00 10": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C2 DF EE 25 02 00 10",
    "60-11 00 04": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C2 DF EE 25 02 00 04",
    "60-12 00 02": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C2 DF EE 25 02 00 02",
}

# erase all keys and load the AES DUKPT key: command, expected reply
LOAD_KEY = (
    ("Erase All Keys", "erase key ok"),
    ("1-use AES to encrypt (C7-32)", "set dukpt type"),
    ("Get account DUKPT encryption type (C7-33)", "get dukpt type"),
    ("Load Plaintext KPK Component (the 1st)", "load kpk ok"),
    ("Load Plaintext KPK Component (the last)", "load kpk ok"),
    ("Load KPK", "load kpk ok"),
    ("Load DUKPT key (key index 5)", "dukpt ok"),
)

# What the reply after the good swipe must contain
CARD_DATA = (
    "60-10 00 11",
    "9f39",
    "df30",
    "dfee26",
    "dfef4c-4d-1",
    "df4d-4f",
    "df4b-1",
    "df4a-1",
)

received = ""        # all frames since the last clear_replies()
no_reply_at = None   # start time of a command that got no reply
quiet_until = 0      # NGAT can lose a frame for some time after a command without reply
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the table above and keep its replies for wait()
    global received, no_reply_at, quiet_until
    command, timeout_ms = COMMANDS[name]
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    frames = []
    if now_ms() - start < timeout_ms:      # else: no reply, NGAT still holds the previous one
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


def wait(name, limit_ms):
    # 1 = expected reply received, 0 = not. Checks the frames received so far, then listens up to limit_ms.
    # After a command without reply the time already waited counts.
    global received
    end = (now_ms() if no_reply_at is None else no_reply_at) + limit_ms
    while not matches(RX[name]):
        if now_ms() >= end:
            DL.SetWindowText("Orange", "[%s] not received (%d ms)" % (name, limit_ms))
            return 0
        frame = listen(100)
        if frame:
            received += " " + frame
        else:
            pause(10)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def matches(pattern):
    # ?? = any byte, ** = optional byte
    pattern = pattern.replace("??", "[0-9A-F]{2}").replace(" **", "(?: [0-9A-F]{2})?")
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


def message(text):
    # Show a message box. True = OK / Yes
    global no_reply_at
    if quiet_until > now_ms():
        pause(quiet_until - now_ms())
    answer = DL.ShowMessageBox("", text, 0)
    no_reply_at = None
    return answer == 1


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def step(name, expected, pause_ms=0):
    # Send one command and check its reply
    clear_replies()
    log("--- " + name)
    send(name)
    ok = wait(expected, COMMANDS[name][1])
    pause(pause_ms)
    return ok


def load_key():
    # Stops at the first command that fails
    for name, expected in LOAD_KEY:
        if not step(name, expected, 500):
            log(name + ": FAIL!")
            return 0
    return 1


def swipe(text, expected, limit_ms):
    # Ask for a swipe and wait for the reply. Frames that arrive while the box is open count too
    clear_replies()
    message(text)
    return wait(expected, limit_ms)


def silent_swipe():
    # 1 = the reader sends nothing within 2 s
    return 0 if swipe("Click OK, swipe Discover w/ abnormal method", "data check", 2000) else 1


def good_swipe():
    # The transaction data must contain every item
    clear_replies()
    message("Click OK, swipe Discover successfully")
    ok = wait(CARD_DATA[0], 10000)
    for name in CARD_DATA[1:]:
        if not wait(name, 2000):
            ok = 0
    return ok


def fallback(command, silent_swipes, last_try):
    # Start 60-10, a card that can not be powered on, then swipes that can not be read:
    # the 1st gives TRY MSR AGAIN, the next ones no message, the last but one LAST MSR TRY (if last_try)
    ok = step(command, "60-xx 63 status")
    if ok:
        ok = swipe("Click OK, insert Discover (can not be powered on ICC)", "USE MAGSTRIPE", 10000)
    if ok:
        ok = swipe("Remove card, click OK, swipe Discover w/ abnormal method", "TRY MSR AGAIN", 5000)
    for i in range(silent_swipes):
        if ok:
            ok = silent_swipe()
    if ok and last_try:
        ok = swipe("Click OK, swipe Discover w/ abnormal method", "LAST MSR TRY", 5000)
    if ok:
        ok = good_swipe()
    if not ok:
        send("05-01 Cancel transaction")
        pause(2000)
    return ok


def contact_transaction():
    # Complete contact transaction: 60-10, 60-11, 60-12. The final reply comes after the status 60 63
    ok = step("60-10 fallback w/o dfef52 (default = 5)", "60-xx 63 status")
    if ok:
        message("Click OK, insert card (EMV Test Card, T=0)")
        ok = wait("60-10 00 10", 20000)
        pause(2000)
    for name, expected in (("60-11", "60-11 00 04"), ("60-12", "60-12 00 02")):
        if ok:
            ok = step(name, "60-xx 63 status")
            if ok:
                ok = wait(expected, 20000)
                pause(2000)
    if not ok:
        send("05-01 Cancel transaction")
        pause(2000)
    message("Remove card, click OK")
    return ok


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: TTK006-AES")
result = load_key()
if result:
    result = step("Data Encryption Enable (C7-36)", "enc on")
if result:
    result = step("04-09", "04 00")

# ---------------- Round 1 ----------------
if result:
    result = fallback("60-10 fallback w/o dfef52 (default = 5)", 3, True)
if result:
    pause(3000)
    result = contact_transaction()

# ---------------- Round 2 ----------------
if result:
    pause(1000)
    result = load_key()
if result:
    pause(2000)
    result = fallback("60-10 fallback w/o dfef52 (default = 5)", 1, False)
if result:
    pause(3000)
    result = contact_transaction()

# ---------------- TTK functions ----------------
if result:
    pause(2000)
    result = step("c7-3a", "c7-3a resp")
if result:
    result = step("c7-3b", "c7-3b resp")
pause(1000)

# ---------------- RESULT ----------------
if not result:
    fail("Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
