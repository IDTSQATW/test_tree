#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

# ---------------- Added: auto-key load (C7-6B / C7-6C / C7-67) and SendCommand fallback ----------------
import re
HDR = "56 69 56 4F 74 65 63 68 32 00"


def responses():
    # All responses received for the last command, as "XX XX ..." strings
    out = []
    for i in range(10):
        try:
            r = DL.Get_RXResponse(i)
        except Exception:
            break
        if r is None or str(r).strip() == "":
            break
        out.append(" ".join(str(r).upper().split()))
    return out


def card_replies(start, limit_ms):
    # Replies of a 02-40. A reader with contact (CT) support answers 02 63 first and sends
    # the card result later: keep reading until it comes, up to limit_ms after the send.
    out = responses()
    while out and not [r for r in out if HDR + " 02 " in r and HDR + " 02 63" not in r]:
        if (time.time() - start) * 1000 >= limit_ms:
            DL.SetWindowText("Orange", "No card result after 02 63 within %d ms" % limit_ms)
            break
        try:
            r = DL.GetResponse()
        except Exception:
            r = ""
        r = " ".join(re.findall("..", "".join(str(r or "").upper().split())))
        if r:
            DL.SetWindowText("Black", "RX: " + r)
            out.append(r)
        else:
            time.sleep(0.05)
    return out


def has(pattern, data):
    # True if the pattern is in the data ("??" = any byte)
    rx = ""
    for tk in pattern.split():
        rx += "[0-9A-F]{2} ?" if tk == "??" else re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def test_fail(tid, label):
    # the fail count is added at the end of the script (Result = False)
    DL.SetWindowText("Red", tid + ": " + label + " FAIL")


# TID -> (CMD, TIMEOUT) of BTS001-A.txt (no TIMEOUT in the .txt = 2000 ms), used when DL.SendCommand throws an error
TID_CMD = {
    "(C7-6D) Del Key Block": ("C7 6D FF FF", 2000),
    "Get DUKPT DEK Attribution based on KeySlot (C7-A3)": ("C7 A3 01 00", 2000),
    "Get Data Encryption (C7-37)": ("C7 37", 2000),
    "Get account DUKPT encryption type (C7-33)": ("C7 33", 2000),
    "(04-00) DFED3F Enable VAS Encryption": ("04 00 DF ED 3F 01 01", 2000),
    "(04-00) DFEF4B Enable Transact Output": ("04 00 DF EF 4B 03 12 00 02", 2000),
    "Poll on demand": ("01 01 01", 2000),
    "Burst mode off": ("04 00 DFEE7E 01 00", 2000),
    "(C7-6A) Get BlackBoard Private Key Hash": ("C7 6A 01", 2000),
    "(C7-6A) Get BlackBoard LTPK Hash": ("C7 6A 00", 2000),
    "(02-40) Apple VAS (NEO2)": ("02 40 30 9F 02 06 00 00 00 00 00 01 FF EE 06 1B 9F 22 02 02 00 9F 26 04 00 00 00 02 DF ED 57 06 C3 02 00 02 00 01 DF EE 01 01 03", 120000),
}


def send_tid(tid):
    # DL.SendCommand threw a NullReference error on the reader after SendIOCommand (BTS006, BTS001_AutoKey):
    # then send the same CMD with SendIOCommand. Returns True when the command was sent and answered
    try:
        return DL.SendCommand(tid)
    except Exception as e:
        if tid not in TID_CMD:
            raise
        cmd, tmo = TID_CMD[tid]
        DL.SetWindowText("Orange", "SendCommand error (" + str(e) + "), sent with SendIOCommand")
        t0 = time.time()
        DL.SendIOCommand("IDG", cmd, tmo, 1)
        # no reply until the timeout: the slots still hold the previous reply
        return (time.time() - t0) * 1000 < tmo - 50


