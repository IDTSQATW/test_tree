# NEO3-18168: account type menu for the Interac AID only (tag DFEC4E), reader with or without LCD
#
# Without LCD the reader sends the menu to the host (61-01) and the host answers with the item.
# This script reads the menu and answers it, nobody has to press anything on the reader.
# With LCD the operator selects the item on the reader and confirms what the LCD showed.
# 5F57 and the transaction result are always checked by the script.
#
# DFEC4E (application data): bit0 = Default, bit1 = Savings, bit2 = Cheque, bit3 = Credit
# 5F57 (result):             00 = Default,   10 = Savings,   20 = Cheque,   30 = Credit
#
# Cards: 1) Interac contact card with DF62 byte 2 bit 8 = 1 (for example DF62 = 80 80) or without DF62.
#           NOT card 72# InteracSelect41: DF62 = 80 00, the reader must ignore its Interac application (DFEE25 = 50 05)
#        2) Visa or Mastercard contact card  3) French Interac card (optional)
# The script changes the terminal data (4C, Canada), removes all contact AIDs and sets Interac, Visa and Mastercard.

import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

HEADER = "56 69 56 4F 74 65 63 68 32 00 "
MENU_TIMEOUT = "0F"             # DFEE22 byte 1: the reader waits 15 s for the menu answer
RESULT_LIMIT_MS = 60000         # longest wait for the 60-10 result
LCD_TIMEOUT_EXTRA = 15          # LCD: time for the card and the messages, added to the menu timeout, in s
LCD_NAMES = {"EN": {"Default": "Default", "Savings": "Savings", "Cheque": "Cheque/Chequing", "Credit": "Credit"},
             "FR": {"Default": "Defaut", "Savings": "Epargne", "Cheque": "Cheque", "Credit": "Credit"}}

INTERAC_AID = "A0 00 00 02 77 10 10"

# Interac application data, from the comment of the developer in NEO3-18168 (DFEC4E is added by set_interac)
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
    "DF ED 53 06 00 00 00 00 00 00",
    "DF ED 54 01 17",
    "DF EE 15 01 01",
    # selectable kernel: DFEE1E byte 7 = 17
    "FF EF 01 2A 9F 33 03 60 98 C8 9F 35 01 25 9F 40 05 60 00 F0 50 01 DF 11 01 01 DF 26 01 01 "
    "DF 27 01 00 DF EE 1E 08 F0 DC 24 F0 C2 0E 17 00",
]

# name: (command, start of the expected reply)
SETUP = [
    ("Poll on Demand (01-01)", "01 01 01", "01 00"),
    ("First response 0x63 = enable (04-00)", "04 00 DF ED 59 01 00", "04 00"),
    ("Set ICS 4C (60-16)", "60 16 04", "60 00"),
    # 4C, country 0124, language enfr, DFEE1E byte 7 = 16 (no account type menu for all cards)
    ("Set Terminal Data 4C (60-06)",
     "60 06 18 00 5F 36 01 02 9F 1A 02 01 24 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 "
     "9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 "
     "9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 "
     "72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 04 65 6E 66 72 DF 11 01 01 DF 27 01 00 "
     "DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 16 00 "
     "DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A "
     "DF EE 22 03 " + MENU_TIMEOUT + " 3C 3C", "60 00"),
    # An Interac card can also have Visa Debit: only the Interac AID may be in the reader for it
    ("Remove all AIDs (60-02)", "60 02", "60"),
]

# Visa and Mastercard without DFEC4E, set before the Visa / Mastercard card is tested
OTHER_AIDS = [
    ("Set Visa AID (60-03)",
     "60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 01 24 "
     "9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 "
     "DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 "
     "DF 17 04 00 00 27 10 DF 19 01 00", "60 00"),
    ("Set Mastercard AID (60-03)",
     "60 03 07 00 A0 00 00 00 04 10 10 0E 00 5F 57 01 00 5F 2A 02 01 24 9F 09 02 00 02 5F 36 01 02 "
     "9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 "
     "DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", "60 00"),
]

# 28 s to insert the card, amount 15.00, output tags 5F57 + 84 + 4F
START = "60 10 01 00 1C 00 0A 9F 02 06 00 00 00 00 15 00 DF EE 1A 04 5F 57 84 4F"

