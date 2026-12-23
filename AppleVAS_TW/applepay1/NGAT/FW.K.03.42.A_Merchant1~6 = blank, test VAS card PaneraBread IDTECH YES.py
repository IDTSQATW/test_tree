# applepay1: Apple VAS with all 6 merchants blank: every VAS request must fail (02 57 + VAS status), Pay Only must
# answer "request payment" (02 0A .. 6A 82). A failed tap is counted and the test goes on.
# Converted from applepay1.pts. Cards in the iPhone Wallet: Panera Bread, IDTECH ENCRYPTION YES.
# (the SmartTap part of the .pts never runs, it is not converted)

import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# name: (command, timeout in ms)
COMMANDS = {
    "Poll on demand": ("01 01 01", 2000),
    "Get FW ver (29-00)": ("29 00", 1000),
    "Set Merchant 1 - Blank": ("04 11 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 10000),
    "Set Merchant 2 - Blank": ("04 11 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 10000),
    "Set Merchant 3 - Blank": ("04 11 03 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 10000),
    "Set Merchant 4 - Blank": ("04 11 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 10000),
    "Set Merchant 5 - Blank": ("04 11 05 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 10000),
    "Set Merchant 6 - Blank": ("04 11 06 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 10000),
    "Get Merchant 1": ("03 11 01", 10000),
    "Get Merchant 2": ("03 11 02", 10000),
    "Get Merchant 3": ("03 11 03", 10000),
    "Get Merchant 4": ("03 11 04", 10000),
    "Get Merchant 5": ("03 11 05", 10000),
    "Get Merchant 6": ("03 11 06", 10000),
    "ACT - VAS Only": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01", 10000),
    "ACT - VAS Only (Liteon)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01", 10000),
    "ACT - VAS Only (NEO2)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", 10000),
    "ACT - VAS OR Pay": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01", 10000),
    "ACT - VAS OR Pay (Liteon)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01", 10000),
    "ACT - VAS OR Pay (NEO2)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", 10000),
    "ACT - VAS AND Pay": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", 10000),
    "ACT - VAS AND Pay (Liteon)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", 10000),
    "ACT - VAS AND Pay (NEO2)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", 10000),
    "ACT - Pay Only": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01", 10000),
    "ACT - Pay Only (Liteon)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01", 10000),
    "ACT - Pay Only (NEO2)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF EE 01 01 01", 10000),
    "ACT - VAS URL Only Protocol": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00", 10000),
    "ACT - VAS URL Only Protocol (Liteon)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 00", 10000),
    "ACT - VAS URL Only Protocol (NEO2)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 00", 10000),
    "ACT - VAS Only - Beeps & Silent CommErr": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 07", 10000),
    "ACT - VAS Only - Beeps & Silent CommErr (Liteon)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 07", 10000),
    "ACT - VAS Only - Beeps & Silent CommErr (NEO2)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 07", 10000),
    "ACT - VAS OR Pay - Beeps & Silent CommErr": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 03", 10000),
    "ACT - VAS OR Pay - Beeps & Silent CommErr (Liteon)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 03", 10000),
    "ACT - VAS OR Pay - Beeps & Silent CommErr (NEO2)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF EE 01 01 03", 10000),
    "ACT - VAS AND Pay - Beeps & Silent CommErr": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 07", 10000),
    "ACT - VAS AND Pay - Beeps & Silent CommErr (Liteon)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 07", 10000),
    "ACT - VAS AND Pay - Beeps & Silent CommErr (NEO2)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF EE 01 01 07", 10000),
    "ACT - Pay Only - Beeps & Silent CommErr": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 07", 10000),
    "ACT - Pay Only - Beeps & Silent CommErr (Liteon)": ("02 01 30 9F 02 06 00 00 00 00 00 01 DF EC 40 01 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 07", 10000),
    "ACT - Pay Only - Beeps & Silent CommErr (NEO2)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF EE 01 01 07", 10000),
    "ACT - VAS Only URL Protocol - Beeps & Silent CommErr": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 06", 10000),
    "ACT - VAS Only URL Protocol - Beeps & Silent CommErr (Liteon)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 06", 10000),
    "ACT - VAS Only URL Protocol - Beeps & Silent CommErr (NEO2)": ("02 01 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 06", 10000),
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "VP3300_liteon": "56 69 56 4F 74 65 63 68 32 00 29 00 00 1A 56 50 33 33 30 30 20 55 53 42 20 4E 45 4F 20 76 31 2E ?? ?? 2E ?? ?? ?? 2E 35 ?? ??",
    "Set Merchant blank response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Get Merchant 1 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 2B B2",
    "Get Merchant 2 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 CE 94",
    "Get Merchant 3 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 03 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 62 69",
    "Get Merchant 4 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 04 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 14 F9",
    "Get Merchant 5 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 05 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 B8 04",
    "Get Merchant 6 blank response": "56 69 56 4F 74 65 63 68 32 00 03 00 00 63 06 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 5D 22",
    "VAS fail response": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF 02 04 82 ?? ?? ?? 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 ?? ??",
    "VAS fail response (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ** ** ** ** ** ** FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF EE 02 04 80 ?? ?? ??",
    "VAS fail response URL": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? 9F 25 20 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 DF 02 04 ?? ?? ?? ?? 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 01 ?? ??",
    "VAS fail response URL (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? 00 00 00 00 ** ** ** ** ** ** FF EE 06 ** ** ?? 9A 03 ?? ?? ?? 9F 21 03 ?? ?? ?? DF EE 02 04 ?? ?? ?? ??",
    "request payment response": "56 69 56 4F 74 65 63 68 32 00 02 0A ?? ?? ?? 6A 82 ??",
}