# ---------------- Key commands computed at run time (as BTS001_AutoKey) ----------------
# "Transact Credential over ECP2.0 v1.3":
#  C7-6C data = KSN (10, from C7-6B) + AES-CBC(session key, PlainPrivateKey, zero pad) + SHA-256(PlainPrivateKey)
#    session key = TDES DUKPT data key (data variant + one-way function) from the IPEK and the KSN
#  C7-67 data = RSA-2048 public key encrypt(PlainKeySet, PKCS#1 v1.5) + SHA-256(PlainKeySet)
#    public key = modulus of the C7-6C private key, exponent 65537
# PlainPrivateKey / PlainKeySet are taken at run time from the reference commands below (the fixed C7-6C for
# KSN ...01 and the fixed C7-67 of BTS001-A.ptp), so no plain key is written in this script.
import clr
from System import Array, Byte
from System.Security.Cryptography import (DESCryptoServiceProvider, RijndaelManaged, SHA256Managed,
                                          RNGCryptoServiceProvider, CipherMode, PaddingMode)

IPEK = "82 3C B0 3A 0D C6 0B 27 AA DC 8A AF 79 CE 6E DA"   # IPEK of the document examples (KSN 629949012C00046...)
RSA_E = 65537


def _hl(s):
    return [int(x, 16) for x in s.split()]


def _lh(l):
    return " ".join(["%02X" % x for x in l])


def _arr(l):
    a = Array.CreateInstance(Byte, len(l))
    for i in range(len(l)):
        a[i] = Byte(l[i])
    return a


def _lst(a):
    return [int(x) for x in a]


def _xor(a, b):
    return [x ^ y for x, y in zip(a, b)]


def _des(k8, d8, enc=True):
    p = DESCryptoServiceProvider()
    p.Mode = CipherMode.ECB
    p.Padding = getattr(PaddingMode, "None")
    t = p.CreateEncryptor(_arr(k8), _arr([0] * 8)) if enc else p.CreateDecryptor(_arr(k8), _arr([0] * 8))
    return _lst(t.TransformFinalBlock(_arr(d8), 0, 8))


def _tdes_enc(k16, d8):
    return _des(k16[:8], _des(k16[8:], _des(k16[:8], d8), False))


def _nrkgp(key, reg):
    kl, kr = key[:8], key[8:]
    r = _xor(_des(kl, _xor(reg, kr)), kr)
    k2 = _xor(key, _hl("C0 C0 C0 C0 00 00 00 00 C0 C0 C0 C0 00 00 00 00"))
    l = _xor(_des(k2[:8], _xor(reg, k2[8:])), k2[8:])
    return l + r


def dukpt_data_key(ipek, ksn):
    # ANSI X9.24-1 TDES DUKPT current key for the KSN counter, then data variant + one-way function
    reg = ksn[2:]
    reg[5] &= 0xE0
    reg[6] = 0
    reg[7] = 0
    counter = ((ksn[7] & 0x1F) << 16) | (ksn[8] << 8) | ksn[9]
    key = list(ipek)
    bit = 0x100000
    while bit:
        if counter & bit:
            reg[5] |= (bit >> 16) & 0xFF
            reg[6] |= (bit >> 8) & 0xFF
            reg[7] |= bit & 0xFF
            key = _nrkgp(key, reg)
        bit >>= 1
    v = _xor(key, _hl("00 00 00 00 00 FF 00 00 00 00 00 00 00 FF 00 00"))
    return _tdes_enc(v, v[:8]) + _tdes_enc(v, v[8:])


def _aes_cbc(key, data, enc):
    p = RijndaelManaged()
    p.BlockSize = 128
    p.Mode = CipherMode.CBC
    p.Padding = getattr(PaddingMode, "None")
    t = p.CreateEncryptor(_arr(key), _arr([0] * 16)) if enc else p.CreateDecryptor(_arr(key), _arr([0] * 16))
    return _lst(t.TransformFinalBlock(_arr(data), 0, len(data)))


