# SGP201: converted from SGP201.pts
# The commands and their timeouts are in SGP201.txt.
import re

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Set Parameter Response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Set poll mode resp": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "get cfg MC AID resp": "FF E4 01 01 9F 06 07 A0 00 00 00 04 10 10 FF E1 01 01 FF E5 01 10 FF E9 0C 02 00 01 02 01 02 02 09 03 02 20 04 FF EA 01 02 FF E3 01 40",
    "get cfg maestro AID resp": "FF E4 01 05 9F 06 07 A0 00 00 00 04 30 60 FF E1 01 01 FF E5 01 10 FF E9 0C 02 00 05 02 01 06 02 09 07 02 20 08 FF EA 01 02 FF E3 01 40",
    "get cfg MC test AID resp": "FF E4 01 09 9F 06 05 B0 12 34 56 78 FF E2 01 03 FF E1 01 01 FF E5 01 10 FF E9 0C 02 00 09 02 01 0A 02 09 0B 02 20 0C FF EA 01 02 FF E3 01 40",
    "get cfg grp1 resp": "FF E4 01 01 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 00 10 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp2 resp": "FF E4 01 02 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 02 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 14 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp3 resp": "FF E4 01 03 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 02 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp4 resp": "FF E4 01 04 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 02 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp5 resp": "FF E4 01 05 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 06 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 03 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp6 resp": "FF E4 01 06 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 06 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 03 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 14 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp7 resp": "FF E4 01 07 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 06 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 03 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp8 resp": "FF E4 01 08 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 06 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 03 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp9 resp": "FF E4 01 09 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 00 10 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp10 resp": "FF E4 01 0A 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 01 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 14 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp11 resp": "FF E4 01 0B 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 01 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
    "get cfg grp12 resp": "FF E4 01 0C 5F 57 00 9F 01 00 DF 28 03 00 08 08 DF 29 03 00 60 08 FF F2 08 30 30 30 30 30 30 30 30 FF FC 01 04 DF 81 1E 01 10 DF 81 2C 01 00 DF 81 1C 02 00 00 9F 15 02 11 11 9F 16 00 9F 4E 00 9F 7E 00 9F 1B 04 00 00 27 10 DF 81 24 06 00 00 00 03 00 00 DF 81 25 06 00 00 00 05 00 00 FF F5 06 00 00 00 01 00 00 FF FD 05 00 00 00 00 00 FF FE 05 00 00 00 00 00 FF FF 05 00 00 00 00 00 9F 33 03 00 08 08 9F 1A 02 00 56 9F 1C 00 9F 35 01 22 9A 03 FF FF FF 5F 2A 02 09 78 5F 36 01 02 9F 21 03 FF FF FF FF F8 01 03 FF FB 01 00",
}
replies = []         # replies of the last command
check_point = []


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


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

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SGP201")

if result:
    log("--- Set param to Default")
    send("Set param to Default")
    result = wait("Set Parameter Response", 15000)

if result:
    log("--- set POD")
    send("set POD")
    result = wait("Set poll mode resp", 10000)

if result:
    log("--- set param (04-00)")
    send("set param (04-00)")
    result = wait("Set Parameter Response", 10000)

if result:
    log("--- del cfg AIDs")
    send("del cfg AIDs")
    result = wait("Set Parameter Response", 10000)

if result:
    log("--- set cfg grp0")
    send("set cfg grp0")
    result = wait("Set Parameter Response", 10000)

if result:
    log("--- set cfg grp1 (MC payment)")
    send("set cfg grp1 (MC payment)")
    result = wait("Set Parameter Response", 10000)

if result:
    log("--- set cfg grp2 (MC cash)")
    send("set cfg grp2 (MC cash)")
    result = wait("Set Parameter Response", 10000)

if result:
    log("--- set cfg grp3 (MC cashback)")
    send("set cfg grp3 (MC cashback)")
    result = wait("Set Parameter Response", 10000)

