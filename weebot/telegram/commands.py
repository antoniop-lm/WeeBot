#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""\
This script define Anime Watch Party Handler Telegram Bot command handlers

:method command_handler(update: Update, context: ContextTypes.DEFAULT_TYPE): NoReturn
:method options_command(update: Update, context: ContextTypes.DEFAULT_TYPE): NoReturn
:method list_command(update: Update, context: ContextTypes.DEFAULT_TYPE): NoReturn
:method __help_command(): tuple[str, str]
:method __catch_command(): tuple[str, str]
:method __pin_command(chat_id: str = None): tuple[str, str]
:method __ping_command(chat_id: str = None, args: dict = None): tuple[str, str]
:method __untrack_command(chat_id: str = None, args: dict = None): tuple[str, bool, str]
:method __seen_command(chat_id: str = None, args: dict = None): tuple[str, bool, str]
:method __update_command(chat_id: str = None, args: dict = None): tuple[str, bool, str]
:method __subscribe_command(chat_id: str = None, user_id: str = None, username: str = None, args: dict = None): tuple[str, str]
:method __unsubscribe_command(chat_id: str = None, user_id: str = None, username: str = None, args: dict = None): tuple[str, str]
"""

__author__ = "Antônio Mazzarolo and Matheus Soares"
__credits__ = ["Antônio Mazzarolo", "Matheus Soares"]
__version__ = "2.0.0"
__maintainer__ = "Antônio Mazzarolo"
__email__ = "aplmazzarolo@gmail.com"

import weebot.settings
from weebot.utils import createMenu, multiple_use_regex, use_regex, botHandler, conversationHandler
import logging
from telegram import Update, InlineKeyboardMarkup
from telegram.ext import ContextTypes

async def command_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Asynchronous method.
    
    Handle Anime Watch Party Handler Telegram Bot commands.
    
    :param update: Telegram's incoming update
    :param context: Telegram's context
    """
    message = update.callback_query.message if update.callback_query != None else update.message
    chat_id, user_id, username = update.effective_chat.id, str(message.from_user.id), str(message.from_user.username)
    command = message.text.split()[0].removeprefix('/').split('@')[0]
    updated, delimiter = False, (':' if command == 'update' else ';')
    args = context.args[0].split(delimiter) if len(context.args) > 0 else []
    bad_arguments = False if (command in ['help', 'catch', 'pin']) else ((len(args) == 0) or not multiple_use_regex(args))
    if bad_arguments:
        from weebot.telegram.handlers import handler
        await handler(update, context, 'Update' if command == 'seen' else command.capitalize())
    else:
        # Route commands
        match command:
            case 'help':
                parse_mode, text = __help_command()
            case 'catch':
                parse_mode, text = __catch_command()
            case 'pin':
                parse_mode, text = __pin_command(str(chat_id))
            case 'ping':
                parse_mode, text = __ping_command(str(chat_id), args)
            case 'untrack':
                parse_mode, updated, text = __untrack_command(str(chat_id), args)
            case 'seen':
                parse_mode, updated, text = __seen_command(str(chat_id), args)    
            case 'update':
                parse_mode, updated, text = __update_command(str(chat_id), args)
            case 'subscribe':
                parse_mode, text = __subscribe_command(str(chat_id), user_id, username, args)
            case 'unsubscribe':
                parse_mode, text = __unsubscribe_command(str(chat_id), user_id, username, args)
            case _:
                return
        
        # Send message
        await botHandler(context, 'send', chat_id, text, parse_mode)
        # Update list
        if updated: await list_command(update,context)

