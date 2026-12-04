import asyncio
import os
import yt_dlp
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import FSInputFile

TOKEN = os.getenv("BOT_TOKEN")
bot = Bot(token=TOKEN)
dp = Dispatcher()

os.makedirs("downloads", exist_ok=True)


def download_video(url: str):
    ydl_opts = {
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "outtmpl": "downloads/%(id)s.%(ext)s",
        "merge_output_format": "mp4",
        "noplaylist": True,
        "quiet": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        path = ydl.prepare_filename(info)
        if not path.endswith(".mp4"):
            path = os.path.splitext(path)[0] + ".mp4"
        return path, info.get("title", "Video")


@dp.message(CommandStart())
async def start(message: types.Message):
    await message.answer(
        "Instagram, TikTok yoki YouTube linkini yuboring — reklamasiz va eng yuqori sifatda yuklab beraman!"
    )


@dp.message(F.text.startswith("http"))
async def get_video(message: types.Message):
    url = message.text.strip()
    msg = await message.answer("Yuklanmoqda...")

    try:
        loop = asyncio.get_running_loop()
        file_path, title = await loop.run_in_executor(None, download_video, url)

        video = FSInputFile(file_path)
        await message.answer_video(video=video, caption=title[:1000])
        await msg.delete()

        if os.path.exists(file_path):
            os.remove(file_path)

    except Exception as e:
        await msg.edit_text(f"Xatolik: {str(e)[:200]}")


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())