# VL014: converted from VL014.pts
import time

RetOfStep = True
Result = True

# Commands (same as in VL014.txt)
COMMANDS = {
    "Init LCD (F9 F9 F9)": "F0 F9",
    "Enable reader (F7 F7 F7)": "F0 F7",
    "Enable yellow LED (FB FB FB)": "F0 FB",
    "77-05": "77 05",
}

YES = 6
NO = 7

replies = []         # replies of the last command


def send(name, timeout_ms, data=""):
    # Send a command and keep its replies for wait().
    # SendIOCommand is used because SendCommand can throw an error in this test.
    del replies[:]
    command = COMMANDS[name]
    for byte in data.split():
        command = command.replace("??", byte, 1)
    command = command.replace("??", "00")
    for attempt in range(2):
        try:
            DL.SendIOCommand("IDG", command, timeout_ms, 1)
            read_replies()
            break
        except Exception as e:
            DL.SetWindowText("Orange", "Send error on [" + name + "]: " + str(e))
            if attempt == 0:
                reconnect()
            else:
                warn("[" + name + "] could not be sent after reconnecting")
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def read_replies():
    # Read all reply slots: a late reply can be in slot 1 while slot 0 is empty
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        replies.append(" ".join(reply.upper().split()))
    while replies and not replies[-1]:
        replies.pop()


def reconnect():
    # Close and open the reader connection again after a send error
    DL.SetWindowText("Orange", "Reconnecting to the reader...")
    try:
        DL.CloseDevice()
    except Exception:
        pass
    time.sleep(3)
    try:
        DL.OpenDevice()
    except Exception as e:
        DL.SetWindowText("Orange", "OpenDevice error: " + str(e))
    time.sleep(1)


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
reader = 0
readercheck = 0
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VL014")
readercheck = yes_no("This reader is Vendi/ VP6325/ VP6328 (for USAT)?")
reader = yes_no("This reader is VP6300 (for USAT)?")

if result:
    log("--- Init LCD (F9 F9 F9)")
    send("Init LCD (F9 F9 F9)", 1000)    # no response expected (Docklight does not wait)
    pause(800)
    log("--- Enable reader (F7 F7 F7)")
    send("Enable reader (F7 F7 F7)", 1000)    # no response expected (Docklight does not wait)
    pause(800)
    log("--- Enable yellow LED (FB FB FB)")
    send("Enable yellow LED (FB FB FB)", 1000)    # no response expected (Docklight does not wait)
    pause(800)

    if reader == NO:
        usercheck = yes_no("Do you see clear LCD/ Blue+Yellow LEDs ON? (if have the LED)")

    if reader == YES:
        usercheck = yes_no("Do you see clear LCD/ Blue LEDs ON/ Yellow LED OFF?")

    if usercheck == NO:
        result = 0

if result:
    DL.ShowMessageBox("", "Press Complete button --> Click OK", 0)

    if reader == NO:
        usercheck = yes_no("Do you see clear LCD/ Blue+Yellow LEDs ON?  (if have the LED)")

    if reader == YES:
        usercheck = yes_no("Do you see clear LCD/ Blue LEDs ON/ Yellow LED OFF?")

    if usercheck == NO:
        result = 0

if result:
    DL.ShowMessageBox("", "Swipe valid credit card --> Click OK", 0)

    if reader == NO:
        usercheck = yes_no("Do you see clear LCD/ Blue+Yellow LEDs ON?  (if have the LED)")

    if reader == YES:
        usercheck = yes_no("Do you see clear LCD/ Blue LEDs ON/ Yellow LED OFF?")

    if usercheck == NO:
        result = 0
send("77-05", 1000)    # no response expected (Docklight does not wait)
pause(500)

if not result:
    fail("Final result = FAILED")
summary()
