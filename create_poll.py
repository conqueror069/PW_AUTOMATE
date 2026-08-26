import json
import time
from playwright.sync_api import sync_playwright

# --- CONFIGURATION ---
PROFILE_DIR = "./pw_chrome_profile"
QUESTIONS_FILE = "questions.json"

GROUP_URLS = [
    # Group 1
    "https://www.pw.live/study-v2/mentorship/chat/6994351ae02b4900c7ac6906?conversationId=6a64df85f842c1d4e9470754&groupId=6a64df857675fae95b393954&batchName=Prayas%202.0%202027&batchId=6994351ae02b4900c7ac6906",
    # Group 2
    "https://www.pw.live/study-v2/mentorship/chat/6994351ae02b4900c7ac6906?conversationId=6a5beb5afc6bbe54f2155f81&groupId=6a5beb5aabea78ee0f1386b8&batchName=Prayas%202.0%202027&batchId=6994351ae02b4900c7ac6906",
    # Group 3
    "https://www.pw.live/study-v2/mentorship/chat/6994351ae02b4900c7ac6906?conversationId=6a58bbb0ffbaa20ee490a885&groupId=6a58bbaf7c85c910321cfbfc&batchName=Prayas%202.0%202027&batchId=6994351ae02b4900c7ac6906",
    # Group 4
    "https://www.pw.live/study-v2/mentorship/chat/6994351ae02b4900c7ac6906?conversationId=6a5f8b7963aaa2a7ea8eb78b&groupId=6a5f8b79882567b36e7087cd&batchName=Prayas%202.0%202027&batchId=6994351ae02b4900c7ac6906",
    # Group 5
    "https://www.pw.live/study-v2/mentorship/chat/6994351ae02b4900c7ac6906?conversationId=6a5b88e5c2c3ea6d3dc6e180&groupId=6a5b88e50d48f9f8d2440664&batchName=Prayas%202.0%202027&batchId=6994351ae02b4900c7ac6906"
]


def load_questions():
    with open(QUESTIONS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def open_poll_modal(page):
    message_input = page.locator("input[placeholder*='Message']").first
    message_input.wait_for(state="visible", timeout=15000)

    # Click poll button next to chat bar
    poll_btn = message_input.locator("xpath=../preceding-sibling::*//button | ../preceding-sibling::button | ../../button").first
    if poll_btn.is_visible():
        poll_btn.click()
    else:
        box = message_input.bounding_box()
        if box:
            page.mouse.click(box["x"] - 32, box["y"] + (box["height"] / 2))

    page.wait_for_selector("text=Create Poll", timeout=7000)


def post_single_poll(page, poll_item, q_num, total_q):
    print(f"    -> [Q {q_num}/{total_q}] Opening poll modal...")
    open_poll_modal(page)
    page.wait_for_timeout(400)

    # 1. Fill question
    q_box = page.locator("input[placeholder='Enter Question here']")
    q_box.click()
    q_box.fill(poll_item["question"])
    page.wait_for_timeout(300)

    # 2. Fill options
    for opt_idx, opt_text in enumerate(poll_item["options"]):
        option_fields = page.locator("input[placeholder='Add']")
        if opt_idx >= option_fields.count():
            page.wait_for_timeout(300)
            option_fields = page.locator("input[placeholder='Add']")

        target = option_fields.nth(opt_idx)
        target.click()
        target.fill(opt_text)
        target.press("Tab")
        page.wait_for_timeout(300)

    # 3. Submit poll
    submit_btn = page.locator("button:has-text('Create Poll')").last
    submit_btn.click()
    print(f"    [✓] [Q {q_num}/{total_q}] Posted successfully.")
    page.wait_for_timeout(3500)


def main():
    questions = load_questions()
    total_q = len(questions)
    print(f"Loaded {total_q} question(s) from {QUESTIONS_FILE}.")

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=PROFILE_DIR,
            channel="chrome",
            headless=False,
            ignore_default_args=["--enable-automation"],
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-first-run",
                "--no-default-browser-check"
            ]
        )

        page = context.pages[0] if context.pages else context.new_page()
        page.goto("https://www.pw.live")

        print("\n" + "=" * 60)
        print("1. Log in manually in the opened Chrome window.")
        print("2. Open your Mentorship / Groups page.")
        print("3. Return here and press ENTER to start posting polls.")
        print("=" * 60 + "\n")

        input("Press ENTER here after logging in and opening the groups page: ")

        for group_idx, url in enumerate(GROUP_URLS):
            print(f"\n==========================================")
            print(f"[Group {group_idx + 1}/5] Opening chat...")
            try:
                page.goto(url)
                page.wait_for_load_state("domcontentloaded")
                page.wait_for_timeout(2500)

                for q_idx, item in enumerate(questions, start=1):
                    post_single_poll(page, item, q_idx, total_q)

            except Exception as e:
                print(f"[✗] Error on Group {group_idx + 1}: {e}")

        print("\n[✓] All polls successfully posted across all 5 groups!")
        input("\nPress ENTER to close the browser: ")
        context.close()


if __name__ == "__main__":
    main()