ITEMS = ["Default", "Savings", "Cheque", "Credit"]      # bit0, bit1, bit2, bit3 of DFEC4E
VALUE_5F57 = {"Default": "00", "Savings": "10", "Cheque": "20", "Credit": "30"}

lcd = False          # True = reader with LCD, selected by the operator at the start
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


def message(text):
    # True = OK, False = Cancel
    return DL.ShowMessageBox("NEO3-18168", text, 0) == 1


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
    # SendIOCommand is used because SendCommand can fail after a reader reboot
    global received
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    # No reply: NGAT still holds the previous replies, do not read them (77 05: NGAT waits for the USB reconnect)
    if now_ms() - start < timeout_ms or command == "77 05":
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


# ---------------- Interac AID ----------------
def split_tlv(data):
    # "5F 2A 02 01 24 DF ..." => ["5F 2A 02 01 24", "DF ..."]
    b = data.split()
    out = []
    i = 0
    while i < len(b):
        start = i
        i += 1
        if int(b[start], 16) & 0x1F == 0x1F:
            while i < len(b) and int(b[i], 16) & 0x80:
                i += 1
            i += 1
        if i >= len(b):
            out.append(" ".join(b[start:]) + " (cut off)")
            break
        end = i + 1 + int(b[i], 16)
        out.append(" ".join(b[start:end]) + (" (cut off)" if end > len(b) else ""))
        i = end
    return out


def interac_data(dfec4e):
    # dfec4e: "07" ..., "" = without the tag. The tag stands before FFEF01, as in the Jira comment
    if dfec4e == "":
        return INTERAC_DATA
    return INTERAC_DATA[:-1] + ["DF EC 4E 01 " + dfec4e] + INTERAC_DATA[-1:]


def set_interac(dfec4e):
    # Remove the AID first, so that no old tag can stay in the reader
    log("--- Remove Interac AID (60-02)")
    clear()
    send("60 02 " + INTERAC_AID, 5000)
    tlvs = interac_data(dfec4e)
    body = "60 03 07 00 %s %02X 00 %s" % (INTERAC_AID, len(tlvs), " ".join(tlvs))
    return command("Set Interac AID, DFEC4E = " + (dfec4e or "not set"), body, "60 00") != ""


def read_back(item, dfec4e):
    # The application data must come back complete (the fix made the storage buffer larger)
    frame = command("Read Interac AID (60-01)", "60 01 " + INTERAC_AID, "60 00")
    if not frame:
        return add(item, False, "no 60 00 reply to 60-01")
    got = split_tlv(data_of(frame)[6:])         # behind the 2-byte tag counter
    want = interac_data(dfec4e)
    missing = [t for t in want if t not in got]
    extra = [t for t in got if t not in want]
    detail = "%d tags" % len(got)
    if missing:
        detail += ", missing or changed: " + " | ".join(missing)
    if extra:
        detail += ", not expected: " + " | ".join(extra)
    return add(item, not missing and not extra, detail)


# ---------------- 61-01 menu ----------------
def account_item(label):
    # Name of the account type for a menu text (English or French), "" = other text
    text = re.sub("[^A-Z]", "", label.upper())      # accents are dropped: "Epargne" => "PARGNE"
    if "DEFAULT" in text or "DEFAUT" in text or "DFAUT" in text:
        return "Default"
    if "SAVING" in text or "PARGNE" in text:
        return "Savings"
    if text.startswith("CHEQU") or text.startswith("CHQU") or text.startswith("CHECKING"):
        return "Cheque"
    if text in ("CREDIT", "CRDIT"):
        return "Credit"
    if text in ("CANCEL", "ANNULER"):
        return "Cancel"
    return ""


