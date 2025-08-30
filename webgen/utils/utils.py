import os
import sys
import json
import requests
import logging
import time
import random
from pathlib import Path
from colorama import Fore, Style, init
from dotenv import load_dotenv

# Load environment variables from .env file (if present)
load_dotenv()

# Initialize colorama for colored terminal output
init(autoreset=True)

# Configuration file path
CONFIG_FILE_PATH = Path("webgen.json")


def load_config():
    default_config = {
        "api_key": "",
        "tool_name": "WebGen",
        "version": "4.0.0",
        "author": "SinisterX",
        "website": "https://github.com/sinister-x/webgen",
        "debug_mode": False,
        "default_output_dir": "./generated_projects",
        "css_preprocessor": "none"
    }
    if CONFIG_FILE_PATH.exists():
        try:
            with open(CONFIG_FILE_PATH, 'r') as f:
                config = json.load(f)
                return {**default_config, **config}
        except json.JSONDecodeError as e:
            logging.error(f"Error decoding webgen.json: {e}")
            print(f"{Fore.RED}✗ Error reading webgen.json: {e}{Style.RESET_ALL}")
            return default_config
    return default_config


CONFIG = load_config()

# Tool Identity and Global Constants (now loaded from config)
TOOL_NAME = CONFIG["tool_name"]
VERSION = CONFIG["version"]
AUTHOR = CONFIG["author"]
WEBSITE = CONFIG["website"]
DEBUG_MODE = CONFIG["debug_mode"]
DEFAULT_OUTPUT_DIR = CONFIG["default_output_dir"]
CSS_PREPROCESSOR = CONFIG["css_preprocessor"]

# Logging configuration
logging.basicConfig(
    filename='webgen_debug.log',
    level=logging.DEBUG if DEBUG_MODE else logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Fallback configuration file for API key (old config.txt)
OLD_CONFIG_FILE = 'config.txt'


def get_api_key() -> str:
    # 1. Try from webgen.json
    if CONFIG["api_key"]:
        return CONFIG["api_key"]

    # 2. Try from old config.txt
    if os.path.exists(OLD_CONFIG_FILE):
        try:
            with open(OLD_CONFIG_FILE, 'r') as file:
                return file.read().strip()
        except Exception as e:
            logging.error(f"Error reading {OLD_CONFIG_FILE}: {e}")

    # 3. Try from environment variable
    return os.getenv('GEMINI_API_KEY', '')


def send_request(prompt: str) -> str:
    payload = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.7, "maxOutputTokens": 4096}
    }
    headers = {'Content-Type': 'application/json'}
    api_key = get_api_key()
    if not api_key:
        error_msg = ("API key not found. Set it in webgen.json, "
                     "config.txt, or as the GEMINI_API_KEY environment "
                     "variable.")
        print(f"{Fore.RED}✗ {error_msg}{Style.RESET_ALL}")
        logging.error(error_msg)
        sys.exit(1)
    api_url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-1.5-flash:generateContent?key={api_key}"
    )
    retries = 3
    backoff = 2
    for attempt in range(1, retries + 1):
        try:
            if DEBUG_MODE:
                logging.debug(f"API Request attempt {attempt}: {prompt[:30]}...")
            response = requests.post(api_url, headers=headers,
                                     data=json.dumps(payload), timeout=15)
            response.raise_for_status()
            data = response.json()
            candidates = data.get('candidates')
            if candidates and len(candidates) > 0:
                text = (
                    candidates[0].get('content', {})
                    .get('parts', [{}])[0].get('text', '').strip()
                )
                if DEBUG_MODE:
                    logging.debug("API response received successfully.")
                return text
            else:
                logging.error("Empty response from API.")
                raise ValueError("Empty API response")
        except (requests.Timeout, requests.RequestException, ValueError) as e:
            logging.error(f"API Request Error (attempt {attempt}): {e}")
            if attempt < retries:
                time.sleep(backoff)
                backoff *= 2
            else:
                print(f"{Fore.RED}✗ API request failed after multiple "
                      f"attempts: {e}{Style.RESET_ALL}")
                sys.exit(1)
    return ""


def read_file(path: str) -> str:
    if not os.path.exists(path):
        print(f"{Fore.RED}✗ File '{path}' not found!{Style.RESET_ALL}")
        logging.error(f"File {path} does not exist.")
        return ""
    try:
        with open(path, 'r', encoding='utf-8') as file:
            return file.read()
    except Exception as e:
        print(f"{Fore.RED}✗ Error reading file {path}: {e}{Style.RESET_ALL}")
        logging.error(f"Error reading file {path}: {e}")
        return ""


def save_file(path: Path, content: str, debug: bool = False):
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'w', encoding='utf-8') as file:
            file.write(content)
        if debug:
            logging.debug(f"File saved at {path.resolve()}")
    except Exception as e:
        print(f"{Fore.RED}✗ Error saving file: {e}{Style.RESET_ALL}")
        logging.error(f"Error saving file to {path}: {e}")


def get_random_greeting() -> str:
    greetings = [
        "Let's build something amazing!",
        "Ready to code?",
        "WebGen at your service!",
        "What are we creating today?",
        "Let's get to work!",
    ]
    return random.choice(greetings)


def print_banner():
    banner = f"""
{Fore.CYAN}
 _    _      _       _____             
| |  | |    | |     / ____|            
| |  | | ___| |__  | |  __  ___ _ __   
| |\| |/ _ \'_ \ | | |_ |/ _ \'_ \  
\  /\  /  __/ |_) || |__| |  __/ | | | 
 \/  \/ \___|_.__/  \_____|\___|_| |_| 
                                      
{Style.RESET_ALL}
{Fore.YELLOW}{TOOL_NAME} - {VERSION}{Style.RESET_ALL}
{Fore.GREEN}By {AUTHOR} | {WEBSITE}{Style.RESET_ALL}
    """
    print(banner)
    print(f"{Fore.MAGENTA}{get_random_greeting()}{Style.RESET_ALL}\n")