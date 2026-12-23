# EMA_TTK002: converted from EMA_TTK002.pts
# The commands and their timeouts are in EMA_TTK002.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "Erase all key successfully": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "Set encryption type successfully": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Check encryption - AES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01 BC 5E",
    "Load Plaintext Key successfully": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "Load DUKPT Key successfully": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "Data Encryption enable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Poll mode response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst mode response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Activate transaction response - TTK1": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 18 00 00 00 13 3B 37 37 30 33 30 32 30 32 36 31 35 32 32 37 34 39 3F 3F 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Activate transaction response - TTK2": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 1B 00 00 00 16 3B 31 35 34 34 32 30 32 30 38 36 30 31 39 32 36 32 31 34 3D 3F 38 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Activate transaction response - TTK3": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 81 E7 00 00 4F 25 42 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 5E 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 5E 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 3F 48 28 3B 37 35 37 38 31 31 37 30 34 39 38 37 35 39 31 30 3D 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 37 30 3F 3B 6B 3B 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 3F 34 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Activate transaction response - TTK4": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 2D 00 00 00 28 3B 32 30 31 33 30 31 34 30 33 37 30 39 33 30 31 36 3D 39 39 39 39 39 39 39 39 39 39 39 39 39 39 39 39 39 39 39 39 3F 35 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "Activate transaction response - TTK5": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 81 A5 00 01 00 30 8F 4A 6D 08 90 40 7A 0B 50 73 1E 59 8E 39 1C F9 D3 CE C5 62 41 56 BD 03 77 3B 46 7D FC 5B F5 A9 02 AE BB 53 1D A4 6F 40 31 69 83 A6 FB D0 C6 E9 70 56 1E 14 D9 93 07 93 E6 36 5E FE B8 A4 5F 9A 3C 71 A4 99 0D 09 DE 43 E4 23 EB D4 B6 F2 3B 56 FC 73 CB D2 BA 85 1F EE 17 C1 C6 7B 2C 83 65 02 4A 8D D1 5B 6C 50 00 7A 1A 93 B6 B6 5B 18 31 B3 C1 1C AD 5B D9 65 F6 24 29 B7 A0 0B 24 76 20 AE CE 43 98 94 7A DB 92 F0 C8 CE 9F B9 8C E1 28 4A F0 22 D8 54 7E 9C 6B 8C 6B 47 A2 D0 28 12 BE 5E C8 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 10 35 38 39 38 30 33 2A 2A 2A 2A 2A 2A 35 31 34 39 DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 25 00 00 00 00 DF EF 4D 30 8F 4A 6D 08 90 40 7A 0B 50 73 1E 59 8E 39 1C F9 D3 CE C5 62 41 56 BD 03 77 3B 46 7D FC 5B F5 A9 E3 27 B5 29 06 49 56 57 34 8E 49 F0 69 5B 4A 51",
    "get transaction result response - TTK1": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 18 00 00 00 13 3B 37 37 30 33 30 32 30 32 36 31 35 32 32 37 34 39 3F 3F 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "get transaction result response - TTK2": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 1B 00 00 00 16 3B 31 35 34 34 32 30 32 30 38 36 30 31 39 32 36 32 31 34 3D 3F 38 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "get transaction result response - TTK3": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 81 E7 00 00 4F 25 42 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 5E 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 5E 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 3F 48 28 3B 37 35 37 38 31 31 37 30 34 39 38 37 35 39 31 30 3D 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 37 30 3F 3B 6B 3B 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 3F 34 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "get transaction result response - TTK4": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 2D 00 00 00 28 3B 32 30 31 33 30 31 34 30 33 37 30 39 33 30 31 36 3D 39 39 39 39 39 39 39 39 39 39 39 39 39 39 39 39 39 39 39 39 3F 35 00 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30",
    "get transaction result response - TTK5": "56 69 56 4F 74 65 63 68 32 00 03 00 ?? ?? CA DF EE 25 02 00 11 DF 4B 81 A5 00 01 00 30 8F 4A 6D 08 90 40 7A 0B 50 73 1E 59 8E 39 1C F9 D3 CE C5 62 41 56 BD 03 77 3B 46 7D FC 5B F5 A9 02 AE BB 53 1D A4 6F 40 31 69 83 A6 FB D0 C6 E9 70 56 1E 14 D9 93 07 93 E6 36 5E FE B8 A4 5F 9A 3C 71 A4 99 0D 09 DE 43 E4 23 EB D4 B6 F2 3B 56 FC 73 CB D2 BA 85 1F EE 17 C1 C6 7B 2C 83 65 02 4A 8D D1 5B 6C 50 00 7A 1A 93 B6 B6 5B 18 31 B3 C1 1C AD 5B D9 65 F6 24 29 B7 A0 0B 24 76 20 AE CE 43 98 94 7A DB 92 F0 C8 CE 9F B9 8C E1 28 4A F0 22 D8 54 7E 9C 6B 8C 6B 47 A2 D0 28 12 BE 5E C8 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 CA DF 4A 0A 62 99 49 01 2C 00 04 60 00 01 DF 4C 10 35 38 39 38 30 33 2A 2A 2A 2A 2A 2A 35 31 34 39 DF 4D 05 05 00 00 50 00 DF 4F 01 00 DF 34 10 55 31 35 54 54 4B 4E 45 4F 56 31 30 32 30 ?? ?? DF EF 4C 06 00 25 00 00 00 00 DF EF 4D 30 8F 4A 6D 08 90 40 7A 0B 50 73 1E 59 8E 39 1C F9 D3 CE C5 62 41 56 BD 03 77 3B 46 7D FC 5B F5 A9 E3 27 B5 29 06 49 56 57 34 8E 49 F0 69 5B 4A 51",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in EMA_TTK002.txt
