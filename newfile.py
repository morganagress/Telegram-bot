import asyncio
import json
import os
import random
import time
from datetime import datetime
from telethon import Update, InputSticker, Sticker
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
import logging
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
import itertools

# ---------------------------
# CONFIG
# ---------------------------
TOKENS = [

"8797344653:AAEG0TJ9Cx25P_Sw4ZmuozIpTqSKTKpaC0Y",

"8738783230:AAFbDtJkMs2HzUW5XJLV3Xk2yiPFtbxHrvo",

"8446947601:AAGnkIbp6MaRhhfo6wdZUDwSFnWHYXGVAhg",

"8768898747:AAG7lVaUAXnnhWNU6fVuGFMv8MKEb0Z2x5g",

"8550009457:AAGPh7zrp29SZHmoF1V0K2EQpjWtQv9yLhg",

"8678596463:AAHnRqXbPy_LCr5OoV1V7081HKsWLPL1EpM",

"8782517575:AAEXjMOYE6w7yvn8XWgNxXgrWDxp6GKQitM",

"8782517575:AAEXjMOYE6w7yvn8XWgNxXgrWDxp6GKQitM",

"8548380261:AAES1S9coaNGsRqGdJtBkZ44TDg4M-lqbKM",

"8327141256:AAHJvS9NXPIgELaDAmUXo185vvUduh8A3JY",
]

OWNER_ID = 8327611691
SUDO_FILE = "sudo.json"

# ---------------------------
# TEXTS (UNCHANGED)
# ---------------------------
RAID_TEXTS = [
  "चुद के मर गया╰ʕ❤️‍🩹ʔ╯",
"की ममी रंडी╰ʕ💜ʔ╯",
"की बहन रंडी╰ʕ❤️ʔ╯",
"की चाची रंडी╰ʕ💛ʔ╯",
"की माँ रंडी ╰ʕ🤍ʔ╯",
"की दादी रंडी ╰ʕ🧡ʔ╯",
" की दीदी रंडी╰ʕ💙ʔ╯",
"चुद के मर गया╰ʕ❤️‍🩹ʔ╯",
"की ममी रंडी╰ʕ💜ʔ╯",
"की बहन रंडी╰ʕ❤️ʔ╯",
"की चाची रंडी╰ʕ💛ʔ╯",
"की माँ रंडी ╰ʕ🤍ʔ╯",
"की दादी रंडी ╰ʕ🧡ʔ╯",
" की दीदी रंडी╰ʕ💙ʔ╯",
"𝐓ᴇʀʏ 𝐁ʜᴇ𝐍 𝐊ᴇ ( ͜. ㅅ ͜. )🥛 ʏᴜᴍᴍʏ ",
"𓂃☁︎ 𓂃𝐒ɪᴅᴇ 𝐇ᴀᴛ 𝐆ᴜʟᴀᴍ 𝐓ᴇʀʏ 𝐌ᴀᴀ 𝐊ᴏ 𝐂ʜᴏᴅɴᴇ  मेरी रेलगाड़ी आ रही .-‘🚂-‘.ᯓᡣ𐭩______ 𓂃☁︎ 𓂃",
"˙✧˖°📷༘ ⋆｡° 𝐓ᴇʀʏ 𝐌ᴀ  𝐊ᴀ 𝐂ʜɪʟᴅ 𝐏ᴏʀɴ 𝐑ᴇᴄᴏʀᴅ 𝐇ᴏɢʏᴀ 𝐀ʙ 𝐓ᴏ 𝐒ɪᴅʜᴀ 𝐕ɪʀᴀʟ 𝐇ᴏɢᴀ 𝐘ᴇ ˙✧˖°📷༘ ⋆｡°",
"𓂃✍︎ 𝑵ʏ 𝑵ʏ 𝑨ʙ 𝑲ᴜᴄʜ 𝑵ʏ 𝑯ᴏ 𝑺ᴋᴛᴀ 𝑻ᴇʀɪ  𝑪ᴜᴅᴀɪ 𝑲ɪ 𝑺ᴄʀɪᴘᴛ 𝑨ʙ 𝑳ᴇᴀᴋ 𝑯ᴏᴋᴇ 𝑯ʏ 𝑴ᴀɴᴇɢɪ 𓂃✍︎",
"⋆⭒˚.⋆🔭 𝐒ʜᴜᴛ 𝐔ᴘ 𝐑ᴀɴᴅɪᴋᴇ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ɪ 𝐂ʜᴜᴅᴀɪ 𝐄ɴᴊᴏʏ 𝐊ʀ 𝐑ᴀʜᴀ 𝐓ᴇʟᴇ𝐒ᴄᴏᴘᴇ 𝐒ᴇ⋆⭒˚.⋆🔭","तेरे मां के दूदू के बीच मेरा lund fas gaya oops 🤪（ ͜.🍆 ͜.）",
"𝐓ᴇʀʏ 𝐁ʜᴇ𝐍 𝐊ᴇ ( ͜. ㅅ ͜. )🥛 ʏᴜᴍᴍʏ ",
"𓂃☁︎ 𓂃𝐒ɪᴅᴇ 𝐇ᴀᴛ 𝐆ᴜʟᴀᴍ 𝐓ᴇʀʏ 𝐌ᴀᴀ 𝐊ᴏ 𝐂ʜᴏᴅɴᴇ  मेरी रेलगाड़ी आ रही .-‘🚂-‘.ᯓᡣ𐭩______ 𓂃☁︎ 𓂃",
"˙✧˖°📷༘ ⋆｡° 𝐓ᴇʀʏ 𝐌ᴀ  𝐊ᴀ 𝐂ʜɪʟᴅ 𝐏ᴏʀɴ 𝐑ᴇᴄᴏʀᴅ 𝐇ᴏɢʏᴀ 𝐀ʙ 𝐓ᴏ 𝐒ɪᴅʜᴀ 𝐕ɪʀᴀʟ 𝐇ᴏɢᴀ 𝐘ᴇ ˙✧˖°📷༘ ⋆｡°",
"𓂃✍︎ 𝑵ʏ 𝑵ʏ 𝑨ʙ 𝑲ᴜᴄʜ 𝑵ʏ 𝑯ᴏ 𝑺ᴋᴛᴀ 𝑻ᴇʀɪ  𝑪ᴜᴅᴀɪ 𝑲ɪ 𝑺ᴄʀɪᴘᴛ 𝑨ʙ 𝑳ᴇᴀᴋ 𝑯ᴏᴋᴇ 𝑯ʏ 𝑴ᴀɴᴇɢɪ 𓂃✍︎",
"⋆⭒˚.⋆🔭 𝐒ʜᴜᴛ 𝐔ᴘ 𝐑ᴀɴᴅɪᴋᴇ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ɪ 𝐂ʜᴜᴅᴀɪ 𝐄ɴᴊᴏʏ 𝐊ʀ 𝐑ᴀʜᴀ 𝐓ᴇʟᴇ𝐒ᴄᴏᴘᴇ 𝐒ᴇ⋆⭒˚.⋆🔭","तेरे मां के दूदू के बीच मेरा lund fas gaya oops 🤪（ ͜.🍆 ͜.）",
"𝐓ᴇʀʏ 𝐁ʜᴇ𝐍 𝐊ᴇ ( ͜. ㅅ ͜. )🥛 ʏᴜᴍᴍʏ ",
"𓂃☁︎ 𓂃𝐒ɪᴅᴇ 𝐇ᴀᴛ 𝐆ᴜʟᴀᴍ 𝐓ᴇʀʏ 𝐌ᴀᴀ 𝐊ᴏ 𝐂ʜᴏᴅɴᴇ  मेरी रेलगाड़ी आ रही .-‘🚂-‘.ᯓᡣ𐭩______ 𓂃☁︎ 𓂃",
"˙✧˖°📷༘ ⋆｡° 𝐓ᴇʀʏ 𝐌ᴀ  𝐊ᴀ 𝐂ʜɪʟᴅ 𝐏ᴏʀɴ 𝐑ᴇᴄᴏʀᴅ 𝐇ᴏɢʏᴀ 𝐀ʙ 𝐓ᴏ 𝐒ɪᴅʜᴀ 𝐕ɪʀᴀʟ 𝐇ᴏɢᴀ 𝐘ᴇ ˙✧˖°📷༘ ⋆｡°",
"𓂃✍︎ 𝑵ʏ 𝑵ʏ 𝑨ʙ 𝑲ᴜᴄʜ 𝑵ʏ 𝑯ᴏ 𝑺ᴋᴛᴀ 𝑻ᴇʀɪ  𝑪ᴜᴅᴀɪ 𝑲ɪ 𝑺ᴄʀɪᴘᴛ 𝑨ʙ 𝑳ᴇᴀᴋ 𝑯ᴏᴋᴇ 𝑯ʏ 𝑴ᴀɴᴇɢɪ 𓂃✍︎",
"⋆⭒˚.⋆🔭 𝐒ʜᴜᴛ 𝐔ᴘ 𝐑ᴀɴᴅɪᴋᴇ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ɪ 𝐂ʜᴜᴅᴀɪ 𝐄ɴᴊᴏʏ 𝐊ʀ 𝐑ᴀʜᴀ 𝐓ᴇʟᴇ𝐒ᴄᴏᴘᴇ 𝐒ᴇ⋆⭒˚.⋆🔭","तेरे मां के दूदू के बीच मेरा lund fas gaya oops 🤪（ ͜.🍆 ͜.）",
"𝐓ᴇʀʏ 𝐁ʜᴇ𝐍 𝐊ᴇ ( ͜. ㅅ ͜. )🥛 ʏᴜᴍᴍʏ ",
"𓂃☁︎ 𓂃𝐒ɪᴅᴇ 𝐇ᴀᴛ 𝐆ᴜʟᴀᴍ 𝐓ᴇʀʏ 𝐌ᴀᴀ 𝐊ᴏ 𝐂ʜᴏᴅɴᴇ  मेरी रेलगाड़ी आ रही .-‘🚂-‘.ᯓᡣ𐭩______ 𓂃☁︎ 𓂃",
"˙✧˖°📷༘ ⋆｡° 𝐓ᴇʀʏ 𝐌ᴀ  𝐊ᴀ 𝐂ʜɪʟᴅ 𝐏ᴏʀɴ 𝐑ᴇᴄᴏʀᴅ 𝐇ᴏɢʏᴀ 𝐀ʙ 𝐓ᴏ 𝐒ɪᴅʜᴀ 𝐕ɪʀᴀʟ 𝐇ᴏɢᴀ 𝐘ᴇ ˙✧˖°📷༘ ⋆｡°",
"𓂃✍︎ 𝑵ʏ 𝑵ʏ 𝑨ʙ 𝑲ᴜᴄʜ 𝑵ʏ 𝑯ᴏ 𝑺ᴋᴛᴀ 𝑻ᴇʀɪ  𝑪ᴜᴅᴀɪ 𝑲ɪ 𝑺ᴄʀɪᴘᴛ 𝑨ʙ 𝑳ᴇᴀᴋ 𝑯ᴏᴋᴇ 𝑯ʏ 𝑴ᴀɴᴇɢɪ 𓂃✍︎",
"⋆⭒˚.⋆🔭 𝐒ʜᴜᴛ 𝐔ᴘ 𝐑ᴀɴᴅɪᴋᴇ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ɪ 𝐂ʜᴜᴅᴀɪ 𝐄ɴᴊᴏʏ 𝐊ʀ 𝐑ᴀʜᴀ 𝐓ᴇʟᴇ𝐒ᴄᴏᴘᴇ 𝐒ᴇ⋆⭒˚.⋆🔭" ]

