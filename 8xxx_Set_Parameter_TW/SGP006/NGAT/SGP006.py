# SGP006: converted from SGP006.pts
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Set Parameter Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "9f 4e Response": "9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 01",
    "9f 02 Response": "9F 02 06 00 00 00 00 10 00",
    "9f 03 Response": "9F 03 06 00 00 00 00 20 00",
    "9f 33 Response": "9F 33 03 00 09 E8",
    "9f 40 Response": "9F 40 05 60 00 00 30 31",
    "9f 1a Response": "9F 1A 02 09 78",
    "9f 1b Response": "9F 1B 04 00 00 18 00",
    "9f 35 Response": "9F 35 01 26",
    "5f 2a Response": "5F 2A 02 09 78",
    "9c Response": "9C 01 01",
    "ff fc Response": "FF FC 01 00",
    "ff fc Response (NEO2)": "DF 81 1B 01 40",
    "ff fd Response": "FF FD 05 F8 50 AC F8 01",
    "ff fd Response (NEO2)": "DF 81 22 05 F8 50 AC F8 01",
    "ff fe Response": "FF FE 05 F8 50 AC A0 01",
    "ff fe Response (NEO2)": "DF 81 20 05 F8 50 AC A0 01",
    "ff ff Response": "FF FF 05 00 00 00 00 01",
    "ff ff Response (NEO2)": "DF 81 21 05 00 00 00 00 01",
    "ff fb Response 02": "FF FB 01 02",
    "ff fb Response 02 (NEO2)": "DF EE 38 01 02",
    "ff fb Response 01": "FF FB 01 01",
    "ff fb Response 01 (NEO2)": "DF EE 38 01 01",
    "ff fb Response 03": "FF FB 01 03",
    "ff fb Response 03 (NEO2)": "DF EE 38 01 03",
    "ff fa Response": "FF FA 02 00 00",
    "ff fa Response (NEO2)": "DF EF 29 02 00 00",
    "ff f9 Response": "FF F9 01 02",
    "ff f9 Response (NEO2)": "DF EE 1C 01 02",
    "ff f8 Response": "FF F8 01 00",
    "ff f8 Response (NEO2)": "DF EE 37 01 00",
    "ff f7 Response": "FF F7 01 01",
    "ff f7 Response (NEO2)": "DF EE 7E 01 01",
    "ff f7 Response (NEO2_SRED)": "DF EE 7E 01 00",
    "ff f5 Response": "FF F5 06 00 00 00 00 90 00",
    "ff f5 Response (NEO2)": "DF 81 26 06 00 00 00 00 90 00",
    "ff f4 Response": "FF F4 03 00 00 00",
    "ff f4 Response (NEO2)": "DF EE 35 03 00 00 00",
    "9f 66 Response": "9F 66 04 A0 00 00 00",
    "ff f2 Response": "FF F2 08 30 30 30 30 30 30 30 31",
    "ff f2 Response (NEO2)": "DF EE 6B 08 30 30 30 30 30 30 30 31",
    "ff f1 Response": "FF F1 06 00 00 00 01 00 01",
    "ff f1 Response (NEO2)": "DF EE 34 06 00 00 00 01 00 01",
    "ff f3 Response": "FF F3 02 04 FF",
    "ff f3 Response (NEO2)": "DF EE 44 02 04 FF",
    "ff f0 Response": "FF F0 03 00 00 01",
    "ff f0 Response (NEO2)": "DF EE 67 03 00 00 01",
    "df 63 Response": "DF 63 01 01",
    "df 63 Response (NEO2)": "DF EE 63 01 01",
    "df 64 Response": "DF 64 01 01",
    "df 64 Response (NEO2)": "DF EE 64 01 01",
    "df 65 Response": "DF 65 01 01",
    "df 65 Response (NEO2)": "DF EE 65 01 01",
    "df 66 Response": "DF 66 01 01",
    "df 66 Response (NEO2)": "DF EE 66 01 01",
    "5f 36 Response": "5F 36 01 01",
    "9f 09 Response": "9F 09 02 00 01",
    "9f 15 Response": "9F 15 02 00 01",
    "9f 53 Response": "9F 53 01 01",
    "9f 6d Response": "9F 6D 02 00 00",
    "df 28 Response": "DF 28 03 00 08 B8",
    "df 28 Response (NEO2)": "DF EE 28 03 00 08 B8",
    "df 29 Response": "DF 29 03 00 68 B8",
    "df 29 Response (NEO2)": "DF EE 29 03 00 68 B8",
    "9f 02 Default Response": "9F 02 06 00 00 00 00 00 01",
    "9f 03 Default Response": "9F 03 06 00 00 00 00 00 00",
    "9f 33 Default Response": "9F 33 03 00 08 E8",
    "9f 40 Default Response": "9F 40 05 60 00 00 30 00",
    "9f 1a Default Response": "9F 1A 02 08 40",
    "9f 1b Default Response": "9F 1B 04 00 00 17 70",
    "9f 35 Default Response": "9F 35 01 22",
    "5f 2a Default Response": "5F 2A 02 08 40",
    "9c Default Response": "9C 01 00",
    "ff fc Default Response": "FF FC 01 01",
    "ff fc Default Response (NEO2)": "DF EE 39 01 01",
    "ff fd Default Response": "FF FD 05 F8 50 AC F8 00",
    "ff fd Default Response (NEO2)": "DF 81 22 05 F8 50 AC F8 00",
    "ff fd Default Response (NEO2_SRED)": "DF 81 22 05 F8 50 AC F8 00",
    "ff fe Default Response": "FF FE 05 F8 50 AC A0 00",
    "ff fe Default Response (NEO2)": "DF 81 20 05 F8 50 AC A0 00",
    "ff fe Default Response (NEO2_SRED)": "DF 81 20 05 F8 50 AC A0 00",
    "ff ff Default Response": "FF FF 05 00 00 00 00 00",
    "ff ff Default Response (NEO2)": "DF 81 21 05 00 00 00 00 00",
    "ff ff Default Response (NEO2_SRED)": "DF 81 21 05 00 00 00 00 00",
    "ff fb Default Response": "FF FB 01 00",
    "ff fb Default Response (NEO2)": "DF EE 38 01 00",
    "ff f8 Default Response": "FF F8 01 00",
    "ff f8 Default Response (NEO2)": "DF EE 37 01 03",
    "ff f5 Default Response": "FF F5 06 00 00 00 00 80 00",
    "ff f5 Default Response (NEO2)": "DF 81 26 06 00 00 00 00 80 00",
    "ff f5 Default Response (NEO2_SRED)": "DF 81 26 06 00 00 00 00 20 00",
    "ff f4 Default Response": "FF F4 03 00 06 01",
    "ff f4 Default Response (NEO2)": "DF EE 35 03 00 06 01",
    "ff f4 Default Response (NEO2_SRED)": "DF EE 35 03 00 06 01",
    "9f 66 Default Response": "9F 66 04 80 00 40 00",
    "9f 66 Default Response (NEO2)": "9F 66 04 30 00 40 00",
    "ff f1 Default Response": "FF F1 06 00 00 00 01 00 00",
    "ff f1 Default Response (NEO2)": "DF EE 34 06 00 00 00 01 00 00",
    "ff f0 Default Response": "FF F0 03 02 00 00",
    "ff f0 Default Response (NEO2)": "DF EE 67 03 02 00 00",
    "df 63 Default Response": "DF 63 01 00",
    "df 63 Default Response (NEO2)": "DF EE 63 01 00",
    "df 64 Default Response": "DF 64 01 00",
    "df 64 Default Response (NEO2)": "DF EE 64 01 00",
    "df 65 Default Response": "DF 65 01 00",
    "df 65 Default Response (NEO2)": "DF EF 2A 01 00",
    "df 65 Default Response (NEO2_SRED)": "DF EF 06 01 00",
    "df 66 Default Response": "DF 66 01 00",
    "df 66 Default Response (NEO2)": "DF EF 2B 01 00",
    "df 66 Default Response (NEO2_SRED)": "DF EF 07 01 00",
    "5f 36 Default Response": "5F 36 01 02",
    "9f 09 Default Response": "9F 09 02 00 02",
    "9f 15 Default Response": "9F 15 02 00 00",
    "9f 6d Default Response": "9F 6D 02 00 01",
    "df 28 Default Response": "DF 28 03 00 08 E8",
    "df 28 Default Response (NEO2)": "DF EE 28 03 00 08 E8",
    "df 29 Default Response": "DF 29 03 00 68 E8",
    "df 29 Default Response (NEO2)": "DF EE 29 03 00 68 E8",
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


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    return pattern in reply


