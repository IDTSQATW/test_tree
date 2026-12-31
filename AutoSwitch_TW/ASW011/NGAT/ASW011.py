# ASW011: converted from ASW011.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in ASW011.txt
TIDS = {
    "Set paramater default": "Set paramater default",
    "Load hypercom configuration": "Load hypercom configuration",
    "Load hypercom configuration (NEO2)": "Load hypercom configuration (NEO2)",
    "Start passs through": "Start passs through",
    "Stop Pass Through": "Stop Pass Through",
    "Ping": "Ping",
}

# Expected replies
RX = {
    "Set Default Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Load Config": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "PT Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Ping Response": "56 69 56 4F 74 65 63 68 32 00 18 00 00 00 FA 83",
}
# Commands and timeouts (same as in ASW011.txt), used if SendCommand fails
TID_COMMANDS = {
    "Set paramater default": ("IDG", "04 09", 10000),
    "Load hypercom configuration": ("IDG", "04 00 9A 03 12 03 08 9F 21 03 11 29 03 9F 33 03 E0 68 88 DF 28 03 E0 08 88 DF 29 03 E0 68 88 9F 4E 1E 56 65 72 69 66 6F 6E 65 20 50 4F 53 20 54 65 72 6D 69 6E 61 6C 00 00 00 00 00 00 00 00 00 9F 40 05 60 00 B0 A0 01 9F 1A 02 02 50 9F 1B 04 00 00 09 C4 9F 35 01 22 5F 2A 02 09 78 9F 66 04 36 00 00 00 FF FD 05 A0 10 9C 98 00 FF FE 05 A4 10 9C 80 00 FF FF 05 5C 40 00 00 00 FF F5 06 00 00 00 00 25 01 FF F3 02 00 05 FF F2 08 35 34 30 30 30 31 38 35 FF F0 03 00 00 00 FF F1 06 00 42 94 96 72 94 FF F4 03 01 27 01 FF F7 01 00 FF F8 01 03 FF F9 01 03 FF FA 02 03 E8 FF FB 01 00 FF FC 01 00 DF 63 01 00 DF 64 01 00 DF 65 01 00 DF 66 01 01 9F 53 01 52", 10000),
    "Load hypercom configuration (NEO2)": ("IDG", "04 00 9A 03 12 03 08 9F 21 03 11 29 03 9F 33 03 E0 68 88 DF EE 28 03 E0 08 88 DF EE 29 03 E0 68 88 9F 4E 1E 56 65 72 69 66 6F 6E 65 20 50 4F 53 20 54 65 72 6D 69 6E 61 6C 00 00 00 00 00 00 00 00 00 9F 40 05 60 00 B0 A0 01 9F 1A 02 02 50 9F 1B 04 00 00 09 C4 9F 35 01 22 5F 2A 02 09 78 9F 66 04 36 00 00 00 FF FD 05 A0 10 9C 98 00 FF FE 05 A4 10 9C 80 00 FF FF 05 5C 40 00 00 00 FF F5 06 00 00 00 00 25 01 DF EE 44 02 00 05 DF EE 6B 08 35 34 30 30 30 31 38 35 DF EE 67 03 00 00 00 DF EE 34 06 00 42 94 96 72 94 DF EE 35 03 01 27 01 DF EE 7E 01 00 DF EE 37 01 03 DF EE 1C 01 03 DF EF 29 02 03 E8 DF EE 38 01 00 DF EE 39 01 00 DF EE 63 01 00 DF EE 64 01 00 DF 65 01 00 DF 66 01 01 9F 53 01 52", 10000),
    "Start passs through": ("IDG", "2C 01 01", 10000),
    "Stop Pass Through": ("IDG", "2C 01 00", 10000),
    "Ping": ("IDG", "18 01", 10000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()
check_point = []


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


def inputbox(prompt, title="", default=""):
    # Ask the operator to type a value
    if title.strip().upper().startswith("ENTER (Y / Y / N / N)"):
        return "Y" if DL.ShowMessageBox("", prompt, 0) == 1 else "N"
    try:
        import clr
        clr.AddReference("Microsoft.VisualBasic")
        from Microsoft.VisualBasic import Interaction
        return Interaction.InputBox(prompt, title, default, -1, -1)
    except Exception as e:
        warn("InputBox not available (" + str(e) + "), default value used: " + default)
        return default


def PrintMyResult(result):
    check_point.append(result)
    if result and errCnt == 0:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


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
confirm = ""
prompt = ""
prompt2 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ASW011")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    prompt2 = "%sCheck to see if an amount gets displayed on the screen." % prompt2
    result = message(prompt2, "Advanced PassThrough")
    log("--- Set paramater default")
    send(" Set paramater default")
    result = wait("Set Default Response", 10000)

if result:
    log("--- Load hypercom configuration")

    if readerType == "GR" or readerType == "NEO1":
        send(" Load hypercom configuration")

    if readerType == "NEO2":
        send(" Load hypercom configuration (NEO2)")
    result = wait("Load Config", 10000)

if result:
    log("--- Start passs through")
    send(" Start passs through")
    result = wait("PT Response", 10000)

if result:
    log("--- Stop Pass Through")
    send(" Stop Pass Through")
    result = wait("PT Response", 10000)

if result:
    prompt = "%sDid you see an Amount?" % prompt
    confirm = inputbox(prompt, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "n" or confirm == "N" else 0

if result:
    pause(200)
    log("--- Ping")
    send(" Ping")
    result = wait("Ping Response", 10000)

if result:
    log("--- Set paramater default")
    send(" Set paramater default")
    result = wait("Set Default Response", 10000)
PrintMyResult(result)
summary()
