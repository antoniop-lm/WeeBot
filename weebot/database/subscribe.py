#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""\
This script define Anime Watch Party Handler Telegram Bot subscribe and unsubscribe operations

:method subscribe_show(id: int = None, chat_id: str = None, user_id: str = None, username: str = None): tuple[bool, str]
:method subscribe_multiple_shows(indexList: object, chat_id: str, user_id: str, username: str): tuple[bool, list, list]
:method unsubscribe_show(id: int = None, chat_id: str = None, user_id: str = None): tuple[bool, str]
:method unsubscribe_multiple_shows(indexList: object, chat_id: str, user_id: str): tuple[bool, list, list]
:method retrieve_subscribable_show_list(chat_id: str, user_id: str, pageNumber: int = 1): tuple[dict, int]
:method retrieve_unsubscribable_show_list(chat_id: str, user_id: str, pageNumber: int = 1): tuple[dict, int]
"""

__author__ = "Antônio Mazzarolo and Matheus Soares"
__credits__ = ["Antônio Mazzarolo", "Matheus Soares"]
__version__ = "2.0.0"
__maintainer__ = "Antônio Mazzarolo"
__email__ = "aplmazzarolo@gmail.com"

from weebot import TRACKED_LIST_FILE, PAGE_SIZE
import logging, json, math

def subscribe_show(id: int = None, chat_id: str = None, user_id: str = None, username: str = None):
    """
    Subscribe user to show based on show id, chat id and user id.
    
    :param id: Show id
    :param chat_id: Telegram's chat id
    :param user_id: Telegram's user id
    :param username: Telegram's username
    :return updated: True if successfully updated, False otherwise
    :return showName: Show name
    """
    data, showName, updated = [], '', False

    # Iterate over list of tracked shows and check if it is tracked by the context provided
    with open(TRACKED_LIST_FILE, "r+") as file:
        data = json.loads(file.read() or "[]")

        show = next((s for s in data if s["id"] == id), None)
        if show:
            showName = show["namePreferred"]
            watchlist = next((w for w in show["watchlist"] if chat_id in w), None)

            # Subscribe to show if context is found and not previously subscribed
            if watchlist and not any(user_id in user for user in watchlist[chat_id]["party"]):
                watchlist[chat_id]["party"].append({user_id: '@' + username})
                updated = True

        # Update file
        if updated:
            file.seek(0)
            file.write(json.dumps(data) + '\n')
            file.truncate()

    return updated, showName

def subscribe_multiple_shows(indexList: object, chat_id: str, user_id: str, username: str):
    """
    Subscribe user to multiple shows based on list of shows index, chat id and user id.
    
    :param indexList: List of show index
    :param chat_id: Telegram's chat id
    :param user_id: Telegram's user id
    :param username: Telegram's username
    :return updated: True if successfully updated, False otherwise
    :return shows: List of subscribed show names
    :return failedShows: List of failed show names
    """
    data, shows, failedShows, updated, count = [], [], [], False, 0

    # Iterate over list of tracked shows and check if it is tracked by the context provided
    with open(TRACKED_LIST_FILE, "r+") as file:
        data = json.loads(file.read() or "[]")

        for show in data:
            for watchlist in show["watchlist"]:
                if chat_id not in watchlist: continue
                if str(count) in indexList:
                    name = show["namePreferred"]
                    party = watchlist[chat_id]["party"]

                    if any(user_id in user for user in party):
                        if name not in failedShows: failedShows.append(name)
                    else:
                        party.append({user_id: '@' + username})
                        if name not in shows: shows.append(name)
                        updated = True

                count += 1
                break

        # Update file
        if updated:
            file.seek(0)
            file.write(json.dumps(data) + '\n')
            file.truncate()

    return updated, shows, failedShows

def unsubscribe_show(id: int = None, chat_id: str = None, user_id: str = None):
    """
    Unsubscribe user to show based on show id, chat id and user id.
    
    :param id: Show id
    :param chat_id: Telegram's chat id
    :param user_id: Telegram's user id
    :return updated: True if successfully updated, False otherwise
    :return showName: Show name
    """
    data, showName, updated = [], '', False

    # Iterate over list of tracked shows and check if it is tracked by the context provided
    with open(TRACKED_LIST_FILE, "r+") as file:
        data = json.loads(file.read() or "[]")

        show = next((s for s in data if s["id"] == id), None)
        if show:
            showName = show["namePreferred"]
            watchlist = next((w for w in show["watchlist"] if chat_id in w), None)

            # Unsubscribe from show if context is found and previously subscribed
            if watchlist:
                party = watchlist[chat_id]["party"]
                newParty = [user for user in party if user_id not in user]
                updated = len(newParty) < len(party)

                # Remove party if no one is subscribed
                watchlist[chat_id]["party"] = newParty

        # Update file
        if updated:
            file.seek(0)
            file.write(json.dumps(data) + '\n')
            file.truncate()

    return updated, showName

def unsubscribe_multiple_shows(indexList: object, chat_id: str, user_id: str):
    """
    Unsubscribe user to multiple shows based on list of shows index, chat id and user id.
    
    :param indexList: List of show index
    :param chat_id: Telegram's chat id
    :param user_id: Telegram's user id
    :return updated: True if successfully updated, False otherwise
    :return shows: List of subscribed show names
    :return failedShows: List of failed show names
    """
    data, shows, failedShows, updated, count = [], [], [], False, 0

    # Iterate over list of tracked shows and check if it is tracked by the context provided
    with open(TRACKED_LIST_FILE, "r+") as file:
        data = json.loads(file.read() or "[]")

        for show in data:
            for watchlist in show["watchlist"]:
                if chat_id not in watchlist: continue

                if str(count) in indexList:
                    name = show["namePreferred"]
                    party = watchlist[chat_id]["party"]
                    remaining = [user for user in party if user_id not in user]

                    if len(remaining) < len(party):
                        if name not in shows: shows.append(name)
                        updated = True
                    elif name not in failedShows:
                        failedShows.append(name)

                    watchlist[chat_id]["party"] = remaining

                count += 1
                break

        # Update file
        if updated:
            file.seek(0)
            file.write(json.dumps(data) + '\n')
            file.truncate()

    return updated, shows, failedShows

def retrieve_subscribable_show_list(chat_id: str, user_id: str, pageNumber: int = 1):
    """
    Retrieve subscribable shows based on pagination, chat id and user id.
    
    :param chat_id: Telegram's chat id
    :param user_id: Telegram's user id
    :param pageNumber: Current page for pagination
    :return showList: List of shows
    :return totalSize: Total amount of shows
    """
    # Set data
    showList = {}

    # Iterate over list of tracked shows and check if it is tracked by the context provided
    with open(TRACKED_LIST_FILE, "r") as file:
        data = json.loads(file.read() or "[]")

    showList.update({
        show["id"]: show["namePreferred"]
        for show in data
        for watchlist in show["watchlist"]
        if chat_id in watchlist
        and not any(user_id in user for user in watchlist[chat_id]["party"])
    })

    # Set pagination information and split show list accordingly
    totalSize = math.ceil(len(showList)/PAGE_SIZE)
    if math.ceil(len(showList)/PAGE_SIZE) > 1:
        listSlice = slice((pageNumber-1)*PAGE_SIZE,pageNumber*PAGE_SIZE)
        showList = dict(list(showList.items())[listSlice])

    return showList, totalSize

def retrieve_unsubscribable_show_list(chat_id: str, user_id: str, pageNumber: int = 1):
    """
    Retrieve unsubscribable shows based on pagination, chat id and user id.
    
    :param chat_id: Telegram's chat id
    :param user_id: Telegram's user id
    :param pageNumber: Current page for pagination
    :return showList: List of shows
    :return totalSize: Total amount of shows
    """
    # Set data
    showList = {}

    # Iterate over list of tracked shows and check if it is tracked by the context provided
    with open(TRACKED_LIST_FILE, "r") as file:
        data = json.loads(file.read() or "[]")

    showList.update({
        show["id"]: show["namePreferred"]
        for show in data
        for watchlist in show["watchlist"]
        if chat_id in watchlist
        and any(user_id in user for user in watchlist[chat_id]["party"])
    })

    # Set pagination information and split show list accordingly
    totalSize = math.ceil(len(showList)/PAGE_SIZE)
    if math.ceil(len(showList)/PAGE_SIZE) > 1:
        listSlice = slice((pageNumber-1)*PAGE_SIZE,pageNumber*PAGE_SIZE)
        showList = dict(list(showList.items())[listSlice])

    return showList, totalSize