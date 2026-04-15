from functools import lru_cache
from fastapi import Header
from typing import Dict, Optional
from pathlib import Path
import json
import logging

logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger(__name__)

@lru_cache(maxsize=10)
def __load__(lang_code:str) -> Dict[str, str]:
    try:
        __locales__ = Path(__file__).resolve().parent.parent / f"locales/{lang_code}.json"
        return json.loads(__locales__.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError) as e:
        logger.error(msg=f"Translation files failed to load\n{e}")
        return {}
    
class Localization:
    language_code:str
    locale:dict[str, str]

    def __init__(self, accept_language:Optional[str] = Header(None, alias='accept-language')):
        if not isinstance(accept_language, str):
            accept_language = "ar"
        else:
            accept_language = accept_language.split(',')[0].split('-')[0].lower()
            if accept_language not in ['ar', 'en']:
                accept_language = "ar"
        
        self.language_code = accept_language
        self.locale = __load__(self.language_code)

    
    def t(self, key:str)->str:
        return self.locale.get(key, key)