from telethon import TelegramClient, events
import asyncio
import json
import os
import random
from datetime import datetime

# ===== إعداداتك =====
api_id = 29134188  # API ID
api_hash = "40c601d4f9c7c80534a84bf1f8e1e4fa"  # API Hash
session_name = "auto_reply_bot"
reply_message = "اهلا وسهلا عزيزي، غير متوفر الآن. هذا رد تلقائي 👾🤖"
file_name = "replied_users.json"  # ملف لحفظ الأشخاص اللي تم الرد عليهم
max_replies_per_day = 50  # أقصى عدد ردود في اليوم

# ===== تحميل قائمة الأشخاص اللي تم الرد عليهم =====
if os.path.exists(file_name):
    with open(file_name, "r") as f:
        replied_users = json.load(f)
else:
    replied_users = {"date": datetime.now().strftime("%Y-%m-%d"), "users": []}

# ===== إنشاء عميل تيليجرام =====
client = TelegramClient(session_name, api_id, api_hash)

@client.on(events.NewMessage)
async def handler(event):
    try:
        sender = await event.get_sender()

        # التحقق من تاريخ اليوم وإعادة ضبط القائمة إذا تغير اليوم
        today = datetime.now().strftime("%Y-%m-%d")
        if replied_users.get("date") != today:
            replied_users["date"] = today
            replied_users["users"] = []

        user_id = str(event.sender_id)

        # الرد فقط على الرسائل الخاصة (بدون مجموعات أو بوتات)
        if event.is_private and not sender.bot:
            # التأكد من عدم تجاوز الحد اليومي
            if len(replied_users["users"]) >= max_replies_per_day:
                return

            # التأكد من عدم الرد لنفس الشخص أكثر من مرة في نفس اليوم
            if user_id not in replied_users["users"]:
                # تأخير عشوائي بين 3 و 8 ثواني
                await asyncio.sleep(random.randint(3, 8))

                if len(event.raw_text.strip()) > 1:  # تجاهل الرسائل الفارغة أو القصيرة
                    await event.respond(reply_message)
                    replied_users["users"].append(user_id)

                    # حفظ القائمة في الملف
                    with open(file_name, "w") as f:
                        json.dump(replied_users, f)

                    print(f"✅ تم الرد على: {user_id}")
    except Exception as e:
        print(f"⚠️ خطأ: {e}")

print("🚀 البوت يعمل الآن...")
client.start()
client.run_until_disconnected()