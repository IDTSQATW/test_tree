# FV011: converted from FV011.pts
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Positive Response": "56 69 56 4F 74 65 63 68 32 00 29 00",
}

replies = []         # replies of the last command


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    ok = DL.SendCommand(name)
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # Check the replies of the last command: 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    hits = [i for i, reply in enumerate(replies) if matches(reply, RX[name])]
    first = hits[0] if hits else 0
    if not DL.Check_RXResponse(first, RX[name], False) or len(hits) < count:
        DL.SetWindowText("Orange", "[" + name + "] not received")
        return 0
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


def matches(reply, pattern):
    return pattern in reply


def _ascii_of(vals):
    # Return the value as text only if it is all printable ASCII (CR/LF allowed, shown as ".")
    if not vals or any(not (32 <= c < 127 or c in (0x0D, 0x0A)) for c in vals):
        return ""
    return "".join(chr(c) if 32 <= c < 127 else "." for c in vals)


def show_rx_split():
    """Log each response of the last command split into header / tags (1-byte tag, 1-byte length) / CRC"""
    for r in replies:
        # One read can hold more than one packet: split at each ViVOtech2 header
        parts = [p.strip() for p in r.split(VIVO_HEADER) if p.strip()]
        for p in parts:
            b = p.split()
            if len(b) < 4:
                log("RX (short): " + " ".join(b))
                continue
            n = int(b[2], 16) * 256 + int(b[3], 16)
            log("RX header : " + str(VIVO_HEADER) + " " + str(" ".join(b[:4])) + "  (cmd " + str(b[0]) + ", status " + str(b[1]) + ", data length " + str(n) + ")")
            data = b[4:4 + n]
            i = 0
            while i < len(data):
                if i + 1 >= len(data):
                    log("  Remaining : " + " ".join(data[i:]))
                    break
                tag = data[i]
                ln = int(data[i + 1], 16)
                if i + 2 + ln > len(data):
                    log("  Remaining : " + " ".join(data[i:]))
                    break
                val = data[i + 2:i + 2 + ln]
                txt = _ascii_of([int(x, 16) for x in val])
                log("  Tag " + str(tag) + " (len " + str(ln) + ") : " + str(" ".join(val) if val else "(empty)") + str(("   \"" + txt + "\"") if txt else ""))
                i += 2 + ln
            crc = b[4 + n:]
            if crc:
                log("RX CRC    : " + " ".join(crc))


VIVO_HEADER = "56 69 56 4F 74 65 63 68 32 00"
result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: FV011")
log("--- 29-20 Get TMS")
send("29-20 Get TMS")
result = wait("Positive Response", 5000)
show_rx_split()
pause(200)
PrintMyResult(result)
summary()