flag_texts = [" ོ༘₊⁺🇮🇳 ₊⁺⋆.˚ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ TERA 𝐁ᴀᴀᴘ 𝐀ᴜʀ  𝐈ɴᴅɪᴀ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇮🇳 ₊⁺⋆.˚",
" ོ༘₊⁺🇯🇵 ₊⁺⋆.˚ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ  - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐉ᴀᴘᴀɴ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇯🇵 ₊⁺⋆. " ,
" ₊⁺🇺🇸 ₊⁺⋆.˚ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ  - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐔𝐒𝐀 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇺🇸 ₊⁺⋆.˚",
" ོ༘₊⁺🇬🇧 ₊⁺⋆.˚ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ  - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐔𝐊 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇬🇧 ₊⁺⋆.˚", 
" ོ༘₊⁺🇰🇷 ₊⁺⋆.˚𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ   - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐊ᴏʀᴇᴀ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇰🇷 ₊⁺⋆.˚",
" ོ༘₊⁺🇩🇪 ₊⁺⋆.˚ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ  - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐆ᴇʀᴍᴀɴʏ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇩🇪 ₊⁺⋆.˚",
" ོ༘₊⁺🇫🇷 ₊⁺⋆.˚𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ   - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐅ʀᴀɴᴄᴇ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇫🇷 ₊⁺⋆.˚",
" ོ༘₊⁺🇮🇹 ₊⁺⋆.˚ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ  - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐈ᴛᴀʟʏ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇮🇹 ₊⁺⋆.˚",
" ོ༘₊⁺🇧🇷 ₊⁺⋆.˚𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ   - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐁ʀᴀᴢɪʟ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇧🇷 ₊⁺⋆.˚",
" ོ༘₊⁺🇨🇦 ₊⁺⋆.˚𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ  - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐂ᴀɴᴀᴅᴀ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇨🇦 ₊⁺⋆.˚"," ོ༘₊⁺🇮🇳 ₊⁺⋆.˚ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐁ᴀᴀᴘ 𝐀ᴜʀ  𝐈ɴᴅɪᴀ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇮🇳 ₊⁺⋆.˚",
" ོ༘₊⁺🇯🇵 ₊⁺⋆.˚ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ  - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐉ᴀᴘᴀɴ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇯🇵 ₊⁺⋆. " ,
" ₊⁺🇺🇸 ₊⁺⋆.˚ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ  - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐔𝐒𝐀 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇺🇸 ₊⁺⋆.˚",
" ོ༘₊⁺🇬🇧 ₊⁺⋆.˚ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ  - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐔𝐊 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇬🇧 ₊⁺⋆.˚", 
" ོ༘₊⁺🇰🇷 ₊⁺⋆.˚𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ   - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐊ᴏʀᴇᴀ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇰🇷 ₊⁺⋆.˚",
" ོ༘₊⁺🇩🇪 ₊⁺⋆.˚ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ  - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐆ᴇʀᴍᴀɴʏ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇩🇪 ₊⁺⋆.˚",
" ོ༘₊⁺🇫🇷 ₊⁺⋆.˚𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ  - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐅ʀᴀɴᴄᴇ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇫🇷 ₊⁺⋆.˚",
" ོ༘₊⁺🇮🇹 ₊⁺⋆.˚ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ  - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐈ᴛᴀʟʏ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇮🇹 ₊⁺⋆.˚",
" ོ༘₊⁺🇧🇷 ₊⁺⋆.˚𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐁ʀᴀᴢɪʟ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇧🇷 ₊⁺⋆.˚",
" ོ༘₊⁺🇨🇦 ₊⁺⋆.˚𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ  - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐂ᴀɴᴀᴅᴀ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇨🇦 ₊⁺⋆.˚"]

