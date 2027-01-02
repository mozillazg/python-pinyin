# -*- coding: utf-8 -*-
"""中国内地盲文相关的几个拼音风格实现:

Style.BRAILLE_MAINLAND
Style.BRAILLE_MAINLAND_TONE
Style.BRAILLE_MAINLAND_TONE_OMIT
"""
from typing import Any, Dict, FrozenSet, Tuple, Text

BRAILLE_MAINLAND_REPLACE = ...  # type: Tuple[Tuple[Any, ...], ...]

BRAILLE_MAINLAND_TABLE = ...  # type: Dict[Text, Text]
BRAILLE_TONE_OMIT_RULES = ...  # type: Dict[Text, FrozenSet[Text]]
BRAILLE_TONE_OMIT_ZERO_INITIAL = ...  # type: FrozenSet[Text]
BRAILLE_TONE_OMIT_EXCEPTIONS = ...  # type: Dict[Text, FrozenSet[Text]]
RE_PINYIN_INITIAL = ...  # type: Any


def should_omit_tone(pinyin: Text, tone: Text) -> bool: ...


class BrailleMainlandConverter(object):
    def to_braille_mainland_tone(self, pinyin: Text, **kwargs: Any) -> Text: ...

    def to_braille_mainland(self, pinyin: Text, **kwargs: Any) -> Text: ...

    def to_braille_mainland_tone_omit(self, pinyin: Text,
                                      **kwargs: Any) -> Text: ...

converter = ...  # type: BrailleMainlandConverter
