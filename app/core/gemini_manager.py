"""
Gemini API Keys Rotation Manager
--------------------------------
This module manages multiple Gemini API keys safely.

Need:
- Avoid rate limits (429 errors)
- Automatically rotate between multiple keys
- Apply cooldown when quota exhausted
"""

import os
import time
import threading
from google import genai
from dotenv import load_dotenv


# Load environment variables from .env file
load_dotenv()

class GeminiManager:
    """
    Manages multiple Gemini API keys with:
    - Round-robin rotation
    - Cooldown handling
    - Thread safety
    """


    def __init__(self):
        # Read comma-separated keys from environment
        keys = os.getenv("GEMINI_KEYS", "")

        # Convert string to list
        self.api_keys = [k.strip() for k in keys.split(",") if k.strip()]

        if not self.api_keys:
            raise ValueError("No GEMINI_KEYS found in environment.")

        # Index to track round-robin rotation
        self.index = 0

        # Lock for thread-safe key switching
        self.lock = threading.Lock()

        # Track cooldown timestamps per key
        self.cooldowns = {key: 0 for key in self.api_keys}

    def get_next_client(self):
        """
        Returns a Gemini client using next available key.
        Skips keys currently in cooldown.
        """


        with self.lock:
            current_time = time.time()

            # Try each key once
            for _ in range(len(self.api_keys)):
                key = self.api_keys[self.index]
                self.index = (self.index + 1) % len(self.api_keys)

                # If key is not in cooldown
                if self.cooldowns[key] <= current_time:
                    return genai.Client(api_key=key)

            # If all keys are in cooldown
            raise Exception("All Gemini API keys are in cooldown.")

    def mark_cooldown(self, key, seconds=60):
        """
        Mark a key unavailable for a period of time.
        Default cooldown = 2 minutes.
        """
    
        self.cooldowns[key] = time.time() + seconds


# Global shared instance
gemini_manager = GeminiManager()