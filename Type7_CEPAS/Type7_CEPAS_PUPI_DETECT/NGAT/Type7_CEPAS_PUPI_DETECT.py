# Type7_CEPAS_PUPI_DETECT
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Type 7 Card Read (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 07",
    "No Card Read (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 01 00 7B 8C",
    "PT Command (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "CEPAS Card Read (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 05 02",
}

YES = 6
NO = 7

replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
check_point = 0
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms
    del replies[:]
    start = watch.Elapsed.TotalMilliseconds
    ok = DL.SendCommand(name)
    spent_ms = watch.Elapsed.TotalMilliseconds - start
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # Check the replies of the last command: 1 = expected reply received, 0 = not.
    # A reply that takes longer than limit_ms is a failure.
    hits = [i for i, reply in enumerate(replies) if matches(reply, RX[name])]
    first = hits[0] if hits else 0
    if not DL.Check_RXResponse(first, RX[name], False) or len(hits) < count:
        DL.SetWindowText("Orange", "[" + name + "] not received")
        return 0
    if limit_ms is None:
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    if spent_ms > limit_ms:
        DL.SetWindowText("Red", "[%s] received in %d ms, limit %d ms => too slow" % (name, spent_ms, limit_ms))
        return 0
    DL.SetWindowText("Green", "[%s] received in %d ms (limit %d ms)" % (name, spent_ms, limit_ms))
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
    global check_point
    check_point += 1
    if result:
        log("Result = PASSED (check point %d)" % check_point)
    else:
        fail("Result = FAILED (check point %d)" % check_point)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def matches(reply, pattern):
    return pattern in reply


# =====================================================================
#  Converted from Type7_CEPAS_PUPI_DETECT.pts
# =====================================================================
result = 1
ButtonResult = 0
P4T = []

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: Type7_CEPAS_PUPI_DETECT")
try:
    P4T = [0] * 6
    P4T[1] = "Std P4T"
    P4T[2] = "E P4T 00"
    P4T[3] = "E P4T 01"
    P4T[4] = "E P4T 02"
    P4T[5] = "E P4T 03"
    log("----- PT START ---")
    send("PT START")
    wait("PT Command (OK)", None)
    log("----- Type 7 on Standard P4T ---")
    DL.ShowMessageBox("Standard Poll for Token", "Press OK, then Tap the Type 7 card", 0)
    send("Std P4T")
    result = wait("Type 7 Card Read (OK)", 20000)
    PrintMyResult(result)
    log("--------------------------------")
    log("----- CEPAS on Standard P4T ----")
    DL.ShowMessageBox("Standard Poll for Token", "Press OK, then Tap the CEPAS card", 0)
    send("Std P4T")
    result = wait("No Card Read (OK)", 20000)
    PrintMyResult(result)
    log("--------------------------------")
    log("----- Type 7 on Enhanced P4T 00 ---")
    DL.ShowMessageBox("Enhanced Poll for Token - 00", "Press OK, then Tap the Type 7 card", 0)
    send("E P4T 00")
    result = wait("Type 7 Card Read (OK)", 20000)
    PrintMyResult(result)
    log("--------------------------------")
    log("----- CEPAS on Enhanced P4T 00 ----")
    DL.ShowMessageBox("Enhanced Poll for Token - 00", "Press OK, then Tap the CEPAS card", 0)
    send("E P4T 00")
    result = wait("No Card Read (OK)", 20000)
    PrintMyResult(result)
    log("--------------------------------")
    log("----- Type 7 on Enhanced P4T 01 ---")
    DL.ShowMessageBox("Enhanced Poll for Token - 01", "Press OK, then Tap the Type 7 card", 0)
    send("E P4T 01")
    result = wait("Type 7 Card Read (OK)", 20000)
    PrintMyResult(result)
    log("--------------------------------")
    log("----- CEPAS on Enhanced P4T 01 ----")
    DL.ShowMessageBox("Enhanced Poll for Token - 01", "Press OK, then Tap the CEPAS card", 0)
    send("E P4T 01")
    result = wait("No Card Read (OK)", 20000)
    PrintMyResult(result)
    log("--------------------------------")
    log("----- Type 7 on Enhanced P4T 02 ---")
    DL.ShowMessageBox("Enhanced Poll for Token - 02", "Press OK, then Tap the Type 7 card", 0)
    send("E P4T 02")
    result = wait("Type 7 Card Read (OK)", 20000)
    PrintMyResult(result)
    log("--------------------------------")
    log("----- CEPAS on Enhanced P4T 02 ----")
    DL.ShowMessageBox("Enhanced Poll for Token - 02", "Press OK, then Tap the CEPAS card", 0)
    send("E P4T 02")
    result = wait("CEPAS Card Read (OK)", 20000)
    PrintMyResult(result)
    log("--------------------------------")
    log("----- Type 7 on Enhanced P4T 03 ---")
    DL.ShowMessageBox("Enhanced Poll for Token - 03", "Press OK, then Tap the Type 7 card", 0)
    send("E P4T 03")
    result = wait("Type 7 Card Read (OK)", 20000)
    PrintMyResult(result)
    log("--------------------------------")
    log("----- CEPAS on Enhanced P4T 03 ----")
    DL.ShowMessageBox("Enhanced Poll for Token - 03", "Press OK, then Tap the CEPAS card", 0)
    send("E P4T 03")
    result = wait("CEPAS Card Read (OK)", 20000)
    PrintMyResult(result)
    log("--------------------------------")
    ButtonResult = yes_no("Is the 4-byte UID different between 'CEPAS on Enhanced P4T 02' and 'CEPAS on Enhanced P4T 03'? Please check in Communication window pane if it is.", "UID")
    if ButtonResult == YES:
        result = 1
    elif ButtonResult == NO:
        result = 0
    PrintMyResult(result)
    DL.ShowMessageBox("Msg", "Done", 0)
    log("----- PT STOP ----")
    send("PT STOP")
    wait("PT Command (OK)", None)
    log("--------------------------------")
except SystemExit:
    pass
summary()