def parse_menu(frame):
    # 61-01 frame => (language, [(item number, text), ...], timeout in s)
    b = [int(x, 16) for x in data_of(frame).split()]
    pos = 1                                             # behind the display mode
    fields = []
    for i in range(3):                                  # timeout, language, text
        size = b[pos] + 256 * b[pos + 1]
        fields.append(b[pos + 2:pos + 2 + size])
        pos += 2 + size
    language = "".join([chr(c) for c in fields[1]])
    items = []
    line = []
    for c in fields[2]:
        if c == 0x1C and line:                          # separator
            if line[0] & 0x80:                          # message ID instead of a text
                text = "message ID " + " ".join(["%02X" % x for x in line[1:]])
            else:
                text = "".join([chr(x) if 0x20 <= x < 0x7F else "?" for x in line[1:]])
            items.append((line[0] & 0x7F, text))
            line = []
        else:
            line.append(c)
    timeout = 0
    for c in reversed(fields[0]):                       # low byte first
        timeout = timeout * 256 + c
    return language, items, timeout


def answer(mode, number):
    # Answer of the host to a 61-01 menu; the next frame of the reader is the reply
    send("61 01 %s 01 00 %02X" % (mode, number), 5000)


def new_transaction():
    return {"menu": None,      # account types in the menu, None = no account type menu
            "labels": "",      # texts of that menu
            "language": "",    # language of that menu
            "timeout": 0,      # timeout in that menu, in s
            "others": [],      # menus that are not an account type menu
            "result": "",      # 60-10 result, "" = none
            "seconds": 0,      # LCD only: time from 60-10 to the result
            "5F57": "", "DFEE25": "", "interac": False}


def transaction(choice, language="EN"):
    # Run 60-10 and answer the menus.
    # choice: account type to select, "Cancel" = cancel the menu, "Timeout" = do not answer
    t = new_transaction()
    log("--- Start Transaction (60-10), answer to the menu: " + choice)
    clear()
    send(START, 10000)
    seen = []
    started = False
    begin = now_ms()
    while not t["result"] and now_ms() - begin < RESULT_LIMIT_MS:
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
        elif kind[:2] == "60":
            if started or kind != "60 00":
                t["result"] = frame
        elif kind == "61 01" and mode in ("01", "08"):
            lang, items, timeout = parse_menu(frame)
            labels = ", ".join(["%d = %s" % x for x in items])
            log("Menu (%s, %s, timeout %d s): %s" % ("language" if mode == "08" else "menu", lang, timeout, labels), "Blue")
            if mode == "08":
                answer("08", ([n for n, text in items if text == language] + [1])[0])
                continue
            names = [account_item(text) for n, text in items]
            if "" in names or names == ["Cancel"]:
                t["others"].append(labels)          # for example the application selection
                answer("01", ([n for n, text in items if "INTERAC" in text.upper()] + [1])[0])
                continue
            t["menu"] = [n for n in names if n != "Cancel"]
            t["labels"] = labels
            t["language"] = lang
            t["timeout"] = timeout
            if choice == "Timeout":
                log("No answer, wait for the menu timeout of the reader")
            elif choice == "Cancel":
                send("61 01 00", 5000)
            else:
                numbers = [n for n, text in items if account_item(text) == choice]
                answer("01", (numbers + [items[0][0]])[0])
        elif kind == "61 01" and mode == "02":      # wait for a function key: Enter
            answer("02", 0x45)
    return finish(t)


def lcd_transaction(instruction, language="EN"):
    # Reader with LCD: the operator uses the menu on the reader, the script only waits for the result
    message(instruction + "\r\n\r\nIf the LCD asks for a language or an application first: select "
            + ("French" if language == "FR" else "English") + " and INTERAC.\r\n\r\nClick OK, then look at the LCD")
    t = new_transaction()
    t["labels"] = "on the LCD"
    log("--- Start Transaction (60-10): LOOK AT THE LCD", "Blue")
    clear()
    begin = now_ms()
    send(START, 10000)
    seen = []
    started = False
    while not t["result"] and not t["others"] and now_ms() - begin < RESULT_LIMIT_MS:
        new = [f for f in frames() if f not in seen]
        if not new:
            poll(100)
            continue
        frame = new[0]
        seen.append(frame)
        kind = frame[30:35]             # command + status
        if kind == "60 63":
            started = True
        elif kind[:2] == "60" and (started or kind != "60 00"):
            t["result"] = frame
            t["seconds"] = (now_ms() - begin) / 1000
        elif kind == "61 01" and data_of(frame)[:2] in ("01", "08"):
            t["others"].append("menu sent to the host")
    return finish(t)


