# RD03001: with source 11 05 (LCD not used), LED 0 must turn on after 02-40 and the reader must
# answer 02 23 when a contactless card is tapped.
# Converted from RD03001.pts. Card: any contactless card.
# Commands and timeouts are in RD03001.txt (TID:...).

import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
}

CMD_02_40 = "02 40 30 9F 02 06 00 00 00 00 10 00"
TAP_WAIT_MS = 30000    # time allowed for the operator to tap the card

replies = []           # replies of the last command
watch = Stopwatch.StartNew()


def send(name, command, timeout_ms):
    # Send a command of the .txt file by its name (TID:...) and keep the replies.
    # command and timeout_ms are only used when NGAT cannot run the name.
    del replies[:]
    try:
        answered = DL.SendCommand(name)
    except Exception as e:
        DL.SetWindowText("Orange", "SendCommand(%s) failed (%s): command sent directly" % (name, e))
        answered = send_direct(command, timeout_ms)
    if answered:
        read_replies()
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def send_direct(command, timeout_ms):
    # Send a command without the .txt file. True = answered in time.
    # Without an answer NGAT still holds the previous replies: do not read them.
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    return now_ms() - start < timeout_ms


def start_02_40():
    # The reader answers only after the card tap: send 02-40 with a short timeout (1 s).
    # The transaction goes on in the reader, the reply is read later by wait_tap().
    del replies[:]
    try:
        if send_direct(CMD_02_40, 1000):
            read_replies()
    except Exception as e:
        DL.SetWindowText("Orange", "Send error on [02-40]: " + str(e))
    DL.SetWindowText("Blue", "NOTE: No response yet is expected here (not an error): the reader is waiting for a card. The 02 23 response is checked after the card tap.")


def read_replies():
    for i in range(10):
        reply = spaced(DL.Get_RXResponse(i))
        if not reply:
            break
        replies.append(reply)


def wait(name):
    # Check the replies of the last command: 1 = expected reply received, 0 = not
    hits = [i for i, reply in enumerate(replies) if RX[name] in reply]
    if hits and DL.Check_RXResponse(hits[0], RX[name], False):
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def wait_tap(limit_ms):
    # Read until 02 23 arrives or the time is over: 1 = received, 0 = not
    end = now_ms() + limit_ms
    while True:
        for reply in replies:
            if RX["02 23"] in reply:
                DL.SetWindowText("Green", "[02 23] received")
                log("RX:" + reply)
                return 1
        if now_ms() > end:
            DL.SetWindowText("Orange", "[02 23] not received")
            return 0
        frame = listen()
        if frame:
            replies.append(frame)
        else:
            pause(200)


def listen(*ms):
    # Read a frame that arrives without a new command. "" = nothing received
    try:
        return spaced(DL.GetResponse(*ms))
    except Exception:
        return ""


def spaced(frame):
    # "5669..." or "56 69 ..." => "56 69 ..."
    frame = "".join(str(frame or "").upper().split())
    return " ".join(frame[i:i + 2] for i in range(0, len(frame), 2))


def log(text):
    DL.SetWindowText("Black", text)


def step_failed(reason):
    # Show why a step failed, the verdict is set at the end
    DL.SetWindowText("Red", "***** FAIL ***** " + reason)


def pause(ms):
    time.sleep(ms / 1000.0)


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def yes(question):
    # Message box: OK = Yes, Cancel = No
    return DL.ShowMessageBox("", question, 0) == 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: RD03001")
vp3350 = yes("Is this VP3350?")

log("--- Set source = 11 05 = Don't use LCD (VP3300 default)")
send("Set source = 11 05 = Don't use LCD (VP3300 default)", "01 05 11 05", 2000)
result = wait("01 00")

if result:
    log("--- 02-40")
    start_02_40()
    if yes("02-40 sent. Does LED 0 turn ON?"):
        DL.ShowMessageBox("", "Click OK --> tap any CL card", 0)
        result = wait_tap(TAP_WAIT_MS)
        if not result:
            step_failed("[02-40] 02 23 not received within 30 seconds after the card tap prompt")
    else:
        result = 0
        step_failed("[02-40] LED 0 did not turn ON (operator)")
    if not result:
        send("05-01", "05 01", 5000)          # cancel the transaction
        pause(1000)

# ---------------- RESTORE ----------------
if vp3350:
    log("--- Set Source - LCD_external (VP3350 default)")
    send("Set Source - LCD_external (VP3350 default)", "01 05 19 05", 5000)
else:
    log("--- Set Source - All Internal")
    send("Set Source - All Internal", "01 05 15 05", 5000)
pause(1000)

# ---------------- RESULT ----------------
if not result:
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
