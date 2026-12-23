# SBL100: converted from SBL100.pts
# The commands and their timeouts are in SBL100.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
}
YES = 6
NO = 7
replies = []         # replies of the last command
check_point = []


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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
countfail = 0
r1 = 0
r2 = 0
r3 = 0
r4 = 0
r5 = 0
r6 = 0
r7 = 0
r8 = 0
readercheck = 0
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SBL100")
readercheck = yes_no("Do u test VP6300?")
countfail = 0

if readercheck == YES:
    message("Click OK -> Monitor the LCD...")
    log("--- All pixels on")
    send("All pixels on")
    r1 = wait("01 00", 3000)
    pause(1500)
    log("--- All pixels off")
    send("All pixels off")
    r2 = wait("01 00", 3000)
    pause(500)
    usercheck = yes_no("Does LCD All pixels ON and then OFF once?")

    if usercheck == NO or not r1 or (not r2):
        result = 0
        countfail = countfail + 1
    else:
        result = 1
    PrintMyResult(result)
    message("Click OK -> Monitor the RFLED...")
    log("--- RFLED 1 on")
    send("RFLED 1 on")
    r1 = wait("01 00", 3000)
    pause(1000)
    log("--- RFLED 1 off")
    send("RFLED 1 off")
    r2 = wait("01 00", 3000)
    pause(800)
    log("--- RFLED 2 on")
    send("RFLED 2 on")
    r3 = wait("01 00", 3000)
    pause(800)
    log("--- RFLED 2 off")
    send("RFLED 2 off")
    r4 = wait("01 00", 3000)
    pause(800)
    log("--- RFLED 3 on")
    send("RFLED 3 on")
    r5 = wait("01 00", 3000)
    pause(800)
    log("--- RFLED 3 off")
    send("RFLED 3 off")
    r6 = wait("01 00", 3000)
    pause(800)
    log("--- RFLED 4 on")
    send("RFLED 4 on")
    r7 = wait("01 00", 3000)
    pause(800)
    log("--- RFLED 4 off")
    send("RFLED 4 off")
    r8 = wait("01 00", 3000)
    pause(800)
    usercheck = yes_no("Does RFLED turn ON and then OFF once, from no. 1~4 by sequence?")

    if usercheck == NO or not r1 or (not r2) or (not r3) or (not r4) or (not r5) or (not r6) or (not r7) or (not r8):
        result = 0
        countfail = countfail + 1
    else:
        result = 1
    PrintMyResult(result)
    message("Click OK -> Monitor the FLASHLED...")
    log("--- FLASHLED 1 on")
    send("FLASHLED 1 on")
    r1 = wait("01 00", 3000)
    pause(1000)
    log("--- FLASHLED 1 off")
    send("FLASHLED 1 off")
    r2 = wait("01 00", 3000)
    pause(800)
    log("--- FLASHLED 2 on")
    send("FLASHLED 2 on")
    r3 = wait("01 00", 3000)
    pause(800)
    log("--- FLASHLED 2 off")
    send("FLASHLED 2 off")
    r4 = wait("01 00", 3000)
    pause(800)
    log("--- FLASHLED 3 on")
    send("FLASHLED 3 on")
    r5 = wait("01 00", 3000)
    pause(800)
    log("--- FLASHLED 3 off")
    send("FLASHLED 3 off")
    r6 = wait("01 00", 3000)
    pause(800)
    log("--- FLASHLED 4 on")
    send("FLASHLED 4 on")
    r7 = wait("01 00", 3000)
    pause(800)
    log("--- FLASHLED 4 off")
    send("FLASHLED 4 off")
    r8 = wait("01 00", 3000)
    pause(800)
    usercheck = yes_no("Does FLASHLED turn ON and then OFF once, from no. 1~4 by sequence?")

    if usercheck == NO or not r1 or (not r2) or (not r3) or (not r4) or (not r5) or (not r6) or (not r7) or (not r8):
        result = 0
        countfail = countfail + 1
    else:
        result = 1
    PrintMyResult(result)
    message("Click OK -> Monitor the ICCLED...")
    log("--- All ICCLED on")
    send("All ICCLED on")
    r1 = wait("01 00", 3000)
    pause(1500)
    log("--- All ICCLED off")
    send("All ICCLED off")
    r2 = wait("01 00", 3000)
    pause(500)
    usercheck = yes_no("Does ICC LED turn ON and then OFF once?")

    if usercheck == NO or not r1 or (not r2):
        result = 0
        countfail = countfail + 1
    else:
        result = 1
    PrintMyResult(result)
    message("Click OK -> Listen the Buzzer...")
    log("--- Beep on")
    send("Beep on")
    r1 = wait("01 00", 3000)
    pause(1000)
    log("--- Beep off")
    send("Beep off")
    r2 = wait("01 00", 3000)
    pause(500)
    usercheck = yes_no("Does Buzzer turn ON and then OFF once?")

    if usercheck == NO or not r1 or (not r2):
        result = 0
        countfail = countfail + 1
    else:
        result = 1
    PrintMyResult(result)
    log("--- TM4 Front LED Both off")
    send("TM4 Front LED Both off")
    pause(500)
    message("Click OK -> Monitor the TM4 Front LED...")
    log("--- TM4 Front LED Red on, green off")
    send("TM4 Front LED Red on, green off")
    r1 = wait("01 00", 3000)
    pause(800)
    log("--- TM4 Front LED Red off, green on")
    send("TM4 Front LED Red off, green on")
    r2 = wait("01 00", 3000)
    pause(800)
    log("--- TM4 Front LED Both on")
    send("TM4 Front LED Both on")
    r3 = wait("01 00", 3000)
    pause(800)
    log("--- TM4 Front LED Both off")
    send("TM4 Front LED Both off")
    r4 = wait("01 00", 3000)
    pause(800)
    usercheck = yes_no("Does TM4 Front LED turn (steady) ON as Red -> Green -> Amber color once by sequence and then OFF?")

    if usercheck == NO or not r1 or (not r2) or (not r3) or (not r4):
        result = 0
        countfail = countfail + 1
    else:
        result = 1
    PrintMyResult(result)
    message("Click OK -> Monitor the TM4 Front LED...")
    log("--- TM4 Front LED Red flash, green off")
    send("TM4 Front LED Red flash, green off")
    r1 = wait("01 00", 3000)
    pause(2000)
    log("--- TM4 Front LED Red off, green flash")
    send("TM4 Front LED Red off, green flash")
    r2 = wait("01 00", 3000)
    pause(2000)
    log("--- TM4 Front LED Both flash")
    send("TM4 Front LED Both flash")
    r3 = wait("01 00", 3000)
    pause(2000)
    usercheck = yes_no("Does TM4 Front LED turn (flash) ON as Red -> Green -> Amber color by sequence?")

    if usercheck == NO or not r1 or (not r2) or (not r3):
        result = 0
        countfail = countfail + 1
    else:
        result = 1
    PrintMyResult(result)
    log("--- TM4 Front LED Both off")
    send("TM4 Front LED Both off")
    pause(500)
    message("Click OK -> Monitor the TM4 Front LED...")
    log("--- TM4 Front LED Red flash, green on")
    send("TM4 Front LED Red flash, green on")
    r1 = wait("01 00", 3000)
    pause(2000)
    usercheck = yes_no("Does TM4 Front LED turn (flash) ON as Amber -> Green repeatedly?")

    if usercheck == NO or not r1:
        result = 0
        countfail = countfail + 1
    else:
        result = 1
    PrintMyResult(result)
    log("--- TM4 Front LED Red on, green flash")
    send("TM4 Front LED Red on, green flash")
    r1 = wait("01 00", 3000)
    pause(2000)
    usercheck = yes_no("Does TM4 Front LED turn (flash) ON as Red -> Amber repeatedly?")

    if usercheck == NO or not r1:
        result = 0
        countfail = countfail + 1
    else:
        result = 1
    PrintMyResult(result)
    message("Click OK -> Monitor All LCD & LEDs...")
    log("--- All pixels and leds on, short beeps 3 times")
    send("All pixels and leds on, short beeps 3 times")
    r1 = wait("01 00", 3000)
    pause(1000)
    log("--- All pixels and leds off")
    send("All pixels and leds off")
    r1 = wait("01 00", 3000)
    pause(500)
    usercheck = yes_no("Does All pixels & LEDs turn ON and beeps 3 times, finally All OFF?")

    if usercheck == NO or not r1 or (not r2):
        result = 0
        countfail = countfail + 1
    else:
        result = 1
    PrintMyResult(result)

    if countfail:
        result = 0
else:
    log("** The case for VP6300. **")
summary()