def finish(t):
    # Read 5F57 and DFEE25 from the result, then cancel
    result = t["result"]
    # The transaction ends before the card is authenticated: 5F57 can also be read with 60-13
    if result and " 5F 57 01 " not in result and "DF EE 25 02 00 10" in result:
        result += " " + data_of(command("Retrieve Transaction Result (60-13)", "60 13 5F 57 84 4F", "60 00"))
    m = re.search(" 5F 57 01 (..)", result)
    t["5F57"] = m.group(1) if m else "none"
    m = re.search("DF EE 25 02 (.. ..)", result)
    t["DFEE25"] = m.group(1) if m else "none"
    t["interac"] = INTERAC_AID in result
    log("Menu: %s   5F57: %s   DFEE25: %s" % (t["labels"] or "none", t["5F57"], t["DFEE25"]), "Blue")
    command("Cancel Transaction (05-01)", "05 01", "05 0")
    time.sleep(1)
    return t


# ---------------- Checks ----------------
def add(item, ok, detail=""):
    results.append((item, "PASS" if ok else "FAIL", detail))
    log("[%s] %s   %s" % ("PASS" if ok else "FAIL", item, detail), "Green" if ok else "Red")
    return ok


def not_run(item, reason):
    results.append((item, "NOT RUN", reason))
    log("[NOT RUN] %s   %s" % (item, reason), "Orange")


def card_problem(t, interac):
    # "" = the right card was read
    if lcd and t["others"]:
        return "the reader sent the menu to the host (61-01): run the test again as a reader without LCD"
    if not t["result"]:
        return "no 60-10 result within %d s" % (RESULT_LIMIT_MS / 1000)
    if t["DFEE25"] == "50 05":
        return "DFEE25 = 50 05: the reader found no usable application on the card"
    if t["DFEE25"] != "00 10":
        return "card not read (DFEE25 = %s): %s" % (t["DFEE25"], t["result"][30:])
    if t["interac"] != interac:
        return "wrong card: " + ("not Interac" if interac else "Interac")
    return ""


def check_menu_lcd(item, choice, language, want):
    # Same check as check_menu, but the operator selects the item and confirms the menu
    names = ", ".join([LCD_NAMES[language][x] for x in want]) + (" (in French)" if language == "FR" else " (in English)")
    one = "\r\nNo menu is also correct here." if len(want) == 1 else ""
    t = lcd_transaction("%s\r\n\r\nThe LCD must show this account type menu:\r\n%s%s\r\n\r\nSelect %s within %d s."
                        % (item, names, one, LCD_NAMES[language][choice].upper(), int(MENU_TIMEOUT, 16)), language)
    errors = []
    problem = card_problem(t, True)
    if problem:
        errors.append(problem)
    elif not message("Did the LCD show exactly these account types?\r\n%s%s\r\n\r\nOK = correct\r\n"
                     "Cancel = wrong: item missing, additional item, wrong language%s"
                     % (names, one, "" if one else " or no menu")):
        errors.append("operator: the LCD did not show the menu %s" % names)
    if t["5F57"] != VALUE_5F57[choice]:
        errors.append("5F57 = %s, expected %s (%s selected?)" % (t["5F57"], VALUE_5F57[choice], choice))
    add(item, not errors, "; ".join(errors) or "LCD confirmed: %s, 5F57 = %s" % (names, t["5F57"]))
    return t


def check_menu(item, dfec4e, choice, language="EN"):
    # The menu must show exactly the account types of DFEC4E, and 5F57 the selected one.
    # With one account type the reader may select it without a menu (NEO3-18736, NEO3-18739: only 5F57 is required)
    want = [ITEMS[i] for i in range(4) if int(dfec4e, 16) & (1 << i)]
    if lcd:
        return check_menu_lcd(item, choice, language, want)
    t = transaction(choice, language)
    errors = []
    problem = card_problem(t, True)
    if problem:
        errors.append(problem)
    if t["menu"] is None and len(want) == 1 and not t["others"]:
        t["labels"] = "none, only one account type"
    elif t["menu"] is None:
        errors.append("no account type menu" + (", other menu: " + " / ".join(t["others"]) if t["others"] else ""))
    elif sorted(t["menu"]) != sorted(want):
        errors.append("menu shows %s, expected %s" % (t["labels"], ", ".join(want)))
    if t["menu"] is not None and t["language"] != language:
        errors.append("menu language %s, expected %s" % (t["language"], language))
    if t["5F57"] != VALUE_5F57[choice]:
        errors.append("5F57 = %s, expected %s" % (t["5F57"], VALUE_5F57[choice]))
    add(item, not errors, "; ".join(errors) or "menu: %s, 5F57 = %s" % (t["labels"], t["5F57"]))
    return t


