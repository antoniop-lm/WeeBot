#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""\
This script define Anime Watch Party Handler Telegram Bot callback handlers

:method menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE): NoReturn
"""

__author__ = "Antônio Mazzarolo and Matheus Soares"
__credits__ = ["Antônio Mazzarolo", "Matheus Soares"]
__version__ = "1.1.0"
__maintainer__ = "Antônio Mazzarolo"
__email__ = "aplmazzarolo@gmail.com"

import weebot.settings
import logging
from telegram import Update
from telegram.ext import ContextTypes
from weebot.telegram.handlers import handler, handle_list, handle_track
from weebot.utils import conversationHandler

async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Asynchronous method.

    Handle Anime Watch Party Handler Telegram Bot menus callback.
    
    :param update: Telegram's incoming update
    :param context: Telegram's context
    """
    # logging.info('Conversation: %s',weebot.settings.conversations)
    # logging.info('conversationPagination: %s',weebot.settings.conversationPagination)
    # logging.info('conversationFuzzyStr: %s',weebot.settings.conversationFuzzyStr)
    # Get data
    chat_id, user_id, message_id = str(update.effective_chat.id), str(update.callback_query.from_user.id), str(update.callback_query.message.message_id)
    option, conversations = update.callback_query.data, weebot.settings.conversations
    commandsToIgnore, result = ['Substracker'], 'Success'

    # Check if the conversation is being tracked
    if not (message_id in conversations):
        await update.callback_query.answer('This message expired. 😰 Could you please send /options again? 🥺')
        return
    # Check if is the same user that started the conversation
    if ((conversations.get(message_id).get('Value') != (chat_id+user_id)) 
        and not [i for i in commandsToIgnore if i in option]):
        await update.callback_query.answer('Bondo is helping other person, please make your own request or I will be confused 😵')
        return
    
    # Update last time this conversation got a follow up
    conversationHandler('conversation', True, (chat_id+user_id), chat_id, message_id, user_id)

    # Handle options
    match option:
        case str(x) if 'List' in x:
            await handle_list(update, context)
        case str(x) if 'Update' in x:
            await handler(update, context, 'Update')
        case str(x) if 'Track' in x:
            await handle_track(update, context)
        case str(x) if 'Untrack' in x:
            await handler(update, context, 'Untrack')
        case str(x) if 'Subscribe' in x:
            await handler(update, context, 'Subscribe')
        case str(x) if 'Unsubscribe' in x:
            await handler(update, context, 'Unsubscribe')
        case str(x) if 'Ping' in x:
            await handler(update, context, 'Ping')
        case _:
            result = 'Error'
            conversationHandler('conversation', False, message_id=message_id)
    
    await update.callback_query.answer(result)
