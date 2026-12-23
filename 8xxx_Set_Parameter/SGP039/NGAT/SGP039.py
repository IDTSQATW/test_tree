# SGP039: converted from SGP039.pts
import re
import time

RetOfStep = True
Result = True

# Command name -> TID in SGP039.txt
TIDS = {
    "Get EMV Parameters": "Get EMV Parameters",
    "Get Default EMV Parameters": "Get Default EMV Parameters",
    "Default NVM": "Default NVM",
    "9f 02": "9f 02",
    "9f 02 Default": "9f 02 Default",
    "9f 03": "9f 03",
    "9f 03 Default": "9f 03 Default",
    "9f 33": "9f 33",
    "9f 33 Default": "9f 33 Default",
    "9f 40": "9f 40",
    "9f 40 Default": "9f 40 Default",
    "9f 1a": "9f 1a",
    "9f 1a Default": "9f 1a Default",
    "9f 1b": "9f 1b",
    "9f 1b Default": "9f 1b Default",
    "9f 35": "9f 35",
    "9f 35 Default": "9f 35 Default",
    "5f 2a": "5f 2a",
    "5f 2a Default": "5f 2a Default",
    "9c": "9c",
    "9c Default": "9c Default",
    "ff fc": "ff fc",
    "ff fc Default": "ff fc Default",
    "ff fd": "ff fd",
    "ff fd Default": "ff fd Default",
    "ff fe": "ff fe",
    "ff fe Default": "ff fe Default",
    "ff ff": "ff ff",
    "ff ff Default": "ff ff Default",
    "ff fb": "ff fb",
    "ff fb Default": "ff fb Default",
    "ff fa": "ff fa",
    "ff fa Default": "ff fa Default",
    "ff f9 ": "ff f9",
    "ff f9 Default": "ff f9 Default",
    "ff f8": "ff f8",
    "ff f8 Default": "ff f8 Default",
    "ff f7 ": "ff f7",
    "ff f7 Default": "ff f7 Default",
    "ff f5 ": "ff f5",
    "ff f5 Default": "ff f5 Default",
    "ff f4": "ff f4",
    "ff f4 Default": "ff f4 Default",
    "9f 66": "9f 66",
    "9f 66 Default": "9f 66 Default",
    "ff f2": "ff f2",
    "ff f2 Default": "ff f2 Default",
    "ff f1": "ff f1",
    "ff f1 Default": "ff f1 Default",
    "9a": "9a",
    "9a Default": "9a Default",
    "ff f3": "ff f3",
    "ff f3 Default": "ff f3 Default",
    "ff f0 ": "ff f0",
    "ff f0 Default": "ff f0 Default",
    "df 63": "df 63",
    "df 63 Default": "df 63 Default",
    "df 64": "df 64",
    "df 64 Default": "df 64 Default",
    "df 65 ": "df 65",
    "df 65 Default": "df 65 Default",
    "df 66 ": "df 66",
    "df 66 Default": "df 66 Default",
    "5f 36": "5f 36",
    "5f 36 Default": "5f 36 Default",
    "9f 09": "9f 09",
    "9f 09 Default": "9f 09 Default",
    "9f 15": "9f 15",
    "9f 15 Default": "9f 15 Default",
    "9f 53": "9f 53",
    "9f 53 Default": "9f 53 Default",
    "9f 6d ": "9f 6d",
    "9f 6d Default": "9f 6d Default",
    "df 28 ": "df 28",
    "df 28 Default": "df 28 Default",
    "df 29": "df 29",
    "df 29 Default": "df 29 Default",
}