def check_no_menu(item, interac):
    # No account type menu, and 5F57 = 00 (confirmed as expected in NEO3-18168)
    if lcd:
        # A wrong menu must not be answered with Default: 5F57 would be 00 as without a menu
        t = lcd_transaction(item + "\r\n\r\nThe LCD must NOT show an account type menu (Default, Savings, Cheque, Credit)."
                            "\r\nIf it does, this is the bug: select SAVINGS, not Default.")
    else:
        t = transaction("Default")
    errors = []
    problem = card_problem(t, interac)
    if problem:
        errors.append(problem)
    if lcd:
        if not problem and not message("Was there NO account type menu on the LCD?\r\n\r\nOK = correct, no menu\r\n"
                                       "Cancel = wrong, a menu was shown"):
            errors.append("operator: account type menu shown on the LCD")
    elif t["menu"] is not None:
        errors.append("account type menu shown: " + t["labels"])
    elif t["others"] and message("The reader sent this menu:\r\n" + "\r\n".join(t["others"])
                                 + "\r\n\r\nIs it an account type menu?\r\nOK = Yes, Cancel = No"):
        errors.append("account type menu shown: " + " / ".join(t["others"]))
    if t["5F57"] != "00":
        errors.append("5F57 = %s, expected 00" % t["5F57"])
    add(item, not errors, "; ".join(errors) or "no menu, 5F57 = 00")


def check_abort_lcd(item, choice):
    # Same check as check_abort. The menu timeout is measured, because the reader does not send it to the host
    limit = int(MENU_TIMEOUT, 16)
    if choice == "Cancel":
        todo = "press CANCEL on the reader within %d s. Do not select an account type." % limit
        done = "and did you press CANCEL?"
    else:
        todo = "do NOT press anything. The menu must end after %d s." % limit
        done = "and did you press nothing?"
    t = lcd_transaction(item + "\r\n\r\nWhen the LCD shows the account type menu: " + todo)
    alive = command("Ping (18-01)", "18 01", "18 00") != ""
    errors = []
    if t["others"]:
        errors.append(card_problem(t, True))
    elif not message("Did the LCD show the account type menu, %s\r\n\r\nOK = Yes\r\nCancel = No" % done):
        errors.append("operator: no account type menu on the LCD, or the step was not done")
    if not t["result"] and not t["others"]:
        errors.append("no 60-10 result within %d s" % (RESULT_LIMIT_MS / 1000))
    if not alive:
        errors.append("the reader does not answer any more")
    if choice == "Timeout" and not t["others"] and not limit <= t["seconds"] <= limit + LCD_TIMEOUT_EXTRA:
        if t["result"]:
            errors.append("ended after %d s, DFEE22 byte 1 = %d s" % (t["seconds"], limit))
        saved = re.search("DF EE 22 03 (.. .. ..)", command("Read Terminal Data (60-04)", "60 04", "60 00"))
        errors.append("DFEE22 read back = " + (saved.group(1) if saved else "not found"))
    add(item, not errors, "; ".join(errors) or "ended with %s after %d s, DFEE25 = %s"
        % (t["result"][30:35], t["seconds"], t["DFEE25"]))


def check_abort(item, choice):
    # The transaction must end and the reader must still answer (AP6885 hung here, NEO3-18737)
    if lcd:
        return check_abort_lcd(item, choice)
    t = transaction(choice)
    alive = command("Ping (18-01)", "18 01", "18 00") != ""
    errors = []
    if t["menu"] is None:
        errors.append("no account type menu")
    if not t["result"]:
        errors.append("no 60-10 result within %d s" % (RESULT_LIMIT_MS / 1000))
    if not alive:
        errors.append("the reader does not answer any more")
    if choice == "Timeout" and t["menu"] is not None and t["timeout"] != int(MENU_TIMEOUT, 16):
        errors.append("menu timeout sent by the reader = %d s, DFEE22 byte 1 = %d s" % (t["timeout"], int(MENU_TIMEOUT, 16)))
        saved = re.search("DF EE 22 03 (.. .. ..)", command("Read Terminal Data (60-04)", "60 04", "60 00"))
        errors.append("DFEE22 read back = " + (saved.group(1) if saved else "not found"))
    add(item, not errors, "; ".join(errors) or "ended with %s, DFEE25 = %s" % (t["result"][30:35], t["DFEE25"]))


