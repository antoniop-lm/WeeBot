#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""\
This script define Anime Watch Party Handler Telegram Bot update operations

:method update_show(id: str, chat_id: str, episode: int): tuple[bool, str, int]
:method update_multiple_shows(indexList: object, chat_id: str, episode: int = None): tuple[bool, list]
:method retrieve_updatable_show_list(chat_id: str, pageNumber: int = 1): tuple[dict, int]
:method update_all_shows(): list
:method __get_show_episodes(show: dict): int
"""

__author__ = "Antônio Mazzarolo and Matheus Soares"
__credits__ = ["Antônio Mazzarolo", "Matheus Soares"]
__version__ = "2.0.0"
__maintainer__ = "Antônio Mazzarolo"
__email__ = "aplmazzarolo@gmail.com"

from weebot import TRACKED_LIST_FILE, PAGE_SIZE, MEDIA_STATUS
import logging, json, math, time

def update_show(id: str, chat_id: str, episode: int):
    """
    Update show based on show id and chat id.
    
    :param id: Show id
    :param chat_id: Telegram's chat id
    :param episode: Show episode new value
    :return updated: True if is tracked, False otherwise
    :return showName: Show name
    :return showEpisodes: Show amount of episodes
    """
    data, showName, updated, showEpisodes = [], '', False, 0

    # Iterate over list of tracked shows and check if it is tracked by the context provided
    with open(TRACKED_LIST_FILE, "r+") as file:
        data = json.loads(file.read() or "[]")

        show = next((s for s in data if s["id"] == id), None)
        if show:
            watchlist, showName = next((w for w in show["watchlist"] if chat_id in w), None), show["namePreferred"]

            if watchlist:
                showEpisodes = (show["episodes"]
                                if show["episodes"] is not None
                                else (show["nextAiringEpisode"]["episode"]
                                    if show["nextAiringEpisode"] is not None
                                    else None))

                # Update episode if context is found and pass validations
                if showEpisodes is not None and showEpisodes > episode >= 0:
                    watchlist[chat_id]["episode"], updated = episode, True

        # Update file
        if updated:
            file.seek(0)
            file.write(json.dumps(data) + '\n')
            file.truncate()

    return updated, showName, showEpisodes

def update_multiple_shows(indexList: object, chat_id: str, episode: int = None):
    """
    Update multiple shows based on list of shows index and chat id.
    
    :param indexList: List of show index
    :param chat_id: Telegram's chat id
    :param episode: Previous episode
    :return updated: True if successfully updated, False otherwise
    :return shows: List of updated show names
    :return showEpisodes: Show # episodes
    """
    data, shows, updated, count, showEpisodes = [], [], False, 0, 0

    # Iterate over list of tracked shows and check if it is tracked by the context provided
    with open(TRACKED_LIST_FILE, "r+") as file:
        data = json.loads(file.read() or "[]")

        for show in data:
            for watchlist in show["watchlist"]:
                if chat_id not in watchlist: continue
                if str(count) in indexList:
                    showEpisodes, name = __get_show_episodes(show), show["namePreferred"]
                    if name not in shows: shows.append(name)

                    oldEpisode = episode if episode is not None else watchlist[chat_id]["episode"] + 1
                    if showEpisodes is not None and showEpisodes > oldEpisode >= 0:
                        watchlist[chat_id]["episode"], updated = oldEpisode, True

                count += 1

        # Update file
        if updated:
            file.seek(0)
            file.write(json.dumps(data) + '\n')
            file.truncate()

    return updated, shows, showEpisodes

def retrieve_updatable_show_list(chat_id: str, pageNumber: int = 1):
    """
    Retrieve updatable shows based on pagination and chat id.
    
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
        if chat_id in watchlist and __get_show_episodes(show) is not None
    })

    # Set pagination information and split show list accordingly
    totalSize = math.ceil(len(showList) / PAGE_SIZE)
    if totalSize > 1:
        start = (pageNumber - 1) * PAGE_SIZE
        showList = dict(list(showList.items())[start:start + PAGE_SIZE])

    return showList, totalSize

def update_all_shows():
    """
    Update all shows if any relevant information is changed.

    :return pingList: List of chat and shows to ping
    """
    data, pingList, showList, now = [], [], [], int(time.time())

    # Iterate over list of tracked shows
    with open(TRACKED_LIST_FILE, "r+") as file:
        data, updated = json.loads(file.read() or "[]"), False
        for show in data: 
            if (show['nextAiringEpisode']['airingAt'] < now if show['nextAiringEpisode'] else False): 
                showList.append({ "id": show['id'], "format": show['format'] })

        # Query for show data on anilist
        for query in showList:
            if (query['format'] != "TV_SHOW"):
                from weebot.integrations.anilist import search_anime
                found = search_anime(int(query['id']))
            else:
                from weebot.integrations.tvshowlist import search_tvshow
                found = search_tvshow(query['id'])
            if not found: continue

            show = next((s for s in data if s["id"] == found[0]["id"]), None)
            if show is None: continue

            # Update information if any is found
            if (show["status"] != found[0]["status"] 
                or (found[0]["status"].upper() == MEDIA_STATUS["RELEASING"] or found[0]["status"].upper() == MEDIA_STATUS["RUNNING"])):
                updated = True
                from weebot.database.ping import who_to_ping
                episodePingList = who_to_ping(show, found[0])

                # Set contexts to receive updates of new episodes
                if episodePingList:
                    text = f'Episode {show["nextAiringEpisode"]["episode"]} of {show["namePreferred"]} is live!'
                    for chat in episodePingList:
                        existing = next((cp for cp in pingList if chat in cp), None)
                        if existing: existing[chat].append(text)
                        else: pingList.append({chat: [text]})

                show["status"] = found[0]["status"]
                show["nextAiringEpisode"] = found[0]["nextAiringEpisode"]
                show["episodes"] = found[0]["episodes"]

        # Update file
        if updated:
            file.seek(0)
            file.write(json.dumps(data) + '\n')
            file.truncate()

    return pingList

def __get_show_episodes(show: dict):
    """
    Retrieve show # of episodes or the next one if still airing
    
    :param show: Show to get # episodes
    :return int: Show # episodes
    """
    if show["episodes"] is not None: return show["episodes"]
    if show["nextAiringEpisode"] is not None: return show["nextAiringEpisode"]["episode"]
    return None