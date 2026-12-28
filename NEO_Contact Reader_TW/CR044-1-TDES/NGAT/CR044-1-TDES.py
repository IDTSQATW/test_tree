# CR044-1-TDES: converted from CR044-1-TDES.pts
# The commands and their timeouts are in CR044-1-TDES.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type TDES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "60-xx 00 status": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00 3D 35",
    "60-xx 63 status": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
    "60-10 00 11": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C8 DF EE 25 02 00 11 57 00 5A 00 5F 34 00 5F 20 00 5F 24 00 9F 20 00 5F 25 00 5F 2D 00 50 00 4F 00 84 00 DF EE 23 81 F9 02 F3 00 83 3F 4F 28 6B 87 00 25 54 52 41 43 4B 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 30 37 30 37 3F 43 3B 32 31 32 31 32 31 32 31 32 31 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 37 36 32 31 32 31 32 31 32 3F 30 3B 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 30 37 37 36 37 36 37 36 33 33 33 33 33 33 33 33 33 33 37 36 37 36 37 36 30 37 30 37 3F 32 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** FF EE 01 04 DF 30 01 0C DF EE 26 01 C8",
    "APPROVED": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 03 1C 02 00 00 00 39 8B",
    # NEO2 and later
    "C7-A3 TDES (NEO2)": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 00 00 00 00 00 00",
    "C7 00 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "04 00 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "01 00 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
}
# name: (command, timeout in ms), same as in CR044-1-TDES.txt
COMMANDS = {
    "Erase All Keys": ("83 00", 2000),
    "Load Plaintext KPK Component (the 1st)": ("80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43", 2000),
    "Load DUKPT key (key index 5)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46", 2000),
    "60-03 Contact Set Application Data (VISA)": ("60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", 5000),
    "60-06 Contact Set Terminal Data": ("60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 07 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", 5000),
    "60-0A Contact Set CA Public Key": ("60 0A A0 00 00 99 99 E1 01 01 F8 70 7B 9B ED F0 31 E5 8A 9F 84 36 31 B9 0C 90 D8 0E D6 95 00 00 00 03 70 00 99 C5 B7 0A A6 1B 4F 4C 51 B6 F9 0B 0E 3B FB 7A 3E E0 E7 DB 41 BC 46 68 88 B3 EC 8E 99 77 C7 62 40 7E F1 D7 9E 0A FB 28 23 10 0A 02 0C 3E 80 20 59 3D B5 0E 90 DB EA C1 8B 78 D1 3F 96 BB 2F 57 EE DD C3 0F 25 65 92 41 7C DF 73 9C A6 80 4A 10 A2 9D 28 06 E7 74 BF A7 51 F2 2C F3 B6 5B 38 F3 7F 91 B4 DA F8 AE C9 B8 03 F7 61 0E 06 AC 9E 6B", 5000),
    "05-01 Cancel transaction": ("05 01", 5000),
    "60-10 fallback": ("60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", 10000),
    "60-13 Contact Retrieve Transaction Result": ("60 13 57 5A 5F 34 5F 20 5F 24 9F 20 5F 25 5F 2D 50 4F 84 DF EE 23 9F 39", 5000),
    "0-use TDES to encrypt (C7-32)": ("C7 32 00", 2000),
    "Get account DUKPT encryption type (C7-33)": ("C7 33", 2000),
    "Data Encryption Enable (C7-36)": ("C7 36 03", 2000),
    "Data Encryption disable (C7-36)": ("C7 36 00", 5000),
    # NEO2 and later (same commands as CR044-TDES)
    "Get DUKPT DEK Attribution (C7-A3) (NEO2)": ("C7 A3 01 00", 2000),
    "Set MSR Secure Parameters (C7-38) (NEO2)": ("C7 38 DF EF 04 01 10", 2000),
    "First Response Control 0x63 enable (NEO2)": ("04 00 DF ED 59 01 00", 2000),
    "Poll on Demand (NEO2)": ("01 01 01", 2000),
    "60-16 Contact Set ICS Identification (02) (NEO2)": ("60 16 02", 5000),
    "60-06 Contact Set Terminal Data (NEO2)": ("60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", 5000),
    "DF7D = 02 (NEO2)": ("04 00 DF EE 7D 01 02", 2000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
check_point = []


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def message(text, title=""):
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = " ".join(str(reply).upper().split()) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that arrived before this command do not count any more
    for i in range(20):
        if not poll(50):
            break
    del replies[:]


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at, quiet_until, pending
    if not pending:
        clear_replies()
    pending = False
    body, timeout = COMMANDS[tid]
    timeout = min(timeout, 20000)       # a very long SendIOCommand can hang
    sent_at = watch.Elapsed.TotalMilliseconds
    DL.SendIOCommand("IDG", body, timeout, 1)
    spent_ms = watch.Elapsed.TotalMilliseconds - sent_at
    got = []
    if spent_ms < timeout:              # else: no reply, the RX slots still hold the previous one
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            got.append(" ".join(str(reply).upper().split()))
    replies.extend(got)
    if got:
        sent_at = None
    else:
        quiet_until = watch.Elapsed.TotalMilliseconds + 3000
        DL.SetWindowText("Orange", "[" + tid + "] no response")


def matches(reply, pattern):
    # "??" = any byte, "**" = optional byte
    # a run of optional bytes is written as {0,n}: single optional groups make a failed search extremely slow
    import re
    from itertools import groupby
    rx = ""
    for byte, run in groupby(pattern.split()):
        n = len(list(run))
        if byte == "??":
            rx += "(?:[0-9A-F]{2} ?){%d}" % n
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?){0,%d}" % n
        else:
            rx += (byte + " ?") * n
    return re.search(rx, reply + " ") is not None


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. Checks the replies since the last send(), then listens up to limit_ms.
    # A reply of the command itself that takes longer than limit_ms is a failure.
    pattern = RX[name]
    now = watch.Elapsed.TotalMilliseconds
    end = (now if sent_at is None else sent_at) + limit_ms
    if len([r for r in replies if matches(r, pattern)]) >= count:
        if spent_ms > limit_ms:
            DL.SetWindowText("Red", "[" + name + "] received in %d ms, limit %d ms => too slow" % (int(spent_ms), int(limit_ms)))
            return 0
        DL.SetWindowText("Green", "[" + name + "] received in %d ms (limit %d ms)" % (int(spent_ms), int(limit_ms)))
        return 1
    while watch.Elapsed.TotalMilliseconds < end:
        reply = poll(100)
        if not reply:
            time.sleep(0.01)
            continue
        replies.append(reply)
        if len([r for r in replies if matches(r, pattern)]) >= count:
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
    DL.SetWindowText("Orange", "[" + name + "] not received (limit %d ms)" % int(limit_ms))
    return 0


