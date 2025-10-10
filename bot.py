import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.enums import ChatMemberStatus
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.exceptions import TelegramBadRequest
# --- NEW IMPORT ---
from aiogram.client.default import DefaultBotProperties 

# --- CONFIGURATION (आपकी IDs) ---

# WARNING: सिक्योरिटी कारणों से, असली प्रोजेक्ट्स में टोकन को environment variables में स्टोर किया जाता है।
BOT_TOKEN = "8042284870:AAHtdX2xiqkdtJHxWyimqmUXbUZ3sWpx5jw"
CHANNEL_1_USERNAME = "@Hemnthsoftwaree"
CHANNEL_2_USERNAME = "@hemnthdemo"
CHANNEL_1_ID = -1002404078694
CHANNEL_2_ID = -1002300654013
SUCCESS_LINK = "https://jalwagamedemo.top/admin/"

# 'aiogram' में Bot और Dispatcher को Initialize करें
# --- UPDATED LINE ---
bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode="Markdown"))
dp = Dispatcher()

# ----------------------------------------------------------------------
# --- KEYBOARD & UTILITY FUNCTIONS ---
# ----------------------------------------------------------------------

def create_keyboard():
    """/start कमांड के लिए Inline Keyboard बनाता है"""
    builder = InlineKeyboardBuilder()

    builder.button(
        text=f"✅ Join Channel 1 ({CHANNEL_1_USERNAME})",
        url=f"https://t.me/{CHANNEL_1_USERNAME.strip('@')}"
    )
    builder.button(
        text=f"✅ Join Channel 2 ({CHANNEL_2_USERNAME})",
        url=f"https://t.me/{CHANNEL_2_USERNAME.strip('@')}"
    )
    builder.button(
        text="Verify 🚀",
        callback_data="verify_subscription"
    )

    builder.adjust(1)
    return builder.as_markup()

async def is_subscribed(user_id: int) -> bool:
    """जांच करता है कि user ने दोनों चैनल subscribe किए हैं या नहीं।"""
    
    MEMBER_STATUSES = [ChatMemberStatus.MEMBER, ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR]
    
    try:
        member1 = await bot.get_chat_member(chat_id=CHANNEL_1_ID, user_id=user_id)
        is_member1 = member1.status in MEMBER_STATUSES

        member2 = await bot.get_chat_member(chat_id=CHANNEL_2_ID, user_id=user_id)
        is_member2 = member2.status in MEMBER_STATUSES

        return is_member1 and is_member2

    except Exception as e:
        print(f"Error checking subscription for user {user_id}: {e}")
        return False

# ----------------------------------------------------------------------
# --- HANDLERS (Commands and Button Clicks) ---
# ----------------------------------------------------------------------

@dp.message(lambda msg: msg.text == "/start")
async def handle_start(message: types.Message):
    """/start कमांड को हैंडल करता है।"""
    keyboard = create_keyboard()
    await message.answer(
        "नमस्ते! आगे बढ़ने के लिए कृपया नीचे दिए गए **दोनों चैनल** जॉइन करें और फिर **Verify** बटन दबाएं।",
        reply_markup=keyboard
    )

@dp.callback_query(lambda query: query.data == "verify_subscription")
async def handle_verify(callback_query: types.CallbackQuery):
    """Verify बटन क्लिक को हैंडल करता है।"""
    user_id = callback_query.from_user.id
    chat_id = callback_query.message.chat.id
    message_id = callback_query.message.message_id

    await callback_query.answer() 

    joined = await is_subscribed(user_id)

    if joined:
        success_message = (
            "🎉 **सफलता!** आपने दोनों चैनल जॉइन कर लिए हैं।\n\n"
            "आपका लिंक यहाँ है:\n"
            f"🔗 {SUCCESS_LINK}"
        )

        try:
            await bot.edit_message_text(
                text=success_message,
                chat_id=chat_id,
                message_id=message_id,
            )
        except TelegramBadRequest:
             await bot.send_message(
                chat_id=chat_id,
                text=success_message,
            )
            
    else:
        await bot.send_message(
            chat_id=chat_id,
            text="❌ **Verification Failed!** कृपया सुनिश्चित करें कि आपने दोनों चैनल जॉइन कर लिए हैं और फिर से 'Verify' बटन दबाएं।",
            reply_markup=create_keyboard()
        )

# ----------------------------------------------------------------------
# --- MAIN EXECUTION (Standard Python) ---
# ----------------------------------------------------------------------

async def main():
    """बॉट को पोलिंग मोड में शुरू करता है।"""
    print("Bot started! Polling for updates...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main()) 
    except KeyboardInterrupt:
        print("Bot stopped by user.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
