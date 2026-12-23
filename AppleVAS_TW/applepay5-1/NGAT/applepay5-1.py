# applepay5-1: converted from applepay5-1.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in applepay5-1.txt)
COMMANDS = {
    "Get FW ver (29-00)": "29 00",
    "ACT - VAS Only": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "ACT - VAS Only (Liteon)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "ACT - VAS Only (NEO2)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 01",
    "ACT - VAS OR Pay": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "ACT - VAS OR Pay (Liteon)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "ACT - VAS OR Pay (NEO2)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF EE 01 01 01",
    "ACT - VAS AND Pay": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "ACT - VAS AND Pay (Liteon)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "ACT - VAS AND Pay (NEO2)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF EE 01 01 01",
    "ACT - Pay Only": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "ACT - Pay Only (Liteon)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01",
    "ACT - Pay Only (NEO2)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF EE 01 01 01",
    "ACT - VAS URL Only Protocol": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00",
    "ACT - VAS URL Only Protocol (Liteon)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00",
    "ACT - VAS URL Only Protocol (NEO2)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 00",
    "ACT - VAS OR Pay - Beeps & Silent CommErr": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 03",
    "ACT - VAS OR Pay - Beeps & Silent CommErr (Liteon)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 03",
    "ACT - VAS OR Pay - Beeps & Silent CommErr (NEO2)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF EE 01 01 03",
    "ACT - VAS AND Pay - Beeps & Silent CommErr": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 07",
    "ACT - VAS AND Pay - Beeps & Silent CommErr (Liteon)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 07",
    "ACT - VAS AND Pay - Beeps & Silent CommErr (NEO2)": "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF EE 01 01 07",
    "Set Merchant 1 - Blank": "04 11 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Set Merchant 2 - Blank": "04 11 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Set Merchant 3 - Blank": "04 11 03 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Set Merchant 4 - Blank": "04 11 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Set Merchant 5 - Blank": "04 11 05 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Set Merchant 6 - Blank": "04 11 06 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Set Merchant 4 - pass.com.apple.wallet.dev_Panera": "04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Set Merchant 4 - pass.com.apple.wallet.panera w/URL": "04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 0E 77 77 77 2E 70 61 6E 65 72 61 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Get Merchant 4": "03 11 04",
    "Raw 01 01 01": "01 01 01",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "VP3300_liteon": "56 69 56 4F 74 65 63 68 32 00 29 00 00 1A 56 50 33 33 30 30 20 55 53 42 20 4E 45 4F 20 76 31 2E ?? ?? 2E ?? ?? ?? 2E 35",
    "request payment response": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? 01 FF EE 1F 04 20 6A 82 01",
    "request payment response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? ** ** ** ** ** ** DF EE 02 04 ?? 6A 82",
    "Set Merchant blank response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "IDTECH ENCRYPTION YES card VAS response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 01 FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 26 01 01",
    "IDTECH ENCRYPTION YES card VAS response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41",
    "IDTECH ENCRYPTION YES card VAS URL response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 01 FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF DF 02 04 20 6A 80 04 ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 26 01 01",
    "IDTECH ENCRYPTION YES card VAS URL response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 06 ** ** 36 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF DF EE 02 04 ?? 6A 80",
    "IDTECH ENCRYPTION YES card VAS URL response (NEO2) 2": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 06 ** ** 36 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF EE 02 04 ?? 6A 80 ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF",
    "Get Merchant 4 response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 A8 18",
    "Get Merchant 4 response again": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 0E 77 77 77 2E 70 61 6E 65 72 61 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9B 42",
    "2 IDTECH ENCRYPTION YES card VAS response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 01 FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 26 01 01",
    "2 IDTECH ENCRYPTION YES card VAS response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41",
    "2 IDTECH ENCRYPTION YES card VAS URL response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 01 FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EE 26 01 01",
    "2 IDTECH ENCRYPTION YES card VAS URL response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? ?? ** ** ** ** ** ** FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? ** ** ** ** ** ** ** ** 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF",
}

replies = []         # replies of the last command
quiet_until = 0
received = ""        # everything received since clear_replies()
no_reply_since = None
watch = Stopwatch.StartNew()