def fail_tag(phase, tag):
    """One tag failed: show it in red and remember it for the summary"""
    FAILED_TAGS[phase].append(tag)
    DL.SetWindowText("Red", "***** FAIL ***** [" + PHASE_NAME[phase] + "] tag " + tag)


def show_phase_fails(phase):
    """Red line with the failed tags of one phase"""
    tags = FAILED_TAGS[phase]

    if tags:
        DL.SetWindowText("Red", "FAIL items (" + PHASE_NAME[phase] + ") = " + str(len(tags)) + ": " + ", ".join(tags))


def show_all_fails():
    """Final summary: every failed tag, per phase"""
    total = sum(len(v) for v in FAILED_TAGS.values())

    if total == 0:
        log("FAIL tags: none")
        return
    DL.SetWindowText("Red", "========== FAIL tags (" + str(total) + ") ==========")

    for ph in (1, 2, 3, 4):
        if FAILED_TAGS[ph]:
            DL.SetWindowText("Red", PHASE_NAME[ph] + ": " + ", ".join(FAILED_TAGS[ph]))


result = 1
counter = 0
fffb = 0
P1 = 0
P2 = 0
P3 = 0
P4 = 0
prompt2 = ""
readercheck = 0
# ---------------- failed tag list ----------------
PHASE_NAME = {
    1: "Set parameter",
    2: "Get parameter after set",
    3: "Get parameter after reboot",
    4: "Get parameter after 04-09 default",
}
FAILED_TAGS = {1: [], 2: [], 3: [], 4: []}

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SGP006")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Is this SRED reader?")
counter = 0
fffb = 0
P1 = 0
P2 = 0
P3 = 0
P4 = 0

