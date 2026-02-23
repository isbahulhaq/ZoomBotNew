import threading
import asyncio
import sys
import os
from faker import Faker
from playwright.async_api import async_playwright
import nest_asyncio

nest_asyncio.apply()
fake = Faker('en_IN')
MUTEX = threading.Lock()

def sync_print(msg):
    with MUTEX:
        print(msg)

async def start(tag, wait_time, meetingcode, passcode, headless):
    sync_print(f"{tag} started")

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=headless,
            args=[
                '--no-sandbox',
                '--disable-dev-shm-usage',
                '--use-fake-device-for-media-stream',
                '--use-file-for-fake-audio-capture=/dev/null',
                '--mute-audio',
                '--disable-camera',
                '--disable-video-capture',
                '--disable-gpu',
                '--window-size=1280,720',
            ]
        )

        context = await browser.new_context(
            permissions=[],
            viewport={"width": 1280, "height": 720}
        )

        page = await context.new_page()
        await page.goto(f"https://zoom.us/wc/join/{meetingcode}", timeout=120000)
        await page.wait_for_timeout(4000)

        await page.locator('xpath=//*[@id="input-for-name"]').fill(fake.name())
        await page.locator(
            'xpath=/html/body/div[2]/div[2]/div/div[1]/div/div[2]/div[2]/div/input'
        ).fill(passcode)

        await page.locator(
            'xpath=//*[@id="root"]/div/div[1]/div/div[2]/button'
        ).click()

        await asyncio.sleep(wait_time)
        await browser.close()
        sync_print(f"{tag} ended")

async def main():
    USERS = int(os.getenv("USERS", "1"))
    MEETING_CODE = os.getenv("MEETING_CODE")
    PASSCODE = os.getenv("PASSCODE")
    WAIT_MIN = int(os.getenv("WAIT_MIN", "5"))
    HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"

    wait_time = WAIT_MIN * 60

    tasks = []
    for i in range(USERS):
        tasks.append(
            asyncio.create_task(
                start(f"[User-{i+1}]", wait_time, MEETING_CODE, PASSCODE, HEADLESS)
            )
        )

    await asyncio.gather(*tasks)

asyncio.run(main())
