import html
# import os
import re
# import site
# import sys
from datetime import date, timedelta
# from pathlib import Path
from typing import Dict, Optional

from flask import Flask, render_template, current_app, request

from ogd.apis.models.APIRequest import APIRequest, RESTType

from ogd.apis.models.files.GameSummaries import GameSummaries, GameSummariesRequest
from ogd.apis.models.files.DatasetResources import DatasetResourcesRequest, DatasetResources

from ogd.apis.models.files.GameSummaries import GameSummaries, GameSummariesRequest
from ogd.apis.models.files.DatasetResources import DatasetResourcesRequest, DatasetResources

from config import settings
from configs.WebsiteConfig import WebsiteConfig
from includes import services
from models.GameCard import GameCard
from models.GameDetails import GameDetails
from models.GameFileInfo import GameFileInfo
from models.PipelineElement import PipelineElement

# Ensure this path is writable by the user the WSGI daemon runs as
# os.environ['OGD_FLASK_APP_LOG_FILE'] = '/var/log/flask-apps/ogd-website.log'

# HOME_FOLDER = "placeholder home"


# Specifying the path used in the hosting environment, there might be a better way to do this
# if not HOME_FOLDER in sys.path:
#     sys.path.append(HOME_FOLDER)

# if not AppConfig.APP_CONFIG['LOCAL']:
#     py_version = ".".join([str(sys.version_info.major), str(sys.version_info.minor)])
#     packages_dir = Path(HOME_FOLDER) / ".venv" / "lib" / f"python{py_version}" / "site-packages"

#     site.addsitedir(str(packages_dir))
#     sys.path.insert(0, sys.path.pop()) # Move venv sitedir to front of sys.path

    # os.chdir(HOME_FOLDER)
    # activation_file = Path(HOME_FOLDER) / ".venv" / "bin" / "activate_this.py"
    # with open(activation_file, encoding="UTF-8") as activate:
    #     exec(activate.read(), {"__file__":activation_file}) # necessary HACK pylint: disable=exec-used


application = Flask(__name__, static_folder="assets")
# application.config.update(AppConfig.APP_CONFIG)

web_cfg = WebsiteConfig.FromDict(name="DataWebsiteConfiguration", unparsed_elements=settings)
# At outset, put out a ping of the base API URL with a fairly long timeout.
# This is to ensure that we don't have timeouts later simply due to the API taking time to spin up,
# which can be an issue if using dynamic start/stop of VMs via GCP.
# In most cases, this should just add a constant of a few millis to the time to load page (TODO : test that assumption),
# and if it's been a while since anyone hit the API, it adds a short delay instead of failing.
preheat = APIRequest(
    url=web_cfg.FileAPIBase,
    request_type=RESTType.GET,
    timeout=5
).Execute(logger=application.logger)

@application.template_filter('log')
def log(msg:str, level:str="INFO"):
    match level.upper():
        case "ERR" | "ERROR":
            application.logger.error(msg)
        case "WARN" | "WARNING":
            application.logger.warning(msg)
        case "INFO" | "INFORMATION":
            application.logger.info(msg)
        case "DEBUG":
            application.logger.debug(msg)
    return ""

# @application.template_filter('purgeapp')
# def purgeapp(url:str) -> str:
#     """HACK: Custom filter to remove `app.wsgi/` from any url_for paths.

#     This should allow us to take advantage of using url_for(...) even while the URLs technically include
#     `.../app.wsgi/...` somewhere within them.
#     Currently, this is causing 404s because we end up with hrefs whose paths look something like:
#     `web.site/path/to/branch/app.wsgi/assets/style/styles.css` or similar.

#     Hopefully, we'll be able to solve the fundamental issue of app.wsgi being in the URL at all,
#     but until then, this might get us back to sane file paths.

#     :param url: The URL from which to purge `app.wsgi/`
#     :type url: str
#     :return: The URL with `app.wsgi/` stripped
#     :rtype: str
#     """
#     return re.sub(pattern="app.wsgi/", repl="", string=url)

