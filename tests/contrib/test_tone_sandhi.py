# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from pytest import mark

from pypinyin import lazy_pinyin
from pypinyin.constants import Style
from pypinyin.contrib.tone_sandhi import ToneSandhiMixin
from pypinyin.converter import DefaultConverter
from pypinyin.core import Pinyin


class MyConverter(ToneSandhiMixin, DefaultConverter):
    pass


my_pinyin = Pinyin(MyConverter())


@mark.parametrize('han,normal_output, sandhi_output', [
    # 三声变调
    [['你好'], ['ni3', 'ha3o'], ['ni2', 'ha3o']],
    [['老鼠'], ['la3o', 'shu3'], ['la2o', 'shu3']],
    [['保管好'], ['ba3o', 'gua3n', 'ha3o'], ['ba2o', 'gua2n', 'ha3o']],
    # [['保管', '好'], ['ba3o', 'gua3n', 'ha3o'], ['ba2o', 'gua2n', 'ha3o']],
    # [['老保管'], ['la3o', 'ba3o', 'gua3n'], ['la3o', 'ba2o', 'gua3n']],
    [['老', '保管'], ['la3o', 'ba3o', 'gua3n'], ['la3o', 'ba2o', 'gua3n']],
    [['九九九'], ['jiu3', 'jiu3', 'jiu3'], ['jiu2', 'jiu2', 'jiu3']],

    # 只改变词尾连续三声中的音节，不能误改前面不相邻的三声
    ['了如指掌', ['lia3o', 'ru2', 'zhi3', 'zha3ng'],
     ['lia3o', 'ru2', 'zhi2', 'zha3ng']],
    [['我来保管好'], ['wo3', 'la2i', 'ba3o', 'gua3n', 'ha3o'],
     ['wo3', 'la2i', 'ba2o', 'gua2n', 'ha3o']],

    # 不满足变调条件
    [['你这'], ['ni3', 'zhe4'], ['ni3', 'zhe4']],
    [['你'], ['ni3'], ['ni3']],

    # 【不】 变调
    [['不是'], ['bu4', 'shi4'], ['bu2', 'shi4']],
    [['不对'], ['bu4', 'dui4'], ['bu2', 'dui4']],

    # 不满足变调条件
    [['不好'], ['bu4', 'ha3o'], ['bu4', 'ha3o']],
    [['是不'], ['shi4', 'bu4'], ['shi4', 'bu4']],
    [['不'], ['bu4'], ['bu4']],

    # 【一】 变调
    [['一个'], ['yi1', 'ge4'], ['yi2', 'ge4']],
    [['一定'], ['yi1', 'di4ng'], ['yi2', 'di4ng']],
    [['一天'], ['yi1', 'tia1n'], ['yi4', 'tia1n']],
    [['一年'], ['yi1', 'nia2n'], ['yi4', 'nia2n']],
    [['一起'], ['yi1', 'qi3'], ['yi4', 'qi3']],

    # 不满足变调条件
    [['之一'], ['zhi1', 'yi1'], ['zhi1', 'yi1']],
    [['一'], ['yi1'], ['yi1']],
    [['一一'], ['yi1', 'yi1'], ['yi1', 'yi1']],
    [['一一说明'], ['yi1', 'yi1', 'shuo1', 'mi2ng'],
     ['yi1', 'yi1', 'shuo1', 'mi2ng']],

    # #270
    [['永远'], ['yo3ng', 'yua3n'], ['yo2ng', 'yua3n']],
    [['两手'], ['lia3ng', 'sho3u'], ['lia2ng', 'sho3u']],
    [['辗转反侧'], ['zha3n', 'zhua3n', 'fa3n', 'ce4'],
     ['zha3n', 'zhua3n', 'fa3n', 'ce4']],
])
def test_tone_sandhi(han, normal_output, sandhi_output):
    assert lazy_pinyin(han, style=Style.TONE2) == normal_output or \
            lazy_pinyin(han, style=Style.TONE2) == sandhi_output

    assert my_pinyin.lazy_pinyin(han, style=Style.TONE2) == sandhi_output
    # 测试关键字参数
    assert lazy_pinyin(han, style=Style.TONE2,
                       tone_sandhi=True) == sandhi_output
    assert lazy_pinyin(han, style=Style.TONE2, v_to_u=True,
                       neutral_tone_with_five=True,
                       tone_sandhi=True) == sandhi_output


@mark.parametrize('errors', ['ignore', lambda _: None, lambda _: [],
                              lambda _: ''])
@mark.parametrize('han,expected', [
    ('鿅不对', ['bu2', 'dui4']),
    ('不对鿅', ['bu2', 'dui4']),
    ('不鿅对', ['bu4', 'dui4']),
    ('不鿅鿅对', ['bu4', 'dui4']),
    ('不对鿅你好', ['bu2', 'dui4', 'ni2', 'hao3']),
    ('鿅一天', ['yi4', 'tian1']),
    ('一天鿅', ['yi4', 'tian1']),
    ('一鿅定', ['yi1', 'ding4']),
    ('你鿅好', ['ni3', 'hao3']),
    ('鿅你好', ['ni2', 'hao3']),
    ('老鿅你好', ['lao3', 'ni2', 'hao3']),
    ('你鿅老鼠', ['ni3', 'lao2', 'shu3']),
    ('不鿅', ['bu4']),
    ('一鿅', ['yi1']),
    ('鿅一', ['yi1']),
    ('鿅鿅', []),
])
def test_ignored_characters_preserve_sandhi_positions(han, expected, errors):
    assert my_pinyin.lazy_pinyin([han], style=Style.TONE3,
                                 errors=errors) == expected
    assert my_pinyin.pinyin([han], style=Style.TONE3,
                            errors=errors) == [[x] for x in expected]
    assert lazy_pinyin([han], style=Style.TONE3, errors=errors,
                       tone_sandhi=True) == expected


@mark.parametrize('han,errors,expected', [
    ('一鿅定', 'default', ['yi1', '鿅', 'ding4']),
    ('老鿅你好', 'default', ['lao3', '鿅', 'ni2', 'hao3']),
    ('不鿅', 'replace', ['bu4', '9fc5']),
    ('鿅不对', lambda _: ['a', 'b'], ['a', 'b', 'bu2', 'dui4']),
])
def test_unknown_han_characters_with_other_errors(han, errors, expected):
    assert my_pinyin.lazy_pinyin([han], style=Style.TONE3,
                                 errors=errors) == expected
    assert lazy_pinyin([han], style=Style.TONE3, errors=errors,
                       tone_sandhi=True) == expected
