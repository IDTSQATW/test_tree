# EGN42-5: converted from EGN42-5.pts
# The commands and their timeouts are in EGN42-5.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "02 90": "56 69 56 4F 74 65 63 68 32 00 02 90 00 00",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "KSN 3": "DF EE 12 0A 33 33 33 33 33 33 33",
    "DFEE12": "DF EE 12",
}
YES = 6
NO = 7
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in EGN42-5.txt
COMMANDS = {
    "C7-A2 TDES DUKPT manage_TDES, data key (KeySlot 00)": ("C7 A2 01 00 00 00 00 00 00 00", 5000),
    "C7-A2 AES DUKPT manage_AES-128, Data key both ways (KeySlot 3)": ("C7 A2 01 03 01 02 00 00 00 00", 5000),
    "C7-A3 Get DEK Attribution Based on KeySlot 00": ("C7 A3 01 00", 5000),
    "C7-A3 Get DEK Attribution Based on KeySlot 01": ("C7 A3 01 01", 5000),
    "C7-A3 Get DEK Attribution Based on KeySlot 02": ("C7 A3 01 02", 5000),
    "C7-A3 Get DEK Attribution Based on KeySlot 03": ("C7 A3 01 03", 5000),
    "02-40 w/o DFEC0D (DEK Keyslot Selection)": ("02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 2000),
    "02-40 w/ DFEC0D = 00 (DEK Keyslot Selection)": ("02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 0D 01 00", 5000),
    "02-40 w/ DFEC0D = 01 (DEK Keyslot Selection)": ("02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 0D 01 01", 2000),
    "02-40 w/ DFEC0D = 02 (DEK Keyslot Selection)": ("02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 0D 01 02", 2000),
    "02-40 w/ DFEC0D = 03 (DEK Keyslot Selection)": ("02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 0D 01 03", 5000),
    "02-40 w/ DFEC0D = 05 (DEK Keyslot Selection)": ("02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20 DF EC 0D 01 05", 5000),
    "C7-A5 Get KeySlot for PEK/ DEK": ("C7 A5", 5000),
    "C7-A4 Set DEK KeySlot = 00, and Enable Default": ("C7 A4 00 01 00", 5000),
    "C7-A4 Set DEK KeySlot = 01, and Enable Default": ("C7 A4 00 01 01", 5000),
    "C7-A4 Set DEK KeySlot = 02, and Enable Default": ("C7 A4 00 01 02", 5000),
    "C7-A4 Set DEK KeySlot = 03, and Enable Default": ("C7 A4 00 01 03", 2000),
    "C7-A4 Set DEK KeySlot = 08, and Enable Default": ("C7 A4 00 01 08", 2000),
    "C7-A4 Set DEK KeySlot = FE - Restore Enable Default": ("C7 A4 00 01 FE", 5000),
    "81-0C Retrieve Key Info": ("81 0C", 5000),
    "step 1 - C7-A4 Set DEK KeySlot = FF - Disable Default": ("C7 A4 00 01 FF", 5000),
    "step 2 - C7-A9 Reset all Links between RID and all DEKs": ("C7 A9 02 00 00", 2000),
    "step 3 - C7-AA Set Slot 00 DEK to RID Link (VISA, MC, eFTPOS)": ("C7 AA 02 00 03 A0 00 00 00 03 A0 00 00 00 04 A0 00 00 03 84", 5000),
    "step 4 - C7-AA Set Slot 02 DEK to RID Link (AMEX)": ("C7 AA 02 02 01 A0 00 00 00 25", 5000),
    "step 3 - C7-AA Set Slot 01 DEK to RID Link (VISA, MC, eFTPOS)": ("C7 AA 02 01 03 A0 00 00 00 03 A0 00 00 00 04 A0 00 00 03 84", 2000),
    "step 4 - C7-AA Set Slot 03 DEK to RID Link (AMEX)": ("C7 AA 02 03 01 A0 00 00 00 25", 5000),
    "C7-A9 Reset Links between RID and Slot 00 DEK": ("C7 A9 02 01 00", 5000),
    "C7-A9 Reset Links between RID and Slot 02 DEK": ("C7 A9 02 01 02", 5000),
    "C7-AB Get Slot 00 DEK to RID Link": ("C7 AB 02 00", 5000),
    "C7-AB Get Slot 02 DEK to RID Link": ("C7 AB 02 02", 5000),
    "step 3 - C7-AA Set Slot 05 DEK to RID Link (VISA, MC, eFTPOS)": ("C7 AA 02 05 03 A0 00 00 00 03 A0 00 00 00 04 A0 00 00 03 84", 5000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def message(text, title=""):
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again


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


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at, quiet_until, pending
    if not pending:
        clear_replies()
    pending = False
    body, timeout = COMMANDS[tid]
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
        DL.SetWindowText("Orange", "[" + tid + "] no response")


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


def invert(result):
    # Used when a reply must NOT arrive: received = fail
    return 0 if result else 1


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
countf = 0
i = 0
keycheck = 0
r = []
readercheck = 0
r = [0] * 6

def countfail():
    global countf, i
    for i in range(0, 6):
        if not r[i]:
            countf = countf + 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN42-5")
keycheck = yes_no("KeySlot 0~3 have DEK? (1~3 KSN = 1111111111111111, 2222222222222222, 3333333333333333)")
readercheck = yes_no("This is NSRED reader?")

if keycheck == YES:
    if result:
        log("--- step 2: C7-A9 Reset all Links between RID and all DEKs")
        send("step 2 - C7-A9 Reset all Links between RID and all DEKs")
        result = wait("C7 00", 2000)
        pause(200)

    if result:
        log("--- step 3: C7-AA Set Slot 01 DEK to RID Link (VISA, MC, eFTPOS)")
        send("step 3 - C7-AA Set Slot 01 DEK to RID Link (VISA, MC, eFTPOS)")
        result = wait("C7 00", 2000)
        pause(200)

    for i in range(1, 3):
        if i == 1:
            if result:
                log("--- C7-A4 Set DEK KeySlot = 03, and Enable Default")
                send("C7-A4 Set DEK KeySlot = 03, and Enable Default")
                result = wait("C7 00", 2000)
                pause(200)

        if i == 2:
            if result:
                log("--- C7-A4 Set DEK KeySlot = 08, and Enable Default")
                send("C7-A4 Set DEK KeySlot = 08, and Enable Default")
                result = wait("C7 00", 2000)
                pause(200)

        if result:
            message("Click OK --> Tap Discover card")
            log("--- 02-40 w/o DFEC0D (DEK Keyslot Selection)")
            send("02-40 w/o DFEC0D (DEK Keyslot Selection)")

            if i == 1:
                result = wait("02 23", 2000)

                if result:
                    result = wait("KSN 3", 2000)
                pause(500)

            if i == 2:
                if readercheck == YES:
                    result = wait("02 90", 2000)

                    if not result:
                        result = wait("02 23", 2000)

                        if result:
                            result = wait("DFEE12", 1000)
                            result = invert(result)
                else:
                    result = wait("02 90", 2000)

        if result:
            message("Click OK --> Tap Discover card")
            log("--- 02-40 w/ DFEC0D = 01 (DEK Keyslot Selection)")
            send("02-40 w/ DFEC0D = 01 (DEK Keyslot Selection)")

            if i == 1:
                result = wait("02 23", 2000)

                if result:
                    result = wait("KSN 3", 2000)
                pause(500)

            if i == 2:
                if readercheck == YES:
                    result = wait("02 90", 2000)

                    if not result:
                        result = wait("02 23", 2000)

                        if result:
                            result = wait("DFEE12", 1000)
                            result = invert(result)
                else:
                    result = wait("02 90", 2000)

        if result:
            message("Click OK --> Tap Discover card")
            log("--- 02-40 w/ DFEC0D = 02 (DEK Keyslot Selection)")
            send("02-40 w/ DFEC0D = 02 (DEK Keyslot Selection)")

            if i == 1:
                result = wait("02 23", 2000)

                if result:
                    result = wait("KSN 3", 2000)
                pause(500)

            if i == 2:
                if readercheck == YES:
                    result = wait("02 90", 2000)

                    if not result:
                        result = wait("02 23", 2000)

                        if result:
                            result = wait("DFEE12", 1000)
                            result = invert(result)
                else:
                    result = wait("02 90", 2000)
    log("--- step 2: C7-A9 Reset all Links between RID and all DEKs")
    send("step 2 - C7-A9 Reset all Links between RID and all DEKs")
    pause(200)
    log("--- C7-A4 Set DEK KeySlot = 00, and Enable Default")
    send("C7-A4 Set DEK KeySlot = 00, and Enable Default")
    pause(200)
else:
    log("Pls let reader to load DEK in KeySlot 0~3 (1~3 KSN = 1111111111111111, 2222222222222222, 3333333333333333), and then restart testing.")
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
