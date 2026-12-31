# EGN31: converted from EGN31.pts
# The commands and their timeouts are in EGN31.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "83-00 ok resp": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "c7-36 resp ok": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "81 00": "56 69 56 4F 74 65 63 68 32 00 81 00 00 0C FF FF 00 FF FF 00 FF FF FF FF FF FF 55 7A",
}
YES = 6
NO = 7
# Commands and timeouts (same as in EGN31.txt), used if SendCommand fails
COMMANDS = {
    "Erase All Key (83-00)": ("83 00", 2000),
    "81-02": ("81 02", 2000),
    "04-F0": ("04 F0", 2000),
    "C7-36 -- 00": ("C7 36 00", 1000),
    "C7-36 -- 01": ("C7 36 01", 1000),
    "C7-36 -- 02": ("C7 36 02", 1000),
    "C7-36 -- 03": ("C7 36 03", 1000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
timeout_ms = 0       # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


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


def poll(ms):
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


def send(name, always=False):
    # Send a command of the .txt file and keep its replies for wait().
    # always=True: also after Stop (commands that restore the reader)
    global sent_at, paused_ms, timeout_ms
    del replies[:]
    if DL.bIsStopRun and not always:
        return
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    body, timeout_ms = COMMANDS.get(name, ("", 0))
    paused_ms = 0
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
        # NGAT can reconnect the reader first: count from the moment the command was really sent
        spent = DL.nSpentTime if ok else timeout_ms
        sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - spent)
    except Exception as e:
        if not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", body, timeout_ms, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - sent_at < timeout_ms
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def read_replies():
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        replies.append(" ".join(reply.upper().split()))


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


def only_messages():
    # True = no answer yet, only display messages (61-01) or "insert/swipe" notices (02-63)
    for reply in replies:
        if reply[30:35] not in ("61 01", "02 63"):
            return False
    return True


def wait(name, limit_ms):
    # 1 = expected reply received, 0 = not.
    # limit_ms (Docklight limit) counts from the command, plus the pauses of the script.
    # A display message (61-01) can come before the answer: keep listening for it.
    while not [1 for reply in replies if reply[30:35] != "61 01" and matches(reply, RX[name])]:
        end = sent_at + paused_ms + limit_ms
        if only_messages():
            end = max(end, sent_at + timeout_ms)
        left = end - watch.Elapsed.TotalMilliseconds
        if left <= 0 or DL.bIsStopRun:
            DL.SetWindowText("Orange", "[" + name + "] not received")
            return 0
        reply = poll(max(1, int(min(100, left))))
        if reply:
            replies.append(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def invert(result):
    # Used when a reply must NOT arrive: received = fail
    return 0 if result or DL.bIsStopRun else 1


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
countf = 0
i = 0
r = []
readercheck = 0
r = [0] * 6

def countfail():
    global countf, i
    for i in range(0, 6):
        if not r[i]:
            countf = countf + 1


def eraseflash():
    global result
    if result:
        log("--- 04-F0")
        send("04-F0")
        result = wait("04-xx ok resp", 2000)
        pause(15000)


def enableenc0():
    global result
    if result:
        log("--- C7-36 -- 00")
        send("C7-36 -- 00")
        result = wait("c7-36 resp ok", 1000)
        pause(300)


def enableenc0NOK():
    global result
    if result:
        log("--- C7-36 -- 00")
        send("C7-36 -- 00")
        result = wait("c7-36 resp ok", 1000)
        result = invert(result)


def enableenc1():
    global result
    if result:
        log("--- C7-36 -- 01")
        send("C7-36 -- 01")
        result = wait("c7-36 resp ok", 1000)
        result = invert(result)


def enableenc2():
    global result
    if result:
        log("--- C7-36 -- 02")
        send("C7-36 -- 02")
        result = wait("c7-36 resp ok", 1000)


def enableenc2NOK():
    global result
    if result:
        log("--- C7-36 -- 02")
        send("C7-36 -- 02")
        result = wait("c7-36 resp ok", 1000)
        result = invert(result)


def enableenc3():
    global result
    if result:
        log("--- C7-36 -- 03 *** %s" % readerType)
        send("C7-36 -- 03")
        result = wait("c7-36 resp ok", 1000)
        pause(300)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN31")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if readerType != "NEO2":
    if result:
        log("--- Erase All Key (83-00)")
        send("Erase All Key (83-00)")
        result = wait("83-00 ok resp", 2000)
        pause(300)

    if result:
        log("--- Check DUKPT Key  Type (81-02)")
        send("81-02")
        result = wait("81 00", 2000)
        pause(300)
else:
    readercheck = yes_no("Is reader DEFAULT encryption off?")

if readerType != "NEO2":
    eraseflash()
    enableenc1()
    enableenc0()
    enableenc2()
    enableenc3()
    enableenc2NOK()
    enableenc3()
    eraseflash()
    enableenc1()
    enableenc0()
    enableenc3()
    enableenc2NOK()
    enableenc3()
elif readercheck == YES:
    enableenc0()
    enableenc1()
    enableenc2()
    enableenc3()
    enableenc0NOK()
    enableenc2NOK()
    enableenc3()
elif readercheck == NO:
    enableenc0NOK()
    enableenc1()
    enableenc2NOK()
    enableenc3()

if not result:
    fail("Final result = FAILED")
summary()
