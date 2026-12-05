#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""\
This script define utility methods for Anime Watch Party Handler Telegram Bot

:method createMenu(text: str): tuple[list, str]
:method createPagination(showList: dict, text: str, size: int, pageNumber: int, operation: str): tuple[list, str]
:method conversationHandler(operation: str, update: bool, value: any = None, chat_id: str = None, message_id: str = None, user_id: str = None): NoReturn
:method optionHandler(operation: str, update: Update, context: ContextTypes.DEFAULT_TYPE, baseText: str, confirmationText: str, successfulText: str): NoReturn
:method calcRatio(shows: str, search_term: str): float
:method orderByScore(e: object): Any
:method orderByName(e: object): Any
:method use_regex(input_text: str): (Match[str] | None)
:method multiple_use_regex(list: object): bool
"""

__author__ = "Antônio Mazzarolo and Matheus Soares"
__credits__ = ["Antônio Mazzarolo", "Matheus Soares"]
__version__ = "2.0.0"
__maintainer__ = "Antônio Mazzarolo"
__email__ = "aplmazzarolo@gmail.com"

from weebot import ANIMEURL, MAX_LINE_SIZE, MESSAGE_TIMEOUT, DISTANCE
import weebot.settings
import logging, re, datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from Levenshtein import ratio, jaro, jaro_winkler, distance

def createMenu(text: str):
    """
    Create default Anime Watch Party Handler menu.

    :param text: Telegram message text to change
    :return buttons: List of telegram message buttons
    :return text: Telegram message text
    """
    # Set menu data
    text += 'What should I sniff for you? 👃'
    buttons, row = [], []

    # Iterate over menu options and set option details
    for option in weebot.settings.menu:
        if len(row) == 2:
            buttons.append(row)
            row = []
        row.append(InlineKeyboardButton(weebot.settings.menu.get(option)+' '+option, callback_data=option))
    buttons.append(row)

    return buttons, text

def createPagination(showList: dict, text: str, size: int, pageNumber: int, operation: str):
    """
    Create pagination menu for Anime Watch Party Handler.

    :param showList: Dict containing show list
    :param text: Telegram message text
    :param size: Records per page for pagination
    :param pageNumber: Current page for pagination
    :param operation: Selected menu option
    :return buttons: List of telegram message buttons
    :return text: Telegram message text
    """
    showListSize, buttons, row, count = len(showList), [], [], 0

    # Check if show list exists
    if showListSize > 0:
        # Iterate over show list, set show details and create pagination when necessary
        for page in weebot.settings.pagination:
            if count >= MAX_LINE_SIZE:
                count = 0
                buttons.append(row)
                row = []
            if str(page) == 'prev':
                if pageNumber > 1:
                    row.append(InlineKeyboardButton(weebot.settings.pagination.get(page), callback_data=page+' '+operation))
                    text += '\nClick on ◀ to see the previous page.\n'
                continue
            if str(page) == 'next':
                if pageNumber < size:
                    row.append(InlineKeyboardButton(weebot.settings.pagination.get(page), callback_data=page+' '+operation))
                    text += '\nClick on ▶ to see the next page.\n'
                continue
            if int(page) < showListSize:
                row.append(InlineKeyboardButton(weebot.settings.pagination.get(page), callback_data=str(list(showList)[int(page)])+' '+operation))
                text += weebot.settings.pagination.get(page)+': <a href="'+ANIMEURL+str(list(showList)[int(page)])+'/">'+list(showList.values())[int(page)]+'</a>\n'
            count += 1
        buttons.append(row)
    else:
        text = 'I couldn\'t find any show for this option. 😭'
    
    # Set back to option menu
    back = [InlineKeyboardButton('🔙', callback_data='back '+operation)]
    buttons.append(back)
    text += '\nClick on 🔙 to return to the options.\n\n'
    
    return buttons, text

def conversationHandler(operation: str, update: bool, value: any = None, chat_id: str = None, message_id: str = None, user_id: str = None):
    """
    Update conversations based on operation

    :param operation: Conversation type
    :param update: Update file or delete key
    :param value: Information value
    :param chat_id: Telegram's chat id
    :param message_id: Telegram's message id
    :param user_id: Telegram's user id
    """
    conversation = {
        "Value": value,
        "Timestamp": datetime.datetime.now(),
        "Message": message_id,
        "chat_id": chat_id,
        "user_id": user_id
    }

    match operation:
        case 'conversation':
            if not message_id: return
            if update:
                weebot.settings.conversations.update({message_id: conversation})
            else:
                return
        case 'pagination':
            if not message_id: return
            if update:
                weebot.settings.conversationPagination.update({message_id: conversation})
            else:
                weebot.settings.conversationPagination.pop(message_id)
        case 'fuzzy':
            if not chat_id or not user_id: return
            if update:
                weebot.settings.conversationFuzzyStr.update({(chat_id+user_id): conversation})
            else:
                weebot.settings.conversationFuzzyStr.pop((chat_id+user_id))
        case _:
            return 

async def optionHandler(operation: str, update: Update, context: ContextTypes.DEFAULT_TYPE, baseText: str, confirmationText: str, successfulText: str):
    """Asynchronous method.
    Handle menu option selection for Anime Watch Party Handler.

    :param operation: Selected menu option
    :param update: Telegram's incoming update
    :param context: Telegram's context
    :param baseText: Telegram message base text
    :param confirmationText: Telegram message confirmation text
    :param successfulText: Telegram message successful text
    """
    # Get data
    callback_query, isCallback = update.callback_query, (update.callback_query != None)
    message_id, optionClicked, origin = (callback_query.message.message_id, callback_query.data, callback_query.from_user) if isCallback else ('', '', update.message.from_user)
    chat_id, user_id, username = update.effective_chat.id, str(origin.id), str(origin.username)
    conversations, conversationPagination = weebot.settings.conversations, weebot.settings.conversationPagination
    buttons, row, text = [], [], baseText
    pageNumber = (conversationPagination.get(str(message_id)).get('Value') 
                  if str(message_id) in conversationPagination 
                  else 1)
    operation = operation if operation else optionClicked.split()[-1]

    # Update page number based on option
    match optionClicked:
        case str(x) if 'next' in x:
            pageNumber += 1
        case str(x) if 'prev' in x:
            pageNumber -= 1

    # Get show list based on operation
    match operation:
        case 'Subscribe':
            from weebot.database.subscribe import retrieve_subscribable_show_list
            showList, size = retrieve_subscribable_show_list(str(chat_id), user_id, pageNumber)
        case 'Unsubscribe':
            from weebot.database.subscribe import retrieve_unsubscribable_show_list
            showList, size = retrieve_unsubscribable_show_list(str(chat_id), user_id, pageNumber)
        case 'Ping':
            from weebot.database.ping import retrieve_pingable_show_list
            showList, size = retrieve_pingable_show_list(str(chat_id), pageNumber)
        case 'Update':
            from weebot.database.update import retrieve_updatable_show_list
            showList, size = retrieve_updatable_show_list(str(chat_id), pageNumber)
        case _:
            from weebot.database.track import retrieve_show_list
            showList, size = retrieve_show_list(str(chat_id), pageNumber)

    # Choose what to do
    match optionClicked:
        case str(x) if 'next' in x:
            logging.info(pageNumber)
        case str(x) if 'prev' in x:
            logging.info(pageNumber)
        case str(x) if (m := re.fullmatch(rf"(\S+) {re.escape(operation)}", x)):
            index = m.group(1)
            text = (confirmationText+showList.get(index)+'?')
            
            # Confirmation menu
            for option in weebot.settings.confirmation:
                row.append(InlineKeyboardButton(weebot.settings.confirmation.get(option), callback_data=option+' '+index+' '+operation))
            buttons.append(row)

            # Update message
            await botHandler(context, 'edit', chat_id, text, reply_markup=InlineKeyboardMarkup(buttons), message_id=message_id)
            return
        case str(x) if 'yes' in x:
            index, text, isPing = x.split()[1], '', False
            
            # Insert match case to call backend
            match operation:
                case 'Subscribe':
                    from weebot.database.subscribe import subscribe_show
                    updated, showName = subscribe_show(index, str(chat_id), user_id, username)
                    text = ('@'+username+successfulText+showName+'! 😍') if updated else ('@'+username+' is already subscribed to '+showName+'! 😅')
                case 'Unsubscribe':
                    from weebot.database.subscribe import unsubscribe_show
                    updated, showName = unsubscribe_show(index, str(chat_id), user_id)
                    text = ('@'+username+successfulText+showName+'!') if updated else 'Something went wrong 😰, please try again! 🙏'
                case 'Untrack':
                    from weebot.database.track import untrack_show
                    updated, showName = untrack_show(index, str(chat_id))
                    text = (successfulText+showName+'!') if updated else 'Something went wrong 😰, please try again! 🙏'
                    if updated:
                        from weebot.telegram.commands import list_command
                        await list_command(update,context)
                case 'Ping':
                    from weebot.database.ping import ping_show
                    usernames, showName = ping_show(index, str(chat_id))
                    isPing, text = (True, (' '.join(usernames)+successfulText+showName+'!')) if (len(usernames) != 0) else (False, 'Something went wrong 😰, please try again! 🙏')
                case 'Update':
                    text += successfulText
                    conversationHandler('fuzzy', True, (operation+' '+index), str(chat_id), str(message_id), user_id)
            
            # Update message
            if isPing:
                await botHandler(context, 'delete', chat_id, message_id=message_id)
                await botHandler(context, 'send', chat_id, text)
            else:
                await botHandler(context, 'edit', chat_id, text, message_id=message_id)
            
            # Clear conversation handlers
            if str(message_id) in conversationPagination:
                conversationHandler('pagination', False, message_id=str(message_id))
            if str(message_id) in conversations:
                conversationHandler('conversation', False, message_id=str(message_id))
            return
        case _:
            # Clear conversation handlers
            if str(message_id) in conversationPagination and 'no' not in optionClicked:
                conversationHandler('pagination', False, message_id=str(message_id))
                
            # Return one screen
            if 'back' in optionClicked:
                buttons, text = createMenu('')
                await botHandler(context, 'edit', chat_id, text, reply_markup=InlineKeyboardMarkup(buttons), message_id=message_id)
                return

    # Create menu, update conversation handlers and message
    buttons, text = createPagination(showList, text, size, pageNumber, operation)
    conversationHandler('pagination', True, pageNumber, message_id=str(message_id))

    if isCallback:
        await botHandler(context, 'edit', chat_id, text, 'HTML', InlineKeyboardMarkup(buttons), message_id)
    else:
        created_message = await botHandler(context, 'send', chat_id, text, 'HTML', InlineKeyboardMarkup(buttons))
        conversationHandler('conversation', True, (str(chat_id)+user_id), str(chat_id), str(created_message.message_id), user_id)

async def botHandler(context: ContextTypes.DEFAULT_TYPE, operation: str, chat_id: int, text: str = None, parse_mode: str = None, reply_markup: str = None, message_id: str = None):
    """Asynchronous method.
    Handle menu option selection for Anime Watch Party Handler.

    :param context: Telegram's context
    :param operation: Bot operation
    :param chat_id: Telegram's chat id
    :param text: Text to send
    :param parse_mode: Telegram's parse mode
    :param reply_markup: Telegram's reply markup
    :param message_id: Telegram's message id to edit
    :return message_id: Published Telegram's message id
    """
    match operation:
        case 'send':
            if not text: return
            new_message_id = await context.bot.send_message(chat_id=chat_id,
                                                            text=text,
                                                            parse_mode=parse_mode,
                                                            reply_markup=reply_markup,
                                                            disable_web_page_preview=True,
                                                            read_timeout=MESSAGE_TIMEOUT,
                                                            write_timeout=MESSAGE_TIMEOUT,
                                                            connect_timeout=MESSAGE_TIMEOUT,
                                                            pool_timeout=MESSAGE_TIMEOUT)
        case 'edit':
            if not message_id or not text: return
            new_message_id = await context.bot.edit_message_text(chat_id=chat_id,
                                                                 message_id=message_id,
                                                                 text=text,
                                                                 reply_markup=reply_markup,
                                                                 parse_mode=parse_mode,
                                                                 disable_web_page_preview=True,
                                                                 read_timeout=MESSAGE_TIMEOUT,
                                                                 write_timeout=MESSAGE_TIMEOUT,
                                                                 connect_timeout=MESSAGE_TIMEOUT,
                                                                 pool_timeout=MESSAGE_TIMEOUT)
        case 'delete':
            if not message_id: return
            new_message_id = (message_id 
                              if await context.bot.delete_message(chat_id=chat_id,
                                                                  message_id=message_id,
                                                                  read_timeout=MESSAGE_TIMEOUT,
                                                                  write_timeout=MESSAGE_TIMEOUT,
                                                                  connect_timeout=MESSAGE_TIMEOUT,
                                                                  pool_timeout=MESSAGE_TIMEOUT) 
                              else None)
        case 'pin':
            if not message_id: return
            new_message_id = (message_id 
                              if await context.bot.pin_chat_message(chat_id=chat_id,
                                                                    message_id=message_id,
                                                                    disable_notification=True)
                              else None)
        case 'unpin':
            if not message_id: return
            new_message_id = (message_id 
                              if await context.bot.unpin_chat_message(chat_id=chat_id,
                                                                      message_id=message_id)
                              else None)
        case _:
            return

    return new_message_id

def calcRatio(show: str, search_term: str):
    """
    Calculate search term score based on show name.

    :param show: Show name
    :param search_term: Show name searched
    :return finalRatio: Score value between strings
    """
    # Get ratio for each algorithm
    ratioValue = ratio(show.lower(), search_term.lower())
    jaroValue = jaro(show.lower(), search_term.lower())
    jaroWinklerValue = jaro_winkler(show.lower(), search_term.lower())

    # Get mean of those ratios
    meanRatio = (ratioValue + jaroValue + jaroWinklerValue)/3

    # Add weight if it is a substring or have a close distance
    substring = 1 if ((show in search_term) or (search_term in show) or distance(show, search_term) < DISTANCE) else 0

    # Set final ratio
    finalRatio = meanRatio + substring

    return finalRatio

def orderByScore(e: object):
    """
    Select list key as score to help sort.

    :param e: List to select key
    :return e["score"]: Key to sort
    """
    return e["score"]

def orderByName(e: object):
    """
    Select list key as preferred name to help sort.

    :param e: List to select key
    :return e["namePreferred"]: Key to sort
    """
    return e["namePreferred"]

def use_regex(input_text: str):
    """
    Check if string is a number by regex.

    :param input_text: Input text to check
    :return pattern.match(input_text): None if is not a number, Match str otherwise
    """
    pattern = re.compile(r"^[0-9]+$", re.IGNORECASE)
    return pattern.match(input_text)

def multiple_use_regex(list: object):
    """
    Check if all string in list are numbers.

    :param list: List to check
    :return bool: False if any is not a number, True otherwise
    """
    for text in list:
        if not use_regex(text):
            return False
    return True