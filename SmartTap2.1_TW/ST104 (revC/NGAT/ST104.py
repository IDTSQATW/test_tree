# ST104: converted from ST104.pts
# The commands and their timeouts are in ST104.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in ST104.txt
TIDS = {
    "04-F0": "04-F0",
    "MC CAPK_Real card": "MC CAPK_Real card",
    "C7-65 set private key": "C7-65 set private key",
    "poll on demand": "poll on demand",
    "burst mode off": "burst mode off",
    "burst mode off (NEO2)": "burst mode off (NEO2)",
    "02-01 Get VAS Only": "02-01 Get VAS Only",
    "02-40 Get VAS Only": "02-40 Get VAS Only",
    "02-01 Secure Get VAS Only": "02-01 Secure Get VAS Only",
    "02-40 Secure Get VAS Only": "02-40 Secure Get VAS Only",
    "02-01 Get VAS AND Payment": "02-01 Get VAS AND Payment",
    "02-40 Get VAS AND Payment": "02-40 Get VAS AND Payment",
    "02-01 Secure Get VAS AND Payment": "02-01 Secure Get VAS AND Payment",
    "02-40 Secure Get VAS AND Payment": "02-40 Secure Get VAS AND Payment",
    "02-01 Get VAS OR Payment": "02-01 Get VAS OR Payment",
    "02-40 Get VAS OR Payment": "02-40 Get VAS OR Payment",
    "02-01 Secure Get VAS OR Payment": "02-01 Secure Get VAS OR Payment",
    "02-40 Secure Get VAS OR Payment": "02-40 Secure Get VAS OR Payment",
    "02-01 Push VAS Only": "02-01 Push VAS Only",
    "02-40 Push VAS Only": "02-40 Push VAS Only",
    "02-01 Push VAS AND Payment": "02-01 Push VAS AND Payment",
    "02-40 Push VAS AND Payment": "02-40 Push VAS AND Payment",
    "02-01 Payment Only": "02-01 Payment Only",
    "02-40 Payment Only": "02-40 Payment Only",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "01-01 resp 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04-00 resp 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02-01 0a resp": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 08 ?? FF EE 1F 04",
    "02-01 0a resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ** ** ** ** ** ** FF EE 08 ?? DF EE 02 04",
    "02-40 0a resp": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? FF EE 08 ?? FF EE 1F 04",
    "02-40 0a resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 ?? DF EE 02 04",
    "D0 xx": "56 69 56 4F 74 65 63 68 32 00 D0",
}
YES = 6
NO = 7
# Commands and timeouts (same as in ST104.txt), used if SendCommand fails
TID_COMMANDS = {
    "04-F0": ("IDG", "04 F0", 5000),
    "MC CAPK_Real card": ("IDG", "D0 03 A0 00 00 00 04 06 01 01 F9 10 A1 50 4D 5F FB 79 3D 94 F3 B5 00 76 5E 1A BC AD 72 D9 00 00 00 03 00 F8 CB 26 FC 83 0B 43 78 5B 2B CE 37 C8 1E D3 34 62 2F 96 22 F4 C8 9A AE 64 10 46 B2 35 34 33 88 3F 30 7F B7 C9 74 16 2D A7 2F 7A 4E C7 5D 9D 65 73 36 86 5B 8D 30 23 D3 D6 45 66 76 25 C9 A0 7A 6B 7A 13 7C F0 C6 41 98 AE 38 FC 23 80 06 FB 26 03 F4 1F 4F 3B B9 DA 13 47 27 0F 2F 5D 8C 60 6E 42 09 58 C5 F7 D5 0A 71 DE 30 14 2F 70 DE 46 88 89 B5 E3 A0 86 95 B9 38 A5 0F C9 80 39 3A 9C BC E4 4A D2 D6 4F 63 0B B3 3A D3 F5 F5 FD 49 5D 31 F3 78 18 C1 D9 40 71 34 2E 07 F1 BE C2 19 4F 60 35 BA 5D ED 39 36 50 0E B8 2D FD A6 E8 AF B6 55 B1 EF 3D 0D 7E BF 86 B6 6D D9 F2 9F 6B 1D 32 4F E8 B2 6C E3 8A B2 01 3D D1 3F 61 1E 7A 59 4D 67 5C 44 32 35 0E A2 44 CC 34 F3 87 3C BA 06 59 29 87 A1 D7 E8 52 AD C2 2E F5 A2 EE 28 13 20 31 E4 8F 74 03 7E 3B 34 AB 74 7F", 10000),
    "C7-65 set private key": ("IDG", "C7 65 00 00 00 01 82 6D 17 E5 07 67 B1 65 B0 E4 D9 E3 32 F8 D1 D1 E2 02 24 28 4F B4 DA F1 E5 0A 03 24 6E 70 79 7D", 3000),
    "poll on demand": ("IDG", "01 01 01", 3000),
    "burst mode off": ("IDG", "04 00 FF F7 01 00", 3000),
    "burst mode off (NEO2)": ("IDG", "04 00 DF EE 7E 01 00", 3000),
    "02-01 Get VAS Only": ("IDG", "02 01 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00", 5000),
    "02-40 Get VAS Only": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00", 5000),
    "02-01 Secure Get VAS Only": ("IDG", "02 01 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00", 5000),
    "02-40 Secure Get VAS Only": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00", 5000),
    "02-01 Get VAS AND Payment": ("IDG", "02 01 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00", 5000),
    "02-40 Get VAS AND Payment": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00", 5000),
    "02-01 Secure Get VAS AND Payment": ("IDG", "02 01 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00", 5000),
    "02-40 Secure Get VAS AND Payment": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00", 5000),
    "02-01 Get VAS OR Payment": ("IDG", "02 01 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 00 DF ED 28 01 00", 5000),
    "02-40 Get VAS OR Payment": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 00 DF ED 28 01 00", 5000),
    "02-01 Secure Get VAS OR Payment": ("IDG", "02 01 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 08 DF ED 28 01 00", 5000),
    "02-40 Secure Get VAS OR Payment": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 0A DF EF 1A 01 08 DF ED 28 01 00", 5000),
    "02-01 Push VAS Only": ("IDG", "02 01 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 4A DF EF 1A 01 06 DF EF 1B 41 54 03 3B 6E 73 72 01 99 01 15 03 54 6E 73 74 02 65 6E 4D 79 20 6C 6F 79 61 6C 74 79 20 70 72 6F 67 72 61 6D 59 01 15 03 55 6E 73 75 00 65 78 61 6D 70 6C 65 2E 63 6F 6D 2F 76 61 6C 75 61 62 6C 65", 5000),
    "02-40 Push VAS Only": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 4A DF EF 1A 01 06 DF EF 1B 41 54 03 3B 6E 73 72 01 99 01 15 03 54 6E 73 74 02 65 6E 4D 79 20 6C 6F 79 61 6C 74 79 20 70 72 6F 67 72 61 6D 59 01 15 03 55 6E 73 75 00 65 78 61 6D 70 6C 65 2E 63 6F 6D 2F 76 61 6C 75 61 62 6C 65", 5000),
    "02-01 Push VAS AND Payment": ("IDG", "02 01 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 81 E0 DF EF 1A 01 05 DF EF 1B 81 D6 14 03 65 73 73 72 94 03 03 6F 69 64 04 16 2E 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74 54 03 65 73 73 72 94 03 03 6F 69 64 04 04 D2 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74", 5000),
    "02-40 Push VAS AND Payment": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 81 E0 DF EF 1A 01 05 DF EF 1B 81 D6 14 03 65 73 73 72 94 03 03 6F 69 64 04 16 2E 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74 54 03 65 73 73 72 94 03 03 6F 69 64 04 04 D2 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74", 5000),
    "02-01 Payment Only": ("IDG", "02 01 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 05 DF EF 1A 01 03", 5000),
    "02-40 Payment Only": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 08 05 DF EF 1A 01 03", 5000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


def read_frame(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:
        return ""
    try:
        reply = str(DL.GetResponse(ms) or "").upper()
    except Exception:
        reply = ""
    if "STOPPED" in reply:
        return ""
    reply = " ".join(re.findall("..", "".join(reply.split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def drain():
    # Frames that arrived before the next command do not count
    for i in range(20):
        if not read_frame(50):
            break


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global sent_at, paused_ms, reply_timeout_ms
    del replies[:]
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    name = TIDS[key]
    drain()
    protocol, body, reply_timeout_ms = TID_COMMANDS.get(name, ("", "", 0))
    paused_ms = 0
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        # NGAT "Time Spent": without the time to reconnect the reader and the work of NGAT, 0 is valid
        if ok and 0 <= DL.nSpentTime <= elapsed:
            elapsed = DL.nSpentTime
        sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - (elapsed if ok else reply_timeout_ms))
    except Exception as e:
        if DL.bIsStopRun or not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand(protocol, body, reply_timeout_ms, 1)
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = elapsed < reply_timeout_ms
    if ok:
        read_replies(elapsed)
    listen_for_answer()
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def add_reply(reply):
    # A display message (61-01) is not the answer to a command
    if reply[30:35] != "61 01":
        replies.append(reply)


def read_replies(elapsed):
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_reply(" ".join(reply.upper().split()))


def listen_for_answer():
    # Only display messages so far: the answer of the reader comes after them
    while not replies and not DL.bIsStopRun:
        if watch.Elapsed.TotalMilliseconds - sent_at >= reply_timeout_ms:
            break
        reply = read_frame(100)
        if reply:
            add_reply(reply)
        else:
            time.sleep(0.01)


def only_notices():
    # True = no final answer yet, only 02-63 (contact reader) or nothing
    for reply in replies:
        if reply[30:35] != "02 63":
            return False
    return True


def matches(reply, pattern):
    # "??" = any byte, "**" = optional byte
    rx = ""
    for byte in pattern.split():
        if byte == "??":
            rx += "[0-9A-F]{2} ?"
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += byte + " ?"
    return re.search(rx, reply + " ") is not None


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. limit_ms (Docklight limit) counts from the command,
    # plus the pauses of the script.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    hits = []
    checked = 0
    while True:
        for i in range(checked, len(replies)):
            if matches(replies[i], RX[name]):
                hits.append(i)
        checked = len(replies)
        if len(hits) >= count:
            break
        end = sent_at + paused_ms + limit_ms
        if only_notices():
            end = max(end, sent_at + reply_timeout_ms)
        left = end - watch.Elapsed.TotalMilliseconds
        if left <= 0 or DL.bIsStopRun:
            DL.SetWindowText("Orange", "[" + name + "] not received")
            return 0
        reply = read_frame(max(1, int(min(100, left))))
        if reply:
            add_reply(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
at = ""
card = ""
k = 0
platformcheck = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST104")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
platformcheck = yes_no("Is this NEO3/4 project?")
readercheck = yes_no("Is data enryption ON?")

if result:
    log("--- Poll on demand")
    send("poll on demand")
    result = wait("01-01 resp 00", 3000)

if result:
    log("--- Burst mode off")

    if readerType != "NEO2":
        send("burst mode off")

    if readerType == "NEO2":
        send("burst mode off (NEO2)")
    result = wait("04-00 resp 00", 3000)

if result:
    pause(500)
    log("--- Set MC CAPK_Real card")
    send("MC CAPK_Real card")
    result = wait("D0 xx", 10000)

if result:
    log("--- C7-65 set private key")
    send("C7-65 set private key")
    result = wait("C7 00", 3000)
    pause(1000)

if result:
    for k in range(1, 14):
        if result:
            if k == 1 or k == 7:
                at = "Get VAS Only"

            if k == 2 or k == 8:
                at = "Get VAS AND Payment"

            if k == 3 or k == 9:
                at = "Get VAS OR Payment"

            if k == 4 or k == 10:
                at = "Push VAS Only"

            if k == 5 or k == 11:
                at = "Push VAS AND Payment"

            if k == 6 or k == 12:
                at = "Payment Only"

            if k <= 6:
                card = "VISA qVSDC card"

            if k >= 7:
                card = "MasterCard MChip card"

            if k == 13:
                card = "Phone (via AndroidPay)"
                at = "Payment Only"

            if readercheck == NO:
                if result:
                    log(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>> %s" % at)
                    log("--- 02-01 %s w/ %s" % (at, card))
                    message("Click OK --> Tap %s" % card)
                    send("02-01 %s" % at)

                    if readerType != "NEO2":
                        if k == 2 or k == 3 or k == 6 or (k == 8) or (k == 9) or (k == 12) or (k == 13):
                            result = wait("02 23", 10000)
                            pause(1000)
                        else:
                            result = wait("02-01 0a resp", 6000)
                            pause(1000)
                    elif readerType == "NEO2":
                        if platformcheck == NO:
                            result = wait("02 23", 10000)

                        if platformcheck == YES:
                            if k == 2 or k == 3 or k == 5 or (k == 6) or (k == 8) or (k == 9) or (k == 11) or (k == 12) or (k == 13):
                                result = wait("02 23", 10000)
                                pause(1000)
                            else:
                                result = wait("02-01 0a resp (NEO2)", 6000)
                                pause(1000)
                        pause(1000)

            if result:
                log("--- 02-40 %s w/ %s" % (at, card))
                message("Click OK --> Tap %s" % card)
                send("02-40 %s" % at)

                if readerType != "NEO2":
                    if k == 2 or k == 3 or k == 6 or (k == 8) or (k == 9) or (k == 12) or (k == 13):
                        result = wait("02 23", 10000)
                        pause(1000)
                    else:
                        result = wait("02-40 0a resp", 6000)
                        pause(1000)
                elif readerType == "NEO2":
                    if platformcheck == NO:
                        result = wait("02 23", 10000)

                    if platformcheck == YES:
                        if k == 2 or k == 3 or k == 5 or (k == 6) or (k == 8) or (k == 9) or (k == 11) or (k == 12) or (k == 13):
                            result = wait("02 23", 10000)
                            pause(1000)
                        else:
                            result = wait("02-40 0a resp (NEO2)", 6000)
                            pause(1000)
                    pause(1000)

if not result:
    fail("Final result = FAILED")
summary()
