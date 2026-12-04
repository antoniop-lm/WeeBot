#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""\
This script define request methods for tvmaze API

:method __search_by_id(id: int = None): list
:method __search_by_name(search_term: str = None): list
:method search_tvshow(id: int = None, search_term: str = None): list
"""

__author__ = "Antônio Mazzarolo and Matheus Soares"
__credits__ = ["Antônio Mazzarolo", "Matheus Soares"]
__version__ = "1.0.0"
__maintainer__ = "Antônio Mazzarolo"
__email__ = "aplmazzarolo@gmail.com"

from weebot import URL_TVMAZE, SCORE_TRESHOLD, TVSHOWURL, RETURN_SIZE
import logging, requests
from weebot.utils import orderByScore

def __search_by_id(id: str = None):
    """
    Search show using show id
    
    :param Id: Unique show by id
    :return tvshow_found: List of shows found based on unique show by id
    """
    embeds, tvshow_found = ["nextepisode","episodes"], []
    response = requests.get(f"{URL_TVMAZE}/shows/{id}", params=[("embed[]", e) for e in embeds], timeout=10)
    content = response.json()

    for media in content:
        tvshow_found.append(
            {
                "name": media["name"], 
                "namePreferred": media["name"], 
                "score": 1.0, 
                "format": "TV_SHOW",
                "status": media["status"],
                "nextAiringEpisode": media["_embedded"]["nextepisode"]["airstamp"],
                "id": media["id"],
                "url": TVSHOWURL + str(media["externals"]["imdb"]),
                "episodes": len(media["_embedded"]["episodes"])
            }
        )

    return tvshow_found

def __search_by_name(search_term: str = None):
    """
    Search show using search_term with fuzzy string.

    :param search_term: Show name searched
    :param content: Content to filter
    :return tvshow_found: List of shows found based on score threshold
    """
    embeds, tvshow_found = ["nextepisode","episodes"], []
    params = [("q", search_term)] + [("embed[]", e) for e in embeds]
    response = requests.get(f"{URL_TVMAZE}/search/shows", params=params, timeout=10)
    content = response.json()

    for media in content:
        # Save score if ratio is above score threshold
        if media["score"] >= SCORE_TRESHOLD:
            tvshow_found.append(
                {
                    "name": media["show"]["name"],
                    "namePreferred": media["show"]["name"],
                    "score": media["score"],
                    "format": "TV_SHOW",
                    "status": media["show"]["status"],
                    "nextAiringEpisode": media["show"]["_embedded"]["nextepisode"]["airstamp"] if media["show"]["_embedded"] else "TBD",
                    "id": media["show"]["id"],
                    "url": TVSHOWURL + str(media["show"]["externals"]["imdb"]),
                    "episodes": len(media["show"]["_embedded"]["episodes"]) if media["show"]["_embedded"] else 0
                }
            )

    return tvshow_found

def search_tvshow(id: int = None, search_term: str = None):
    """
    Search tvshow using either imdb id or search_term with fuzzy string.

    :param id: TV Show id on IMDB
    :param search_term: TV Show name searched
    :return finalList: List of TV Shows found based on score threshold or unique TV Show by id
    """
    if id is None and search_term is None: raise Exception("Missing argument in search. Please provide either ID or Title")
    # Set data
    finalList, count, tvshow_found = [], 0, (__search_by_id(id) if (search_term is None) else __search_by_name(search_term))

    # Sort shows by closest match descending and get only the first # shows
    tvshow_found.sort(key=orderByScore, reverse=True)
    for show in tvshow_found:
        if count == RETURN_SIZE: break
        finalList.append(show)
        count += 1

    return finalList