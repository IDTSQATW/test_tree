# NEO3-16988: Interac with selectable kernel, 9F33 in GET PROCESSING OPTIONS must come from FFEF01
#
# Terminal data (4C, all cards):       9F33 = 60 08 C8
# Interac application data (FFEF01):   9F33 = 60 98 C8, or 60 18 C8 as in the Jira issue
# 60 18 C8 has plaintext PIN off, the certified value of 23C is 60 98 C8. The reader takes 60 18 C8 only
# with DFEC4B = 80 00 in the terminal data (TS-45734, TS-46105). Without it the terminal data is used.
# Bug: the reader took FFEF01 only after the card authentication, so the card received 60 08 C8.
#
# Card: write it first with "Card for NEO3-16988 (PDOL 9F33).py" (blank Java test card).
#       It asks for 9F33 + 9F02 in the PDOL and stores what the reader sends in record 1 of SFI 1.
#       After each transaction this script reads that record. Other Interac cards do not work here.
#
# No LCD and no PIN needed: the transaction is cancelled after 60-10.
# The script changes the terminal data (4C, Canada) and removes all contact AIDs. They are not restored.

import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

HEADER = "56 69 56 4F 74 65 63 68 32 00 "
RESULT_LIMIT_MS = 40000         # longest wait for the 60-10 result

INTERAC_AID = "A0 00 00 02 77 10 10"
VISA_AID = "A0 00 00 00 03 10 10"
PDOL = "9F 38 06 9F 33 03 9F 02 06"
TERMINAL_9F33 = "60 08 C8"

# Interac application data without the selectable kernel (from NEO3-18168)
INTERAC_DATA = [
    "5F 2A 02 01 24",
    "5F 36 01 02",
    "5F 57 01 00",
    "9F 01 06 57 50 43 41 00 00",
    "9F 09 02 00 01",
    "9F 1B 04 00 00 00 00",
    "DF 13 05 DC 00 00 20 00",
    "DF 14 05 00 10 00 00 00",
    "DF 15 05 FC E0 9C F8 00",
    "DF 17 04 00 00 00 00",
    "DF 18 01 00",
    "DF 19 01 00",
    "DF 25 03 9F 37 04",
    "DF EE 15 01 01",
]

SET_VISA = ("60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 01 24 "
            "9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 "
            "DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 "
            "DF 17 04 00 00 27 10 DF 19 01 00")

# name, command, start of the expected reply
SETUP = [
    ("Poll on Demand (01-01)", "01 01 01", "01 00"),
    ("First response 0x63 = enable (04-00)", "04 00 DF ED 59 01 00", "04 00"),
    ("Set ICS 4C (60-16)", "60 16 04", "60 00"),
    ("Set Terminal Data 4C (60-06)",
     "60 06 19 00 DF EC 4B 02 80 00 5F 36 01 02 9F 1A 02 01 24 9F 35 01 25 9F 33 03 " + TERMINAL_9F33 + " 9F 40 05 60 00 F0 50 01 "
     "9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 "
     "9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 "
     "72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 04 65 6E 66 72 DF 11 01 01 DF 27 01 00 "
     "DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 16 00 "
     "DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C",
     "60 00"),
    # The test card has Interac and Visa: only one AID may be in the reader at a time
    ("Remove all AIDs (60-02)", "60 02", "60"),
]

received = ""        # everything received since the last clear(), hex without spaces
results = []         # (item, "PASS" / "FAIL" / "NOT RUN", detail)
watch = Stopwatch.StartNew()


# ---------------- NGAT ----------------
def log(text, color="Black"):
    DL.SetWindowText(color, text)


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def spaced(text):
    # "5669..." => "56 69 ..."
    return " ".join(re.findall("..", "".join(str(text or "").upper().split())))


def poll(ms):
    # Read data that arrives without a new command
    global received
    try:
        data = spaced(DL.GetResponse(ms))
    except Exception:
        data = ""
    if data:
        log("RX (no command sent): " + data)
        received += data.replace(" ", "")
    else:
        time.sleep(0.01)
    return data != ""


def clear():
    # Data that arrived before this moment does not count any more
    global received
    for i in range(20):
        if not poll(50):
            break
    received = ""


def send(command, timeout_ms):
    global received
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    # No reply: NGAT still holds the previous replies, do not read them
    if now_ms() - start < timeout_ms:
        for i in range(10):
            try:
                data = spaced(DL.Get_RXResponse(i))
            except Exception:
                break
            if not data:
                break
            received += data.replace(" ", "")


def frames():
    # All complete frames in the received data, "56 69 56 ..." without the CRC
    head = HEADER.replace(" ", "")
    out = []
    pos = received.find(head)
    while pos >= 0 and len(received) >= pos + 28:
        end = pos + 28 + 2 * int(received[pos + 24:pos + 28], 16)
        if len(received) < end:
            break
        out.append(spaced(received[pos:end]))
        pos = received.find(head, end)
    return out


