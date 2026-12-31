# EGN10: converted from EGN10.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "c7 00 -- TDES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00",
    "81-02 resp ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 0C FF FF 00 FF FF 00 FF FF FF FF FF FF",
    "c7-37 resp -- 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00",
    "C7 A3 = 00 00 00 00 00 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 00 00 00 00 00 00",
    "C7 A3 = 01 02 00 00 00 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 01 02 00 00 00 00",
}

YES = 6
NO = 7

# Commands and timeouts (same as in EGN10.txt), used if SendCommand fails
TID_COMMANDS = {
    "Erase All Key (83-00)": ("IDG", "83 00", 5000),
    "04-F0": ("IDG", "04 F0", 2000),
    "Get account DUKPT encryption type (C7-33)": ("IDG", "C7 33", 1200),
    "Get Data Encryption (C7-37)": ("IDG", "C7 37", 1200),
    "Get Admin Key Status - (C7-2F)": ("IDG", "C7 2F", 5000),
    "Check DUKPT Key Type (81-02)": ("IDG", "81 02", 5000),
    "C7-A3 (KeySlot 00)": ("IDG", "C7 A3 01 00", 1200),
}

replies = []         # replies of the last command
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


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    return pattern in reply


result = 1
i = 0
keycheck = 0
keytypecheck = 0
readercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN10")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
keycheck = yes_no("Is this SRED project?")

if readerType != "NEO2":
    if result:
        log("--- 04-F0")
        send("04-F0")
        result = wait("04-xx ok resp", 2000)
        pause(15000)
else:
    readercheck = yes_no("Is reader default setting?")

    if keycheck == YES:
        keytypecheck = inputbox("Reader default had data key...TDES or AES type?\r\n1) TDES\r\n2) AES", "0", "1")
    else:
        keytypecheck = "1"

if readercheck == YES or readerType != "NEO2":
    if readerType != "NEO2":
        if result:
            log("--- Check DUKPT Key Type (81-02)")
            send("Check DUKPT Key Type (81-02)")
            result = wait("81-02 resp ok", 5000)

    if keycheck == NO:
        if result:
            log("--- Get account DUKPT encryption type (C7-33) *** %s" % readerType)
            send("Get account DUKPT encryption type (C7-33)")
            result = wait("c7 00 -- TDES", 1200)

            if not result:
                log("--- C7-A3 (KeySlot 00) *** %s" % readerType)
                send("C7-A3 (KeySlot 00)")
                result = wait("C7 A3 = 00 00 00 00 00 00", 1200)

        if result:
            log("--- Get Data Encryption (C7-37)")
            send("Get Data Encryption (C7-37)")
            result = wait("c7-37 resp -- 00", 1200)
    else:
        if result:
            log("--- C7-A3 (KeySlot 00)")
            send("C7-A3 (KeySlot 00)")

            if keytypecheck == "1":
                result = wait("C7 A3 = 00 00 00 00 00 00", 1200)

            if keytypecheck == "2":
                result = wait("C7 A3 = 01 02 00 00 00 00", 1200)
else:
    log("***** Please reset reader to default (encryption off or no key, etc.) first.....")
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
