# NEO3-17117: "Purchase" is not displayed when DFED5A byte 4 bit 3 = 1 (VP3350: fixed with NEO3-21036, build 073)
#
# Reader without LCD: the reader sends its display messages to the host (61-01), this script reads them.
# Reader with LCD: the operator compares the LCD with the text in the message box.
# No card is needed: the message must come before a card is presented.
#
# Message ID 8E = PURCHASE, 52 = REFUND (80000431-001 EMV Display Message ID Assignment)
#
#   DFED5A byte 4 bit 3 | 9C = 00 (purchase) | 9C = 20 (refund)
#            1          | 8E                 | 52
#            0          | no 8E              | 52
#
# The card prompt (insert / present / swipe) must also be displayed, in a line below PURCHASE or REFUND (NEOII-3144).
#
# DFEE38 = language (the Jira issue calls it DFEF38): 00 = English, 03 = French, 05 = English & French
# The script sets Poll on Demand, and changes DFED5A, DFEE37 and DFEE38 of group 0. The 3 tags are restored at the end.

import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

HEADER = "56 69 56 4F 74 65 63 68 32 00 "
PURCHASE = "8E"
REFUND = "52"
NAMES = {PURCHASE: "PURCHASE", REFUND: "REFUND"}
# Card prompt for each DFEF37 (bit 0 = MSR, bit 1 = contactless, bit 2 = contact)
PROMPTS = {
    1: ("53", "SWIPE CARD"),
    2: ("54", "PRESENT CARD"),
    3: ("55", "TAP OR SWIPE CARD"),
    4: ("0D", "INSERT CARD"),
    5: ("0B", "INSERT/SWIPE CARD"),
    6: ("56", "INSERT/PRESENT CARD"),
    7: ("57", "INSERT/PRESENT/SWIPE CARD"),
}
for prompt_id, prompt_text in PROMPTS.values():
    NAMES[prompt_id] = prompt_text
LISTEN_MS = 5000                # time to wait for the message after 02-40

# LCD: English and French text of the message IDs, and the texts for each DFEE38
LCD_TEXT = {
    PURCHASE: ("PURCHASE", "ACHAT"),
    REFUND: ("REFUND", "REMBOURSEMENT"),
    "53": ("SWIPE CARD", "PASSEZ (VOTRE) CARTE"),
    "54": ("PRESENT CARD", "PRESENTEZ (VOTRE) CARTE"),
    "55": ("TAP or PRESENT / SWIPE CARD", "PRESENTEZ/PASSEZ (VOTRE CARTE)"),
    "0D": ("INSERT CARD", "INSERER CARTE"),
    "0B": ("INSERT/SWIPE CARD", "INSEREZ/PASSEZ (VOTRE CARTE)"),
    "56": ("INSERT/PRESENT CARD", "INSEREZ OU PRES. (VOTRE CARTE)"),
    "57": ("INSERT / PRESENT or TAP / SWIPE CARD", "INSEREZ / PRES. or TAP / PASSEZ (CARTE)"),
}
LCD_ANSWER_MS = 25000           # 02-40 ends after 29 s: the LCD can be empty after that

BIT3_ON = "00 00 00 08 00 00 00 00"
BIT3_OFF = "00 00 00 00 00 00 00 00"

# Changed tags of group 0: (tag, length, value to restore if the reader did not have the tag)
TAGS = [
    ("DF ED 5A", 8, BIT3_OFF),
    ("DF EE 37", 1, "03"),
    ("DF EE 38", 1, "00"),
]

lcd = False          # True = reader with LCD, selected by the operator at the start
received = ""        # everything received since the last clear(), hex without spaces
pieces = []          # the same data, one entry for each time NGAT returned data
results = []         # (item, "PASS" / "FAIL", detail)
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
        received += data.replace(" ", "")
        pieces.append(data.replace(" ", ""))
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
    del pieces[:]


def send(command, timeout_ms):
    global received
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    if now_ms() - start < timeout_ms:       # else: no reply, NGAT still holds the previous replies
        for i in range(10):
            try:
                data = spaced(DL.Get_RXResponse(i))
            except Exception:
                break
            if not data:
                break
            received += data.replace(" ", "")
            pieces.append(data.replace(" ", ""))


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


def command(name, body, expect, timeout_ms=3000):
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


def add(item, ok, detail):
    results.append((item, "PASS" if ok else "FAIL", detail))
    log("[%s] %s   %s" % ("PASS" if ok else "FAIL", item, detail), "Green" if ok else "Red")