def _sha256(data):
    return _lst(SHA256Managed().ComputeHash(_arr(data)))


def _int(b):
    return long("".join(["%02X" % x for x in b]), 16)


def _bytes(n, size):
    h = "%X" % n
    h = "0" * (size * 2 - len(h)) + h
    return [int(h[i:i + 2], 16) for i in range(0, len(h), 2)]


def _plain_private_key(ref_c76c):
    # decrypt the reference C7-6C (C7 6C + data) and check its SHA-256
    d = _hl(ref_c76c)[2:]
    ksn, enc, sha = d[:10], d[10:-32], d[-32:]
    plain = _aes_cbc(dukpt_data_key(_hl(IPEK), ksn), enc, False)
    p = 1
    for i in range(plain[0]):
        p += 3 + plain[p + 1] * 256 + plain[p + 2]
    pk = plain[:p]
    if _sha256(pk) != sha:
        raise Exception("reference C7-6C does not decrypt with the IPEK")
    return pk


def _rsa_keys(pk):
    # PlainPrivateKey: 02, 00 <len2> modulus, 01 <len2> private exponent
    ln = pk[2] * 256 + pk[3]
    n = pk[4:4 + ln]
    p = 4 + ln
    ld = pk[p + 1] * 256 + pk[p + 2]
    dd = pk[p + 3:p + 3 + ld]
    return _int(n), _int(dd), len(n)


def _plain_key_set(ref_c767, n, d, size):
    c = _hl(ref_c767)[2:]
    enc, sha = c[:size], c[size:]
    em = _bytes(pow(_int(enc), d, n), size)
    if em[0] != 0 or em[1] != 2:
        raise Exception("reference C7-67: bad PKCS#1 block")
    ks = em[em.index(0, 2) + 1:]
    if _sha256(ks) != sha:
        raise Exception("reference C7-67: SHA-256 does not match")
    return ks


def _tdes_ecb(k16, d8):
    return _des(k16[:8], _des(k16[8:], _des(k16[:8], d8), False))


def ipek_from_bdk(bdk, ksn):
    # ANSI X9.24-1: IPEK from the BDK and the KSN (counter bits cleared)
    reg = ksn[:8]
    reg[7] &= 0xE0
    k2 = _xor(bdk, _hl("C0 C0 C0 C0 00 00 00 00 C0 C0 C0 C0 00 00 00 00"))
    return _tdes_ecb(bdk, reg) + _tdes_ecb(k2, reg)


# The reader may hold another DUKPT key than the one of the document (KSN 62 99 49 01 2C 00 04 6x xx xx):
# on 2026-12-21 C7-6B returned KSN FF FF FF 02 00 21 1D A0 00 01 and C7-6C made with the document IPEK
# was rejected (C7 05). For such a KSN the IPEK is derived from the BDK that this script also uses to
# decrypt the transaction data (strKey).
DOC_KSN_PREFIX = "62 99 49 01 2C 00 04 60"


def ipek_for(ksn):
    if _lh(ksn[:7]) == DOC_KSN_PREFIX[:20] and (ksn[7] & 0xE0) == 0x60:
        DL.SetWindowText("Black", "IPEK: document example key (KSN " + DOC_KSN_PREFIX + " ...)")
        return _hl(IPEK)
    DL.SetWindowText("Black", "IPEK: derived from BDK " + strKey + " and the KSN")
    return ipek_from_bdk(_hl(" ".join([strKey[i:i + 2] for i in range(0, 32, 2)])), ksn)


def build_c76c(ksn, pk):
    # C7-6C body (C7 6C + data) for the KSN given by C7-6B
    pad = pk + [0] * ((16 - len(pk) % 16) % 16)
    return [0xC7, 0x6C] + ksn + _aes_cbc(dukpt_data_key(ipek_for(ksn), ksn), pad, True) + _sha256(pk)


