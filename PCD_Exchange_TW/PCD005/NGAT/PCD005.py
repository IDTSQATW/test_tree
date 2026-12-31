# PCD005: converted from PCD005.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "Poll For Token MPS001 4 byte UID": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 03 D3 AC 5A E3 2D 39",
    "Poll For Token MPS001 4 byte UID-mindy": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 03 7E BD BA E5",
    "Auth Sector Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 00 00 00 00 00 14 F0",
    "1st Invalid Read Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 06 ?? 00 00 00 ?? 04",
    "1st Invalid Read Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 06 ?? 00 00 00 ?? 04",
    "2nd Invalid Read Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 ?? 00 00 00 00",
    "2nd Invalid Read Response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 2C 08 00 05 ?? 00 00 00 00",
    "Start Pass Through Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Turn On Attenna response": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
}

# Commands and timeouts (same as in PCD005.txt), used if SendCommand fails
TID_COMMANDS = {
    "Start PT Mode": ("IDG", "2C 01 01", 10000),
    "Turn On Antenna": ("IDG", "28 01 01", 10000),
    "Set Msg LED Buzzer Present": ("IDG", "01 02 01 00 00 01", 5000),
    "Poll For Token": ("IDG", "2C 02 00 C8", 10000),
    "Auth Sector 0": ("IDG", "2C 06 03 01 FF FF FF FF FF FF", 5000),
    "Auth Sector 1": ("IDG", "2C 06 07 01 FF FF FF FF FF FF", 5000),
    "Read Block 0, Mf std": ("IDG", "2C 07 31 00", 5000),
    "Read Block 4, Mf std": ("IDG", "2C 07 31 04", 5000),
    "Read Block 0 - 3, Mf std": ("IDG", "2C 07 33 00", 5000),
    "Read Block 0 - 15, Mf std, blank card": ("IDG", "2C 07 3F 00", 5000),
    "Read Blocks 45689ACDE, Mf std, blank card": ("IDG", "2C 07 39 04", 5000),
    "Write Block 4 w/44's": ("IDG", "2C 08 31 04 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44", 5000),
    "Write Block 4 w/ 00's": ("IDG", "2C 08 31 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "MIFARE PCD SINGLE CMD": ("IDG", "2C 02 00 C8", 5000),
    "PCD Load Key 0F0F0F0F": ("IDG", "2C 04 19 00 00 29 68 01 0F 0F 0F 0F 0F 0F 0F 0F 0F 0F 0F 0F 0F", 10000),
    "PCD Auth Sector 0 - add card snr": ("IDG", "2C 04 0C 00 00 29 68 01 0F 60 07 D3 AC 5A E3", 5000),
    "PCD Auth Sector 1 - add card snr": ("IDG", "2C 04 0C 00 00 29 68 01 0F 60 07 D3 AC 5A E3", 10000),
    "PCD Auth Sector 1 - add card snr-mindy": ("IDG", "2C 04 0C 00 00 29 68 01 0F 60 07 7E BD BA E5", 10000),
    "PCD Auth Sector 1 - add card snr-mindy2": ("IDG", "2C 04 0C 00 00 29 68 01 0F 60 07 BE 0F 4A 7E", 5000),
    "PCD Read Block 0": ("IDG", "2C 04 1E 00 00 29 68 01 0F 30 00", 1000),
    "PCD Read Block 1": ("IDG", "2C 04 1E 00 00 29 68 01 0F 30 01", 1000),
    "PCD Read Block 2": ("IDG", "2C 04 1E 00 00 29 68 01 0F 30 00", 1000),
    "PCD Read Block 3": ("IDG", "2C 04 1E 00 00 29 68 01 0F 30 03", 1000),
    "PCD Read Block 4": ("IDG", "2C 04 1E 00 00 29 68 01 0F 30 04", 5000),
    "PCD Read Block 5": ("IDG", "2C 04 1E 00 00 29 68 01 0F 30 05", 5000),
    "PCD Read Block 6": ("IDG", "2C 04 1E 00 00 29 68 01 0F 30 06", 5000),
    "PCD Read Block 7": ("IDG", "2C 04 1E 00 00 29 68 01 0F 30 07", 5000),
    "PCD Write Block 4": ("IDG", "2C 04 1E 00 00 29 68 01 07 A0 04", 5000),
    "PCD Write Block 5": ("IDG", "2C 04 1E 00 00 29 68 01 07 A0 05", 5000),
    "PCD Write Block 6": ("IDG", "2C 04 1E 00 00 29 68 01 07 A0 06", 5000),
    "PCD Write Data - 00's": ("IDG", "2C 04 1E 00 00 29 68 01 07 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 5000),
    "PCD Write Data - 44's": ("IDG", "2C 04 1E 00 00 29 68 01 07 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44 44", 5000),
    "PCD Write Data - 55's": ("IDG", "2C 04 1E 00 00 29 68 01 07 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55 55", 5000),
    "MISC COMMANDS": ("IDG", "2C 02 00 C8", 5000),
    "Flash LED": ("IDG", "0A 02 FF 01", 5000),
    "Buzzer Short Non-Blocking": ("IDG", "0B 01 01", 5000),
    "Turn Off Antenna": ("IDG", "28 01 00", 5000),
    "Set Msg LED Buzzer Welcome": ("IDG", "01 02 00 00 FF 00", 5000),
    "Stop Passthru": ("IDG", "2C 01 00", 5000),
    "Turn Off LED": ("IDG", "0A 02 FF 00", 5000),
    "Set Msg LED Buzzer Thank You": ("IDG", "01 02 04 01 FF 02", 5000),
    "Halt Card": ("IDG", "2C 09 01", 5000),
    "Beep Buzzer": ("IDG", "0B 02 01", 5000),
    "Auto Poll": ("IDG", "01 01 00", 5000),
    "Poll On Demand": ("IDG", "01 01 01", 5000),
    "Get EMV Params": ("IDG", "03 02", 5000),
    "Raw 2C 01 00": ("IDG", "2C 01 00", 5000),
}

replies = []         # replies of the last command
times = []           # response time of each reply, in ms
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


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
    del times[:]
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


def add_reply(reply, elapsed):
    # A display message (61-01) is not the answer to a command
    if reply[30:35] != "61 01":
        replies.append(reply)
        times.append(elapsed)


def read_replies(elapsed):
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_reply(" ".join(reply.upper().split()), elapsed)


def listen_for_answer():
    # Only display messages so far: the answer of the reader comes after them
    while not replies and not DL.bIsStopRun:
        if watch.Elapsed.TotalMilliseconds - sent_at >= reply_timeout_ms:
            break
        reply = read_frame(100)
        if reply:
            add_reply(reply, watch.Elapsed.TotalMilliseconds - sent_at)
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
    # plus the pauses of the script. A reply that takes longer is a failure.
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
            add_reply(reply, watch.Elapsed.TotalMilliseconds - sent_at)
        else:
            time.sleep(0.01)
    spent_ms = times[hits[count - 1]]
    if spent_ms > limit_ms:
        DL.SetWindowText("Red", "[%s] received in %d ms, limit %d ms => too slow" % (name, spent_ms, limit_ms))
        return 0
    DL.SetWindowText("Green", "[%s] received in %d ms (limit %d ms)" % (name, spent_ms, limit_ms))
    return 1


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def inputbox(prompt, title="", default=""):
    # Ask the operator to type a value
    import clr
    clr.AddReference("Microsoft.VisualBasic")
    from Microsoft.VisualBasic import Interaction
    return Interaction.InputBox(prompt, title, default, -1, -1)


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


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


def matches(reply, pattern):
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


result = 1
cardowner = ""
prompt1 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PCD005")
result = 1
cardowner = inputbox("Which card do u want to test?\r\n1) UID = D3 AC 5A E3\r\n2) UID = 7E BD BA E5", "0")
send("Raw 2C 01 00")
pause(500)

if result:
    prompt1 = "%sPlace MPS001 Card onto reader. When Ready Click OK" % prompt1
    DL.ShowMessageBox("PAL Tests", prompt1, 0)
    result = 1

if result:
    pause(400)
    log("--- Start PT Mode")
    send("Start PT Mode")
    result = wait("Start Pass Through Response", 10000)

if result:
    pause(400)
    log("---Turn On Antenna")
    send("Turn On Antenna")
    result = wait("Turn On Attenna response", 10000)

if result:
    pause(400)
    log("---Poll For Token")
    send("Poll For Token")

    if cardowner == "1":
        result = wait("Poll For Token MPS001 4 byte UID", 10000)

    if cardowner == "2":
        result = wait("Poll For Token MPS001 4 byte UID-mindy", 10000)

if result:
    pause(400)
    log("--- PCD Load Key 0F0F0F0F")
    send("PCD Load Key 0F0F0F0F")
    result = wait("Auth Sector Response", 10000)

if result:
    pause(400)
    log("--- PCD Auth Sector 1 - add card snr")

    if cardowner == "1":
        send("PCD Auth Sector 1 - add card snr")

    if cardowner == "2":
        send("PCD Auth Sector 1 - add card snr-mindy")
    result = wait("Auth Sector Response", 10000)

if result:
    pause(400)
    log("--- PCD Read Block 0")
    send("PCD Read Block 0")
    result = wait("1st Invalid Read Response", 1000)

    if not result:
        result = wait("1st Invalid Read Response (NEO2)", 1000)

if result:
    pause(1000)
    log("--- PCD Read Block 1")
    send("PCD Read Block 1")
    result = wait("2nd Invalid Read Response", 1000)

    if not result:
        result = wait("2nd Invalid Read Response (NEO2)", 1000)

if result:
    pause(500)
    log("--- PCD Read Block 2")
    send("PCD Read Block 2")
    result = wait("2nd Invalid Read Response", 1000)

    if not result:
        result = wait("2nd Invalid Read Response (NEO2)", 1000)

if result:
    pause(500)
    log("--- PCD Read Block 3")
    send("PCD Read Block 3")
    result = wait("2nd Invalid Read Response", 1000)

    if not result:
        result = wait("2nd Invalid Read Response (NEO2)", 1000)
send("Raw 2C 01 00")
pause(500)
PrintMyResult(result)
summary()
