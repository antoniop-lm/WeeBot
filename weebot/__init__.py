from . import integrations, database, telegram
import os
URL_ANILIST = "https://graphql.anilist.co"
URL_TVMAZE = "https://api.tvmaze.com"
ANIMEURL = "https://anilist.co/anime/"
TVSHOWURL = "https://www.imdb.com/title/"
SCORE_TRESHOLD = 0.7
TVSCORE_TRESHOLD = 0.5
TRACKED_LIST_FILE = os.path.join('.','data','tracked_list.json')
PIN_LIST_FILE = os.path.join('.','data','pin_list.json')
CONVERSATION_FILE = os.path.join('.','data','conversations.pkl')
CONVERSATION_PAGINATION_FILE = os.path.join('.','data','conversationPagination.pkl')
CONVERSATION_FUZZY_STR_FILE = os.path.join('.','data','conversationFuzzyStr.pkl')
PAGE_SIZE = 8
RETURN_SIZE = 5
DISTANCE = 5
MAX_LINE_SIZE = 8
CONVERSATION_CHECK_DELAY = 60
DELETE_DELAY = 30
EPISODE_CHECK_DELAY = 900
MESSAGE_TIMEOUT = 30
MEDIA_STATUS = {
    "FINISHED"          : "FINISHED",
    "RELEASING"         : "RELEASING",
    "NOT_YET_RELEASED"  : "NOT_YET_RELEASED",
    "CANCELLED"         : "CANCELLED",
    "HIATUS"            : "HIATUS",
    "ENDED"             : "ENDED",
    "RUNNING"           : "RUNNING"
}
MEDIA_FORMAT = {
    "TV"        : "TV",
    "TV_SHORT"  : "TV_SHORT",
    "MOVIE"     : "MOVIE",
    "SPECIAL"   : "SPECIAL",
    "OVA"       : "OVA",
    "ONA"       : "ONA",
    "MUSIC"     : "MUSIC",
    "MANGA"     : "MANGA",
    "NOVEL"     : "NOVEL",
    "ONE_SHOT"  : "ONE_SHOT"
}
MEDIA_TYPE = {
    "ANIME"     : "ANIME",
    "MANGA"     : "MANGA"
}
ANILIST_QUERY = """
    query ($searchTerm: String, $id: Int, $perPage: Int) {
        Page(page:1, perPage: $perPage) {
            pageInfo {
                total
                perPage
                currentPage
                lastPage
                hasNextPage
            }
            media(search: $searchTerm, id: $id, type: ANIME) {
                id
                title {
                    english
                    romaji
                    native
                    userPreferred
                }
                description
                status
                startDate {
                    year
                    month
                    day
                }
                format
                episodes
                nextAiringEpisode {
                    id
                    episode
                    airingAt
                    timeUntilAiring
                }
                airingSchedule {
                    nodes {
                        id
                        episode
                        airingAt
                        timeUntilAiring
                    }
                    pageInfo {
                        total
                        perPage
                        currentPage
                        lastPage
                        hasNextPage
                    }
                }
                externalLinks {
                    site
                    url
                }
            }
        }
    }
"""