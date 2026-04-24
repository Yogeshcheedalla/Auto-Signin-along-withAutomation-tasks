import asyncio
from playwright.async_api import async_playwright
import sys
import os
import base64
import json
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

class CaptchaSolver:
    def __init__(self, api_key=None):
        # Priority: Passed key > Environment variable
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=self.api_key,
        ) if api_key else None
        
    async def detect_captcha(self, page):
        """Detects if a CAPTCHA is present on the page."""
        captcha_selectors = [
            'iframe[src*="recaptcha"]',
            'iframe[src*="hcaptcha"]',
            '.g-recaptcha',
            '#captcha',
            'img[id*="captcha"]',
            'img[src*="captcha"]'
        ]
        for selector in captcha_selectors:
            el = await page.query_selector(selector)
            if el and await el.is_visible():
                return el
        return None

    async def solve(self, page, captcha_element):
        """
        Solves the CAPTCHA using OpenRouter (LLM Vision).
        """
        print("[!] CAPTCHA detected! Initializing OpenRouter Vision Solver...")
        if not self.api_key:
            print("[!] Warning: No OpenRouter API Key provided. Manual intervention required.")
            return False
            
        try:
            # Capture screenshot of the CAPTCHA element
            print("[*] Capturing CAPTCHA screenshot...")
            screenshot_bytes = await captcha_element.screenshot()
            base64_image = base64.b64encode(screenshot_bytes).decode('utf-8')

            print("[*] Sending challenge to OpenRouter (Model: google/gemini-pro-1.5-vision)...")
            response = self.client.chat.completions.create(
                model="google/gemini-flash-1.5", # Efficient for vision tasks
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": "What is the text or code shown in this CAPTCHA image? Return ONLY the code itself, nothing else."},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{base64_image}"
                                },
                            },
                        ],
                    }
                ],
            )
            
            captcha_text = response.choices[0].message.content.strip()
            print(f"[+] OpenRouter identified code: {captcha_text}")

            # Try to find input field for CAPTCHA text
            input_selectors = [
                '#loginFormCaptcha', # KLU ERP Specific
                'input[name*="captcha"]', 
                'input[id*="captcha"]', 
                'input[placeholder*="code"]'
            ]
            for selector in input_selectors:
                if await page.query_selector(selector):
                    await page.fill(selector, captcha_text)
                    print(f"[+] Filled CAPTCHA input field ({selector})")
                    return True
            
            print("[!] Could not find an input field to enter the CAPTCHA code.")
            return False

        except Exception as e:
            print(f"[!] OpenRouter Vision Error: {e}")
            return False

async def run_login_agent(url, username, password, captcha_key=None):
    async with async_playwright() as p:
        print(f"[*] Starting agent...")
        solver = CaptchaSolver(captcha_key)
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        print(f"[*] Navigating to {url}")
        try:
            await page.goto(url, wait_until="networkidle")
        except Exception as e:
            print(f"[!] Error navigating: {e}")
            await browser.close()
            return

        print(f"[*] Searching for login fields...")
        
        # Heuristic approach to find username/email and password fields
        # This covers most standard login forms
        try:
            # Common selectors for username/email
            user_selectors = [
                '#loginFormUserNameID', # KLU ERP Specific
                'input[type="email"]', 
                'input[type="text"]', 
                'input[name="user"]', 
                'input[name="email"]', 
                'input[id*="user"]',
                'input[id*="login"]'
            ]
            
            # Common selectors for password
            pass_selectors = [
                '#loginFormPasswordID', # KLU ERP Specific
                'input[type="password"]',
                'input[name="password"]',
                'input[id*="pass"]'
            ]

            found_user = False
            for selector in user_selectors:
                if await page.query_selector(selector):
                    await page.fill(selector, username)
                    print(f"[+] Filled username field ({selector})")
                    found_user = True
                    break
            
            if not found_user:
                print("[!] Could not find username field automatically.")
                await browser.close()
                return

            found_pass = False
            for selector in pass_selectors:
                if await page.query_selector(selector):
                    await page.fill(selector, password)
                    print(f"[+] Filled password field ({selector})")
                    found_pass = True
                    break
            
            if not found_pass:
                print("[!] Could not find password field automatically.")
                await browser.close()
                return

            # Check for CAPTCHA
            captcha_el = await solver.detect_captcha(page)
            if captcha_el:
                success = await solver.solve(page, captcha_el)
                if not success:
                    print("[!] CAPTCHA solve failed or requires manual input.")

            # Find and click submit button
            submit_selectors = [
                'button[type="submit"]',
                'input[type="submit"]',
                'button:has-text("Log In")',
                'button:has-text("Sign In")',
                'button:has-text("Login")'
            ]

            for selector in submit_selectors:
                if await page.query_selector(selector):
                    print(f"[*] Submitting form ({selector})...")
                    await page.click(selector)
                    break
            else:
                # Fallback: Press Enter on password field
                print("[*] No submit button found. Attempting 'Enter' key fallback...")
                await page.press('input[type="password"]', 'Enter')

            # Wait for navigation after login
            print("[*] Waiting for authentication to complete...")
            await page.wait_for_load_state("networkidle")
            
            print(f"[+] Login process finished. Final URL: {page.url}")
            print("[*] Browser session is now active. You can continue using this window.")
            
            # Keep browser open indefinitely for the user
            await asyncio.Event().wait()
            
        except Exception as e:
            print(f"[!] An error occurred during login: {e}")
            await browser.close()
        finally:
            # We only close if an error occurred before reaching the persistent state
            pass

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python login_agent.py <URL> <Username> <Password> [Captcha_API_Key]")
    else:
        target_url = sys.argv[1]
        user = sys.argv[2]
        pwd = sys.argv[3]
        cap_key = sys.argv[4] if len(sys.argv) > 4 else None
        asyncio.run(run_login_agent(target_url, user, pwd, cap_key))
