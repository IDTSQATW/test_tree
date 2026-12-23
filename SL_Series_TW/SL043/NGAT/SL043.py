# SL043: converted from SL043.pts
# The commands and their timeouts are in SL043.txt.
import re
import time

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
replies = []         # replies of the last command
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


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    if DL.SendCommand(tid):
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))
    else:
        DL.SetWindowText("Orange", "[" + tid + "] no response")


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
    # Check the replies of the last send(): 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    pattern = RX[name]
    hits = [i for i in range(len(replies)) if matches(replies[i], pattern)]
    first = hits[0] if hits else 0
    if DL.Check_RXResponse(first, pattern, False) and len(hits) >= count:
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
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
