from typing import Any
from typing import List
from typing import Union
from typing import Callable
from typing import Optional
from typing import Text

from pypinyin.constants import Style


_TStyle = Style
_TErrors = Union[Callable[[Text], Union[Text, List[Text], List[List[Text]], None]], Text]
_TPinyinResult = List[List[Text]]
_TErrorResult = Union[Text, List[Text], None]
_TNoPinyinResult = Union[_TPinyinResult, List[Text], Text, None]


class Converter(object):
    def convert(self, words: Text, style: _TStyle, heteronym: bool,
                errors: _TErrors, strict: bool,
                **kwargs: Any) -> _TPinyinResult: ...


class DefaultConverter(Converter):
    def __init__(self, **kwargs: Any) -> None: ...

    def convert(self, words: Text, style: _TStyle, heteronym: bool,
                errors: _TErrors, strict: bool,
                **kwargs: Any) -> _TPinyinResult: ...

    def pre_convert_style(self, han: Text, orig_pinyin: Text, style: _TStyle,
                          strict: bool, **kwargs: Any) -> Optional[Text]: ...

    def convert_style(self, han: Text, orig_pinyin: Text, style: _TStyle,
                      strict: bool, **kwargs: Any) -> Text: ...

    def post_convert_style(self, han: Text, orig_pinyin: Text,
                           converted_pinyin: Text, style: _TStyle,
                           strict: bool, **kwargs: Any) -> Optional[Text]: ...

    def pre_handle_nopinyin(self, chars: Text, style: _TStyle, heteronym: bool,
                            errors: _TErrors, strict: bool
                            ) -> _TNoPinyinResult: ...

    def handle_nopinyin(self, chars: Text, style: _TStyle, heteronym: bool,
                        errors: _TErrors, strict: bool, **kwargs: Any
                        ) -> _TPinyinResult: ...

    def post_handle_nopinyin(self, chars: Text, style: Style, heteronym: bool,
                             errors: _TErrors, strict: bool,
                             pinyin: _TNoPinyinResult, **kwargs: Any
                             ) -> _TNoPinyinResult: ...

    def post_pinyin(self, han: Text, heteronym: bool,
                    pinyin: _TPinyinResult,
                    **kwargs: Any) -> Union[_TPinyinResult, None]: ...

    def convert_styles(self, pinyin_list: _TPinyinResult,
                       phrase: Text, style: _TStyle, heteronym: bool,
                       errors: _TErrors, strict: bool, **kwargs: Any,
                       ) -> _TPinyinResult: ...

    def _convert_phrase(self, words: Text, style: _TStyle, heteronym: bool,
                        errors: _TErrors, strict: bool
                        ) -> _TPinyinResult: ...

    def _phrase_pinyin(self, phrase: Text, style: _TStyle, heteronym: bool,
                       errors: _TErrors, strict: bool
                       ) -> _TPinyinResult: ...

    def _single_pinyin(self, han: Text, style: _TStyle, heteronym: bool,
                       errors: _TErrors, strict: bool
                       ) -> _TPinyinResult: ...

    def _convert_style(self, han: Text, pinyin: Text, style: _TStyle,
                       strict: bool, default: Text, **kwargs: Any
                       ) -> Text: ...

    def _convert_nopinyin_chars(self, chars: Text, style: _TStyle,
                                heteronym: bool, errors: _TErrors,
                                strict: bool
                                ) -> _TNoPinyinResult: ...


class UltimateConverter(DefaultConverter):
    def __init__(self, v_to_u: bool = ..., neutral_tone_with_five: bool = ...,
                 tone_sandhi: bool = ..., **kwargs: Any) -> None:
        self._tone_sandhi = ...  # type: bool
        self._neutral_tone_with_five = ...  # type: bool
        self._v_to_u = ...  # type: bool
        ...

    def convert(self, words: Text, style: _TStyle, heteronym: bool,
                errors: _TErrors, strict: bool,
                **kwargs: Any) -> _TPinyinResult: ...

    def pre_convert_style(self, han: Text, orig_pinyin: Text, style: _TStyle,
                          strict: bool, **kwargs: Any) -> Optional[Text]: ...

    def convert_style(self, han: Text, orig_pinyin: Text, style: _TStyle,
                      strict: bool, **kwargs: Any) -> Text: ...

    def post_convert_style(self, han: Text, orig_pinyin: Text,
                           converted_pinyin: Text, style: _TStyle,
                           strict: bool, **kwargs: Any) -> Optional[Text]: ...

    def pre_handle_nopinyin(self, chars: Text, style: _TStyle, heteronym: bool,
                            errors: _TErrors, strict: bool
                            ) -> _TNoPinyinResult: ...

    def handle_nopinyin(self, chars: Text, style: _TStyle, heteronym: bool,
                        errors: _TErrors, strict: bool, **kwargs: Any
                        ) -> _TPinyinResult: ...

    def post_handle_nopinyin(self, chars: Text, style: Style, heteronym: bool,
                             errors: _TErrors, strict: bool,
                             pinyin: _TNoPinyinResult, **kwargs: Any
                             ) -> _TNoPinyinResult: ...

    def post_pinyin(self, han: Text, heteronym: bool,
                    pinyin: _TPinyinResult,
                    **kwargs: Any) -> Union[_TPinyinResult, None]: ...

    def _phrase_pinyin(self, phrase: Text, style: _TStyle, heteronym: bool,
                       errors: _TErrors, strict: bool
                       ) -> _TPinyinResult: ...

    def _single_pinyin(self, han: Text, style: _TStyle, heteronym: bool,
                       errors: _TErrors, strict: bool
                       ) -> _TPinyinResult: ...

    def _convert_style(self, han: Text, pinyin: Text, style: _TStyle,
                       strict: bool, default: Text, **kwargs: Any
                       ) -> Text: ...

    def _convert_nopinyin_chars(self, chars: Text, style: _TStyle,
                                heteronym: bool, errors: _TErrors,
                                strict: bool
                                ) -> _TNoPinyinResult: ...
