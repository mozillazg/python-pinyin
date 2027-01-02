from argparse import ArgumentParser
from typing import Any, ByteString, Callable, Dict, Text, Union

from pypinyin.constants import Style

style_map = ...  # type: Dict[Text, Style]
func_map = ...  # type: Dict[Text, Callable[..., Any]]
default_style = ...  # type: Text


class NullWriter(object):
    def write(self, string: Union[Text, ByteString]) -> None: ...
    def flush(self) -> None: ...
    def isatty(self) -> bool: ...


def get_parser() -> ArgumentParser: ...


def main() -> None: ...
