# SL043: converted from SL043.pts
# The commands and their timeouts are in SL043.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Chang Config": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Get Index": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Poll On Demand Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
}
YES = 6
NO = 7
# Commands and timeouts (same as in SL043.txt), used if SendCommand fails
TID_COMMANDS = {
    "Chinese": ("IDG", "04 00 FF FB 01 01", 10000),
    "Chinese (NEO2)": ("IDG", "04 00 DF EE 38 01 01", 10000),
    "Visa Wave": ("IDG", "04 00 FF F8 01 02", 10000),
    "Visa Wave (NEO2)": ("IDG", "04 00 DF EE 37 01 02", 10000),
    "Visa Wave Scheme": ("IDG", "01 03 FE", 10000),
    "Poll On Demand": ("IDG", "01 01 01", 10000),
    "Index 0a": ("IDG", "01 02 0A 01 00 01", 10000),
    "Index 0b": ("IDG", "01 02 0B 01 00 01", 10000),
    "Index 0c": ("IDG", "01 02 0C 01 00 01", 10000),
    "Index 0d": ("IDG", "01 02 0D 01 00 01", 10000),
    "Index 0e": ("IDG", "01 02 0E 01 00 01", 10000),
    "Index 0f": ("IDG", "01 02 0F 01 00 01", 10000),
    "Index 10": ("IDG", "01 02 10 01 00 01", 10000),
    "Index 11": ("IDG", "01 02 11 01 00 01", 10000),
    "Index 12": ("IDG", "01 02 12 01 00 01", 10000),
    "Index 13": ("IDG", "01 02 13 01 00 01", 10000),
    "Index 14": ("IDG", "01 02 14 01 00 01", 10000),
    "Index 15": ("IDG", "01 02 15 01 00 01", 10000),
    "Index 16": ("IDG", "01 02 16 01 00 01", 5000),
    "Index 09": ("IDG", "01 02 09 01 00 01", 10000),
    "Index 08": ("IDG", "01 02 08 01 00 01", 10000),
    "Index 07": ("IDG", "01 02 07 01 00 01", 10000),
    "Index 06": ("IDG", "01 02 06 01 00 01", 10000),
    "Index 05": ("IDG", "01 02 05 01 00 01", 10000),
    "Index 04": ("IDG", "01 02 04 01 00 01", 10000),
    "Index 03": ("IDG", "01 02 03 01 00 01", 10000),
    "Index 02": ("IDG", "01 02 02 01 00 01", 10000),
    "Index 01": ("IDG", "01 02 01 01 00 01", 10000),
    "Index 00": ("IDG", "01 02 00 01 00 01", 10000),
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
confirm = ""
dut = 0
prompt = ""
prompt0 = ""
prompt1 = ""
prompt10 = ""
prompt11 = ""
prompt12 = ""
prompt13 = ""
prompt14 = ""
prompt15 = ""
prompt16 = ""
prompt17 = ""
prompt18 = ""
prompt19 = ""
prompt2 = ""
prompt20 = ""
prompt3 = ""
prompt4 = ""
prompt5 = ""
prompt6 = ""
prompt7 = ""
prompt8 = ""
prompt9 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SL043")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Chinese ")

    if readerType == "GR" or readerType == "NEO1":
        send("Chinese")

    if readerType == "NEO2":
        send("Chinese (NEO2)")
    result = wait("Chang Config", 10000)

if result:
    pause(1000)
    log("--- Visa Wave")

    if readerType == "GR" or readerType == "NEO1":
        send("Visa Wave")

    if readerType == "NEO2":
        send("Visa Wave (NEO2)")
    result = wait("Chang Config", 10000)

if result:
    dut = yes_no("Is the reader vivopay 5000?")

    if dut == YES:
        log("--- Visa Wave Scheme")
        send("Visa Wave Scheme")
        pause(3000)
        result = wait("Poll On Demand Response", 10000)

if result:
    log("--- Poll on Demand")
    send("Poll On Demand")
    result = wait("Poll On Demand Response", 10000)

if result:
    log("--- Index 00")
    send("Index 00")
    result = wait("Get Index", 10000)

