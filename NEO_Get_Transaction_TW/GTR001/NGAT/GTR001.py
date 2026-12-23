# GTR001: converted from GTR001.pts
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "Wallet Response w/ tag9f39": "56 69 56 4F 74 65 63 68 32 00 03 00 00 ?? 01 FF EE 13 39 42 36 32 37 39 32 35 37 37 34 39 31 33 32 33 34 33 5E 54 45 53 54 20 43 41 52 44 2F 56 49 56 4F 54 45 43 48 5E 31 30 31 32 38 31 33 30 30 37 32 31 30 34 33 35 30 30 30 30 FF EE 14 25 36 32 37 39 32 35 37 37 34 39 31 33 32 33 34 33 3D 31 30 31 32 38 31 33 30 30 37 32 31 30 34 33 35 30 30 30 30 9F 35 01 ?? 9F 39 01 07 FF EE 01 04 DF 30 01 00",
    "Wallet Response 2": "56 69 56 4F 74 65 63 68 32 00 03 00 00 00",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Set Parameter Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
}

YES = 6
NO = 7

replies = []         # replies of the last command


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    ok = DL.SendCommand(name)
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # Check the replies of the last command: 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    hits = [i for i, reply in enumerate(replies) if matches(reply, RX[name])]
    first = hits[0] if hits else 0
    if not DL.Check_RXResponse(first, RX[name], False) or len(hits) < count:
        DL.SetWindowText("Orange", "[" + name + "] not received")
        return 0
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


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


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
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
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


result = 1
enccheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GTR001")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Auto Poll")
    send("Auto Poll")
    result = wait("Poll Response", 10000)

if result:
    log("--- Burst Mode Off")

    if readerType != "NEO2":
        send("Burst Mode Off")

    if readerType == "NEO2":
        send("Burst Mode Off (NEO2)")
    result = wait("Set Parameter Response", 10000)

if result:
    if readerType != "NEO2":
        DL.ShowMessageBox("Advanced PassThrough", "Place ViVOwallet card on reader --> Click OK", 0)
        result = 1
    elif readerType == "NEO2":
        DL.ShowMessageBox("Advanced PassThrough", "Place CL card on reader --> Click OK", 0)
        result = 1

if result:
    enccheck = yes_no("Is reader encryption ON (w/ keys) status?")
    log("--- Get Transaction Result (03-40)")
    send("Get Transaction Result (03-40)")

    if enccheck == YES:
        result = wait("Wallet Response 2", 2000)
        result = 0 if result else 1
    else:
        if readerType != "NEO2":
            result = wait("Wallet Response w/ tag9f39", 10000)

        if readerType == "NEO2":
            result = wait("Wallet Response 2", 2000)
            result = 0 if result else 1

if result:
    pause(500)
    log("--- Get Transaction Result (03-40) 2")
    send("Get Transaction Result (03-40)")
    result = wait("Wallet Response 2", 10000)

if not result:
    fail("Final result = FAILED")
summary()
