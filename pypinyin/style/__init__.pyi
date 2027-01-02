# -*- coding: utf-8 -*-
from typing import Any, Optional, Callable, Dict, Text, Union

from pypinyin.constants import Style

_TStyle = Style
_TRegisterFunc = Optional[Callable[[Text, Dict[Any, Any]], Text]]
_TWrapperFunc = Optional[Callable[[Text, Dict[Any, Any]], Text]]

_registry = {}  # type: Dict[Union[_TStyle, int, str, Any], _TRegisterFunc]


def convert(pinyin: Text, style: _TStyle, strict: bool,
            default: Optional[Text] = ..., **kwargs: Any) -> Text: ...


def register(style: Union[_TStyle, int, str, Any],
             func: _TRegisterFunc = ...) -> _TWrapperFunc: ...

def auto_discover() -> None: ...
