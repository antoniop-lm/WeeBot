#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""\
This script define Anime Watch Party Handler Telegram Bot menu option handlers

:method handler(update: Update, context: ContextTypes.DEFAULT_TYPE, command: str = None): NoReturn
:method handle_list(update: Update, context: ContextTypes.DEFAULT_TYPE): NoReturn
:method handle_track(update: Update, context: ContextTypes.DEFAULT_TYPE): NoReturn
:method handle_response(text: str, update: Update, context: ContextTypes.DEFAULT_TYPE): NoReturn
:method handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE): NoReturn
"""

__author__ = "Antônio Mazzarolo and Matheus Soares"
__credits__ = ["Antônio Mazzarolo", "Matheus Soares"]
__version__ = "2.0.0"
__maintainer__ = "Antônio Mazzarolo"
__email__ = "aplmazzarolo@gmail.com"

from weebot import ANIMEURL, TVSHOWURL
import weebot.settings
from weebot.utils import use_regex, createMenu, optionHandler, botHandler, conversationHandler
import logging, re
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

async def handler(update: Update, context: ContextTypes.DEFAULT_TYPE, command: str = None):
    """Asynchronous method.

    Handle Anime Watch Party Handler Telegram Bot Update, Untrack, Subscribe, Unsubscribe and Ping option.
    
    :param update: Telegram's incoming update
    :param context: Telegram's context
    :param command: Command to get data
    """
    text = next(item[command] for item in weebot.settings.handlerText if command in item)
    await optionHandler(command, update, context, text['baseText'], text['confirmationText'], text['successfulText'])

async def handle_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Asynchronous method.

    Handle Anime Watch Party Handler Telegram Bot List option.
    
    :param update: Telegram's incoming update
    :param context: Telegram's context
    """
    # Get data
    chat_id, message_id, optionClicked = update.effective_chat.id, update.callback_query.message.message_id, update.callback_query.data
    pageNumber = (weebot.settings.conversationPagination.get(str(message_id)).get('Value') 
                  if str(message_id) in weebot.settings.conversationPagination 
                  else 1)
    buttons, row, text = [], [], 'These are the shows being tracked:\n'

    # Choose what to do
    match optionClicked:
        # Update page number based on option
        case str(x) if 'next' in x: pageNumber += 1
        case str(x) if 'prev' in x: pageNumber -= 1
        case _: 
            # Remove conversation pagination handler
            if str(message_id) in weebot.settings.conversationPagination: conversationHandler('pagination', False, message_id=str(message_id))

            # Return one screen
            if 'back' in optionClicked:
                buttons, text = createMenu('')
                await botHandler(context, 'edit', chat_id, text, reply_markup=InlineKeyboardMarkup(buttons), message_id=message_id)
                return

    # Get show list and set message
    from weebot.database.track import retrieve_show_list_detail
    showList, showListSize, size, indexInformation = retrieve_show_list_detail(str(chat_id), pageNumber)
    text += indexInformation

    # Create menu
    for page in weebot.settings.pagination:
        if str(page) == 'prev':
            if pageNumber > 1:
                row.append(InlineKeyboardButton(weebot.settings.pagination.get(page), callback_data=page+' List'))
                text += '\nClick on ◀ to see the previous page.\n'
            continue
        if str(page) == 'next':
            if pageNumber < size:
                row.append(InlineKeyboardButton(weebot.settings.pagination.get(page), callback_data=page+' List'))
                text += '\nClick on ▶ to see the next page.\n'
            continue
        if int(page) < showListSize:
            text += str(list(showList)[int(page)])+': '+list(showList.values())[int(page)]+'\n'

    # Set back to option menu
    buttons.append(row)
    back = [InlineKeyboardButton('🔙', callback_data='back List')]
    buttons.append(back)
    text += '\nClick on 🔙 to return to the options.\n\n'

    # Update last time this conversation got a follow up
    conversationHandler('pagination', True, pageNumber, message_id=str(message_id))
    await botHandler(context, 'edit', chat_id, text, 'HTML', InlineKeyboardMarkup(buttons), message_id)

