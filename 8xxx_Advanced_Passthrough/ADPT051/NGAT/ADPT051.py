# ADPT051: converted from ADPT051.pts
import re

RetOfStep = True
Result = True

# Command name -> TID in ADPT051.txt
TIDS = {
    "Pass-Through Mode, Start  Note: CRC LSB/MSB Manual Coding": "Pass-Through Mode, Start Note - CRC LSB/MSB Manual Coding",
    "PT Atenna Control, Enable Note: CRC LSB/MSB Manual Coding": "PT Atenna Control, Enable Note - CRC LSB/MSB Manual Coding",
    "PT Atenna Control, Disable Note: CRC LSB/MSB Manual Coding": "PT Atenna Control, Disable Note - CRC LSB/MSB Manual Coding",
    "Pass-Through Mode, Stop Note: CRC LSB/MSB Manual Coding": "Pass-Through Mode, Stop Note - CRC LSB/MSB Manual Coding",
    "PT Poll for Token Note: CRC LSB/MSB Manual Coding": "PT Poll for Token Note - CRC LSB/MSB Manual Coding",
    "NCR Pass Through - Antenna On, Poll Token Off, No Beep, LED 0 On": "NCR Pass Through - Antenna On, Poll Token Off, No Beep, LED 0 On",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 0 On": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 0 On (2)",
    "NCR Pass Through - Antenna On, Poll Token Off, 2 Beep, LED 0 On": "NCR Pass Through - Antenna On, Poll Token Off, 2 Beep, LED 0 On",
    "NCR Pass Through - Antenna On, Poll Token Off, 3 Beep, LED 0 On": "NCR Pass Through - Antenna On, Poll Token Off, 3 Beep, LED 0 On",
    "NCR Pass Through - Antenna On, Poll Token Off, 4 Beep, LED 0 On": "NCR Pass Through - Antenna On, Poll Token Off, 4 Beep, LED 0 On",
    "NCR Pass Through - Antenna On, Poll Token Off, 5 Beep, LED 0 On": "NCR Pass Through - Antenna On, Poll Token Off, 5 Beep, LED 0 On",
    "NCR Pass Through - Antenna On, Poll Token Off, 6 Beep, LED 0 On": "NCR Pass Through - Antenna On, Poll Token Off, 6 Beep, LED 0 On",
    "NCR Pass Through - Antenna On, Poll Token Off, 7 Beep, LED 0 On": "NCR Pass Through - Antenna On, Poll Token Off, 7 Beep, LED 0 On",
    "NCR Pass Through - Antenna On, Poll Token Off, 8 Beep, LED 0 On": "NCR Pass Through - Antenna On, Poll Token Off, 8 Beep, LED 0 On",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 1 On": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 1 On",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 2 On": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 2 On",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 3 On": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 3 On",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED Out Of Range": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED Out Of Range",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 0 Off": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 0 Off",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 1 Off": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 1 Off",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 2 Off": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 2 Off",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 3 Off": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 3 Off",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 0 Blink": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 0 Blink",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 1 Blink": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 1 Blink",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 2 Blink": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 2 Blink",
    "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 3 Blink": "NCR Pass Through - Antenna On, Poll Token Off, 1 Beep, LED 3 Blink",
    "NCR Pass Through - Antenna On": "NCR Pass Through - Antenna On",
    "NCR Pass Through - Antenna Off": "NCR Pass Through - Antenna Off",
    "NCR Pass Through - Antenna On, Poll Token On, 1 Beep, LED 0 On": "NCR Pass Through - Antenna On, Poll Token On, 1 Beep, LED 0 On",
    "NCR Pass Through - Antenna On And Off Mutually Eclusive Test": "NCR Pass Through - Antenna On And Off Mutually Eclusive Test",
    "NCR Pass Through - Poll For Token, Antenna On": "NCR Pass Through - Poll For Token, Antenna On",
    "NCR Pass Through - Poll For Token, Antenna Off": "NCR Pass Through - Poll For Token, Antenna Off",
    "NCR Pass Through - Poll For Token, Antenna Off and On": "NCR Pass Through - Poll For Token, Antenna Off and On",
    "NCR Pass Through - Use LED Only": "NCR Pass Through - Use LED Only",
    "NCR Pass Through - Antenna On, Use LED": "NCR Pass Through - Antenna On, Use LED",
    "NCR Pass Through - Antenna off, Use LED": "NCR Pass Through - Antenna off, Use LED",
    "NCR Pass Through - Antenna Off and On, Use LED": "NCR Pass Through - Antenna Off and On, Use LED",
    "NCR Pass Through - Poll Token, Use LED": "NCR Pass Through - Poll Token, Use LED",
    "NCR Pass Through - Antenna On, Poll Token, Use LED": "NCR Pass Through - Antenna On, Poll Token, Use LED",
    "NCR Pass Through - Antenna Off, Poll Token, Use LED": "NCR Pass Through - Antenna Off, Poll Token, Use LED",
    "NCR Pass Through - Antenna On And Off, Poll Token, Use LED": "NCR Pass Through - Antenna On And Off, Poll Token, Use LED",
    "NCR Pass Through - LCD Index 1": "NCR Pass Through - LCD Index 1",
    "NCR Pass Through - LCD Index 2": "NCR Pass Through - LCD Index 2",
    "NCR Pass Through - LCD Index 3": "NCR Pass Through - LCD Index 3",
    "NCR Pass Through - LCD Index 4": "NCR Pass Through - LCD Index 4",
    "NCR Pass Through - LCD Index 5": "NCR Pass Through - LCD Index 5",
    "NCR Pass Through - LCD Index 6": "NCR Pass Through - LCD Index 6",
    "NCR Pass Through - LCD Index 7": "NCR Pass Through - LCD Index 7",
    "NCR Pass Through - LCD Index 8": "NCR Pass Through - LCD Index 8",
    "NCR Pass Through - LCD Index 9": "NCR Pass Through - LCD Index 9",
    "NCR Pass Through - LCD Index 0A": "NCR Pass Through - LCD Index 0A",
    "NCR Pass Through - LCD Index OB": "NCR Pass Through - LCD Index OB",
    "NCR Pass Through - Amount 0.02": "NCR Pass Through - Amount 0.02",
    "NCR Pass Through - Amount 1999.55": "NCR Pass Through - Amount 1999.55",
    "NCR Pass Through - 86 command Amount 0.02": "NCR Pass Through - 86 command Amount 0.02",
    "NCR Pass Through - FE Hell": "NCR Pass Through - FE Hell",
    "NCR Pass Through - FE Hello World Null Terminated with Formating": "NCR Pass Through - FE Hello World Null Terminated with Formating",
    "NCR Pass Through - 7 Char FE Hello World Null Terminated Formatting": "NCR Pass Through - 7 Char FE Hello World Null Terminated Formatting",
    "NCR Pass Through - FE Hello World Null Terminated formatted": "NCR Pass Through - FE Hello World Null Terminated formatted",
    "NCR With out Formating and wrapped": "NCR With out Formating and wrapped",
    "FE New Line": "FE New Line",
    "FE Multiple Formats": "FE Multiple Formats",
    "NCR Pass Through - 46 Command \"100\"": "NCR Pass Through - 46 Command \"100\"",
    "NCR Pass Through - 47 Command Amount 0.02": "NCR Pass Through - 47 Command Amount 0.02",
    "STORE LCD MESSAGE - Index 08 \"HELLO WORLD\" Centered": "STORE LCD MESSAGE - Index 08 \"HELLO WORLD\" Centered",
    "STORE LCD MESSAGE - Index 09 \"HELLO WORLD\" 2 Lines": "STORE LCD MESSAGE - Index 09 \"HELLO WORLD\" 2 Lines",
    "STORE LCD MESSAGE - Index 0A \"HELLO WORLD\" Not Centered": "STORE LCD MESSAGE - Index 0A \"HELLO WORLD\" Not Centered",
    "SET LCD MESSAGE - Index x": "SET LCD MESSAGE - Index x",
    "New": "New",
}