SLIDE_TEXTS = [
  " 🥴ɴʜɪ sᴜɴᴜɢᴀ ᴛᴇʀɪ ᴍᴀʏᴀᴠɪ ᴠᴀɪʏsʜʏᴀ ᴋᴇ ᴸᴬᴰᴷᴱ😖",
    " 🤮ᴛᴜ ʟᴀᴅᴇɢᴀ ɢᴏʟ ɢᴀᴘᴘᴇʀ ᴡᴀʟᴇ ᴋᴇ ʟᴀᴅᴋᴇ😂",
    " 😂👏🏻ᴛᴇʀɪ ᴍᴀᴀ ᴋɪ ᴄʜᴀᴅᴅɪ ᴄʜᴜʀᴀ ʟɪ😹",
    " 🪱ᴛᴜ ʟᴀssɪ ᴮᴷᴸ🪱",
    " 🌚 ᴛᴇʀɪ ʙʜᴇɴ ᴋᴀ ʙʀᴀ sɪᴢᴇᴮᴬᵀᴬ ᴶᴸᴰᴵ🌚",
    " ♾️ᴛᴇʀᴇ ᵀᴼᵀᴬᴸ ᴮᴬᴬᴾ ᴳᴵᴺ ᴷᴱ ᴮᴬᵀᴬ♾️",
    " 🤣🫵🏻ᴛᴜ ʟᴜɴ ᴋɪ ᴛᴏᴘɪ ɴᴏᴡ sᴀʏ 𓆩𝐃𝐄𝐀𝐓𝐇𓆪 | اکیلے🌙🤍 ᴼᴾ❤️‍🔥",
    " 🧑🏿‍🦽‍➡️ʟᴀɴɢᴅᴇ ʙʜᴀᴀɢᴷᴱ ᴰᴵᴷᴴᴬ🏃🏿",
    " 💦ᴛᴇʀɪ ʙʜᴇɴ sᴘᴇʀᴍ ᶜᴼᴸᴸᴱᶜᵀᴼᴿ💦",
    " 🃏ᴄʜᴀᴘᴘᴀʟᶜᴴᴼᴿ🤡",
    " 🤭ᴛᴇʀɪ ʙᴜᴀ sᴇxᵂᴼᴿᴷᴱᴿ🤭",
    " 😖ᴛᴇʀᴀ ᴅᴀᴅᴀ ᴬᴺᴳᴿᴱᶻᴼ ᴋᴀ ɴᴏᴋᴀʀ👞"
    "𝐊ʏᴀ 𝐑ᴇ 𝐑ᴀɴᴅɪᴋᴇ 𝐂ᴏᴏʟ 𝐁ᴀɴᴇɢᴀ 𝐓ᴜ 𝐂ʜᴀʟ 𝐀ʙ 𝐂ʜᴜᴅ 𝐀ᴘɴᴇ 𝐁ᴀᴀᴘ - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐒ᴇ - 🦢💘",
    "𝐊ɪ 𝐌ᴀᴀ 𝐌ᴀʀʀ 𝐆ᴀʏɪ 𝐘ᴀᴀʀ - 𝐉ᴀɪ - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ ! 🌙",
    "acha beta 😂🔥👊🏻 ? coi na me toh HATER codunga 😹💔🔥😆👊🏻💥",
    "chudke bhaga kaise 😂💥🤣🤘🏻",
    "ne toh - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ ka lun muh me lelia 😂🙏🏻😂🙏🏻",
    "try maa सूर्य☀ nikalte hi pel du 😹🔥💔",
    "mkl lun te vaj 😂✊🏻💦",
    "𝗧ᴍᴋ𝗕 pe - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ ka hamla 😂⚔🔥💥",
    "𝐂ʜʟ 𝐇ᴀʀᴍᴢᴀᴅ𝐈 𝐊ᴇ लड़के 💛🤍🩵",
    "oi 𝐓ᴇʀɪ 𝐌‌ᴀᴀ गुलाम ₰🖤",
    "chl rndyce chud ke dikha 😂💥🤣🔥",
    "𝐊ɪ 𝐌ᴀᴀ 𝐌ᴀʀʀ 𝐆ᴀʏɪ naacho 💃🏻💃🏻🕺🏻🎶😂😆💞🔥 !",
    "tera baap bass - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ hai 😂🎀",
    " try maa hagte hue paad mari -#😹🔥🥀",
    "  𝐓ᴇʀɪ 𝐌ᴜᴍᴍʏ 𝐂ʜᴏᴅ 𝐃ɪ - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐍ᴇ 𝐁ᴡᴀʜᴀʜᴀʜᴀ ⚜","𝐊ʏᴀ 𝐑ᴇ 𝐑ᴀɴᴅɪᴋᴇ 𝐂ᴏᴏʟ 𝐁ᴀɴᴇɢᴀ 𝐓ᴜ 𝐂ʜᴀʟ 𝐀ʙ 𝐂ʜᴜᴅ 𝐀ᴘɴᴇ 𝐁ᴀᴀᴘ - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐒ᴇ - 🦢💘",
    "𝐊ɪ 𝐌ᴀᴀ 𝐌ᴀʀʀ 𝐆ᴀʏɪ 𝐘ᴀᴀʀ - 𝐉ᴀɪ - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ ! 🌙",
    "acha beta 😂🔥👊🏻 ? coi na me toh HATER codunga 😹💔🔥😆👊🏻💥",
    "chudke bhaga kaise 😂💥🤣🤘🏻",
    "ne toh - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ ka lun muh me lelia 😂🙏🏻😂🙏🏻",
    "try maa सूर्य☀ nikalte hi pel du 😹🔥💔",
    "mkl lun te vaj 😂✊🏻💦",
    "𝗧ᴍᴋ𝗕 pe - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ ka hamla 😂⚔🔥💥",
    "𝐂ʜʟ 𝐇ᴀʀᴍᴢᴀᴅ𝐈 𝐊ᴇ लड़के 💛🤍🩵",
    "oi 𝐓ᴇʀɪ 𝐌‌ᴀᴀ गुलाम ₰🖤",
    "chl rndyce chud ke dikha 😂💥🤣🔥",
    "𝐊ɪ 𝐌ᴀᴀ 𝐌ᴀʀʀ 𝐆ᴀʏɪ naacho 💃🏻💃🏻🕺🏻🎶😂😆💞🔥 !",
    "tera baap bass - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ hai 😂🎀",
    " try maa hagte hue paad mari -#😹🔥🥀",
    "  𝐓ᴇʀɪ 𝐌ᴜᴍᴍʏ 𝐂ʜᴏᴅ 𝐃ɪ  - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ 𝐍ᴇ 𝐁ᴡᴀʜᴀʜᴀʜᴀ ⚜"]

