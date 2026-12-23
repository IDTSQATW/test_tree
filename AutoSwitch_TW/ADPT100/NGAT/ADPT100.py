# ADPT100: converted from ADPT100.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands of ADPT100.txt: name -> (command, timeout in ms)
COMMANDS = {
    "CLT 02-01": ("02 01 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", 4000),
    "CLT 02-40": ("02 40 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", 4000),
    "Set Configuration Global On (NEO2)": ("04 00 DF EE 7C 01 01", 2000),
    "Set Configuration Global Off (NEO2)": ("04 00 DF EE 7C 01 00", 2000),
    "Step 3. GetVersion 1": ("2C 03 90 60 00 00 00", 2000),
    "Step 4. GetVersion 2": ("2C 03 90 AF 00 00 00", 2000),
    "Step 5. GetVersion 3": ("2C 03 90 AF 00 00 00", 2000),
    "Step 6. Select default AID": ("2C 03 00 A4 04 00 07 D2 76 00 00 85 01 00", 2000),
    "Step 7. Auth 1 Get RandA": ("2C 03 90 0A 00 00 01 00 00", 2000),
    "Step 8. Authenticate": ("2C 03 90 AF 00 00 10 89 B0 7B 35 A1 B3 F4 7E A3 55 F7 0C 7B CB 81 50 00", 2000),
    "Step 9. Select APP 000000": ("2C 03 90 5A 00 00 03 00 00 00 00", 2000),
    "Step 10. Create App 000111 with KeySetting 0F and 01 Key": ("2C 03 90 CA 00 00 05 00 01 11 0F 01 00", 2000),
    "Step 11. Select APP 000111": ("2C 03 90 5A 00 00 03 00 01 11 00", 2000),
    "Step 12. Create a Plain Text with ID 01, size 100000": ("2C 03 90 CD 00 00 07 01 00 EE EE 10 00 00 00", 2000),
    "Step 13. Write Data AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD": ("2C 03 90 3D 00 00 17 01 00 00 00 10 00 00 AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD 00", 2000),
    "Step 14. Read file 01, no offset , no size": ("2C 03 90 BD 00 00 07 01 00 00 00 00 00 00 00", 2000),
    ">>>>> Set PT mode OFF >>>>>>>>>>>>>>>": ("2C 01 00", 10000),
    "60-16 Contact Set ICS Identification (02 = Default)": ("60 16 02", 5000),
    "60-16 Contact Set ICS Identification (04)": ("60 16 04", 5000),
    "60-03 Contact Set Application Data (VISA)": ("60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", 5000),
    "60-06 Contact Set Terminal Data 2C": ("60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", 5000),
    "60-06 4C config": ("60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", 5000),
    "Raw 2C 01 00": ("2C 01 00", 5000),
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "pt resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "2c cmd 00 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "write data resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 91 00 31 76",
    "read data resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 12 AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD 91 00 0E 9C",
    "Tag DFEC0F (01)": "DF EC 0F ?? 01 44 03 20 07 04 9B 4C FA 22 2A 80 75 77 81 02 80",
    "02-01 resp": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? 27 90 00 00",
    "02-40 resp": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? FF EE 1F 04 27 90 00 00",
    "02-40 resp (NEO3)": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? ** ** ** ** ** ** DF EE 02 04 27 90 00 00",
    "02 50 (NEO4)": "56 69 56 4F 74 65 63 68 32 00 02 50",
}

YES = 6
NO = 7

replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at, quiet_until, pending
    if not pending:
        clear_replies()
    pending = False
    body, timeout = COMMANDS[name]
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
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. Checks the replies since the last send(), then listens up to limit_ms.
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


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = " ".join(re.findall("..", "".join(str(reply).upper().split()))) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that arrived before this command do not count any more
    for i in range(20):
        if not poll(50):
            break
    del replies[:]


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


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def inputbox(prompt, title="", default=""):
    # Ask the operator to type a value
    import clr
    clr.AddReference("Microsoft.VisualBasic")
    from Microsoft.VisualBasic import Interaction
    return Interaction.InputBox(prompt, title, default, -1, -1)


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
    # ?? = any byte, ** = optional byte
    pattern = pattern.replace("??", "..") + " "
    pattern = re.sub(r"(?:\*\* )+", lambda m: "(?:.. ){0,%d}" % (len(m.group()) // 3), pattern)
    return re.search(pattern, reply + " ") is not None


def DesfireProcess():
    global result

    if result:
        log("--- GetVersion 1")
        send("Step 3. GetVersion 1")
        result = wait("2c cmd 00 resp", 2000)
        pause(200)

    if result:
        log("--- GetVersion 2")
        send("Step 4. GetVersion 2")
        result = wait("2c cmd 00 resp", 2000)
        pause(200)

    if result:
        log("--- GetVersion 3")
        send("Step 5. GetVersion 3")
        result = wait("2c cmd 00 resp", 2000)
        pause(200)

    if result:
        log("--- Select default AID")
        send("Step 6. Select default AID")
        result = wait("2c cmd 00 resp", 2000)
        pause(200)

    if result:
        log("--- Auth 1 Get RandA")
        send("Step 7. Auth 1 Get RandA")
        result = wait("2c cmd 00 resp", 2000)
        pause(200)

    if result:
        log("--- Authenticate")
        send("Step 8. Authenticate")
        result = wait("2c cmd 00 resp", 2000)
        pause(200)

    if result:
        log("--- Select APP 000000")
        send("Step 9. Select APP 000000")
        result = wait("2c cmd 00 resp", 2000)
        pause(200)

    if result:
        log("--- Create App 000111 with KeySetting 0F and 01 Key")
        send("Step 10. Create App 000111 with KeySetting 0F and 01 Key")
        result = wait("2c cmd 00 resp", 2000)
        pause(200)

    if result:
        log("--- Select APP 000111")
        send("Step 11. Select APP 000111")
        result = wait("2c cmd 00 resp", 2000)
        pause(200)

    if result:
        log("--- Create a Plain Text with ID 01, size 100000")
        send("Step 12. Create a Plain Text with ID 01, size 100000")
        result = wait("2c cmd 00 resp", 2000)
        pause(200)

    if result:
        log("--- Write Data  AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD")
        send("Step 13. Write Data AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD")
        result = wait("write data resp", 2000)
        pause(200)

    if result:
        log("--- Read file 01, no offset , no size")
        send("Step 14. Read file 01, no offset , no size")
        result = wait("read data resp", 2000)
        pause(200)

    if result:
        log("--- PassThrough Stop")
        send(">>>>> Set PT mode OFF >>>>>>>>>>>>>>>")
        result = wait("pt resp", 10000)
        message("Remove the card")
    else:
        log("--- PassThrough Stop")
        send(">>>>> Set PT mode OFF >>>>>>>>>>>>>>>")
        pause(200)
        message("Remove the card")


result = 1
atcmd = 0
readercheck = 0
resultignore = 0
TD = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT100")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
readercheck = yes_no("Is this NEO4 project?")
TD = inputbox("Which CT terminal data do u want to load?\r\n1 -- 2C\r\n2 -- 4C", "0")

if TD == "1":
    log("--- 60-16 Contact Set ICS Identification = 02")
    send("60-16 Contact Set ICS Identification (02 = Default)")
    pause(200)
    log("--- 60-06 Contact Set Terminal Data: 2C")
    send("60-06 Contact Set Terminal Data 2C")
    pause(200)
elif TD == "2":
    log("--- 60-16 Contact Set ICS Identification = 04")
    send("60-16 Contact Set ICS Identification (04)")
    pause(200)
    log("--- 60-06 Contact Set Terminal Data: 4C")
    send("60-06 4C config")
    pause(200)
log("--- 60-03 Contact Set Application Data (VISA)")
send("60-03 Contact Set Application Data (VISA)")
pause(200)
send("Raw 2C 01 00")
pause(200)
send("Set Configuration Global On (NEO2)")
result = wait("04 00", 2000)
atcmd = yes_no("Does reader support cmd 02-01?")

if atcmd == YES:
    if result:
        message("Place Mifare DESFire EV1 2K card on reader and then click OK")
        log("--- cmd 02-01")
        send("CLT 02-01")

        if readercheck == NO:
            result = wait("02-01 resp", 4000)

        if readercheck == YES:
            result = wait("02 50 (NEO4)", 4000)

        if result:
            result = wait("Tag DFEC0F (01)", 4000)
        pause(200)

        if result:
            DesfireProcess()
atcmd = yes_no("Does reader support cmd 02-40?")

if atcmd == YES:
    if result:
        message("Place Mifare DESFire EV1 2K card on reader and then click OK")
        log("--- cmd 02-40")
        send("CLT 02-40")

        if readercheck == NO:
            if readerType != "NEO2":
                result = wait("02-40 resp", 4000)

            if readerType == "NEO2":
                result = wait("02-40 resp (NEO3)", 4000)
        elif readercheck == YES:
            result = wait("02 50 (NEO4)", 4000)

        if result:
            result = wait("Tag DFEC0F (01)", 4000)
        pause(200)

        if result:
            DesfireProcess()

if not result:
    log("--- PassThrough Stop")
    send(">>>>> Set PT mode OFF >>>>>>>>>>>>>>>")
    pause(200)
send("Set Configuration Global Off (NEO2)")
resultignore = wait("04 00", 2000)

if not result:
    fail("Final result = FAILED")
summary()
