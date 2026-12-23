# ASW011: converted from ASW011.pts
import re
import time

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
replies = []         # replies of the last command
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
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    if DL.SendCommand(TIDS[key]):
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))
    else:
        DL.SetWindowText("Orange", "[" + key + "] no response")


def wait(name, limit_ms, count=1):
    # Check the replies of the last send(): 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    pattern = RX[name]
    hits = [i for i in range(len(replies)) if matches(replies[i], pattern)]
    first = hits[0] if hits else 0
    if DL.Check_RXResponse(first, pattern, False) and len(hits) >= count:
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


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
