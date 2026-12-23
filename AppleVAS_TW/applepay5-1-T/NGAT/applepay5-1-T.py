# applepay5-1-T: converted from applepay5-1-T.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands of applepay5-1-T.txt: name -> (command, timeout in ms)
COMMANDS = {
    "Get FW ver (29-00)": ("29 00", 1000),
    "C7-33": ("C7 33", 1000),
    "ACT - VAS Only": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01", 10000),
    "ACT - VAS Only (Liteon)": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01", 10000),
    "ACT - VAS Only (Liteon) 00": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01", 10000),
    "ACT - VAS OR Pay": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01", 10000),
    "ACT - VAS OR Pay (Liteon)": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01", 10000),
    "ACT - VAS OR Pay (Liteon) 00": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01", 10000),
    "ACT - VAS AND Pay": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", 10000),
    "ACT - VAS AND Pay (Liteon) DFEC40 = 01": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", 10000),
    "ACT - VAS AND Pay (Liteon) DFEC40 = 00": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", 10000),
    "ACT - Pay Only": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01", 10000),
    "ACT - Pay Only (Liteon)": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01", 10000),
    "ACT - VAS URL Only Protocol": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00", 3000),
    "ACT - VAS URL Only Protocol (Liteon)": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00", 3000),
    "ACT - VAS Only (NEO2)": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", 10000),
    "ACT - VAS OR Pay (NEO2)": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", 10000),
    "ACT - VAS AND Pay (NEO2)": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", 10000),
    "ACT - Pay Only (NEO2)": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", 10000),
    "ACT - VAS URL Only Protocol (NEO2)": ("02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 00", 3000),
    "Set Merchant 4 - pass.com.apple.wallet.dev_Panera": ("04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 10000),
    "Set Merchant 4 - pass.com.apple.wallet.panera w/URL": ("04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 0E 77 77 77 2E 70 61 6E 65 72 61 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 10000),
    "Get Merchant 4": ("03 11 04", 10000),
    "Set Poll Mode - Poll On Demand": ("01 01 01", 5000),
    "C7-A3 (KeySlot 00)": ("C7 A3 01 00", 1500),
    "C7-36 = 03": ("C7 36 03", 2000),
    "60-16 Contact Set ICS Identification (02 = Default)": ("60 16 02", 5000),
    "60-16 Contact Set ICS Identification (04)": ("60 16 04", 5000),
    "60-03 Contact Set Application Data (VISA)": ("60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", 5000),
    "60-06 Contact Set Terminal Data 2C": ("60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", 5000),
    "60-06 4C config": ("60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", 5000),
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "VP3300_liteon": "56 69 56 4F 74 65 63 68 32 00 29 00 00 1A 56 50 33 33 30 30 20 55 53 42 20 4E 45 4F 20 76 31 2E ?? ?? 2E ?? ?? ?? 2E 35",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "C7 00 TDES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00",
    "C7 00 TDES (NEO2)": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 00 00 00 00 00 00",
    "Set Merchant blank response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Get Merchant 4 response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 A8 18",
    "Get Merchant 4 response again": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 0E 77 77 77 2E 70 61 6E 65 72 61 2E 63 6F 6D 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 9B 42",
    "request payment response": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? FF EE 1F 04",
    "request payment response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? ** ** ** ** ** ** DF EE 02 04 ?? 6A 82",
    "IDTECH ENCRYPTION YES card VAS response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C1 FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41",
    "IDTECH ENCRYPTION YES card VAS URL response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C1 FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF DF 02 04 20 6A 80 04",
    "2 IDTECH ENCRYPTION YES card VAS response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C1 FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41",
    "2 IDTECH ENCRYPTION YES card VAS URL response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C1 FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF",
    "IDTECH ENCRYPTION YES card VAS response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 06 75 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41",
    "IDTECH ENCRYPTION YES card VAS response (NEO2)-2": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 06 75 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 27 41 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 2A 00",
    "IDTECH ENCRYPTION YES card VAS URL response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 06 36 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF DF EE 02 04 20 6A 80",
    "IDTECH ENCRYPTION YES card VAS URL response (NEO2)-2": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 06 36 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF EE 02 04 20 6A 80 ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF",
    "2 IDTECH ENCRYPTION YES card VAS response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 06 75 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 2A 00 9F 27 41",
    "2 IDTECH ENCRYPTION YES card VAS response (NEO2)-2": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 06 75 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 9F 27 41 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 2A 00",
    "2 IDTECH ENCRYPTION YES card VAS URL response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E1 ** ** ** ** ** ** FF EE 06 ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? ** ** ** ** ** ** ** ** 9F 25 20 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF",
}

YES = 6
NO = 7

replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at, quiet_until, pending
    if not pending:
        clear_replies()
    pending = False
    body, timeout = COMMANDS[name]
    timeout = min(timeout, 20000)       # a very long SendIOCommand can hang
    sent_at = watch.Elapsed.TotalMilliseconds
    DL.SendIOCommand("IDG", body, timeout, 1)
    spent_ms = watch.Elapsed.TotalMilliseconds - sent_at
    got = []
    if spent_ms < timeout:              # else: no reply, the RX slots still hold the previous one
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            got.append(" ".join(str(reply).upper().split()))
    replies.extend(got)
    if got:
        sent_at = None
    else:
        quiet_until = watch.Elapsed.TotalMilliseconds + 3000
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. Checks the replies since the last send(), then listens up to limit_ms.
    pattern = RX[name]
    now = watch.Elapsed.TotalMilliseconds
    end = (now if sent_at is None else sent_at) + limit_ms
    if len([r for r in replies if matches(r, pattern)]) >= count:
        DL.SetWindowText("Green", "[" + name + "] received in %d ms (limit %d ms)" % (int(spent_ms), int(limit_ms)))
        return 1
    while watch.Elapsed.TotalMilliseconds < end:
        reply = poll(100)
        if not reply:
            time.sleep(0.01)
            continue
        replies.append(reply)
        if len([r for r in replies if matches(r, pattern)]) >= count:
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
    DL.SetWindowText("Orange", "[" + name + "] not received (limit %d ms)" % int(limit_ms))
    return 0


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = " ".join(re.findall("..", "".join(str(reply).upper().split()))) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that arrived before this command do not count any more
    for i in range(20):
        if not poll(50):
            break
    del replies[:]


def message(text, title=""):
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again
    return 1


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    answer = DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again
    if answer == 1:
        return YES
    return NO


def log(text):
    for line in text.splitlines():
        if line.strip():
            DL.SetWindowText("Black", line)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def inputbox(prompt, title="", default=""):
    # Ask the operator to type a value
    import clr
    clr.AddReference("Microsoft.VisualBasic")
    from Microsoft.VisualBasic import Interaction
    return Interaction.InputBox(prompt, title, default, -1, -1)


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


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
liteoncheck = 0
nsredcheck = 0
TD = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: applepay5-1-T")
readerType = ask_reader_type()
log("readerType = %s" % readerType)
nsredcheck = yes_no("Is this NSRED project?")
countf = 0
send("Set Poll Mode - Poll On Demand")
pause(200)
TD = inputbox("Which CT terminal data do u want to load?\r\n1 -- 2C\r\n2 -- 4C", "0")

if TD == "1":
    log("--- 60-16 Contact Set ICS Identification = 02")
    send("60-16 Contact Set ICS Identification (02 = Default)")
    pause(200)
    log("--- 60-06 Contact Set Terminal Data: 2C")
    send("60-06 Contact Set Terminal Data 2C")
    pause(200)
elif TD == "2":
    log("--- 60-16 Contact Set ICS Identification = 04")
    send("60-16 Contact Set ICS Identification (04)")
    pause(200)
    log("--- 60-06 Contact Set Terminal Data: 4C")
    send("60-06 4C config")
    pause(200)
log("--- 60-03 Contact Set Application Data (VISA)")
send("60-03 Contact Set Application Data (VISA)")
pause(200)

if nsredcheck == YES:
    if result:
        log("--- C7-36 = 03")
        send("C7-36 = 03")
        result = wait("C7 00", 2000)

if result:
    log("--- data key type = TDES")
    send("C7-33")
    result = wait("C7 00 TDES", 1000)

    if not result:
        send("C7-A3 (KeySlot 00)")
        result = wait("C7 00 TDES (NEO2)", 1500)

if result:
    log("--- Get FW ver (29-00)")
    send("Get FW ver (29-00)")
    liteoncheck = wait("VP3300_liteon", 600)

    if liteoncheck == 1:
        readerType = "VP3300_liteon"
        log("Reader for VP3300 Liteon")

if result:
    log("--- Set Merchant 4 - pass.com.apple.wallet.dev_Panera ")
    send("Set Merchant 4 - pass.com.apple.wallet.dev_Panera")
    result = wait("Set Merchant blank response", 10000)
else:
    log("")
    log("*** Please load data key (TDES type) and enabled encryption (03) by manual first...")

if result:
    log("--- Get Merchant 4  ")
    send("Get Merchant 4")
    result = wait("Get Merchant 4 response", 10000)

if result:
    log("============================================================Panera Bread card")
    message("Click OK --> Tap iPhone (Panera Bread card)")
    log("--- ACT - VAS Only")

    if readerType != "NEO2":
        send("ACT - VAS Only")

    if readerType == "NEO2":
        send("ACT - VAS Only (NEO2)")

    if readerType != "NEO2":
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

    if readerType == "NEO2":
        result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)", 3000)

        if not result:
            result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)-2", 3000)

    if not result:
        countf = countf + 1
        log("** FAIL **")

    if readerType == "VP3300_liteon":
        pause(1000)
        message("Click OK --> Tap iPhone (Panera Bread card)")
        log("--- ACT - VAS Only *** DFEC40 = 01 (normal)")
        send("ACT - VAS Only (Liteon)")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
        pause(1000)
        message("Click OK --> Tap iPhone (Panera Bread card)")
        log("--- ACT - VAS Only *** DFEC40 = 00 (Payment Continue)")
        send("ACT - VAS Only (Liteon) 00")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
    pause(1000)
    message("Click OK --> Tap iPhone (Panera Bread card)")
    log("--- ACT - VAS OR Pay ")

    if readerType != "NEO2":
        send("ACT - VAS OR Pay")

    if readerType == "NEO2":
        send("ACT - VAS OR Pay (NEO2)")

    if readerType != "NEO2":
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

    if readerType == "NEO2":
        result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)", 3000)

        if not result:
            result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)-2", 3000)

    if not result:
        countf = countf + 1
        log("** FAIL **")

    if readerType == "VP3300_liteon":
        pause(1000)
        message("Click OK --> Tap iPhone (Panera Bread card)")
        log("--- ACT - VAS OR Pay *** DFEC40 = 01 (normal)")
        send("ACT - VAS OR Pay (Liteon)")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
        pause(1000)
        message("Click OK --> Tap iPhone (Panera Bread card)")
        log("--- ACT - VAS OR Pay *** DFEC40 = 00 (Payment Continue)")
        send("ACT - VAS OR Pay (Liteon) 00")
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
    pause(1000)
    message("Click OK --> Tap iPhone (Panera Bread card)")
    log("--- ACT - VAS AND Pay ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS AND Pay (Liteon) DFEC40 = 01")

        if readerType == "GR":
            send("ACT - VAS AND Pay")

    if readerType == "NEO2":
        send("ACT - VAS AND Pay (NEO2)")

    if readerType != "NEO2":
        result = wait("IDTECH ENCRYPTION YES card VAS response", 10000)

    if readerType == "NEO2":
        result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)", 3000)

        if not result:
            result = wait("IDTECH ENCRYPTION YES card VAS response (NEO2)-2", 3000)

    if not result:
        countf = countf + 1
        log("** FAIL **")

    if readerType == "VP3300_liteon":
        pause(1000)
        message("Click OK --> Tap iPhone (Panera Bread card)")
        log("--- ACT - VAS AND Pay ***  DFEC40 = 00 (Payment Continue)")
        send("ACT - VAS AND Pay (Liteon) DFEC40 = 00")
        result = wait("request payment response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
        pause(1000)
        message("Click OK --> Tap iPhone (Panera Bread card)")
        log("--- ACT - VAS AND Pay ***  w/o DFEC40 (deafult = Payment Continue)")
        send("ACT - VAS AND Pay")
        result = wait("request payment response", 10000)

        if not result:
            countf = countf + 1
            log("** FAIL **")
    pause(1000)
    message("Click OK --> Tap iPhone (Panera Bread card)")
    log("--- ACT - Pay Only ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - Pay Only (Liteon)")

        if readerType == "GR":
            send("ACT - Pay Only")

    if readerType == "NEO2":
        send("ACT - Pay Only (NEO2)")

    if readerType != "NEO2":
        result = wait("request payment response", 10000)

    if readerType == "NEO2":
        result = wait("request payment response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    message("Click OK --> Tap iPhone (Panera Bread card)")
    log("--- ACT - VAS URL Only Protocol ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS URL Only Protocol (Liteon)")

        if readerType == "GR":
            send("ACT - VAS URL Only Protocol")

    if readerType == "NEO2":
        send("ACT - VAS URL Only Protocol (NEO2)")

    if readerType != "NEO2":
        result = wait("IDTECH ENCRYPTION YES card VAS URL response", 3000)

    if readerType == "NEO2":
        result = wait("IDTECH ENCRYPTION YES card VAS URL response (NEO2)", 1500)

        if not result:
            result = wait("IDTECH ENCRYPTION YES card VAS URL response (NEO2)-2", 3000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    log("--- Set Merchant 4 - pass.com.apple.wallet.panera w/URL ")
    send("Set Merchant 4 - pass.com.apple.wallet.panera w/URL")
    result = wait("Set Merchant blank response", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    log("--- Get Merchant 4  ")
    send("Get Merchant 4")
    result = wait("Get Merchant 4 response again", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    log("============================================================Panera Bread card")
    message("Click OK --> Tap iPhone (Panera Bread card)")
    log("--- ACT - VAS Only ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS Only (Liteon)")

        if readerType == "GR":
            send("ACT - VAS Only")

    if readerType == "NEO2":
        send("ACT - VAS Only (NEO2)")

    if readerType != "NEO2":
        result = wait("2 IDTECH ENCRYPTION YES card VAS response", 10000)

    if readerType == "NEO2":
        result = wait("2 IDTECH ENCRYPTION YES card VAS response (NEO2)", 3000)

        if not result:
            result = wait("2 IDTECH ENCRYPTION YES card VAS response (NEO2)-2", 3000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    message("Click OK --> Tap iPhone (Panera Bread card)")
    log("--- ACT - VAS OR Pay ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS OR Pay (Liteon)")

        if readerType == "GR":
            send("ACT - VAS OR Pay")

    if readerType == "NEO2":
        send("ACT - VAS OR Pay (NEO2)")

    if readerType != "NEO2":
        result = wait("2 IDTECH ENCRYPTION YES card VAS response", 10000)

    if readerType == "NEO2":
        result = wait("2 IDTECH ENCRYPTION YES card VAS response (NEO2)", 3000)

        if not result:
            result = wait("2 IDTECH ENCRYPTION YES card VAS response (NEO2)-2", 3000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    message("Click OK --> Tap iPhone (Panera Bread card)")
    log("--- ACT - VAS AND Pay ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS AND Pay (Liteon) DFEC40 = 01")

        if readerType == "GR":
            send("ACT - VAS AND Pay")

    if readerType == "NEO2":
        send("ACT - VAS AND Pay (NEO2)")

    if readerType != "NEO2":
        result = wait("2 IDTECH ENCRYPTION YES card VAS response", 10000)

    if readerType == "NEO2":
        result = wait("2 IDTECH ENCRYPTION YES card VAS response (NEO2)", 3000)

        if not result:
            result = wait("2 IDTECH ENCRYPTION YES card VAS response (NEO2)-2", 3000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    message("Click OK --> Tap iPhone (Panera Bread card)")
    log("--- ACT - Pay Only ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - Pay Only (Liteon)")

        if readerType == "GR":
            send("ACT - Pay Only")

    if readerType == "NEO2":
        send("ACT - Pay Only (NEO2)")

    if readerType != "NEO2":
        result = wait("request payment response", 10000)

    if readerType == "NEO2":
        result = wait("request payment response (NEO2)", 3000)

    if not result:
        countf = countf + 1
        log("** FAIL **")
    pause(1000)
    message("Click OK --> Tap iPhone (Panera Bread card)")
    log("--- ACT - VAS URL Only Protocol ")

    if readerType != "NEO2":
        if readerType == "VP3300_liteon":
            send("ACT - VAS URL Only Protocol (Liteon)")

        if readerType == "GR":
            send("ACT - VAS URL Only Protocol")

    if readerType == "NEO2":
        send("ACT - VAS URL Only Protocol (NEO2)")

    if readerType != "NEO2":
        result = wait("2 IDTECH ENCRYPTION YES card VAS URL response", 2000)

    if readerType == "NEO2":
        result = wait("2 IDTECH ENCRYPTION YES card VAS URL response (NEO2)", 10000)

    if not result:
        countf = countf + 1
        log("** FAIL **")

    if countf:
        result = 0
    else:
        result = 1

if not result:
    fail("Final result = FAILED")
summary()