if result:
    log("===================================== Set parameter")
    log("===================================================")
    log("--- 9f 4e")
    send("9f 4e")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "9F 4E")
    pause(200)
    log("--- 9f 02")
    send("9f 02")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "9F 02")
    pause(200)
    log("--- 9f 03")
    send("9f 03")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "9F 03")
    pause(200)
    log("--- 9f 33")
    send("9f 33")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "9F 33")
    pause(200)
    log("--- 9f 40")
    send("9f 40")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "9F 40")
    pause(200)
    log("--- 9f 1a")
    send("9f 1a")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "9F 1A")
    pause(200)
    log("--- 9f 1b")
    send("9f 1b")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "9F 1B")
    pause(200)
    log("--- 9f 35")
    send("9f 35")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "9F 35")
    pause(200)
    log("--- 5f 2a")
    send("5f 2a")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "5F 2A")
    pause(200)
    log("--- 9c")
    send("9c")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "9C")
    pause(200)
    log("--- ff fc")

    if readerType != "NEO2":
        send("ff fc")
    elif readerType == "NEO2":
        send("ff fc (NEO2)")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "FF FC")
    pause(200)
    log("--- ff fd")

    if readerType != "NEO2":
        send("ff fd")
    elif readerType == "NEO2":
        send("ff fd (NEO2)")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "FF FD")
    pause(200)
    log("--- ff fe")

    if readerType != "NEO2":
        send("ff fe")
    elif readerType == "NEO2":
        send("ff fe (NEO2)")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "FF FE")
    pause(200)
    log("--- ff ff")

    if readerType != "NEO2":
        send("ff ff")
    elif readerType == "NEO2":
        send("ff ff (NEO2)")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "FF FF")
    pause(200)
    log("--- ff fb")

    if readerType != "NEO2":
        send("ff fb 02")
    elif readerType == "NEO2":
        send("ff fb 02 (NEO2)")
    result = wait("Set Parameter Response", 1000)

    if result == 1:
        fffb = 2
    else:
        if readerType != "NEO2":
            send("ff fb 01")
        elif readerType == "NEO2":
            send("ff fb 01 (NEO2)")
        result = wait("Set Parameter Response", 1000)

        if result == 1:
            fffb = 1
        else:
            if readerType != "NEO2":
                send("ff fb 03")
            elif readerType == "NEO2":
                send("ff fb 03 (NEO2)")
            result = wait("Set Parameter Response", 1000)

            if result == 1:
                fffb = 3

    if not result:
        P1 = P1 + 1
        fail_tag(1, "FF FB")
    pause(200)
    log("--- ff fa")

    if readerType != "NEO2":
        send("ff fa")
    elif readerType == "NEO2":
        send("ff fa (NEO2)")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "FF FA")
    pause(200)
    log("--- ff f9")

    if readerType != "NEO2":
        send("ff f9")
    elif readerType == "NEO2":
        send("ff f9 (NEO2)")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "FF F9")
    pause(200)
    log("--- ff f8")

    if readerType != "NEO2":
        send("ff f8")
    elif readerType == "NEO2":
        send("ff f8 (NEO2)")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "FF F8")
    pause(200)
    log("--- ff f7")

    if readerType != "NEO2":
        send("ff f7")
    elif readerType == "NEO2":
        if readercheck == YES:
            send("ff f7 (NEO2_SRED)")
        if readercheck == NO:
            send("ff f7 (NEO2)")
    else:
        send("ff f7")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "FF F7")
    pause(200)
    log("--- ff f5")

    if readerType != "NEO2":
        send("ff f5")
    elif readerType == "NEO2":
        send("ff f5 (NEO2)")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "FF F5")
    pause(200)
    log("--- ff f4")

    if readerType != "NEO2":
        send("ff f4")
    elif readerType == "NEO2":
        send("ff f4 (NEO2)")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "FF F4")
    pause(200)
    log("--- 9f 66")
    send("9f 66")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "9F 66")
    pause(200)
    log("--- ff f2")

    if readerType != "NEO2":
        send("ff f2")
    elif readerType == "NEO2":
        send("ff f2 (NEO2)")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "FF F2")
    pause(200)
    log("--- ff f1")

    if readerType != "NEO2":
        send("ff f1")
    elif readerType == "NEO2":
        send("ff f1 (NEO2)")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "FF F1")
    pause(200)
    log("--- ff f3")

    if readerType != "NEO2":
        send("ff f3")
    elif readerType == "NEO2":
        send("ff f3 (NEO2)")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "FF F3")
    pause(200)
    log("--- ff f0")

    if readerType != "NEO2":
        send("ff f0")
    elif readerType == "NEO2":
        send("ff f0 (NEO2)")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "FF F0")
    pause(200)
    log("--- df 63")

    if readerType != "NEO2":
        send("df 63")
    elif readerType == "NEO2":
        send("df 63 (NEO2)")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "DF 63")
    pause(200)
    log("--- df 64")

    if readerType != "NEO2":
        send("df 64")
    elif readerType == "NEO2":
        send("df 64 (NEO2)")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "DF 64")
    pause(200)
    log("--- df 65")

    if readerType != "NEO2":
        send("df 65")
    elif readerType == "NEO2":
        send("df 65 (NEO2)")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "DF 65")
    pause(200)
    log("--- df 66")

    if readerType != "NEO2":
        send("df 66")
    elif readerType == "NEO2":
        send("df 66 (NEO2)")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "DF 66")
    pause(200)
    log("--- 5f 36")
    send("5f 36")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "5F 36")
    pause(200)
    log("--- 9f 09")
    send("9f 09")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "9F 09")
    pause(200)
    log("--- 9f 15")
    send("9f 15")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "9F 15")
    pause(200)
    log("--- 9f 53")
    send("9f 53")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "9F 53")
    pause(200)
    log("--- 9f 6d")
    send("9f 6d")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "9F 6D")
    pause(200)
    log("--- df 28")

    if readerType != "NEO2":
        send("df 28")
    elif readerType == "NEO2":
        send("df 28 (NEO2)")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "DF 28")
    pause(200)
    log("--- df 29")

    if readerType != "NEO2":
        send("df 29")
    elif readerType == "NEO2":
        send("df 29 (NEO2)")
    result = wait("Set Parameter Response", 3000)

    if not result:
        P1 = P1 + 1
        fail_tag(1, "DF 29")

