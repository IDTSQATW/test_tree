# EGN26-1
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in EGN26-1.txt)
COMMANDS = {
    "Erase All Key (83-00)": "83 00",
    "Load Plaintext Key - command 1 (80-00)": "80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30",
    "Load Plaintext Key - command 2 (80-00)": "80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30",
    "Load Encrypted KPK (80-01)": "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39",
    "Enter DUKPT Key (81-00)": "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33",
    "Enable Data Encryption (C7-36)": "C7 36 03",
    "Activate Transaction (02-40) - 9F02": "02 40 0A 9F 02 06 00 00 00 00 10 00",
    "Activate Transaction (02-40) - 9F02_MSR only": "02 40 0A 9F 02 06 00 00 00 00 10 00 DF EF 37 01 01",
    "60-10": "60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40",
    "60-11": "60 11 00 00 78",
    "60-12": "60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30",
}

# Expected replies
RX = {
    "83-00 ok resp": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "80-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "81-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "FFEE12": "FF EE 12 0A",
    "FFEE12 (NEO2)": "DF EE 12 0A",
    "msr-ksn": "03 9F 39 01",
    "USE CHIP READER": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 0E 1C 02 00 00 00 77 C8",
    "USE MAGSTRIPE": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 13 1C 02 00 00 00 23 0F",
}

YES = 6
NO = 7

replies = []         # replies of the last command
quiet_until = 0
received = ""        # everything received since clear_replies()
no_reply_since = None
watch = Stopwatch.StartNew()


def send(name, timeout_ms):
    # SendIOCommand is used because SendCommand can fail after a command without reply
    global received, no_reply_since, quiet_until
    start = now_ms()
    DL.SendIOCommand("IDG", COMMANDS[name], timeout_ms, 1)
    del replies[:]
    if now_ms() - start < timeout_ms:       # else: no reply, the slots still hold the previous one
        read_replies()
    received += " " + " ".join(replies)
    if replies:
        no_reply_since = None
        quiet_until = 0
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
        no_reply_since = start
        quiet_until = now_ms() + 3000


def wait(name, limit_ms):
    # 1 = expected reply received since clear_replies(), 0 = not.
    # Keeps listening for limit_ms; after a send without reply the time already waited counts.
    global received
    end = (now_ms() if no_reply_since is None else no_reply_since) + limit_ms
    while not matches(received, RX[name]):
        if now_ms() >= end:
            DL.SetWindowText("Orange", "[" + name + "] not received (" + str(limit_ms) + " ms)")
            return 0
        reply = poll(100)
        if reply:
            received += " " + reply
            replies.append(reply)
        else:
            time.sleep(0.01)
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


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = spaced(reply) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that already arrived do not count any more
    global received
    for i in range(20):
        if not poll(50):
            break
    received = ""


def message(text, title=""):
    global no_reply_since
    left = quiet_until - now_ms()
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    no_reply_since = None               # the operator did something: listen the full time again
    return 1


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    global no_reply_since
    left = quiet_until - now_ms()
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    answer = DL.ShowMessageBox(title, text, 0)
    no_reply_since = None               # the operator did something: listen the full time again
    return YES if answer == 1 else NO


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


def spaced(reply):
    # GetResponse gives "5669..." : change it to "56 69 ..."
    return " ".join(re.findall("..", "".join(str(reply).upper().split())))


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    return pattern in reply


