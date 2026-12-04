#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""\
This script define global variables for Anime Watch Party Handler Telegram Bot

:method init(): NoReturn
"""

__author__ = "Antônio Mazzarolo and Matheus Soares"
__credits__ = ["Antônio Mazzarolo", "Matheus Soares"]
__version__ = "1.1.0"
__maintainer__ = "Antônio Mazzarolo"
__email__ = "aplmazzarolo@gmail.com"

import pickle, json
from typing import Final
from weebot import CONVERSATION_FILE, CONVERSATION_FUZZY_STR_FILE, CONVERSATION_PAGINATION_FILE

def init():
    """
    Set all global variables for Anime Watch Party Handler Telegram Bot.
    """
    global TOKEN, BOT_USERNAME
    global conversations, conversationPagination, conversationFuzzyStr
    global menu, help, pagination, confirmation, showType, handlerText

    # Configuration
    creds = json.load(open('credentials.json'))
    TOKEN = creds['TELEGRAM_TOKEN']
    BOT_USERNAME = creds['BOT_USERNAME']

    # Files
    with open(CONVERSATION_FILE, 'rb') as f:
        conversations = pickle.load(f)
    with open(CONVERSATION_PAGINATION_FILE, 'rb') as f:
        conversationPagination = pickle.load(f)
    with open(CONVERSATION_FUZZY_STR_FILE, 'rb') as f:
        conversationFuzzyStr = pickle.load(f)

    # Menu
    menu = {
        "List": "📃",
        "Update": "🔄",
        "Track": "✅",
        "Untrack": "❌",
        "Subscribe": "🔼",
        "Unsubscribe" : "🔽",
        "Ping": "🚨"
    }
    help = {
        "List": "List all current shows being watched and their progress",
        "Update": "Set which was the last episode watched for an show",
        "Track" : "Choose an show to track new episodes",
        "Untrack": "Stop show new episodes updates",
        "Subscribe": "Subscribe to receive updates when a watch party is happening",
        "Unsubscribe" : "Unsubscribe to stop receiving show pings",
        "Ping": "Ping all subscribed persons to an show",
    }
    pagination = {
        "0": "0️⃣",
        "1": "1️⃣",
        "2": "2️⃣",
        "3": "3️⃣",
        "4": "4️⃣",
        "5": "5️⃣",
        "6": "6️⃣",
        "7": "7️⃣",
        "prev": "◀",
        "next": "▶"
    }
    confirmation = {
        "yes": "👍",
        "no": "👎"
    }
    showType = {
        "anime": "🥷",
        "tvshow": "📺"
    }
    handlerText = [
        {
            "Update" : {
                "baseText" : "Which Show you want to update:\n\n",
                "confirmationText" : "Are you sure you want to update ",
                "successfulText" : "Please send me only the episode number."
            }
        },
        {
            "Untrack" : {
                "baseText" : "Which Show you want to untrack:\n\n",
                "confirmationText" : "Are you sure you want to untrack ",
                "successfulText" : "Successfully untracked "
            }
        },
        {
            "Subscribe" : {
                "baseText" : "Which Show you want to subscribe:\n\n",
                "confirmationText" : "Are you sure you want to subscribe to ",
                "successfulText" : " successfully subscribed to "
            }
        },
        {
            "Unsubscribe" : {
                "baseText" : "Which Show you want to unsubscribe:\n\n",
                "confirmationText" : "Are you sure you want to unsubscribe from ",
                "successfulText" : " successfully unsubscribed from "
            }
        },
        {
            "Ping" : {
                "baseText" : "Which Show you want to ping:\n\n",
                "confirmationText" : "Are you sure you want to ping viewers from ",
                "successfulText" : " let\'s watch "
            }
        }
    ]