async def options_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Asynchronous method.

    Handle Anime Watch Party Handler Telegram Bot /options command.
    
    :param update: Telegram's incoming update
    :param context: Telegram's context
    """
    message = update.callback_query.message if update.callback_query != None else update.message
    # Get data
    chat_id, user_id = update.effective_chat.id, str(message.from_user.id)

    # Command context
    text = 'Hello! 🐶 Bondo likes you! 🥰 Hope we have fun! 😊\n' if 'start' in message.text else ''

    # Create menu
    buttons, text = createMenu(text)

    # Send message
    created_message = await botHandler(context, 'send', chat_id, text, reply_markup=InlineKeyboardMarkup(buttons))
    
    # Create conversation handler
    conversationHandler('conversation', True, (str(chat_id)+user_id), str(chat_id), str(created_message.message_id), user_id)

async def list_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Asynchronous method.

    Handle Anime Watch Party Handler Telegram Bot /list command.
    
    :param update: Telegram's incoming update
    :param context: Telegram's context
    """
    message = update.callback_query.message if update.callback_query != None else update.message
    chat_id = update.effective_chat.id

    # Get list
    from weebot.database.track import retrieve_show_list_detail
    showList = retrieve_show_list_detail(str(chat_id), usePagination=False)[0]

    # Command context
    text, count = 'No Show is being tracked at the moment.', 0
    if len(showList) > 0:
        text = 'These are the Shows being tracked:\n\n'
        for show in showList:
            text += str(count)+': '+show+' '+showList[show][1:]+'\n'
            count += 1

    # Send message
    new_message = await botHandler(context, 'send', chat_id, text, 'HTML')

    # Pin if needed
    from weebot.database.list import is_pin_enabled
    if is_pin_enabled(str(chat_id)):
        if 'group' in str(message.chat.type):
            admins = await context.bot.get_chat_administrators(chat_id=chat_id)
            not_admin = not any(admin.user.username in weebot.settings.BOT_USERNAME for admin in admins)
            if not_admin:
                await botHandler(context, 'send', chat_id, 'Bondo can\'t pin messages in this chat 😭. Please make Bondo admin or deactivate /pin 🥹.', 'HTML')
                return
        from weebot.database.list import get_message, update_message
        # Unpin old
        unpin_message_id = get_message(str(chat_id))
        if unpin_message_id: await botHandler(context, 'unpin', chat_id, message_id=unpin_message_id)
        # Pin new
        await botHandler(context, 'pin', chat_id, message_id=new_message.message_id)
        update_message(str(chat_id),new_message.message_id)

def __help_command():
    """
    Handle Anime Watch Party Handler Telegram Bot /help command.
    
    :return parse_mode: Telegram's parse mode
    :return text: Text to send in response to help
    """
    # Command context
    # return ''.join(f"*__{option}:__* {weebot.settings.help[option]}\n\n" for option in weebot.settings.help)
    return 'MarkdownV2', ''.join(f"*__{option}:__* {value}\n\n" for option, value in weebot.settings.help.items())

def __catch_command():
    """
    Handle Anime Watch Party Handler Telegram Bot /catch command.
    
    :return parse_mode: Telegram's parse mode
    :return text: Text to send in response to catch
    """
    return None, 'WOOF WOOF! Here is the ⚾️! I\'m having a good time with you 🥰!'

def __pin_command(chat_id: str = None):
    """
    Handle Anime Watch Party Handler Telegram Bot /pin command.
    
    :param chat_id: Telegram's chat id
    :return parse_mode: Telegram's parse mode
    :return text: Text to send based on pin status
    """
    from weebot.database.list import is_pin_enabled, update_pin
    pin = not(is_pin_enabled(chat_id))
    update_pin(chat_id, pin)

    return None, '📌 enabled! ✅' if pin else '📌 disabled! 🚫'

def __ping_command(chat_id: str = None, args: dict = None):
    """
    Handle Anime Watch Party Handler Telegram Bot /ping command.
    
    :param chat_id: Telegram's chat id
    :param args: List of show index
    :return parse_mode: Telegram's parse mode
    :return text: Text to send based on result
    """
    # Get list of people to ping
    from weebot.database.ping import ping_multiples_shows
    usernames, shows, showsUnsubscribed = ping_multiples_shows(args, chat_id)

    return None, (' '.join(usernames)+' let\'s watch '+', '.join(shows)+'!' if len(usernames) > 0 
                  else 'No friend watching '+', '.join(showsUnsubscribed)+'. Please try again! 🙏')