def PrintMyResult(result):
    check_point.append(result)
    if result:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1

# ---------------- NEO2 and later ----------------
# item of the summary: (command, expected reply, limit in ms)
NEO2_SETUP = [
    ("C7-A3 key attribution = TDES", "Get DUKPT DEK Attribution (C7-A3) (NEO2)", "C7-A3 TDES (NEO2)", 2000),
    ("C7-38 MSR secure parameters", "Set MSR Secure Parameters (C7-38) (NEO2)", "C7 00 (NEO2)", 2000),
    ("04-00 first response 0x63 = enable", "First Response Control 0x63 enable (NEO2)", "04 00 (NEO2)", 2000),
    ("01-01 poll on demand", "Poll on Demand (NEO2)", "01 00 (NEO2)", 2000),
    ("60-16 ICS identification (02)", "60-16 Contact Set ICS Identification (02) (NEO2)", "60-xx 00 status", 5000),
    ("60-03 application data (VISA)", "60-03 Contact Set Application Data (VISA)", "60-xx 00 status", 5000),
    ("60-06 terminal data", "60-06 Contact Set Terminal Data (NEO2)", "60-xx 00 status", 5000),
    ("60-0A CA public key", "60-0A Contact Set CA Public Key", "60-xx 00 status", 5000),
    ("04-00 DF7D = 02", "DF7D = 02 (NEO2)", "04 00 (NEO2)", 2000),
    ("60-10 start transaction (60 63)", "60-10 fallback", "60-xx 63 status", 10000),
]