def command(name, body, expect, timeout_ms=5000):
    # Send a command. Returns the reply that starts with <expect> (command + status), "" = not received
    log("--- " + name)
    clear()
    send(body, timeout_ms)
    # A 61-01 display message can arrive before the reply: wait up to 1 s more for the reply
    start = now_ms()
    while True:
        for frame in frames():
            if frame.startswith(HEADER + expect):
                return frame
        if not received or now_ms() - start > 1000:
            break
        poll(100)
    log("[" + name + "] expected " + expect + ", received: " + (" / ".join(frames()) or "nothing"), "Orange")
    return ""


def data_of(frame):
    # Data field of a frame, behind header, command, status and length
    return frame[42:]


# ---------------- Card ----------------
def apdu(name, body):
    # Send an APDU to the contact card. Returns the reply with SW, for example "70 35 ... 90 00"
    reply = data_of(command(name, "2C 13 20 " + body, "2C 00"))
    if reply[-5:-3] == "6C":            # wrong length: repeat with the length given by the card
        reply = data_of(command(name + ", correct length", "2C 13 20 " + body[:-2] + reply[-2:], "2C 00"))
    if reply[-5:-3] == "61":            # more data available
        reply = data_of(command("GET RESPONSE", "2C 13 20 00 C0 00 00 " + reply[-2:], "2C 00"))
    return reply


def read_card(aid):
    # Returns (SELECT reply, record 1), "" = no reply
    select = record = ""
    if command("Start Pass-Through (2C-01)", "2C 01 01", "2C 00"):
        if command("Card power on (2C-12)", "2C 12 20", "2C 00"):
            select = apdu("Card: SELECT", "00 A4 04 00 07 " + aid + " 00")
            if select.endswith("90 00"):
                record = apdu("Card: READ RECORD 1", "00 B2 01 0C 00")
            command("Card power off (2C-18)", "2C 18 20", "2C 00")
        command("Stop Pass-Through (2C-01)", "2C 01 00", "2C 00")
    return select, record


# ---------------- Reader settings ----------------
def set_interac(value, limit="00 00 00 00 00 00"):
    # value: 9F33 in FFEF01, "" = without selectable kernel. limit: DFED53, 0 = no limit
    # Remove the AID first, so that no old tag can stay in the reader
    remove(INTERAC_AID)
    tlvs = list(INTERAC_DATA)
    if value:
        tlvs += ["DF ED 53 06 " + limit, "DF ED 54 01 17",
                 "FF EF 01 2A 9F 33 03 " + value + " 9F 35 01 25 9F 40 05 60 00 F0 50 01 DF 11 01 01 DF 26 01 01 "
                 "DF 27 01 00 DF EE 1E 08 F0 DC 24 F0 C2 0E 17 00"]
    body = "60 03 07 00 %s %02X 00 %s" % (INTERAC_AID, len(tlvs), " ".join(tlvs))
    return command("Set Interac AID (60-03), FFEF01 9F33 = " + (value or "not set"), body, "60 00") != ""


def remove(aid):
    # The AID may be missing, so the status does not matter
    command("Remove AID (60-02)", "60 02 " + aid, "60")


# ---------------- Checks ----------------
def add(item, ok, detail=""):
    results.append((item, "PASS" if ok else "FAIL", detail))
    log("[%s] %s   %s" % ("PASS" if ok else "FAIL", item, detail), "Green" if ok else "Red")
    return ok


def not_run(item, reason):
    results.append((item, "NOT RUN", reason))
    log("[NOT RUN] %s   %s" % (item, reason), "Orange")


def transaction(amount):
    # Run 60-10 and cancel. Returns DFEE25, or the status of 60-10 when there is no DFEE25
    clear()
    log("--- Start Transaction (60-10), 9F02 = " + amount)
    send("60 10 01 00 1C 00 0A 9F 02 06 " + amount + " DF EE 1A 04 5F 57 84 4F", 10000)
    seen = []
    started = False
    result = ""
    begin = now_ms()
    while not result and now_ms() - begin < RESULT_LIMIT_MS:
        new = [f for f in frames() if f not in seen]
        if not new:
            poll(100)
            continue
        frame = new[0]
        seen.append(frame)
        kind = frame[30:35]             # command + status
        mode = data_of(frame)[:2]
        if kind == "60 63":
            started = True
        elif kind[:2] == "60" and (started or kind != "60 00"):
            result = frame
        elif kind == "61 01" and mode in ("01", "08"):      # menu: select the first item
            send("61 01 " + mode + " 01 00 01", 5000)
    m = re.search("DF EE 25 02 (.. ..)", result)
    command("Cancel Transaction (05-01)", "05 01", "05 0")
    if m:
        return "DFEE25 = " + m.group(1)
    return "60-10 status " + result[33:35] if result else "no 60-10 result"


