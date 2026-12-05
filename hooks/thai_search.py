"""Thai search support (MkDocs hook).

Thai has no spaces between words and the theme's search splits text only on
`search.separator`. After the build this hook
1. inserts zero-width spaces between Thai words in the search index (pages are not touched), and
2. makes the search worker split a Thai query with the index vocabulary,
   the same way the theme already does for Chinese.
"""
import json
import logging
import re
from pathlib import Path

from mkdocs.exceptions import PluginError
from mkdocs.plugins import event_priority
from pythainlp.corpus.common import thai_words
from pythainlp.tokenize import word_tokenize
from pythainlp.util import Trie

log = logging.getLogger("mkdocs.hooks.thai_search")

# Game words the tokenizer's dictionary would cut into pieces. Add new ones here.
EXTRA_WORDS = {"ดาเมจ", "จอยคอนโทรลเลอร์", "กาชา"}
WORDS = Trie(set(thai_words()) | EXTRA_WORDS)
THAI = re.compile("[฀-๿]+")
ZWSP = "​"
HAN_ONLY = r'new RegExp("\\p{sc=Han}+","gu")'
HAN_AND_THAI = r'new RegExp("[\\p{sc=Han}\\p{sc=Thai}]+","gu")'


def segment(text):
    def split(match):
        return ZWSP + ZWSP.join(word_tokenize(match.group(0), engine="newmm", custom_dict=WORDS)) + ZWSP

    return THAI.sub(split, text.replace(ZWSP, "")).strip(ZWSP)


# Runs after the i18n plugin (-100), so the index already holds both languages.
@event_priority(-200)
def on_post_build(config):
    site = Path(config["site_dir"])
    index = site / "search" / "search_index.json"
    if not index.exists():
        # A warning keeps a plain local build working and makes `mkdocs build --strict` fail.
        log.warning("thai_search: search index not found, Thai search was NOT processed: %s", index)
        return
    data = json.loads(index.read_text(encoding="utf-8"))
    for doc in data["docs"]:
        doc["title"] = segment(doc["title"])
        doc["text"] = segment(doc["text"])
    index.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    workers = list((site / "assets" / "javascripts" / "workers").glob("search.*.min.js"))
    if not workers:
        raise PluginError("thai_search: search worker not found")
    for worker in workers:
        code = worker.read_text(encoding="utf-8")
        if HAN_AND_THAI in code:
            continue
        if code.count(HAN_ONLY) != 1:
            raise PluginError("thai_search: search worker changed, check the hook after upgrading the theme")
        worker.write_text(code.replace(HAN_ONLY, HAN_AND_THAI), encoding="utf-8", newline="")
