#!/usr/bin/env python3
# Multi-bot GC / Slide / Swipe tool (updated TOKENS & OWNER)

import subprocess
import sys


def _ensure_deps():
    required = {"python-telegram-bot": "telegram"}
    for pkg, module in required.items():
        try:
            __import__(module)
        except ImportError:
            print(f"[SETUP] Installing {pkg}...")
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", f"{pkg}==20.0"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            print(f"[SETUP] {pkg} installed successfully.")


_ensure_deps()

import asyncio
import json
import os
import random
import time
import logging
from typing import Dict
from telegram import Update
from telegram.error import RetryAfter, TimedOut, NetworkError
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

# ---------------------------
# CONFIG
# ---------------------------
TOKENS = [
"8503726446:AAGtZt_JYjgESBOggcdpv4BDhk8h1FMaS6M",

"8116524176:AAGBC_G9V_E7vtAAzPP4CoMH5DvJwozCaFo",

 "8789413657:AAGg023BU7Nu-JniVD1oIQO3t-BOsFRCJ70",

"8698271022:AAEbmxND-kK5imDoFgR1bbayrIgFqCH5yAg",

"7755591827:AAGtJhD9p8JVZPBGsfO3oodhelbtpgZlE94",

"8509491054:AAEI1JUTJCpcFWq9m309Fks8U2IO5GfX5co",

"8394462901:AAHFLtNntkKy0AK1ihSu9ugY5YEmjHCgItg",

"8782658673:AAG3Ti3MwBbLu04C5pCCE3aV6OCq3fCsVqU",

"8724997141:AAGA5qCPAQy96FlVglVY2_5OOskJGWV6G8Q",

"8578695328:AAGuMaYYtXfmeEDedNszIXB9XA7SpBQEMJ0",

"8548116176:AAGNQzim953vMMKcEA0VPGN2z2A1FQ_mB18",

"8757289142:AAG4cBc_kiFRUyoVjUZ4MQsTdwpJzplSeBE",

"8638157334:AAHi7z8j3-zVbexRZsnfiVi67fTu8GTauXM",

"8695918040:AAFy1B01uw5l6b19UylJFhQ44-0GF7qkgA8",

]

OWNER_ID = 8209716680
SUDO_FILE = "sudo.json"

# ---------------------------
# NC2 TEXTS & EMOJIS
# ---------------------------
NC2_TEXTS = [
    "Gᴜʟᴀᴍɪ ᴋʀ ——➤(🎀)",
    "Tᴇʀɪ Mᴀᴀ Cʜᴜᴅɪ ——➤(🎀)",
    "Sᴀʟᴀᴍ Tʜᴏᴋ ——➤(🎀)",
    "Cʜɪɴᴀᴀʀ ——➤(🎀)",
    "Mᴀᴢᴅᴏᴏʀ ——➤(🎀)",
    "Hᴀᴡᴀʙᴀᴢᴢ ——➤(🎀)",
    "༄*●⃝𝐋ᴏʀꤪꤨꤪᴅ✭●⃝𝙁𝘼𝙍𝙃𝘼𝙉🇦🇱⃤*࿐ अब्बू  ʙᴏʟ——➤(🎀)",
    "Tᴍᴋʟ ——➤(🎀)",
    "ᴋᴀᴍᴢᴏʀ Kᴜᴛɪʏᴀ ——➤(🎀)",
    "Bʜᴇᴇᴋ Mᴀɴɢ ——➤(🎀)",
    "RɴᴅɪMᴏɴ ——➤(🎀)",
    "Cʜᴜᴅᴀɪ Kɪᴅᴅᴇ ——➤(🎀)",
    "Gʜᴀᴛɪʏᴀ Bᴇᴛᴀ ——➤(🎀)",
    "Tᴇʀᴀ Bᴀᴀᴘ x𝘒𝘦𝘯𝘵𝘰 ——➤(🎀)",
    "GAɴᴅ Mᴀʀᴀ ᴍᴜʟʟᴇ ——➤(🎀)",
    "Cʜᴜᴅᴇɢɪ TᴇʀɪMA ——➤(🎀)",
    "BɪᴛCʜ ——➤(🎀)",
    "HɪᴊᴅᴜSᴏɴ ——➤(🎀)",
    "Nᴀʟɪ Sᴀғ Kᴀʀ ᴊAᴋᴇ ——➤(🎀)",
    "GʜɪNᴏɴɪ Rɴᴅ ——➤(🎀)",
    "Cʜᴏᴛɪ Jᴀᴀᴛ ——➤(🎀)",
    "TᴇRɪ Mᴀ Tᴇʀᴍɪ ——➤(🎀)",
    "Hɪᴊᴀʙ PᴇʜᴇN ——➤(🎀)",
    "Tᴍᴋᴄ Mᴀɪ Kᴏʏʟᴀ ——➤(🎀)",
]

NC1_EMOJIS = [
    "🦋⃟🌑", "🦋⃟🌒", "🦋⃟🌔", "🦋⃟🌕", "🦋⃟🌖",
    "🦋⃟🌗", "🦋⃟🌘", "🦋⃟🪐", "🦋⃟🌍", "🦋⃟🌎",
    "🦋⃟🌙", "🦋⃟☄️", "🦋⃟🌑", "🦋⃟🌒", "🦋⃟🌔",
    "🦋⃟🌕", "🦋⃟🌖", "🦋⃟🌗", "🦋⃟🌘", "🦋⃟🪐",
    "🦋⃟🌍", "🦋⃟🌎", "🦋⃟🌙", "🦋⃟☄️", "🦋⃟🫧",
]

