#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""\
This script define Anime Watch Party Handler Telegram Bot track and untrack operations

:method check_if_tracked(chat_id: str, anime: bool, id: str = "-1", search_term: str = None): tuple[bool, list, str]
:method track_show(id: str, chat_id: str, anime: bool): list
:method untrack_show(id: str, chat_id: str): tuple[bool, str]
:method untrack_multiple_shows(indexList: object, chat_id: str): tuple[bool, list]
:method retrieve_show_list(chat_id: str, pageNumber: int = 1): tuple[dict, int]
:method retrieve_show_list_detail(chat_id: str, pageNumber: int = 1, usePagination: bool = True): tuple[dict, int, int, str]
:method __format_episode(show: dict, watchlist: dict, chat_id: str): str
"""

__author__ = "Antônio Mazzarolo and Matheus Soares"
__credits__ = ["Antônio Mazzarolo", "Matheus Soares"]
__version__ = "2.0.0"
__maintainer__ = "Antônio Mazzarolo"
__email__ = "aplmazzarolo@gmail.com"

from weebot import TRACKED_LIST_FILE, PAGE_SIZE
import logging, json, math
from datetime import datetime

def check_if_tracked(chat_id: str, anime: bool, id: str = "-1", search_term: str = None):
    """
    Check if show is already tracked based on chat id and show id or search term.
    
    :param id: Show id
    :param search_term: Show name searched
    :param chat_id: Telegram's chat id
    :return is_tracked: True if is tracked, False otherwise
    :return found: Found Show metadata
    :return msg: Result message
    """
    found, msg, is_tracked = [], "", False

    # Iterate over list of tracked shows and check if it is tracked by the context provided
    with open(TRACKED_LIST_FILE, "a+") as file:
        file.seek(0)
        data = json.loads(file.read() or "[]")

    show = next((s for s in data if s["id"] == id), None)
    is_tracked = bool(show and any(chat_id in w for w in show["watchlist"]))
    found = show if is_tracked else None

    # Set response
    if not is_tracked:
        if (anime):
            from weebot.integrations.anilist import search_anime
            found = search_anime(int(id), search_term)
        else:
            from weebot.integrations.tvshowlist import search_tvshow
            found = search_tvshow(id, search_term)
        msg = "Found {} results.".format(len(found))
    else:
        msg = "This show is already tracked."
    
    return is_tracked, found, msg

def track_show(id: str, chat_id: str, anime: bool):
    """
    Track show based on show id and chat id.
    
    :param id: Show id
    :param chat_id: Telegram's chat id
    :return found: Show tracked
    """
    from weebot.integrations.anilist import search_anime
    from weebot.integrations.tvshowlist import search_tvshow
    found, data = (search_anime(int(id)) if anime else search_tvshow(id)), []

    # Iterate over list of tracked shows and check if it is tracked by the context provided
    with open(TRACKED_LIST_FILE, "r+") as file:
        data = json.loads(file.read() or "[]")

        new_show = found[0]
        show = next((s for s in data if s["id"] == new_show["id"]), None)

        if show:
            show["watchlist"].append({chat_id: {"episode": 0, "party": []}})
        else:
            new_show["watchlist"] = [{chat_id: {"episode": 0, "party": []}}]
            data.append(new_show)

        from weebot.utils import orderByName
        data.sort(key=orderByName)
        file.seek(0)
        file.write(json.dumps(data) + '\n')
        file.truncate()

    return found

def untrack_show(id: str, chat_id: str):
    """
    Untrack show based on show id and chat id.
    
    :param id: Show id
    :param chat_id: Telegram's chat id
    :return updated: True if successfully untracked, False otherwise
    :return showName: Show name
    """
    # Set data
    data, showName, updated = [], '', False

    # Iterate over list of tracked shows and check if it is tracked by the context provided
    with open(TRACKED_LIST_FILE, "r+") as file:
        data = json.loads(file.read() or "[]")

        show = next((s for s in data if s["id"] == id), None)
        if show:
            showName = show["namePreferred"]
            newWatchlist = [w for w in show["watchlist"] if chat_id not in w]
            updated = len(newWatchlist) < len(show["watchlist"])
            show["watchlist"] = newWatchlist

            # Remove show from file if no one is tracking
            if not newWatchlist: data = [s for s in data if s["id"] != id]

        # Update file
        if updated:
            file.seek(0)
            file.write(json.dumps(data) + '\n')
            file.truncate()

    return updated, showName

def untrack_multiple_shows(indexList: object, chat_id: str):
    """
    Untrack multiple shows based on list of shows index and chat id.
    
    :param indexList: List of show index
    :param chat_id: Telegram's chat id
    :return updated: True if successfully updated, False otherwise
    :return shows: List of untracked show names
    """
    data, shows, updated, count = [], [], False, 0

    # Iterate over list of tracked shows and check if it is tracked by the context provided
    with open(TRACKED_LIST_FILE, "r+") as file:
        data = json.loads(file.read() or "[]")

        newData = []
        for show in data:
            newWatchlist = []
            for watchlist in show["watchlist"]:
                if chat_id not in watchlist:
                    newWatchlist.append(watchlist)
                    continue
                if str(count) in indexList:
                    if show["namePreferred"] not in shows:
                        shows.append(show["namePreferred"])
                    updated = True
                else:
                    newWatchlist.append(watchlist)

                count += 1

            # Keep the show only if someone still tracks it
            if newWatchlist:
                show["watchlist"] = newWatchlist
                newData.append(show)

        data = newData
        # Update file
        if updated:
            file.seek(0)
            file.write(json.dumps(data) + '\n')
            file.truncate()

    return updated, shows

def retrieve_show_list(chat_id: str, pageNumber: int = 1):
    """
    Retrieve tracked shows based on pagination and chat id.
    
    :param chat_id: Telegram's chat id
    :param pageNumber: Current page for pagination
    :return showList: List of shows
    :return totalSize: Total amount of shows
    """
    showList = {}

    # Iterate over list of tracked shows and check if it is tracked by the context provided
    with open(TRACKED_LIST_FILE, "r") as file: data = json.loads(file.read() or "[]")

    showList.update({
        show["id"]: show["namePreferred"]
        for show in data
        for watchlist in show["watchlist"]
        if chat_id in watchlist
    })

    # Set pagination information and split show list accordingly
    totalSize = math.ceil(len(showList) / PAGE_SIZE)
    if totalSize > 1:
        start = (pageNumber - 1) * PAGE_SIZE
        showList = dict(list(showList.items())[start:start + PAGE_SIZE])

    return showList, totalSize

def retrieve_show_list_detail(chat_id: str, pageNumber: int = 1, usePagination: bool = True):
    """
    Retrieve tracked shows with more details based on chat id and w/wo pagination.
    
    :param chat_id: Telegram's chat id
    :param pageNumber: Current page for pagination
    :param usePagination: Ignore or Apply pagination
    :return showList: List of shows
    :return len(showList): Amount of shows on list
    :return totalSize: Total amount of shows
    :return indexInformation: Index information of shows
    """
    showList = {}

    # Iterate over list of tracked shows and check if it is tracked by the context provided
    with open(TRACKED_LIST_FILE, "r") as file: data = json.loads(file.read() or "[]")

    showList.update({
        f'<a href="{show["url"]}/">{show["namePreferred"]}</a>': '\n' + __format_episode(show, watchlist, chat_id)
        for show in data
        for watchlist in show["watchlist"]
        if chat_id in watchlist
    })

    # Set pagination information and split show list accordingly
    totalSize = math.ceil(len(showList) / PAGE_SIZE) if usePagination else len(showList)
    indexInformation = f"Index {(pageNumber - 1) * PAGE_SIZE}-{pageNumber * PAGE_SIZE - 1}\n\n"
    if usePagination and totalSize > 1:
        start = (pageNumber - 1) * PAGE_SIZE
        showList = dict(list(showList.items())[start:start + PAGE_SIZE])

    return showList, len(showList), totalSize, indexInformation

def __format_episode(show: dict, watchlist: dict, chat_id: str):
    """
    Format provided show episode
    
    :param show: Show to format
    :param watchlist: Current watchlist data
    :param chat_id: Telegram's chat id
    :return episode: Formated episode
    """
    next_ep = show["nextAiringEpisode"]
    total = show["episodes"] if show["episodes"] is not None else (next_ep["episode"] if next_ep is not None else None)

    episode = f"{watchlist[chat_id]['episode']}/{total} episodes" if str(total) != 'None' else 'TBA'
    if next_ep is not None:
        airing = datetime.strftime(datetime.fromtimestamp(next_ep["airingAt"]), '%d/%m/%Y, %H:%M')
        episode += f" - episode {next_ep['episode']}: {airing}"
    return episode