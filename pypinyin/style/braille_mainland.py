# -*- coding: utf-8 -*-
"""中国内地盲文（《国家通用盲文方案》，GF 0019-2018）相关的几个拼音风格实现:

Style.BRAILLE_MAINLAND
Style.BRAILLE_MAINLAND_TONE
Style.BRAILLE_MAINLAND_TONE_OMIT

实现说明：

- 声母、韵母、声调按方案的对照表逐方转换，拼音里的 ui/iu/un 等拼写
  按韵母表里的 uei/iou/uen 处理。
- ``Style.BRAILLE_MAINLAND_TONE`` 为每个音节都标出声调；
  ``Style.BRAILLE_MAINLAND_TONE_OMIT`` 在此基础上按方案的声调省写规则省写。
- 与方案一致：不标轻声和变调。方案要求的分词连写由调用方按词拼接。
- 「的」等虚词的特殊写法需要汉字信息，本风格只接收拼音，无法处理。
- 方案没有定义的叹词音节（如 ńg、hm、hng）按字母逐方转换。

https://en.wikipedia.org/wiki/Mainland_Chinese_Braille
"""
from __future__ import unicode_literals
import re

from pypinyin.constants import Style
from pypinyin.style import register
from pypinyin.style._constants import RE_TONE3
from pypinyin.style._utils import (
    replace_symbol_to_number, replace_symbol_to_no_symbol)

BRAILLE_MAINLAND_REPLACE = (
    # 韵母 ün（jun/qun/xun/yun 拼写上的 un）写作 ⠸，需要先于下面（更早出现）的
    # un -> uen 规则处理，否则会被拆成 ü + en 两方
    (re.compile(r'^([jqx])un'), '\\1⠸'),
    (re.compile(r'^yun'), '⠸'),
    (re.compile(r'iu'), 'iou'),
    (re.compile(r'un'), 'uen'),
    (re.compile(r'^yi?'), 'i'),
    (re.compile(r'^wu?'), 'u'),
    (re.compile(r'iu'), 'v'),
    (re.compile(r'^([jqx])u'), '\\1v'),
    (re.compile(r'([uv])n'), '\\1en'),
    (re.compile(r'^zhi?'), 'Z'),
    (re.compile(r'^chi?'), 'C'),
    (re.compile(r'^shi?'), 'S'),
    (re.compile(r'^([zcsr])i'), '\\1'),
    (re.compile(r'iang'), '⠭'),
    (re.compile(r'uang'), '⠶'),
    (re.compile(r'ueng'), '⠲'),
    # 零声母的 ong（wong）与 weng 一样写作 ⠲
    (re.compile(r'^uong'), '⠲'),
    (re.compile(r'iong'), '⠹'),
    # 零声母的 yo（哟）写作韵母 o 的 ⠢，而不是 i + o 两方
    (re.compile(r'^io(?![a-z])'), '⠢'),
    (re.compile(r'ang'), '⠦'),
    (re.compile(r'eng'), '⠼'),
    (re.compile(r'uai'), '⠽'),
    (re.compile(r'iao'), '⠜'),
    (re.compile(r'iou'), '⠳'),
    (re.compile(r'ian'), '⠩'),
    (re.compile(r'uan'), '⠻'),
    (re.compile(r'van'), '⠯'),
    (re.compile(r'uen'), '⠒'),
    (re.compile(r'ing'), '⠡'),
    (re.compile(r'ong'), '⠲'),
    (re.compile(r'er'), '⠗'),
    (re.compile(r'ai'), '⠪'),
    # 零声母的 wei 被 w -> u 规则改写成 uei，与 ui 一样写作 ⠺，
    # 需要排在下面的 ei -> ⠮ 之前
    (re.compile(r'uei'), '⠺'),
    (re.compile(r'ei'), '⠮'),
    (re.compile(r'ao'), '⠖'),
    (re.compile(r'ou'), '⠷'),
    (re.compile(r'an'), '⠧'),
    (re.compile(r'en'), '⠴'),
    (re.compile(r'ia'), '⠫'),
    (re.compile(r'ua'), '⠿'),
    (re.compile(r'ie'), '⠑'),
    (re.compile(r'uo'), '⠕'),
    (re.compile(r've'), '⠾'),
    # ui（含 zhui/chui/shui 等）写作 ⠺
    (re.compile(r'ui'), '⠺'),
    (re.compile(r'in'), '⠣'),
    (re.compile(r'vn'), '⠸'),
)

