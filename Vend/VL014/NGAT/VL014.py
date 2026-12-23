# VL014: converted from VL014.pts
# The commands and their timeouts are in VL014.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Error Response": "56 69 56 4F 74 65 63 68 32 00 F0 02 00 00 95 CA",
    "Positive Response": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 00 FB AA",
    "Done and Swipe button": "56 69 56 4F 74 65 63 68 32 00 F0 00 00 03 01 01 10 6C FA 02 02 5B 2F 02 03 4B 0E",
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


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def inputbox(prompt, title="", default=""):
    # Ask the operator to type a value
    if title.strip().upper().startswith("ENTER (Y / Y / N / N)"):
        return "Y" if DL.ShowMessageBox("", prompt, 0) == 1 else "N"
    try:
        import clr
        clr.AddReference("Microsoft.VisualBasic")
        from Microsoft.VisualBasic import Interaction
        return Interaction.InputBox(prompt, title, default, -1, -1)
    except Exception as e:
        warn("InputBox not available (" + str(e) + "), default value used: " + default)
        return default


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
confirm = ""
MyInput = 0
prompt = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: VL014")
MyInput = yes_no("Are you testing a Vend reader? If Yes, press the Left then the right button on Vend unit", "Test Step")
send("Enable Blue VL005")
send("Done/Swipe Buttons 01 01")

if MyInput == YES:
    log("User selected 'Yes'")
    result = wait("Positive Response", 5000)
    log("--- Get Configuration")
    send("Get Configuration")
    result = wait("Done and Swipe button", 10000)

    if result:
        prompt = "%sDo you See 'Swipe Card' on the screen?" % prompt
        confirm = inputbox(prompt, "Enter (Y / y / N / n)", "Y / N")
        result = 1 if confirm == "y" or confirm == "Y" else 0

    if result:
        prompt = "%sDo you See 'Swipe Card' on the screen?" % prompt
        confirm = inputbox(prompt, "Enter (Y / y / N / n)", "Y / N")
        result = 1 if confirm == "y" or confirm == "Y" else 0
elif MyInput == NO:
    log("User selected 'No'")
    result = wait("Error Response", 5000)
send("Disable Blue VL005")
pause(1500)
PrintMyResult(result)
summary()
