# VL010
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Positive Response": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 00 FB AA",
    "Error Response": "56 69 56 4F 74 65 63 68 32 00 F0 02 00 00 95 CA",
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


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def ask_yn(text):
    # OK = "Y", Cancel = "N"
    return "Y" if DL.ShowMessageBox("", text, 0) == 1 else "N"


def matches(reply, pattern):
    return pattern in reply


# =====================================================================
#  Converted from VL010.pts
# =====================================================================
result = 1
confirm = ""
MyInput = 0
prompt = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VL010")
try:
    log("****LED status for this case: ")
    log("01--REPEAT-----------------------------")
    log("80--Left blue LED ON         (5.34 sec)")
    log("C0--Left+Center blue LED ON  (5.34 sec)")
    log("E0--3 blue LED ON            (5.34 sec)")
    log("60--Center+Right blue LED ON (5.34 sec)")
    log("20--Right blue LED ON        (5.34 sec)")
    log("F0--3 blue+Yellow LED ON     (6.39 sec)   * VP6300 yellow LED should be off status!")
    pause(2000)
    MyInput = yes_no("Are you testing a Vend reader? After tapped YES, watch for the BLUE LED Light to turn on", "Test Step")
    if MyInput == YES:
        log("--- F0-F7: Enable Blue LED Sequence")
        send("Set LED Pattern 2 REPEAT")
        wait("Positive Response", 0)
        log("User selected 'Yes'")
        pause(1000)
        if result:
            prompt = prompt + "Did the BLUE LED Turn On repeatedly & slowly"
            confirm = ask_yn(prompt)
            result = (confirm == "y" or confirm == "Y")
    elif MyInput == NO:
        log("--- F0-F7: Enable Blue LED Sequence")
        send("Set LED Pattern 2 REPEAT")
        result = wait("Error Response", 5000)
        log("User selected 'No'")
        pause(1000)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
