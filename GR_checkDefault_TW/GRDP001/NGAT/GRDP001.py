# GRDP001

RetOfStep = True
Result = True

# Expected replies
RX = {
    "positive 04-00 resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00",
    "Get param byte count": "56 69 56 4F 74 65 63 68 32 00 03 00 01 5E",
    "Tag 5F2A resp": "5F 2A 02 08 40",
    "Tag 5F36 resp": "5F 36 01 02",
    "Tag 9C resp": "9C 01 00",
    "Tag 9F02 resp": "9F 02 06 00 00 00 00 00 01",
    "Tag 9F03 resp": "9F 03 06 00 00 00 00 00 00",
    "Tag 9F09 resp": "9F 09 02 00 02",
    "Tag 9F15 resp": "9F 15 02 00 00",
    "Tag 9F1B resp": "9F 1B 04 00 00 17 70",
    "Tag 9F1A resp": "9F 1A 02 08 40",
    "Tag 9F33 resp": "9F 33 03 00 08 E8",
    "Tag 9F35 resp": "9F 35 01 22",
    "Tag 9F40 resp": "9F 40 05 60 00 00 30 00",
    "Tag 9F4E resp": "9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Tag 9F53 resp": "9F 53 01 00",
    "Tag 9F58 resp": "9F 58 01 03",
    "Tag 9F59 resp": "9F 59 03 DC 80 00",
    "Tag 9F5A resp": "9F 5A 01 00",
    "Tag 9F5D resp": "9F 5D 06 00 00 00 00 50 00",
    "Tag 9F5E resp": "9F 5E 02 E0 00",
    "Tag 9F5F resp": "9F 5F 06 00 00 00 00 80 00",
    "Tag 9F66 resp": "9F 66 04 80 00 40 00",
    "Tag 9F6D resp": "9F 6D 02 00 01",
    "Tag 9F7C resp": "9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Tag DF28 resp": "DF 28 03 00 08 E8",
    "Tag DF29 resp": "DF 29 03 00 68 E8",
    "Tag DF2A resp": "DF 2A 06 00 00 00 00 50 00",
    "Tag DF2B resp": "DF 2B 01 32",
    "Tag DF2C resp": "DF 2C 01 0A",
    "Tag DF51 resp": "DF 51 01 80",
    "Tag DF63 resp": "DF 63 01 00",
    "Tag DF64 resp": "DF 64 01 00",
    "Tag DF65 resp": "DF 65 01 00",
    "Tag DF66 resp": "DF 66 01 00",
    "Tag DF7C resp": "DF 7C 01 00",
    "Tag DF7D resp": "DF 7D 01 00",
    "Tag DF7E resp": "DF 7E 01 01",
    "Tag FFF0 resp": "FF F0 03 0E 00 00",
    "Tag FFF1 resp": "FF F1 06 00 00 00 01 00 00",
    "Tag FFF2 resp": "FF F2 08 30 30 30 30 30 30 30 30",
    "Tag FFF3 resp": "FF F3 02 07 FF",
    "Tag FFF4 resp": "FF F4 03 00 06 01",
    "Tag FFF5 resp": "FF F5 06 00 00 00 00 80 00",
    "Tag FFF7 resp": "FF F7 01 02",
    "Tag FFF8 resp": "FF F8 01 00",
    "Tag FFF9 resp": "FF F9 01 03",
    "Tag FFFA resp": "FF FA 02 03 E8",
    "Tag FFFB resp": "FF FB 01 00",
    "Tag FFFC resp": "FF FC 01 01",
    "Tag FFFD resp": "FF FD 05 F8 50 AC F8 00",
    "Tag FFFE resp": "FF FE 05 F8 50 AC A0 00",
    "Tag FFFF resp": "FF FF 05 00 00 00 00 00",
    "get all AIDs default byte count": "56 69 56 4F 74 65 63 68 32 00 03 00 01 54",
    "Mc AID (CL) resp": "FF E4 01 01 9F 06 07 A0 00 00 00 04 10 10 FF E2 01 03 FF E1 01 01 FF E5 01 10",
    "Star AID (CL) resp": "FF E4 01 00 9F 06 07 A0 00 00 04 17 01 01 FF E2 01 0F FF E1 01 01 FF E5 01",
    "Maestro AID (CL) resp": "FF E4 01 01 9F 06 07 A0 00 00 00 04 30 60 FF E2 01 03 FF E1 01 01 FF E5 01 10",
    "Visa AID (CL) resp": "FF E4 01 00 9F 06 07 A0 00 00 00 03 10 10 FF E2 01 06 FF E1 01 01 FF E5 01 10",
    "Electron AID (CL) resp": "FF E4 01 00 9F 06 07 A0 00 00 00 03 20 10 FF E2 01 06 FF E1 01 01 FF E5 01 10",
    "Vintr AID (CL) resp": "FF E4 01 00 9F 06 07 A0 00 00 00 03 30 10 FF E2 01 06 FF E1 01 01 FF E5 01 10",
    "Vplus AID (CL) resp": "FF E4 01 00 9F 06 07 A0 00 00 00 03 80 10 FF E2 01 06 FF E1 01 01 FF E5 01 10",
    "Speed AID (CL) resp": "FF E4 01 00 9F 06 07 A0 00 00 00 65 10 10 FF E2 01 06 FF E1 01 01 FF E5 01 10",
    "QuicPay (JCB App) resp": "FF E4 01 00 9F 06 07 A0 00 00 00 65 90 01 FF E2 01 0E FF E1 01 01 FF E5 01 08",
    "Interac resp": "FF E4 01 00 9F 06 07 A0 00 00 02 77 10 10 FF E2 01 15 FF E1 01 01 FF E5 01 10",
    "Disc AID (CL) resp": "FF E4 01 00 9F 06 07 A0 00 00 03 24 10 10 FF E2 01 0D FF E1 01 01 FF E5 01 08",
    "Amex AID (CL) resp": "FF E4 01 02 9F 06 06 A0 00 00 00 25 01 FF E1 01 01 FF E2 01 02 FF E5 01 10",
    "get all group default byte count": "56 69 56 4F 74 65 63 68 32 00 03 00 00 E9",
    "default group 0 (CL) resp": "FF E4 01 00 9C 01 00 5F 2A 02 08 40 5F 36 01 02 9F 09 02 00 02 9F 1A 02 08 40 9F 1B 04 00 00 17 70 9F 33 03 00 08 E8 9F 35 01 22 9F 40 05 60 00 00 30 00 9F 66 04 80 00 40 00 FF F1 06 00 00 00 01 00 00 FF F4 03 00 06 01 FF F5 06 00 00 00 00 80 00 FF F8 01 00 FF FB 01 00 FF FC 01 01 FF FD 05 F8 50 AC F8 00 FF FE 05 F8 50 AC A0 00 FF FF 05 00 00 00 00 00 9F 15 02 00 00 DF 28 03 00 08 E8 DF 29 03 00 68 E8 9F 6D 02 00 01 9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "default group 1 (CL) resp": "FF E4 01 01 5F 2A 02 09 01 9F 1A 02 01 58 9F 33 03 00 00 A8 FF FB 01 00",
    "default group 2 (CL) resp": "FF E4 01 02 5F 2A 02 09 01 9F 1A 02 01 58 9F 33 03 00 00 A8 FF FB 01 00",
    "default group 6 (CL) resp": "FF E4 01 06 5F 2A 02 08 26 9F 1A 02 02 50 FF F8 01 03 FF FB 01 02",
    "9A": "9A 03 14 01 01",
    "9F21": "9F 21 03 01 01",
    "DF26": "DF 26 01 01",
    "DF68": "DF 68 01 00",
    "DF6A": "DF 6A 01 01",
    "DF75": "DF 75 03 00 30 00",
    "DF7F": "DF 7F 01 00",
    "97": "97 00",
    "9C": "9C 01 00",
    "9F09": "9F 09 02 00 02",
    "9F40": "9F 40 05 60 00 00 30 00",
    "9F66": "9F 66 00",
    "9F6D": "9F 6D 02 00 01",
    "9F7C": "9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "9F1E": "9F 1E 08 30 30 30 30 30 30 30 30",
    "9F6E": "9F 6E 00",
    "DF8104": "DF 81 04 00",
    "DF8105": "DF 81 05 00",
    "DF811A": "DF 81 1A 03 9F 6A 04",
    "DF812D": "DF 81 2D 00",
    "DF8130": "DF 81 30 00",
    "DF8131": "DF 81 31 00",
    "FF69": "FF 69 00",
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
    for line in text.splitlines():
        if line.strip():
            DL.SetWindowText("Black", line)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def matches(reply, pattern):
    return pattern in reply


# =====================================================================
#  Converted from GRDP001.pts
# =====================================================================
result = 1
cbCrLf = ""
errorCounter = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GRDP001")
try:
    YES = 6
    NO = 7
    errorCounter = 0
    log("--- Set Params (04-00) on 5F2A")
    send("Set Params (04-00) on 5F2A")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 5F2A.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 5F36")
    send("Set Params (04-00) on 5F36")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 5F36.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9C")
    send("Set Params (04-00) on 9C")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9C.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F02")
    send("Set Params (04-00) on 9F02")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F02.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F03")
    send("Set Params (04-00) on 9F03")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F03.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F09")
    send("Set Params (04-00) on 9F09")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F09.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F15")
    send("Set Params (04-00) on 9F15")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F15.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F1A")
    send("Set Params (04-00) on 9F1A")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F1A.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F1B")
    send("Set Params (04-00) on 9F1B")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F1B.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F33")
    send("Set Params (04-00) on 9F33")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F33.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F35")
    send("Set Params (04-00) on 9F35")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F35.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F40")
    send("Set Params (04-00) on 9F40")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F40.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F4E")
    send("Set Params (04-00) on 9F4E")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F4E.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F53")
    send("Set Params (04-00) on 9F53")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F53.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F58")
    send("Set Params (04-00) on 9F58")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 5F58.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F59")
    send("Set Params (04-00) on 9F59")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 59F59.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F5A")
    send("Set Params (04-00) on 9F5A")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F5A.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F5D")
    send("Set Params (04-00) on 9F5D")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F5D.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F5E")
    send("Set Params (04-00) on 9F5E")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F5E.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F5F")
    send("Set Params (04-00) on 9F5F")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F5F.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F66")
    send("Set Params (04-00) on 9F66")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F66.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F6D")
    send("Set Params (04-00) on 9F6D")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F6D.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F7C")
    send("Set Params (04-00) on 9F7C")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F7C.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on DF28")
    send("Set Params (04-00) on DF28")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF28.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on DF29")
    send("Set Params (04-00) on DF29")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF29.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on DF2A")
    send("Set Params (04-00) on DF2A")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF2A.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on DF2B")
    send("Set Params (04-00) on DF2B")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF2B.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on DF2C")
    send("Set Params (04-00) on DF2C")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF2C.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on DF51")
    send("Set Params (04-00) on DF51")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF51.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on DF63")
    send("Set Params (04-00) on DF63")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF63.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on DF64")
    send("Set Params (04-00) on DF64")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF64.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on DF65")
    send("Set Params (04-00) on DF65")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF65.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on DF66")
    send("Set Params (04-00) on DF66")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF66.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on DF7C")
    send("Set Params (04-00) on DF7C")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF7C.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on DF7D")
    send("Set Params (04-00) on DF7D")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF7D.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on DF7E")
    send("Set Params (04-00) on DF7E")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF7E.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on FFF0")
    send("Set Params (04-00) on FFF0")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag FFF0.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on FFF1")
    send("Set Params (04-00) on FFF1")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag FFF1.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on FFF2")
    send("Set Params (04-00) on FFF2")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag FFF2.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on FFF3")
    send("Set Params (04-00) on FFF3")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag FFF3.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on FFF4")
    send("Set Params (04-00) on FFF4")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag FFF4.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on FFF5")
    send("Set Params (04-00) on FFF5")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag FFF5.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on FFF7")
    send("Set Params (04-00) on FFF7")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag FFF7.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on FFF8")
    send("Set Params (04-00) on FFF8")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag FFF8.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on FFF9")
    send("Set Params (04-00) on FFF9")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag FFF9.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on FFFA")
    send("Set Params (04-00) on FFFA")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag FFFA.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on FFFB")
    send("Set Params (04-00) on FFFB")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag FFFB.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on FFFC")
    send("Set Params (04-00) on FFFC")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag FFFC.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on FFFD")
    send("Set Params (04-00) on FFFD")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag FFFD.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on FFFE")
    send("Set Params (04-00) on FFFE")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag FFFE.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on FFFF")
    send("Set Params (04-00) on FFFF")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag FFFF.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9A")
    send("Set Params (04-00) on 9A")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9A.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Params (03-02)")
    result = wait("9A", 3000)
    if not result:
        log("\r\nTag 9A is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on 9F21")
    send("Set Params (04-00) on 9F21")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F21.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Params (03-02)")
    result = wait("9F21", 3000)
    if not result:
        log("\r\nTag 9F21 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on DF26")
    send("Set Params (04-00) on DF26")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF26.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Params (03-02)")
    result = wait("DF26", 3000)
    if not result:
        log("\r\nTag DF26 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on DF68")
    send("Set Params (04-00) on DF68")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF68.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Params (03-02)")
    result = wait("DF68", 3000)
    if not result:
        log("\r\nTag DF68 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on DF6A")
    send("Set Params (04-00) on DF6A")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF6A.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Params (03-02)")
    result = wait("DF6A", 3000)
    if not result:
        log("\r\nTag DF6A is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on DF75")
    send("Set Params (04-00) on DF75")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF75.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Params (03-02)")
    result = wait("DF75", 3000)
    if not result:
        log("\r\nTag DF75 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Params (04-00) on DF7F")
    send("Set Params (04-00) on DF7F")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF7F.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Params (03-02)")
    result = wait("DF7F", 3000)
    if not result:
        log("\r\nTag DF7F is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set (04-03) on 97")
    send("Set (04-03) on 97")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 97.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Groups 7 (03-06)")
    result = wait("97", 3000)
    if not result:
        log("\r\nTag 97 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set (04-03) on 9C")
    send("Set (04-03) on 9C")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9C.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Groups 7 (03-06)")
    result = wait("9C", 3000)
    if not result:
        log("\r\nTag 9C is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set (04-03) on 9F09")
    send("Set (04-03) on 9F09")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F09.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Groups 7 (03-06)")
    result = wait("9F09", 3000)
    if not result:
        log("\r\nTag 9F09 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set (04-03) on 9F40")
    send("Set (04-03) on 9F40")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F40.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Groups 7 (03-06)")
    result = wait("9F40", 3000)
    if not result:
        log("\r\nTag 9F40 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set (04-03) on 9F66")
    send("Set (04-03) on 9F66")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F66.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Groups 7 (03-06)")
    result = wait("9F66", 3000)
    if not result:
        log("\r\nTag 9F66 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set (04-03) on 9F6D")
    send("Set (04-03) on 9F6D")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F6D.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Groups 7 (03-06)")
    result = wait("9F6D", 3000)
    if not result:
        log("\r\nTag 9F6D is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set (04-03) on 9F7C")
    send("Set (04-03) on 9F7C")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F7C.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Groups 7 (03-06)")
    result = wait("9F7C", 3000)
    if not result:
        log("\r\nTag 9F7C is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set (04-03) on 9F1E")
    send("Set (04-03) on 9F1E")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F1E.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Groups 7 (03-06)")
    result = wait("9F1E", 3000)
    if not result:
        log("\r\nTag 9F1E is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set (04-03) on 9F6E")
    send("Set (04-03) on 9F6E")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag 9F6E.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Groups 7 (03-06)")
    result = wait("9F6E", 3000)
    if not result:
        log("\r\nTag 9F6E is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set (04-03) on DF8104")
    send("Set (04-03) on DF8104")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF8104.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Groups 7 (03-06)")
    result = wait("DF8104", 3000)
    if not result:
        log("\r\nTag DF8104 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set (04-03) on DF8105")
    send("Set (04-03) on DF8105")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF8105.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Groups 7 (03-06)")
    result = wait("DF8105", 3000)
    if not result:
        log("\r\nTag DF8105 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set (04-03) on DF811A")
    send("Set (04-03) on DF811A")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF811A.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Groups 7 (03-06)")
    result = wait("DF811A", 3000)
    if not result:
        log("\r\nTag DF811A is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set (04-03) on DF812D")
    send("Set (04-03) on DF812D")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF812D.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Groups 7 (03-06)")
    result = wait("DF812D", 3000)
    if not result:
        log("\r\nTag DF812D is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set (04-03) on DF8130")
    send("Set (04-03) on DF8130")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF8130.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Groups 7 (03-06)")
    result = wait("DF8130", 3000)
    if not result:
        log("\r\nTag DF8130 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set (04-03) on DF8131")
    send("Set (04-03) on DF8131")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag DF8131.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Groups 7 (03-06)")
    result = wait("DF8131", 3000)
    if not result:
        log("\r\nTag DF8131 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set (04-03) on FF69")
    send("Set (04-03) on FF69")
    result = wait("positive 04-00 resp", 3000)
    if not result:
        log("\r\nFailed to set tag FF69.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    send("Get Groups 7 (03-06)")
    result = wait("FF69", 3000)
    if not result:
        log("\r\nTag FF69 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Set Param to Default (04-09)")
    send("Set Param to Default (04-09)")
    result = wait("positive 04-00 resp", 12000)
    if not result:
        log("\r\nFailed to set param to default. Test aborted ...%s" % cbCrLf)
        errorCounter = errorCounter + 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Get param byte count", 3000)
    if not result:
        log("\r\nGet param byte count is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 5F2A resp", 3000)
    if not result:
        log("\r\nParameter Tag 5F2A is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 5F36 resp", 3000)
    if not result:
        log("\r\nParameter Tag 5F36 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9C resp", 3000)
    if not result:
        log("\r\nParameter Tag 9C is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9F02 resp", 3000)
    if not result:
        log("\r\nParameter Tag 9F02 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9F03 resp", 3000)
    if not result:
        log("\r\nParameter Tag 9F03 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9F09 resp", 3000)
    if not result:
        log("\r\nParameter Tag 9F09 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9F15 resp", 3000)
    if not result:
        log("\r\nParameter Tag 9F15 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9F1A resp", 3000)
    if not result:
        log("\r\nParameter Tag 9F1A is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9F1B resp", 3000)
    if not result:
        log("\r\nParameter Tag 9F1B is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9F33 resp", 3000)
    if not result:
        log("\r\nParameter Tag 9F33 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9F35 resp", 3000)
    if not result:
        log("\r\nParameter Tag 9F35 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9F40 resp", 3000)
    if not result:
        log("\r\nParameter Tag 9F40 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9F4E resp", 3000)
    if not result:
        log("\r\nParameter Tag 9F4E is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9F53 resp", 3000)
    if not result:
        log("\r\nParameter Tag 9F53 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9F58 resp", 3000)
    if not result:
        log("\r\nParameter Tag 9F58 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9F59 resp", 3000)
    if not result:
        log("\r\nParameter Tag 9F59 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9F5A resp", 3000)
    if not result:
        log("\r\nParameter Tag 9F5A is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9F5D resp", 3000)
    if not result:
        log("\r\nParameter Tag 9F5D is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9F5E resp", 3000)
    if not result:
        log("\r\nParameter Tag 9F5E is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9F5F resp", 3000)
    if not result:
        log("\r\nParameter Tag 9F5F is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9F66 resp", 3000)
    if not result:
        log("\r\nParameter Tag 9F66 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9F6D resp", 3000)
    if not result:
        log("\r\nParameter Tag 9F6D is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag 9F7C resp", 3000)
    if not result:
        log("\r\nParameter Tag 9F7C is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag DF28 resp", 3000)
    if not result:
        log("\r\nParameter Tag DF28 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag DF29 resp", 3000)
    if not result:
        log("\r\nParameter Tag DF29 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag DF2A resp", 3000)
    if not result:
        log("\r\nParameter Tag DF2A is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag DF2B resp", 3000)
    if not result:
        log("\r\nParameter Tag DF2B is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag DF2C resp", 3000)
    if not result:
        log("\r\nParameter Tag DF2C is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag DF51 resp", 3000)
    if not result:
        log("\r\nParameter Tag DF51 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag DF63 resp", 3000)
    if not result:
        log("\r\nParameter Tag DF63 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag DF64 resp", 3000)
    if not result:
        log("\r\nParameter Tag DF64 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag DF65 resp", 3000)
    if not result:
        log("\r\nParameter Tag DF65 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag DF66 resp", 3000)
    if not result:
        log("\r\nParameter Tag DF66 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag DF7C resp", 3000)
    if not result:
        log("\r\nParameter Tag DF7C is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag DF7D resp", 3000)
    if not result:
        log("\r\nParameter Tag DF7D is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag DF7E resp", 3000)
    if not result:
        log("\r\nParameter Tag DF7E is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag FFF0 resp", 3000)
    if not result:
        log("\r\nParameter Tag FFF0 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag FFF1 resp", 3000)
    if not result:
        log("\r\nParameter Tag FFF1 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag FFF2 resp", 3000)
    if not result:
        log("\r\nParameter Tag FFF2 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag FFF3 resp", 3000)
    if not result:
        log("\r\nParameter Tag FFF3 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag FFF4 resp", 3000)
    if not result:
        log("\r\nParameter Tag FFF4 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag FFF5 resp", 3000)
    if not result:
        log("\r\nParameter Tag FFF5 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag FFF7 resp", 3000)
    if not result:
        log("\r\nParameter Tag FFF7 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag FFF8 resp", 3000)
    if not result:
        log("\r\nParameter Tag FFF8 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag FFF9 resp", 3000)
    if not result:
        log("\r\nParameter Tag FFF9 is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag FFFA resp", 3000)
    if not result:
        log("\r\nParameter Tag FFFA is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag FFFB resp", 3000)
    if not result:
        log("\r\nParameter Tag FFFB is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag FFFC resp", 3000)
    if not result:
        log("\r\nParameter Tag FFFC is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag FFFD resp", 3000)
    if not result:
        log("\r\nParameter Tag FFFD is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag FFFE resp", 3000)
    if not result:
        log("\r\nParameter Tag FFFE is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    result = wait("Tag FFFF resp", 3000)
    if not result:
        log("\r\nParameter Tag FFFF is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)")
    result = wait("get all AIDs default byte count", 3000)
    if not result:
        log("\r\nget all AIDs default byte count is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)")
    result = wait("Mc AID (CL) resp", 3000)
    if not result:
        log("\r\nMc AID (CL) resp is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)")
    result = wait("Star AID (CL) resp", 3000)
    if not result:
        log("\r\nStar AID (CL) resp is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)")
    result = wait("Maestro AID (CL) resp", 3000)
    if not result:
        log("\r\nMaestro AID (CL) resp is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)")
    result = wait("Visa AID (CL) resp", 3000)
    if not result:
        log("\r\nVisa AID (CL) resp is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)")
    result = wait("Electron AID (CL) resp", 3000)
    if not result:
        log("\r\nElectron AID (CL) resp is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)")
    result = wait("Vintr AID (CL) resp", 3000)
    if not result:
        log("\r\nVintr AID (CL) resp is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)")
    result = wait("Vplus AID (CL) resp", 3000)
    if not result:
        log("\r\nVplus AID (CL) resp is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)")
    result = wait("Speed AID (CL) resp", 3000)
    if not result:
        log("\r\nSpeed AID (CL) resp is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)")
    result = wait("Disc AID (CL) resp", 3000)
    if not result:
        log("\r\nDisc AID (CL) resp is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)")
    result = wait("Amex AID (CL) resp", 3000)
    if not result:
        log("\r\nAmex AID (CL) resp is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)")
    result = wait("QuicPay (JCB App) resp", 3000)
    if not result:
        log("\r\nQuicPay (JCB App) resp is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)")
    result = wait("Interac resp", 3000)
    if not result:
        log("\r\nInterac resp is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get all Groups (03-07)")
    send("Get all Groups (03-07)")
    result = wait("get all group default byte count", 3000)
    if not result:
        log("\r\nget all group default byte count is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get all Groups (03-07)")
    send("Get all Groups (03-07)")
    result = wait("default group 0 (CL) resp", 3000)
    if not result:
        log("\r\ndefault group 0 (CL) resp is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get all Groups (03-07)")
    send("Get all Groups (03-07)")
    result = wait("default group 1 (CL) resp", 3000)
    if not result:
        log("\r\ndefault group 1 (CL) resp is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get all Groups (03-07)")
    send("Get all Groups (03-07)")
    result = wait("default group 2 (CL) resp", 3000)
    if not result:
        log("\r\ndefault group 2 (CL) resp is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    log("--- Get all Groups (03-07)")
    send("Get all Groups (03-07)")
    result = wait("default group 6 (CL) resp", 3000)
    if not result:
        log("\r\ndefault group 6 (CT) resp is missing match.%s" % cbCrLf)
        errorCounter = errorCounter + 1
        result = 1
    if errorCounter:
        log("\r\n\r\nFound %s errors in testing. Please check the log file for details." % errorCounter)
        result = 0
    PrintMyResult(result)
except SystemExit:
    pass
summary()