def to_hex(text):
    return " ".join("%02X" % ord(c) for c in text)


# item of the summary: expected data in the 60-10 result, as in CR044-TDES
NEO2_CARD = [
    ("60-10 result (60 00, E8)", "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? E8"),
    ("Tag DFEE25 = 00 11", "DF EE 25 02 00 11"),
    ("Tag DFEE23 header", "83 3F 4F 28 6B 87 00"),
    ("Track 1 clear data", to_hex("%TRACK17676760707077676760707077676760707077676760707077676760707077676760707?C")),
    ("Track 2 clear data", to_hex(";2121212121767676070707767676762121212?0")),
    ("Track 3 clear data", to_hex(";33333333337676760707077676763333333333767676070707767676333333333376767607070776767633333333337676760707?2")),
    ("Tag 9F39 = 90", "9F 39 01 90"),
    ("Tag FFEE01 = DFEE30 0C", "FF EE 01 05 DF EE 30 01 0C"),
    ("Tag DFEE26 = E8 00", "DF EE 26 02 E8 00"),
]
NEO2_RESULT_LIMIT = 120000      # insert + remove + swipe, same as TIMEOUT: of 60-10 in CR044-TDES.txt
LAST_MESSAGE = 'No "TRY ICC AGAIN" after the swipe'
# Last message ID of 61-01 after a good swipe: 15 = NEO2 without LCD (logs of CR044 / CR045), 03 = APPROVED
GOOD_LAST_ID = ["15", "03"]


def frames():
    # All frames received since the last send(); one reply can hold several frames
    data = "".join("".join(replies).split())
    head = "5669564F746563683200"
    return [" ".join(re.findall("..", head + f)) for f in data.split(head)[1:]]


def neo2_result():
    # Listen until the 60-10 result comes (any 60 xx except 60 63), "" = nothing within the limit
    start = watch.Elapsed.TotalMilliseconds
    while True:
        for f in frames():
            if f[30:32] == "60" and f[33:35] != "63":
                return f
        if watch.Elapsed.TotalMilliseconds - start > NEO2_RESULT_LIMIT:
            return ""
        reply = poll(100)
        if reply:
            replies.append(reply)
        else:
            time.sleep(0.01)


def message_ids():
    # Message IDs of the 61-01 frames (display text by ID: ... 45 4E 03 00 8x <ID> 1C ...)
    out = []
    for f in frames():
        m = re.search("^.{30}61 01 .*45 .. 03 00 8[0-9A-F] (..) 1C", f)
        if m:
            out.append(m.group(1))
    return out


def neo2_last_message(hasLCD):
    # GRN-516: "TRY ICC AGAIN" must not stay on the display after the MSR transaction
    if hasLCD:
        text = "Check the LCD: is \"TRY ICC AGAIN\" gone?\r\nOK = Yes, it is gone\r\nCancel = No, it is still displayed"
        return DL.ShowMessageBox("LCD", text, 0) == 1
    end = watch.Elapsed.TotalMilliseconds + 5000        # a message can also come after the result
    while watch.Elapsed.TotalMilliseconds < end:
        reply = poll(100)
        if reply:
            replies.append(reply)
        else:
            time.sleep(0.01)
    ids = message_ids()
    log("61-01 message IDs: " + (" > ".join(ids) if ids else "none"))
    return len(ids) > 0 and ids[-1] in GOOD_LAST_ID


