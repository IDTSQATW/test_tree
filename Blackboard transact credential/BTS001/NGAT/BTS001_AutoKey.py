#!/usr/bin/env python
# -*- coding: utf-8 -*-
# BTS001_AutoKey - same test as BTS001.py, but C7-6C and C7-67 are computed at run time from the KSN that
# C7-6B returns (BTS001.py sends fixed C7-6C / C7-67 that only work for KSN 62 99 49 01 2C 00 04 60 00 01).
# Commands are the TIDs in BTS001_AutoKey.txt (NGAT adds the ViVOtech2 header, length and CRC);
# the computed C7-6C / C7-67 are sent with DL.SendIOCommand.
import sys
import time
import re
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary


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


# TID -> (CMD, TIMEOUT) of BTS001_AutoKey.txt, used when DL.SendCommand throws an error
TID_CMD = {
    "Data Encrypt disable": ("C7 36 00", 2000),
    "Erase All Key": ("83 00", 2000),
    "Set DUKPT Key Encryption Type - TDES": ("C7 32 00", 2000),
    "Get account DUKPT encryption type (C7-33)": ("C7 33", 2000),
    "Load Plan Key 1": ("80 00 30 41 33 46 45 44 41 45 38 31 42 41 39 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 35 30 44 43 38 41 45 35 44 34 31 46 30 31 33 37 31 34 35 39 38 38 46 41 35 42 36 43 36 32 31 45 34 31 37 39 31 37 35 34 38 32 37 35 30 36 31 33 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plan Key 2": ("80 00 31 36 36 31 41 39 39 45 38 31 42 41 39 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 34 37 41 38 42 45 33 41 31 45 30 44 42 35 38 42 42 46 38 30 32 42 35 41 33 43 32 46 41 31 34 34 36 34 32 32 37 37 34 31 37 34 32 34 33 36 36 37 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 36 39 45 38 38 37 32 30 32 35 32 42 39 41 30 37 36 39 39 45 39 42 46 30 45 33 35 30 33 30 46 36 35 43 36 34 41 46 44 36 42 38 44 38 34 39 38 30 36 44 36 45 31 42 34 45 36 44 35 41 32 34 34 39 38 30 36 46 35 44 32 33", 2000),
    "Load Account key": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 30 39 30 38 35 31 38 37 34 39 36 38 34 42 45 38 42 38 36 31 38 38 45 35 33 41 37 44 33 34 44 33 38 34 36 42 31 41 30 39 35 41 45 39 38 43 31 42 39 37 34 35 37 41 44 42 45 38 32 43 36 35 42 37 41 41 42 44 36 36 37 32 46", 2000),
    "(C7-6D) Del Key Block": ("C7 6D FF FF", 2000),
    "(04-00) DFED3F disable VAS Encryption": ("04 00 DF ED 3F 01 00", 2000),
    "(04-00) DFEF4B Enable Transact Output": ("04 00 DF EF 4B 03 12 00 02", 2000),
    "Poll on demand": ("01 01 01", 2000),
    "Burst mode off": ("04 00 FF F7 01 00", 3000),
    "Burst mode off (NEO2)": ("04 00 DF EE 7E 01 00", 3000),
    "(C7-6B) Get the next DEK KSN": ("C7 6B", 5000),
    "(02-40) Apple VAS": ("02 40 30 9F 02 06 00 00 00 00 00 01 FF EE 06 1A 9F 22 02 02 00 9F 26 04 00 00 00 02 DF ED 57 06 C3 02 00 02 00 01 DF 01 01 03", 10000),
    "(02-40) Apple VAS (NEO2)": ("02 40 30 9F 02 06 00 00 00 00 00 01 FF EE 06 1B 9F 22 02 02 00 9F 26 04 00 00 00 02 DF ED 57 06 C3 02 00 02 00 01 DF EE 01 01 03", 10000),
    "(C7-6A) Get BlackBoard Private Key Hash": ("C7 6A 01", 2000),
    "(C7-6A) Get BlackBoard LTPK Hash": ("C7 6A 00", 2000),
}


def send_tid(tid):
    # DL.SendCommand threw a NullReference error on the reader after SendIOCommand (BTS006, BTS001_AutoKey):
    # then send the same CMD with SendIOCommand and the TIMEOUT of the .txt. False = no reply
    try:
        DL.SendCommand(tid)
        return True
    except Exception as e:
        if tid not in TID_CMD:
            raise
        cmd, tmo = TID_CMD[tid]
        DL.SetWindowText("Orange", "SendCommand error (" + str(e) + "), sent with SendIOCommand")
        t0 = time.time()
        DL.SendIOCommand("IDG", cmd, tmo, 1)
        # no reply until the timeout: the slots still hold the previous reply
        return (time.time() - t0) * 1000 < tmo - 50


def step(tid, expect, label=None):
    # Send a TID and check the response contains HDR + expect
    ok = send_tid(tid) and has(HDR + " " + expect, " ".join(responses()))
    name = label if label else expect
    if ok:
        DL.SetWindowText("Green", "[" + name + "] received")
    else:
        DL.SetWindowText("Red", "[" + name + "] not received")
    time.sleep(0.5)
    return ok


def section(title):
    DL.SetWindowText("Black", "")
    DL.SetWindowText("Blue", "--- " + title)


def setup_fail(item):
    DL.fails = DL.fails + 1
    fail_log.append("[Setup] " + item + " FAIL, remaining tests skipped")
    DL.SetWindowText("Red", item + ": FAIL!")


def precondition():
    # Erase all keys, set DUKPT key encryption type = TDES and read it back
    section("Erase All Keys...")
    if not step("Erase All Key", "83 00 00 00"):
        setup_fail("Erase All Keys")
        return False
    section("Set DUKPT Key Encryption Type...")
    if not step("Set DUKPT Key Encryption Type - TDES", "C7 00 00 00"):
        setup_fail("Set DUKPT Key Encryption Type")
        return False
    section("Get DUKPT Key Encryption Type...")
    if not step("Get account DUKPT encryption type (C7-33)", "C7 00 00 01 00"):
        setup_fail("Get DUKPT Key Encryption Type")
        return False
    DL.SetWindowText("Black", "OK!")
    return True


def loadkey_D():
    # Load the DUKPT account key: 2 plaintext KPK components, KPK, then the account key
    section("Loading DUKPT key...")
    for tid, expect, item in [
            ("Load Plan Key 1", "80 00 00 00", "Load Plaintext KPK Component (the 1st)"),
            ("Load Plan Key 2", "80 00 00 00", "Load Plaintext KPK Component (the last)"),
            ("Load KPK", "80 00 00 00", "Load KPK"),
            ("Load Account key", "81 00 00 00", "Load Account key")]:
        if not step(tid, expect):
            setup_fail(item)
            return False
    DL.SetWindowText("Black", "OK!")
    return True


def key_in_reader(tid, body, name):
    # C7-6A (Get the hash of Keys, "Transact Credential over ECP2.0 v1.3" 2.4): status 00 = the key is in
    # the reader (the hash follows), status 4B = no key. Returns True / False, None = no answer
    try:
        DL.SendCommand(tid)
    except Exception as e:
        DL.SetWindowText("Orange", "SendCommand failed (" + str(e) + "), sent with SendIOCommand")
        DL.SendIOCommand("IDG", body, 2000, 1)
    data = " ".join(responses())
    if has(HDR + " C7 00", data):
        DL.SetWindowText("Green", name + ": in the reader (C7-6A status 00)")
        return True
    if has(HDR + " C7 4B", data):
        DL.SetWindowText("Black", name + ": not in the reader (C7-6A status 4B)")
        return False
    DL.SetWindowText("Orange", name + ": unexpected or no C7-6A response [" + data + "]")
    return None


# ---------------- Key commands computed at run time (BTS001_AutoKey) ----------------
# "Transact Credential over ECP2.0 v1.3":
#  C7-6C data = KSN (10, from C7-6B) + AES-CBC(session key, PlainPrivateKey, zero pad) + SHA-256(PlainPrivateKey)
#    session key = TDES DUKPT data key (data variant + one-way function) from the IPEK and the KSN
#  C7-67 data = RSA-2048 public key encrypt(PlainKeySet, PKCS#1 v1.5) + SHA-256(PlainKeySet)
#    public key = modulus of the C7-6C private key, exponent 65537
# PlainPrivateKey / PlainKeySet are taken at run time from the reference commands below (the fixed C7-6C for
# KSN ...01 and the fixed C7-67 of BTS001.txt), so no plain key is written in this script.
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


# BDK of all the DUKPT keys seen in the readers: the IPEK of the document (KSN 62 99 49 01 2C 00 04 60 ...)
# and the keys of KSN FF FF FF 02 00 21 1D A0 ... and 11 11 11 11 11 11 11 ... all come from it
# (BTS001-A passed on the reader with KSN 11 11 11 11 11 11 11 00 00 01, 2026-12-21)
BDK = "01 23 45 67 89 AB CD EF FE DC BA 98 76 54 32 10"


def _tdes_ecb(k16, d8):
    return _des(k16[:8], _des(k16[8:], _des(k16[:8], d8), False))


def ipek_from_bdk(bdk, ksn):
    # ANSI X9.24-1: IPEK from the BDK and the KSN (counter bits cleared)
    reg = ksn[:8]
    reg[7] &= 0xE0
    k2 = _xor(bdk, _hl("C0 C0 C0 C0 00 00 00 00 C0 C0 C0 C0 00 00 00 00"))
    return _tdes_ecb(bdk, reg) + _tdes_ecb(k2, reg)


def build_c76c(ksn, pk):
    # C7-6C body (C7 6C + data) for the KSN given by C7-6B; the IPEK of that KSN is derived from the BDK
    pad = pk + [0] * ((16 - len(pk) % 16) % 16)
    ipek = ipek_from_bdk(_hl(BDK), ksn)
    DL.SetWindowText("Black", "IPEK (from BDK and KSN): " + _lh(ipek))
    return [0xC7, 0x6C] + ksn + _aes_cbc(dukpt_data_key(ipek, ksn), pad, True) + _sha256(pk)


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


# Reference commands (from BTS001.txt): fixed C7-6C for KSN 62 99 49 01 2C 00 04 60 00 01 and fixed C7-67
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


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: BTS001_AutoKey")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
DL.SetWindowText("Black", "readerType = " + ("NEO2" if isNEO2 else "not NEO2"))
result = True

# ---- Pre-condition
# BTS001_AutoKey: no Admin/ Data key question; C7-6C / C7-67 are computed for the KSN that C7-6B returns
readercheck = True
keys_loaded = False   # True: Private Key and Card Key already in the reader (C7-6A)
if isNEO2:
    # Check with C7-6A first; both keys in the reader = the keys are already loaded
    section("(C7-6A) Check the keys in the reader")
    pk = key_in_reader("(C7-6A) Get BlackBoard Private Key Hash", "C7 6A 01", "Private Key (C7-6C)")
    time.sleep(0.3)
    ck = key_in_reader("(C7-6A) Get BlackBoard LTPK Hash", "C7 6A 00", "Card Key (C7-67)")
    time.sleep(0.3)
    keys_loaded = bool(pk and ck)

if readercheck:
    section("Data Encrypt disable")
    result = step("Data Encrypt disable", "C7 00 00 00")
    if not result:
        DL.SetWindowText("Red", "** Please set data encryption off first... (C7-36 = 00)")
        setup_fail("Data Encrypt disable")

    if result and not isNEO2:
        result = precondition()
        if result:
            result = loadkey_D()

    if keys_loaded:
        DL.SetWindowText("Green", "Private Key and Card Key are in the reader: C7-6D / C7-6B / C7-6C / C7-67 are skipped")
    if result and not keys_loaded:
        # Delete the key block; the response is not checked (as in Docklight)
        section("(C7-6D) Del Key Block")
        send_tid("(C7-6D) Del Key Block")
        DL.SetWindowText("Black", "Sent (response not checked)")
        time.sleep(0.5)

    for title, tid, expect in [
            ("(04-00) DFED3F disable VAS Encryption", "(04-00) DFED3F disable VAS Encryption", "04 00 00 00"),
            ("(04-00) DFEF4B Enable Transact Output", "(04-00) DFEF4B Enable Transact Output", "04 00 00 00"),
            ("Poll on demand", "Poll on demand", "01 00 00 00"),
            ("Burst mode off", "Burst mode off (NEO2)" if isNEO2 else "Burst mode off", "04 00 00 00")]:
        if not result:
            break
        section(title)
        result = step(tid, expect)
        if not result:
            setup_fail(title)

    # ---- Start test: load the transact card key (all reader types)
    # C7-6B gives the next DEK KSN; C7-6C is encrypted for that KSN and C7-67 is RSA-encrypted again (computed here)
    if result and not keys_loaded:
        try:
            pk = _plain_private_key(REF_C76C)
            rsa_n, rsa_d, rsa_size = _rsa_keys(pk)
            keyset = _plain_key_set(REF_C767, rsa_n, rsa_d, rsa_size)
        except Exception as e:
            DL.SetWindowText("Red", "Key calculation error: " + str(e))
            setup_fail("Key calculation")
            result = False
    if result and not keys_loaded:
        section("(C7-6B) Get the next DEK KSN")
        # SendIOCommand: DL.SendCommand threw a NullReference error here on the reader
        t0 = time.time()
        DL.SendIOCommand("IDG", "C7 6B", 5000, 1)
        rsp = [r for r in responses() if has(HDR + " C7 00 00 0A", r)]
        if (time.time() - t0) * 1000 >= 4950:
            rsp = []   # no reply in 5000 ms: the slots still hold an old reply
        if rsp:
            ksn = _hl(rsp[0])[14:24]
            DL.SetWindowText("Green", "[C7-6B resp] received, KSN = " + _lh(ksn))
        else:
            DL.SetWindowText("Red", "[C7-6B resp] not received")
            setup_fail("(C7-6B) Get the next DEK KSN")
            result = False
        time.sleep(0.5)
    if result and not keys_loaded:
        section("(C7-6C) Set KTK Private Key, KSN " + _lh(ksn))
        result = send_body("C7-6C", build_c76c(ksn, pk), "C7 00 00 00")
        if not result:
            setup_fail("(C7-6C) Set KTK Private Key")
    if result and not keys_loaded:
        section("(C7-67) Set Card Key - Take about 15 seconds")
        result = send_body("C7-67", build_c767(keyset, rsa_n, rsa_size), "C7 00 00 00")
        if not result:
            setup_fail("(C7-67) Set Card Key")

    # ---- Tap ApplePay w/ Blackboard card
    if result:
        cmd = "(02-40) Apple VAS (NEO2)" if isNEO2 else "(02-40) Apple VAS"
        # Expected data in the 02-40 response (Docklight receive sequences)
        CHECKS = [
            ("02-40 resp", [HDR + " 02 57 ?? ?? " + ("21" if isNEO2 else "01")]),
            ("Tag FFEE06", ["FF EE 06"]),
            # Docklight also accepts the "_Xs" PAN when the first one is not found
            ("Tag DFEF4C/ DFEF4D", ["DF EF 4C 06 00 00 00 00 10 00 DF EF 4D 10 39 39 39 38 37 38 30 30 31 30 30 30 32 33 32 38",
                                    "DF EF 4D 10 39 39 39 38 37 38 30 30 31 30 30 33 30 31 36 39"]),
            ("Tag 9F39", ["9F 39 01 07"]),
            ("Tag DFEE26", ["DF EE 26 02 21 00" if isNEO2 else "DF EE 26 01 01"]),
            ("Tag DF30", ["DF EE 30 01 00" if isNEO2 else "DF 30 01 00"]),
        ]
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", "==================== [1/1] %s ====================" % cmd)
        try:
            DL.ShowMessageBox("Card", "Click OK --> Tap ApplePay w/ Blackboard card (iPhone_AOU1264501 w/ Camden University card)", 0)
            start = time.time()
            data = " ".join(card_replies(start, 10000)) if send_tid(cmd) else ""   # same as TIMEOUT: in the .txt
            missing = [name for name, pats in CHECKS if not [p for p in pats if has(p, data)]]
            for name in missing:
                DL.SetWindowText("Red", name + ": FAIL")
            if missing:
                DL.SetWindowText("Red", "** FAIL **")
                fail_log.append("[" + cmd + "] " + ", ".join(missing) + " FAIL")
                DL.fails = DL.fails + 1
                result = False
            else:
                DL.SetWindowText("Green", "02-40 resp / FFEE06 / DFEF4C / DFEF4D / 9F39 / DFEE26 / DF30: PASS")
        except Exception as e:
            DL.SetWindowText("Red", "Script error: " + str(e))
            fail_log.append("[" + cmd + "] Script error: " + str(e))
            DL.fails = DL.fails + 1
            result = False
        time.sleep(0.5)

# ---------------- Result ----------------
DL.SetWindowText("Black", "")
DL.SetWindowText("Black", "---------- END OF TEST ----------")
if DL.fails == 0 and result:
    DL.SetWindowText("Green", "Result = PASSED")
else:
    DL.SetWindowText("Red", "Result = FAILED")

if (0 < (DL.fails + DL.warnings)):
    msg = "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
    if fail_log:
        msg += "\r\n Failed items:\r\n  " + "\r\n  ".join(fail_log)
    DL.setText("RED", msg)
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