VAS = "VAS fail response"
VAS_URL = "VAS fail response URL"

# command, expected reply. The first 5 are used for both cards
TAPS = (
    ("ACT - VAS Only", VAS),
    ("ACT - VAS OR Pay", VAS),
    ("ACT - VAS AND Pay", VAS),
    ("ACT - Pay Only", "request payment response"),
    ("ACT - VAS URL Only Protocol", VAS_URL),
    ("ACT - VAS Only - Beeps & Silent CommErr", VAS),
    ("ACT - VAS OR Pay - Beeps & Silent CommErr", VAS),
    ("ACT - VAS AND Pay - Beeps & Silent CommErr", VAS),
    ("ACT - Pay Only - Beeps & Silent CommErr", "request payment response"),
    ("ACT - VAS Only URL Protocol - Beeps & Silent CommErr", VAS_URL),
)

# The three versions of every ACT command. NEO1 has none: nothing is sent, same as in Docklight
SUFFIX = {"GR": "", "Liteon": " (Liteon)", "NEO2": " (NEO2)"}

received = ""        # all frames since the last clear_replies()
no_reply_at = None   # start time of a command that got no reply
quiet_until = 0      # NGAT can lose a frame for some time after a command without reply
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the table above and keep its replies for wait()
    global received, no_reply_at, quiet_until
    command, timeout_ms = COMMANDS[name]
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    frames = []
    if now_ms() - start < timeout_ms:      # else: no reply, NGAT still holds the previous one
        for i in range(10):
            frame = spaced(DL.Get_RXResponse(i))
            if not frame:
                break
            frames.append(frame)
    if frames:
        received += " " + " ".join(frames)
        no_reply_at = None
        quiet_until = 0
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
        no_reply_at = start
        quiet_until = now_ms() + 3000


def wait(name, limit_ms):
    # 1 = expected reply received, 0 = not. Checks the frames received so far, then listens up to limit_ms.
    # After a command without reply the time already waited counts.
    global received
    end = (now_ms() if no_reply_at is None else no_reply_at) + limit_ms
    while not matches(RX[name]):
        if now_ms() >= end:
            DL.SetWindowText("Orange", "[%s] not received (%d ms)" % (name, limit_ms))
            return 0
        frame = listen(100)
        if frame:
            received += " " + frame
        else:
            pause(10)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def matches(pattern):
    # ?? = any byte, ** = optional byte
    pattern = pattern.replace("??", "[0-9A-F]{2}").replace(" **", "(?: [0-9A-F]{2})?")
    return re.search(pattern, received) is not None


def listen(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        frame = spaced(DL.GetResponse(ms))
    except Exception:
        frame = ""
    if frame:
        log("RX (no command sent): " + frame)
    return frame


def clear_replies():
    # Frames that arrived before the next command do not count any more
    global received
    for i in range(20):
        if not listen(50):
            break
    received = ""


def spaced(frame):
    # "5669..." or "56 69 ..." => "56 69 ..."
    frame = "".join(str(frame or "").upper().split())
    return " ".join(frame[i:i + 2] for i in range(0, len(frame), 2))


def message(text):
    # Show a message box. True = OK / Yes
    global no_reply_at
    if quiet_until > now_ms():
        pause(quiet_until - now_ms())
    answer = DL.ShowMessageBox("", text, 0)
    no_reply_at = None
    return answer == 1


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def step(name, expected):
    # Send one command and check its reply
    pause(500)
    clear_replies()
    log("--- " + name)
    send(name)
    return wait(expected, 10000)


def is_liteon():
    pause(500)
    clear_replies()
    log("--- Get FW ver (29-00)")
    send("Get FW ver (29-00)")
    pause(500)
    return wait("VP3300_liteon", 600)


def tap(card, name, expected):
    # Ask for a tap, send the command of this reader type and check the reply
    pause(1000)
    message("place iphone and choose " + card + " card after press ok.")
    clear_replies()
    log("--- " + name)
    if card == "IDTECH ENCRYPTION YES" and name == "ACT - Pay Only":
        # Docklight sends the GR command to every reader except Liteon here
        send(name + (" (Liteon)" if reader_type == "Liteon" else ""))
    elif reader_type in SUFFIX:
        send(name + SUFFIX[reader_type])
    if reader_type == "NEO2" and expected in (VAS, VAS_URL):
        expected += " (NEO2)"
    return wait(expected, 10000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: applepay1")
reader_type = ask_reader_type()
log("readerType = " + reader_type)
pause(500)
send("Poll on demand")
pause(500)
if is_liteon():
    reader_type = "Liteon"
    log("Reader for VP3300 Liteon")

# ---------------- MERCHANTS ----------------
result = 1
for merchant in range(1, 7):
    if result:
        result = step("Set Merchant %d - Blank" % merchant, "Set Merchant blank response")
for merchant in range(1, 7):
    if result:
        result = step("Get Merchant %d" % merchant, "Get Merchant %d blank response" % merchant)
pause(500)
send("Poll on demand")

# ---------------- TAPS ----------------
if result:
    failed = 0
    for card, taps in (("Panera Bread", TAPS), ("IDTECH ENCRYPTION YES", TAPS[:5])):
        log("---------- " + card + " card ----------")
        for name, expected in taps:
            if not tap(card, name, expected):
                failed += 1
                log("** FAIL **")
    log("Failed taps: %d" % failed)
    result = 0 if failed else 1

# ---------------- RESULT ----------------
if not result:
    fail("Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
