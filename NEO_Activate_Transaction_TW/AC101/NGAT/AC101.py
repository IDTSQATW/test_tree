# NEO3-18804: no "limit exceeded" message for Interac test case Mess008 / CTRM01 (VP3350: fixed with NEO3-21036, build 073)
#
# Reader without LCD: the reader sends its display messages to the host (61-01), this script reads them.
# Reader with LCD: the operator watches the LCD after the tap and confirms the messages.
#
# The card asks for another interface in its CTI (tag 9F63, GPO response). The reader checks:
#   CTI byte 2 bit 4 = 1   other interface required   -> INSERT CARD (ID 0D)
#   CTI byte 2 bit 1 = 1   contactless limit exceeded -> also AMOUNT EXCEED TRANSIT LIMIT (ID 89), added by the fix
#   TTI (9F59, group C0) byte 1 bit 7 = 1: the terminal has an Interac contact application, needed for both
# Message IDs: 80000431-001 EMV Display Message ID Assignment
#
#   Item | Contactless card              | CTI byte 2 | ID 0D | ID 89
#    1   | Card A, limit exceeded        | 09         | yes   | yes (without the fix: no)
#    2   | Card B, only other interface  | 08         | yes   | no
#    3   | Card 27# Interac Comp001      | 00         | -     | no
#
# Card A and B: write a blank Java test card with the card scripts in this folder. Item 2 and 3 can be skipped.
# The script sets Poll on Demand. 9F59 of group C0 is changed only if bit 7 is not set, and restored at the end.

import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

HEADER = "56 69 56 4F 74 65 63 68 32 00 "
INSERT = "0D"
LIMIT = "89"
NAMES = {INSERT: "INSERT CARD", LIMIT: "AMOUNT EXCEED TRANSIT LIMIT", "57": "INSERT/PRESENT/SWIPE CARD",
         "1A": "PROCESSING", "17": "TERMINATED", "23": "WELCOME", "03": "APPROVED", "07": "DECLINED", "01": "AMOUNT"}

# LCD: text of the message IDs
LCD_TEXT = {INSERT: "INSERT CARD  (French: INSERER CARTE)",
            LIMIT: "AMOUNT EXCEED(ED) TRANSIT LIMIT  (French: LIMITE DEPASSEE)"}

TTI_CONTACT = "DC 87 00"        # 9F59, default of the IDG, byte 1 bit 7 = 1
RESULT_LIMIT_MS = 35000         # longest wait for the 02-40 result, the reader waits 30 s for the card
AFTER_RESULT_MS = 4000          # messages can also come after the result

# Purchase 1.00, all interfaces (DFEF37 = 07), same command as in CS-6982
START = "02 40 1E 5F 36 01 02 9C 01 00 9F 02 06 00 00 00 00 01 00 DF EF 37 01 07 DF EF 3C 03 01 00 60"

# Terminal values for the PDOL of the card, only used to read the CTI
PDOL_VALUES = {"9F 59": TTI_CONTACT, "9F 02": "00 00 00 00 01 00", "9F 1A": "01 24", "5F 2A": "01 24",
               "9F 37": "11 22 33 44", "9F 58": "03"}

lcd = False          # True = reader with LCD, selected by the operator at the start
received = ""        # everything received since the last clear(), hex without spaces
pieces = []          # the same data, one entry for each time NGAT returned data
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


def message(text):
    # True = OK, False = Cancel
    return DL.ShowMessageBox("NEO3-18804", text, 0) == 1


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


def add(item, status, detail):
    results.append((item, status, detail))
    log("[%s] %s   %s" % (status, item, detail), {"PASS": "Green", "FAIL": "Red"}.get(status, "Orange"))


# ---------------- Group C0 (Interac) ----------------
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


def read_tti():
    # Value of 9F59 in group C0, "" = the group does not have the tag. None = no complete reply
    for i in range(3):
        log("--- Read group C0 (03-06)")
        clear()
        send("03 06 DF EE 2D 01 C0", 3000)
        start = now_ms()
        while now_ms() - start < 1500:
            first = [n for n in range(len(pieces)) if pieces[n].startswith((HEADER + "03 00").replace(" ", ""))]
            frame = join("", pieces[first[0]:]) if first else ""
            if frame:
                m = re.search("9F 59 03 (.. .. ..)", frame)
                return m.group(1) if m else ""
            poll(100)
        log("Reply not complete", "Orange")
    return None


def set_tti(value):
    # The other tags of group C0 are kept by the reader
    return command("Set 9F59 of group C0 to " + value, "04 03 DF EE 2D 01 C0 9F 59 03 " + value, "04 00") != ""


# ---------------- Card ----------------
def apdu(name, data):
    # Response of the card, "" = no response or not 90 00
    reply = command(name, "2C 03 " + data, "2C 00")[42:]
    if not reply.endswith("90 00"):
        log("[%s] card response: %s" % (name, reply or "nothing"), "Orange")
        return ""
    return reply