# ---------------- Group 0 ----------------
def set_group0(tlvs):
    # The other tags of group 0 are kept by the reader
    return command("Set group 0: " + tlvs, "04 03 DF EE 2D 01 00 " + tlvs, "04 00") != ""


def crc_ok(frame):
    # frame: hex without spaces, with the CRC (CCITT, start value FFFF, high byte first)
    crc = 0xFFFF
    for x in re.findall("..", frame[:-4]):
        crc ^= int(x, 16) << 8
        for i in range(8):
            crc = ((crc << 1) ^ 0x1021 if crc & 0x8000 else crc << 1) & 0xFFFF
    return "%04X" % crc == frame[-4:]


def join(data, rest):
    # A long reply can arrive in several pieces, and NGAT can add 00 bytes behind a piece.
    # Returns the frame with the correct CRC (with spaces), "" = not complete
    if len(data) >= 28:
        end = 28 + 2 * int(data[24:28], 16) + 4
        if len(data) >= end:
            return spaced(data[:end]) if crc_ok(data[:end]) else ""
    if not rest:
        return ""
    piece = rest[0]
    while True:
        frame = join(data + piece, rest[1:])
        if frame or not piece.endswith("00"):
            return frame
        piece = piece[:-2]


def read_group0():
    # {tag: value} for TAGS, value "" = the reader does not have the tag. None = no complete reply
    frame = ""
    for i in range(3):
        log("--- Read group 0 (03-06)")
        clear()
        send("03 06 DF EE 2D 01 00", 3000)
        start = now_ms()
        while not frame and now_ms() - start < 1500:
            first = [n for n in range(len(pieces)) if pieces[n].startswith((HEADER + "03 00").replace(" ", ""))]
            frame = join("", pieces[first[0]:]) if first else ""
            if not frame:
                poll(100)
        if frame:
            break
        log("Reply not complete", "Orange")
    if not frame:
        return None
    values = {}
    for tag, size, default in TAGS:
        m = re.search("%s %02X((?: ..){%d})" % (tag, size, size), frame)
        values[tag] = m.group(1).strip() if m else ""
    return values


def restore(original):
    want = {}
    for tag, size, default in TAGS:
        want[tag] = original[tag] or default
        if not original[tag]:
            log("%s was not in group 0 before the test, it is set to %s" % (tag, default), "Orange")
    set_group0(" ".join(["%s %02X %s" % (tag, size, want[tag]) for tag, size, default in TAGS]))
    now = read_group0()
    text = ", ".join(["%s = %s" % (tag, want[tag]) for tag, size, default in TAGS])
    add("Restore group 0", now == want, text if now == want else "NOT restored, set it by hand: " + text)


# ---------------- 61-01 display messages ----------------
def display_messages():
    # [(message ID, line, language)] of all received 61-01 frames. A text instead of an ID is only logged
    out = []
    for frame in frames():
        if frame[30:35] != "61 01":
            continue
        b = frame[42:].split()
        try:
            pos = 1                                         # behind the display mode
            fields = []
            for i in range(3):                              # timeout, language, message
                size = int(b[pos], 16) + 256 * int(b[pos + 1], 16)
                fields.append(b[pos + 2:pos + 2 + size])
                pos += 2 + size
        except (IndexError, ValueError):
            continue                                        # for example only one data byte: no message
        language = "".join([chr(int(x, 16)) for x in fields[1]])
        for part in " ".join(fields[2]).split("1C"):        # <line> <ID or text> <1C>
            part = part.split()
            if len(part) == 2 and int(part[0], 16) & 0x80:
                out.append((part[1], int(part[0], 16) & 0x7F, language))
    return out


def start_command(type_9c, interface):
    return ("02 40 1D 5F 36 01 02 9C 01 %s 9F 02 06 00 00 00 00 01 00 DF EF 37 01 %02X DF EF 3C 03 01 00 60"
            % (type_9c, interface))