def __untrack_command(chat_id: str = None, args: dict = None):
    """
    Handle Anime Watch Party Handler Telegram Bot /untrack command.
    
    :param chat_id: Telegram's chat id
    :param args: List of show index
    :return parse_mode: Telegram's parse mode
    :return updated: Update status
    :return text: Text to send based on result
    """
    # Get subscriptions
    from weebot.database.track import untrack_multiple_shows
    updated, shows = untrack_multiple_shows(args, chat_id)

    return None, updated, ('Successfully untracked '+', '.join(shows)+'!' if updated else 'Something went wrong 😰, please try again! 🙏')

def __seen_command(chat_id: str = None, args: dict = None):
    """
    Handle Anime Watch Party Handler Telegram Bot /seen command.
    
    :param chat_id: Telegram's chat id
    :param args: List of show index
    :return parse_mode: Telegram's parse mode
    :return updated: Update status
    :return text: Text to send based on update status
    """
    # Get list of people to update
    from weebot.database.update import update_multiple_shows
    updated, shows = update_multiple_shows(indexList=args, chat_id=chat_id)[:2]

    return None, updated, ('Successfully updated '+', '.join(shows)+'!' if updated else 'Something went wrong 😰, please try again! 🙏')

def __update_command(chat_id: str = None, args: dict = None):
    """
    Handle Anime Watch Party Handler Telegram Bot /update command.
    
    :param chat_id: Telegram's chat id
    :param args: List of show index
    :return parse_mode: Telegram's parse mode
    :return updated: Update status
    :return text: Text to send based on result
    """
    # Get data
    show_id = args[0]
    episode = args[1]
    updated = False
    if use_regex(episode):
        # Get list of people to update
        from weebot.database.update import update_multiple_shows
        updated, shows, showEpisodes = update_multiple_shows([show_id], chat_id, int(episode))
        # Set response
        text = shows[0]+' has only '+str(showEpisodes)+' episodes. Please send me a lower number!'
        if showEpisodes == 0:
            text = shows[0]+' is not being tracked by you!'
        if updated:
            text = 'Successfully updated '+shows[0]+'! Episode '+episode+' of '+str(showEpisodes)+'.'
    else:
        text = 'That\'s not a valid episode! 😰 Please send me only the episode number.'

    return None, updated, text

def __subscribe_command(chat_id: str = None, user_id: str = None, username: str = None, args: dict = None):
    """
    Handle Anime Watch Party Handler Telegram Bot /subscribe command.
    
    :param chat_id: Telegram's chat id
    :param user_id: Telegram's user id
    :param username: Telegram's username
    :param args: List of show index
    :return parse_mode: Telegram's parse mode
    :return text: Text to send based on result
    """
    # Get subscriptions
    from weebot.database.subscribe import subscribe_multiple_shows
    updated, shows, failedShows = subscribe_multiple_shows(args, chat_id, user_id, username)

    # Command context
    text = ''
    if len(failedShows) > 0:
        text += '@'+username+' is already subscribed to '+', '.join(failedShows)+'! 😅'
    if updated:
        text += '\n@'+username+' successfully subscribed to '+', '.join(shows)+'!'
    if not updated and len(failedShows) == 0:
        text = 'Something went wrong 😰, please try again! 🙏'

    return None, text

def __unsubscribe_command(chat_id: str = None, user_id: str = None, username: str = None, args: dict = None):
    """
    Handle Anime Watch Party Handler Telegram Bot /unsubscribe command.
    
    :param chat_id: Telegram's chat id
    :param user_id: Telegram's user id
    :param username: Telegram's username
    :param args: List of show index
    :return parse_mode: Telegram's parse mode
    :return text: Text to send based on result
    """
    # Get subscriptions
    from weebot.database.subscribe import unsubscribe_multiple_shows
    updated, shows, failedShows = unsubscribe_multiple_shows(args, chat_id, user_id)

    # Command context
    text = ''
    if len(failedShows) > 0:
        text += '@'+username+' is not subscribed to '+', '.join(failedShows)+'! 😅'
    if updated:
        text += '\n@'+username+' successfully unsubscribed to '+', '.join(shows)+'!'
    if not updated and len(failedShows) == 0:
        text = 'Something went wrong 😰, please try again! 🙏'
    
    return None, text