if not P1:
    result = 1
else:
    result = 1
    show_phase_fails(1)

if result:
    log("===================================== Get parameter")
    log("===================================================")
    pause(500)
    log("--- Get EMV Parameters")
    send("Get EMV Parameters")
    pause(500)
    result = wait("9f 4e Response", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "9F 4E")
    else:
        log("--- 9f 4e: PASS")
    result = wait("9f 02 Response", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "9F 02")
    else:
        log("--- 9f 02: PASS")
    result = wait("9f 03 Response", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "9F 03")
    else:
        log("--- 9f 03: PASS")
    result = wait("9f 33 Response", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "9F 33")
    else:
        log("--- 9f 33: PASS")
    result = wait("9f 40 Response", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "9F 40")
    else:
        log("--- 9f 40: PASS")
    result = wait("9f 1a Response", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "9F 1A")
    else:
        log("--- 9f 1a: PASS")
    result = wait("9f 1b Response", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "9F 1B")
    else:
        log("--- 9f 1b: PASS")
    result = wait("9f 35 Response", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "9F 35")
    else:
        log("--- 9f 35: PASS")
    result = wait("5f 2a Response", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "5F 2A")
    else:
        log("--- 5f 2a: PASS")
    result = wait("9c Response", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "9C")
    else:
        log("--- 9c: PASS")

    if readerType != "NEO2":
        result = wait("ff fc Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff fc Response (NEO2)", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "FF FC")
    else:
        log("--- ff fc: PSSS")

    if readerType != "NEO2":
        result = wait("ff fd Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff fd Response (NEO2)", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "FF FD")
    else:
        log("--- ff fd: PASS")

    if readerType != "NEO2":
        result = wait("ff fe Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff fe Response (NEO2)", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "FF FE")
    else:
        log("--- ff fe: PASS")

    if readerType != "NEO2":
        result = wait("ff ff Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff ff Response (NEO2)", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "FF FF")
    else:
        log("--- ff ff: PASS")

    if fffb == 2:
        if readerType != "NEO2":
            result = wait("ff fb Response 02", 3000)
        elif readerType == "NEO2":
            result = wait("ff fb Response 02 (NEO2)", 3000)
    elif fffb == 1:
        if readerType != "NEO2":
            result = wait("ff fb Response 01", 3000)
        elif readerType == "NEO2":
            result = wait("ff fb Response 01 (NEO2)", 3000)
    elif fffb == 3:
        if readerType != "NEO2":
            result = wait("ff fb Response 03", 3000)
        elif readerType == "NEO2":
            result = wait("ff fb Response 03 (NEO2)", 3000)
    else:
        result = 0

    if not result:
        P2 = P2 + 1
        fail_tag(2, "FF FB")
    else:
        log("--- ff fb: PASS")

    if readerType != "NEO2":
        result = wait("ff fa Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff fa Response (NEO2)", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "FF FA")
    else:
        log("--- ff fa: PASS")

    if readerType != "NEO2":
        result = wait("ff f9 Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff f9 Response (NEO2)", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "FF F9")
    else:
        log("--- ff f9: PASS")

    if readerType != "NEO2":
        result = wait("ff f8 Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff f8 Response (NEO2)", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "FF F8")
    else:
        log("--- ff f8: PASS")

    if readerType != "NEO2":
        result = wait("ff f7 Response", 3000)
    elif readerType == "NEO2":
        if readercheck == YES:
            result = wait("ff f7 Response (NEO2_SRED)", 3000)
        if readercheck == NO:
            result = wait("ff f7 Response (NEO2)", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "FF F7")
    else:
        log("--- ff f7: PASS")

    if readerType != "NEO2":
        result = wait("ff f5 Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff f5 Response (NEO2)", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "FF F5")
    else:
        log("--- ff f5: PASS")

    if readerType != "NEO2":
        result = wait("ff f4 Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff f4 Response (NEO2)", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "FF F4")
    else:
        log("--- ff f4: PASS")
    result = wait("9f 66 Response", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "9F 66")
    else:
        log("--- 9f 66: PASS")

    if readerType != "NEO2":
        result = wait("ff f2 Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff f2 Response (NEO2)", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "FF F2")
    else:
        log("--- ff f2: PASS")

    if readerType != "NEO2":
        result = wait("ff f1 Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff f1 Response (NEO2)", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "FF F1")
    else:
        log("--- ff f1: PASS")

    if readerType != "NEO2":
        result = wait("ff f3 Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff f3 Response (NEO2)", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "FF F3")
    else:
        log("--- ff f3: PASS")

    if readerType != "NEO2":
        result = wait("ff f0 Response", 3000)

    if readerType == "NEO2":
        result = wait("ff f0 Response (NEO2)", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "FF F0")
    else:
        log("--- ff f0: PASS")

    if readerType != "NEO2":
        result = wait("df 63 Response", 3000)

    if readerType == "NEO2":
        result = wait("df 63 Response (NEO2)", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "DF 63")
    else:
        log("--- df 63: PASS")

    if readerType != "NEO2":
        result = wait("df 64 Response", 3000)

    if readerType == "NEO2":
        result = wait("df 64 Response (NEO2)", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "DF 64")
    else:
        log("--- df 64: PASS")

    if readerType != "NEO2":
        result = wait("df 65 Response", 3000)

    if readerType == "NEO2":
        result = wait("df 65 Response (NEO2)", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "DF 65")
    else:
        log("--- df 65: PASS")

    if readerType != "NEO2":
        result = wait("df 66 Response", 3000)

    if readerType == "NEO2":
        result = wait("df 66 Response (NEO2)", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "DF 66")
    else:
        log("--- df 66: PASS")
    result = wait("5f 36 Response", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "5F 36")
    else:
        log("--- 5f 36: PASS")
    result = wait("9f 09 Response", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "9F 09")
    else:
        log("--- 9f 09: PASS")
    result = wait("9f 15 Response", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "9F 15")
    else:
        log("--- 9f 15: PASS")
    result = wait("9f 53 Response", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "9F 53")
    else:
        log("--- 9f 53: PASS")
    result = wait("9f 6d Response", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "9F 6D")
    else:
        log("--- 9f 6d: PASS")

    if readerType != "NEO2":
        result = wait("df 28 Response", 3000)
    elif readerType == "NEO2":
        result = wait("df 28 Response (NEO2)", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "DF 28")
    else:
        log("--- df 28: PASS")

    if readerType != "NEO2":
        result = wait("df 29 Response", 3000)
    elif readerType == "NEO2":
        result = wait("df 29 Response (NEO2)", 3000)

    if not result:
        P2 = P2 + 1
        fail_tag(2, "DF 29")
    else:
        log("--- df 29: PASS")

