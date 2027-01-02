from typing import Any
from typing import List
from typing import Union
from typing import Callable
from typing import Optional
from typing import Text

from pypinyin.constants import Style


_TStyle = Style
_TErrors = Union[Callable[[Text], Text], Text]
_TPinyinResult = List[List[Text]]
_TErrorResult = Union[Text, List[Text], None]
_TNoPinyinResult = Union[_TPinyinResult, List[Text], Text, None]


class ToneSandhiMixin(object):

    def post_pinyin(self, han: Text, heteronym: bool,
                    pinyin_list: _TPinyinResult,
                    **kwargs: Any) -> Union[_TPinyinResult, None]: ...