COMMANDS = {
    "Ping (18-01)": ("18 01", 5000),
    "Get firmware version Protocol 2 (29-00)": ("29 00", 5000),
    "Set Param to Default (04-09)": ("04 09", 5000),
    "Get Params (03-02)": ("03 02", 5000),
    "Clean the flash (04-F0)": ("04 F0", 5000),
    "Expire date output_Masked": ("04 00 FF EE 1D 05 04 04 2A 0C 30", 5000),
    "PrePAN 00 04 2A 0C": ("04 00 FF EE 1D 04 00 04 2A 0C", 5000),
    "PrePAN 06 04 2A 0C": ("04 00 FF EE 1D 04 06 04 2A 0C", 5000),
    "PrePAN 07 04 2A 0C": ("04 00 FF EE 1D 04 07 04 2A 0C", 5000),
    "PosPAN 04 00 2A 0C": ("04 00 FF EE 1D 04 04 00 2A 0C", 5000),
    "PosPAN 04 04 2A 0C": ("04 00 FF EE 1D 04 04 04 2A 0C", 5000),
    "PosPAN 04 05 2A 0C": ("04 00 FF EE 1D 04 04 05 2A 0C", 5000),
    "MaskAscii 04 04 20 0C": ("04 00 FF EE 1D 04 04 04 20 0C", 5000),
    "MaskAscii 04 04 7E 0C": ("04 00 FF EE 1D 04 04 04 7E 0C", 5000),
    "MaskAscii 04 04 7F 0C": ("04 00 FF EE 1D 04 04 04 7F 0C", 5000),
    "MaskHex 04 04 2A 0A": ("04 00 FF EE 1D 04 04 04 2A 0A", 5000),
    "MaskHex 04 04 2A 0F": ("04 00 FF EE 1D 04 04 04 2A 0F", 5000),
    "MaskHex 04 04 2A 4B": ("04 00 FF EE 1D 04 04 04 2A 4B", 5000),
    "0-use TDES to encrypt (C7-32)": ("C7 32 00", 5000),
    "1-use AES to encrypt (C7-32)": ("C7 32 01", 2000),
    "Get account DUKPT encryption type (C7-33)": ("C7 33", 2000),
    "Erase All Key (83-00)": ("83 00", 2000),
    "***** Check DUKPT Key *****": ("81 02", 5000),
    "Check DUKPT Keys (81-02)": ("81 02", 5000),
    "Check DUKPT Key (81-04) - 05": ("81 04 05", 5000),
    "Check DUKPT Key (81-04) - 06": ("81 04 06", 5000),
    "Check DUKPT Key (81-04) - 07": ("81 04 07", 5000),
    "Get DUKPT Key Serial Number (KSN) (81-0A)": ("81 0A 06", 5000),
    "Get DUKPT Key Serial Number (KSN) (81-0A) (2)": ("81 0A 05", 5000),
    "Load Plaintext Key - command 1 (80-00)": ("80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext Key - command 2 (80-00)": ("80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Encrypted KPK (80-01)": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", 2000),
    "Enter DUKPT Key (81-00)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", 2000),
    "Enable Data Encryption (C7-36) - 02": ("C7 36 02", 5000),
    "Enable Data Encryption (C7-36) - 03": ("C7 36 03", 2000),
    "Dis-able Data Encryption (C7-36)": ("C7 36 00", 5000),
    "Get Data Encryption (C7-37)": ("C7 37", 5000),
    "Auto Poll (01-01)": ("01 01 00", 10000),
    "Burst On (04-00)": ("04 00 FF F7 01 01", 5000),
    "Poll on Demand (01-01)": ("01 01 01", 10000),
    "Burst Off (04-00)": ("04 00 FF F7 01 00", 10000),
    "Activate Transaction (02-01) - 9F02": ("02 01 0A 9F 02 06 00 00 00 00 10 00", 5000),
    "Activate Transaction (02-40) - 9F02": ("02 40 0A 9F 02 06 00 00 00 00 10 00", 10000),
    "Auto Poll (01-01) (2)": ("01 01 00", 10000),
    "Burst Off (04-00) (2)": ("04 00 FF F7 01 00", 10000),
    "03-00------Get Transaction Result": ("03 00", 5000),
    "03-40------Get Transaction Result": ("03 40", 3000),
    "Burst AutoExit (04-00)": ("04 00 FF F7 01 02", 5000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = " ".join(str(reply).upper().split()) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that arrived before this command do not count any more
    for i in range(20):
        if not poll(50):
            break
    del replies[:]


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at, quiet_until, pending
    if not pending:
        clear_replies()
    pending = False
    body, timeout = COMMANDS[tid]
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
        DL.SetWindowText("Orange", "[" + tid + "] no response")


def matches(reply, pattern):
    # "??" = any byte, "**" = optional byte
    # a run of optional bytes is written as {0,n}: single optional groups make a failed search extremely slow
    import re
    from itertools import groupby
    rx = ""
    for byte, run in groupby(pattern.split()):
        n = len(list(run))
        if byte == "??":
            rx += "(?:[0-9A-F]{2} ?){%d}" % n
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?){0,%d}" % n
        else:
            rx += (byte + " ?") * n
    return re.search(rx, reply + " ") is not None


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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
Err0BCounter = 0
RxStatus = 0

def precondition():
    global result
    if result:
        log("Erase All Keys...")
        send("Erase All Key (83-00)")
        result = wait("Erase all key successfully", 2000)
        pause(200)

    if result:
        log("Set DUKPT Key Encryption Type...")
        send("1-use AES to encrypt (C7-32)")
        result = wait("Set encryption type successfully", 2000)
        pause(200)

    if result:
        log("Get DUKPT Key Encryption Type...")
        send("Get account DUKPT encryption type (C7-33)")
        result = wait("Check encryption - AES", 2000)
        pause(200)
    log("Loading DUKPT key...")
    send("Load Plaintext Key - command 1 (80-00)")
    result = wait("Load Plaintext Key successfully", 2000)
    pause(200)

    if result:
        send("Load Plaintext Key - command 2 (80-00)")
        result = wait("Load Plaintext Key successfully", 2000)
        pause(200)

    if result:
        send("Load Encrypted KPK (80-01)")
        result = wait("Load Plaintext Key successfully", 2000)
        pause(200)

    if result:
        send("Enter DUKPT Key (81-00)")
        result = wait("Load DUKPT Key successfully", 2000)
        pause(200)

    if result:
        send("Enable Data Encryption (C7-36) - 03")
        result = wait("Data Encryption enable", 2000)
        pause(200)


def POM():
    global result
    if result:
        log("Poll on Demand")
        send("Poll on Demand (01-01)")
        result = wait("Poll mode response", 10000)


def AUTOPOL():
    global result
    if result:
        log("Auto Poll")
        send("Auto Poll (01-01) (2)")
        result = wait("Poll mode response", 10000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMA_TTK002")
Err0BCounter = 0
RxStatus = 0

if result:
    log("Burst mode Off")
    send("Burst Off (04-00) (2)")
    result = wait("Burst mode response", 10000)

if result:
    log("Poll on Demand")
    send("Poll on Demand (01-01)")
    result = wait("Poll mode response", 10000)
POM()
precondition()
log("--- TTK1")
send("Activate Transaction (02-40) - 9F02")
RxStatus = wait("Activate transaction response - TTK1", 10000)

if not RxStatus:
    log("IDT Std MSR card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
precondition()
log("--- TTK2")
send("Activate Transaction (02-40) - 9F02")
RxStatus = wait("Activate transaction response - TTK2", 10000)

if not RxStatus:
    log("Discover card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
precondition()
log("--- TTK3")
send("Activate Transaction (02-40) - 9F02")
RxStatus = wait("Activate transaction response - TTK3", 10000)

if not RxStatus:
    log("JIS I card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
precondition()
log("--- TTK4")
send("Activate Transaction (02-40) - 9F02")
RxStatus = wait("Activate transaction response - TTK4", 10000)

if not RxStatus:
    log("JIS II card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
precondition()
log("--- TTK5")
send("Activate Transaction (02-40) - 9F02")
RxStatus = wait("Activate transaction response - TTK5", 10000)

if not RxStatus:
    log("JIS II card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
POM()
precondition()
AUTOPOL()
log("---  TTK1")
pause(4000)
send("03-40------Get Transaction Result")
RxStatus = wait("get transaction result response - TTK1", 3000)

if not RxStatus:
    log("IDT card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
POM()
precondition()
AUTOPOL()
log("--- TTK2")
pause(4000)
send("03-40------Get Transaction Result")
RxStatus = wait("get transaction result response - TTK2", 3000)

if not RxStatus:
    log("Discover card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
POM()
precondition()
AUTOPOL()
log("--- TTK3")
pause(4000)
send("03-40------Get Transaction Result")
RxStatus = wait("get transaction result response - TTK3", 3000)

if not RxStatus:
    log("JIS I card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
POM()
precondition()
AUTOPOL()
log("--- TTK4")
pause(4000)
send("03-40------Get Transaction Result")
RxStatus = wait("get transaction result response - TTK4", 3000)

if not RxStatus:
    log("JIS II card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)
POM()
precondition()
AUTOPOL()
log("--- TTK5")
pause(4000)
send("03-40------Get Transaction Result")
RxStatus = wait("get transaction result response - TTK5", 3000)

if not RxStatus:
    log("JIS II card does not return expected data")
    Err0BCounter = Err0BCounter + 1
pause(200)

if Err0BCounter:
    log("%s command(s) found, which did not return proper card data as expected. Please check the log file for details." % Err0BCounter)
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
