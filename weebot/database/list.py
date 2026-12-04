#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""\
This script define Anime Watch Party Handler Telegram Bot list operations

:method is_pin_enabled(chat_id: str = None): bool
:method is_pin_enabled(chat_id: str = None): int
:method update_pin(chat_id: str = None, pin: bool = False): NoReturn
:method update_message(chat_id: str = None, message_id: str = None): NoReturn
"""

__author__ = "Antônio Mazzarolo and Matheus Soares"
__credits__ = ["Antônio Mazzarolo", "Matheus Soares"]
__version__ = "1.0.0"
__maintainer__ = "Antônio Mazzarolo"
__email__ = "aplmazzarolo@gmail.com"

from weebot import PIN_LIST_FILE
import logging, json

def is_pin_enabled(chat_id: str = None):
    """
    Check if chat have the pin option enabled.
    
    :param chat_id: Telegram's chat id
    :return bool: True if enabled, False otherwise
    """
    # Iterate over list of chats and check if pin is enabled
    with open(PIN_LIST_FILE, "a+") as file:
        file.seek(0)
        content = file.read()

    return next((chat[chat_id]["pin"] for chat in json.loads(content or "[]") if chat_id in chat), False)

def get_message(chat_id: str = None):
    """
    Get chat pinned message
    
    :param chat_id: Telegram's chat id
    :return str: Message_id if a pinned message exists, None otherwise
    """
    # Iterate over list of chats and check if pin is enabled
    with open(PIN_LIST_FILE, "a+") as file:
        file.seek(0)
        content = file.read()

    return next((chat[chat_id]["message"] for chat in json.loads(content or "[]") if chat_id in chat), None)

def update_pin(chat_id: str = None, pin: bool = False):
    """
    Update chat pin option.
    
    :param chat_id: Telegram's chat id
    :param pin: Pin option
    """
    # Iterate over list of chats and update pin option
    with open(PIN_LIST_FILE, "r+") as file:
        data = json.loads(file.read() or "[]")
        chat = next((c for c in data if chat_id in c), None)
        
        if chat:
            chat[chat_id]["pin"] = pin
        else:
            data.append({chat_id: {"pin": pin, "message": None}})

        file.seek(0)
        file.write(json.dumps(data) + "\n")
        file.truncate()

def update_message(chat_id: str = None, message_id: int = None):
    """
    Update chat message id.
    
    :param chat_id: Telegram's chat id
    :param message_id: Telegram's message id
    """
    # Iterate over list of chats and update message option
    with open(PIN_LIST_FILE, "r+") as file:
        data = json.loads(file.read() or "[]")
        chat = next((c for c in data if chat_id in c), None)

        if chat: chat[chat_id]["message"] = message_id

        file.seek(0)
        file.write(json.dumps(data) + "\n")
        file.truncate()