def read_cti():
    # CTI (9F63) in the GPO response of the card on the reader, "" = no Interac card read
    cti = ""
    try:
        # The PPSE is selected first: the test cards only know this name, their Interac application answers after it
        if (command("Start Pass-Through (2C-01)", "2C 01 01", "2C 00")
                and command("Poll for Token (2C-02)", "2C 02 05 00", "2C 00", 7000)
                and apdu("Select PPSE", "00 A4 04 00 0E 32 50 41 59 2E 53 59 53 2E 44 44 46 30 31 00")):
            fci = apdu("Select Interac", "00 A4 04 00 07 A0 00 00 02 77 10 10 00")
            m = re.search("9F 38 (..) (.*)", fci)
            pdol = m.group(2).split()[:int(m.group(1), 16)] if m else []
            values = []
            while pdol:
                size = 2 if int(pdol[0], 16) & 0x1F == 0x1F else 1
                count = int(pdol[size], 16)
                values += (PDOL_VALUES.get(" ".join(pdol[:size]), "").split() + ["00"] * count)[:count]
                pdol = pdol[size + 1:]
            if fci:
                gpo = apdu("Get Processing Options", "80 A8 00 00 %02X 83 %02X %s 00"
                           % (len(values) + 2, len(values), " ".join(values)))
                m = re.search("9F 63 04 (.. .. .. ..)", gpo)
                cti = m.group(1) if m else ""
    finally:
        command("Stop Pass-Through (2C-01)", "2C 01 00", "2C 00")
    log("CTI (9F63) of the card: " + (cti or "not found"), "Blue")
    return cti


def present_card(card, want, optional):
    # Ask for the card until CTI byte 2 = <want>. "" = right card, else the reason
    text = "Put this contactless card on the reader and LEAVE it there:\r\n" + card + "\r\n\r\nOK = card is on the reader"
    text += ", Cancel = skip this item" if optional else ", Cancel = stop"
    for i in range(3):
        if not message(text):
            return "skipped by the operator"
        cti = read_cti()
        if cti[3:5] == want:
            return ""
        text = ("WRONG CARD: CTI = %s, byte 2 must be %s.\r\nRemove it and put this card on the reader:\r\n%s"
                "\r\n\r\nOK = card is on the reader, Cancel = skip" % (cti or "not found", want, card))
    return "right card not found, last CTI = %s, byte 2 must be %s" % (cti or "not found", want)


# ---------------- 61-01 display messages ----------------
def display_messages():
    # Message IDs of all received 61-01 frames, in the order of arrival. A text instead of an ID is not returned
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
        for part in " ".join(fields[2]).split("1C"):        # <line> <ID or text> <1C>
            part = part.split()
            if len(part) == 2 and int(part[0], 16) & 0x80:
                out.append(part[1])
    return out


def result_frame():
    # Result of 02-40, "" = not received yet (63 = first response, the transaction goes on)
    for frame in frames():
        if frame[30:32] == "02" and frame[33:35] != "63":
            return frame
    return ""


def transaction():
    # Start 02-40, wait for the tap. Returns (message IDs, result frame)
    log("--- Activate Transaction (02-40), 1.00, DFEF37 = 07: TAP THE CARD NOW", "Blue")
    clear()
    begin = now_ms()
    send(START, 1000)
    while not result_frame() and now_ms() - begin < RESULT_LIMIT_MS:
        poll(100)
    end = now_ms()
    while result_frame() and now_ms() - end < AFTER_RESULT_MS:
        poll(100)
    for frame in frames():
        log("RX: " + frame)
    ids, result = display_messages(), result_frame()
    log("Display messages: " + (", ".join([(x + " " + NAMES.get(x, "")).strip() for x in ids]) or "none"), "Blue")
    if not result:
        command("Cancel Transaction (05-01)", "05 01", "05 0")
    return ids, result


