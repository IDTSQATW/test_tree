# ADPT006-2: 2C-44 (advanced Pass Through) must write and read S_PAD1 of a FeliCa Lite-S card
# within the response time limits.
# Converted from ADPT006-2.pts. Commands sent by name: command and timeout are in ADPT006-2.txt (TID:...).

import clr
import time
clr.AddReference("Microsoft.VisualBasic")
from Microsoft.VisualBasic import Interaction
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Card number: (name in the .txt file, card ID, CRC of the read reply)
CARDS = {
    "1": ("mindy", "01 2E 59 24 2B 41 22 5F", "70 3D"),
    "2": ("kate", "01 2E 59 24 2B 41 1D 60", "BD E8"),
    "3": ("435F", "01 2E 59 24 2B 41 43 5F", "B3 06"),
}

# Expected replies (the read reply is added after the card is selected)
RX = {
    "Pass-Through, Start": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "2c 00": "56 69 56 4F 74 65 63 68 32 00 2C 00",
}

replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()


def send(name, command, timeout_ms):
    # Send a command of the .txt file by its name.
    # command and timeout_ms are only used when NGAT cannot run the name.
    start = now_ms()
    try:
        answered = DL.SendCommand(name)
    except Exception as e:
        DL.SetWindowText("Orange", "SendCommand(%s) failed (%s): command sent directly" % (name, e))
        send_block(name, command, timeout_ms)
        return
    keep_replies(name, start, answered)


def send_block(name, command, timeout_ms):
    # Send a command directly (used when NGAT cannot run the name)
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    keep_replies(name, start, now_ms() - start < timeout_ms)


def keep_replies(name, start, answered):
    # Copy the replies from NGAT. Without an answer NGAT still holds the previous replies.
    global spent_ms
    spent_ms = now_ms() - start
    # "Time Spent" of NGAT does not include its own work after the reply (about 20 ms). 0 is a valid value.
    if answered and 0 <= int(DL.nSpentTime) <= spent_ms:
        spent_ms = int(DL.nSpentTime)
    del replies[:]
    if answered:
        for i in range(10):
            reply = " ".join(str(DL.Get_RXResponse(i) or "").upper().split())
            if not reply:
                break
            replies.append(reply)
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms):
    # Check the replies of the last command: 1 = expected reply received in time, 0 = not
    hits = [i for i, reply in enumerate(replies) if RX[name] in reply]
    if not hits or not DL.Check_RXResponse(hits[0], RX[name], False):
        DL.SetWindowText("Orange", "[" + name + "] not received")
        return 0
    if spent_ms > limit_ms:
        DL.SetWindowText("Red", "[%s] received in %d ms, limit %d ms => too slow" % (name, spent_ms, limit_ms))
        return 0
    DL.SetWindowText("Green", "[%s] received in %d ms (limit %d ms)" % (name, spent_ms, limit_ms))
    return 1


def log(text):
    DL.SetWindowText("Black", text)


def pause(ms):
    time.sleep(ms / 1000.0)


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def ask_card():
    # Returns "1", "2" or "3", "" = cancelled
    title = "Advanced PassThrough"
    while True:
        card = Interaction.InputBox("Which card do u want to test?\r\n1) Felica Lite-S_Mindy\r\n2) Felica Lite-S_Kate\r\n3) Felica Lite-S_435F", title, "", -1, -1).strip()
        if card == "" or card in CARDS:
            return card
        DL.ShowMessageBox(title, "Invalid input: " + card + "\r\nPlease enter 1, 2 or 3.", 0)


def test_card(card):
    # Start Pass Through, find the card, write S_PAD1, read it back. 1 = OK, 0 = failed
    owner, card_id, crc = CARDS[card]
    zeros = " 00" * 16

    log("--- Pass-Through, Start")
    send("Pass-Through, Start", "2C 01 01", 1000)
    if not wait("Pass-Through, Start", 300):
        return 0
    DL.ShowMessageBox("Advanced PassThrough", "Place FeliCa Lite-S card --> Click OK", 0)

    log("--- Polling Felica Card")
    send("Polling Felica Card", "2C 44 05 00 FF FF 01 01", 1000)
    if not wait("2c 00", 45):
        log("=> FAIL! check RX or RX respond time...")
        return 0

    log("--- Normal Write S_PAD1 -- 00")
    send("Normal Write S_PAD1 -- 00_" + owner, "2C 44 1F 08 " + card_id + " 01 09 00 01 80 01" + zeros, 1000)
    if not wait("2c 00", 25):
        log("=> FAIL! check RX or RX respond time...")
        return 0

    log("--- Normal Read S_PAD1 -- 00")
    name = "Normal Read S_PAD1 -- 00_" + owner
    RX[name] = "56 69 56 4F 74 65 63 68 32 00 2C 00 00 1C 07 " + card_id + " 00 00 01" + zeros + " " + crc
    send(name, "2C 44 0F 06 " + card_id + " 01 09 00 01 80 01", 1000)
    if not wait(name, 25):
        log("=> FAIL! check RX or RX respond time...")
        return 0
    return 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT006-2")
card = ask_card()
if card:
    log("--- Card selected: " + card)
    result = test_card(card)
    log("--- Pass-Through Mode, Stop")
    send("Pass-Through Mode, Stop", "2C 01 00", 5000)
    pause(200)
else:
    result = 0
    log("=> FAIL! No card selected, test aborted.")

# ---------------- RESULT ----------------
if not result:
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
