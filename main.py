#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""\
This script start Anime Watch Party Handler Telegram Bot

:method __next_15min_interval(): Datetime.Datetime
:method __handleSavedConversations(ContextTypes.DEFAULT_TYPE): NoReturn
:method __handleEpisodesUpdates(ContextTypes.DEFAULT_TYPE): NoReturn
:method __error(update: Update, context: ContextTypes.DEFAULT_TYPE): NoReturn

Usage: main.py
"""

__author__ = "Antônio Mazzarolo and Matheus Soares"
__credits__ = ["Antônio Mazzarolo", "Matheus Soares"]
__version__ = "1.2.1"
__maintainer__ = "Antônio Mazzarolo"
__email__ = "aplmazzarolo@gmail.com"

from weebot import EPISODE_CHECK_DELAY, DELETE_DELAY, CONVERSATION_CHECK_DELAY
from weebot import CONVERSATION_FILE, CONVERSATION_FUZZY_STR_FILE, CONVERSATION_PAGINATION_FILE
import weebot.settings
import logging, pickle, datetime
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler, JobQueue
from weebot.database.update import update_all_shows
from weebot.telegram.callbacks import menu_callback
from weebot.telegram.commands import command_handler, options_command, list_command
from weebot.telegram.handlers import handle_message
from weebot.utils import botHandler

def __next_15min_interval():
    """
    Generate starting time of JobQueue
    
    :return datetime.datetime: Time to start
    """
    now = datetime.datetime.now()
    minutes = now.minute + now.second / 60 + now.microsecond / 60_000_000
    next_block = (int(minutes // 15) + 1) * 15
    base = now.replace(minute=0, second=0, microsecond=0)
    return base + datetime.timedelta(minutes=next_block+1)

async def __handleSavedConversations(context: ContextTypes.DEFAULT_TYPE):
    """Asynchronous method.

    Expire and save conversation handlers.
    Run as thread.

    :param context: Telegram's context
    """
    now, listToDelete, deleteDelay = datetime.datetime.now(), [], datetime.timedelta(minutes=DELETE_DELAY)
    conversations, conversationPagination, conversationFuzzyStr = weebot.settings.conversations, weebot.settings.conversationPagination, weebot.settings.conversationFuzzyStr
    for option in conversations:
        if conversations.get(option).get('Timestamp') + deleteDelay < now:
            if conversations.get(option).get('chat_id') != None:
                try: await botHandler(context, 'edit', conversations.get(option).get('chat_id'), 'This message expired. 😰', message_id=option)
                except Exception as e: logging.info('Message %s do not exists anymore. Error: %s', option, str(e))
            listToDelete.append(option)

    for option in listToDelete:
        conversations.pop(option)

    listToDelete = []
    for option in conversationPagination:
        if conversationPagination.get(option).get('Timestamp') + deleteDelay < now:
            listToDelete.append(option)

    for option in listToDelete:
        conversationPagination.pop(option)

    listToDelete = []
    for option in conversationFuzzyStr:
        if conversationFuzzyStr.get(option).get('Timestamp') + deleteDelay < now:
            listToDelete.append(option)

    for option in listToDelete:
        conversationFuzzyStr.pop(option)
    
    with open(CONVERSATION_FILE, 'wb') as f:
        pickle.dump(conversations, f)
    with open(CONVERSATION_PAGINATION_FILE, 'wb') as f:
        pickle.dump(conversationPagination, f)
    with open(CONVERSATION_FUZZY_STR_FILE, 'wb') as f:
        pickle.dump(conversationFuzzyStr, f)

async def __handleEpisodesUpdates(context: ContextTypes.DEFAULT_TYPE):
    """Asynchronous method.

    Send information about new show episodes released for each telegram chat and show.
    Run as thread.

    :param context: Telegram's context
    """
    pingList = update_all_shows()
    for ping in pingList:
        for chat in ping.keys():
            for show in ping[chat]:
                await botHandler(context, 'send', chat, show)

async def __error(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Asynchronous method.

    Log telegram execution errors.
    
    :param update: Telegram's incoming update
    :param context: Telegram's context
    """
    logging.info(f'Update ({update}) caused error {context.error}')

# Main
if __name__ == '__main__':
    # Initialize variables
    weebot.settings.init()
    logger = logging.getLogger(__name__)
    logging.basicConfig(
        format='%(asctime)s [%(levelname)s] %(message)s', level=logging.INFO
    )
    logging.info('Starting bot...')
    app = Application.builder().token(weebot.settings.TOKEN).build()
    firstRun = __next_15min_interval()

    # Commands
    app.add_handler(CommandHandler('start', options_command))
    app.add_handler(CommandHandler('options', options_command))
    app.add_handler(CommandHandler('list', list_command))
    app.add_handler(CommandHandler('help', command_handler))
    app.add_handler(CommandHandler('ping', command_handler))
    app.add_handler(CommandHandler('subscribe', command_handler))
    app.add_handler(CommandHandler('unsubscribe', command_handler))
    app.add_handler(CommandHandler('untrack', command_handler))
    app.add_handler(CommandHandler('seen', command_handler))
    app.add_handler(CommandHandler('update', command_handler))
    app.add_handler(CommandHandler('pin', command_handler))
    app.add_handler(CommandHandler('catch', command_handler))

    # Messages
    app.add_handler(MessageHandler(filters.TEXT, handle_message))

    # Errors
    app.add_error_handler(__error)

    # Callback
    app.add_handler(CallbackQueryHandler(menu_callback))

    # Update file and expire conversations
    conversationBackup_job_queue: JobQueue = app.job_queue
    converstationJob = conversationBackup_job_queue.run_repeating(__handleSavedConversations, CONVERSATION_CHECK_DELAY, first=firstRun)

    # Send new episodes updates
    episodeUpdate_job_queue: JobQueue = app.job_queue
    episodeJob = episodeUpdate_job_queue.run_repeating(__handleEpisodesUpdates, EPISODE_CHECK_DELAY, first=firstRun)

    # Polls the bot
    logging.info('Polling...')
    app.run_polling(poll_interval=3, close_loop=False)
    logging.info(converstationJob.next_t)
    logging.info(episodeJob.next_t)