# Expected replies
RX = {
    "Pass Through Response": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
}
replies = []         # replies of the last command
check_point = []


def log(text):
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line.strip():
            DL.SetWindowText("Black", line)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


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


def PrintMyResult(result):
    check_point.append(result)
    if result and errCnt == 0:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    if DL.SendCommand(TIDS[key]):
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))
    else:
        DL.SetWindowText("Orange", "[" + key + "] no response")


def wait(name, limit_ms, count=1):
    # Check the replies of the last send(): 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    pattern = RX[name]
    hits = [i for i in range(len(replies)) if matches(replies[i], pattern)]
    first = hits[0] if hits else 0
    if DL.Check_RXResponse(first, pattern, False) and len(hits) >= count:
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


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


result = 1
errCnt = 0
confirm = ""
prompt = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT051")

if result:
    log("--- PassThrough Start")
    send(" Pass-Through Mode, Start  Note: CRC LSB/MSB Manual Coding")
    result = wait("Pass Through Response", 10000)

if result:
    log("--- NCR Pass Through - 7 Char FE Hello World Null Terminated Formatting")
    send(" NCR Pass Through - 7 Char FE Hello World Null Terminated Formatting")
    result = wait("Pass Through Response", 10000)

if result:
    prompt = "%sDo you See 'HELL0WO'" % prompt
    confirm = inputbox(prompt, "Enter (Y / y / N / n)", "Y / N")
    result = 1 if confirm == "y" or confirm == "Y" else 0

if result:
    log("--- PassThrough Stop")
    send(" Pass-Through Mode, Stop Note: CRC LSB/MSB Manual Coding")
    result = wait("Pass Through Response", 10000)
PrintMyResult(result)
summary()
