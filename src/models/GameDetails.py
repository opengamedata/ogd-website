import html
import json
from typing import List, Optional

from ogd.common.utils.typing import Map

from models.Publication import Publication

class GameDetails:
    def __init__(self, game_id:str,  name:str,      description:str,
                 thumbnail_path:Optional[str], play_link:Optional[str], source_link:Optional[str],
                 developer_name:Optional[str], developer_link:Optional[str],
                 publications:List[Publication]):
        self._game_id          : str               = game_id
        self._game_name        : str               = name
        self._game_description : str               = description
        self._thumbnail_path   : Optional[str]     = thumbnail_path
        self._play_link        : Optional[str]     = play_link
        self._source_link      : Optional[str]     = source_link
        self._developer_name   : Optional[str]     = developer_name
        self._developer_link   : Optional[str]     = developer_link
        self._publications     : List[Publication] = publications

    @staticmethod
    def FromJson(game_id, json) -> "GameDetails":
        # game object returned from api
        data = json.loads(json)

        return GameDetails.FromDict(game_id, data)

    @staticmethod
    def FromDict(game_id:str, raw_dict:Map) -> "GameDetails":
        if not isinstance(raw_dict, dict):
            print(f"GameDetails was asked to use an object of type {type(raw_dict)} for parsing, with value:\n'{obj}'\nAttempting to load as json")
            obj = json.loads(str(raw_dict))
        # build the array for publications
        publications = []
        for value in raw_dict.get('studies', []):
            publications.append(Publication.FromObj(value))

        return GameDetails(
            game_id=game_id,
            name=raw_dict.get('game_name', "UNRECOGNIZED GAME"),
            description=raw_dict.get('game_description', "N/A"),
            thumbnail_path=raw_dict.get('thumbnail_path'),
            play_link=raw_dict.get('play_link'),
            source_link=raw_dict.get('source_link'),
            developer_name=raw_dict.get('developers', [])[0].get('name'),
            developer_link=raw_dict.get('developers', [])[0].get('link'),
            publications=publications
        )

    # Properties
    @property
    def ID(self) -> str:
        return html.escape(self._game_id, quote=True)
    @ID.setter
    def ID(self, game_id:str):
        self._game_id = game_id

    @property
    def Name(self) -> str:
        """The raw game name, without HTML safety encoding
        """
        return self._game_name
    @property
    def SafeName(self) -> str:
        """An HTML-safe version of the game name
        """
        return html.escape(self._game_name, quote=False)
    @Name.setter
    def Name(self, name:str):
        self._game_name = name

    @property
    def Description(self) -> str:
        """The raw game description, without HTML safety encoding
        """
        return self._game_description
    @property
    def SafeDescription(self) -> str:
        """An HTML-safe version of the game description
        """
        return html.escape(self._game_description, quote=False)
    @Description.setter
    def Description(self, description:str):
        self._game_description = description

    # TODO : determine if we actually want links to have HTML safety parsing.
    # On the one hand, we are getting them from safe source, so should be fine.
    # On the other, we have plans to start getting these details from a self-service microservice.
    # Back on the first hand, links have valid reasons to contain ampersands, maybe there's a link sanitizer we could use instead?
    @property
    def PlayLink(self) -> Optional[str]:
        return html.escape(self._play_link, quote=True) if self._play_link else None
    @PlayLink.setter
    def PlayLink(self, link:str):
        self._play_link = link

    @property
    def SourceLink(self) -> Optional[str]:
        return html.escape(self._source_link, quote=True) if self._source_link else None
    @SourceLink.setter
    def SourceLink(self, link:str):
        self._source_link = link

    @property
    def ThumbPath(self) -> Optional[str]:
        return html.escape(self._thumbnail_path, quote=True) if self._thumbnail_path else self._thumbnail_path
    @ThumbPath.setter
    def ThumbPath(self, path:str):
        self._thumbnail_path = path

    @property
    def DeveloperName(self) -> Optional[str]:
        """The raw game developer's name, without HTML safety encoding
        """
        return self._developer_name
    @property
    def SafeDeveloperName(self) -> Optional[str]:
        """An HTML-safe version of the game developer's name
        """
        return html.escape(self._developer_name, quote=True) if self._developer_name else None
    @DeveloperName.setter
    def DeveloperName(self, name:str):
        self._developer_name = name

    @property
    def DeveloperLink(self) -> Optional[str]:
        return html.escape(self._developer_link, quote=True) if self._developer_link else self._developer_link
    @DeveloperLink.setter
    def DeveloperLink(self, link:str):
        self._developer_link = link

    @property
    def Publications(self) -> List[Publication]:
        return self._publications

    @property
    def DeveloperIconFilename(self) -> str:
        path = None
        match self._developer_name:
            case 'PBS Wisconsin':
                path = 'pbs/pbs-64.png'
            case 'MIT Education Arcade':
                path = 'mit/mit-64.png'
            case 'e-UCM':
                path = 'eUCM/eucm-64.png'
            case _:
                path = 'fieldday/fieldday-64.png'
        return html.escape(path, quote=True)