def check_9f33(item, aid, amount, expected):
    # The card must have received the expected 9F33 in GET PROCESSING OPTIONS of this transaction
    status = transaction(amount)
    record = read_card(aid)[1]
    m = re.match("70 35 83 09 (.. .. ..) (.. .. .. .. .. ..)", record)
    if not record:
        return add(item, False, "record 1 of the card not read (%s)" % status)
    # The amount is different in each transaction: another amount = old data of the card
    if not m or m.group(2) != amount:
        return add(item, False, "the card received no GPO data in this transaction (%s)" % status)
    got = m.group(1)
    note = ""
    if got != expected:
        note = ", expected " + expected
        if got == TERMINAL_9F33:
            note += " (the reader sent the terminal data)"
    return add(item, got == expected, "9F33 in GPO = " + got + note)


def run_test():
    version = command("Get Firmware Version (29-00)", "29 00", "29 00")
    log("Firmware: " + "".join([chr(int(x, 16)) for x in data_of(version).split() if 0x20 <= int(x, 16) < 0x7F]), "Blue")

    DL.ShowMessageBox("NEO3-16988", "Insert the test card for NEO3-16988 (written with \"Card for NEO3-16988 (PDOL 9F33).py\")"
                      "\r\nand leave it in the reader --> Click OK", 0)
    select = read_card(INTERAC_AID)[0]
    if not add("1. Test card asks for 9F33 (PDOL)", PDOL in select,
               "PDOL found" if PDOL in select else "wrong card, test stopped. SELECT reply: " + (select or "none")):
        return

    for name, body, expect in SETUP:
        if not command(name, body, expect):
            add("Setup: " + name, False, "wrong or no reply, test stopped")
            return

    # item, 9F33 in FFEF01, limit DFED53, amount, expected 9F33
    no_limit = "00 00 00 00 00 00"
    for item, value, limit, amount, expected in [
            ("2. Interac without FFEF01: terminal data", "", no_limit, "00 00 00 00 11 00", TERMINAL_9F33),
            ("3. Interac, FFEF01 = 60 98 C8", "60 98 C8", no_limit, "00 00 00 00 12 00", "60 98 C8"),
            ("4. Interac, FFEF01 = 60 18 C8 (Jira)", "60 18 C8", no_limit, "00 00 00 00 13 00", "60 18 C8"),
            ("5. Limit 50.00, amount 14.00: FFEF01", "60 98 C8", "00 00 00 00 50 00", "00 00 00 00 14 00", "60 98 C8"),
            ("6. Limit 50.00, amount 60.00: terminal data", "60 98 C8", "00 00 00 00 50 00", "00 00 00 00 60 00", TERMINAL_9F33),
            ("7. Interac, FFEF01 = 60 98 C8 again", "60 98 C8", no_limit, "00 00 00 00 15 00", "60 98 C8")]:
        if set_interac(value, limit):
            check_9f33(item, INTERAC_AID, amount, expected)
        elif value == "60 18 C8":
            not_run(item, "the reader does not accept this value (60-03)")
        else:
            add(item, False, "60-03 failed")

    # Directly after Interac: another AID must use the terminal data again
    remove(INTERAC_AID)
    item = "8. Visa after Interac: terminal data"
    if command("Set Visa AID (60-03)", SET_VISA, "60 00"):
        check_9f33(item, VISA_AID, "00 00 00 00 16 00", TERMINAL_9F33)
    else:
        add(item, False, "60-03 failed")

    m = re.search("9F 33 03 (.. .. ..)", data_of(command("Read Terminal Data (60-04)", "60 04", "60 00")))
    add("9. Terminal data not changed", m is not None and m.group(1) == TERMINAL_9F33,
        "9F33 = " + (m.group(1) if m else "not read"))


# ---------------- TEST BEGINS ----------------
log("TEST CASE: NEO3-16988", "Blue")
try:
    run_test()
except Exception as e:
    add("Script", False, "script error: " + str(e))

# ---------------- RESULT ----------------
log("==================== SUMMARY: NEO3-16988 ====================", "Blue")
for item, status, detail in results:
    log("%-7s  %-45s %s" % (status, item, detail), {"PASS": "Green", "FAIL": "Red"}.get(status, "Orange"))

failed = [item for item, status, detail in results if status == "FAIL"]
skipped = [item for item, status, detail in results if status == "NOT RUN"]
Result = len(failed) == 0
DL.fails = DL.fails + len(failed)
note = "\r\n Not run: " + ", ".join(skipped) if skipped else ""
if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
               + "\r\n Failed items:\r\n  " + "\r\n  ".join(failed) + note)
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" + note)
