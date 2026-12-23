# ST107-3: converted from ST107-3.pts
# The commands and their timeouts are in ST107-3.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04-00 resp 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "03-05 resp (disable)": "FF E4 01 8E 9F 06 09 A0 00 00 04 76 D0 00 01 11 FF E1 01 01 FF E5 01 10 FF E2 01 17 FF E6 01 80",
    "03-05 resp (disable) (NEO2)": "DF EE 2D 01 8E 9F 06 09 A0 00 00 04 76 D0 00 01 11 DF EE 4B 01 ?? DF EE 2E 01 10 DF EE 53 01 04 DF EE 4C 01 17 ** ** ** ** ** DF EE 2F 01 80",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
}
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST107-3")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- 04-09")
    send("04-09")
    result = wait("04-00 resp 00", 15000)
    pause(1000)

if result:
    log("--- 04-03 set group 8E config (case 0.1)")

    if readerType != "NEO2":
        send("04-03 set group 8E config (case 0.1)")
    else:
        send("04-03 set group 8E config (case 0.1) (NEO2)")
    result = wait("04-00 resp 00", 3000)
    pause(500)

if result:
    log("--- 04-04 delete SmartTap AID")
    send("04-04 delete SmartTap AID")
    result = wait("04-00 resp 00", 3000)
    pause(500)

if result:
    log("--- 03-05-----Get all AIDs")
    send("03-05-----Get all AIDs")
    pause(500)

    if readerType != "NEO2":
        result = wait("03-05 resp (disable)", 3000)
    else:
        result = wait("03-05 resp (disable) (NEO2)", 3000)

if result:
    message("Click OK -> Tap CL card")
    log("--- 02-40 Get VAS AND Payment")
    send("02-40 Get VAS AND Payment")
    result = wait("02 23", 10000)
    pause(1000)

if result:
    message("Click OK -> Tap CL card")
    log("--- 02-40 Get VAS OR Payment")
    send("02-40 Get VAS OR Payment")
    result = wait("02 23", 10000)
    pause(1000)

if result:
    message("Click OK -> Tap CL card")
    log("--- 02-40 Payment Only")
    send("02-40 Payment Only")
    result = wait("02 23", 10000)
    pause(1000)

if readerType == "NEO2":
    log("--- 04-02 enable SmartTap AID (NEO2)")
    send("04-02 enable SmartTap AID (NEO2)")
    pause(500)

if not result:
    fail("Final result = FAILED")
summary()