# Each pattern is a 6-line message block
EMOSPAM_PATTERNS = [
    (
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Kᴀʟᴡɪ 「🎀」\n"
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Kᴀʟᴡɪ 「🤍」\n"
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Kᴀʟᴡɪ 「🎀」\n"
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Kᴀʟᴡɪ 「🤍」\n"
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Kᴀʟᴡɪ 「🎀」\n"
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Kᴀʟᴡɪ 「🤍」"
    ),
    (
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Bᴀᴜɴɪ 「✨」\n"
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Bᴀᴜɴɪ 「🩷」\n"
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Bᴀᴜɴɪ 「✨」\n"
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Bᴀᴜɴɪ 「🩷」\n"
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Bᴀᴜɴɪ 「✨」\n"
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Bᴀᴜɴɪ 「🩷」"
    ),
    (
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Hᴀᴋʟɪ 「💫」\n"
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Hᴀᴋʟɪ 「🩵」\n"
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Hᴀᴋʟɪ 「💫」\n"
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Hᴀᴋʟɪ 「🩵」\n"
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Hᴀᴋʟɪ 「💫」\n"
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Hᴀᴋʟɪ 「🩵」"
    ),
    (
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Lᴀɴɢᴅɪ 「🌙」\n"
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Lᴀɴɢᴅɪ 「🖤」\n"
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Lᴀɴɢᴅɪ 「🌙」\n"
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Lᴀɴɢᴅɪ 「🖤」\n"
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Lᴀɴɢᴅɪ 「🌙」\n"
        "✫: ̗̀➛「{target}」────────Tᴇʀɪ Mᴀ Lᴀɴɢᴅɪ 「🖤」"
    ),
]

SPAM_PATTERNS = ["[ text ] 🪐", "[ text ] 🌙", "[ text ] 🤡", "[ text ] 🤍"]

ARCADECHOD_TEXTS = [
    "〘🤍〙{ target } ¡! Tᴍʀ〘🤍〙",
    "〘🖤〙{ target } !¡ Tᴍʀ 〘🖤〙",
    "〘🤎〙{ target } !¡ Tᴍʀ 〘🤎〙",
    "〘💜〙{ target } ¡! Tᴍʀ 〘💜〙",
    "〘💙〙{ target } !¡ Tᴍʀ 〘💙〙",
    "〘🩵〙{ target } !¡ Tᴍʀ 〘🩵〙",
    "〘💚〙{ target } !¡ Tᴍʀ 〘💚〙",
    "〘💛〙{ target } !¡ Tᴍʀ 〘💛〙",
    "〘🧡〙{ target } !¡ Tᴍʀ 〘🧡〙",
    "〘❤️〙{ target } !¡ Tᴍʀ 〘❤️〙",
]

CHUNKI_TEXTS = [
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🤢)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (😀)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (😜)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (😶)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🤔)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (😔)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (😥)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🤬)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🥺)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🙁)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (😖)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (😣)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (😵‍💫)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🌚)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🌝)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🤑)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🤠)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (😎)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (😈)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (👿)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (💥)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🙈)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🤯)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🥸)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (⭐)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🎉)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🎊)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (😻)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (😼)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (👄)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (👅)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🦠)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🦷)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🦶)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🦵)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🤟)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (👉)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (👈)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (☝️)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🖕)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (💅)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🙇)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🏇)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🧟)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (💐)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🌹)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🥀)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🌺)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🌷)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🌸)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (💮)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🏵️)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🌻)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🌼)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🍂)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🍁)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🍄)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🌾)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🌱)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🌿)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🍃)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (☘️)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🍀)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🪴)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🌵)",
    "⋆ {target}  𝐓ᴇʀɪ ᴍᴀ 𝑺ᴀᴛʀᴀɴɢɪ 𝐑ᴀɴᴅ ♪ (🌴)",
]

TAFIAMOON_TEXTS = [
    "🌙__{target} ʙᴇᴛɪᴄʜᴏᴅ__🌙",
    "🌙__{target} ʜᴀᴡᴀʙᴀᴊ__🌙",
    "🌙__{target} ᴋᴀ ᴩᴀᴩᴀ ᴅʀᴀᴋᴇ__🌙",
    "🌙__{target} ʙꜱᴅᴋ__🌙",
    "🌙__{target} ᴍᴀᴅᴀʀᴄʜᴏᴅ__🌙",
    "🌙__{target} ᴩɪʟʟᴀ__🌙",
    "🌙__{target} ᴋɪ ʙᴋᴄ__🌙",
    "🌙__{target} ᴄʜᴜᴅᴀ ᴋᴀɪꜱᴇ__🌙",
    "🌙__{target} ᴛᴍᴋʟ__🌙",
    "🌙__{target} ᴛᴍᴋᴄ__🌙",
    "🌙__{target} ᴄʜᴜᴅ__🌙",
    "🌙__{target} ʟᴏᴅᴇ ᴩᴇ__🌙",
    "🌙__{target} ʀᴀɴᴅɪ__🌙",
    "🌙__{target} ɢᴀʀᴇᴇʙ__🌙",
]

