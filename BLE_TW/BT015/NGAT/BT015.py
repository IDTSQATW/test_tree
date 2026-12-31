# BT015: converted from BT015.pts
import clr
import re
import time
clr.AddReference("System.Management")
from System.Diagnostics import Stopwatch
from System.Management import ManagementObjectSearcher

RetOfStep = True
Result = True

# Expected replies
RX = {
    "77-xx resp 00": "56 69 56 4F 74 65 63 68 32 00 77 00",
    "77 00, 01 = disable": "56 69 56 4F 74 65 63 68 32 00 77 00 00 01 01",
    "77 00, 00 = enable": "56 69 56 4F 74 65 63 68 32 00 77 00 00 01 00",
}

# Commands and timeouts (same as in BT015.txt), used if SendCommand fails
COMMANDS = {
    "77-86 Get security setting": ("77 86 00 01 00", 1500),
    "77-86 Set security = enable": ("77 86 00 01 01 00", 1500),
    "77-86 Set security = disable": ("77 86 00 01 01 01", 1500),
    "77-05": ("77 05", 5000),
    "77-81 (reset to default)": ("77 81", 5000),
    "77-86 read config of ble fw option, 0 = sps only; 1 = sps + hid": ("77 86 00 05 00", 5000),
    "01-0B check the ble fw version": ("01 0B 28 01 04 41 54 49 0D", 5000),
    "77-86 set sps + hid ble fw": ("77 86 00 05 01 01", 5000),
    "77-86 set sps only ble fw": ("77 86 00 05 01 00", 5000),
}

YES = 6
NO = 7

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
watch = Stopwatch.StartNew()


def poll(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:
        return ""
    try:
        reply = str(DL.GetResponse(ms) or "").upper()
    except Exception:
        reply = ""
    if "STOPPED" in reply:
        return ""
    reply = " ".join(re.findall("..", "".join(reply.split())))
    if reply:
        log("RX data: " + reply)
    return reply


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global sent_at
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    del replies[:]
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
        # NGAT can reconnect the reader first: count from the moment the command was really sent
        spent = DL.nSpentTime if ok else COMMANDS[name][1]
        sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - spent)
    except Exception as e:
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        body, timeout = COMMANDS[name]
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", body, timeout, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - sent_at < timeout
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms):
    # 1 = expected reply received within limit_ms (Docklight limit) after the command, 0 = not.
    # A display message (61-01) can come before the reply: keep listening until the limit.
    while not matches(" ".join(replies), RX[name]):
        left = sent_at + limit_ms - watch.Elapsed.TotalMilliseconds
        if left <= 0 or DL.bIsStopRun:
            DL.SetWindowText("Orange", "[" + name + "] not received")
            return 0
        reply = poll(max(1, int(min(100, left))))
        if reply:
            replies.append(reply)
        else:
            pause(10)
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


def reader_pids():
    # USB product IDs of the ID TECH readers connected to the PC, e.g. ["4650"]
    pids = []
    query = "SELECT DeviceID FROM Win32_PnPEntity WHERE DeviceID LIKE 'USB%VID[_]0ACD%'"
    for device in ManagementObjectSearcher(query).Get():
        found = re.search("PID_([0-9A-F]{4})", str(device["DeviceID"]).upper())
        if found and found.group(1) not in pids:
            pids.append(found.group(1))
    return pids


def connect_reader():
    # 1 = NGAT is connected to the reader on the PC. NGAT only looks for one PID (config.ini),
    # and SendCommand waits forever if another reader is connected: select the new PID first.
    DL.CloseDevice()
    if DL.OpenDevice():
        return 1
    pids = reader_pids()
    if len(pids) == 1:
        log("Reader PID = " + pids[0] + ": change the NGAT setting")
        DL.ChangeConfiguration("VID=0ACD,PID=" + pids[0])
        pause(500)
        DL.CloseDevice()
        if DL.OpenDevice():
            return 1
    return 0


