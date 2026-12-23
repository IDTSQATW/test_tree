# BT016: converted from BT016.pts
# The commands and their timeouts are in BT016.txt.
import re
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "77-xx resp 00": "56 69 56 4F 74 65 63 68 32 00 77 00 00 00",
    "support SPS + HID": "43 6F 64 65 4C 65 73 73 20 44 41 31 34 35 38 35 20 76 5F 36 2E 33 38 30 2E 31 38 2E 36 33 2E 32 38",
    "support SPS only": "43 6F 64 65 4C 65 73 73 20 44 41 31 34 35 38 35 20 76 5F 36 2E 33 38 30 2E 31 38 2E 36 33 2E 32 38 5F 31",
    "0 is sps only": "56 69 56 4F 74 65 63 68 32 00 77 00 00 01 00",
    "1 is sps + hid service": "56 69 56 4F 74 65 63 68 32 00 77 00 00 01 01 92 60",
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
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BT016")

if result:
    log("--- 77-81 (reset to default)")
    send("77-81 (reset to default)")
    result = wait("77-xx resp 00", 5000)

    if result:
        send("77-05")
    pause(11000)

if result:
    log("--- 77-86 read config of ble fw option, 0 = sps only; 1 = sps + hid")
    send("77-86 read config of ble fw option, 0 = sps only; 1 = sps + hid")
    result = wait("0 is sps only", 2000)

if result:
    log("--- 01-0B check the ble fw version")
    send("01-0B check the ble fw version")
    result = wait("support SPS only", 2000)

if result:
    log("--- 77-86 set sps + hid ble fw")
    send("77-86 set sps + hid ble fw")
    result = wait("77-xx resp 00", 5000)

    if result:
        send("77-05")
    pause(11000)

if result:
    log("--- 77-86 read config of ble fw option, 0 = sps only; 1 = sps + hid")
    send("77-86 read config of ble fw option, 0 = sps only; 1 = sps + hid")
    result = wait("1 is sps + hid service", 2000)

if result:
    log("--- 01-0B check the ble fw version")
    send("01-0B check the ble fw version")
    result = wait("support SPS + HID", 2000)

if result:
    usercheck = yes_no("Please use mobile phone to pair w/ the reader via Bluetooth, user can see HID service, right?")

    if usercheck == NO:
        result = 0
    message("Please unpair the reader from mobile phone UI --> Click OK")

if result:
    log("--- 77-86 set sps only ble fw")
    send("77-86 set sps only ble fw")
    result = wait("77-xx resp 00", 5000)

    if result:
        send("77-05")
    pause(11000)

if result:
    log("--- 77-86 read config of ble fw option, 0 = sps only; 1 = sps + hid")
    send("77-86 read config of ble fw option, 0 = sps only; 1 = sps + hid")
    result = wait("0 is sps only", 2000)

if result:
    log("--- 01-0B check the ble fw version")
    send("01-0B check the ble fw version")
    result = wait("support SPS only", 2000)

if result:
    usercheck = yes_no("Please use mobile phone to pair w/ the reader via Bluetooth, user can NOT see HID service, right?")

    if usercheck == NO:
        result = 0
    message("Please unpair the reader from mobile phone UI --> Click OK")

if not result:
    fail("Final result = FAILED")
summary()