@application.route("/")
@application.route("/index")
@application.route("/index.html")
def index():
    # Get info about the games.
    game_details = services.getGameList()
    try:
        game_data_summaries = GameSummariesRequest(
            api_base_url=web_cfg.FileAPIBase,
            timeout=3
        ).Execute(logger=current_app.logger)
    except Exception:
        return render_template("index/index.html", games=[], display_version=web_cfg.DisplayVersion)

    game_cards = []
    for game_id,game_details in game_details.items():
        match game_data_summaries:
            case GameSummaries():
                game_summary = game_data_summaries.get(game_id)
            case None:
                game_summary = None
            case _:
                raise TypeError(f"game_data_summaries was unexpected type {type(game_data_summaries)}")
        game_card = GameCard(game=game_details, game_data_summary=game_summary)
        game_cards.append(game_card)

    return render_template("index/index.html", games=game_cards, display_version=web_cfg.DisplayVersion)
    
@application.route("/about")
@application.route("/about.html")
def about():
    return render_template("about/about.html", display_version=web_cfg.DisplayVersion)

@application.route("/getinvolved")
@application.route("/getinvolved.html")
def getinvolved():
    return render_template("getinvolved/getinvolved.html", display_version=web_cfg.DisplayVersion)

@application.route("/gamedata")
@application.route("/gamedata.html")
def gamedata():
    """ Generate the gamedata page.

    From old comment block, might be useful for figuring out what we previously identified as things to improve about the generation of the page:

    > This file is a bit complicated, as the page itself had/has a *lot* of object parsing, date manipulation, and other business logic in what ought to be the "view" portion of the code.
    > While this has been cleaned up somewhat, there remains a lot going on in the page construction.
    > To create a reasonable tradeoff between coupling and cohesion, the file is structured as follows:
    > 1. Declaration: A <?php?> tag containing imports, calls to services functions, and construction of a few elements that are used in multiple sections.
    > 2. Section Generation: A <?php?> tag containing function definitions to render each <section> of the page.
    >     These functions have a structure that mirrors the overall file structure:
    >     * Declaration: declaring of local variables, including defaults for elements of the <section>.
    >     * Element Generation: A check for null inputs, wrapped around logic to generate the "intended" elements of the <section>
    >         The defaults set in the "Declaration" section typically include a message saying the element could not be generated due to null data.
    >         Thus, if the check for null inputs fails, there will be a reasonable explanation rather than a crash.
    >     * Section Construction: A return statement that assembles the elements within the structure of the <section>.
    > 3. Page Construction: A <?php?> tag that assembles the sections together into the structure of the page.
 
    > Keeping this structure in mind, it should be easier to navigate the file and update logic.
    > In the future, some of the business logic embedded into the section generation functions could be factored out into proper control classes,
    > and then it might be possible to push this file closer to a typical HTML-oriented PHP page script.

    :return: _description_
    :rtype: _type_
    """
    ret_val : str

    # Declare variables
    game_details = None
    dataset_files = None
    buttons = None

    raw_game_id = request.args.get("game")
    if raw_game_id is not None and raw_game_id != '':
        # 1. sanitize game ID by removing any characters that aren't alpha-numeric or an underscore
        game_id : str = re.sub("/[^a-zA-Z0-9-_]+/", "", raw_game_id).upper()
        # 2. Get game details from the game_list file.
        game_details = services.getGameDetails(game_id)
        if not game_details:
            err_str = f"Failed to find game details for game_id={game_id}, got no response object!"
            current_app.logger.error(err_str)
        # 3. Get game file info from API
        # In order to provide a meaningful param for year and month, do what the API originally did and just set last month as our starting selection.
        last_month = date.today().replace(day=1) - timedelta(days=1)
        try:
            dataset_files = DatasetResourcesRequest(
                api_base_url=web_cfg.FileAPIBase,
                game_id=game_id,
                year=last_month.year,
                month=last_month.month,
                timeout=1
            ).Execute(logger=current_app.logger)
        except Exception:
            ret_val = render_template(
                "gamedata/gamedata.html",
                game_details=game_details,
                game_files=None,
                buttons=generatePipelineButtons(None),
                display_version=web_cfg.DisplayVersion
            )
        else:
            # game_files = services.getGameFileInfoByMonth(game_id, year=last_month.year, month=last_month.month)
            if isinstance(dataset_files, DatasetResources):
                buttons = generatePipelineButtons(dataset_files)
                ret_val = render_template(
                    "gamedata/gamedata.html",
                    game_details=game_details,
                    game_files=dataset_files,
                    buttons=buttons,
                    display_version=web_cfg.DisplayVersion
                )
            else:
                err_str = f"Request for DatasetResources on {game_id} {last_month} dataset did not get a successful result!"
                current_app.logger.error(err_str)
                buttons = generatePipelineButtons(None)
                ret_val = render_template(
                    "gamedata/gamedata.html",
                    game_details=game_details,
                    game_files=None,
                    buttons=buttons,
                    display_version=web_cfg.DisplayVersion
                )
    else:
        err_str = "gamedata.html got request with no game parameter!"
        current_app.logger.error(err_str)
        ret_val = render_template(
            "gamedata/gamedata.html",
            game_details=None,
            game_files=None,
            buttons=generatePipelineButtons(None),
            display_version=web_cfg.DisplayVersion
        )
    return ret_val

