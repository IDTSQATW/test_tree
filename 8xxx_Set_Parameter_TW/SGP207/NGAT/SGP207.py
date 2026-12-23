# SGP207: converted from SGP207.pts
# The commands and their timeouts are in SGP207.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
}
YES = 6
NO = 7
replies = []         # replies of the last command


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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
failcount = 0
ledcheck = 0
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: SGP207")
failcount = 0
usercheck = yes_no("Does the reader support Bluetooth?")

if usercheck == YES:
    message("Reader connect w/ SDK via Bluetooth first")
log("--- DFEE37 = 03")
send("DFEE37 = 03")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("[Generic ver.]\r\nRun mode_LED1+3 blink, interval is 5s\r\nStandby mode_only LED3 blink, interval is 5s\r\n\r\n[NMI ver.]\r\nRun mode_LED1+3 blink, interval is 1s\r\nStandby mode_only LED3 blink, interval is 5s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 5s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = 13")
send("DFEE37 = 13")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 1s\r\nStandby mode_LED1+3 blink, interval is 1s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 1s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = 23")
send("DFEE37 = 23")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 2s\r\nStandby mode_LED1+3 blink, interval is 2s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 2s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = 33")
send("DFEE37 = 33")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 3s\r\nStandby mode_LED1+3 blink, interval is 3s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 3s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = 43")
send("DFEE37 = 43")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 4s\r\nStandby mode_LED1+3 blink, interval is 4s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 4s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = 53")
send("DFEE37 = 53")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 5s\r\nStandby mode_LED1+3 blink, interval is 5s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 5s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = 63")
send("DFEE37 = 63")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 1s\r\nStandby mode_only LED3 blink, interval is 1s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 1s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = 73")
send("DFEE37 = 73")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 2s\r\nStandby mode_only LED3 blink, interval is 2s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 2s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = 83")
send("DFEE37 = 83")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 3s\r\nStandby mode_only LED3 blink, interval is 3s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 3s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = 93")
send("DFEE37 = 93")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 4s\r\nStandby mode_only LED3 blink, interval is 4s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 4s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = A3")
send("DFEE37 = A3")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 5s\r\nStandby mode_only LED3 blink, interval is 5s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 5s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- DFEE37 = F3")
send("DFEE37 = F3")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 solid on\r\nStandby mode_only LED3 blink, interval is 5s\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 solid on\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")
log("--- F0-04 Set Low Power Consumption 04 = 0 sec")
send("F0-04 Set Low Power Consumption 04 = 0 sec")
pause(200)
log("--- DFEE37 = B3")
send("DFEE37 = B3")
result = wait("04 00", 2000)

if result:
    send("77-05")
    pause(1000)
    log("Rebooting.........................")
    pause(9000)

    if usercheck == YES:
        message("Confirm that SDK reconnect w/ reader via Bluetooth --> Click OK")
        ledcheck = yes_no("Run mode_LED1+3 blink, interval is 1s\r\nStandby mode_LED1+3 blink, interval is 1s; blink 2 min then stop all LEDs\r\n\r\nThe behavior is correct?")
    elif usercheck == NO:
        ledcheck = yes_no("Run mode_LED1 blink, interval is 1s\r\n\r\nThe behavior is correct?")

    if ledcheck == NO:
        failcount = failcount + 1
        log("** FAIL **")
else:
    failcount = failcount + 1
    log("** FAIL **")

if failcount:
    result = 0
send("F0-04 Set Low Power Consumption 04 = 20 sec")
pause(200)
send("DFEE37 = 03")
pause(200)
send("77-05")

if not result:
    fail("Final result = FAILED")
summary()