def test_neo2():
    hasLCD = DL.ShowMessageBox("", "Does the project has LCD?", 0) == 1
    log("The project has LCD" if hasLCD else "The project has NO LCD")
    done = {}       # item: True / False, an item that is not in it was not run

    ok = True
    for item, tid, expect, limit in NEO2_SETUP:
        log("--- " + item)
        send(tid)
        ok = wait(expect, limit) == 1
        done[item] = ok
        if not ok:
            break

    if ok:
        message("Click OK --> Insert IDT test card (once) --> Remove card --> Swipe IDT test card")
        card = neo2_result()
        if card == "":
            log("No 60-10 result within %d seconds" % (NEO2_RESULT_LIMIT / 1000))
            done[NEO2_CARD[0][0]] = False
        else:
            for item, expect in NEO2_CARD:
                done[item] = matches(card, expect)
            done[LAST_MESSAGE] = neo2_last_message(hasLCD)

    # ---- Summary
    items = [x[0] for x in NEO2_SETUP] + [x[0] for x in NEO2_CARD] + [LAST_MESSAGE]
    failed = []
    log("")
    DL.SetWindowText("Blue", "==================== SUMMARY: CR044-1-TDES ====================")
    for i, item in enumerate(items):
        status, color = "NOT RUN", "Orange"
        if item in done:
            status, color = ("PASS", "Green") if done[item] else ("FAIL", "Red")
        if status != "PASS":
            failed.append(item + ": " + status)
        DL.SetWindowText(color, "%2d. %-40s %s" % (i + 1, item, status))
    DL.SetWindowText("Blue", "Total: %d   PASS: %d   FAIL / NOT RUN: %d" % (len(items), len(items) - len(failed), len(failed)))
    DL.fails = max(DL.fails, len(failed))       # an item that was not run also makes the test FAIL
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
                   + "\r\n Failed items:\r\n  " + "\r\n  ".join(failed))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


# ---------------- GR / NEO1 ----------------
def precondition():
    global result
    log("Erase All Keys...")
    send("Erase All Keys")
    result = wait("erase key ok", 2000)
    pause(500)

    if result:
        log("Set DUKPT Key Encryption Type...")
        send("0-use TDES to encrypt (C7-32)")
        result = wait("set dukpt type", 2000)
        pause(500)

        if result:
            log("Get DUKPT Key Encryption Type...")
            send("Get account DUKPT encryption type (C7-33)")
            result = wait("get dukpt type TDES", 2000)
            pause(500)

            if result:
                log("OK!")
            else:
                log("Get DUKPT Key Encryption Type: FAIL!")
        else:
            log("Set DUKPT Key Encryption Type: FAIL!")
    else:
        log("Erase All Keys: FAIL!")


def loadkey_D():
    global result
    log("Loading DUKPT key...")
    send("Load Plaintext KPK Component (the 1st)")
    result = wait("load kpk ok", 2000)
    pause(500)

    if result:
        send("Load Plaintext KPK Component (the last)")
        result = wait("load kpk ok", 2000)
        pause(500)

        if result:
            send("Load KPK")
            result = wait("load kpk ok", 2000)
            pause(500)

            if result:
                send("Load DUKPT key (key index 5)")
                result = wait("dukpt ok", 2000)
                pause(500)

                if result:
                    log("OK!")
                else:
                    log("Load DUKPT key (key index 5): FAIL!")
            else:
                log("Load KPK: FAIL!")
        else:
            log("Load Plaintext KPK Component (the last): FAIL!")
    else:
        log("Load Plaintext KPK Component (the 1st): FAIL!")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR044-1-TDES")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if readerType != "NEO2":
    precondition()

    if result:
        loadkey_D()

    if result:
        log("--- Data Encryption: Enable")
        send("Data Encryption Enable (C7-36)")
        result = wait("enc on", 2000)

    if result:
        log("--- 60-03 Contact Set Application Data (VISA)")
        send("60-03 Contact Set Application Data (VISA)")
        result = wait("60-xx 00 status", 5000)

    if result:
        log("--- 60-06 Contact Set Terminal Data")
        send("60-06 Contact Set Terminal Data")
        result = wait("60-xx 00 status", 5000)

    if result:
        log("--- 60-0A Contact Set CA Public Key")
        send("60-0A Contact Set CA Public Key")
        result = wait("60-xx 00 status", 5000)

    if result:
        log("--- 60-10 Contact Start Transaction (support FallBack)")
        send("60-10 fallback")
        result = wait("60-xx 63 status", 10000)

        if result:
            message("Click OK --> Insert IDT test card (once) --> Remove card --> Swipe IDT test card")
            result = wait("APPROVED", 10000)

            if result:
                result = wait("60-10 00 11", 15000)
            pause(200)
    PrintMyResult(result)
    summary()
else:
    # The .pts has no NEO2 test ("please use NGAT script"): it is only in this script
    test_neo2()