if result:
    log("--- set cfg grp4 (MC refund)")
    send("set cfg grp4 (MC refund)")
    result = wait("Set Parameter Response", 10000)

if result:
    log("--- set cfg grp5 (maestro payment)")
    send("set cfg grp5 (maestro payment)")
    result = wait("Set Parameter Response", 10000)

if result:
    log("--- set cfg grp6 (maestro cash)")
    send("set cfg grp6 (maestro cash)")
    result = wait("Set Parameter Response", 10000)

if result:
    log("--- set cfg grp7 (maestro cashback)")
    send("set cfg grp7 (maestro cashback)")
    result = wait("Set Parameter Response", 10000)

if result:
    log("--- set cfg grp8 (maestro refund)")
    send("set cfg grp8 (maestro refund)")
    result = wait("Set Parameter Response", 10000)

if result:
    log("--- set cfg grp9 (MC test payment)")
    send("set cfg grp9 (MC test payment)")
    result = wait("Set Parameter Response", 10000)

if result:
    log("--- set cfg grrp10 (MC test cash)")
    send("set cfg grrp10 (MC test cash)")
    result = wait("Set Parameter Response", 10000)

if result:
    log("--- set cfg grp11 (MC test cashback)")
    send("set cfg grp11 (MC test cashback)")
    result = wait("Set Parameter Response", 10000)

if result:
    log("--- set cfg grp12 (MC test refund)")
    send("set cfg grp12 (MC test refund)")
    result = wait("Set Parameter Response", 10000)

if result:
    log("--- set MC AID on grp1")
    send("set MC AID on grp1")
    result = wait("Set Parameter Response", 10000)

if result:
    log("--- set maestro AID on grp5")
    send("set maestro AID on grp5")
    result = wait("Set Parameter Response", 10000)

if result:
    log("--- set MC test AID on grp9")
    send("set MC test AID on grp9")
    result = wait("Set Parameter Response", 10000)

if result:
    log("--- get cfg MC AID")
    send("get cfg MC AID")
    result = wait("get cfg MC AID resp", 10000)

if result:
    log("--- get cfg maestro AID")
    send("get cfg maestro AID")
    result = wait("get cfg maestro AID resp", 10000)

if result:
    log("--- get cfg MC test AID")
    send("get cfg MC test AID")
    result = wait("get cfg MC test AID resp", 10000)

if result:
    log("--- get cfg grp1")
    send("get cfg grp1")
    result = wait("get cfg grp1 resp", 10000)

if result:
    log("--- get cfg grp2")
    send("get cfg grp2")
    result = wait("get cfg grp2 resp", 10000)

if result:
    log("--- get cfg grp3")
    send("get cfg grp3")
    result = wait("get cfg grp3 resp", 10000)

if result:
    log("--- get cfg grp4")
    send("get cfg grp4")
    result = wait("get cfg grp4 resp", 10000)

if result:
    log("--- get cfg grp5")
    send("get cfg grp5")
    result = wait("get cfg grp5 resp", 10000)

if result:
    log("--- get cfg grp6")
    send("get cfg grp6")
    result = wait("get cfg grp6 resp", 10000)

if result:
    log("--- get cfg grp7")
    send("get cfg grp7")
    result = wait("get cfg grp7 resp", 10000)

if result:
    log("--- get cfg grp8")
    send("get cfg grp8")
    result = wait("get cfg grp8 resp", 10000)

if result:
    log("--- get cfg grp9")
    send("get cfg grp9")
    result = wait("get cfg grp9 resp", 10000)

if result:
    log("--- get cfg grp10")
    send("get cfg grp10")
    result = wait("get cfg grp10 resp", 10000)

if result:
    log("--- get cfg grp11")
    send("get cfg grp11")
    result = wait("get cfg grp11 resp", 10000)

if result:
    log("--- get cfg grp12")
    send("get cfg grp12")
    result = wait("get cfg grp12 resp", 10000)
PrintMyResult(result)
summary()