def reboot():
    if not command("Reboot (77-05)", "77 05", "77 00"):
        return False
    log("Wait for the reader to restart...")
    time.sleep(10)
    for i in range(20):
        if command("Ping (18-01)", "18 01", "18 00", 1000):
            return True
        time.sleep(1)
    return False


def run_test():
    version = command("Get Firmware Version (29-00)", "29 00", "29 00")
    log("Firmware: " + "".join([chr(int(x, 16)) for x in data_of(version).split() if 0x20 <= int(x, 16) < 0x7F]), "Blue")

    for name, body, expect in SETUP:
        if not command(name, body, expect):
            add("Setup: " + name, False, "wrong or no reply, test stopped")
            return
    if not set_interac("07"):
        add("Setup: Set Interac AID (60-03)", False, "wrong or no reply, test stopped")
        return
    read_back("1. Interac AID read back, DFEC4E = 07", "07")

    message("Insert the INTERAC card and leave it in the reader --> Click OK")
    for choice in ["Default", "Savings", "Cheque"]:
        t = check_menu("2/3. Interac, DFEC4E = 07, select " + choice, "07", choice)
        if t["DFEE25"] == "50 05":
            not_run("All other items", "test stopped, wrong card? Interac needs DF62 byte 2 bit 8 = 1 or no DF62")
            return

    # Other menu items, the last one is selected
    for value, choice in [("01", "Default"), ("02", "Savings"), ("04", "Cheque"), ("06", "Cheque"), ("0F", "Credit")]:
        item = "6. Interac, DFEC4E = %s, select %s" % (value, choice)
        if set_interac(value):
            check_menu(item, value, choice)
        else:
            add(item, False, "60-03 failed")

    item = "5. Interac without DFEC4E: no menu"
    if set_interac(""):
        check_no_menu(item, True)
    else:
        add(item, False, "60-03 failed")

    if not set_interac("07"):
        add("Set DFEC4E = 07 again", False, "60-03 failed, test stopped")
        return
    check_abort("8. Menu cancelled " + ("on the reader" if lcd else "by the host"), "Cancel")
    check_abort("8. Menu not answered (timeout)", "Timeout")

    if reboot():
        read_back("9. After reboot: Interac AID read back", "07")
        check_menu("9. After reboot: Interac, select Savings", "07", "Savings")
    else:
        add("9. After reboot", False, "the reader did not come back, test stopped")
        return

    for name, body, expect in OTHER_AIDS:
        if not command(name, body, expect):
            add("4. " + name, False, "wrong or no reply, test stopped")
            return
    message("Remove the Interac card, insert a VISA or MASTERCARD card and leave it in the reader --> Click OK")
    check_no_menu("4. Visa / Mastercard: no menu", False)

    item = "7. French Interac card: French menu"
    if message("Do you have a FRENCH Interac card?\r\nOK = insert it now and click OK, Cancel = skip this item"):
        check_menu(item, "07", "Savings", "FR")
    else:
        not_run(item, "no French card")
    message("Remove the card --> Click OK")


# ---------------- TEST BEGINS ----------------
log("TEST CASE: NEO3-18168", "Blue")
try:
    lcd = message("Does this reader have an LCD?\r\n\r\nOK = Yes, you check the LCD\r\n"
                  "Cancel = No, the script checks the messages of the reader (61-01)")
    log("Reader with LCD: the operator checks the LCD" if lcd else "Reader without LCD: the script checks 61-01", "Blue")
    run_test()
except Exception as e:
    add("Script", False, "script error: " + str(e))

# ---------------- RESULT ----------------
log("==================== SUMMARY: NEO3-18168 ====================", "Blue")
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