def generatePipelineButtons(game_files:Optional[DatasetResources]) -> Dict[str, PipelineElement]:
    raw_files        = {}
    detectors_files  = {}
    event_files      = {}
    extractors_files = {}
    feature_files    = {}
    month_name = "NO MONTH AVAILABLE"

    if game_files:
        raw_files        = { "Raw Data"          : html.escape(str(game_files.GameEventsFile), quote=True) } if game_files.GameEventsFile  else {}
        detectors_files  = { "Detectors"         : html.escape(str(game_files.DetectorsLink),  quote=True) } if game_files.DetectorsLink   else {}
        event_files      = { "Calculated Events" : html.escape(str(game_files.AllEventsFile),  quote=True) } if game_files.AllEventsFile   else {}
        extractors_files = { "Extractors"        : html.escape(str(game_files.FeaturesLink),   quote=True) } if game_files.FeaturesLink    else {} # aka Extractors or Feature Extractors
        feature_files    = {
            "Session Features"    : html.escape(str(game_files.SessionsFile),   quote=True),
            "Player Features"     : html.escape(str(game_files.PlayersFile),    quote=True),
            "Population Features" : html.escape(str(game_files.PopulationFile), quote=True)
        } if game_files.SessionsFile or game_files.PlayersFile or game_files.PopulationFile else {}
        month_name       = game_files.EndDate.strftime("%B") if isinstance(game_files.EndDate, date) else month_name


    # Create Pipeline buttons (including the transition buttons)
    # title, image, image_active, selector, file_links, month, text, is_active, is_a_transition_button)
    raw_description      = 'Time-sequenced data as provided by the game directly. Includes player events, system feedback and game progression.'
    events_description   = 'Raw time-sequenced data interwoven with with events generated by automated detectors.'
    features_description = 'Feature-engineered data that describe game-play at different levels of aggregation.'
    return {
        "raw" :  PipelineElement(
            title='Raw Data',             text=raw_description,
            month=month_name,             file_links=raw_files,
            image='pipeline-raw.svg',     image_active='pipeline-raw-active.svg',
            selector='raw',               is_transition_button=False,
            is_active=len(raw_files) > 0
        ),
        "detectors" :  PipelineElement(
            title='Detectors',                  text='',
            month=month_name,                   file_links=detectors_files,
            image='pipeline-transform-btn.png', image_active='pipeline-transform-active.svg',
            selector='detector',                is_transition_button=True,
            is_active=len(raw_files) == 0 and len(detectors_files) > 0
        ),
        "events" :  PipelineElement(
            title='Calculated Events',  text=events_description,
            month=month_name,           file_links=event_files,
            image='pipeline-event.svg', image_active='pipeline-event-active.svg',
            selector='event',           is_transition_button=False,
            is_active=len(raw_files) == 0 and len(detectors_files) == 0 and len(event_files) > 0
        ),
        "extractors" :  PipelineElement(
            title='Extractors',                 text='',
            month=month_name,                   file_links=extractors_files,
            image='pipeline-transform-btn.png', image_active='pipeline-transform-active.svg',
            selector='extractor',               is_transition_button=True,
            is_active=len(raw_files) == 0 and len(detectors_files) == 0 and len(event_files) == 0 and len(extractors_files) > 0
        ),
        "features" :  PipelineElement(
            title='Feature Data',         text=features_description,
            month=month_name,             file_links=feature_files,
            image='pipeline-feature.svg', image_active='pipeline-feature-active.svg',
            selector='feature',           is_transition_button=False,
            is_active=(len(raw_files) == 0 and len(event_files) == 0 and len(extractors_files) == 0 and len(feature_files) > 0),
        )
    }

if __name__ == '__main__':
    application.run()