def activate(type_9c, interface, wanted):
    # Start 02-40 without a card and collect the display messages.
    # Stops early when <wanted> and the card prompt were received. Returns (messages, error text)
    body = start_command(type_9c, interface)
    log("--- Activate Transaction (02-40), 9C = %s, DFEF37 = %02X" % (type_9c, interface))
    clear()
    start = now_ms()
    send(body, 1000)
    while now_ms() - start < LISTEN_MS:
        ids = [m[0] for m in display_messages()]
        if wanted in ids and PROMPTS[interface][0] in ids:
            for i in range(5):                              # also log what follows directly
                poll(100)
            break
        poll(100)
    messages = display_messages()
    for frame in frames():
        log("RX: " + frame)
    error = ""
    for frame in frames():
        if frame[30:32] == "02" and frame[33:35] != "63":   # 63 = first response of the contact transaction
            error = "02-40 ended with status %s before the cancel" % frame[33:35]
    if not messages and not error:
        error = "no 61-01 display message at all (reader with LCD: run again and choose LCD)"
    log("Display messages: " + (", ".join(["%s%s (line %d, %s)" % (m[0], " " + NAMES[m[0]] if m[0] in NAMES else "", m[1], m[2])
                                           for m in messages]) or "none"), "Blue")
    if not command("Cancel Transaction (05-01)", "05 01", "05 0"):
        error = error or "no reply to 05-01"
    time.sleep(0.5)
    return messages, error


def lcd_error(type_9c, interface, expected, not_expected, language):
    # Reader with LCD: start 02-40 without a card and let the operator check the LCD. "" = correct
    # language: EN, FR or EF (English and French). expected "" = no title above the card prompt
    def text(message_id):
        english, french = LCD_TEXT[message_id]
        return {"EN": english, "FR": french}.get(language, english + "   and   " + french)

    question = "9C = %s, DFEF37 = %02X, language %s. LOOK AT THE LCD NOW:\r\n\r\n" % (type_9c, interface, language)
    if expected:
        question += "Must be shown:  %s\r\nand below it:  %s" % (text(expected), text(PROMPTS[interface][0]))
    else:
        question += "Must be shown:  " + text(PROMPTS[interface][0])
    if not_expected:
        question += "\r\nMust NOT be shown:  " + " or ".join(LCD_TEXT[not_expected])
    question += "\r\n\r\nOK = correct\r\nCancel = wrong, or the LCD is already empty"
    error = ""
    for i in range(3):
        log("--- Activate Transaction (02-40), 9C = %s, DFEF37 = %02X" % (type_9c, interface))
        clear()
        start = now_ms()
        send(start_command(type_9c, interface), 1000)
        ok = DL.ShowMessageBox("NEO3-17117", question, 0) == 1
        late = now_ms() - start > LCD_ANSWER_MS
        while poll(100):
            pass
        ended = [f[33:35] for f in frames() if f[30:32] == "02" and f[33:35] != "63"]
        if not command("Cancel Transaction (05-01)", "05 01", "05 0"):
            return "no reply to 05-01"
        time.sleep(0.5)
        if ended and not (late and ended[0] == "08"):       # 08 = timeout, no card
            return "02-40 ended with status %s before the cancel" % ended[0]
        if ok:
            return ""
        error = "operator: the LCD did not show %s" % (
            (text(expected) + " with " if expected else "only ") + text(PROMPTS[interface][0]))
        if not late:
            return error
        log("Answered after the end of 02-40, the same step is repeated", "Orange")
    return error


# ---------------- Checks ----------------
def prompt_error(messages, interface, title):
    # The card prompt must match DFEF37 and stand below <title> (PURCHASE / REFUND, "" = no title). "" = correct
    want, text = PROMPTS[interface]
    prompts = [m for m in messages if m[0] in [p[0] for p in PROMPTS.values()]]
    if want not in [m[0] for m in prompts]:
        return "card prompt %s (ID %s) not displayed, only: %s" % (text, want, " ".join([m[0] for m in messages]))
    wrong = [m[0] for m in prompts if m[0] != want]
    if wrong:
        return "wrong card prompt %s (ID %s) displayed" % (NAMES[wrong[0]], wrong[0])
    title_lines = [m[1] for m in messages if m[0] == title]
    if title_lines and min([m[1] for m in prompts]) <= max(title_lines):
        return "card prompt in line %d, not below %s in line %d" % (prompts[0][1], NAMES[title], max(title_lines))
    return ""


def check(item, type_9c, expected, not_expected):
    # All interfaces, DFEF37 = 01 ... 07 (bit 0 = MSR, bit 1 = contactless, bit 2 = contact)
    errors = []
    for interface in range(1, 8):
        if lcd:
            error = lcd_error(type_9c, interface, expected, not_expected, "EF")
        else:
            messages, error = activate(type_9c, interface, expected)
            ids = [m[0] for m in messages]
            if not error and expected and expected not in ids:
                error = "%s (ID %s) not displayed, only: %s" % (NAMES[expected], expected, " ".join(ids))
            if not error and not_expected in ids:
                error = "%s (ID %s) displayed" % (NAMES[not_expected], not_expected)
            error = error or prompt_error(messages, interface, expected)
        if error:
            errors.append("DFEF37 = %02X: %s" % (interface, error))
            log(errors[-1], "Red")
    if lcd:
        add(item, not errors, "; ".join(errors) or "LCD confirmed by the operator for DFEF37 = 01 ... 07")
        return
    good = "ID %s received" % expected if expected else "ID %s not received" % not_expected
    add(item, not errors, "; ".join(errors) or good + ", card prompt correct for DFEF37 = 01 ... 07")