reply_texts = ["⋆｡ﾟ☁︎｡𝐂ʏᴜ 𝐑ᴇ मदरचोद - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ बाप के सामने 𝐅ʏᴛᴇʀ 𝐁ᴀɴᴇɢᴀ ⋆𓂃 ོ☼𓂃 😂🔥",
"नहीं नहीं तेरी मां को 𝐒ɪʀғ - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ बाप चोद सकता है ִֶָ𓂃 ࣪ ִֶָ👑་༘࿐ sᴀᴍᴊʜᴀ ʀᴀɴᴅɪᴋᴇ ???",
"तेरी मां का 𝐒ᴛʏʟɪsʜ भोसड़ा 😱",
"𝑻𝒆𝒓𝒚 𝒎𝒂𝒂 𝒓𝒂𝒏𝒅𝒂𝒍 𝒉 𝒃𝒂𝒔 𝒃𝒂𝒂𝒕 𝒌𝒉𝒂𝒕𝒂𝒎 😡🔥",
"सोच तेरी बहन को - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ बाप का गुलाम चोद रहा 😎🔥",
"Hello hello?? Oxygen aarahi है? रण्डी पुत्र 🧘🏻",
"Shut up रंडीके वरना दुनिया यही बोलेगी तेरी बहन - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ /\~ 👑 बाप से सही chudi 🥵🔥",
"ᴛᴜ ᴏʀ ᴛᴇʀɪ ᴍᴀᴀ ᴅᴏɴᴏ - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ बाप के ʟɴᴅ sᴇ ᴋᴀʙʜɪ ᴜᴛʜ ɴʜɪ ᴘᴀʏᴇ 😂🔥",
"🇮🇳𝐵𝐻𝐴𝑅𝐴𝑇 𝐻𝐴𝑀𝐴𝑅𝐴 𝐷𝐸𝑆𝐻 𝐻 𝐴𝑈𝑅 𝑈𝑆 𝐷𝐸𝑆𝐻 𝑀𝐸 तेरी मां घर घर जाके MOAN करती है ! 🛐","⋆｡ﾟ☁︎｡𝐂ʏᴜ 𝐑ᴇ मदरचोद - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ बाप के सामने 𝐅ʏᴛᴇʀ 𝐁ᴀɴᴇɢᴀ ⋆𓂃 ོ☼𓂃 😂🔥",
"नहीं नहीं तेरी मां को 𝐒ɪʀғ - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ बाप चोद सकता है ִֶָ𓂃 ࣪ ִֶָ👑་༘࿐ sᴀᴍᴊʜᴀ ʀᴀɴᴅɪᴋᴇ ???",
"तेरी मां का 𝐒ᴛʏʟɪsʜ भोसड़ा 😱",
"𝑻𝒆𝒓𝒚 𝒎𝒂𝒂 𝒓𝒂𝒏𝒅𝒂𝒍 𝒉 𝒃𝒂𝒔 𝒃𝒂𝒂𝒕 𝒌𝒉𝒂𝒕𝒂𝒎 😡🔥",
"सोच तेरी बहन को - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ बाप का गुलाम चोद रहा 😎🔥",
"Hello hello?? Oxygen aarahi है? रण्डी पुत्र 🧘🏻",
"Shut up रंडीके वरना दुनिया यही बोलेगी तेरी बहन - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ /\~ 👑 बाप से सही chudi 🥵🔥",
"ᴛᴜ ᴏʀ ᴛᴇʀɪ ᴍᴀᴀ ᴅᴏɴᴏ - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ बाप के ʟɴᴅ sᴇ ᴋᴀʙʜɪ ᴜᴛʜ ɴʜɪ ᴘᴀʏᴇ 😂🔥",
"🇮🇳𝐵𝐻𝐴𝑅𝐴𝑇 𝐻𝐴𝑀𝐴𝑅𝐴 𝐷𝐸𝑆𝐻 𝐻 𝐴𝑈𝑅 𝑈𝑆 𝐷𝐸𝑆𝐻 𝑀𝐸 तेरी मां घर घर जाके MOAN करती है ! 🛐","⋆｡ﾟ☁︎｡𝐂ʏᴜ 𝐑ᴇ मदरचोद - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ बाप के सामने 𝐅ʏᴛᴇʀ 𝐁ᴀɴᴇɢᴀ ⋆𓂃 ོ☼𓂃 😂🔥",
"नहीं नहीं तेरी मां को 𝐒ɪʀғ - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ बाप चोद सकता है ִֶָ𓂃 ࣪ ִֶָ👑་༘࿐ sᴀᴍᴊʜᴀ ʀᴀɴᴅɪᴋᴇ ???",
"तेरी मां का 𝐒ᴛʏʟɪsʜ भोसड़ा 😱",
"𝑻𝒆𝒓𝒚 𝒎𝒂𝒂 𝒓𝒂𝒏𝒅𝒂𝒍 𝒉 𝒃𝒂𝒔 𝒃𝒂𝒂𝒕 𝒌𝒉𝒂𝒕𝒂𝒎 😡🔥",
"सोच तेरी बहन को - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ बाप का गुलाम चोद रहा 😎🔥",
"Hello hello?? Oxygen aarahi है? रण्डी पुत्र 🧘🏻",
"Shut up रंडीके वरना दुनिया यही बोलेगी तेरी बहन - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ /\~ 👑 बाप से सही chudi 🥵🔥",
"ᴛᴜ ᴏʀ ᴛᴇʀɪ ᴍᴀᴀ ᴅᴏɴᴏ - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ बाप के ʟɴᴅ sᴇ ᴋᴀʙʜɪ ᴜᴛʜ ɴʜɪ ᴘᴀʏᴇ 😂🔥",
"🇮🇳𝐵𝐻𝐴𝑅𝐴𝑇 𝐻𝐴𝑀𝐴𝑅𝐴 𝐷𝐸𝑆𝐻 𝐻 𝐴𝑈𝑅 𝑈𝑆 𝐷𝐸𝑆𝐻 𝑀𝐸 तेरी मां घर घर जाके MOAN करती है ! 🛐","⋆｡ﾟ☁︎｡𝐂ʏᴜ 𝐑ᴇ मदरचोद - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ बाप के सामने 𝐅ʏᴛᴇʀ 𝐁ᴀɴᴇɢᴀ ⋆𓂃 ོ☼𓂃 😂🔥",
"नहीं नहीं तेरी मां को 𝐒ɪʀғ - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ बाप चोद सकता है ִֶָ𓂃 ࣪ ִֶָ👑་༘࿐ sᴀᴍᴊʜᴀ ʀᴀɴᴅɪᴋᴇ ???",
"तेरी मां का 𝐒ᴛʏʟɪsʜ भोसड़ा 😱",
"𝑻𝒆𝒓𝒚 𝒎𝒂𝒂 𝒓𝒂𝒏𝒅𝒂𝒍 𝒉 𝒃𝒂𝒔 𝒃𝒂𝒂𝒕 𝒌𝒉𝒂𝒕𝒂𝒎 😡🔥",
"सोच तेरी बहन को - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ बाप का गुलाम चोद रहा 😎🔥",
"Hello hello?? Oxygen aarahi है? रण्डी पुत्र 🧘🏻",
"Shut up रंडीके वरना दुनिया यही बोलेगी तेरी बहन - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ /\~ 👑 बाप से सही chudi 🥵🔥",
"ᴛᴜ ᴏʀ ᴛᴇʀɪ ᴍᴀᴀ ᴅᴏɴᴏ - 𓆩𝐃𝐄𝐀𝐓𝐇𓆪♛⵿ ☄️ बाप के ʟɴᴅ sᴇ ᴋᴀʙʜɪ ᴜᴛʜ ɴʜɪ ᴘᴀʏᴇ 😂🔥",
"🇮🇳𝐵𝐻𝐴𝑅𝐴𝑇 𝐻𝐴𝑀𝐴𝑅𝐴 𝐷𝐸𝑆𝐻 𝐻 𝐴𝑈𝑅 𝑈𝑆 𝐷𝐸𝑆𝐻 𝑀𝐸 तेरी मां घर घर जाके MOAN करती है 🛐" ]

fastnc_TEXTS = [
    "🎐","💋","✨","🍂","🍀","🪐","〽️","✴️","💠","🥀","❄️","🎗️","🎏","🪢","🐚","🫧","🦋","🪅","📍","🪄","🧸","🎋"
]

