# ICD007: converted from ICD007.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in ICD007.txt
TIDS = {
    "CLT 02-01": "CLT 02-01",
    "CLT 02-40": "CLT 02-40",
    "set ICD (3 attempts) (NEO2)": "set ICD (3 attempts) (NEO2)",
    "set ICD (3 attempts)": "set ICD (3 attempts)",
    ">>>>> Set PT mode ON >>>>>>>>>>>>>>>": ">>>>> Set PT mode ON >>>>>>>>>>>>>>>",
    "Set Configuration Global On (NEO2)": "Set Configuration Global On (NEO2)",
    "Set Configuration Global Off (NEO2)": "Set Configuration Global Off (NEO2)",
    "Step 2. Poll for token": "Step 2. Poll for token",
    "Step 3. GetVersion 1": "Step 3. GetVersion 1",
    "Step 4. GetVersion 2": "Step 4. GetVersion 2",
    "Step 5. GetVersion 3": "Step 5. GetVersion 3",
    "Step 6. Select default AID": "Step 6. Select default AID",
    "Step 7. Auth 1 Get RandA": "Step 7. Auth 1 Get RandA",
    "Step 8. Authenticate": "Step 8. Authenticate",
    "Step 9. Select APP 000000": "Step 9. Select APP 000000",
    "Step 10. Create App 000111 with KeySetting 0F and 01 Key": "Step 10. Create App 000111 with KeySetting 0F and 01 Key",
    "*** Get List of APP": "*** Get List of APP",
    "Step 11. Select APP 000111": "Step 11. Select APP 000111",
    "Step 12. Create a Plain Text with ID 01, size 100000": "Step 12. Create a Plain Text with ID 01, size 100000",
    "*** Get File ID.": "*** Get File ID.",
    "Step 13. Write Data  AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD": "Step 13. Write Data AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD",
    "Step 14. Read file 01, no offset , no size": "Step 14. Read file 01, no offset , no size",
    ">>>>> Set PT mode OFF >>>>>>>>>>>>>>>": ">>>>> Set PT mode OFF >>>>>>>>>>>>>>>",
    "RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38": "Raw 2C 01 00",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "pt resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "poll token resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 08 01",
    "poll token resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 08 0E",
    "2c cmd 00 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "write data resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 91 00 31 76",
    "read data resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 12 AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD 91 00 0E 9C",
    "Tag DFEC0F (01)": "DF EC 0F ?? 01 44 03 20 07 04 9B 4C FA 22 2A 80 75 77 81 02 80",
    "02-01 resp": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? 27 90 00 00",
    "02-40 resp": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? FF EE 1F 04 27 90 00 00",
    "02-40 resp (NEO3)": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? ** ** ** ** ** ** DF EE 02 04 27 90 00 00",
    "02-40 resp (NEO4)": "56 69 56 4F 74 65 63 68 32 00 02 50",
    "Tag DFEC0F (01) any": "DF EC 0F ?? 01 44 03 20 07",
    "Collision detected resp": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? FF EE 1F 04 21 00 00 00",
    "Collision detected resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? ** ** ** ** ** ** DF EE 02 04 21 00 00 00",
    "generic 04-xx positive resp": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
}
YES = 6
NO = 7
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in ICD007.txt
COMMANDS = {
    "CLT 02-01": ("02 01 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", 5000),
    "CLT 02-40": ("02 40 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", 6000),
    "set ICD (3 attempts) (NEO2)": ("04 00 DF EE 7F 01 03", 6000),
    "set ICD (3 attempts)": ("04 00 DF 7F 01 03", 6000),
    ">>>>> Set PT mode ON >>>>>>>>>>>>>>>": ("2C 01 01", 5000),
    "Set Configuration Global On (NEO2)": ("04 00 DF EE 7C 01 01", 2000),
    "Set Configuration Global Off (NEO2)": ("04 00 DF EE 7C 01 00", 2000),
    "Step 2. Poll for token": ("2C 02 00 C8", 5000),
    "Step 3. GetVersion 1": ("2C 03 90 60 00 00 00", 5000),
    "Step 4. GetVersion 2": ("2C 03 90 AF 00 00 00", 5000),
    "Step 5. GetVersion 3": ("2C 03 90 AF 00 00 00", 5000),
    "Step 6. Select default AID": ("2C 03 00 A4 04 00 07 D2 76 00 00 85 01 00", 5000),
    "Step 7. Auth 1 Get RandA": ("2C 03 90 0A 00 00 01 00 00", 5000),
    "Step 8. Authenticate": ("2C 03 90 AF 00 00 10 89 B0 7B 35 A1 B3 F4 7E A3 55 F7 0C 7B CB 81 50 00", 5000),
    "Step 9. Select APP 000000": ("2C 03 90 5A 00 00 03 00 00 00 00", 5000),
    "Step 10. Create App 000111 with KeySetting 0F and 01 Key": ("2C 03 90 CA 00 00 05 00 01 11 0F 01 00", 5000),
    "*** Get List of APP": ("2C 03 90 6A 00 00 00", 5000),
    "Step 11. Select APP 000111": ("2C 03 90 5A 00 00 03 00 01 11 00", 5000),
    "Step 12. Create a Plain Text with ID 01, size 100000": ("2C 03 90 CD 00 00 07 01 00 EE EE 10 00 00 00", 5000),
    "*** Get File ID.": ("2C 03 90 6F 00 00 00", 5000),
    "Step 13. Write Data AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD": ("2C 03 90 3D 00 00 17 01 00 00 00 10 00 00 AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD 00", 5000),
    "Step 14. Read file 01, no offset , no size": ("2C 03 90 BD 00 00 07 01 00 00 00 00 00 00 00", 5000),
    ">>>>> Set PT mode OFF >>>>>>>>>>>>>>>": ("2C 01 00", 10000),
    "Raw 2C 01 00": ("2C 01 00", 5000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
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


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = " ".join(str(reply).upper().split()) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that arrived before this command do not count any more
    for i in range(20):
        if not poll(50):
            break
    del replies[:]


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at, quiet_until, pending
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    if not pending:
        clear_replies()
    pending = False
    body, timeout = COMMANDS[TIDS[key]]
    timeout = min(timeout, 20000)       # a very long SendIOCommand can hang
    sent_at = watch.Elapsed.TotalMilliseconds
    DL.SendIOCommand("IDG", body, timeout, 1)
    spent_ms = watch.Elapsed.TotalMilliseconds - sent_at
    got = []
    if spent_ms < timeout:              # else: no reply, the RX slots still hold the previous one
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            got.append(" ".join(str(reply).upper().split()))
    replies.extend(got)
    if got:
        sent_at = None
    else:
        quiet_until = watch.Elapsed.TotalMilliseconds + 3000
        DL.SetWindowText("Orange", "[" + key + "] no response")


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. Checks the replies since the last send(), then listens up to limit_ms.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    pattern = RX[name]
    now = watch.Elapsed.TotalMilliseconds
    end = (now if sent_at is None else sent_at) + limit_ms
    if len([r for r in replies if matches(r, pattern)]) >= count:
        DL.SetWindowText("Green", "[" + name + "] received in %d ms (limit %d ms)" % (int(spent_ms), int(limit_ms)))
        return 1
    while watch.Elapsed.TotalMilliseconds < end:
        reply = poll(100)
        if not reply:
            time.sleep(0.01)
            continue
        replies.append(reply)
        if len([r for r in replies if matches(r, pattern)]) >= count:
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
    DL.SetWindowText("Orange", "[" + name + "] not received (limit %d ms)" % int(limit_ms))
    return 0


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def message(text, title=""):
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again
    return 1


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    answer = DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again
    if answer == 1:
        return YES
    return NO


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
    # a run of optional bytes is written as {0,n}: single optional groups make a failed search extremely slow
    import re
    from itertools import groupby
    rx = ""
    for byte, run in groupby(pattern.split()):
        n = len(list(run))
        if byte == "??":
            rx += "(?:[0-9A-F]{2} ?){%d}" % n
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?){0,%d}" % n
        else:
            rx += (byte + " ?") * n
    return re.search(rx, reply + " ") is not None


result = 1
errCnt = 0
i = 0
readercheck = 0
resultignore = 0
vbyesonly = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ICD007")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Is this NEO4 project?")
send("RAW 56 69 56 4F 74 65 63 68 32 00 2C 01 00 01 00 0D 38")
pause(1000)
send("Set Configuration Global On (NEO2)")
result = wait("04 00", 2000)

