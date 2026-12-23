# CR047_1: converted from CR047_1.pts
# The commands and their timeouts are in CR047_1.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "81-02 data key": "FF FF ?? FF FF 00 FF FF FF FF FF FF",
    "81-0C data key": "02 00 00",
    "C7-36 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "04-09": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "60-xx 00 status": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00 3D 35",
    "60-xx 63 status": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
    "60-10 00 10": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C0 DF EE 25 02 00 10 57 11 47 61 73 90 01 01 00 10 D2 01 22 01 01 23 45 67 89 5A 08 47 61 73 90 01 01 00 10 5F 34 01 01 5F 20 0F 46 55 4C 4C 20 46 55 4E 43 54 49 4F 4E 41 4C 5F 24 03 20 12 31 9F 20 00 5F 25 03 95 07 01 5F 2D 08 65 73 65 6E 66 72 64 65 50 0A 56 49 53 41 43 52 45 44 49 54 4F 07 A0 00 00 00 03 10 10 84 07 A0 00 00 00 03 10 10 DF EE 23 00 9F 39 01 07",
    "df30": "FF EE 01 04 DF 30 01 01",
    "60-10 00 10 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? E0 ** ** ** ** ** ** DF EE 25 02 00 10 57 11 47 61 73 90 01 01 00 10 D2 01 22 01 01 23 45 67 89 5A 08 47 61 73 90 01 01 00 10 5F 34 01 01 5F 20 0F 46 55 4C 4C 20 46 55 4E 43 54 49 4F 4E 41 4C 5F 24 03 20 12 31 9F 1E 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 1F 16 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 20 00 5F 25 03 95 07 01 5F 2D 08 65 73 65 6E 66 72 64 65 50 0A 56 49 53 41 43 52 45 44 49 54 4F 07 A0 00 00 00 03 10 10 84 07 A0 00 00 00 03 10 10 DF EE 23 00 9F 39 01 05 9F 53 00 DF 4F 00 ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** FF EE 01 05 DF EE 30 01 01",
    "60-11 00 04": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C0 DF EE 25 02 00 04 9F 10 07 06 01 1A 03 90 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 80 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 9F 4D 00 9F 4F 00 9F 13 00 95 05 42 80 00 00 00 9B 02 C8 00 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 9F 39 01 07",
    "df30 + dfee26": "FF EE 01 04 DF 30 01 01 DF EE 26 01 C0",
    "60-11 00 04 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? E0 ** ** ** ** ** ** DF EE 25 02 00 04 4F 07 A0 00 00 00 03 10 10 5A 08 47 61 73 90 01 01 00 10 50 0A 56 49 53 41 43 52 45 44 49 54 57 11 47 61 73 90 01 01 00 10 D2 01 22 01 01 23 45 67 89 82 02 5C 00 84 07 A0 00 00 00 03 10 10 8E 0C 00 00 00 00 00 00 00 00 5F 03 00 00 95 05 ?? ?? ?? ?? ?? 9A 03 ?? ?? ?? 9B 02 ?? ?? 9C 01 00 99 00 5F 20 0F 46 55 4C 4C 20 46 55 4E 43 54 49 4F 4E 41 4C 5F 24 03 20 12 31 5F 25 03 95 07 01 5F 28 02 08 40 5F 2A 02 08 40 5F 2D 08 65 73 65 6E 66 72 64 65 5F 34 01 01 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 9F 07 02 FF C0 9F 08 02 00 8C 9F 09 02 00 96 9F 0B 00 9F 0D 05 00 00 00 00 00 9F 0E 05 00 00 00 00 00 9F 0F 05 00 00 00 00 00 9F 10 07 06 01 1A 03 90 00 00 9F 11 01 01 9F 12 0D 43 52 45 44 49 54 4F 44 45 56 49 53 41 9F 13 00 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1A 02 08 40 9F 1C 08 38 37 36 35 34 33 32 31 9F 1E 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 20 00 9F 21 03 ?? ?? ?? 9F 24 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 80 9F 33 03 60 08 C8 9F 34 03 5F 03 02 9F 35 01 25 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 53 00 DF 21 00 DF EE 23 00 9F 39 01 05 DF EE 51 00 9F 5B 00 ** ** ** ** ** ** FF EE 01 05 DF EE 30 01 01",
    "60-11 00 04 (NEO2) 2": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? E0 ** ** ** ** ** ** DF EE 25 02 00 04 4F 07 A0 00 00 00 03 10 10 5A 08 47 61 73 90 01 01 00 10 50 0A 56 49 53 41 43 52 45 44 49 54 57 11 47 61 73 90 01 01 00 10 D2 01 22 01 01 23 45 67 89 82 02 5C 00 84 07 A0 00 00 00 03 10 10 8E 0C 00 00 00 00 00 00 00 00 5F 03 00 00 95 05 ?? ?? ?? ?? ?? 9A 03 ?? ?? ?? 9B 02 ?? ?? 9C 01 00 99 00 5F 20 0F 46 55 4C 4C 20 46 55 4E 43 54 49 4F 4E 41 4C 5F 24 03 20 12 31 5F 25 03 95 07 01 5F 28 02 08 40 5F 2A 02 08 40 5F 2D 08 65 73 65 6E 66 72 64 65 5F 34 01 01 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 9F 07 02 FF C0 9F 08 02 00 8C 9F 09 02 00 96 9F 0B 00 9F 0D 05 00 00 00 00 00 9F 0E 05 00 00 00 00 00 9F 0F 05 00 00 00 00 00 9F 10 07 06 01 1A 03 90 00 00 9F 11 01 01 9F 12 0D 43 52 45 44 49 54 4F 44 45 56 49 53 41 9F 13 00 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1A 02 08 40 9F 1C 08 38 37 36 35 34 33 32 31 9F 1E 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 20 00 9F 21 03 ?? ?? ?? 9F 24 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 80 9F 33 03 60 08 C8 9F 34 03 5F 03 02 9F 35 01 25 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 53 00 9F 5B 00 9F 39 01 05 DF 21 00 DF EE 23 00 DF EE 51 00 FF EE 01 05 DF EE 30 01 01",
    "60-12 00 02": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C0 ** ** ** ** ** ** DF EE 25 02 00 02 9F 10 07 06 01 1A 03 60 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 40 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 9F 4D 00 9F 4F 00 9F 13 00 95 05 ?? ?? ?? ?? ?? 9B 02 F8 00 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 99 00 9F 39 01 07",
    "9f5b + df30 + dfee26": "9F 5B 00 FF EE 01 04 DF 30 01 01 DF EE 26 01 C0",
    "60-12 00 02 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? E0 ** ** ** ** ** ** DF EE 25 02 00 02 8A 02 30 30 9F 10 07 06 01 1A 03 60 00 00 9F 26 08 88 2D 84 27 A2 68 E2 14 9F 27 01 40 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 9F 13 00 95 05 ?? ?? ?? ?? ?? 9B 02 ?? ?? 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 DF EE 51 00 99 00 DF 21 00 9F 39 01 05 9F 53 00 ** ** ** ** ** ** FF EE 01 05 DF EE 30",
    "60-13 (for 60-11)": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C0 9F 10 07 06 01 1A 03 90 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 80 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 9F 4D 00 9F 13 00 95 05 42 80 00 00 00 9B 02 C8 00 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 9F 39 01 07",
    "60-13 (for 60-11) (NEO2)": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? E0 ** ** ** ** ** ** 9F 10 07 06 01 1A 03 90 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 80 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 9F 4D 00 9F 13 00 95 05 ?? ?? ?? ?? ?? 9B 02 ?? ?? 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 9F 39 01 05",
    "60-13 (for 60-12)": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C0 9F 10 07 06 01 1A 03 60 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 40 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 9F 4D 00 9F 13 00 95 05 42 80 00 00 00 9B 02 F8 00 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 99 00 9F 39 01 07 9F 5B 00",
    "60-13 (for 60-12) (NEO2)": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? E0 ** ** ** ** ** ** 9F 10 07 06 01 1A 03 60 00 00 9F 26 08 ?? ?? ?? ?? ?? ?? ?? ?? 9F 27 01 40 9F 36 02 00 01 9F 37 04 ?? ?? ?? ?? 9F 02 06 00 00 00 00 02 00 9F 4D 00 9F 13 00 95 05 ?? ?? ?? ?? ?? 9B 02 ?? ?? 9F 03 06 00 00 00 00 00 00 9F 34 03 5F 03 02 99 00 9F 5B 00 9F 39 01 05",
    "dfee26": "DF EE 26 01 C0",
    "dfee26 (NEO2)": "DF EE 26 02 E0 00",
    "dfef4c-4d": "DF EF 4C 06 00 24 00 00 00 00 DF EF 4D 24 3B 34 37 36 31 37 33 39 30 30 31 30 31 30 30 31 30 3D 32 30 31 32 32 30 31 30 31 32 33 34 35 36 37 38 39 3F",
}
# name: (command, timeout in ms), same as in CR047_1.txt
COMMANDS = {
    "60-16": ("60 16 02", 5000),
    "60-16 Contact Set ICS Identification (04)": ("60 16 04", 3000),
    "60-03 Contact Set Application Data (VISA)": ("60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", 3000),
    "60-06 Contact Set Terminal Data": ("60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 07 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", 5000),
    "60-06 4C config (NEO2)": ("60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", 3000),
    "60-0A Contact Set CA Public Key": ("60 0A A0 00 00 99 99 E1 01 01 F8 70 7B 9B ED F0 31 E5 8A 9F 84 36 31 B9 0C 90 D8 0E D6 95 00 00 00 03 70 00 99 C5 B7 0A A6 1B 4F 4C 51 B6 F9 0B 0E 3B FB 7A 3E E0 E7 DB 41 BC 46 68 88 B3 EC 8E 99 77 C7 62 40 7E F1 D7 9E 0A FB 28 23 10 0A 02 0C 3E 80 20 59 3D B5 0E 90 DB EA C1 8B 78 D1 3F 96 BB 2F 57 EE DD C3 0F 25 65 92 41 7C DF 73 9C A6 80 4A 10 A2 9D 28 06 E7 74 BF A7 51 F2 2C F3 B6 5B 38 F3 7F 91 B4 DA F8 AE C9 B8 03 F7 61 0E 06 AC 9E 6B", 3000),
    "60-10 fallback": ("60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", 10000),
    "60-11": ("60 11 00 00 78", 10000),
    "60-12": ("60 12 01 8A 02 30 30 91 0A 11 22 33 44 55 66 77 88 30 30", 10000),
    "60-13 (for 60-11)": ("60 13 9F 10 9F 26 9F 27 9F 36 9F 37 9F 02 9F 4D 9F 13 95 9B 9F 03 9F 34 9F 39", 10000),
    "60-13 (for 60-12)": ("60 13 9F 10 9F 26 9F 27 9F 36 9F 37 9F 02 9F 4D 9F 13 95 9B 9F 03 9F 34 99 9F 5B 9F 39", 10000),
    "05-01 Cancel transaction": ("05 01", 5000),
    "04-09": ("04 09", 10000),
    "First response control = Send First Response 0x63": ("04 00 DF ED 59 01 00", 5000),
    "C7-36 -- 03": ("C7 36 03", 2000),
    "81-02": ("81 02", 2000),
    "81-0C": ("81 0C", 2000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def message(text, title=""):
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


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
    # A reply of the command itself that takes longer than limit_ms is a failure.
    pattern = RX[name]
    now = watch.Elapsed.TotalMilliseconds
    end = (now if sent_at is None else sent_at) + limit_ms
    if len([r for r in replies if matches(r, pattern)]) >= count:
        if spent_ms > limit_ms:
            DL.SetWindowText("Red", "[" + name + "] received in %d ms, limit %d ms => too slow" % (int(spent_ms), int(limit_ms)))
            return 0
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


def invert(result):
    # Used when a reply must NOT arrive: received = fail
    return 0 if result else 1


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
r1 = 0
r2 = 0
r3 = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR047_1")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Check if the reader has data key (This case should remove data key)")

    if readerType != "NEO2":
        send("81-02")
        result = wait("81-02 data key", 2000)
    elif readerType == "NEO2":
        send("81-0C")
        result = wait("81-0C data key", 2000)
        result = invert(result)
    pause(500)

if result:
    log("--- C7-36 -- 03")
    send("C7-36 -- 03")
    result = wait("C7-36 resp", 2000)
    pause(500)

if result:
    log("--- 04-09")
    send("04-09")
    result = wait("04-09", 10000)
    pause(1000)

if readerType == "NEO2":
    if result:
        log("--- First response control = Send First Response 0x63")
        send("First response control = Send First Response 0x63")
        result = wait("04 00", 5000)

    if result:
        log("--- 60-16 Contact Set ICS Identification (04)")
        send("60-16 Contact Set ICS Identification (04)")
        result = wait("60-xx 00 status", 3000)
        pause(1000)

    if result:
        log("--- 60-03 Contact Set Application Data (VISA)")
        send("60-03 Contact Set Application Data (VISA)")
        result = wait("60-xx 00 status", 3000)
        pause(1000)

    if result:
        log("--- 60-06 4C config (NEO2)")
        send("60-06 4C config (NEO2)")
        result = wait("60-xx 00 status", 3000)
        pause(1000)

    if result:
        log("--- 60-0A Contact Set CA Public Key")
        send("60-0A Contact Set CA Public Key")
        result = wait("60-xx 00 status", 3000)
        pause(1000)

if result:
    log("--- 60-10 Contact Start Transaction *** %s" % readerType)
    send("60-10 fallback")
    result = wait("60-xx 63 status", 10000)

    if result:
        message("Click OK --> Insert card (EMV Test Card, T=0)")

        if readerType != "NEO2":
            r1 = wait("60-10 00 10", 10000)

            if r1:
                r1 = wait("df30", 10000)
        else:
            r1 = wait("60-10 00 10 (NEO2)", 10000)

        if readerType != "NEO2":
            r2 = wait("dfee26", 2000)
        else:
            r2 = wait("dfee26 (NEO2)", 2000)

        if readerType != "NEO2":
            r3 = wait("dfef4c-4d", 2000)
        else:
            r3 = 1

        if not r1 or not r2 or (not r3):
            result = 0
            send("05-01 Cancel transaction")
            pause(1000)
    else:
        send("05-01 Cancel transaction")
        pause(1000)

if result:
    log("--- 60-11 Contact Authenticate Transaction")
    send("60-11")
    result = wait("60-xx 63 status", 10000)

    if result:
        if readerType != "NEO2":
            result = wait("60-11 00 04", 10000)

            if result:
                result = wait("df30 + dfee26", 10000)
        else:
            result = wait("60-11 00 04 (NEO2)", 3000)

            if not result:
                result = wait("60-11 00 04 (NEO2) 2", 3000)
    else:
        send("05-01 Cancel transaction")
        pause(1000)

    if result:
        log("--- 60-13 Contact Retrieve Transaction Result")
        send("60-13 (for 60-11)")

        if readerType != "NEO2":
            result = wait("60-13 (for 60-11)", 10000)
        else:
            result = wait("60-13 (for 60-11) (NEO2)", 10000)
        pause(1000)

if result:
    log("--- 60-12 Contact Apply Host Response")
    send("60-12")
    result = wait("60-xx 63 status", 10000)

    if result:
        if readerType != "NEO2":
            result = wait("60-12 00 02", 10000)

            if result:
                result = wait("9f5b + df30 + dfee26", 10000)
        else:
            result = wait("60-12 00 02 (NEO2)", 10000)
    else:
        send("05-01 Cancel transaction")
        pause(1000)

    if result:
        pause(500)
        log("--- 60-13 Contact Retrieve Transaction Result")
        send("60-13 (for 60-12)")

        if readerType != "NEO2":
            result = wait("60-13 (for 60-12)", 10000)
        else:
            result = wait("60-13 (for 60-12) (NEO2)", 10000)
        pause(1000)
else:
    send("05-01 Cancel transaction")
    pause(1500)

if not result:
    fail("Final result = FAILED")
summary()