god_EMOJIS = [
    "💕", "💞", "💟", "💝", "💘", "💖", "💓", "💗", "💌", "💢", "💥", "💤", "💦", "💨", "🕉️", "☪️", "✝️", "☮️", "🕳️", "💫", "☸️", "✡️", "🔯", "🪯", "🕎", "☯️", "☦️", "🛐", "⛎", "♈", "♉", "♊", "♐", "♏", "♎", "♍", "♌", "♋", "♑", "♒", "🆔", "⚕️", "♾️", "🈸", "🈚", "🈶", "🈹", "🈳", "⚛️", "🈺", "🈷️", "✴️", "🉑", "💮", "🪷", "🉐", "🈴", "🈵", "🆑", "🆎", "🅱️", "🅰️", "🚼", "🈲", "🅾️", "⛔", "🆘", "🛑", "📛", "❌", "⭕", "🚫", "🔇", "🔕", "🚭", "🚷", "❗", "📵", "🔞", "🚱", "🚳", "🚯", "❕", "❓", "❔", "‼️", "⁉️", "💯", "☢️", "〽️", "⚜️", "🔱", "🔆", "🔅", "☣️", "⚠️", "🚸", "🔰", "♻️", "🈯", "💠", "✅", "✳️", "❇️", " 💹", "🌐", "➿", "🛂", "🛃", "🛅", "♿", "🚾", "🅿️", "🚰", "🛜", "📶", "🚮", "🚻", "🚺", "🚺", "🚹", "🕧", "🕦", "🕥", "🕤", "🕣", "🕢", "🕡", "🕠", "🕟", "🕞", "🕝", "🕜", "🕛", "🕚", "🕙", "🕘", "🕗", "🕖", "🕕", "🕔", "🕓", "🕒"
]

# ---------------------------
# GLOBAL STATE
# ---------------------------
if os.path.exists(SUDO_FILE):
    try:
        with open(SUDO_FILE, "r") as f:
            _loaded = json.load(f)
        SUDO_USERS = set(int(x) for x in _loaded)
    except Exception:
        SUDO_USERS = {OWNER_ID}
else:
    SUDO_USERS = {OWNER_ID}

def save_sudo():
    with open(SUDO_FILE, "w") as f:
        json.dump(list(SUDO_USERS), f)


group_tasks = {}  
gcnc_tasks = {}   
fastnc_tasks = {} 
godnc_tasks = {}  
spam_tasks = {}
flood_tasks = {}
react_tasks = {}
slide_targets = set()
slidespam_targets = set()

apps, bots = [], []


delay = 0.005  
spam_delay = 0.25
flood_delay = 0.05
fastnc_delay = 0.0025  
godnc_delay = 0.001    


executor = ThreadPoolExecutor(max_workers=100)
lock = Lock()

# Pre-computed iterators for maximum speed
emoji_cycle = itertools.cycle(god_EMOJIS)
fastnc_cycle = itertools.cycle(fastnc_TEXTS)
raid_cycle = itertools.cycle(RAID_TEXTS)

logging.basicConfig(level=logging.INFO)