def build_c767(ks, n, size):
    # C7-67 body: RSA public key encryption with fresh random PKCS#1 v1.5 padding
    ps = []
    rng = RNGCryptoServiceProvider()
    while len(ps) < size - 3 - len(ks):
        b = Array.CreateInstance(Byte, 1)
        rng.GetBytes(b)
        if int(b[0]) != 0:
            ps.append(int(b[0]))
    em = [0, 2] + ps + [0] + ks
    return [0xC7, 0x67] + _bytes(pow(_int(em), RSA_E, n), size) + _sha256(ks)


def check_c767(body, n, d, size):
    # self-check: the reader's private key must give back the key set
    return _plain_key_set(_lh(body), n, d, size) is not None


# Reference commands (from BTS001-A.ptp, same as BTS006.txt): fixed C7-6C for KSN 62 99 49 01 2C 00 04 60 00 01 and fixed C7-67
REF_C76C = "C7 6C 62 99 49 01 2C 00 04 60 00 01 14 20 BA BE 49 34 69 54 13 C1 54 FE 08 97 93 3C 29 A0 12 E5 DB DA 8F 46 4B 02 D4 15 2A 42 7C 29 24 D9 78 9B DC 03 0D DA 3B 95 20 99 32 4F F4 6E EC 76 C7 67 34 AC 83 16 57 84 F1 8D 63 58 96 7B 25 66 A7 2A 05 C7 79 71 AA 28 62 CE D8 77 FF 9E D6 0C DF 10 ED 4E 75 4D 99 82 F8 8C 96 E5 70 F4 15 7B 83 9F 75 CB 92 4F C1 30 B7 68 94 B1 BD A7 30 16 23 E3 DE CD 21 D8 62 B8 AA 3D 9D C8 3A 31 16 75 DB 3D 48 AB D5 D4 4A 5E EA 3A BA 27 BC 69 C4 9A 21 84 16 73 EB 84 8C 1E E0 12 77 AE 3E 8B 83 74 E1 18 0A A1 36 C3 28 8B 09 B8 C2 39 08 AC 4F B0 B4 05 19 3A 86 D5 DF 01 C6 D6 38 9B D8 34 39 DA CB 64 36 CC 22 DC BD C6 FD 52 63 0C 02 1A FE 79 1D AD 4E AF 7B 63 C2 B8 81 44 F5 10 19 C4 87 8C 4D 4D 48 B1 B3 18 F4 DA 02 CB 4A 90 A3 59 98 84 5C 8C BB 58 AD 9B 4F D7 D2 A4 3B C8 20 49 CB 62 41 37 CA D2 BD 96 2D EA D3 C5 74 50 E7 89 7E 5C 08 BA 6B 38 A0 CA 17 AD A3 5D DF 24 A9 6E AD 8D BF 84 95 D0 1E 4F D6 1B FE 57 7D E8 D4 5E 89 2D 59 20 5D 26 98 46 86 F7 00 69 1E 1B 17 DD 48 A3 31 DD B7 5C 67 1A 81 36 C8 77 11 FD 17 5C 2F 42 21 55 6D 98 DE 70 9A 45 4D 3C 91 98 1A 81 14 4B C0 E9 D6 85 FD 75 13 12 1B E7 E1 F0 2F 2C 02 57 B8 ED 22 B0 B4 F5 5D FF 7B 44 D3 CA 42 45 D0 69 0B BC F1 6D 87 BE A2 65 63 D9 88 E1 A6 9C 9B 84 53 C1 E0 72 94 CA 8C C6 A0 B2 2B 10 4C 9F 78 F9 5F 7B C9 2A 27 E7 BC 8B 27 56 E0 8A 03 F5 19 F7 80 C5 32 84 4A EC D6 2E 71 36 13 CC F2 27 5A F3 73 EA CD CD 72 AE B9 AC 13 AF 19 64 78 A0 73 77 28 B6 21 D5 56 48 75 44 FA A5 11 50 15 A2 CC 77 1A B5 F9 BC FD 11 44 BE 41 C7 B5 4D FB AD 8B 44 0E E9 B8 BD 05 48 E3 83 9D A6 E9 53 83 EE DC 31 E4 0C AA 5F 57 2B BE 2F 1E A4 D6 07 C2 AD CD F4 D7 14 62 4F 1F 7A 77 B5 4E 41 90 1D 46 B7 BD 7D 43 23 BA D1 A8 39 2A CD 54 DD 1C 9B 6A 06"
REF_C767 = "C7 67 32 0D 3E A5 3A 36 89 86 D4 16 97 F0 04 62 BD F3 53 E4 EF 05 7F 79 60 B9 05 70 DB 45 C1 D5 47 A1 5B D5 E0 25 0F 25 BA EA E3 03 9A 01 08 1D 97 39 AE 09 0C AC C9 97 21 06 D3 5F C2 23 2C 2F 7F 51 25 74 80 82 B8 25 85 2B E8 FD 01 52 95 87 83 A2 19 80 68 0E 21 7A D7 B6 EB E7 49 0A 54 08 52 20 B2 0D 57 DB 37 86 A9 4A 09 07 50 FB F3 CA 8D 72 19 08 E9 41 93 1D D1 35 82 48 BF 0A 4A B7 C2 AA 73 85 A0 6E 90 35 5C 22 72 AB 5A 9E D6 30 CD A1 AA E1 24 53 E5 81 3B D5 5C 25 23 2C 4A B0 3F 8B 65 1A 5D 07 CB 58 06 ED 50 A8 A3 17 C3 D0 CC DD 7B D7 23 B9 9D A4 83 DA 98 D2 4C FA DE 0E E6 79 26 31 51 1A FF 44 2B 3F C1 D6 BA 0D 16 85 04 9E 27 8E 0A CC 5B 8E 85 CA 49 BD 8B 02 42 34 73 C5 A1 49 FA FA 1F 31 E4 3D C8 F3 F4 A1 D4 89 F1 AC A1 BA 70 16 11 56 EC FC 0F BB 15 19 24 26 B5 19 D9 23 72 3E FC 20 B3 E7 67 DF CE 94 6D 59 82 F5 86 E0 CA 64 2A 4C 78 B2 94 F0 24 CA 45 75 8D 87"
C7_TIMEOUT = 160000   # same as TIMEOUT of the C7-6C / C7-67 TIDs in the .txt


