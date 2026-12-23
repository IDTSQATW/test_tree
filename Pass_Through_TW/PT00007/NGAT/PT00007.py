# PT00007: converted from PT00007.pts
# The commands and their timeouts are in PT00007.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Pass-Through - START and STOP (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "LED command Status (OK)": "56 69 56 4F 74 65 63 68 32 00 0A 00 00 00 0C 4C",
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
ledcheck = 0
resultignore = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PT00007")

if result:
    log("--- Pass-Through - START")
    send("Pass-Through - START")
    result = wait("Pass-Through - START and STOP (OK)", 10000)
pause(1000)

if result:
    log("--- 4 LEDs + Tri-Color LED: ALL OFF")
    send("LED FF 00")
    result = wait("LED command Status (OK)", 3000)
pause(2000)

if result:
    ledcheck = yes_no("Are LEDs 1~3/ Tri-Color LED OFF?")

    if ledcheck == NO:
        result = 0

if result:
    log("--- 4 LEDs + Tri-Color LED: 4 LEDs ON")
    send("LED FF 01")
    result = wait("LED command Status (OK)", 3000)
pause(2000)

if result:
    ledcheck = yes_no("LEDs 1~3 are ON & Tri-Color LED is OFF?")

    if ledcheck == NO:
        result = 0

if result:
    log("--- 4 LEDs + Tri-Color LED: ALL OFF")
    send("LED FF 00")
    result = wait("LED command Status (OK)", 3000)
pause(2000)

if result:
    log("--- 4 LEDs + Tri-Color LED: Green ON")
    send("LED FF 02")
    result = wait("LED command Status (OK)", 3000)
pause(2000)

if result:
    ledcheck = yes_no("LEDs 1~3 are OFF & Tri-Color LED is Green ON?")

    if ledcheck == NO:
        result = 0

if result:
    log("--- 4 LEDs + Tri-Color LED: ALL OFF")
    send("LED FF 00")
    result = wait("LED command Status (OK)", 3000)
pause(2000)

if result:
    log("--- 4 LEDs + Tri-Color LED: Red ON")
    send("LED FF 03")
    result = wait("LED command Status (OK)", 3000)
pause(2000)

if result:
    ledcheck = yes_no("LEDs 1~3 are OFF & Tri-Color LED is Red ON?")

    if ledcheck == NO:
        result = 0

if result:
    log("--- 4 LEDs + Tri-Color LED: ALL OFF")
    send("LED FF 00")
    result = wait("LED command Status (OK)", 3000)
pause(2000)

if result:
    log("--- 4 LEDs + Tri-Color LED: Amber ON")
    send("LED FF 04")
    result = wait("LED command Status (OK)", 3000)
pause(2000)

if result:
    ledcheck = yes_no("LEDs 1~3 are OFF & Tri-Color LED is Amber ON?")

    if ledcheck == NO:
        result = 0

if result:
    log("--- 4 LEDs + Tri-Color LED: ALL OFF")
    send("LED FF 00")
    result = wait("LED command Status (OK)", 3000)
pause(2000)

if result:
    log("--- 4 LEDs + Tri-Color LED: 4 LEDs ON")
    send("LED FF 01")
    result = wait("LED command Status (OK)", 3000)
pause(2000)

if result:
    log("--- 4 LEDs + Tri-Color LED: Green ON")
    send("LED FF 02")
    result = wait("LED command Status (OK)", 3000)
pause(2000)

if result:
    ledcheck = yes_no("LEDs 1~3 are ON & Tri-Color LED is Green?")

    if ledcheck == NO:
        result = 0

if result:
    log("--- 4 LEDs + Tri-Color LED: ALL OFF")
    send("LED FF 00")
    result = wait("LED command Status (OK)", 3000)
pause(2000)

if result:
    log("--- 4 LEDs + Tri-Color LED: 4 LEDs ON")
    send("LED FF 01")
    result = wait("LED command Status (OK)", 3000)
pause(2000)

if result:
    log("--- 4 LEDs + Tri-Color LED: Red ON")
    send("LED FF 03")
    result = wait("LED command Status (OK)", 3000)
pause(2000)

if result:
    ledcheck = yes_no("LEDs 1~3 are ON & Tri-Color LED is Red?")

    if ledcheck == NO:
        result = 0

if result:
    log("--- 4 LEDs + Tri-Color LED: ALL OFF")
    send("LED FF 00")
    result = wait("LED command Status (OK)", 3000)
pause(2000)

if result:
    log("--- 4 LEDs + Tri-Color LED: 4 LEDs ON")
    send("LED FF 01")
    result = wait("LED command Status (OK)", 3000)
pause(2000)

if result:
    log("--- 4 LEDs + Tri-Color LED: Amber ON")
    send("LED FF 04")
    result = wait("LED command Status (OK)", 3000)
pause(2000)

if result:
    ledcheck = yes_no("LEDs 1~3 are ON & Tri-Color LED is Amber?")

    if ledcheck == NO:
        result = 0

if result:
    log("--- 4 LEDs + Tri-Color LED: ALL OFF")
    send("LED FF 00")
    result = wait("LED command Status (OK)", 3000)
pause(2000)

if result:
    log("--- Pass-Through - STOP")
    send("Pass-Through - STOP")
    result = wait("Pass-Through - START and STOP (OK)", 10000)
else:
    log("--- Pass-Through - STOP")
    send("Pass-Through - STOP")
    resultignore = wait("Pass-Through - START and STOP (OK)", 10000)
pause(1000)
PrintMyResult(result)
pause(1000)
summary()
