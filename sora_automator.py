import time
import argparse
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import undetected_chromedriver as uc
from selenium.common.exceptions import StaleElementReferenceException

def get_prompts_from_file(file_path):
    """Reads prompts from a text file, one prompt per line"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        return None
    except Exception as e:
        print(f"Error reading prompts from {file_path}: {e}")
        return []

def main(args):
    prompts = get_prompts_from_file(args.prompts_file)
    if prompts is None:
        print(f"Error: Prompts file not found at '{args.prompts_file}'.")
        return
    if not prompts:
        print(f"No prompts found in '{args.prompts_file}'.")
        return

    driver = uc.Chrome(options=uc.ChromeOptions())
    driver.get("https://sora.chatgpt.com/")
    print(f"Please log in to the website in the browser window. You have {args.login_timeout} seconds.")
    wait = WebDriverWait(driver, args.login_timeout)

    try:
        wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'textarea[placeholder="Describe your image..."]'))
        )
        print("Login successful. Starting automation...")

        if args.folder_name:
            try:
                print(f"Clicking on '{args.folder_name}' folder...")
                cokemon_folder = wait.until(
                    EC.element_to_be_clickable((By.XPATH, f"//div[text()='{args.folder_name}']"))
                )
                cokemon_folder.click()
                time.sleep(2)
                print("Folder clicked successfully.")
            except Exception as e:
                print(f"Could not find or click the '{args.folder_name}' folder. Error: {e}")
                print("Continuing script without clicking the folder.")
    except Exception as e:
        print("Login not detected within the time limit. Exiting.")
        driver.quit()
        return

    for prompt in prompts:
        for attempt in range(3):
            try:
                textarea = wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, 'textarea[placeholder="Describe your image..."]'))
                )
                textarea.clear()
                textarea.send_keys(prompt)

                submit_button = wait.until(
                    EC.element_to_be_clickable((By.XPATH, '//button[.//span[text()="Create image"]]'))
                )
                submit_button.click()
                print(f"Submitted prompt: {prompt}")

                wait.until(
                    EC.presence_of_element_located((By.XPATH, '//button[@data-disabled="true" and .//span[text()="Create image"]]'))
                )
                print("Image generation started...")

                print("Waiting for image to be ready...")
                wait.until(
                    EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Ready · Click to view')]"))
                )
                print("Image generation finished. Closing notification...")

                close_button = wait.until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "button[aria-label='Close toast']"))
                )
                close_button.click()
                time.sleep(1)
                print("Notification closed.")
                break
            except StaleElementReferenceException:
                print(f"Stale element detected on attempt {attempt + 1}. Retrying...")
                time.sleep(1)
            except Exception as e:
                print(f"An error occurred with prompt '{prompt}': {e}")
                break
        else:
            print(f"Failed to process prompt after multiple attempts: {prompt}")
            continue

    print("All prompts have been processed.")
    driver.quit()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Automate submitting prompts to Sora.")
    parser.add_argument('--prompts-file', type=str, default='prompts.txt',
                        help='Path to the file containing prompts')
    parser.add_argument('--login-timeout', type=int, default=300,
                        help='Time in seconds to wait for manual login')
    parser.add_argument('--folder-name', type=str, default='Cokemon',
                        help='Name of the folder to click into after login. Leave blank to skip')
    parsed_args = parser.parse_args()
    main(parsed_args)