async def handle_track(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Asynchronous method.

    Handle Anime Watch Party Handler Telegram Bot Track option.
    
    :param update: Telegram's incoming update
    :param context: Telegram's context
    """
    # Get data
    chat_id, user_id, username = update.effective_chat.id, str(update.callback_query.from_user.id), str(update.callback_query.from_user.username)
    message_id, optionClicked, row, buttons = update.callback_query.message.message_id, update.callback_query.data, [], []
    text = 'Which type of show you want to track:\n\n'

    # Choose what to do
    match optionClicked:
        case str(x) if 'Substracker' in x:
            index = x.split()[1]
            from weebot.database.subscribe import subscribe_show
            updated, showName = subscribe_show(index, str(chat_id), user_id, username)
            text = ('@'+username+' successfully subscribed to '+showName+'! 😍') if updated else ('@'+username+' is already subscribed to '+showName+'! 😅')
            await botHandler(context, 'send', chat_id, text)
            return
        case str(x) if (m := re.fullmatch(r"(anime|tvshow) Track", x)):
            type = m.group(1)
            text = 'Please, send me the '+type+' name you want to track:\n\n'
            
            await botHandler(context, 'edit', chat_id, text, message_id=message_id)
            conversationHandler('fuzzy', True, type+' Track', str(chat_id), str(message_id), user_id)
            return
        case str(x) if (m := re.fullmatch(r"(.+) (anime|tvshow) Track", x)):
            # Get data
            index = m.group(1)
            anime = (True if m.group(2) == 'anime' else False)
            from weebot.database.track import track_show, check_if_tracked
            is_tracked, found = check_if_tracked(str(chat_id), anime, index)[:2]

            if (not is_tracked):
                found = track_show(index, str(chat_id), anime)

                # Send message
                text, buttons = ('Successfully tracked '+found[0]["namePreferred"]+'!'), []
                subscribe = [InlineKeyboardButton(weebot.settings.menu.get('Subscribe')+' Subscribe', callback_data=('Substracker '+index+' Track'))]
                buttons.append(subscribe)

                await botHandler(context, 'edit', chat_id, text, reply_markup=InlineKeyboardMarkup(buttons), message_id=message_id)
                from weebot.telegram.commands import list_command
                await list_command(update,context)
            else:
                text = (found["namePreferred"] + ' is already being tracked!\nI will ping you when new episodes are released! 😋')
                await botHandler(context, 'edit', chat_id, text, message_id=message_id)
            
            # Remove conversation fuzzy handler
            conversationHandler('fuzzy', False, chat_id=str(chat_id), user_id=user_id)
            return
        case _:
            # Return one screen
            if not('no' in optionClicked) and str(message_id) in weebot.settings.conversations:
                conversationHandler('conversation', False, message_id=str(message_id))

    # Check show type menu
    for option in weebot.settings.showType:
        row.append(InlineKeyboardButton(weebot.settings.showType.get(option), callback_data=option+' Track'))
    buttons.append(row)
    await botHandler(context, 'edit', chat_id, text, reply_markup=InlineKeyboardMarkup(buttons), message_id=message_id)

async def handle_response(text: str, update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Asynchronous method.

    Handle Anime Watch Party Handler Telegram Bot user input.
    
    :param text: User's message
    :param update: Telegram's incoming update
    :param context: Telegram's context
    """
    chat_id, user_id = update.effective_chat.id, update.message.from_user.id

    # Process message
    processed: str = text.lower()
    response = 'Can you throw me the ⚾ again? I didn\'t find it. 😔'
    conversationFuzzyStrValueId, updated, conversationFuzzyStr = (str(chat_id)+str(user_id)), False, weebot.settings.conversationFuzzyStr
        
    # Handle message
    if conversationFuzzyStrValueId in conversationFuzzyStr:
        # Set data
        showList, buttons, row = {}, [], []
        currentFuzzyStr = conversationFuzzyStr.get(conversationFuzzyStrValueId).get('Value')

        # Choose what to do
        if 'Track' in currentFuzzyStr:
            anime, url = ((True,ANIMEURL) if currentFuzzyStr.split()[0] == 'anime' else (False, TVSHOWURL))
            type = currentFuzzyStr.split()[0]
            # Check if show is already tracked
            from weebot.database.track import check_if_tracked
            is_tracked, found = check_if_tracked(str(chat_id), anime, search_term=processed)[:2]

            # Track
            if(not is_tracked):
                # Set response
                response = ('I couldn\'t find any show with that name. 😭\nPlease, click on ❌ and try to send me another name!\n' if (len(found) == 0) 
                            else 'I found these Shows. 😋 Is it any of these? 🤔\n\n')
                for show in found: showList.update({show["id"]: show["namePreferred"]})

                # Create menu
                count = 0
                for show in showList:
                    row.append(InlineKeyboardButton(weebot.settings.pagination.get(str(count)), callback_data=show+' '+type+' Track'))
                    response += weebot.settings.pagination.get(str(count))+': <a href="'+url+show+'/">'+showList.get(show)+'</a>\n'
                    count += 1
                buttons.append(row)
                no = [InlineKeyboardButton('❌', callback_data='no Track')]
                buttons.append(no)

                # Send message
                created_message =  await botHandler(context, 'send', chat_id, response, 'HTML', InlineKeyboardMarkup(buttons))
                # Update last time this conversation got a follow up
                conversationHandler('conversation', True, (str(chat_id)+str(user_id)), str(chat_id), str(created_message.message_id), str(user_id))
            # Ignore
            else:
                response = (found["namePreferred"] + ' is already being tracked!\nI will ping you when new episodes are released! 😋')
                # Send message
                await botHandler(context, 'send', chat_id, response)
                conversationHandler('fuzzy', False, chat_id=str(chat_id), user_id=str(user_id))
            return
        elif 'Update' in currentFuzzyStr:
            # Check if is a valid episode
            if use_regex(processed):
                # Get data
                index = str(currentFuzzyStr).replace('Update ','')
                from weebot.database.update import update_show
                updated, showName, showEpisodes = update_show(index, str(chat_id), int(processed))

                # Set response
                response = showName+' has only '+str(showEpisodes)+' episodes. Please send me a lower number!'
                if showEpisodes == 0: response = (showName+' is not being tracked by you!')
                if updated: response = ('Successfully updated '+showName+'! Episode '+processed+' of '+str(showEpisodes)+'.')
                
                # Remove conversation fuzzy handler
                conversationHandler('fuzzy', False, chat_id=str(chat_id), user_id=str(user_id))
            else:
                response = 'That\'s not a valid episode! 😰 Please send me only the episode number.'

    # Set basic responses
    else:
        if 'hello' in processed: response = 'Haaai! 😁'
        if 'how are you' in processed: response = 'Better now! 🥰'
    
    # Send message
    await botHandler(context, 'send', chat_id, response)
    if updated:
        from weebot.telegram.commands import list_command
        await list_command(update,context)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Asynchronous method.

    Handle user input based on context.
    
    :param update: Telegram's incoming update
    :param context: Telegram's context
    """
    # Get data
    chat_id, user_id = update.effective_chat.id, update.message.from_user.id
    message_id = update.message.reply_to_message.message_id if update.message.reply_to_message else ''
    is_bot = update.message.reply_to_message.from_user.is_bot if update.message.reply_to_message else False
    message_type, text = str(update.message.chat.type), str(update.message.text)
    conversationFuzzyStr = weebot.settings.conversationFuzzyStr
    if ((update.message != None) and (update.message.edit_date != None)): return

    # Message was sent in a group
    if 'group' in message_type:
        # Check if a conversation fuzzy str related to the message replied is in progress, otherwise ignore
        conversationFuzzyStrValueId = (str(chat_id)+str(user_id))
        if conversationFuzzyStrValueId in conversationFuzzyStr:
            if ((conversationFuzzyStr.get(conversationFuzzyStrValueId).get("Message") != str(message_id))
                and not(is_bot)):
                return
        else: return
        
        # Remove bot username from message if needed
        new_text: str = text.replace(weebot.settings.BOT_USERNAME,'').strip() if (weebot.settings.BOT_USERNAME in text) else text
        await handle_response(new_text, update, context)
    # Message was sent in a private conversation
    else:
        await handle_response(text, update, context)