# =====================================================================
#  Converted from EGN26-1.pts
# =====================================================================
result = 1
countf = 0
finalcount = 0
hwcheck = ""
i = 0
msrcheck = 0
readercheck = 0
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN26-1")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    msrcheck = yes_no("Does the reader support MSR?")
    if readerType != "NEO2":
        if result:
            clear_replies()
            log("--- Erase All Key (83-00)")
            send("Erase All Key (83-00)", 2000)
            result = wait("83-00 ok resp", 2000)
            pause(300)
            if result:
                clear_replies()
                log("--- Load KPK")
                send("Load Plaintext Key - command 1 (80-00)", 2000)
                result = wait("80-xx ok resp", 2000)
                pause(300)
                if result:
                    clear_replies()
                    send("Load Plaintext Key - command 2 (80-00)", 2000)
                    result = wait("80-xx ok resp", 2000)
                    pause(300)
                    if result:
                        clear_replies()
                        send("Load Encrypted KPK (80-01)", 2000)
                        result = wait("80-xx ok resp", 2000)
                        pause(300)
                        if result:
                            clear_replies()
                            log("--- Load DUKPT key")
                            send("Enter DUKPT Key (81-00)", 2000)
                            result = wait("81-xx ok resp", 2000)
                            pause(300)
        if result:
            clear_replies()
            log("--- Enable Data Encryption  (C7-36)")
            send("Enable Data Encryption (C7-36)", 5000)
            result = wait("C7-xx ok resp", 5000)
    else:
        readercheck = yes_no("Does reader has data key & encryption on (03)?")
        if readercheck == NO:
            result = 0
    if readerType != "NEO2" or readercheck == YES:
        if result:
            hwcheck = inputbox("Which interface do u want to verify:\r\n\r\n1) CL\r\n2) CT\r\n3) MSR\r\n\r\n4) EXIT", "0", "4")
            while not (hwcheck == "4"):
                if hwcheck == "1":
                    countf = 0
                    result = 1
                    for i in range(1, 4):
                        if result:
                            message("Click OK --> Tap any bank card")
                            clear_replies()
                            log("--- Activate Transaction (02-40): Tap card")
                            send("Activate Transaction (02-40) - 9F02", 10000)
                            if readerType != "NEO2":
                                result = wait("FFEE12", 10000)
                            else:
                                result = wait("FFEE12 (NEO2)", 10000)
                            pause(2000)
                        else:
                            countf = countf + 1
                    if not countf:
                        usercheck = yes_no("Can KSN work per transaction? (to increase progressively)")
                        if usercheck == NO:
                            finalcount = 1
                    else:
                        finalcount = 1
                if hwcheck == "2":
                    countf = 0
                    result = 1
                    for i in range(1, 4):
                        if result:
                            message("Click OK --> Insert T=0 card")
                            clear_replies()
                            log("--- Contact Start Transaction (60-10)")
                            send("60-10", 10000)
                            if readerType != "NEO2":
                                result = wait("FFEE12", 10000)
                            else:
                                result = wait("FFEE12 (NEO2)", 10000)
                            pause(2000)
                            if result:
                                clear_replies()
                                send("60-11", 5000)
                                if readerType != "NEO2":
                                    result = wait("FFEE12", 5000)
                                pause(2000)
                                if result:
                                    clear_replies()
                                    send("60-12", 5000)
                                    if readerType != "NEO2":
                                        result = wait("FFEE12", 5000)
                                    pause(2000)
                                else:
                                    countf = countf + 1
                            else:
                                countf = countf + 1
                            message("Remove card, click OK")
                        else:
                            countf = countf + 1
                    if not countf:
                        usercheck = yes_no("Can KSN work per transaction? (to increase progressively)")
                        if usercheck == NO:
                            finalcount = 1
                    else:
                        finalcount = 1
                    countf = 0
                    result = 1
                    if msrcheck == YES:
                        for i in range(1, 4):
                            if result:
                                message("Click OK --> Swipe T=0 card")
                                clear_replies()
                                log("--- Contact Start Transaction (60-10)")
                                send("60-10", 10000)
                                if readerType != "NEO2":
                                    result = wait("USE CHIP READER", 10000)
                                if result:
                                    message("Click OK --> Insert T=0 card")
                                    if readerType != "NEO2":
                                        result = wait("FFEE12", 10000)
                                    else:
                                        result = wait("FFEE12 (NEO2)", 10000)
                                    pause(2000)
                                    if result:
                                        clear_replies()
                                        send("60-11", 5000)
                                        if readerType != "NEO2":
                                            result = wait("FFEE12", 5000)
                                        pause(2000)
                                        if result:
                                            clear_replies()
                                            send("60-12", 5000)
                                            if readerType != "NEO2":
                                                result = wait("FFEE12", 5000)
                                            pause(2000)
                                        else:
                                            countf = countf + 1
                                    else:
                                        countf = countf + 1
                                    message("Remove card, click OK")
                                else:
                                    countf = countf + 1
                            else:
                                countf = countf + 1
                        if not countf:
                            usercheck = yes_no("Can KSN work per transaction? (to increase progressively)")
                            if usercheck == NO:
                                finalcount = 1
                        else:
                            finalcount = 1
                    countf = 0
                    result = 1
                    if msrcheck == YES:
                        for i in range(1, 4):
                            if result:
                                message("Click OK --> Swipe T=0 card")
                                clear_replies()
                                log("--- Contact Start Transaction (60-10)")
                                send("60-10", 10000)
                                if readerType != "NEO2":
                                    result = wait("USE CHIP READER", 10000)
                                if result:
                                    message("Click OK --> Insert T=0 card that can NOT be powered on")
                                    if readerType != "NEO2":
                                        result = wait("USE MAGSTRIPE", 10000)
                                    if result:
                                        message("Click OK --> Swipe T=0 card")
                                        result = wait("msr-ksn", 10000)
                                        pause(5000)
                                    else:
                                        countf = countf + 1
                                else:
                                    countf = countf + 1
                            else:
                                countf = countf + 1
                        if not countf:
                            usercheck = yes_no("Can KSN work per transaction? (to increase progressively)")
                            if usercheck == NO:
                                finalcount = 1
                        else:
                            finalcount = 1
                if hwcheck == "3":
                    countf = 0
                    result = 1
                    for i in range(1, 4):
                        if result:
                            message("Click OK --> Swipe any bank card")
                            clear_replies()
                            log("--- Activate Transaction (02-40): Swipe card")
                            send("Activate Transaction (02-40) - 9F02_MSR only", 10000)
                            result = wait("msr-ksn", 10000)
                            pause(3000)
                        else:
                            countf = countf + 1
                    if not countf:
                        usercheck = yes_no("Can KSN work per transaction? (to increase progressively)")
                        if usercheck == NO:
                            finalcount = 1
                    else:
                        finalcount = 1
                hwcheck = inputbox("Which interface do u want to verify:\r\n\r\n1) CL\r\n2) CT\r\n3) MSR\r\n\r\n4) EXIT", "0", "4")
        else:
            finalcount = 1
        if finalcount:
            result = 0
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
