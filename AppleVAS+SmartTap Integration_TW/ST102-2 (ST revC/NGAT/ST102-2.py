#!/usr/bin/env python
# -*- coding: utf-8 -*-
# ST102-2 - SmartTap 2.1 integration test: 02-xx cmd w/ AppleVAS tags & SmartTap tags, VISA qVSDC / MChip cards (converted from ST102-2.pts)
# Commands are the TIDs in ST102-2.txt (NGAT adds the ViVOtech2 header, length and CRC).
import sys
import time
import re
from System.Diagnostics import Stopwatch
RetOfStep = True
Result= True

HDR = "56 69 56 4F 74 65 63 68 32 00"
fail_log = []   # failed items, shown in the final summary
replies = []    # replies of the last command
sent_at = 0     # when the last command was sent, in ms
ct_loaded = False   # contact data is loaded once per run at most
watch = Stopwatch.StartNew()
# Commands and timeouts (same as in the .txt file), used only if SendCommand fails
COMMANDS = {
    "Get FW ver (29-00)": ("29 00", 1100),
    "poll on demand": ("01 01 01", 3000),
    "burst mode off": ("04 00 FF F7 01 00", 3000),
    "burst mode off (NEO2)": ("04 00 DF EE 7E 01 00", 3000),
    "Set Merchant 4 - pass.com.apple.wallet.dev_Panera": ("04 11 04 01 06 41 3B 95 7A 52 59 98 3B 60 8C FC 89 CF B1 DA B9 0C E7 05 AD 8E FF 78 E9 DE 12 2C CF 8D 2C BF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00", 3000),
    "C7-65 set private key": ("C7 65 00 00 00 01 82 6D 17 E5 07 67 B1 65 B0 E4 D9 E3 32 F8 D1 D1 E2 02 24 28 4F B4 DA F1 E5 0A 03 24 6E 70 79 7D", 3000),
    "case 0.1+0.3 -- VAS Only": ("04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 3000),
    "case 0.1+0.3 -- VAS Only (NEO2)": ("04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 3000),
    "02-01 Apple VAS Only + ST Get VAS Only": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00", 15000),
    "02-01 Apple VAS Only + ST Get VAS Only (Liteon)": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00", 15000),
    "02-01 Apple VAS Only + ST Get VAS Only (NEO2)": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00", 15000),
    "02-01 Apple VAS Only + ST Secure Get VAS Only": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00", 15000),
    "02-01 Apple VAS Only + ST Secure Get VAS Only (Liteon)": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00", 15000),
    "02-01 Apple VAS Only + ST Secure Get VAS Only (NEO2)": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00", 15000),
    "02-01 Apple Pay Only + ST Pay Only": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 05 DF EF 1A 01 03", 15000),
    "02-01 Apple Pay Only + ST Pay Only (Liteon)": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 05 DF EF 1A 01 03", 15000),
    "02-01 Apple Pay Only + ST Pay Only (NEO2)": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 05 DF EF 1A 01 03", 15000),
    "02-01 Apple VAS & Pay + ST Get VAS & Pay": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00", 15000),
    "02-01 Apple VAS & Pay + ST Get VAS & Pay (Liteon)": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00", 15000),
    "02-01 Apple VAS & Pay + ST Get VAS & Pay (NEO2)": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00", 15000),
    "02-01 Apple VAS & Pay + ST Secure Get VAS & Pay": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00", 15000),
    "02-01 Apple VAS & Pay + ST Secure Get VAS & Pay (Liteon)": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00", 15000),
    "02-01 Apple VAS & Pay + ST Secure Get VAS & Pay (NEO2)": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00", 15000),
    "02-01 Apple VAS or Pay + ST Get VAS or Pay": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 00 DF ED 28 01 00", 15000),
    "02-01 Apple VAS or Pay + ST Get VAS or Pay (Liteon)": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 00 DF ED 28 01 00", 15000),
    "02-01 Apple VAS or Pay + ST Get VAS or Pay (NEO2)": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 00 DF ED 28 01 00", 15000),
    "02-01 Apple VAS or Pay + ST Secure Get VAS or Pay": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 08 DF ED 28 01 00", 15000),
    "02-01 Apple VAS or Pay + ST Secure Get VAS or Pay (Liteon)": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 08 DF ED 28 01 00", 15000),
    "02-01 Apple VAS or Pay + ST Secure Get VAS or Pay (NEO2)": ("02 01 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 08 DF ED 28 01 00", 15000),
    "02-40 Apple VAS Only + ST Get VAS Only": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00", 15000),
    "02-40 Apple VAS Only + ST Get VAS Only (Liteon)": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00", 15000),
    "02-40 Apple VAS Only + ST Get VAS Only (NEO2)": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00", 15000),
    "02-40 Apple VAS Only + ST Secure Get VAS Only": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00", 15000),
    "02-40 Apple VAS Only + ST Secure Get VAS Only (Liteon)": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00", 15000),
    "02-40 Apple VAS Only + ST Secure Get VAS Only (NEO2)": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 02 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00", 15000),
    "02-40 Apple Pay Only + ST Pay Only": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 05 DF EF 1A 01 03", 15000),
    "02-40 Apple Pay Only + ST Pay Only (Liteon)": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 05 DF EF 1A 01 03", 15000),
    "02-40 Apple Pay Only + ST Pay Only (NEO2)": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 03 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 05 DF EF 1A 01 03", 15000),
    "02-40 Apple VAS & Pay + ST Get VAS & Pay": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00", 15000),
    "02-40 Apple VAS & Pay + ST Get VAS & Pay (Liteon)": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00", 15000),
    "02-40 Apple VAS & Pay + ST Get VAS & Pay (NEO2)": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00", 15000),
    "02-40 Apple VAS & Pay + ST Secure Get VAS & Pay": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00", 15000),
    "02-40 Apple VAS & Pay + ST Secure Get VAS & Pay (Liteon)": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00", 15000),
    "02-40 Apple VAS & Pay + ST Secure Get VAS & Pay (NEO2)": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 09 DF ED 28 01 00", 15000),
    "02-40 Apple VAS or Pay + ST Get VAS or Pay": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 00 DF ED 28 01 00", 15000),
    "02-40 Apple VAS or Pay + ST Get VAS or Pay (Liteon)": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 00 DF ED 28 01 00", 15000),
    "02-40 Apple VAS or Pay + ST Get VAS or Pay (NEO2)": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 00 DF ED 28 01 00", 15000),
    "02-40 Apple VAS or Pay + ST Secure Get VAS or Pay": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 08 DF ED 28 01 00", 15000),
    "02-40 Apple VAS or Pay + ST Secure Get VAS or Pay (Liteon)": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9C 01 00 DF EC 40 01 01 FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 FF EE 08 0A DF EF 1A 01 08 DF ED 28 01 00", 15000),
    "02-40 Apple VAS or Pay + ST Secure Get VAS or Pay (NEO2)": ("02 40 0A 9F 02 06 00 00 00 00 00 01 9A 03 07 11 21 9F 21 03 10 15 20 9C 01 00 FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF EE 01 01 01 FF EE 08 0A DF EF 1A 01 08 DF ED 28 01 00", 15000),
    "60-16 Contact Set ICS Identification (02)": ("60 16 02", 5000),
    "60-16 Contact Set ICS Identification (04)": ("60 16 04", 5000),
    "60-06 Contact Set Terminal Data (4C)": ("60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", 5000),
    "60-06 Contact Set Terminal Data": ("60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 21 9F 33 03 60 28 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 00 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 DC 20 D0 C4 1E 16 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 35 31 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", 5000),
    "60-03 Contact Set Application Data (VISA)": ("60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", 5000),
    "60-0A Contact Set CA Public Key": ("60 0A A0 00 00 99 99 E1 01 01 F8 70 7B 9B ED F0 31 E5 8A 9F 84 36 31 B9 0C 90 D8 0E D6 95 00 00 00 03 70 00 99 C5 B7 0A A6 1B 4F 4C 51 B6 F9 0B 0E 3B FB 7A 3E E0 E7 DB 41 BC 46 68 88 B3 EC 8E 99 77 C7 62 40 7E F1 D7 9E 0A FB 28 23 10 0A 02 0C 3E 80 20 59 3D B5 0E 90 DB EA C1 8B 78 D1 3F 96 BB 2F 57 EE DD C3 0F 25 65 92 41 7C DF 73 9C A6 80 4A 10 A2 9D 28 06 E7 74 BF A7 51 F2 2C F3 B6 5B 38 F3 7F 91 B4 DA F8 AE C9 B8 03 F7 61 0E 06 AC 9E 6B", 5000),
}

# Docklight receive sequences (from ST102-2.ptp): "??" = any byte, "##" = any byte or none
# (the sequence named "02 0A" checks for status 57)
RX = {
    "VP3300_liteon":
        "56 69 56 4F 74 65 63 68 32 00 29 00 00 1A 56 50 33 33 30 30 20 55 53 42 20 4E 45 4F 20 76 31 2E ?? ?? 2E ?? ?? ?? 2E 35 ?? ??",
    "02 23":
        "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02 0A":
        "56 69 56 4F 74 65 63 68 32 00 02 57",
}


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


def has(pattern, data):
    # True if the pattern is in the data ("??" = any byte, "##" = any byte or none)
    rx = ""
    for tk in pattern.split():
        if tk == "??":
            rx += "[0-9A-F]{2} ?"
        elif tk == "##":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += re.escape(tk) + " ?"
    return re.search(rx, data + " ") is not None


def poll(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:                   # Stop button: GetResponse only returns "STOPPED BY USER!"
        return ""
    try:
        reply = str(DL.GetResponse(ms) or "").upper()
    except Exception:
        reply = ""
    if "STOPPED" in reply:
        return ""
    reply = " ".join(re.findall("..", "".join(reply.split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def send(tid):
    # Send a TID and keep its replies for wait()
    global sent_at
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    del replies[:]
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(tid)
    except Exception as e:
        # SendCommand can throw after frames were read with GetResponse: send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + tid + ") failed (" + str(e) + "), sent with SendIOCommand")
        body, timeout = COMMANDS[tid]
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", body, timeout, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - sent_at < timeout
    if ok:
        replies.extend(responses())


def wait(pattern, limit_ms):
    # True if the pattern arrives within limit_ms after the command.
    # A display message (61-01) can arrive before the reply: keep listening until the Docklight limit.
    while not has(pattern, " ".join(replies)):
        left = sent_at + limit_ms - watch.Elapsed.TotalMilliseconds
        if left <= 0 or DL.bIsStopRun:
            return False
        reply = poll(max(1, int(min(100, left))))
        if reply:
            replies.append(reply)
        else:
            time.sleep(0.01)
    return True


def step(tid, expect, label=None):
    # Send a TID and check the response contains HDR + expect
    send(tid)
    ok = wait(HDR + " " + expect, COMMANDS[tid][1])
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


AT_BASE = [
    "Apple VAS Only + ST Get VAS Only",
    "Apple VAS Only + ST Secure Get VAS Only",
    "Apple Pay Only + ST Pay Only",
    "Apple VAS & Pay + ST Get VAS & Pay",
    "Apple VAS & Pay + ST Secure Get VAS & Pay",
    "Apple VAS or Pay + ST Get VAS or Pay",
    "Apple VAS or Pay + ST Secure Get VAS or Pay",
]
CARDS = ["VISA qVSDC card", "MasterCard MChip card"]
# Log labels for the receive sequences
LABEL = {"02 0A": "02 57 resp (Docklight seq '02 0A')", "02 23": "02 23 resp"}


def at_name(b, a):
    if readerType == "NEO2":
        sfx = " (NEO2)"
    elif readerType == "VP3300_liteon":
        sfx = " (Liteon)"
    else:
        sfx = ""
    return "02-" + a + " " + AT_BASE[b - 1] + sfx


def expected(b):
    # Docklight subs: vasonly() waits for "02 0A" (status 57), payonly()/payandst() wait for "02 23"
    if b <= 2:
        if readerType != "NEO2" or isNEO3:
            return "02 0A"
        return "02 23"
    return "02 23"


def load_ct_data():
    # Contact data, LCD: 4C, no LCD: 2C
    if DL.ShowMessageBox("", "Does the reader have an LCD?\r\nOK = Yes (4C), Cancel = No (2C)", 0) == 1:
        tids = ["60-16 Contact Set ICS Identification (04)", "60-06 Contact Set Terminal Data (4C)"]
    else:
        tids = ["60-16 Contact Set ICS Identification (02)", "60-06 Contact Set Terminal Data"]
    for tid in tids + ["60-03 Contact Set Application Data (VISA)", "60-0A Contact Set CA Public Key"]:
        section(tid)
        if not step(tid, "60 00 00 00", "60 00"):
            return False
    return True


def tap(at, title, prompt):
    # Message box, then send the 02-xx command.
    # 02-40 can also use the contact interface: 02 60 = data not exist, the reader has no contact data
    # (for example after a script that sent 04-09). Load it once and send the command again.
    global ct_loaded
    del replies[:]
    DL.ShowMessageBox(title, prompt, 0)
    if DL.bIsStopRun:
        return
    section(at)
    send(at)
    if ct_loaded:
        return
    wait(HDR + " 02", COMMANDS[at][1])      # first 02 xx reply, a display message (61-01) can come before it
    if has(HDR + " 02 60", " ".join(replies)):
        ct_loaded = True
        DL.SetWindowText("Black", "The reader has no contact data, load it")
        if load_ct_data():
            DL.ShowMessageBox(title, prompt, 0)
            section(at + ", again")
            send(at)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST102-2")
isNEO2 = (DL.ShowMessageBox("", "Is this NEO2 platform or later", 0) == 1)
readerType = "NEO2" if isNEO2 else "not NEO2"
DL.SetWindowText("Black", "readerType = " + readerType)
# Docklight: readercheck = msgbox(..., vbYesNo); Yes skips the 02-01 rounds
isSRED = (DL.ShowMessageBox("", "Is this SRED project? (or Enc ON)", 0) == 1)
DL.SetWindowText("Black", "SRED / Enc ON = " + ("Yes" if isSRED else "No"))
# Docklight: platformcheck = msgbox(..., vbYesNo); used for the VAS Only rounds on NEO2
isNEO3 = (DL.ShowMessageBox("", "Is this NEO3 project?", 0) == 1)
DL.SetWindowText("Black", "NEO3 project = " + ("Yes" if isNEO3 else "No"))
result = True

# ---- Get FW version: VP3300 Liteon readers use the (Liteon) commands
section("Get FW ver (29-00)")
send("Get FW ver (29-00)")
wait(HDR + " 29 00", COMMANDS["Get FW ver (29-00)"][1])
if has(RX["VP3300_liteon"], " ".join(replies)):
    readerType = "VP3300_liteon"
    DL.SetWindowText("Black", "Reader for VP3300 Liteon")
time.sleep(0.5)

# ---- Pre-condition
neo2sfx = " (NEO2)" if readerType == "NEO2" else ""
for title, tid, expect, label in [
        ("Poll on demand", "poll on demand", "01 00 00 00", "01-01 resp 00"),
        ("Burst mode off", "burst mode off" + neo2sfx, "04 00 00 00", "04-00 resp 00"),
        ("Set AppleVAS config: Merchant 4", "Set Merchant 4 - pass.com.apple.wallet.dev_Panera", "04 00 00 00", "04-00 resp 00"),
        ("C7-65 set private key", "C7-65 set private key", "C7 00 00 00", "C7 00"),
        ("Set SmartTap config: group 0", "case 0.1+0.3 -- VAS Only" + neo2sfx, "04 00 00 00", "04-00 resp 00")]:
    if not result:
        break
    section(title)
    result = step(tid, expect, label)
    if not result:
        setup_fail(title)

# ---- Start test: 7 commands x 2 cards per AT command (02-01, then 02-40); SRED readers run 02-40 only
if result:
    cmds = ["40"] if isSRED else ["01", "40"]
    total = len(AT_BASE) * len(CARDS) * len(cmds)
    idx = 0
    for a in cmds:
        if DL.bIsStopRun:
            break
        DL.SetWindowText("Black", "")
        DL.SetWindowText("Blue", ">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>> AT cmd 02-" + a + " <<<<<<<<<<<<<<<<<<<<<<<<<<")
        for b in range(1, len(AT_BASE) + 1):
            if DL.bIsStopRun:
                break
            at = at_name(b, a)
            for card in CARDS:
                if DL.bIsStopRun:
                    break
                idx += 1
                name = at + " >>>>> " + card
                DL.SetWindowText("Black", "")
                DL.SetWindowText("Blue", "==================== [%d/%d] %s ====================" % (idx, total, name))
                try:
                    tap(at, "Card", "Click OK --> Tap " + card)
                    seq = expected(b)
                    if wait(RX[seq], COMMANDS[at][1]):
                        DL.SetWindowText("Green", "[" + LABEL[seq] + "] received")
                        DL.SetWindowText("Green", "PASS")
                    else:
                        DL.SetWindowText("Red", "[" + LABEL[seq] + "] not received")
                        DL.SetWindowText("Red", "*** FAIL ***")
                        fail_log.append("[" + name + "] " + LABEL[seq] + " FAIL")
                        DL.fails = DL.fails + 1
                except Exception as e:
                    DL.SetWindowText("Red", "Script error: " + str(e))
                    fail_log.append("[" + name + "] Script error: " + str(e))
                    DL.fails = DL.fails + 1
                time.sleep(1.5)

# ---------------- Result ----------------
DL.SetWindowText("Black", "")
DL.SetWindowText("Black", "---------- END OF TEST ----------")
if DL.bIsStopRun:
    DL.SetWindowText("Black", "Stopped by the user")
    result = False
    if DL.fails == 0:
        DL.fails = 1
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