CHUDARA_TEXTS = [
    "亗 {target} 亗 🩷गुलाबी चूत वाला__//🌹",
    "亗 {target} 亗 🩷गुलाबी चूत वाला__//🥀",
    "亗 {target} 亗 🩷गुलाबी चूत वाला__//🌺",
    "亗 {target} 亗 🩷गुलाबी चूत वाला__//🌷",
    "亗 {target} 亗 🩷गुलाबी चूत वाला__//🪷",
    "亗 {target} 亗 🩷गुलाबी चूत वाला__//🌸",
    "亗 {target} 亗 🩷गुलाबी चूत वाला__//💮",
    "亗 {target} 亗 🩷गुलाबी चूत वाला__//🏵️",
    "亗 {target} 亗 🩷गुलाबी चूत वाला__//🪻",
    "亗 {target} 亗 🩷गुलाबी चूत वाला__//🌻",
    "亗 {target} 亗 🩷गुलाबी चूत वाला__//🌼",
    "亗 {target} 亗 🩷गुलाबी चूत वाला__//🍂",
    "亗 {target} 亗 🩷गुलाबी चूत वाला__//🍁",
    "亗 {target} 亗 🩷गुलाबी चूत वाला__//💐",
    "亗 {target} 亗 🩷गुलाबी चूत वाला__//🌹",
    "亗 {target} 亗 🩷गुलाबी चूत वाला__//🪷",
    "亗 {target} 亗 🩷गुलाबी चूत वाला__//💮",
    "亗 {target} 亗 🩷गुलाबी चूत वाला__//🌷",
    "亗 {target} 亗 🩷गुलाबी चूत वाला__//🪻",
    "亗 {target} 亗 🩷गुलाबी चूत वाला__//🌺",
]

emospam_tasks: Dict[int, asyncio.Task] = {}
arcadechod_tasks: Dict[int, Dict[str, asyncio.Task]] = {}
chudara_tasks: Dict[int, Dict[str, asyncio.Task]] = {}
chunki_tasks: Dict[int, Dict[str, asyncio.Task]] = {}
tafiamoon_tasks: Dict[int, Dict[str, asyncio.Task]] = {}

# ---------------------------
# AUTO-SPEED CONFIG
# ---------------------------
NORMAL_DELAY   = 0.08   # fast base speed
BOOST_DELAY    = 0.02   # turbo speed on interference
BOOST_DURATION = 40     # keep turbo for longer
CHECK_INTERVAL = 4      # check title every 4 iters

_boost_state: Dict[int, int] = {}
_last_set_title: Dict[int, str] = {}

# ---------------------------
# GLOBAL STATE
# ---------------------------
if os.path.exists(SUDO_FILE):
    try:
        with open(SUDO_FILE, "r", encoding="utf-8") as f:
            _loaded = json.load(f)
            SUDO_USERS = set(int(x) for x in _loaded)
    except Exception:
        SUDO_USERS = {OWNER_ID}
else:
    SUDO_USERS = {OWNER_ID}

with open(SUDO_FILE, "w", encoding="utf-8") as f:
    json.dump(list(SUDO_USERS), f)


def save_sudo():
    with open(SUDO_FILE, "w", encoding="utf-8") as f:
        json.dump(list(SUDO_USERS), f)


group_tasks: Dict[int, Dict[str, asyncio.Task]] = {}
spam_tasks: Dict[int, asyncio.Task] = {}
slide_targets = set()
slidespam_targets = set()
swipe_mode = {}
apps, bots = [], []
delay = NORMAL_DELAY

logging.basicConfig(level=logging.WARNING)

# ---------------------------
# FONT STYLIZER
# ---------------------------
_SMALL_CAPS = {
    'a': 'ᴀ', 'b': 'ʙ', 'c': 'ᴄ', 'd': 'ᴅ', 'e': 'ᴇ',
    'f': 'ғ', 'g': 'ɢ', 'h': 'ʜ', 'i': 'ɪ', 'j': 'ᴊ',
    'k': 'ᴋ', 'l': 'ʟ', 'm': 'ᴍ', 'n': 'ɴ', 'o': 'ᴏ',
    'p': 'ᴘ', 'q': 'q', 'r': 'ʀ', 's': 'ꜱ', 't': 'ᴛ',
    'u': 'ᴜ', 'v': 'ᴠ', 'w': 'ᴡ', 'x': 'x', 'y': 'ʏ',
    'z': 'ᴢ',
}


def stylize_name(text: str) -> str:
    result = []
    pos = 0
    for char in text:
        if char.isalpha():
            if pos % 3 == 0:
                result.append(char.upper())
            else:
                result.append(_SMALL_CAPS.get(char.lower(), char.lower()))
            pos += 1
        else:
            result.append(char)
    return "".join(result)