def change_reader(text):
    # Ask for the reader and connect to it. 1 = connected, 0 = stopped by the user
    DL.CloseDevice()
    DL.ShowMessageBox("", text, 0)
    while not DL.bIsStopRun:
        start = watch.Elapsed.TotalMilliseconds
        while watch.Elapsed.TotalMilliseconds - start < 15000 and not DL.bIsStopRun:
            if len(reader_pids()) > 1:
                break
            if connect_reader():
                log("Reader connected")
                return 1
            pause(500)
        if DL.bIsStopRun:
            break
        if DL.ShowMessageBox("", "Reader not found, or more than one reader is connected.\r\nConnect ONLY the reader to test --> Click OK\r\n(Cancel = stop the test)", 0) != 1:
            break
    log("No reader connected, the test stops")
    return 0


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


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


def matches(reply, pattern):
    return pattern in reply


result = 1
connected = 0        # 1 = reader connected, commands can be sent
readercheck = 0
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BT015")
connected = change_reader("Please make sure u test SRED reader now")
result = connected
readercheck = 1

if result:
    log("--- 77-81 (reset to default)")
    send("77-81 (reset to default)")
    result = wait("77-xx resp 00", 5000)

    if result:
        send("77-05")
    pause(10000)

if result:
    log("--- 77-86 Get security setting")
    send("77-86 Get security setting")
    result = wait("77 00, 00 = enable", 1500)
    pause(500)

if result:
    log("--- 77-86 Set security = enable")
    send("77-86 Set security = enable")
    result = wait("77-xx resp 00", 1500)
    # The reader must refuse this command: 77 00 is a failure
    result = 0 if result or DL.bIsStopRun else 1

if result:
    log("--- 77-86 Set security = disable")
    send("77-86 Set security = disable")
    result = wait("77-xx resp 00", 1500)
    # The reader must refuse this command: 77 00 is a failure
    result = 0 if result or DL.bIsStopRun else 1

if result:
    connected = change_reader("Please make sure u test NSRED reader now\r\n(remove the SRED reader, connect the NSRED reader --> Click OK)")
    result = connected
    readercheck = 2

if result:
    log("--- 77-81 (reset to default)")
    send("77-81 (reset to default)")
    result = wait("77-xx resp 00", 5000)

    if result:
        send("77-05")
    pause(10000)

if result:
    log("--- 77-86 Get security setting")
    send("77-86 Get security setting")
    result = wait("77 00, 01 = disable", 1500)

if result:
    pause(500)
    log("--- 77-86 Set security = enable")
    send("77-86 Set security = enable")
    result = wait("77-xx resp 00", 1500)

    if result:
        usercheck = yes_no("Please use mobile phone to pair w/ the reader via Bluetooth, user MUST input pwd, right?")

    if usercheck == NO:
        result = 0

if result:
    DL.ShowMessageBox("", "Please unpair the reader from mobile phone UI --> Click OK", 0)
    pause(500)
    log("--- 77-86 Get security setting")
    send("77-86 Get security setting")
    result = wait("77 00, 00 = enable", 1500)

if result:
    pause(500)
    log("--- 77-86 Set security = disable")
    send("77-86 Set security = disable")
    result = wait("77-xx resp 00", 1500)

    if result:
        usercheck = yes_no("Please use mobile phone to pair w/ the reader via Bluetooth, user do NOT need to input pwd, right?")

    if usercheck == NO:
        result = 0

if result:
    DL.ShowMessageBox("", "Please unpair the reader from mobile phone UI --> Click OK", 0)
    pause(500)
    log("--- 77-86 Get security setting")
    send("77-86 Get security setting")
    result = wait("77 00, 01 = disable", 1500)
if connected:
    send("77-81 (reset to default)")
    pause(2000)
    send("77-05")
    pause(2000)

if DL.bIsStopRun:
    log("Stopped by the user")
    result = 0
if not result:
    fail("Final result = FAILED")
summary()