# ---------------- Checks ----------------
def check(item, card, cti, insert, limit, optional):
    # insert, limit: True = the message must come, False = must not come, None = not checked
    problem = present_card(card, cti, optional)
    if problem:
        add(item, "NOT RUN" if optional else "FAIL", problem)
        return
    watch_lcd = ""
    if lcd:
        watch_lcd = ("\r\n\r\nWATCH THE LCD after the tap. Does it show these messages?\r\n  %s\r\n  %s"
                     % (LCD_TEXT[LIMIT], LCD_TEXT[INSERT]))
    seen = True
    for i in range(3 if lcd else 2):
        message("Right card. REMOVE it from the reader now.\r\n\r\nClick OK, then TAP the same card within 30 seconds.\r\n"
                "Do not insert or swipe a card." + watch_lcd)
        ids, result = transaction()
        if result and result[33:35] != "08":                # 08 = timeout, no card
            seen = not lcd or message("Did you watch the LCD the whole time after the tap?\r\n\r\n"
                                      "OK = Yes, also if a message was missing\r\n"
                                      "Cancel = No, tap the card again")
            if seen:
                break
        else:
            log("No card was read", "Orange")

    errors = []
    if not result:
        errors.append("no 02-40 result within %d s" % (RESULT_LIMIT_MS / 1000))
    elif result[33:35] == "08":
        errors.append("no card was read (status 08)")
    elif not seen:
        errors.append("the operator did not watch the LCD, nothing was checked")
    elif not lcd and not ids:
        errors.append("no 61-01 display message at all (reader with LCD: run again and choose LCD)")
    else:
        for want, message_id in [(limit, LIMIT), (insert, INSERT)]:
            if lcd:
                if want is not None and not message(
                        "This message %s on the LCD after the tap:\r\n%s\r\n\r\nOK = correct, it was %s\r\nCancel = wrong, it was %s"
                        % (("MUST BE", LCD_TEXT[message_id], "shown", "not shown") if want
                           else ("must NOT be", LCD_TEXT[message_id], "not shown", "shown"))):
                    errors.append("operator: %s %s on the LCD" % (NAMES[message_id], "not shown" if want else "shown"))
                continue
            if want and message_id not in ids:
                errors.append("%s (ID %s) not displayed" % (NAMES[message_id], message_id))
            if want is False and message_id in ids:
                errors.append("%s (ID %s) displayed" % (NAMES[message_id], message_id))
        if insert:
            # The contactless transaction must end: 02 0A, error code 02 (go to contact) or 04 (go to other interface)
            m = re.search("DF EE 02 04 (..)", result)
            code = m.group(1) if m else "none"
            if result[33:35] != "0A" or code not in ("02", "04"):
                errors.append("result status %s, error code %s, expected 0A and 02 or 04" % (result[33:35], code))
    if lcd and not seen:
        return add(item, "FAIL", "; ".join(errors))
    shown = "LCD checked by the operator" if lcd else "messages: " + (" ".join(ids) or "none")
    add(item, "FAIL" if errors else "PASS", "; ".join(errors + [shown]))


def run_test():
    version = command("Get Firmware Version (29-00)", "29 00", "29 00")
    log("Firmware: " + "".join([chr(int(x, 16)) for x in version[42:].split() if 0x20 <= int(x, 16) < 0x7F]), "Blue")

    original = read_tti()
    if original is None:
        add("Read group C0", "FAIL", "no complete reply, test stopped, nothing was changed")
        return
    log("Original 9F59 of group C0: " + (original or "not set"), "Blue")
    if not command("Poll on Demand (01-01)", "01 01 01", "01 00"):
        add("Poll on Demand", "FAIL", "wrong or no reply, test stopped")
        return

    change = not original or not int(original[:2], 16) & 0x40
    try:
        if change and not set_tti(TTI_CONTACT):
            add("Set 9F59", "FAIL", "04-03 failed, test stopped")
            return
        check("1. Limit exceeded: message + INSERT CARD", "Card A (Interac, CTI = 00 09 00 00)", "09", True, True, False)
        check("2. Only other interface: INSERT CARD", "Card B (Interac, CTI = 00 08 00 00)", "08", True, False, True)
        check("3. Normal card: no limit message", "Card 27# Interac Comp001 (CTI = 00 00 00 00)", "00", None, False, True)
    finally:
        if change:
            want = original or TTI_CONTACT
            set_tti(want)
            now = read_tti()
            add("Restore 9F59 of group C0", "PASS" if now == want else "FAIL",
                ("" if original else "was not set, now the default ") + want if now == want
                else "NOT restored, set it by hand: " + want)


# ---------------- TEST BEGINS ----------------
log("TEST CASE: NEO3-18804", "Blue")
try:
    lcd = message("Does this reader have an LCD?\r\n\r\nOK = Yes, you check the LCD\r\n"
                  "Cancel = No, the script checks the messages of the reader (61-01)")
    log("Reader with LCD: the operator checks the LCD" if lcd else "Reader without LCD: the script checks 61-01", "Blue")
    run_test()
except Exception as e:
    add("Script", "FAIL", "script error: " + str(e))

# ---------------- RESULT ----------------
log("==================== SUMMARY: NEO3-18804 ====================", "Blue")
for item, status, detail in results:
    log("%-7s  %-42s %s" % (status, item, detail), {"PASS": "Green", "FAIL": "Red"}.get(status, "Orange"))

failed = [item for item, status, detail in results if status == "FAIL"]
skipped = [item for item, status, detail in results if status == "NOT RUN"]
Result = len(failed) == 0
DL.fails = DL.fails + len(failed)
note = "\r\n Not run:\r\n  " + "\r\n  ".join(skipped) if skipped else ""
if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
               + "\r\n Failed items:\r\n  " + "\r\n  ".join(failed) + note)
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" + note)