if result:
    log("set ICD (3 attempts) ")

    if readerType != "NEO2":
        send("set ICD (3 attempts)")

    if readerType == "NEO2":
        send("set ICD (3 attempts) (NEO2)")
    result = wait("generic 04-xx positive resp", 6000)

for i in range(1, 4):
    if result:
        message("Place 2 Mifare DESFire EV1 2K cards on reader --> Click OK")
        log("--- cmd 02-40")
        send("CLT 02-40")
        pause(3000)

        if readerType != "NEO2":
            result = wait("Collision detected resp", 5000)

        if readerType == "NEO2":
            result = wait("Collision detected resp (NEO2)", 5000)
        message("Remove 2 cards --> Click OK --> Tap 1 card")
        log("--- cmd 02-40")
        send("CLT 02-40")

        if readercheck == NO:
            if readerType != "NEO2":
                result = wait("02-40 resp", 6000)

            if readerType == "NEO2":
                result = wait("02-40 resp (NEO3)", 6000)
        elif readercheck == YES:
            result = wait("02-40 resp (NEO4)", 6000)

        if result:
            result = wait("Tag DFEC0F (01) any", 6000)
        pause(100)

    if result:
        log("--- PassThrough Stop")
        send(">>>>> Set PT mode OFF >>>>>>>>>>>>>>>")
        result = wait("pt resp", 10000)
        message("Remove the card")
    else:
        log("--- PassThrough Stop")
        send(">>>>> Set PT mode OFF >>>>>>>>>>>>>>>")
        pause(1000)
        message("Remove the card")
send("Set Configuration Global Off (NEO2)")
resultignore = wait("04 00", 2000)
PrintMyResult(result)
summary()