# ---------------------------
# DECORATORS
# ---------------------------
def only_sudo(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not update.effective_user:
            return
        uid = update.effective_user.id
        if uid not in SUDO_USERS:
            return await update.message.reply_text(
                "༄*●⃝𝐋ᴏʀꤪꤨꤪᴅ✭●⃝𝙁𝘼𝙍𝙃𝘼𝙉🇦🇱⃤*࿐ ᴋᴏ ᴀʙʙᴜ ʙɴᴀ ғɪʀ ᴋᴀʀɴᴀ ʙᴏᴛ ᴜsᴇ 🐉🌷."
            )
        return await func(update, context)
    return wrapper


def only_owner(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not update.effective_user:
            return
        uid = update.effective_user.id
        if uid != OWNER_ID:
            return await update.message.reply_text(
                "༄*●⃝𝐋ᴏʀꤪꤨꤪᴅ✭●⃝𝙁𝘼𝙍𝙃𝘼𝙉🇦🇱⃤*࿐ ᴋᴏ ᴀʙʙᴜ ʙɴᴀ ғɪʀ ᴋᴀʀɴᴀ ʙᴏᴛ ᴜsᴇ 🐉🌷."
            )
        return await func(update, context)
    return wrapper


# ---------------------------
# SAFE TITLE SETTER
# ---------------------------
async def safe_set_title(bot, chat_id: int, text: str) -> bool:
    try:
        await asyncio.wait_for(bot.set_chat_title(chat_id, text), timeout=6)
        return True
    except RetryAfter as e:
        # Cap at 15s max — don't over-sleep
        wait = min(e.retry_after, 15) + random.uniform(0.1, 0.5)
        await asyncio.sleep(wait)
        return False
    except (TimedOut, NetworkError):
        await asyncio.sleep(0.5)
        return False
    except asyncio.CancelledError:
        raise
    except Exception as e:
        err = str(e).lower()
        if "flood" in err or "too many" in err:
            await asyncio.sleep(2)
        elif "rights" in err or "not enough" in err or "forbidden" in err:
            await asyncio.sleep(3)
        else:
            await asyncio.sleep(0.3)
        return False


# ---------------------------
# AUTO-SPEED
# ---------------------------
def _current_delay(chat_id: int) -> float:
    if _boost_state.get(chat_id, 0) > 0:
        return BOOST_DELAY
    return delay


def _trigger_boost(chat_id: int):
    _boost_state[chat_id] = BOOST_DURATION
    print(f"[BOOST] Interference detected in {chat_id} — switching to turbo speed!")


def _tick_boost(chat_id: int):
    if _boost_state.get(chat_id, 0) > 0:
        _boost_state[chat_id] -= 1
        if _boost_state[chat_id] == 0:
            print(f"[BOOST] chat {chat_id} — returning to normal speed.")


# ---------------------------
# BOT LOOP
# ---------------------------
async def bot_loop(bot, chat_id: int, base: str, mode: str):
    i = 0
    check_counter = 0
    while True:
        try:
            if mode == "NC2":
                text = f"{base} {NC2_TEXTS[i % len(NC2_TEXTS)]}"
            else:
                text = f"{base} {NC1_EMOJIS[i % len(NC1_EMOJIS)]}"

            check_counter += 1
            if check_counter >= CHECK_INTERVAL:
                check_counter = 0
                try:
                    chat_info = await asyncio.wait_for(
                        bot.get_chat(chat_id), timeout=6
                    )
                    actual_title = chat_info.title or ""
                    expected = _last_set_title.get(chat_id, "")
                    if expected and actual_title != expected:
                        _trigger_boost(chat_id)
                except asyncio.CancelledError:
                    raise
                except Exception:
                    pass

            success = await safe_set_title(bot, chat_id, text)
            if success:
                _last_set_title[chat_id] = text
                _tick_boost(chat_id)
                i += 1

            await asyncio.sleep(_current_delay(chat_id))

        except asyncio.CancelledError:
            raise
        except Exception as e:
            print(f"[WARN] Bot loop error in chat {chat_id}: {e}")
            await asyncio.sleep(0.5)


async def spam_loop(bot, chat_id, text):
    while True:
        try:
            spam_pattern = random.choice(SPAM_PATTERNS)
            spam_text = (
                spam_pattern.replace("[ text ]", text)
                .replace("[ Text ]", text)
                .replace("[ any text ]", text)
            )
            await bot.send_message(chat_id=chat_id, text=spam_text)
            await asyncio.sleep(delay)
        except asyncio.CancelledError:
            raise
        except RetryAfter as e:
            await asyncio.sleep(e.retry_after + 1)
        except Exception as e:
            print(f"[WARN] Spam error in chat {chat_id}: {e}")
            await asyncio.sleep(1)


# ---------------------------
# COMMANDS
# ---------------------------
@only_owner
async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Bᴀᴄʜɪʀᴀ sᴘᴇᴄɪᴀʟ sᴄʀɪᴘᴛ ɪs ɴᴏᴛ ᴡᴏʀᴋɪɴɢ ᴜsᴇ /help ᴛᴏ sᴇᴇ ᴇᴠᴇʀʏ ᴄᴏᴍᴍᴀɴᴅ."
    )


@only_owner
async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    menu = (
        "🤍🎀 ༄*●⃝𝐋ᴏʀꤪꤨꤪᴅ✭●⃝𝙁𝘼𝙍𝙃𝘼𝙉🇦🇱⃤ ᴍᴇɴᴜ 🎀🤍\n"
        "\n"
        "🌙 ɴᴀᴍᴇ ᴄʜᴀɴɢᴇʀ\n"
        "🤍 /nc1 ‹ɴᴀᴍᴇ›  ᴇᴍᴏᴊɪ ʟᴏᴏᴘ\n"
        "🤍 /nc2 ‹ɴᴀᴍᴇ›  ʀᴀɪᴅ ʟᴏᴏᴘ\n"
        "🤍 /arcadechod ‹ɴᴀᴍᴇ›  💎 ʟᴏᴏᴘ\n"
        "🤍 /chudara ‹ɴᴀᴍᴇ›  亗 ʟᴏᴏᴘ\n"
        "🤍 /chunki ‹ɴᴀᴍᴇ›  ⋆ 𝑺ᴀᴛʀᴀɴɢɪ ʟᴏᴏᴘ\n"
        "🤍 /tafiamoon ‹ɴᴀᴍᴇ›  🌙 ᴛᴀꜰɪᴀ ʟᴏᴏᴘ\n"
        "\n"
        "🎀 sᴛᴏᴘ ʟᴏᴏᴘs\n"
        "🤍 /stopnc2  /stoparcadechod\n"
        "🤍 /stopchudara  /stopchunki\n"
        "🤍 /stoptafiamoon  /stopall\n"
        "\n"
        "🌙 sᴘᴀᴍ ᴛᴏᴏʟs\n"
        "🤍 /spamloop ‹ᴛᴇxᴛ›  ᴛᴇxᴛ ʟᴏᴏᴘ\n"
        "🤍 /stopspam\n"
        "🤍 /emospam ‹ᴛᴇxᴛ›  ᴇᴍᴏ sᴘᴀᴍ\n"
        "🤍 /stopemospam\n"
        "\n"
        "🎀 sʟɪᴅᴇ ᴍᴏᴅᴇ\n"
        "🤍 /targetslide  /stopslide\n"
        "🤍 /slidespam  /stopslidespam\n"
        "🤍 /swipe ‹ɴᴀᴍᴇ›  /stopswipe\n"
        "\n"
        "🌙 ᴀᴅᴍɪɴ\n"
        "🤍 /addsudo  /delsudo  /listsudo\n"
        "\n"
        "🎀 sᴇᴛᴛɪɴɢs\n"
        "🤍 /status  /delay ‹sᴇᴄ›\n"
        "🤍 /myid  /ping\n"
        "\n"
        "🤍🎀 ༄*●⃝𝐋ᴏʀꤪꤨꤪᴅ✭●⃝𝙁𝘼𝙍𝙃𝘼𝙉🇦🇱⃤ ʙᴏᴛ Aᴄᴛɪᴠᴇd ⚡ 🎀🤍"
    )
    try:
        with open("attached_assets/127974803081e0da9a6cd0ab55795087_1775547819582.jpg", "rb") as photo:
            await update.message.reply_photo(photo=photo, caption=menu)
    except Exception:
        await update.message.reply_text(menu)


@only_owner
async def ping_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    start_time = time.time()
    msg = await update.message.reply_text("🏓 Pinging...")
    end_time = time.time()
    latency = int((end_time - start_time) * 1000)
    await msg.edit_text(f"🏓 Pong! ✅ {latency} ms")


@only_owner
async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"🆔 Your ID: {update.effective_user.id}")