def send_body(name, body, expect, tmo=C7_TIMEOUT):
    # send a computed command with SendIOCommand and check HDR + expect in the reply
    DL.SetWindowText("Black", name + ": " + _lh(body[:16]) + " ... (" + str(len(body)) + " bytes)")
    t0 = time.time()
    DL.SendIOCommand("IDG", _lh(body), tmo, 1)
    data = " ".join(responses())
    # no reply until the timeout: the slots still hold the previous reply
    if (time.time() - t0) * 1000 >= tmo - 50:
        data = ""
    ok = has(HDR + " " + expect, data)
    DL.SetWindowText("Green" if ok else "Red", "[" + name + "] " + ("received" if ok else "not received"))
    time.sleep(0.5)
    return ok


def load_keys_auto():
    # C7-6B gives the next DEK KSN; C7-6C is encrypted for that KSN and C7-67 is RSA-encrypted again
    section("Key calculation")
    try:
        pk = _plain_private_key(REF_C76C)
        rsa_n, rsa_d, rsa_size = _rsa_keys(pk)
        keyset = _plain_key_set(REF_C767, rsa_n, rsa_d, rsa_size)
    except Exception as e:
        DL.SetWindowText("Red", "Key calculation error: " + str(e))
        test_fail("Key calculation", str(e))
        return False
    DL.SetWindowText("Black", "OK!")
    section("(C7-6B) Get the next DEK KSN")
    # SendIOCommand: DL.SendCommand threw a NullReference error for C7-6B on the reader (BTS001_AutoKey)
    t0 = time.time()
    DL.SendIOCommand("IDG", "C7 6B", 5000, 1)
    rsp = [r for r in responses() if has(HDR + " C7 00 00 0A", r)]
    if (time.time() - t0) * 1000 >= 4950:
        rsp = []   # no reply in 5000 ms: the slots still hold an old reply
    if not rsp:
        DL.SetWindowText("Red", "[C7-6B resp] not received")
        test_fail("(C7-6B) Get the next DEK KSN", "C7-6B resp")
        return False
    ksn = _hl(rsp[0])[14:24]
    DL.SetWindowText("Green", "[C7-6B resp] received, KSN = " + _lh(ksn))
    time.sleep(0.5)
    section("(C7-6C) Set KTK Private Key, KSN " + _lh(ksn))
    if not send_body("C7-6C", build_c76c(ksn, pk), "C7 00 00 00"):
        test_fail("(C7-6C) Set KTK Private Key", "C7 00 00 00")
        return False
    section("(C7-67) Set Card Key - Take about 15 seconds")
    if not send_body("C7-67", build_c767(keyset, rsa_n, rsa_size), "C7 00 00 00"):
        test_fail("(C7-67) Set Card Key", "C7 00 00 00")
        return False
    return True


		
