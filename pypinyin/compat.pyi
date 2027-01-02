# -*- coding: utf-8 -*-
from typing import Any, List, Text, Type

SUPPORT_UCS4 = ...  # type: bool

PY2 = ...  # type: bool

subversion = ...  # type: List[Text]

text_type = ...  # type: Type[Text]
bytes_type = ...  # type: Type[bytes]


def callable_check(obj: Any, /) -> bool: ...
