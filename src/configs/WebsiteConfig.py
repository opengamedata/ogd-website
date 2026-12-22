"""
ServerConfigSchema

Contains a Schema class for managing config data for server configurations.
"""

# import standard libraries
from typing import Any, Dict, Final, Optional, Self

# import 3rd-party libraries

# import OGD libraries
from ogd.apis.configs.ServerConfig import ServerConfig
from ogd.common.utils.typing import Map

# import local files

class WebsiteConfig(ServerConfig):
    _DEFAULT_API_URL  : Final[str] = 'file.api.opengamedata.io'
    _DEFAULT_DASH_URL : Final[str] = 'dashboard.opengamedata.io'

    # If hostname starts with localhost
    # if request.host in {'localhost', '127.0.0.1'}:
        # Assume we're in a development environment
        # APP_CONFIG['WEBSITE_API_URL_BASE'] = 'http://localhost:5000/'

    def __new__(cls, *args, **kwargs):
        if not hasattr(cls, '_instance'):
            cls._instance = super(WebsiteConfig, cls).__new__(cls)
        return cls._instance

    def __init__(self, name:str, all_elements:Dict[str, Any]):
        if not hasattr(self, '_initialized'):
            self._run_local       : bool = all_elements.get("LOCAL", False)
            self._display_version : bool = all_elements.get("DISPLAY_VERSION", False)
            self._api_base        : str  = all_elements.get("WEBSITE_API_URL_BASE", WebsiteConfig._DEFAULT_API_URL)
            self._dashboard_base  : str  = all_elements.get("DASHBOARD_URL_BASE", WebsiteConfig._DEFAULT_DASH_URL)

            _used = {"LOCAL", "DISPLAY_VERSION", "WEBSITE_API_URL_BASE", "DASHBOARD_URL_BASE"}
            _leftovers = { key : val for key,val in all_elements.items() if key not in _used }
            super().__init__(
                name=name,
                debug_level=None,
                version=None,
                other_elements=_leftovers
            )
            self._initialized = True

    @property
    def RunLocal(self) -> bool:
        return self._run_local

    @property
    def DisplayVersion(self) -> bool:
        return self._display_version

    @property
    def FileAPIBase(self) -> str:
        return self._api_base

    @property
    def DashboardBase(self) -> str:
        return self._dashboard_base

    @property
    def AsDict(self) -> Map:
        return super().AsDict | {
            "LOCAL":self.RunLocal,
            "DISPLAY_VERSION":self.DisplayVersion,
            "FILE_API_URL_BASE":self.FileAPIBase,
            "DASHBOARD_URL_BASE":self.DashboardBase
        }

    @classmethod
    def _fromDict(cls, name:str, unparsed_elements:Map, key_overrides:Optional[Dict[str, str]]=None, default_override:Optional[Self]=None) -> "FileAPIConfig":
        return WebsiteConfig(name=name, all_elements=unparsed_elements)
