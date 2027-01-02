from typing import Any, Dict, Set, Text

UV_MAP = ...  # type: Dict[Text, Text]
U_TONES = ...  # type: Set[Text]
UV_RE = ...  # type: Any
I_TONES = ...  # type: Set[Text]
IU_MAP = ...  # type: Dict[Text, Text]
IU_TONES = ...  # type: Set[Text]
IU_RE = ...  # type: Any
UI_MAP = ...  # type: Dict[Text, Text]
UI_TONES = ...  # type: Set[Text]
UI_RE = ...  # type: Any
UN_MAP = ...  # type: Dict[Text, Text]
UN_TONES = ...  # type: Set[Text]
UN_RE = ...  # type: Any


def convert_zero_consonant(pinyin: Text) -> Text: ...


def convert_uv(pinyin: Text) -> Text: ...


def convert_iou(pinyin: Text) -> Text: ...


def convert_uei(pinyin: Text) -> Text: ...


def convert_uen(pinyin: Text) -> Text: ...


def convert_finals(pinyin: Text) -> Text: ...