BRAILLE_MAINLAND_TABLE = dict(zip(
    'bpmfdtnlgkhjqxZCSrzcsiuvaoe1234',
    '⠃⠏⠍⠋⠙⠞⠝⠇⠛⠅⠓⠛⠅⠓⠌⠟⠱⠚⠵⠉⠎⠊⠥⠬⠔⠢⠢⠁⠂⠄⠆'
))
# ê（ㄝ）与 e/o 共用一方（见《国家通用盲文方案》韵母表）
BRAILLE_MAINLAND_TABLE['ê'] = '⠢'

# 《国家通用盲文方案》的声调省写规则：以某个声母开头的音节省略某个声调的符号，
# 个别音节为避免与轻声字混淆而不省写（见 GF 0019-2018）
BRAILLE_TONE_OMIT_RULES = {
    '1': frozenset(['f']),
    '2': frozenset(['p', 'm', 't', 'n', 'h', 'q', 'ch', 'r', 'c']),
    '4': frozenset(['b', 'd', 'l', 'g', 'k', 'j', 'x', 'zh', 'sh', 'z', 's']),
}
# 零声母音节省略阴平、去声的符号
BRAILLE_TONE_OMIT_ZERO_INITIAL = frozenset(['1', '4'])
# 例外：省略后可能与轻声字（头/了/子 等）混淆的音节
BRAILLE_TONE_OMIT_EXCEPTIONS = {
    '2': frozenset(['tou']),
    '4': frozenset(['le', 'zi', 'yi', 'er', 'wo', 'ye', 'you']),
}
RE_PINYIN_INITIAL = re.compile(r'^(zh|ch|sh|[bpmfdtnlgkhjqxrzcs])')


def _get_initial(pinyin):
    """返回无声调拼音的声母，零声母（含 y/w 开头）返回空字符串。"""
    if pinyin[:1] in ('y', 'w'):
        return ''
    match = RE_PINYIN_INITIAL.match(pinyin)
    return match.group(1) if match else ''


def should_omit_tone(pinyin, tone):
    """判断无声调拼音 pinyin 的声调 tone 是否需要省写。"""
    if pinyin in BRAILLE_TONE_OMIT_EXCEPTIONS.get(tone, ()):
        return False
    initial = _get_initial(pinyin)
    if not initial:
        return tone in BRAILLE_TONE_OMIT_ZERO_INITIAL
    return initial in BRAILLE_TONE_OMIT_RULES.get(tone, ())


class BrailleMainlandConverter(object):
    def _to_braille(self, pinyin):
        for find_re, replace in BRAILLE_MAINLAND_REPLACE:
            pinyin = find_re.sub(replace, pinyin)
        return ''.join(BRAILLE_MAINLAND_TABLE.get(x, x) for x in pinyin)

    def to_braille_mainland_tone(self, pinyin, **kwargs):
        # 用数字表示声调
        pinyin = replace_symbol_to_number(pinyin)
        # 将声调数字移动到最后
        pinyin = RE_TONE3.sub(r'\1\3\2', pinyin)
        return self._to_braille(pinyin)

    def to_braille_mainland(self, pinyin, **kwargs):
        pinyin = replace_symbol_to_no_symbol(pinyin)
        return self._to_braille(pinyin)

    def to_braille_mainland_tone_omit(self, pinyin, **kwargs):
        """按《国家通用盲文方案》的声调省写规则标注声调"""
        pinyin = replace_symbol_to_number(pinyin)
        pinyin = RE_TONE3.sub(r'\1\3\2', pinyin)
        tone = pinyin[-1:] if pinyin[-1:] in '1234' else ''
        pinyin = pinyin[:-1] if tone else pinyin
        result = self._to_braille(pinyin)
        if tone and not should_omit_tone(pinyin, tone):
            result += BRAILLE_MAINLAND_TABLE[tone]
        return result


converter = BrailleMainlandConverter()
register(Style.BRAILLE_MAINLAND_TONE, func=converter.to_braille_mainland_tone)
register(Style.BRAILLE_MAINLAND, func=converter.to_braille_mainland)
register(Style.BRAILLE_MAINLAND_TONE_OMIT,
         func=converter.to_braille_mainland_tone_omit)