def send(name, timeout_ms):
    # SendIOCommand is used because SendCommand can fail after a command without reply
    global received, no_reply_since, quiet_until
    start = now_ms()
    DL.SendIOCommand("IDG", COMMANDS[name], timeout_ms, 1)
    del replies[:]
    if now_ms() - start < timeout_ms:       # else: no reply, the slots still hold the previous one
        read_replies()
    received += " " + " ".join(replies)
    if replies:
        no_reply_since = None
        quiet_until = 0
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
        no_reply_since = start
        quiet_until = now_ms() + 3000


def wait(name, limit_ms):
    # 1 = expected reply received since clear_replies(), 0 = not.
    # Keeps listening for limit_ms; after a send without reply the time already waited counts.
    global received
    end = (now_ms() if no_reply_since is None else no_reply_since) + limit_ms
    while not matches(received, RX[name]):
        if now_ms() >= end:
            DL.SetWindowText("Orange", "[" + name + "] not received (" + str(limit_ms) + " ms)")
            return 0
        reply = poll(100)
        if reply:
            received += " " + reply
            replies.append(reply)
        else:
            time.sleep(0.01)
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


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = spaced(reply) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that already arrived do not count any more
    global received
    for i in range(20):
        if not poll(50):
            break
    received = ""


def message(text, title=""):
    global no_reply_since
    left = quiet_until - now_ms()
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    no_reply_since = None               # the operator did something: listen the full time again
    return 1


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def spaced(reply):
    # GetResponse gives "5669..." : change it to "56 69 ..."
    return " ".join(re.findall("..", "".join(str(reply).upper().split())))


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    # ?? = any byte, ** = optional byte
    pattern = pattern.replace("??", "..") + " "
    pattern = re.sub(r"(?:\*\* )+", lambda m: "(?:.. ){0,%d}" % (len(m.group()) // 3), pattern)
    return re.search(pattern, reply + " ") is not None


result = 1
countf = 0
i = 0
liteoncheck = 0
prompt15 = ""
prompt17 = ""
prompt18 = ""
prompt61 = ""
prompt62 = ""
prompt63 = ""
prompt64 = ""
prompt71 = ""
prompt72 = ""
prompt73 = ""
prompt74 = ""
prompt75 = ""
prompt77 = ""
prompt78 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: applepay5-1")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
countf = 0
pause(500)
send("Raw 01 01 01", 5000)

if result:
    pause(500)
    clear_replies()
    log("--- Get FW ver (29-00)")
    send("Get FW ver (29-00)", 1000)
    pause(500)
    liteoncheck = wait("VP3300_liteon", 600)

    if liteoncheck == 1:
        readerType = "VP3300_liteon"
        log("Reader for VP3300 Liteon")

if result:
    pause(500)
    clear_replies()
    log("--- Set Merchant 1 - Blank ")
    send("Set Merchant 1 - Blank", 10000)
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    clear_replies()
    log("--- Set Merchant 2 - Blank ")
    send("Set Merchant 2 - Blank", 10000)
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    clear_replies()
    log("--- Set Merchant 3 - Blank")
    send("Set Merchant 3 - Blank", 10000)
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    clear_replies()
    log("--- Set Merchant 4 - Blank ")
    send("Set Merchant 4 - Blank", 10000)
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    clear_replies()
    log("--- Set Merchant 5 - Blank ")
    send("Set Merchant 5 - Blank", 10000)
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    clear_replies()
    log("--- Set Merchant 6 - Blank ")
    send("Set Merchant 6 - Blank", 10000)
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    clear_replies()
    log("--- Set Merchant 4 - pass.com.apple.wallet.dev_Panera ")
    send("Set Merchant 4 - pass.com.apple.wallet.dev_Panera", 10000)
    result = wait("Set Merchant blank response", 10000)

if result:
    pause(500)
    clear_replies()
    log("--- Get Merchant 4  ")
    send("Get Merchant 4", 10000)
    result = wait("Get Merchant 4 response", 10000)

if result:
    log("============================================================Panera Bread card")
    pause(1000)
    prompt71 = "%splace iphone and choose Panera Bread card after press ok." % prompt71
    result = message(prompt71, "Apple pay")
    clear_replies()
    log("--- ACT - VAS Only ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS Only (Liteon)", 5000)

        if readerType == "GR":
            send("ACT - VAS Only", 5000)
    else:
        send("ACT - VAS Only (NEO2)", 10000)

    if readerType != "NEO2":
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)
    else:
        result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt72 = "%splace iphone and choose Panera Bread card after press ok." % prompt72
    result = message(prompt72, "Apple pay")
    clear_replies()
    log("--- ACT - VAS OR Pay ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS OR Pay (Liteon)", 5000)

        if readerType == "GR":
            send("ACT - VAS OR Pay", 5000)
    else:
        send("ACT - VAS OR Pay (NEO2)", 10000)

    if readerType != "NEO2":
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)
    else:
        result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt73 = "%splace iphone and choose Panera Bread card after press ok." % prompt73
    result = message(prompt73, "Apple pay")
    clear_replies()
    log("--- ACT - VAS AND Pay ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS AND Pay (Liteon)", 5000)

        if readerType == "GR":
            send("ACT - VAS AND Pay", 5000)
    else:
        send("ACT - VAS AND Pay (NEO2)", 10000)

    if readerType != "NEO2":
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)
    else:
        result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt74 = "%splace iphone and choose Panera Bread card after press ok." % prompt74
    result = message(prompt74, "Apple pay")
    clear_replies()
    log("--- ACT - Pay Only ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - Pay Only (Liteon)", 5000)

        if readerType == "GR":
            send("ACT - Pay Only", 5000)
    else:
        send("ACT - Pay Only (NEO2)", 10000)

    if readerType != "NEO2":
        result = wait("request payment response", 10000)
    else:
        result = wait("request payment response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt15 = "%splace iphone and choose Panera Bread card after press ok." % prompt15
    result = message(prompt15, "Apple pay")
    clear_replies()
    log("--- ACT - VAS URL Only Protocol ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS URL Only Protocol (Liteon)", 5000)

        if readerType == "GR":
            send("ACT - VAS URL Only Protocol", 5000)
    else:
        send("ACT - VAS URL Only Protocol (NEO2)", 10000)

    if readerType != "NEO2":
        result = wait("IDTECH ENCRYPTION YES card VAS URL response", 10000)
    else:
        result = wait("IDTECH ENCRYPTION YES card VAS URL response (NEO2)", 3000)

        if not result:
            result = wait("IDTECH ENCRYPTION YES card VAS URL response (NEO2) 2", 3000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt17 = "%splace iphone and choose Panera Bread card after press ok." % prompt17
    result = message(prompt17, "Apple pay")
    clear_replies()
    log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS OR Pay - Beeps & Silent CommErr (Liteon)", 5000)

        if readerType == "GR":
            send("ACT - VAS OR Pay - Beeps & Silent CommErr", 5000)
    else:
        send("ACT - VAS OR Pay - Beeps & Silent CommErr (NEO2)", 10000)

    if readerType != "NEO2":
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)
    else:
        result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt18 = "%splace iphone and choose Panera Bread card after press ok." % prompt18
    result = message(prompt18, "Apple pay")
    clear_replies()
    log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS AND Pay - Beeps & Silent CommErr (Liteon)", 5000)

        if readerType == "GR":
            send("ACT - VAS AND Pay - Beeps & Silent CommErr", 5000)
    else:
        send("ACT - VAS AND Pay - Beeps & Silent CommErr (NEO2)", 10000)

    if readerType != "NEO2":
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)
    else:
        result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(500)
    clear_replies()
    log("--- Set Merchant 4 - pass.com.apple.wallet.panera w/URL ")
    send("Set Merchant 4 - pass.com.apple.wallet.panera w/URL", 10000)
    result = wait("Set Merchant blank response", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(500)
    clear_replies()
    log("--- Get Merchant 4  ")
    send("Get Merchant 4", 10000)
    result = wait("Get Merchant 4 response again", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    log("============================================================Panera Bread card")
    pause(1000)
    prompt61 = "%splace iphone and choose Panera Bread card after press ok." % prompt61
    result = message(prompt61, "Apple pay")
    clear_replies()
    log("--- ACT - VAS Only ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS Only (Liteon)", 5000)

        if readerType == "GR":
            send("ACT - VAS Only", 5000)
    else:
        send("ACT - VAS Only (NEO2)", 10000)

    if readerType != "NEO2":
        result = wait("2 IDTECH ENCRYPTION YES card VAS response", 10000)
    else:
        result = wait("2 IDTECH ENCRYPTION YES card VAS response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt62 = "%splace iphone and choose Panera Bread card after press ok." % prompt62
    result = message(prompt62, "Apple pay")
    clear_replies()
    log("--- ACT - VAS OR Pay ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS OR Pay (Liteon)", 5000)

        if readerType == "GR":
            send("ACT - VAS OR Pay", 5000)
    else:
        send("ACT - VAS OR Pay (NEO2)", 10000)

    if readerType != "NEO2":
        result = wait("2 IDTECH ENCRYPTION YES card VAS response", 10000)
    else:
        result = wait("2 IDTECH ENCRYPTION YES card VAS response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt63 = "%splace iphone and choose Panera Bread card after press ok." % prompt63
    result = message(prompt63, "Apple pay")
    clear_replies()
    log("--- ACT - VAS AND Pay ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS AND Pay (Liteon)", 5000)

        if readerType == "GR":
            send("ACT - VAS AND Pay", 5000)
    else:
        send("ACT - VAS AND Pay (NEO2)", 10000)

    if readerType != "NEO2":
        result = wait("2 IDTECH ENCRYPTION YES card VAS response", 10000)
    else:
        result = wait("2 IDTECH ENCRYPTION YES card VAS response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt64 = "%splace iphone and choose Panera Bread card after press ok." % prompt64
    result = message(prompt64, "Apple pay")
    clear_replies()
    log("--- ACT - Pay Only ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - Pay Only (Liteon)", 5000)

        if readerType == "GR":
            send("ACT - Pay Only", 5000)
    else:
        send("ACT - Pay Only (NEO2)", 10000)

    if readerType != "NEO2":
        result = wait("request payment response", 10000)
    else:
        result = wait("request payment response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt75 = "%splace iphone and choose Panera Bread card after press ok." % prompt75
    result = message(prompt75, "Apple pay")
    clear_replies()
    log("--- ACT - VAS URL Only Protocol ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS URL Only Protocol (Liteon)", 5000)

        if readerType == "GR":
            send("ACT - VAS URL Only Protocol", 5000)
    else:
        send("ACT - VAS URL Only Protocol (NEO2)", 10000)

    if readerType != "NEO2":
        result = wait("2 IDTECH ENCRYPTION YES card VAS URL response", 10000)
    else:
        result = wait("2 IDTECH ENCRYPTION YES card VAS URL response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt77 = "%splace iphone and choose Panera Bread card after press ok." % prompt77
    result = message(prompt77, "Apple pay")
    clear_replies()
    log("--- ACT - VAS OR Pay - Beeps & Silent CommErr ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS OR Pay - Beeps & Silent CommErr (Liteon)", 5000)

        if readerType == "GR":
            send("ACT - VAS OR Pay - Beeps & Silent CommErr", 5000)
    else:
        send("ACT - VAS OR Pay - Beeps & Silent CommErr (NEO2)", 10000)

    if readerType != "NEO2":
        result = wait("2 IDTECH ENCRYPTION YES card VAS response", 10000)
    else:
        result = wait("2 IDTECH ENCRYPTION YES card VAS response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    prompt78 = "%splace iphone and choose Panera Bread card after press ok." % prompt78
    result = message(prompt78, "Apple pay")
    clear_replies()
    log("--- ACT - VAS AND Pay - Beeps & Silent CommErr ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS AND Pay - Beeps & Silent CommErr (Liteon)", 5000)

        if readerType == "GR":
            send("ACT - VAS AND Pay - Beeps & Silent CommErr", 5000)
    else:
        send("ACT - VAS AND Pay - Beeps & Silent CommErr (NEO2)", 10000)

    if readerType != "NEO2":
        result = wait("2 IDTECH ENCRYPTION YES card VAS response", 10000)
    else:
        result = wait("2 IDTECH ENCRYPTION YES card VAS response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")

    if countf:
        result = 0
    else:
        result = 1
PrintMyResult(result)
summary()
