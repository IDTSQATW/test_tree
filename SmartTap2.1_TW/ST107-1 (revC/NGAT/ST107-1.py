# ST107-1: converted from ST107-1.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in ST107-1.txt
TIDS = {
    "04-09": "04-09",
    "03-05-----Get all AIDs": "03-05-----Get all AIDs",
    "04-03 set group 8E config (case 0.1)": "04-03 set group 8E config (case 0.1)",
    "04-03 set group 8E config (case 0.1) (NEO2)": "04-03 set group 8E config (case 0.1) (NEO2)",
    "02-01 case 1": "02-01 case 1",
    "02-40 case 1": "02-40 case 1",
    "04-03 create group 1E": "04-03 create group 1E",
    "04-03 create group 1E (NEO2)": "04-03 create group 1E (NEO2)",
    "04-02 set SmartTap AID to group 1E": "04-02 set SmartTap AID to group 1E",
    "04-02 set SmartTap AID to group 1E (NEO2)": "04-02 set SmartTap AID to group 1E (NEO2)",
    "04-02 set SmartTap AID to group 8E": "04-02 set SmartTap AID to group 8E",
    "04-02 set SmartTap AID to group 8E (NEO2)": "04-02 set SmartTap AID to group 8E (NEO2)",
    "DFEE44": "DFEE44",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04-00 resp 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "03-05 resp": "FF E4 01 8E 9F 06 09 A0 00 00 04 76 D0 00 01 11",
    "03-05 resp (NEO2)": "DF EE 2D 01 8E 9F 06 09 A0 00 00 04 76 D0 00 01 11",
    "02-01 VAS resp": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07",
    "02-01 VAS resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ** ** ** ** ** ** FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07",
    "02-40 VAS resp": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
}
YES = 6
NO = 7
# Commands and timeouts (same as in ST107-1.txt), used if SendCommand fails
TID_COMMANDS = {
    "04-09": ("IDG", "04 09", 15000),
    "03-05-----Get all AIDs": ("IDG", "03 05", 3000),
    "04-03 set group 8E config (case 0.1)": ("IDG", "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "04-03 set group 8E config (case 0.1) (NEO2)": ("IDG", "04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 3000),
    "02-01 case 1": ("IDG", "02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00", 5000),
    "02-40 case 1": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00 DF EF 37 01 03", 5000),
    "04-03 create group 1E": ("IDG", "04 03 FF E4 01 1E 9F 66 04 80 00 40 00", 5000),
    "04-03 create group 1E (NEO2)": ("IDG", "04 03 DF EE 2D 01 1E 9F 66 04 80 00 40 00", 3000),
    "04-02 set SmartTap AID to group 1E": ("IDG", "04 02 FF E4 01 1E 9F 06 09 A0 00 00 04 76 D0 00 01 11", 5000),
    "04-02 set SmartTap AID to group 1E (NEO2)": ("IDG", "04 02 DF EE 2D 01 1E 9F 06 09 A0 00 00 04 76 D0 00 01 11", 3000),
    "04-02 set SmartTap AID to group 8E": ("IDG", "04 02 FF E4 01 8E 9F 06 09 A0 00 00 04 76 D0 00 01 11 FF E1 01 01 FF E5 01 10", 5000),
    "04-02 set SmartTap AID to group 8E (NEO2)": ("IDG", "04 02 DF EE 2D 01 8E 9F 06 09 A0 00 00 04 76 D0 00 01 11 DF EE 4B 01 00 DF EE 2E 01 10 DF EE 53 01 04", 3000),
    "DFEE44": ("IDG", "04 00 DF EE 44 02 9D FF", 5000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


def log(text):
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line.strip():
            DL.SetWindowText("Black", line)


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


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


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


GET_ALL_LIMIT_MS = 700   # 03-05 / 03-07: the (first) reply must come in less than 700 ms


def check_get_all_time(command, ms):
    # ms = time from the command to its first reply, None = no reply. Too slow = FAIL, the test goes on.
    text = command.replace(" ", "-") + ": "
    if ms is None:
        if not DL.bIsStopRun:
            fail(text + "no reply, limit: less than %d ms" % GET_ALL_LIMIT_MS)
    elif ms >= GET_ALL_LIMIT_MS:
        fail(text + "reply after %d ms, limit: less than %d ms" % (ms, GET_ALL_LIMIT_MS))
    else:
        DL.SetWindowText("Green", text + "reply after %d ms, limit: less than %d ms" % (ms, GET_ALL_LIMIT_MS))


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
    reply_ms = None
    if ok:
        read_replies(elapsed)
        if replies:
            reply_ms = elapsed
    listen_for_answer()
    if replies and reply_ms is None:
        reply_ms = watch.Elapsed.TotalMilliseconds - sent_at
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")
    if body in ("03 05", "03 07"):
        check_get_all_time(body, reply_ms)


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


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)
    return 1


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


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


result = 1
errCnt = 0
cmd = ""
i = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST107-1")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Is this SRED project? (or Enc ON)")

if result:
    log("--- 04-09")
    send("04-09")
    result = wait("04-00 resp 00", 15000)
    pause(1000)

if readerType == "NEO2":
    if result:
        log("--- DFEE44")
        send("DFEE44")
        result = wait("04-00 resp 00", 5000)
        pause(600)

if result:
    log("--- 03-05-----Get all AIDs")
    send("03-05-----Get all AIDs")

    if readerType != "NEO2":
        result = wait("03-05 resp", 3000)
    else:
        result = wait("03-05 resp (NEO2)", 3000)
    pause(500)

if result:
    log("--- 04-03 set group 8E config (case 0.1)")

    if readerType != "NEO2":
        send("04-03 set group 8E config (case 0.1)")
    else:
        send("04-03 set group 8E config (case 0.1) (NEO2)")
    result = wait("04-00 resp 00", 3000)
    pause(500)

if result:
    i = 1

    while i <= 2:
        if readercheck == YES:
            i = 2

        if result:
            message("Click Ok -> tap phone (Merchant APP: case 0.1)")

            if i == 1:
                cmd = "01"

            if i == 2:
                cmd = "40"
            log("--- 02-%s case 1" % cmd)
            send("02-%s case 1" % cmd)

            if i == 1:
                if readerType == "NEO2":
                    result = wait("02-%s VAS resp (NEO2)" % cmd, 5000)
                else:
                    result = wait("02-%s VAS resp" % cmd, 5000)
            else:
                result = wait("02-%s VAS resp" % cmd, 5000)
            pause(500)
        i = i + 1

if result:
    log("--- 04-03 create group 1E")

    if readerType != "NEO2":
        send("04-03 create group 1E")
    else:
        send("04-03 create group 1E (NEO2)")
    result = wait("04-00 resp 00", 3000)
    pause(500)

if result:
    log("--- 04-02 set SmartTap AID to group 1E")

    if readerType != "NEO2":
        send("04-02 set SmartTap AID to group 1E")
    else:
        send("04-02 set SmartTap AID to group 1E (NEO2)")
    result = wait("04-00 resp 00", 3000)
    pause(500)

if result:
    i = 1

    while i <= 2:
        if readercheck == YES:
            i = 2

        if result:
            message("Click Ok -> tap phone (Merchant APP: case 0.1)")

            if i == 1:
                cmd = "01"

            if i == 2:
                cmd = "40"
            log("--- 02-%s case 1" % cmd)
            send("02-%s case 1" % cmd)

            if i == 1:
                if readerType == "NEO2":
                    result = wait("02-%s VAS resp (NEO2)" % cmd, 5000)
                else:
                    result = wait("02-%s VAS resp" % cmd, 5000)
            else:
                result = wait("02-%s VAS resp" % cmd, 5000)
            pause(500)

            if result:
                result = 0
            else:
                result = 1
        i = i + 1

if result:
    log("--- 04-02 set SmartTap AID to group 8E")

    if readerType != "NEO2":
        send("04-02 set SmartTap AID to group 8E")
    else:
        send("04-02 set SmartTap AID to group 8E (NEO2)")
    result = wait("04-00 resp 00", 3000)
    pause(500)

if result:
    i = 1

    while i <= 2:
        if readercheck == YES:
            i = 2

        if result:
            message("Click Ok -> tap phone (Merchant APP: case 0.1)")

            if i == 1:
                cmd = "01"

            if i == 2:
                cmd = "40"
            log("--- 02-%s case 1" % cmd)
            send("02-%s case 1" % cmd)

            if i == 1:
                if readerType == "NEO2":
                    result = wait("02-%s VAS resp (NEO2)" % cmd, 5000)
                else:
                    result = wait("02-%s VAS resp" % cmd, 5000)
            else:
                result = wait("02-%s VAS resp" % cmd, 5000)
            pause(500)
        i = i + 1

if not result:
    fail("Final result = FAILED")
summary()
