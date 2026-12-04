#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""\
This script define request methods for anilist API

:method __search_by_id(content: dict = None): list
:method __search_by_name(search_term: str = None, content: dict = None): list
:method search_anime(id: int = None, search_term: str = None): list
"""

__author__ = "Antônio Mazzarolo and Matheus Soares"
__credits__ = ["Antônio Mazzarolo", "Matheus Soares"]
__version__ = "1.1.0"
__maintainer__ = "Antônio Mazzarolo"
__email__ = "aplmazzarolo@gmail.com"

from weebot import URL_ANILIST, SCORE_TRESHOLD, ANIMEURL, RETURN_SIZE, ANILIST_QUERY
import logging, requests
from weebot.utils import calcRatio, orderByScore

def __search_by_id(content: dict = None):
    """
    Search anime using anime id
    
    :param content: Content to filter
    :return anime_found: List of animes found based on unique anime by id
    """
    anime_found = []

    # Save only the corresponding Id provided
    for media in content["data"]["Page"]["media"]:
        anime_found.append(
            {
                "name": media["title"]["romaji"], 
                "namePreferred": media["title"]["userPreferred"],
                "score": 1.0, 
                "format": media["format"],
                "status": media["status"],
                "nextAiringEpisode": media["nextAiringEpisode"],
                "id": media["id"],
                "url": ANIMEURL + str(media["id"]),
                "episodes": media["episodes"]
            }
        )

    return anime_found

def __search_by_name(search_term: str = None, content: dict = None):
    """
    Search anime using search_term with fuzzy string.

    :param search_term: Anime name searched
    :param content: Content to filter
    :return anime_found: List of animes found based on score threshold
    """
    anime_found = []

    # Saving the closest match to the provided title
    for media in content["data"]["Page"]["media"]:
        # Calculate ratio
        ratio_english = calcRatio(
            media["title"]["english"].lower() if media["title"]["english"] else "",
            search_term.lower(),
        ) if media["title"]["english"] != None else 0
        ratio_romaji = calcRatio(media["title"]["romaji"].lower(), search_term.lower()) if media["title"]["romaji"] != None else 0
        ratio_native = calcRatio(media["title"]["native"].lower(), search_term.lower()) if media["title"]["native"] != None else 0
        maxRatio = max(ratio_english,ratio_romaji,ratio_native)

        # Save score if ratio is above score threshold
        if maxRatio >= SCORE_TRESHOLD:
            anime_found.append(
                {
                    "name": media["title"]["romaji"],
                    "namePreferred": media["title"]["userPreferred"],
                    "score": maxRatio,
                    "format": media["format"],
                    "status": media["status"],
                    "nextAiringEpisode": media["nextAiringEpisode"],
                    "id": media["id"],
                    "url": ANIMEURL + str(media["id"]),
                    "episodes": media["episodes"]
                }
            )

    return anime_found

def search_anime(id: int = None, search_term: str = None):
    """
    Search anime using either anime id or search_term with fuzzy string.

    :param id: Anime id on anilist
    :param search_term: Anime name searched
    :return finalList: List of animes found based on score threshold or unique anime by id
    """
    if id is None and search_term is None: raise Exception("Missing argument in search. Please provide either ID or Title")
    # Define our query variables and values that will be used in the query request
    variables = ({"id": id, "perPage": 1}) if (search_term is None) else ({"searchTerm": search_term, "perPage": 50})
    query = ANILIST_QUERY
    response = requests.post(URL_ANILIST, json={"query": query, "variables": variables})
    content, finalList, count = response.json(), [], 0
    anime_found = __search_by_name(search_term,content) if search_term else __search_by_id(content)

    # Sort animes by closest match descending and get only the first # animes
    anime_found.sort(key=orderByScore, reverse=True)
    for anime in anime_found:
        if count == RETURN_SIZE: break
        finalList.append(anime)
        count += 1

    return finalList