def check_language(item, value, code):
    # The purchase message must be sent with the language of DFEE38
    if not set_group0("DF EE 38 01 " + value):
        add(item, False, "DFEE38 = %s not accepted" % value)
        return
    if lcd:
        error = lcd_error("00", 7, PURCHASE, "", code)
        add(item, not error, error or "LCD confirmed by the operator, language " + code)
        return
    messages, error = activate("00", 7, PURCHASE)
    languages = [m[2] for m in messages if m[0] == PURCHASE]
    if not error and not languages:
        error = "PURCHASE (ID 8E) not displayed"
    if not error and [x for x in languages if x != code]:
        error = "language %s, expected %s" % ("/".join(languages), code)
    error = error or prompt_error(messages, 7, PURCHASE)
    add(item, not error, error or "ID 8E with language %s, card prompt correct" % code)


def run_test():
    version = command("Get Firmware Version (29-00)", "29 00", "29 00")
    log("Firmware: " + "".join([chr(int(x, 16)) for x in version[42:].split() if 0x20 <= int(x, 16) < 0x7F]), "Blue")

    original = read_group0()
    if original is None:
        add("Read group 0", False, "no complete reply, test stopped, nothing was changed")
        return
    log("Original values: " + ", ".join(["%s = %s" % (t[0], original[t[0]] or "not set") for t in TAGS]), "Blue")
    if not command("Poll on Demand (01-01)", "01 01 01", "01 00"):
        add("Poll on Demand", False, "wrong or no reply, test stopped")
        return

    try:
        # DFEE37 = 03 and DFEE38 = 05: same user interface settings as in the customer configuration
        if set_group0("DF ED 5A 08 " + BIT3_ON + " DF EE 37 01 03 DF EE 38 01 05"):
            check("1. Bit 3 = 1, purchase: PURCHASE displayed", "00", PURCHASE, REFUND)
            check("2. Bit 3 = 1, refund: REFUND displayed", "20", REFUND, PURCHASE)
            check_language("3. Bit 3 = 1, PURCHASE in English & French", "05", "EF")
            check_language("4. Bit 3 = 1, PURCHASE in English", "00", "EN")
            check_language("5. Bit 3 = 1, PURCHASE in French", "03", "FR")
        else:
            add("1-5. Bit 3 = 1", False, "04-03 failed")
        if set_group0("DF ED 5A 08 " + BIT3_OFF + " DF EE 38 01 05"):
            check("6. Bit 3 = 0, purchase: PURCHASE not displayed", "00", "", PURCHASE)
            check("7. Bit 3 = 0, refund: REFUND displayed", "20", REFUND, PURCHASE)
        else:
            add("6-7. Bit 3 = 0", False, "04-03 failed")
    finally:
        restore(original)


# ---------------- TEST BEGINS ----------------
log("TEST CASE: NEO3-17117", "Blue")
try:
    if DL.ShowMessageBox("NEO3-17117", "Remove all cards from the reader, no card is needed.\r\nThe test runs 2 to 4 minutes --> Click OK", 0) == 1:
        lcd = DL.ShowMessageBox("NEO3-17117", "Does this reader have an LCD?\r\n\r\nOK = Yes, you check the LCD\r\n"
                                "Cancel = No, the script checks the messages of the reader (61-01)", 0) == 1
        log("Reader with LCD: the operator checks the LCD" if lcd else "Reader without LCD: the script checks 61-01", "Blue")
        run_test()
    else:
        add("Script", False, "cancelled by the operator")
except Exception as e:
    add("Script", False, "script error: " + str(e))

# ---------------- RESULT ----------------
log("==================== SUMMARY: NEO3-17117 ====================", "Blue")
for item, status, detail in results:
    log("%s  %-48s %s" % (status, item, detail), "Green" if status == "PASS" else "Red")

failed = [item for item, status, detail in results if status == "FAIL"]
Result = len(failed) == 0
DL.fails = DL.fails + len(failed)
if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
               + "\r\n Failed items:\r\n  " + "\r\n  ".join(failed))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