if not P2:
    result = 1
else:
    result = 1
    show_phase_fails(2)

if result:
    prompt2 = "Power cycle the reader by manually. After rebooting Press OK."
    DL.ShowMessageBox("Test", prompt2, 0)
    result = 1
    log("Reader has rebooted ...")
    pause(12000)

if result:
    log("=================== Reboot DUT, get parameter again")
    log("===================================================")
    log("--- Get EMV Parameters")
    send("Get EMV Parameters")
    pause(500)
    result = wait("9f 4e Response", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "9F 4E")
    else:
        log("--- 9f 4e: PASS")
    result = wait("9f 02 Response", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "9F 02")
    else:
        log("--- 9f 02: PASS")
    result = wait("9f 03 Response", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "9F 03")
    else:
        log("--- 9f 03: PASS")
    result = wait("9f 33 Response", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "9F 33")
    else:
        log("--- 9f 33: PASS")
    result = wait("9f 40 Response", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "9F 40")
    else:
        log("--- 9f 40: PASS")
    result = wait("9f 1a Response", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "9F 1A")
    else:
        log("--- 9f 1a: PASS")
    result = wait("9f 1b Response", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "9F 1B")
    else:
        log("--- 9f 1b: PASS")
    result = wait("9f 35 Response", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "9F 35")
    else:
        log("--- 9f 35: PASS")
    result = wait("5f 2a Response", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "5F 2A")
    else:
        log("--- 5f 2a: PSSS")
    result = wait("9c Response", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "9C")
    else:
        log("--- 9c: PASS")

    if readerType != "NEO2":
        result = wait("ff fc Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff fc Response (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "FF FC")
    else:
        log("--- ff fc: PASS")

    if readerType != "NEO2":
        result = wait("ff fd Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff fd Response (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "FF FD")
    else:
        log("--- ff fd: PASS")

    if readerType != "NEO2":
        result = wait("ff fe Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff fe Response (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "FF FE")
    else:
        log("--- ff fe: PASS")

    if readerType != "NEO2":
        result = wait("ff ff Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff ff Response (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "FF FF")
    else:
        log("--- ff ff: PASS")

    if fffb == 2:
        if readerType != "NEO2":
            result = wait("ff fb Response 02", 3000)
        elif readerType == "NEO2":
            result = wait("ff fb Response 02 (NEO2)", 3000)
    elif fffb == 1:
        if readerType != "NEO2":
            result = wait("ff fb Response 01", 3000)
        elif readerType == "NEO2":
            result = wait("ff fb Response 01 (NEO2)", 3000)
    elif fffb == 3:
        if readerType != "NEO2":
            result = wait("ff fb Response 03", 3000)
        elif readerType == "NEO2":
            result = wait("ff fb Response 03 (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "FF FB")
    else:
        log("--- ff fb: PASS")

    if readerType != "NEO2":
        result = wait("ff fa Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff fa Response (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "FF FA")
    else:
        log("--- ff fa: PASS")

    if readerType != "NEO2":
        result = wait("ff f9 Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff f9 Response (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "FF F9")
    else:
        log("--- ff f9: PASS")

    if readerType != "NEO2":
        result = wait("ff f8 Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff f8 Response (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "FF F8")
    else:
        log("--- ff f8: PASS")

    if readerType != "NEO2":
        result = wait("ff f7 Response", 3000)
    elif readerType == "NEO2":
        if readercheck == YES:
            result = wait("ff f7 Response (NEO2_SRED)", 3000)
        if readercheck == NO:
            result = wait("ff f7 Response (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "FF F7")
    else:
        log("--- ff f7: PASS")

    if readerType != "NEO2":
        result = wait("ff f5 Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff f5 Response (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "FF F5")
    else:
        log("--- ff f5: PASS")

    if readerType != "NEO2":
        result = wait("ff f4 Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff f4 Response (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "FF F4")
    else:
        log("--- ff f4: PASS")
    result = wait("9f 66 Response", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "9F 66")
    else:
        log("--- 9f 66: PASS")

    if readerType != "NEO2":
        result = wait("ff f2 Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff f2 Response (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "FF F2")
    else:
        log("--- ff f2: PASS")

    if readerType != "NEO2":
        result = wait("ff f1 Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff f1 Response (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "FF F1")
    else:
        log("--- ff f1: PASS")

    if readerType != "NEO2":
        result = wait("ff f3 Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff f3 Response (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "FF F3")
    else:
        log("--- ff f3: PASS")

    if readerType != "NEO2":
        result = wait("ff f0 Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff f0 Response (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "FF F0")
    else:
        log("--- ff f0: PASS")

    if readerType != "NEO2":
        result = wait("df 63 Response", 3000)
    elif readerType == "NEO2":
        result = wait("df 63 Response (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "DF 63")
    else:
        log("--- df 63: PASS")

    if readerType != "NEO2":
        result = wait("df 64 Response", 3000)
    elif readerType == "NEO2":
        result = wait("df 64 Response (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "DF 64")
    else:
        log("--- df 64: PASS")

    if readerType != "NEO2":
        result = wait("df 65 Response", 3000)
    elif readerType == "NEO2":
        result = wait("df 65 Response (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "DF 65")
    else:
        log("--- df 65: PASS")

    if readerType != "NEO2":
        result = wait("df 66 Response", 3000)
    elif readerType == "NEO2":
        result = wait("df 66 Response (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "DF 66")
    else:
        log("--- df 66: PASS")
    result = wait("5f 36 Response", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "5F 36")
    else:
        log("--- 5f 36: PASS")
    result = wait("9f 09 Response", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "9F 09")
    else:
        log("--- 9f 09: PASS")
    result = wait("9f 15 Response", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "9F 15")
    else:
        log("--- 9f 15: PASS")
    result = wait("9f 53 Response", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "9F 53")
    else:
        log("--- 9f 53: PASS")
    result = wait("9f 6d Response", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "9F 6D")
    else:
        log("--- 9f 6d: PASS")

    if readerType != "NEO2":
        result = wait("df 28 Response", 3000)
    elif readerType == "NEO2":
        result = wait("df 28 Response (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "DF 28")
    else:
        log("--- df 28: PASS")

    if readerType != "NEO2":
        result = wait("df 29 Response", 3000)
    elif readerType == "NEO2":
        result = wait("df 29 Response (NEO2)", 3000)

    if not result:
        P3 = P3 + 1
        fail_tag(3, "DF 29")
    else:
        log("--- df 29: PASS")

if not P3:
    result = 1
else:
    result = 1
    show_phase_fails(3)

if result:
    log("======== 04-09 set config as default, get parameter")
    log("===================================================")
    pause(300)
    log(" Default NVM")
    send("Default NVM")
    result = wait("Set Parameter Response", 15000)
    pause(1000)

if result:
    log("--- Get EMV Parameters")
    send("Get EMV Parameters")
    pause(500)
    result = wait("9f 4e Response", 3000)

    if not result:
        P4 = P4 + 1
        fail_tag(4, "9F 4E")
    else:
        log("--- 9f 4e Default >>> As spec's definition, 04-09 did not modify this tag.: PASS")
    result = wait("9f 02 Default Response", 3000)

    if not result:
        P4 = P4 + 1
        fail_tag(4, "9F 02")
    else:
        log("--- 9f 02 Default: PASS")

    if readercheck == NO:
        result = wait("9f 03 Default Response", 3000)

        if not result:
            P4 = P4 + 1
            fail_tag(4, "9F 03")
        else:
            log("--- 9f 03 Default: PASS")

    if readercheck == NO:
        result = wait("9f 33 Default Response", 3000)

        if readerType == "NEO2":
            result = 0 if result else 1

        if not result:
            P4 = P4 + 1
            fail_tag(4, "9F 33")
        else:
            log("--- 9f 33 Default: PASS")

    if readercheck == NO:
        result = wait("9f 40 Default Response", 3000)

        if not result:
            P4 = P4 + 1
            fail_tag(4, "9F 40")
        else:
            log("--- 9f 40 Default: PASS")

    if readercheck == NO:
        result = wait("9f 1a Default Response", 3000)

        if not result:
            P4 = P4 + 1
            fail_tag(4, "9F 1A")
        else:
            log("--- 9f 1a Default: PASS")

    if readercheck == NO:
        result = wait("9f 1b Default Response", 3000)

        if readerType == "NEO2":
            result = 0 if result else 1

        if not result:
            P4 = P4 + 1
            fail_tag(4, "9F 1B")
        else:
            log("--- 9f 1b Default: PASS")

    if readercheck == NO:
        result = wait("9f 35 Default Response", 3000)

        if readerType == "NEO2":
            result = 0 if result else 1

        if not result:
            P4 = P4 + 1
            fail_tag(4, "9F 35")
        else:
            log("--- 9f 35 Default: PASS")

    if readercheck == NO:
        result = wait("5f 2a Default Response", 3000)

        if not result:
            P4 = P4 + 1
            fail_tag(4, "5F 2A")
        else:
            log("--- 5f 2a Default: PASS")
    result = wait("9c Default Response", 3000)

    if not result:
        P4 = P4 + 1
        fail_tag(4, "9C")
    else:
        log("--- 9c Default: PASS")

    if readercheck == NO:
        if readerType != "NEO2":
            result = wait("ff fc Default Response", 3000)
        elif readerType == "NEO2":
            result = wait("ff fc Default Response (NEO2)", 3000)

        if readerType == "NEO2":
            result = 0 if result else 1

        if not result:
            P4 = P4 + 1
            fail_tag(4, "FF FC")
        else:
            log("--- ff fc Default: PASS")

    if readerType != "NEO2":
        result = wait("ff fd Default Response", 3000)
    elif readerType == "NEO2":
        if readercheck == YES:
            result = wait("ff fd Default Response (NEO2_SRED)", 3000)
        if readercheck == NO:
            result = wait("ff fd Default Response (NEO2)", 3000)

    if not result:
        P4 = P4 + 1
        fail_tag(4, "FF FD")
    else:
        log("--- ff fd Default: PASS")

    if readerType != "NEO2":
        result = wait("ff fe Default Response", 3000)
    elif readerType == "NEO2":
        if readercheck == YES:
            result = wait("ff fe Default Response (NEO2_SRED)", 3000)
        if readercheck == NO:
            result = wait("ff fe Default Response (NEO2)", 3000)

    if not result:
        P4 = P4 + 1
        fail_tag(4, "FF FE")
    else:
        log("--- ff fe Default: PASS")

    if readerType != "NEO2":
        result = wait("ff ff Default Response", 3000)
    elif readerType == "NEO2":
        if readercheck == YES:
            result = wait("ff ff Default Response (NEO2_SRED)", 3000)
        if readercheck == NO:
            result = wait("ff ff Default Response (NEO2)", 3000)

    if not result:
        P4 = P4 + 1
        fail_tag(4, "FF FF")
    else:
        log("--- ff ff Default: PASS")

    if readerType != "NEO2":
        result = wait("ff fb Default Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff fb Default Response (NEO2)", 3000)

    if not result:
        P4 = P4 + 1
        fail_tag(4, "FF FB")
    else:
        log("--- ff fb Default: PASS")

    if readerType != "NEO2":
        result = wait("ff fa Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff fa Response (NEO2)", 3000)

    if not result:
        P4 = P4 + 1
        fail_tag(4, "FF FA")
    else:
        log("--- ff fa Default >>> As spec's definition, 04-09 did not modify this tag.: PASS")

    if readerType != "NEO2":
        result = wait("ff f9 Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff f9 Response (NEO2)", 3000)

    if not result:
        P4 = P4 + 1
        fail_tag(4, "FF F9")
    else:
        log("--- ff f9 Default >>> As spec's definition, 04-09 did not modify this tag.: PASS")

    if readerType != "NEO2":
        result = wait("ff f8 Default Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff f8 Default Response (NEO2)", 3000)

    if not result:
        P4 = P4 + 1
        fail_tag(4, "FF F8")
    else:
        log("--- ff f8 Default: PASS")

    if readerType != "NEO2":
        result = wait("ff f7 Response", 3000)
    elif readerType == "NEO2":
        if readercheck == YES:
            result = wait("ff f7 Response (NEO2_SRED)", 3000)
        if readercheck == NO:
            result = wait("ff f7 Response (NEO2)", 3000)

    if not result:
        P4 = P4 + 1
        fail_tag(4, "FF F7")
    else:
        log("--- ff f7 Default >>> As spec's definition, 04-09 did not modify this tag.: PASS")

    if readerType != "NEO2":
        result = wait("ff f5 Default Response", 3000)
    elif readerType == "NEO2":
        if readercheck == YES:
            result = wait("ff f5 Default Response (NEO2_SRED)", 3000)
        if readercheck == NO:
            result = wait("ff f5 Default Response (NEO2)", 3000)

    if readerType == "NEO2":
        result = 0 if result else 1

    if not result:
        P4 = P4 + 1
        fail_tag(4, "FF F5")
    else:
        log("--- ff f5 Default: PASS")

    if readerType != "NEO2":
        result = wait("ff f4 Default Response", 3000)
    elif readerType == "NEO2":
        if readercheck == YES:
            result = wait("ff f4 Default Response (NEO2_SRED)", 3000)
        if readercheck == NO:
            result = wait("ff f4 Default Response (NEO2)", 3000)

    if not result:
        P4 = P4 + 1
        fail_tag(4, "FF F4")
    else:
        log("--- ff f4 Default: PASS")

    if readercheck == NO:
        if readerType != "NEO2":
            result = wait("9f 66 Default Response", 3000)
        elif readerType == "NEO2":
            result = wait("9f 66 Default Response (NEO2)", 3000)

        if not result:
            P4 = P4 + 1
            fail_tag(4, "9F 66")
        else:
            log("--- 9f 66 Default: PASS")

    if readerType != "NEO2":
        result = wait("ff f2 Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff f2 Response (NEO2)", 3000)

    if not result:
        P4 = P4 + 1
        fail_tag(4, "FF F2")
    else:
        log("--- ff f2 Default >>> As spec's definition, 04-09 did not modify this tag.: PASS")

    if readercheck == NO:
        if readerType != "NEO2":
            result = wait("ff f1 Default Response", 3000)
        elif readerType == "NEO2":
            result = wait("ff f1 Default Response (NEO2)", 3000)

        if not result:
            P4 = P4 + 1
            fail_tag(4, "FF F1")
        else:
            log("--- ff f1 Default: PASS")

    if readerType != "NEO2":
        result = wait("ff f3 Response", 3000)
    elif readerType == "NEO2":
        result = wait("ff f3 Response (NEO2)", 3000)

    if not result:
        P4 = P4 + 1
        fail_tag(4, "FF F3")
    else:
        log("--- ff f3 Default >>> As spec's definition, 04-09 did not modify this tag.: PASS")

    if readercheck == NO:
        if readerType != "NEO2":
            result = wait("ff f0 Default Response", 3000)
        elif readerType == "NEO2":
            result = wait("ff f0 Default Response (NEO2)", 3000)

        if readerType == "NEO2":
            result = 0 if result else 1

        if not result:
            P4 = P4 + 1
            fail_tag(4, "FF F0")
        else:
            log("--- ff f0 Default: PASS")

    if readercheck == NO:
        if readerType != "NEO2":
            result = wait("df 63 Default Response", 3000)
        elif readerType == "NEO2":
            result = wait("df 63 Default Response (NEO2)", 3000)

        if readerType == "NEO2":
            result = 0 if result else 1

        if not result:
            P4 = P4 + 1
            fail_tag(4, "DF 63")
        else:
            log("--- df 63 Default: PASS")

    if readerType != "NEO2":
        result = wait("df 64 Default Response", 3000)
    elif readerType == "NEO2":
        result = wait("df 64 Default Response (NEO2)", 3000)

    if readerType == "NEO2":
        result = 0 if result else 1

    if not result:
        P4 = P4 + 1
        fail_tag(4, "DF 64")
    else:
        log("--- df 64 Default: PASS")

    if readerType != "NEO2":
        result = wait("df 65 Default Response", 3000)
    elif readerType == "NEO2":
        if readercheck == YES:
            result = wait("df 65 Default Response (NEO2_SRED)", 3000)
        if readercheck == NO:
            result = wait("df 65 Default Response (NEO2)", 3000)

    if readerType == "NEO2":
        result = 0 if result else 1

    if not result:
        P4 = P4 + 1
        fail_tag(4, "DF 65")
    else:
        log("--- df 65 Default: PASS")

    if readerType != "NEO2":
        result = wait("df 66 Default Response", 3000)
    elif readerType == "NEO2":
        if readercheck == YES:
            result = wait("df 66 Default Response (NEO2_SRED)", 3000)
        if readercheck == NO:
            result = wait("df 66 Default Response (NEO2)", 3000)

    if readerType == "NEO2":
        result = 0 if result else 1

    if not result:
        P4 = P4 + 1
        fail_tag(4, "DF 66")
    else:
        log("--- df 66 Default: PASS")

    if readercheck == NO:
        result = wait("5f 36 Default Response", 3000)

        if not result:
            P4 = P4 + 1
            fail_tag(4, "5F 36")
        else:
            log("--- 5f 36 Default: PASS")

    if readercheck == NO:
        result = wait("9f 09 Default Response", 3000)

        if not result:
            P4 = P4 + 1
            fail_tag(4, "9F 09")
        else:
            log("--- 9f 09 Default: PASS")

    if readercheck == NO:
        result = wait("9f 15 Default Response", 3000)

        if not result:
            P4 = P4 + 1
            fail_tag(4, "9F 15")
        else:
            log("--- 9f 15 Default: PASS")
    result = wait("9f 53 Response", 3000)

    if not result:
        P4 = P4 + 1
        fail_tag(4, "9F 53")
    else:
        log("--- 9f 53 Default >>> As spec's definition, 04-09 did not modify this tag.: PASS")

    if readercheck == NO:
        result = wait("9f 6d Default Response", 3000)

        if not result:
            P4 = P4 + 1
            fail_tag(4, "9F 6D")
        else:
            log("--- 9f 6d Default: PASS")

    if readerType != "NEO2":
        result = wait("df 28 Default Response", 3000)
    elif readerType == "NEO2":
        result = wait("df 28 Default Response (NEO2)", 5000)

    if not result:
        P4 = P4 + 1
        fail_tag(4, "DF 28")
    else:
        log("--- df 28 Default: PASS")

    if readerType != "NEO2":
        result = wait("df 29 Default Response", 3000)
    elif readerType == "NEO2":
        result = wait("df 29 Default Response (NEO2)", 5000)

    if not result:
        P4 = P4 + 1
        fail_tag(4, "DF 29")
    else:
        log("--- df 29 Default: PASS")
else:
    P4 = 1
    fail_tag(4, "Default NVM (04-09)")

if not P4:
    result = 1
else:
    show_phase_fails(4)

if P1 or P2 or P3 or P4:
    result = 0
else:
    result = 1
show_all_fails()
PrintMyResult(result)
summary()
