#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""\
This script define Anime Watch Party Handler Telegram Bot ping operations

:method retrieve_pingable_show_list(chat_id: str, pageNumber: int = 1): tuple[dict, int]
:method ping_show(id: int = None, chat_id: str = None): tuple[list, str]
:method ping_multiples_shows(indexList: object, chat_id: str): tuple[list, list, list]
:method who_to_ping(old: object, new: object): list
"""

__author__ = "Antônio Mazzarolo and Matheus Soares"
__credits__ = ["Antônio Mazzarolo", "Matheus Soares"]
__version__ = "2.0.0"
__maintainer__ = "Antônio Mazzarolo"
__email__ = "aplmazzarolo@gmail.com"

from weebot import TRACKED_LIST_FILE, PAGE_SIZE
import logging, json, math

def retrieve_pingable_show_list(chat_id: str, pageNumber: int = 1):
    """
    Retrieve pingable shows based on pagination and chat id.
    
    :param chat_id: Telegram's chat id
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
        if chat_id in watchlist and len(watchlist[chat_id]["party"]) > 0
    })

    # Set pagination information and split show list accordingly
    totalSize = math.ceil(len(showList)/PAGE_SIZE)
    if totalSize > 1:
        listSlice = slice((pageNumber-1)*PAGE_SIZE,pageNumber*PAGE_SIZE)
        showList = dict(list(showList.items())[listSlice])

    return showList, totalSize

def ping_show(id: int = None, chat_id: str = None):
    """
    Retrieve usernames to ping based on show id and chat id.
    
    :param id: Show id
    :param chat_id: Telegram's chat id
    :return usernames: List of usernames to ping
    :return showName: Show name
    """
    # Set data
    data, showName, usernames = [], '', []

    # Iterate over list of tracked shows and check if it is tracked by the context provided
    with open(TRACKED_LIST_FILE, "r") as file:
        data = json.loads(file.read() or "[]")

    show = next((s for s in data if s["id"] == id), None)
    if show:
        showName = show["namePreferred"]
        watchlist = next((w for w in show["watchlist"] if chat_id in w), None)
        if watchlist: usernames.extend(next(iter(user.values())) for user in watchlist[chat_id]["party"])

    return usernames, showName

def ping_multiples_shows(indexList: object, chat_id: str):
    """
    Retrieve usernames to ping based on list of show index and chat id.
    
    :param indexList: List of show index
    :param chat_id: Telegram's chat id
    :return usernames: List of usernames to ping
    :return shows: List of pingable shows
    :return showsUnsubscribed: List of unpingable shows
    """
    # Set data
    count, usernames, shows, showsUnsubscribed = 0, [], [], []

    # Iterate over list of tracked shows and check if it is tracked by the context provided
    with open(TRACKED_LIST_FILE, "r") as file:
        data = json.loads(file.read() or "[]")

        for show in data:
            for watchlist in show["watchlist"]:
                if chat_id not in watchlist:
                    continue

                if str(count) in indexList:
                    name = show["namePreferred"]
                    party = watchlist[chat_id]["party"]

                    if name not in shows and name not in showsUnsubscribed:
                        (shows if party else showsUnsubscribed).append(name)

                    for user in party:
                        username = next(iter(user.values()))
                        if username not in usernames:
                            usernames.append(username)

                count += 1
                break

    return usernames, shows, showsUnsubscribed

def who_to_ping(old: object, new: object):
    """
    Retrieve list of chat id to ping when there is a new show episode based on new and old show metadata.
    
    :param old: Old show metadata
    :param new: New show metadata
    :return pingList: List of usernames to chat ids to ping
    """
    # Set Data
    pingList = []

    # Retrieve list of contexts to receive new episode updates
    if old["nextAiringEpisode"] is not None and (
        new["nextAiringEpisode"] is None
        or old["nextAiringEpisode"]["episode"] != new["nextAiringEpisode"]["episode"]
        or new["nextAiringEpisode"]["timeUntilAiring"] < 0
    ):
        pingList.extend(next(iter(watchlist)) for watchlist in old["watchlist"])

    return pingList