# Expected replies
RX = {
    "Set Parameter Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "df 29 Response": "DF 29 03 00 68 B8",
    "df 29 Default Response": "DF 29 03 00 68 E8",
    "9f 02 Response": "9F 02 06 00 00 00 00 10 00",
    "9f 02 Default Response": "9F 02 06 00 00 00 00 00 01",
    "9f 03 Response": "9F 03 06 00 00 00 00 20 00",
    "9f 03 Default Response": "9F 03 06 00 00 00 00 00 00",
    "9f 33 Response": "9F 33 03 00 09 E8",
    "9f 33 Default Response": "9F 33 03 00 08 E8",
    "9f 40 Response": "9F 40 05 60 00 00 30 31",
    "9f 40 Default Response": "9F 40 05 60 00 00 30 00",
    "9f 1a Response": "9F 1A 02 09 78",
    "9f 1a Default Response": "9F 1A 02 08 40",
    "9f 1b Response": "9F 1B 04 00 00 18 00",
    "9f 1b Default Response": "9F 1B 04 00 00 17 70",
    "9f 35 Response": "9F 35 01 26",
    "9f 35 Default Response": "9F 35 01 22",
    "5f 2a Response": "5F 2A 02 09 78",
    "5f 2a Default Response": "5F 2A 02 08 40",
    "9c Response": "9C 01 01",
    "9c Default Response": "9C 01 00",
    "ff fc Response": "FF FC 01 00",
    "ff fc Default Response": "FF FC 01 01",
    "ff fd Response": "FF FD 05 F8 50 AC F8 01",
    "ff fd Default Response": "FF FD 05 F8 50 AC F8 00",
    "ff fe Response": "FF FE 05 F8 50 AC A0 01",
    "ff fe Default Response": "FF FE 05 F8 50 AC A0 00",
    "ff ff Response": "FF FF 05 00 00 00 00 01",
    "ff ff Default Response": "FF FF 05 00 00 00 00 00",
    "ff fb Response": "FF FB 01 02",
    "ff fb Default Response": "FF FB 01 00",
    "ff fa Response": "FF FA 02 00 00",
    "ff fa Default Response": "FF FA 02 03 E8",
    "ff f9 Response": "FF F9 01 02",
    "ff f9 Default Response": "FF F9 01 03",
    "ff f8 Response": "FF F8 01 00",
    "ff f8 Default Response": "FF F8 01 03",
    "ff f7 Response": "FF F7 01 01",
    "ff f7 Default Response": "FF F7 01 02",
    "ff f5 Response": "FF F5 06 00 00 00 00 90 00",
    "ff f5 Default Response": "FF F5 06 00 00 00 00 80 00",
    "ff f4 Response": "FF F4 03 00 00 00",
    "ff f4 Default Response": "FF F4 03 00 06 01",
    "9f 66 Response": "9F 66 04 A0 00 00 00",
    "9f 66 Default Response": "9F 66 04 80 00 40 00",
    "ff f2 Response": "FF F2 08 30 30 30 30 30 30 30 31",
    "ff f2 Default Response": "FF F2 08 30 30 30 30 30 30 30 30",
    "ff f1 Response": "FF F1 06 00 00 00 01 00 01",
    "ff f1 Default Response": "FF F1 06 00 00 00 01 00 00",
    "9a Response": "9A 03 08 11 30",
    "9a Default Response": "9A 03 08 10 31",
    "ff f3 Response": "FF F3 02 04 FF",
    "ff f3 Default Response": "FF F3 02 03 FF",
    "ff f0 Response": "FF F0 03 00 00 01",
    "ff f0 Default Response": "FF F0 03 00 00 00",
    "df 63 Response": "DF 63 01 01",
    "df 63 Default Response": "DF 63 01 00",
    "df 64 Response": "DF 64 01 01",
    "df 64 Default Response": "DF 64 01 00",
    "df 65 Response": "DF 65 01 01",
    "df 65 Default Response": "DF 65 01 00",
    "df 66 Response": "DF 66 01 01",
    "df 66 Default Response": "DF 66 01 00",
    "5f 36 Response": "5F 36 01 01",
    "5f 36 Default Response": "5F 36 01 02",
    "9f 09 Response": "9F 09 02 00 01",
    "9f 09 Default Response": "9F 09 02 00 02",
    "9f 15 Response": "9F 15 02 00 01",
    "9f 15 Default Response": "9F 15 02 00 00",
    "9f 53 Response": "9F 53 01 01",
    "9f 53 Default Response": "9F 53 01 00",
    "9f 6d Response": "9F 6D 02 00 00",
    "9f 6d Default Response": "9F 6D 02 00 01",
    "df 28 Response": "DF 28 03 00 08 B8",
    "df 28 Default Response": "DF 28 03 00 08 E8",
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
prompt2 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SGP039")

if result:
    log("--- 9f 02")
    send(" 9f 02")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- 9f 03")
    send(" 9f 03")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- 9f 33")
    send(" 9f 33")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- 9f 40")
    send(" 9f 40")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- 9f 1a")
    send(" 9f 1a")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- 9f 1b")
    send(" 9f 1b")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- 9f 35")
    send(" 9f 35")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- 5f 2a")
    send(" 5f 2a")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- 9c")
    send(" 9c")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- ff fc")
    send(" ff fc")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- ff fd")
    send(" ff fd")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- ff fe")
    send(" ff fe")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- ff ff")
    send(" ff ff")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- ff fb")
    send(" ff fb")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- ff fa")
    send(" ff fa")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- ff f9")
    send(" ff f9")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- ff f8")
    send(" ff f8")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- ff f7")
    send(" ff f7")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- ff f5")
    send(" ff f5")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- ff f4")
    send(" ff f4")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- 9f 66")
    send(" 9f 66")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- ff f2")
    send(" ff f2")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- ff f1")
    send(" ff f1")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- 9a")
    send(" 9a")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- ff f3")
    send(" ff f3")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- ff f0")
    send(" ff f0")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- df 63")
    send(" df 63")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- df 64")
    send(" df 64")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- df 65")
    send(" df 65")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- df 66")
    send(" df 66")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- 5f 36")
    send(" 5f 36")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- 9f 09")
    send(" 9f 09")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- 9f 15")
    send(" 9f 15")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- 9f 53")
    send(" 9f 53")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- 9f 6d")
    send(" 9f 6d")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- df 28")
    send(" df 28")
    result = wait("Set Parameter Response", 10000)
    pause(200)
    log("--- df 29")
    send(" df 29")
    result = wait("Set Parameter Response", 10000)

if result:
    pause(300)
    log("--- 9f 02")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 02 Response", 10000)

if result:
    pause(300)
    log("--- 9f 03")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 03 Response", 10000)

if result:
    pause(300)
    log("--- 9f 33")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 33 Response", 10000)

if result:
    pause(300)
    log("--- 9f 40")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 40 Response", 10000)

if result:
    pause(300)
    log("--- 9f 1a")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 1a Response", 10000)

if result:
    pause(300)
    log("--- 9f 1b")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 1b Response", 10000)

if result:
    pause(300)
    log("--- 9f 35")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 35 Response", 10000)

if result:
    pause(300)
    log("--- 5f 2a")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("5f 2a Response", 10000)

if result:
    pause(300)
    log("--- 9c")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9c Response", 10000)

if result:
    pause(300)
    log("--- ff fc")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff fc Response", 10000)

if result:
    pause(300)
    log("--- ff fd")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff fd Response", 10000)

if result:
    pause(300)
    log("--- ff fe")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff fe Response", 10000)

if result:
    pause(300)
    log("--- ff ff")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff ff Response", 10000)

if result:
    pause(300)
    log("--- ff fb")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff fb Response", 10000)

if result:
    pause(300)
    log("--- ff fa")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff fa Response", 10000)

if result:
    pause(300)
    log("--- ff f9")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f9 Response", 10000)

if result:
    pause(300)
    log("--- ff f8")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f8 Response", 10000)

if result:
    pause(300)
    log("--- ff f7")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f7 Response", 10000)

if result:
    pause(300)
    log("--- ff f5")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f5 Response", 10000)

if result:
    pause(100)
    log("--- ff f4")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f4 Response", 10000)

if result:
    pause(300)
    log("--- 9f 66")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 66 Response", 10000)

if result:
    pause(300)
    log("--- ff f2")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f2 Response", 10000)

if result:
    pause(300)
    log("--- ff f1")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f1 Response", 10000)

if result:
    pause(300)
    log("--- 9a")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9a Response", 10000)

if result:
    pause(300)
    log("--- ff f3")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f3 Response", 10000)

if result:
    pause(300)
    log("--- ff f0")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f0 Response", 10000)

if result:
    pause(300)
    log("--- df 63")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("df 63 Response", 10000)

if result:
    pause(300)
    log("--- df 64")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("df 64 Response", 10000)

if result:
    pause(300)
    log("--- df 65")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("df 65 Response", 10000)

if result:
    pause(300)
    log("--- df 66")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("df 66 Response", 10000)

if result:
    pause(300)
    log("--- 9f 09")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 09 Response", 10000)

if result:
    pause(300)
    log("--- 9f 15")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 15 Response", 10000)

if result:
    pause(300)
    log("--- 9f 53")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 53 Response", 10000)

if result:
    pause(300)
    log("--- 9f 6d")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 6d Response", 10000)

if result:
    pause(300)
    log("--- df 28")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("df 28 Response", 10000)

if result:
    pause(300)
    log("--- df 29")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("df 29 Response", 10000)

if result:
    prompt2 = "Power cycle the reader, After rebooting Press OK."
    result = message(prompt2, "Test")
log("Reader has rebooted ...")
pause(10000)

if result:
    pause(300)
    log("--- 9f 02")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 02 Response", 10000)

if result:
    pause(300)
    log("--- 9f 03")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 03 Response", 10000)

if result:
    pause(300)
    log("--- 9f 33")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 33 Response", 10000)

if result:
    pause(300)
    log("--- 9f 40")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 40 Response", 10000)

if result:
    pause(300)
    log("--- 9f 1a")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 1a Response", 10000)

if result:
    pause(300)
    log("--- 9f 1b")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 1b Response", 10000)

if result:
    pause(300)
    log("--- 9f 35")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 35 Response", 10000)

if result:
    pause(300)
    log("--- 5f 2a")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("5f 2a Response", 10000)

if result:
    pause(300)
    log("--- 9c")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9c Response", 10000)

if result:
    pause(300)
    log("--- ff fc")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff fc Response", 10000)

if result:
    pause(300)
    log("--- ff fd")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff fd Response", 10000)

if result:
    pause(300)
    log("--- ff fe")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff fe Response", 10000)

if result:
    pause(300)
    log("--- ff ff")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff ff Response", 10000)

if result:
    pause(300)
    log("--- ff fb")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff fb Response", 10000)

if result:
    pause(300)
    log("--- ff fa")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff fa Response", 10000)

if result:
    pause(300)
    log("--- ff f9")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f9 Response", 10000)

if result:
    pause(300)
    log("--- ff f8")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f8 Response", 10000)

if result:
    pause(300)
    log("--- ff f7")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f7 Response", 10000)

if result:
    pause(300)
    log("--- ff f5")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f5 Response", 10000)

if result:
    pause(300)
    log("--- ff f4")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f4 Response", 10000)

if result:
    pause(300)
    log("--- 9f 66")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 66 Response", 10000)

if result:
    pause(300)
    log("--- ff f2")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f2 Response", 10000)

if result:
    pause(300)
    log("--- ff f1")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f1 Response", 10000)

if result:
    pause(300)
    log("--- 9a")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9a Response", 10000)

if result:
    pause(300)
    log("--- ff f3")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f3 Response", 10000)

if result:
    pause(300)
    log("--- ff f0")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f0 Response", 10000)

if result:
    pause(300)
    log("--- df 63")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("df 63 Response", 10000)

if result:
    pause(300)
    log("--- df 64")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("df 64 Response", 10000)

if result:
    pause(300)
    log("--- df 65")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("df 65 Response", 10000)

if result:
    pause(300)
    log("--- df 66")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("df 66 Response", 10000)

if result:
    pause(300)
    log("--- 9f 09")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 09 Response", 10000)

if result:
    pause(300)
    log("--- 9f 15")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 15 Response", 10000)

if result:
    pause(300)
    log("--- 9f 53")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 53 Response", 10000)

if result:
    pause(300)
    log("--- 9f 6d")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 6d Response", 10000)

if result:
    pause(300)
    log("--- df 28")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("df 28 Response", 10000)

if result:
    pause(300)
    log("--- df 29")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("df 29 Response", 10000)

if result:
    pause(300)
    log(" Default NVM")
    send(" Default NVM")
    pause(15000)
    result = wait("Set Parameter Response", 20000)

if result:
    pause(300)
    log("--- 9f 02 Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 02 Default Response", 10000)

if result:
    pause(300)
    log("--- 9f 03 Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 03 Default Response", 10000)

if result:
    pause(300)
    log("--- 9f 33 Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 33 Default Response", 10000)

if result:
    pause(300)
    log("--- 9f 40 Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 40 Default Response", 10000)

if result:
    pause(300)
    log("--- 9f 1a Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 1a Default Response", 10000)

if result:
    pause(300)
    log("--- 9f 1b Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 1b Default Response", 10000)

if result:
    pause(300)
    log("--- 9f 35 Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 35 Default Response", 10000)

if result:
    pause(300)
    log("--- 5f 2a Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("5f 2a Default Response", 10000)

if result:
    pause(300)
    log("--- 9c Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9c Default Response", 10000)

if result:
    pause(300)
    log("--- ff fc Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff fc Default Response", 10000)

if result:
    pause(300)
    log("--- ff fd Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff fd Default Response", 10000)

if result:
    pause(300)
    log("--- ff fe Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff fe Default Response", 10000)

if result:
    pause(300)
    log("--- ff ff Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff ff Default Response", 10000)

if result:
    pause(300)
    log("--- ff fb Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff fb Default Response", 10000)

if result:
    pause(300)
    log("--- ff f5 Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f5 Default Response", 10000)

if result:
    pause(300)
    log("--- ff f4 Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f4 Default Response", 10000)

if result:
    pause(300)
    log("--- 9f 66 Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 66 Default Response", 10000)

if result:
    pause(300)
    log("--- ff f1 Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("ff f1 Default Response", 10000)

if result:
    pause(300)
    log("--- df 63 Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("df 63 Default Response", 10000)

if result:
    pause(300)
    log("--- df 64 Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("df 64 Default Response", 10000)

if result:
    pause(300)
    log("--- df 65 Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("df 65 Default Response", 10000)

if result:
    pause(300)
    log("--- df 66 Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("df 66 Default Response", 10000)

if result:
    pause(300)
    log("--- 9f 09 Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 09 Default Response", 10000)

if result:
    pause(300)
    log("--- 9f 15 Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("9f 15 Default Response", 10000)

if result:
    pause(300)
    log("--- df 28 Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("df 28 Default Response", 10000)

if result:
    pause(300)
    log("--- df 29 Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("df 29 Default Response", 10000)

if result:
    pause(300)
    log("--- 5f 36 Default ")
    log("--- Get EMV Parameters")
    send(" Get EMV Parameters")
    result = wait("5f 36 Default Response", 10000)
    pause(500)
log("The value of result = %s\r\n" % result)
PrintMyResult(result)
summary()
