# EGN33: converted from EGN33.pts
# The commands and their timeouts are in EGN33.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in EGN33.txt
TIDS = {
    "04-F0": "04-F0",
    "c7-36 00": "c7-36 00",
    "c7-36 01": "c7-36 01",
    "c7-36 02": "c7-36 02",
    "c7-36 03": "c7-36 03",
    "c7-37": "c7-37",
    "Erase All Key (83-00)": "Erase All Key (83-00)",
    "Load Plaintext Key - command 1 (80-00)": "Load Plaintext Key - command 1 (80-00)",
    "Load Plaintext Key - command 2  (80-00)": "Load Plaintext Key - command 2 (80-00)",
    "Load Encrypted KPK (80-01)": "Load Encrypted KPK (80-01)",
    "Enter DUKPT Key (81-00)": "Enter DUKPT Key (81-00)",
}
# Expected replies
RX = {
    "Erase All Key (83-00)": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00",
    "80 00": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00",
    "81 00": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "c7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
}
YES = 6
NO = 7
# Commands and timeouts (same as in EGN33.txt), used if SendCommand fails
TID_COMMANDS = {
    "04-F0": ("IDG", "04 F0", 2000),
    "c7-36 00": ("IDG", "C7 36 00", 5000),
    "c7-36 01": ("IDG", "C7 36 01", 5000),
    "c7-36 02": ("IDG", "C7 36 02", 5000),
    "c7-36 03": ("IDG", "C7 36 03", 5000),
    "c7-37": ("IDG", "C7 37", 5000),
    "Erase All Key (83-00)": ("IDG", "83 00", 2000),
    "Load Plaintext Key - command 1 (80-00)": ("IDG", "80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext Key - command 2 (80-00)": ("IDG", "80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Encrypted KPK (80-01)": ("IDG", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", 2000),
    "Enter DUKPT Key (81-00)": ("IDG", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", 2000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()
check_point = []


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


def PrintMyResult(result):
    check_point.append(result)
    if result:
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


result = 1
hwcheck = 0
i = 0
msgcheck = 0
readercheck = 0

def screencheck():
    global i, msgcheck, result
    if result:
        for i in range(0, 4):
            if result:
                log("--- c7-36 0%s" % i)
                send("c7-36 0%s" % i)

                if not i or i == 2 or i == 3:
                    result = wait("c7 00", 2000)

                if i == 1:
                    result = wait("c7 00", 1000)

                    if result == 1:
                        result = 0

                    if not result:
                        result = 1

                if result and i != 1:
                    if not i:
                        msgcheck = yes_no("Power off/ on reader, do you see 'N' on start-up screen?")

                    if i == 2:
                        msgcheck = yes_no("Power off/ on reader, do you see 'M' on start-up screen?")

                    if i == 3:
                        msgcheck = yes_no("Power off/ on reader, do you see 'E' on start-up screen?")

                    if msgcheck == NO:
                        result = 0


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN33")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
log("Preset the reader: NO data key & encryption OFF")
hwcheck = yes_no("The reader is 'Vendi'? Or the reader for USAT (NSRED) customer?")

if hwcheck == YES:
    if readerType != "NEO2":
        if result:
            log("--- 04-F0")
            send("04-F0")
            result = wait("04 00", 2000)
            pause(10000)
    else:
        readercheck = yes_no("The reader had no data key & encryption off?")

    if readerType != "NEO2" or readercheck == YES:
        screencheck()

    if readerType != "NEO2":
        if result:
            log("--- 04-F0")
            send("04-F0")
            result = wait("04 00", 2000)
            pause(10000)

        if result:
            log("--- Erase All Key (83-00)")
            send("Erase All Key (83-00)")
            result = wait("Erase All Key (83-00)", 2000)

            if result:
                log("--- Load Plaintext Key - command 1 (80-00)")
                send("Load Plaintext Key - command 1 (80-00)")
                result = wait("80 00", 2000)

            if result:
                log("--- Load Plaintext Key - command 2  (80-00)")
                send("Load Plaintext Key - command 2  (80-00)")
                result = wait("80 00", 2000)

            if result:
                log("--- Load Encrypted KPK (80-01)")
                send("Load Encrypted KPK (80-01)")
                result = wait("80 00", 2000)

            if result:
                log("--- Enter DUKPT Key (81-00)")
                send("Enter DUKPT Key (81-00)")
                result = wait("81 00", 2000)
    else:
        readercheck = yes_no("The reader had data key & encryption off?")

    if readerType != "NEO2" or readercheck == YES:
        screencheck()
else:
    log("Your reader is not suitable (for USAT_NSRED customer), please skip this case")
    result = 0
PrintMyResult(result)
summary()