# ---------------------------
# DECORATORS
# ---------------------------
def only_sudo(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        uid = update.effective_user.id
        if uid not in SUDO_USERS:
            await update.message.reply_text("❌ You are not SUDO.")
            return
        return await func(update, context)
    return wrapper

def only_owner(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        uid = update.effective_user.id
        if uid != OWNER_ID:
            await update.message.reply_text("❌ Only Owner can do this.")
            return
        return await func(update, context)
    return wrapper

# ---------------------------
# ULTRA-FAST LOOP FUNCTIONS
# ---------------------------
async def ultra_fast_gcnc(bot, chat_id, base):
    """Ultra-fast GCNC with pre-computed cycles"""
    i = 0
    while True:
        try:
            text = f"{base} {next(raid_cycle)}"
            await bot.set_chat_title(chat_id, text)
            i += 1
            await asyncio.sleep(delay)
        except Exception as e:
            await asyncio.sleep(0.001)

async def ultra_fast_fastnc(bot, chat_id, base):
    """Ultra-fast FastNC with multiple patterns"""
    i = 0
    while True:
        try:
            patterns = [
                f"{base} {next(fastnc_cycle)}",
                f"{next(fastnc_cycle)} {base}",
                f"{base}{next(fastnc_cycle)}",
                f"{next(fastnc_cycle)} {base} {next(fastnc_cycle)}",
            ]
            text = random.choice(patterns)
            await bot.set_chat_title(chat_id, text)
            i += 1
            await asyncio.sleep(fastnc_delay)
        except Exception as e:
            await asyncio.sleep(0.0005)

async def ultra_fast_godnc(bot, chat_id, base):
    """Ultra-fast GodNC with maximum speed"""
    i = 0
    while True:
        try:
            # Multiple rapid patterns for maximum chaos
            patterns = [
                f"{base} {next(emoji_cycle)}",
                f"{next(emoji_cycle)} {base}",
                f"{base}{next(emoji_cycle)}",
                f"{next(emoji_cycle)} {base} {next(emoji_cycle)}",
                f"{base} {next(emoji_cycle)} {next(emoji_cycle)}",
                f"{next(emoji_cycle)}{next(emoji_cycle)}{base}",
            ]
            text = patterns[i % len(patterns)]
            await bot.set_chat_title(chat_id, text)
            i += 1
            await asyncio.sleep(godnc_delay)
        except Exception as e:
            await asyncio.sleep(0.0001)

async def spam_loop(bot, chat_id, text):
    while True:
        try:
            await bot.send_message(chat_id, text)
            await asyncio.sleep(spam_delay)
        except Exception as e:
            await asyncio.sleep(0.1)

async def flood_loop(bot, chat_id, text):
    while True:
        try:
            await bot.send_message(chat_id, text)
            await asyncio.sleep(flood_delay)
        except Exception as e:
            await asyncio.sleep(0.05)

# ---------------------------
# CORE COMMANDS (UNCHANGED)
# ---------------------------
async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🫅🏻 𓆩𝐃𝐄𝐀𝐓𝐇𓆪 | اکیلے🌙🤍  𝗠𝗨𝗟𝗧𝗜-𝗕𝗢𝗧[🔥] 🎀\nUse /help")

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = """ 🫅🏻   𝗧𝗘𝗟𝗘𝗚𝗥𝗔𝗠 𝗠𝗨𝗟𝗧𝗜-𝗕𝗢𝗧 [👑] 
━━━━━━━━━━━━━━━━━━━
✨ Available Commands ✨
━━━━━━━━━━━━━━━━━━━

🔁 Name Changers
• /gcnc <name>     → Normal speed
• /fastnc <name>   → Fast speed
• /godnc <name>    → Ultra speed

⛔ Stop Name Change
• /stopgcnc
• /stopfastnc
• /stopgodnc

━━━━━━━━━━━━━━━━━━━

💬 Normal Spam
• /spam <text>     → Start spam
• /unspam          → Stop spam

🌊 Flood (EXIT)
• /flood <text>    → Start flood
• /stopflood       → Stop flood

━━━━━━━━━━━━━━━━━━━

🪼 Slide System (Reply Required)
• /targetslide     → Target user
• /stopslide       → Stop slide
• /slidespam       → Slide spam
• /stopslidespam   → Stop slide spam

━━━━━━━━━━━━━━━━━━━

🫅🏻 Sudo Controls
• /listsudo        → View sudo users
• /givebheek       → Add co-owner
• /delsudo         → Remove sudo

━━━━━━━━━━━━━━━━━━━

🛑 Global Commands
• /delay <sec>     → Set spam speed (e.g. 0.1)
• /stopall         → Stop everything
• /ping            → Bot latency
• /admin           → Make bots admin
• /remove          → Leave chat
• /status          → Bot statistics

━━━━━━━━━━━━━━━━━━"""
    await update.message.reply_text(help_text)

async def ping_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    start = time.time()
    msg = await update.message.reply_text("🏓 Pinging...")
    end = time.time()
    await msg.edit_text(f"🏓 Pong! {int((end-start)*1000)}ms")

# ---------------------------
# ENHANCED NAME CHANGER COMMANDS
# ---------------------------
@only_sudo
async def gcnc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: /gcnc <name>")
    base = " ".join(context.args)
    chat_id = update.message.chat_id
    
    # Initialize task storage for this chat if not exists
    if chat_id not in gcnc_tasks:
        gcnc_tasks[chat_id] = []
    
    # Cancel existing GCNC tasks for this chat
    if chat_id in gcnc_tasks:
        for task in gcnc_tasks[chat_id]:
            task.cancel()
    
    # Start new GCNC tasks
    tasks = []
    for bot in bots:
        task = asyncio.create_task(ultra_fast_gcnc(bot, chat_id, base))
        tasks.append(task)
    
    gcnc_tasks[chat_id] = tasks
    await update.message.reply_text("🔄 GC Name Changer Started!")

@only_sudo
async def fastnc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: /fastnc <name>")
    base = " ".join(context.args)
    chat_id = update.message.chat_id
    
    # Initialize task storage for this chat if not exists
    if chat_id not in fastnc_tasks:
        fastnc_tasks[chat_id] = []
    
    # Cancel existing FastNC tasks for this chat
    if chat_id in fastnc_tasks:
        for task in fastnc_tasks[chat_id]:
            task.cancel()
    
    # Start new FastNC tasks
    tasks = []
    for bot in bots:
        task = asyncio.create_task(ultra_fast_fastnc(bot, chat_id, base))
        tasks.append(task)
    
    fastnc_tasks[chat_id] = tasks
    await update.message.reply_text("⚡ Fast Name Changer Started!")

@only_sudo
async def godnc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: /godnc <name>")
    base = " ".join(context.args)
    chat_id = update.message.chat_id
    
    # Initialize task storage for this chat if not exists
    if chat_id not in godnc_tasks:
        godnc_tasks[chat_id] = []
    
    # Cancel existing GodNC tasks for this chat
    if chat_id in godnc_tasks:
        for task in godnc_tasks[chat_id]:
            task.cancel()
    
    # Start new GodNC tasks
    tasks = []
    for bot in bots:
        task = asyncio.create_task(ultra_fast_godnc(bot, chat_id, base))
        tasks.append(task)
    
    godnc_tasks[chat_id] = tasks
    await update.message.reply_text("👑 GOD Name Changer Started!")

@only_sudo
async def stopgcnc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id in gcnc_tasks:
        for task in gcnc_tasks[chat_id]:
            task.cancel()
        del gcnc_tasks[chat_id]
        await update.message.reply_text("⏹ GC Name Changer Stopped!")
    else:
        await update.message.reply_text("❌ No active GC changer")

@only_sudo
async def stopfastnc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id in fastnc_tasks:
        for task in fastnc_tasks[chat_id]:
            task.cancel()
        del fastnc_tasks[chat_id]
        await update.message.reply_text("⏹ Fast Name Changer Stopped!")
    else:
        await update.message.reply_text("❌ No active fast changer")

@only_sudo
async def stopgodnc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id in godnc_tasks:
        for task in godnc_tasks[chat_id]:
            task.cancel()
        del godnc_tasks[chat_id]
        await update.message.reply_text("⏹ GOD Name Changer Stopped!")
    else:
        await update.message.reply_text("❌ No active GOD changer")

# ---------------------------
# SPAM COMMANDS (UNCHANGED)
# ---------------------------
@only_sudo
async def spam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: /spam <text>")
    text = " ".join(context.args)
    chat_id = update.message.chat_id
    if chat_id in spam_tasks:
        for task in spam_tasks[chat_id]:
            task.cancel()
    tasks = []
    for bot in bots:
        task = asyncio.create_task(spam_loop(bot, chat_id, text))
        tasks.append(task)
    spam_tasks[chat_id] = tasks
    await update.message.reply_text("💥 SPAM STARTED!")

@only_sudo
async def unspam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id in spam_tasks:
        for task in spam_tasks[chat_id]:
            task.cancel()
        del spam_tasks[chat_id]
        await update.message.reply_text("🛑 Spam Stopped!")
    else:
        await update.message.reply_text("❌ No active spam")

@only_sudo
async def flood(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("⚠️ Usage: /flood <text>")
    text = " ".join(context.args)
    chat_id = update.message.chat_id
    if chat_id in flood_tasks:
        for task in flood_tasks[chat_id]:
            task.cancel()
    tasks = []
    for bot in bots:
        task = asyncio.create_task(flood_loop(bot, chat_id, text))
        tasks.append(task)
    flood_tasks[chat_id] = tasks
    await update.message.reply_text("🌊 FLOOD STARTED!")

@only_sudo
async def stopflood(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id in flood_tasks:
        for task in flood_tasks[chat_id]:
            task.cancel()
        del flood_tasks[chat_id]
        await update.message.reply_text("🛑 Flood Stopped!")
    else:
        await update.message.reply_text("❌ No active flood")

# ---------------------------
# SLIDE COMMANDS (UNCHANGED)
# ---------------------------
@only_sudo
async def targetslide(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        return await update.message.reply_text("⚠️ Reply to a user's message")
    target_id = update.message.reply_to_message.from_user.id
    slide_targets.add(target_id)
    await update.message.reply_text(f"🎯 Target slide added: {target_id}")
    # Start immediate slide spam
    chat_id = update.message.chat_id
    message_id = update.message.reply_to_message.message_id
    for bot in bots:
        try:
            for text in SLIDE_TEXTS[:3]:
                await bot.send_message(
                    chat_id, text, reply_to_message_id=message_id
                )
                await asyncio.sleep(0.1)
        except:
            pass

@only_sudo
async def stopslide(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        return await update.message.reply_text("⚠️ Reply to a user's message")
    target_id = update.message.reply_to_message.from_user.id
    slide_targets.discard(target_id)
    await update.message.reply_text(f"🛑 Slide stopped: {target_id}")

@only_sudo
async def slidespam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        return await update.message.reply_text("⚠️ Reply to a user's message")
    target_id = update.message.reply_to_message.from_user.id
    slidespam_targets.add(target_id)
    await update.message.reply_text(f"💥 Slide spam started: {target_id}")
    # Start immediate slide spam
    chat_id = update.message.chat_id
    message_id = update.message.reply_to_message.message_id
    for bot in bots:
        try:
            for text in SLIDE_TEXTS:
                await bot.send_message(
                    chat_id, text, reply_to_message_id=message_id
                )
                await asyncio.sleep(0.05)
        except:
            pass

@only_sudo
async def stopslidespam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        return await update.message.reply_text("⚠️ Reply to a user's message")
    target_id = update.message.reply_to_message.from_user.id
    slidespam_targets.discard(target_id)
    await update.message.reply_text(f"🛑 Slide spam stopped: {target_id}")

# ---------------------------
# SUDO MANAGEMENT (UNCHANGED)
# ---------------------------
@only_owner
async def givebheek(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        return await update.message.reply_text("⚠️ Reply to a user")
    uid = update.message.reply_to_message.from_user.id
    SUDO_USERS.add(uid)
    save_sudo()
    await update.message.reply_text(f"✅ SUDO added: {uid}")

@only_owner
async def delsudo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        return await update.message.reply_text("⚠️ Reply to a user")
    uid = update.message.reply_to_message.from_user.id
    if uid in SUDO_USERS:
        SUDO_USERS.remove(uid)
        save_sudo()
        await update.message.reply_text(f"🗑 SUDO removed: {uid}")
    else:
        await update.message.reply_text("❌ User not in SUDO")

@only_sudo
async def listsudo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    sudo_list = []
    for uid in SUDO_USERS:
        if uid == OWNER_ID:
            sudo_list.append(f"👑 Owner: {uid}")
        else:
            sudo_list.append(f"⭐ Co-Owner: {uid}")
    await update.message.reply_text("👑 SUDO Users:\n" + "\n".join(sudo_list))

# ---------------------------
# ENHANCED CONTROL COMMANDS
# ---------------------------
@only_sudo
async def stopall(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    
    # Stop all namechanger types
    if chat_id in gcnc_tasks:
        for task in gcnc_tasks[chat_id]:
            task.cancel()
        del gcnc_tasks[chat_id]
    
    if chat_id in fastnc_tasks:
        for task in fastnc_tasks[chat_id]:
            task.cancel()
        del fastnc_tasks[chat_id]
    
    if chat_id in godnc_tasks:
        for task in godnc_tasks[chat_id]:
            task.cancel()
        del godnc_tasks[chat_id]
    
    if chat_id in spam_tasks:
        for task in spam_tasks[chat_id]:
            task.cancel()
        del spam_tasks[chat_id]
    
    if chat_id in flood_tasks:
        for task in flood_tasks[chat_id]:
            task.cancel()
        del flood_tasks[chat_id]
    
    await update.message.reply_text("⏹ ALL ACTIVITIES STOPPED!")

@only_sudo
async def delay_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global delay, spam_delay, flood_delay, fastnc_delay, godnc_delay
    if not context.args:
        return await update.message.reply_text(
            f"⏱ Current delays:\n"
            f"GCNC: {delay}s\n"
            f"FastNC: {fastnc_delay}s\n"
            f"GodNC: {godnc_delay}s\n"
            f"Spam: {spam_delay}s\n"
            f"Flood: {flood_delay}s"
        )
    try:
        delay_val = max(0.001, float(context.args[0]))
        delay = delay_val
        fastnc_delay = delay_val / 2
        godnc_delay = delay_val / 5
        spam_delay = delay_val * 5
        flood_delay = delay_val * 10
        await update.message.reply_text(
            f"✅ Delays updated:\n"
            f"GCNC: {delay}s\n"
            f"FastNC: {fastnc_delay}s\n"
            f"GodNC: {godnc_delay}s\n"
            f"Spam: {spam_delay}s\n"
            f"Flood: {flood_delay}s"
        )
    except:
        await update.message.reply_text("❌ Invalid number")

@only_sudo
async def admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    promoted_count = 0
    already_admin_count = 0
    failed_count = 0
    
    # Use the first bot as controller to check and promote all bots
    if not bots:
        await update.message.reply_text("❌ No bots available")
        return
    
    controller_bot = bots[0]
    for bot in bots:
        try:
            # Check bot status using controller
            member = await controller_bot.get_chat_member(chat_id, bot.id)
            if member.status in ['administrator', 'creator']:
                already_admin_count += 1
                continue
            
            # Promote bot using controller
            await controller_bot.promote_chat_member(
                chat_id, bot.id,
                can_change_info=True,
                can_delete_messages=True,
                can_invite_users=True,
                can_restrict_members=True,
                can_pin_messages=True,
                can_manage_chat=True
            )
            promoted_count += 1
        except Exception as e:
            failed_count += 1
            print(f"Failed to promote bot {bot.id}: {e}")
    
    await update.message.reply_text(
        f"👑 Admin Promotion Results:\n"
        f"✅ Promoted: {promoted_count} bots\n"
        f"ℹ️ Already Admin: {already_admin_count} bots\n"
        f"❌ Failed: {failed_count} bots"
    )

@only_sudo
async def remove_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    for bot in bots:
        try:
            await bot.leave_chat(chat_id)
        except:
            pass
    await update.message.reply_text("👋 All bots leaving chat!")

@only_sudo
async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    status_text = f""" 📊 𓆩𝐃𝐄𝐀𝐓𝐇𓆪 | اکیلے🌙🤍 Status: 🫅🏻 Name Changers: GCNC: {len(gcnc_tasks.get(chat_id, []))} FastNC: {len(fastnc_tasks.get(chat_id, []))} GodNC: {len(godnc_tasks.get(chat_id, []))} 😹 Spam Sessions: {len(spam_tasks.get(chat_id, []))} 🌊 Flood Sessions: {len(flood_tasks.get(chat_id, []))} 🪼 Slide Targets: {len(slide_targets)} 💥 Slide Spam: {len(slidespam_targets)} ⏱ Speeds: GCNC: {delay}s FastNC: {fastnc_delay}s GodNC: {godnc_delay}s 🤖 Active Bots: {len(bots)} 👑 SUDO Users: {len(SUDO_USERS)} """
    await update.message.reply_text(status_text)

# ---------------------------
# ENHANCED AUTO REPLY HANDLER
# ---------------------------
async def auto_replies(update: Update, context: ContextTypes.DEFAULT_TYPE):  # FIXED: Added ContextTypes.
    uid = update.message.from_user.id
    chat_id = update.message.chat_id
    message_id = update.message.message_id
    
    # Handle slide targets - reply to user's message
    if uid in slide_targets:
        # Create tasks for all bots to run concurrently
        tasks = []
        for bot in bots:
            task = asyncio.create_task(
                rapid_slide_reply(bot, chat_id, message_id)
            )
            tasks.append(task)
        # Wait for all to complete with timeout
        try:
            await asyncio.wait_for(asyncio.gather(*tasks, return_exceptions=True), timeout=1.0)
        except asyncio.TimeoutError:
            pass
    
    # Handle slidespam targets - reply to user's message
    if uid in slidespam_targets:
        # Create tasks for all bots to run concurrently
        tasks = []
        for bot in bots:
            task = asyncio.create_task(
                rapid_slidespam_reply(bot, chat_id, message_id)
            )
            tasks.append(task)
        # Wait for all to complete with timeout
        try:
            await asyncio.wait_for(asyncio.gather(*tasks, return_exceptions=True), timeout=0.5)
        except asyncio.TimeoutError:
            pass

async def rapid_slide_reply(bot, chat_id, message_id):
    """Rapid slide reply with minimal delay"""
    try:
        for text in SLIDE_TEXTS[:3]:
            await bot.send_message(
                chat_id, text, reply_to_message_id=message_id
            )
            await asyncio.sleep(0.01)  # Reduced from 0.1
    except Exception as e:
        print(f"Slide reply error: {e}")

async def rapid_slidespam_reply(bot, chat_id, message_id):
    """Rapid slidespam reply with minimal delay"""
    try:
        for text in SLIDE_TEXTS:
            await bot.send_message(
                chat_id, text, reply_to_message_id=message_id
            )
            await asyncio.sleep(0.005)  # Reduced from 0.05
    except Exception as e:
        print(f"Slidespam reply error: {e}")

# ---------------------------
# ENHANCED BOT SETUP WITH RETRY
# ---------------------------
async def run_all_bots():
    global apps, bots
    successful_bots = []
    failed_tokens = []
    
    for token in TOKENS:
        if token.strip():
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    app = build_app(token)
                    await app.initialize()
                    await app.start()
                    await app.updater.start_polling(drop_pending_updates=True)
                    
                    apps.append(app)
                    bots.append(app.bot)
                    successful_bots.append(token[:10] + "...")
                    print(f"✅ Bot initialized: {token[:10]}... (Attempt {attempt + 1})")
                    break
                except Exception as e:
                    if attempt == max_retries - 1:
                        failed_tokens.append(token[:10] + "...")
                        print(f"❌ Failed building app after {max_retries} attempts: {e}")
                    else:
                        print(f"⚠️ Retry {attempt + 1}/{max_retries} for bot {token[:10]}...")
                        await asyncio.sleep(2)  # Wait before retry
    
    print(f"\n🎉 𓆩𝐃𝐄𝐀𝐓𝐇𓆪 | اکیلے🌙🤍 𝗠𝗨𝗟𝗧𝗜-𝗕𝗢� Status:")
    print(f"✅ Active Bots: {len(bots)}/{len(TOKENS)}")
    print(f"❌ Failed Bots: {len(failed_tokens)}")
    
    if failed_tokens:
        print(f"Failed tokens: {', '.join(failed_tokens)}")
    
    print(f"\n🤖 Active Bots: {len(bots)}")
    print("🫅🏻 Name Changers: READY (All 3 types can run simultaneously)")
    print("😹 Spam Functions: READY")
    print("🌊 Flood Mode: READY")
    print("🪼 Slide System: OPTIMIZED")
    print("👑 SUDO System: ACTIVE")
    print("⚡ Ultra-Fast Mode: ACTIVATED ")
    print("🚀 Performance: MAXIMUM - 24/7 RUNNING")
    
    # Bot health check
    await asyncio.sleep(5)  # Wait for bots to stabilize
    await bot_health_check()
    
    # Keep running
    await asyncio.Event().wait()

async def bot_health_check():
    """Check bot health and reconnect if needed"""
    print("\n🔍 Performing bot health check...")
    healthy_bots = []
    
    for i, bot in enumerate(bots):
        try:
            # Test bot connectivity
            await bot.get_me()
            healthy_bots.append(i)
            print(f"✅ Bot {i+1}: Healthy")
        except Exception as e:
            print(f"❌ Bot {i+1}: Unhealthy - {e}")
            # Try to restart unhealthy bot
            try:
                await apps[i].stop()
                await apps[i].initialize()
                await apps[i].start()
                await apps[i].updater.start_polling(drop_pending_updates=True)
                healthy_bots.append(i)
                print(f"🔄 Bot {i+1}: Restarted successfully")
            except:
                print(f"💀 Bot {i+1}: Failed to restart")
    
    print(f"\n📊 Health Check Result: {len(healthy_bots)}/{len(bots)} bots healthy")

# ---------------------------
# ENHANCED SLIDE COMMANDS
# ---------------------------
@only_sudo
async def targetslide(update: Update, context: ContextTypes.DEFAULT_TYPE):  # FIXED: Added ContextTypes.
    if not update.message.reply_to_message:
        return await update.message.reply_text("⚠️ Reply to a user's message")
    target_id = update.message.reply_to_message.from_user.id
    slide_targets.add(target_id)
    await update.message.reply_text(f"🎯 Target slide added: {target_id}")
    
    # Start immediate slide spam with all bots
    chat_id = update.message.chat_id
    message_id = update.message.reply_to_message.message_id
    
    # Create concurrent tasks for all bots
    tasks = []
    for bot in bots:
        task = asyncio.create_task(
            rapid_slide_reply(bot, chat_id, message_id)
        )
        tasks.append(task)
    
    # Execute with timeout
    try:
        await asyncio.wait_for(asyncio.gather(*tasks, return_exceptions=True), timeout=2.0)
    except asyncio.TimeoutError:
        await update.message.reply_text("⚡ Slide initiated (some bots may be delayed)")

@only_sudo
async def slidespam(update: Update, context: ContextTypes.DEFAULT_TYPE):  # FIXED: Added ContextTypes.
    if not update.message.reply_to_message:
        return await update.message.reply_text("⚠️ Reply to a user's message")
    target_id = update.message.reply_to_message.from_user.id
    slidespam_targets.add(target_id)
    await update.message.reply_text(f"💥 Slide spam started: {target_id}")
    
    # Start immediate slide spam with all bots
    chat_id = update.message.chat_id
    message_id = update.message.reply_to_message.message_id
    
    # Create concurrent tasks for all bots
    tasks = []
    for bot in bots:
        task = asyncio.create_task(
            rapid_slidespam_reply(bot, chat_id, message_id)
        )
        tasks.append(task)
    
    # Execute with timeout
    try:
        await asyncio.wait_for(asyncio.gather(*tasks, return_exceptions=True), timeout=1.0)
    except asyncio.TimeoutError:
        await update.message.reply_text("⚡ Slide spam initiated (some bots may be delayed)")

# ---------------------------
# ADDITIONAL UTILITY COMMANDS
# ---------------------------
@only_sudo
async def restart_bots(update: Update, context: ContextTypes.DEFAULT_TYPE):  # FIXED: Added ContextTypes.
    """Restart all bots"""
    await update.message.reply_text("🔄 Restarting all bots...")
    
    for i, app in enumerate(apps):
        try:
            await app.stop()
            await asyncio.sleep(0.5)
            await app.initialize()
            await app.start()
            await app.updater.start_polling(drop_pending_updates=True)
            print(f"✅ Bot {i+1} restarted")
        except Exception as e:
            print(f"❌ Failed to restart bot {i+1}: {e}")
    
    await update.message.reply_text("✅ Bot restart completed")

@only_sudo
async def check_bots(update: Update, context: ContextTypes.DEFAULT_TYPE):  # FIXED: Added ContextTypes.
    """Check bot status"""
    status_text = "🤖 Bot Status:\n"
    
    for i, bot in enumerate(bots):
        try:
            await bot.get_me()
            status_text += f"✅ Bot {i+1}: Online\n"
        except:
            status_text += f"❌ Bot {i+1}: Offline\n"
    
    await update.message.reply_text(status_text)

# Add these new commands to build_app():
def build_app(token):
    app = Application.builder().token(token).build()
    
    # Core commands
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("ping", ping_cmd))
    app.add_handler(CommandHandler("status", status_cmd))
    
    # Name changer commands
    app.add_handler(CommandHandler("gcnc", gcnc))
    app.add_handler(CommandHandler("fastnc", fastnc))
    app.add_handler(CommandHandler("godnc", godnc))
    app.add_handler(CommandHandler("stopgcnc", stopgcnc))
    app.add_handler(CommandHandler("stopfastnc", stopfastnc))
    app.add_handler(CommandHandler("stopgodnc", stopgodnc))
    
    # Spam commands
    app.add_handler(CommandHandler("spam", spam))
    app.add_handler(CommandHandler("unspam", unspam))
    app.add_handler(CommandHandler("flood", flood))
    app.add_handler(CommandHandler("stopflood", stopflood))
    
    # Slide commands
    app.add_handler(CommandHandler("targetslide", targetslide))
    app.add_handler(CommandHandler("stopslide", stopslide))
    app.add_handler(CommandHandler("slidespam", slidespam))
    app.add_handler(CommandHandler("stopslidespam", stopslidespam))
    
    # SUDO management
    app.add_handler(CommandHandler("givebheek", givebheek))
    app.add_handler(CommandHandler("delsudo", delsudo))
    app.add_handler(CommandHandler("listsudo", listsudo))
    
    # Control commands
    app.add_handler(CommandHandler("stopall", stopall))
    app.add_handler(CommandHandler("delay", delay_cmd))
    app.add_handler(CommandHandler("admin", admin_cmd))
    app.add_handler(CommandHandler("remove", remove_cmd))
    
    # NEW: Utility commands for bot management
    app.add_handler(CommandHandler("restartbots", restart_bots))
    app.add_handler(CommandHandler("checkbots", check_bots))
    
    # Auto replies
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, auto_replies))
    
    return app

# ---------------------------
# MAIN EXECUTION
# ---------------------------
if __name__ == "__main__":
    try:
        print(" Starting  PUNISHER BOT...")
        asyncio.run(run_all_bots())
    except KeyboardInterrupt:
        print("\n Shutting down gracefully...")
        # Cleanup all tasks
        for chat_id in list(gcnc_tasks.keys()):
            for task in gcnc_tasks[chat_id]:
                task.cancel()
        for chat_id in list(fastnc_tasks.keys()):
            for task in fastnc_tasks[chat_id]:
                task.cancel()
        for chat_id in list(godnc_tasks.keys()):
            for task in godnc_tasks[chat_id]:
                task.cancel()
        print("✅ All tasks cancelled. Shutdown complete.")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()