# (C7-6D) Del Key Block
RetOfStep = send_tid('(C7-6D) Del Key Block')
time.sleep(0.5)

# Load the transact keys first: C7-6B gives the next DEK KSN, C7-6C / C7-67 are computed for it
# (the C7-6A checks below then confirm both keys are in the reader)
if (Result):
	Result = load_keys_auto()
        
# Get Data Encryption (C7-37)
if (Result):
	RetOfStep = send_tid('Get Data Encryption (C7-37)')
	if (RetOfStep):
		Result = DL.Check_RXResponse("C7 00 00 01 00")
		if Result == 0:
			DL.SetWindowText("red", "Pls disable data enryption first...")
        
# Check data encryption TYPE is AES	
if (Result):
	RetOfStep = send_tid('Get DUKPT DEK Attribution based on KeySlot (C7-A3)')
	if (RetOfStep):
		Result = DL.Check_RXResponse("C7 00 00 06 00 01 00 00 00 00")
		if Result == 0:
			DL.SetWindowText("red", "Pls load TDES DUKPT Management -- AES key first...")
		
# (C7-6A) Get BlackBoard Private Key Hash
if (Result):
	RetOfStep = send_tid('(C7-6A) Get BlackBoard Private Key Hash')
	if (RetOfStep):
		Result = Result and DL.Check_RXResponse("C7 00 00 20")
		if Result == False:
			DL.SetWindowText("red", "Reader should load BlackBoard Private Key first...")

# (C7-6A) Get BlackBoard LTPK Hash
if (Result):
	RetOfStep = send_tid('(C7-6A) Get BlackBoard LTPK Hash')
	if (RetOfStep):
		Result = Result and DL.Check_RXResponse("C7 00 00 20")	
		if Result == False:
			DL.SetWindowText("red", "Reader should load BlackBoard LTPK first...")		
			
# (04-00) DFED3F Enable VAS Encryption
if (Result):
	RetOfStep = send_tid('(04-00) DFED3F Enable VAS Encryption')
	if (RetOfStep):
		Result = Result and DL.Check_RXResponse("04 00 00 00")	
		
# (04-00) DFEF4B Enable Transact Output
if (Result):
	RetOfStep = send_tid('(04-00) DFEF4B Enable Transact Output')
	if (RetOfStep):
		Result = Result and DL.Check_RXResponse("04 00 00 00")	

# Poll on demand
if (Result):
	RetOfStep = send_tid('Poll on demand')
	if (RetOfStep):
		Result = Result and DL.Check_RXResponse("01 00 00 00")	

# Burst mode off	
if (Result):
	RetOfStep = send_tid('Burst mode off')
	if (RetOfStep):
		Result = Result and DL.Check_RXResponse("04 00 00 00")
	
