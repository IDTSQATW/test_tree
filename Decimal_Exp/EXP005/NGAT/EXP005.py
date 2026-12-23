# EXP005

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Config Change": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Activate Response": "56 69 56 4F 74 65 63 68 32 00 02 00",
}

replies = []         # replies of the last command
check_point = 0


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


def ask_yn(text):
    # OK = "Y", Cancel = "N"
    return "Y" if DL.ShowMessageBox("", text, 0) == 1 else "N"


def matches(reply, pattern):
    return pattern in reply


# =====================================================================
#  Converted from EXP005.pts
# =====================================================================
result = 1
confirm1 = ""
prompt1 = ""
prompt2 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EXP005")
try:
    if result:
        log("--- Decimal 2")
        send("Decimal 2")
        result = wait("Config Change", 10000)
    if result:
        log("--- 10 00 Cents")
        send("10 00 Cents")
        result = wait("Config Change", 10000)
    if result:
        log("--- Terminal Currency Code Pounds")
        send("Terminal Currency Code Pounds")
        result = wait("Config Change", 10000)
    if result:
        log("--- Transaction Country Code Pounds")
        send("Transaction Country Code Pounds")
        result = wait("Config Change", 10000)
    if result:
        prompt2 = prompt2 + "Verify that \xa310.00 is displayed. Present ViVOwallet card after verification.  When ready click on OK"
        DL.ShowMessageBox("Advanced PassThrough", prompt2, 0)
        result = 1
    if result:
        log("--- Activate Transaction")
        send("Activate Transaction")
        result = wait("Activate Response", 10000)
    if result:
        prompt1 = prompt1 + "Did you see \xa310.00 on the display"
        confirm1 = ask_yn(prompt1)
        result = (confirm1 == "y" or confirm1 == "Y")
        PrintMyResult(result)
    PrintMyResult(result)
except SystemExit:
    pass
summary()