if result:
    prompt = "%sCheck Character Table" % prompt
    confirm = inputbox(prompt, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 01")
    send("Index 01")
    result = wait("Get Index", 10000)

if result:
    prompt0 = "%sCheck Character Table" % prompt0
    confirm = inputbox(prompt0, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 02")
    send("Index 02")
    result = wait("Get Index", 10000)

if result:
    prompt1 = "%sCheck Character Table" % prompt1
    confirm = inputbox(prompt1, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 03")
    send("Index 03")
    result = wait("Get Index", 10000)

if result:
    prompt2 = "%sCheck Character Table" % prompt2
    confirm = inputbox(prompt2, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 04")
    send("Index 04")
    result = wait("Get Index", 10000)

if result:
    prompt3 = "%sCheck Character Table" % prompt3
    confirm = inputbox(prompt3, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 05")
    send("Index 05")
    result = wait("Get Index", 10000)

if result:
    prompt4 = "%sCheck Character Table" % prompt4
    confirm = inputbox(prompt4, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 06")
    send("Index 06")
    result = wait("Get Index", 10000)

if result:
    prompt5 = "%sCheck Character Table" % prompt5
    confirm = inputbox(prompt5, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 07")
    send("Index 07")
    result = wait("Get Index", 10000)

if result:
    prompt6 = "%sCheck Character Table" % prompt6
    confirm = inputbox(prompt6, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 08")
    send("Index 08")
    result = wait("Get Index", 10000)

if result:
    prompt7 = "%sCheck Character Table" % prompt7
    confirm = inputbox(prompt7, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 09")
    send("Index 09")
    result = wait("Get Index", 10000)

if result:
    prompt8 = "%sCheck Character Table" % prompt8
    confirm = inputbox(prompt8, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 0a")
    send("Index 0a")
    result = wait("Get Index", 10000)

if result:
    prompt9 = "%sCheck Character Table" % prompt9
    confirm = inputbox(prompt9, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 0b")
    send("Index 0b")
    result = wait("Get Index", 10000)

if result:
    prompt10 = "%sCheck Character Table" % prompt10
    confirm = inputbox(prompt10, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 0c")
    send("Index 0c")
    result = wait("Get Index", 10000)

if result:
    prompt11 = "%sCheck Character Table" % prompt11
    confirm = inputbox(prompt11, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 0d")
    send("Index 0d")
    result = wait("Get Index", 10000)

if result:
    prompt12 = "%sCheck Character Table" % prompt12
    confirm = inputbox(prompt12, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 0e")
    send("Index 0e")
    result = wait("Get Index", 10000)

if result:
    prompt13 = "%sCheck Character Table" % prompt13
    confirm = inputbox(prompt13, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 0f")
    send("Index 0f")
    result = wait("Get Index", 10000)

if result:
    prompt14 = "%sCheck Character Table" % prompt14
    confirm = inputbox(prompt14, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 10")
    send("Index 10")
    result = wait("Get Index", 10000)

if result:
    prompt15 = "%sCheck Character Table" % prompt15
    confirm = inputbox(prompt15, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 11")
    send("Index 11")
    result = wait("Get Index", 10000)

if result:
    prompt16 = "%sCheck Character Table" % prompt16
    confirm = inputbox(prompt16, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 12")
    send("Index 12")
    result = wait("Get Index", 10000)

if result:
    prompt17 = "%sCheck Character Table" % prompt17
    confirm = inputbox(prompt17, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 13")
    send("Index 13")
    result = wait("Get Index", 10000)

if result:
    prompt18 = "%sCheck Character Table" % prompt18
    confirm = inputbox(prompt18, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 14")
    send("Index 14")
    result = wait("Get Index", 10000)

if result:
    prompt19 = "%sCheck Character Table" % prompt19
    confirm = inputbox(prompt19, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- Index 15")
    send("Index 15")
    result = wait("Get Index", 10000)

if result:
    prompt20 = "%sCheck Character Table" % prompt20
    confirm = inputbox(prompt20, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0
PrintMyResult(result)
summary()