if (Result):
	for j in range (1, 2):
		if j == 1:
			start = time.time()
			RetOfStep = send_tid('(02-40) Apple VAS (NEO2)')
			
		if (RetOfStep):
			frames = card_replies(start, 120000)   # same limit as in TID_CMD
			if len(frames) > 1 and HDR + " 02 63" in frames[0]:   # CT reader: the result came after 02 63
				alldata = frames[-1]
				Result = Result and has(HDR + " 02 57 ?? ?? 23", alldata)
			else:
				Result = Result and DL.Check_RXResponse("02 57 ** 23")
				alldata = DL.Get_RXResponse(0)
			if (Result):
				ksn = DL.GetTLV(alldata,"DFEE12")	
			
				TagDFEF4C = DL.GetTLV(alldata,"DFEF4C")
				encDFEF4D = DL.GetTLV(alldata,"DFEF4D", 0)
				decDFEF4D = DL.DecryptDLL(0,2, strKey, ksn, encDFEF4D)	
				
				TagFFEE06 = DL.GetTLV(alldata,"FFEE06")
				TagFFEE08 = DL.GetTLV(alldata,"FFEE08")
				Tag9F39 = DL.GetTLV(alldata,"9F39")
				TagFFEE01 = DL.GetTLV(alldata,"FFEE01")
				TagDFEE26 = DL.GetTLV(alldata,"DFEE26")
				
				if j == 1:
				# Tag FFEE06
					if TagFFEE06 != '':
						DL.SetWindowText("blue", "Tag FFEE06: PASS")
					else:
						DL.SetWindowText("red", "Tag FFEE06: FAIL")
						DL.fails=DL.fails+1
						
				# Tag DFEF4C-4D	
					Result = DL.Check_StringAB(TagDFEF4C, '00 00 00 00 10 00')
					if Result == True:
						DL.SetWindowText("blue", "Tag DFEF4C: PASS")
					else:
						DL.SetWindowText("red", "Tag DFEF4C: FAIL")
						DL.fails=DL.fails+1
									
					Result = DL.Check_StringAB(decDFEF4D, '39 39 39 38 37 38 30 30 31 30 30 30 32 33 32 38')
					if Result == True:
						DL.SetWindowText("blue", "Tag DFEF4D: PASS")
					else:
						DL.SetWindowText("red", "Tag DFEF4D: FAIL")
						DL.fails=DL.fails+1
			# Tags 9F39/ FFEE01/ DFEE26
				if (DL.Check_StringAB(Tag9F39, '07')): 
					DL.SetWindowText("blue", "Tag 9F39: PASS")
				else:
					DL.SetWindowText("Red", "Tag 9F39: FAIL")
					DL.fails=DL.fails+1
				
				if (DL.Check_StringAB(TagFFEE01, "DFEE300100")): 
					DL.SetWindowText("blue", "Tag FFEE01: PASS")
				else:
					DL.SetWindowText("Red", "Tag FFEE01: FAIL")
					DL.fails=DL.fails+1
				
				if (DL.Check_StringAB(TagDFEE26, '2300')):
					DL.SetWindowText("blue", "Tag DFEE26: PASS")
				else:
					DL.SetWindowText("Red", "Tag DFEE26: FAIL")
					DL.fails=DL.fails+1
				time.sleep(1)
			else:
				DL.fails=DL.fails+1
		else:
			# no reply to 02-40: nothing was checked, so the test must not PASS
			DL.SetWindowText("Red", "(02-40) Apple VAS: no response, FAIL")
			DL.fails=DL.fails+1
else:
	DL.fails=DL.fails+1
                
if(0 < (DL.fails + DL.warnings)):
	DL.setText("RED", "[Test Result] - Fail\r\n Warning:" +str(DL.warnings)+"\r\n Fail:" + str(DL.fails))
else:
	DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0" )