# --- GC Loops ---
@only_owner
async def nc2(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: /nc2 <text>")
    base = stylize_name(" ".join(context.args))
    chat_id = update.message.chat_id
    group_tasks.setdefault(chat_id, {})
    for bot in bots:
        key = getattr(bot, "token", str(id(bot)))
        if key not in group_tasks[chat_id]:
            task = asyncio.create_task(bot_loop(bot, chat_id, base, "NC2"))
            group_tasks[chat_id][key] = task
    await update.message.reply_text("🔄चुदाई suru hua.")


@only_owner
async def NC1(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: /nc1 <text>")
    base = stylize_name(" ".join(context.args))
    chat_id = update.message.chat_id
    group_tasks.setdefault(chat_id, {})
    for bot in bots:
        key = getattr(bot, "token", str(id(bot)))
        if key not in group_tasks[chat_id]:
            task = asyncio.create_task(bot_loop(bot, chat_id, base, "emoji"))
            group_tasks[chat_id][key] = task
    await update.message.reply_text("🔄 Emoji loop started with all bots.")


@only_owner
async def stopgcnc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id in group_tasks:
        for task in group_tasks[chat_id].values():
            task.cancel()
        group_tasks[chat_id] = {}
        _boost_state.pop(chat_id, None)
        _last_set_title.pop(chat_id, None)
        await update.message.reply_text("⏹ Loop stopped in this GC.")
    else:
        await update.message.reply_text("⏹ No active loops in this GC.")


@only_owner
async def stopall(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for chat_id in list(group_tasks.keys()):
        for task in group_tasks[chat_id].values():
            task.cancel()
    group_tasks.clear()

    for chat_id in list(arcadechod_tasks.keys()):
        for task in arcadechod_tasks[chat_id].values():
            task.cancel()
    arcadechod_tasks.clear()

    for chat_id in list(chudara_tasks.keys()):
        for task in chudara_tasks[chat_id].values():
            task.cancel()
    chudara_tasks.clear()

    for chat_id in list(chunki_tasks.keys()):
        for task in chunki_tasks[chat_id].values():
            task.cancel()
    chunki_tasks.clear()

    for chat_id in list(tafiamoon_tasks.keys()):
        for task in tafiamoon_tasks[chat_id].values():
            task.cancel()
    tafiamoon_tasks.clear()

    for task in spam_tasks.values():
        task.cancel()
    spam_tasks.clear()

    for task in emospam_tasks.values():
        task.cancel()
    emospam_tasks.clear()

    _boost_state.clear()
    _last_set_title.clear()

    await update.message.reply_text("⏹ All loops stopped.")


@only_owner
async def delay_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global delay
    if not context.args:
        return await update.message.reply_text(f"⏱ Current delay: {delay}s")
    try:
        delay = float(context.args[0])
        await update.message.reply_text(f"✅ Delay set to {delay}s")
    except Exception:
        await update.message.reply_text("⚠️ Invalid number.")


@only_owner
async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = "📊 Active Loops:\n"
    for chat_id, tasks in group_tasks.items():
        boost = _boost_state.get(chat_id, 0)
        mode = f"⚡TURBO ({boost} left)" if boost > 0 else "🟢 Normal"
        msg += f"Chat {chat_id}: {len(tasks)} bots | Speed: {mode}\n"
    if not group_tasks:
        msg += "No active loops."
    await update.message.reply_text(msg)


# --- SUDO ---
@only_owner
async def addsudo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        uid = update.message.reply_to_message.from_user.id
        SUDO_USERS.add(uid)
        save_sudo()
        await update.message.reply_text(f"✅ {uid} added as sudo.")
    else:
        await update.message.reply_text("⚠️ Reply to a user to add them as sudo.")


@only_owner
async def delsudo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        uid = update.message.reply_to_message.from_user.id
        if uid in SUDO_USERS:
            SUDO_USERS.remove(uid)
            save_sudo()
            await update.message.reply_text(f"🗑 {uid} removed from sudo.")
        else:
            await update.message.reply_text("⚠️ User not in sudo list.")
    else:
        await update.message.reply_text("⚠️ Reply to a user to remove them from sudo.")


@only_owner
async def listsudo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👑 SUDO USERS:\n" + "\n".join(map(str, SUDO_USERS))
    )


# --- Slide / Spam / Swipe ---
@only_owner
async def targetslide(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        slide_targets.add(update.message.reply_to_message.from_user.id)
        await update.message.reply_text("🎯 Target slide added.")
    else:
        await update.message.reply_text("⚠️ Reply to a user to target them.")


@only_owner
async def stopslide(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        uid = update.message.reply_to_message.from_user.id
        slide_targets.discard(uid)
        await update.message.reply_text("🛑 Target slide stopped.")
    else:
        await update.message.reply_text("⚠️ Reply to a user to stop targeting them.")


@only_owner
async def slidespam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        slidespam_targets.add(update.message.reply_to_message.from_user.id)
        await update.message.reply_text("🎯 Slidespam target added.")
    else:
        await update.message.reply_text("⚠️ Reply to a user to target them.")


@only_owner
async def stopslidespam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        uid = update.message.reply_to_message.from_user.id
        slidespam_targets.discard(uid)
        await update.message.reply_text("🛑 Slidespam stopped.")
    else:
        await update.message.reply_text("⚠️ Reply to a user to stop targeting them.")


@only_owner
async def swipe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: /swipe <name>")
    name = " ".join(context.args)
    chat_id = update.message.chat_id
    swipe_mode[chat_id] = name
    await update.message.reply_text(f"✨ Swipe mode enabled for: {name}")


@only_owner
async def stopswipe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id in swipe_mode:
        del swipe_mode[chat_id]
        await update.message.reply_text("🛑 Swipe mode disabled.")
    else:
        await update.message.reply_text("⚠️ Swipe mode not active in this chat.")


@only_owner
async def spamloop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: /spamloop <text>")
    text = " ".join(context.args)
    chat_id = update.message.chat_id
    bot = context.bot
    if chat_id in spam_tasks:
        spam_tasks[chat_id].cancel()
    task = asyncio.create_task(spam_loop(bot, chat_id, text))
    spam_tasks[chat_id] = task
    await update.message.reply_text("🔄 Spam loop started.")


@only_owner
async def stopspam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id in spam_tasks:
        spam_tasks[chat_id].cancel()
        del spam_tasks[chat_id]
        await update.message.reply_text("🛑 Spam loop stopped.")
    else:
        await update.message.reply_text("⚠️ No spam loop active in this chat.")


async def arcadechod_loop(bot, chat_id: int, target: str):
    i = 0
    check_counter = 0
    while True:
        try:
            pattern = ARCADECHOD_TEXTS[i % len(ARCADECHOD_TEXTS)]
            text = pattern.replace("{ target }", target)

            check_counter += 1
            if check_counter >= CHECK_INTERVAL:
                check_counter = 0
                try:
                    chat_info = await asyncio.wait_for(bot.get_chat(chat_id), timeout=6)
                    actual_title = chat_info.title or ""
                    expected = _last_set_title.get(chat_id, "")
                    if expected and actual_title != expected:
                        _trigger_boost(chat_id)
                except asyncio.CancelledError:
                    raise
                except Exception:
                    pass

            success = await safe_set_title(bot, chat_id, text)
            if success:
                _last_set_title[chat_id] = text
                _tick_boost(chat_id)
                i += 1

            await asyncio.sleep(_current_delay(chat_id))
        except asyncio.CancelledError:
            raise
        except Exception as e:
            print(f"[WARN] ArcadeChod loop error in chat {chat_id}: {e}")
            await asyncio.sleep(0.5)


async def emospam_loop(bot, chat_id, text):
    # Small stagger so multiple bots don't all hit at same time
    await asyncio.sleep(random.uniform(0, 0.3))
    while True:
        try:
            pattern = random.choice(EMOSPAM_PATTERNS)
            spam_text = pattern.replace("{target}", text)
            await bot.send_message(chat_id=chat_id, text=spam_text)
            await asyncio.sleep(delay)
        except asyncio.CancelledError:
            raise
        except RetryAfter as e:
            wait = max(e.retry_after, 1) + random.uniform(0.1, 0.5)
            await asyncio.sleep(wait)
        except (TimedOut, NetworkError):
            await asyncio.sleep(0.5)
        except Exception as e:
            print(f"[WARN] Emospam error in chat {chat_id}: {e}")
            await asyncio.sleep(0.8)


@only_owner
async def emospam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: /emospam <text>")
    text = " ".join(context.args)
    chat_id = update.message.chat_id
    bot = context.bot
    if chat_id in emospam_tasks:
        emospam_tasks[chat_id].cancel()
    task = asyncio.create_task(emospam_loop(bot, chat_id, text))
    emospam_tasks[chat_id] = task
    await update.message.reply_text("🔄 Emoji spam started.")


@only_owner
async def stopemospam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id in emospam_tasks:
        emospam_tasks[chat_id].cancel()
        del emospam_tasks[chat_id]
        await update.message.reply_text("🛑 Emoji spam stopped.")
    else:
        await update.message.reply_text("⚠️ No emoji spam active in this chat.")


@only_owner
async def arcadechod_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: /arcadechod <target name>")
    target = stylize_name(" ".join(context.args))
    chat_id = update.message.chat_id
    arcadechod_tasks.setdefault(chat_id, {})
    for bot in bots:
        key = getattr(bot, "token", str(id(bot)))
        if key not in arcadechod_tasks[chat_id]:
            task = asyncio.create_task(arcadechod_loop(bot, chat_id, target))
            arcadechod_tasks[chat_id][key] = task
    await update.message.reply_text(f"🎯 ArcadeChod loop started for: {target}")


@only_owner
async def stoparcadechod_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id in arcadechod_tasks:
        for task in arcadechod_tasks[chat_id].values():
            task.cancel()
        del arcadechod_tasks[chat_id]
        _boost_state.pop(chat_id, None)
        _last_set_title.pop(chat_id, None)
        await update.message.reply_text("⏹ ArcadeChod loop stopped.")
    else:
        await update.message.reply_text("⚠️ No ArcadeChod loop active in this chat.")


async def chudara_loop(bot, chat_id: int, target: str):
    i = 0
    check_counter = 0
    while True:
        try:
            pattern = CHUDARA_TEXTS[i % len(CHUDARA_TEXTS)]
            text = pattern.replace("{target}", target)

            check_counter += 1
            if check_counter >= CHECK_INTERVAL:
                check_counter = 0
                try:
                    chat_info = await asyncio.wait_for(bot.get_chat(chat_id), timeout=6)
                    actual_title = chat_info.title or ""
                    expected = _last_set_title.get(chat_id, "")
                    if expected and actual_title != expected:
                        _trigger_boost(chat_id)
                except asyncio.CancelledError:
                    raise
                except Exception:
                    pass

            success = await safe_set_title(bot, chat_id, text)
            if success:
                _last_set_title[chat_id] = text
                _tick_boost(chat_id)
                i += 1

            await asyncio.sleep(_current_delay(chat_id))
        except asyncio.CancelledError:
            raise
        except Exception as e:
            print(f"[WARN] Chudara loop error in chat {chat_id}: {e}")
            await asyncio.sleep(0.5)


@only_owner
async def chudara_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: /chudara <target name>")
    target = stylize_name(" ".join(context.args))
    chat_id = update.message.chat_id
    chudara_tasks.setdefault(chat_id, {})
    for bot in bots:
        key = getattr(bot, "token", str(id(bot)))
        if key not in chudara_tasks[chat_id]:
            task = asyncio.create_task(chudara_loop(bot, chat_id, target))
            chudara_tasks[chat_id][key] = task
    await update.message.reply_text(f"🎋 Chudara loop started for: {target}")


@only_owner
async def stopchudara_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id in chudara_tasks:
        for task in chudara_tasks[chat_id].values():
            task.cancel()
        del chudara_tasks[chat_id]
        _boost_state.pop(chat_id, None)
        _last_set_title.pop(chat_id, None)
        await update.message.reply_text("⏹ Chudara loop stopped.")
    else:
        await update.message.reply_text("⚠️ No Chudara loop active in this chat.")


# ---------------------------
# CHUNKI LOOP
# ---------------------------
async def chunki_loop(bot, chat_id: int, target: str, bot_index: int):
    await asyncio.sleep(bot_index * 0.1)
    i = bot_index
    check_counter = 0
    while True:
        try:
            pattern = CHUNKI_TEXTS[i % len(CHUNKI_TEXTS)]
            text = pattern.replace("{target}", target)

            check_counter += 1
            if check_counter >= CHECK_INTERVAL:
                check_counter = 0
                try:
                    chat_info = await asyncio.wait_for(bot.get_chat(chat_id), timeout=6)
                    actual_title = chat_info.title or ""
                    expected = _last_set_title.get(chat_id, "")
                    if expected and actual_title != expected:
                        _trigger_boost(chat_id)
                except asyncio.CancelledError:
                    raise
                except Exception:
                    pass

            success = await safe_set_title(bot, chat_id, text)
            if success:
                _last_set_title[chat_id] = text
                _tick_boost(chat_id)
                i += 1

            await asyncio.sleep(_current_delay(chat_id))
        except asyncio.CancelledError:
            raise
        except Exception as e:
            print(f"[WARN] Chunki loop error in chat {chat_id}: {e}")
            await asyncio.sleep(0.5)


@only_owner
async def chunki_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    target = stylize_name(" ".join(context.args)) if context.args else "Target"
    if chat_id in chunki_tasks:
        for task in chunki_tasks[chat_id].values():
            task.cancel()
    loop = asyncio.get_event_loop()
    tasks = {}
    for i, bot in enumerate(bots):
        task = loop.create_task(chunki_loop(bot, chat_id, target, i))
        tasks[f"bot_{i}"] = task
    chunki_tasks[chat_id] = tasks
    await update.message.reply_text(f"▶️ Chunki loop started for: {target}")


@only_owner
async def stopchunki_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id in chunki_tasks:
        for task in chunki_tasks[chat_id].values():
            task.cancel()
        del chunki_tasks[chat_id]
        _boost_state.pop(chat_id, None)
        _last_set_title.pop(chat_id, None)
        await update.message.reply_text("⏹ Chunki loop stopped.")
    else:
        await update.message.reply_text("⚠️ No Chunki loop active in this chat.")


# ---------------------------
# TAFIAMOON LOOP
# ---------------------------
async def tafiamoon_loop(bot, chat_id: int, target: str, bot_index: int):
    await asyncio.sleep(bot_index * 0.1)
    i = bot_index
    check_counter = 0
    while True:
        try:
            pattern = TAFIAMOON_TEXTS[i % len(TAFIAMOON_TEXTS)]
            text = pattern.replace("{target}", target)

            check_counter += 1
            if check_counter >= CHECK_INTERVAL:
                check_counter = 0
                try:
                    chat_info = await asyncio.wait_for(bot.get_chat(chat_id), timeout=6)
                    actual_title = chat_info.title or ""
                    expected = _last_set_title.get(chat_id, "")
                    if expected and actual_title != expected:
                        _trigger_boost(chat_id)
                except asyncio.CancelledError:
                    raise
                except Exception:
                    pass

            success = await safe_set_title(bot, chat_id, text)
            if success:
                _last_set_title[chat_id] = text
                _tick_boost(chat_id)
                i += 1

            await asyncio.sleep(_current_delay(chat_id))
        except asyncio.CancelledError:
            raise
        except Exception as e:
            print(f"[WARN] Tafiamoon loop error in chat {chat_id}: {e}")
            await asyncio.sleep(0.5)


@only_owner
async def tafiamoon_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: /tafiamoon <target name>")
    target = stylize_name(" ".join(context.args))
    if chat_id in tafiamoon_tasks:
        for task in tafiamoon_tasks[chat_id].values():
            task.cancel()
    loop = asyncio.get_event_loop()
    tasks = {}
    for i, bot in enumerate(bots):
        task = loop.create_task(tafiamoon_loop(bot, chat_id, target, i))
        tasks[f"bot_{i}"] = task
    tafiamoon_tasks[chat_id] = tasks
    await update.message.reply_text(f"🌙 Tafiamoon loop started for: {target}")


@only_owner
async def stoptafiamoon_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id in tafiamoon_tasks:
        for task in tafiamoon_tasks[chat_id].values():
            task.cancel()
        del tafiamoon_tasks[chat_id]
        _boost_state.pop(chat_id, None)
        _last_set_title.pop(chat_id, None)
        await update.message.reply_text("⏹ Tafiamoon loop stopped.")
    else:
        await update.message.reply_text("⚠️ No Tafiamoon loop active in this chat.")


# ---------------------------
# MAIN
# ---------------------------
async def main():
    global apps, bots

    seen_tokens = set()
    for token in TOKENS:
        if token in seen_tokens:
            print(f"[SKIP] Duplicate token skipped: {token[:20]}...")
            continue
        seen_tokens.add(token)
        try:
            app = Application.builder().token(token).build()

            app.add_handler(CommandHandler("start", start_cmd))
            app.add_handler(CommandHandler("help", help_cmd))
            app.add_handler(CommandHandler("ping", ping_cmd))
            app.add_handler(CommandHandler("myid", myid))
            app.add_handler(CommandHandler("nc2", nc2))
            app.add_handler(CommandHandler("nc1", NC1))
            app.add_handler(CommandHandler("stopnc2", stopgcnc))
            app.add_handler(CommandHandler("stopall", stopall))
            app.add_handler(CommandHandler("delay", delay_cmd))
            app.add_handler(CommandHandler("status", status_cmd))
            app.add_handler(CommandHandler("addsudo", addsudo))
            app.add_handler(CommandHandler("delsudo", delsudo))
            app.add_handler(CommandHandler("listsudo", listsudo))
            app.add_handler(CommandHandler("targetslide", targetslide))
            app.add_handler(CommandHandler("stopslide", stopslide))
            app.add_handler(CommandHandler("slidespam", slidespam))
            app.add_handler(CommandHandler("stopslidespam", stopslidespam))
            app.add_handler(CommandHandler("swipe", swipe))
            app.add_handler(CommandHandler("stopswipe", stopswipe))
            app.add_handler(CommandHandler("spamloop", spamloop))
            app.add_handler(CommandHandler("stopspam", stopspam))
            app.add_handler(CommandHandler("emospam", emospam))
            app.add_handler(CommandHandler("stopemospam", stopemospam))
            app.add_handler(CommandHandler("arcadechod", arcadechod_cmd))
            app.add_handler(CommandHandler("stoparcadechod", stoparcadechod_cmd))
            app.add_handler(CommandHandler("chudara", chudara_cmd))
            app.add_handler(CommandHandler("stopchudara", stopchudara_cmd))
            app.add_handler(CommandHandler("chunki", chunki_cmd))
            app.add_handler(CommandHandler("stopchunki", stopchunki_cmd))
            app.add_handler(CommandHandler("tafiamoon", tafiamoon_cmd))
            app.add_handler(CommandHandler("stoptafiamoon", stoptafiamoon_cmd))

            apps.append(app)
            bots.append(app.bot)
            print(f"[OK] Bot added: {token[:20]}...")
        except Exception as e:
            print(f"[ERR] Failed to add bot {token[:20]}...: {e}")

    if not apps:
        print("[FATAL] No bots loaded. Exiting.")
        return

    print(f"[INFO] Starting {len(apps)} bot(s)...")

    await asyncio.gather(*[app.initialize() for app in apps])
    await asyncio.gather(*[app.start() for app in apps])
    await asyncio.gather(
        *[app.updater.start_polling(drop_pending_updates=True) for app in apps]
    )

    print("[INFO] All bots are running. Press Ctrl+C to stop.")
    print(f"[INFO] Normal delay: {NORMAL_DELAY}s | Boost delay: {BOOST_DELAY}s | Auto-speed: ENABLED")

    try:
        await asyncio.Event().wait()
    except asyncio.CancelledError:
        pass
    finally:
        print("[INFO] Shutting down...")
        for app in apps:
            try:
                await app.updater.stop()
                await app.stop()
                await app.shutdown()
            except Exception as e:
                print(f"[WARN] Shutdown error: {e}")


if __name__ == "__main__":
    asyncio.run(main())