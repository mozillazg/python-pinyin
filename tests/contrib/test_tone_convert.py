# -*- coding: utf-8 -*-
from __future__ import unicode_literals
import unicodedata

from pytest import mark

from pypinyin import pinyin_dict
from pypinyin.compat import PY2
from pypinyin.contrib.tone_convert import (
    tone_to_normal,
    tone_to_tone2,
    tone2_to_tone,
    tone_to_tone3,
    tone3_to_tone,
    tone2_to_normal,
    tone2_to_tone3,
    tone3_to_tone2,
    tone3_to_normal,
    to_normal,
    to_tone,
    to_tone2,
    to_tone3,
    to_initials,
    to_finals,
    to_finals_tone,
    to_finals_tone2,
    to_finals_tone3,
)


@mark.parametrize('syllable', ['zhōng', 'nǚ', 'm̄', 'ê̄', 'ma'])
def test_decomposed_tone_marks(syllable):
    decomposed = unicodedata.normalize('NFD', syllable)
    assert to_tone2(decomposed) == to_tone2(syllable)
    assert to_tone3(decomposed) == to_tone3(syllable)
    assert to_tone3(decomposed, v_to_u=True) == to_tone3(syllable, v_to_u=True)
    assert to_normal(decomposed) == to_normal(syllable)


@mark.parametrize('convert,syllable,kwargs,expected', [
    (tone2_to_normal, 'lüe4', {}, 'lve'),
    (tone2_to_normal, 'lüe4', {'v_to_u': True}, 'lüe'),
    (tone3_to_normal, 'nü3', {}, 'nv'),
    (tone3_to_normal, 'nü3', {'v_to_u': True}, 'nü'),
    (tone2_to_tone, 'nü3', {}, 'nǚ'),
    (tone2_to_tone, 'lü2n', {}, 'lǘn'),
    (tone2_to_tone3, 'nü3', {}, 'nv3'),
    (tone2_to_tone3, 'nü3', {'v_to_u': True}, 'nü3'),
    (tone2_to_tone3, 'lü2n', {}, 'lvn2'),
    (tone3_to_tone2, 'nü3', {}, 'nv3'),
    (tone3_to_tone2, 'nü3', {'v_to_u': True}, 'nü3'),
    (tone3_to_tone2, 'lüe4', {}, 'lve4'),
    (tone3_to_tone2, 'nüe', {}, 'nve'),
    (tone3_to_tone2, 'nüe', {'v_to_u': True}, 'nüe'),
    (tone3_to_tone, 'nü3', {}, 'nǚ'),
    (tone2_to_tone, 'ê2', {}, 'ế'),
    (tone3_to_tone2, 'ê2', {}, 'ê2'),
])
def test_decomposed_numeric_tones(convert, syllable, kwargs, expected):
    assert convert(syllable, **kwargs) == expected
    assert convert(
        unicodedata.normalize('NFD', syllable), **kwargs
    ) == expected


@mark.skipif(not PY2, reason='Python 2 ASCII byte strings')
@mark.parametrize('convert,syllable,expected', [
    (tone2_to_normal, b'zho1ng', 'zhong'),
    (tone3_to_normal, b'zhong1', 'zhong'),
    (tone2_to_tone, b'zho1ng', 'zhōng'),
    (tone2_to_tone3, b'zho1ng', 'zhong1'),
    (tone3_to_tone2, b'zhong1', 'zho1ng'),
    (tone3_to_tone, b'zhong1', 'zhōng'),
])
def test_numeric_tone_ascii_bytes_on_py2(convert, syllable, expected):
    assert convert(syllable) == expected


@mark.parametrize('pinyin,result', [
    ['zhōng', 'zhong'],
    ['ān', 'an'],
    ['yuè', 'yue'],
    ['er', 'er'],
    ['nǚ', 'nv'],
    ['nv', 'nv'],
    ['ā', 'a'],
    ['a', 'a'],
])
def test_tone_to_normal(pinyin, result):
    assert tone_to_normal(pinyin) == result

    assert to_normal(pinyin) == result
    assert to_normal(result) == result


@mark.parametrize('pinyin,v_to_u,result', [
    ['nǚ', False, 'nv'],
    ['nv', False, 'nv'],
    ['nǚ', True, 'nü'],
    ['nv', True, 'nü'],
])
def test_tone_to_normal_with_v_to_u(pinyin, v_to_u, result):
    assert tone_to_normal(pinyin, v_to_u=v_to_u) == result
    assert to_normal(pinyin, v_to_u=v_to_u) == result


@mark.parametrize('pinyin,result', [
    ['zhōng', 'zho1ng'],
    ['ān', 'a1n'],
    ['yuè', 'yue4'],
    ['er', 'er'],
    ['nǚ', 'nv3'],
    ['nv', 'nv'],
    ['ā', 'a1'],
    ['a', 'a'],
    ['shang', 'shang'],
])
def test_tone_tone2(pinyin, result):
    assert tone_to_tone2(pinyin) == result
    assert to_tone2(pinyin) == result


@mark.parametrize('pinyin,neutral_tone_with_five,result', [
    ['shang', False, 'shang'],
    ['shang', True, 'sha5ng'],
])
def test_tone_tone2_with_neutral_tone_with_five(
        pinyin, neutral_tone_with_five, result):
    assert tone_to_tone2(
        pinyin, neutral_tone_with_five=neutral_tone_with_five) == result
    assert tone_to_tone2(
        pinyin, neutral_tone_with_5=neutral_tone_with_five) == result
    assert to_tone2(pinyin,
                    neutral_tone_with_five=neutral_tone_with_five) == result
    assert to_tone2(pinyin,
                    neutral_tone_with_5=neutral_tone_with_five) == result

    assert tone2_to_tone(result) == pinyin
    assert to_tone(result) == pinyin


@mark.parametrize('pinyin,v_to_u,result', [
    ['nǚ', False, 'nv3'],
    ['nv', False, 'nv'],
    ['nǚ', True, 'nü3'],
    ['nv', True, 'nü'],
])
def test_tone_tone2_with_v_to_u(pinyin, v_to_u, result):
    assert tone_to_tone2(pinyin, v_to_u=v_to_u) == result
    assert to_tone2(pinyin, v_to_u=v_to_u) == result


@mark.parametrize('pinyin,result', [
    ['zhōng', 'zhong1'],
    ['ān', 'an1'],
    ['yuè', 'yue4'],
    ['er', 'er'],
    ['nǚ', 'nv3'],
    ['nv', 'nv'],
    ['ā', 'a1'],
    ['a', 'a'],
    ['shang', 'shang'],
])
def test_tone_tone3(pinyin, result):
    assert tone_to_tone3(pinyin) == result
    assert to_tone3(pinyin) == result


@mark.parametrize('pinyin,neutral_tone_with_five,result', [
    ['shang', False, 'shang'],
    ['shang', True, 'shang5'],
    ['', False, ''],
    ['', True, '']
])
def test_tone_tone3_with_neutral_tone_with_five(
        pinyin, neutral_tone_with_five, result):
    assert tone_to_tone3(
        pinyin, neutral_tone_with_five=neutral_tone_with_five) == result
    assert tone_to_tone3(
        pinyin, neutral_tone_with_5=neutral_tone_with_five) == result
    assert to_tone3(
        pinyin, neutral_tone_with_five=neutral_tone_with_five) == result
    assert to_tone3(
        pinyin, neutral_tone_with_5=neutral_tone_with_five) == result

    assert tone3_to_tone(result) == pinyin
    assert to_tone(result) == pinyin


@mark.parametrize('pinyin,v_to_u,result', [
    ['nǚ', False, 'nv3'],
    ['nǚ', True, 'nü3'],
    ['nv', True, 'nü'],
])
def test_tone_tone3_with_v_to_u(pinyin, v_to_u, result):
    assert tone_to_tone3(pinyin, v_to_u=v_to_u) == result
    assert to_tone3(pinyin, v_to_u=v_to_u) == result


@mark.parametrize('pinyin,result', [
    ['zho1ng', 'zhong1'],
    ['a1n', 'an1'],
    ['yue4', 'yue4'],
    ['er', 'er'],
    ['nv3', 'nv3'],
    ['nü3', 'nv3'],
    ['a1', 'a1'],
    ['a', 'a'],
    ['shang', 'shang'],
])
def test_tone2_tone3(pinyin, result):
    assert tone2_to_tone3(pinyin) == result
    assert to_tone3(pinyin) == result


@mark.parametrize('pinyin,v_to_u,result', [
    ['lüe3', False, 'lve3'],
    ['lüe3', True, 'lüe3'],
])
def test_tone2_tone3_with_v_to_u(pinyin, v_to_u, result):
    assert tone2_to_tone3(pinyin, v_to_u=v_to_u) == result


@mark.parametrize('pinyin,result', [
    ['zho1ng', 'zhong'],
    ['a1n', 'an'],
    ['yue4', 'yue'],
    ['er', 'er'],
    ['nv3', 'nv'],
    ['nü3', 'nv'],
    ['a1', 'a'],
    ['a', 'a'],
    ['shang', 'shang'],
    ['sha5ng', 'shang'],
])
def test_tone2_to_normal(pinyin, result):
    assert tone2_to_normal(pinyin) == result

    assert to_normal(pinyin) == result
    assert to_normal(result) == result


@mark.parametrize('pinyin,v_to_u,result', [
    ['nv3', False, 'nv'],
    ['nv3', True, 'nü'],
    ['nü3', False, 'nv'],
    ['nü3', True, 'nü'],
])
def test_tone2_to_normal_with_v_to_u(pinyin, v_to_u, result):
    assert tone2_to_normal(pinyin, v_to_u=v_to_u) == result

    assert to_normal(pinyin, v_to_u=v_to_u) == result
    assert to_normal(result, v_to_u=v_to_u) == result


@mark.parametrize('pinyin,result', [
    ['zhong1', 'zhong'],
    ['an1', 'an'],
    ['yue4', 'yue'],
    ['er', 'er'],
    ['nv3', 'nv'],
    ['nü3', 'nv'],
    ['a1', 'a'],
    ['a', 'a'],
    ['shang', 'shang'],
    ['shang5', 'shang'],
])
def test_tone3_to_normal(pinyin, result):
    assert tone3_to_normal(pinyin) == result
    assert to_normal(pinyin) == result


@mark.parametrize('pinyin,v_to_u,result', [
    ['nv3', False, 'nv'],
    ['nv3', True, 'nü'],
    ['nü3', False, 'nv'],
    ['nü3', True, 'nü'],
])
def test_tone3_to_normal_with_v_to_u(pinyin, v_to_u, result):
    assert tone3_to_normal(pinyin, v_to_u=v_to_u) == result
    assert to_normal(pinyin, v_to_u=v_to_u) == result


@mark.parametrize('pinyin,result', [
    ['zhong1', 'zho1ng'],
    ['lüe4', 'lve4'],
])
def test_tone3_to_tone2(pinyin, result):
    assert tone3_to_tone2(pinyin) == result


@mark.parametrize('pinyin,v_to_u,result', [
    ['lüe4', False, 'lve4'],
    ['lüe4', True, 'lüe4'],
])
def test_tone3_to_tone2_with_v_to_u(pinyin, v_to_u, result):
    assert tone3_to_tone2(pinyin, v_to_u=v_to_u) == result


@mark.parametrize('pinyin,result', [
    ['lv', 'lv'],
    ['lü', 'lv'],
    ['lve', 'lve'],
    ['lüe', 'lve'],
    ['nv', 'nv'],
    ['nü', 'nv'],
    ['nve', 'nve'],
    ['nüe', 'nve'],
    ['shang', 'shang'],
    ['', ''],
])
@mark.parametrize('v_to_u', [False, True])
def test_tone3_to_tone2_neutral_with_v_to_u(pinyin, result, v_to_u):
    if v_to_u:
        result = result.replace('v', 'ü')
    assert tone3_to_tone2(pinyin, v_to_u=v_to_u) == result


@mark.parametrize('pinyin,strict,result', [
    ['zhōng', True, 'zh'],
    ['zhōng', False, 'zh'],

    ['zho1ng', True, 'zh'],
    ['zho1ng', False, 'zh'],

    ['zhong1', True, 'zh'],
    ['zhong1', False, 'zh'],

    ['zhong', True, 'zh'],
    ['zhong', False, 'zh'],

    ['yu', True, ''],
    ['yu', False, 'y'],
])
def test_to_initials(pinyin, strict, result):
    assert to_initials(pinyin, strict=strict) == result


@mark.parametrize('pinyin', [
    'm̄', 'm̀', 'ḿ', 'm\u0301', 'm\u030c', 'ńg', 'n\u0301', 'n\u0301g',
    'm1', 'm4', 'n2g', 'ng2', 'm', 'n', 'ng',
])
def test_to_initials_strict_syllabic_nasals(pinyin):
    assert to_initials(pinyin) == ''


def test_to_initials_non_strict_syllabic_nasal():
    assert to_initials('ng2', strict=False) == 'n'


@mark.parametrize('pinyin,strict,v_to_u,result', [
    ['zhōng', True, False, 'ong'],
    ['zhōng', False, False, 'ong'],

    ['zho1ng', True, False, 'ong'],
    ['zho1ng', False, False, 'ong'],

    ['zhong1', True, False, 'ong'],
    ['zhong1', False, False, 'ong'],

    ['zhong', True, False, 'ong'],
    ['zhong', False, False, 'ong'],

    ['nǚ', True, False, 'v'],
    ['nv', True, False, 'v'],
    ['nü', True, False, 'v'],
    ['nǚ', True, True, 'ü'],
    ['nü', True, True, 'ü'],
    ['nv', True, True, 'ü'],

    ['gui', True, False, 'uei'],
    ['gui', False, False, 'ui'],

    # 嗯/呣/唔 等鼻音节：非严格模式下整个 m/n/ng 作为韵母，
    # 严格模式下没有韵母（保持原有设计）。
    ['ńg', False, False, 'ng'],
    ['ňg', False, False, 'ng'],
    ['ǹg', False, False, 'ng'],
    ['ng', False, False, 'ng'],
    ['ńg', True, False, ''],
    ['ng', True, False, ''],
    # 控制项：单独的 m/n 行为保持不变。
    ['ń', False, False, 'n'],
    ['ḿ', False, False, 'm'],
])
def test_to_finals(pinyin, strict, v_to_u, result):
    assert to_finals(pinyin, strict=strict, v_to_u=v_to_u) == result


@mark.parametrize('pinyin,strict,result', [
    ['zhōng', True, 'ōng'],
    ['zho1ng', True, 'ōng'],
    ['zhong1', True, 'ōng'],
    ['zhōng', False, 'ōng'],
    ['yū', True, 'ǖ'],
    ['yu1', True, 'ǖ'],
    ['yū', False, 'ū'],

    ['ńg', False, 'ńg'],
    ['ńg', True, ''],
])
def test_to_finals_tone(pinyin, strict, result):
    assert to_finals_tone(pinyin, strict=strict) == result


@mark.parametrize('pinyin,strict,v_to_u,neutral_tone_with_five,result', [
    ['zhōng', True, False, False, 'o1ng'],
    ['zhong1', True, False, False, 'o1ng'],
    ['zho1ng', True, False, False, 'o1ng'],
    ['zhōng', False, False, False, 'o1ng'],
    ['zhong', False, False, True, 'o5ng'],
    ['yū', True, False, False, 'v1'],
    ['yu1', True, False, False, 'v1'],
    ['yū', True, True, False, 'ü1'],
    ['yū', False, False, False, 'u1'],
    ['yū', False, True, False, 'u1'],

    # 没有可标调的元音时，数字放在第一个字符后
    ['ńg', False, False, False, 'n2g'],
    ['ńg', True, False, False, ''],
])
def test_to_finals_tone2(pinyin, strict, v_to_u,
                         neutral_tone_with_five, result):
    assert to_finals_tone2(pinyin, strict=strict, v_to_u=v_to_u,
                           neutral_tone_with_five=neutral_tone_with_five
                           ) == result


@mark.parametrize('pinyin,strict,v_to_u,neutral_tone_with_five,result', [
    ['zhōng', True, False, False, 'ong1'],
    ['zhong1', True, False, False, 'ong1'],
    ['zho1ng', True, False, False, 'ong1'],
    ['zhōng', False, False, False, 'ong1'],
    ['zhong', False, False, True, 'ong5'],
    ['yū', True, False, False, 'v1'],
    ['yu1', True, False, False, 'v1'],
    ['yū', True, True, False, 'ü1'],
    ['yū', False, False, False, 'u1'],
    ['yū', False, True, False, 'u1'],

    ['ńg', False, False, False, 'ng2'],
    ['ňg', False, False, False, 'ng3'],
    ['ǹg', False, False, False, 'ng4'],
    ['ńg', True, False, False, ''],
])
def test_to_finals_tone3(pinyin, strict, v_to_u, neutral_tone_with_five,
                         result):
    assert to_finals_tone3(pinyin, strict=strict, v_to_u=v_to_u,
                           neutral_tone_with_five=neutral_tone_with_five
                           ) == result


# 所有拼音转换为 tone2 或 tone3 风格后，都可以再转换回原始的拼音
def test_tone_to_tone2_tone3_to_tone():
    pinyin_set = set()
    for py in pinyin_dict.pinyin_dict.values():
        pinyin_set.update(py.split(','))

    for py in pinyin_set:
        tone2 = tone_to_tone2(py)
        assert tone2_to_tone(tone2) == py
        assert to_tone(tone2) == py

        tone2_3 = tone2_to_tone3(tone2)
        assert tone3_to_tone(tone2_3) == py
        assert to_tone(tone2_3) == py

        #
        tone3 = tone_to_tone3(py)
        assert tone3_to_tone(tone3) == py
        assert to_tone(tone3) == py

        tone3_2 = tone3_to_tone2(tone3)
        assert tone2_to_tone(tone3_2) == py
        assert to_tone(tone3_2) == py


@mark.parametrize('input', [
    'lün',
    'lvn',

    'lü5n',
    'lün5',

    'lv5n',
    'lvn5',
])
def test_issue_290_1(input):
    assert to_normal(input) == 'lvn'
    assert to_normal(input, v_to_u=True) == 'lün'

    assert to_tone(input) == 'lün'

    assert to_tone2(input) == 'lvn'
    assert to_tone2(input, neutral_tone_with_five=True) == 'lv5n'
    assert to_tone2(input, v_to_u=True) == 'lün'
    assert to_tone2(input, v_to_u=True, neutral_tone_with_five=True) == 'lü5n'

    assert to_tone3(input) == 'lvn'
    assert to_tone3(input, neutral_tone_with_five=True) == 'lvn5'
    assert to_tone3(input, v_to_u=True) == 'lün'
    assert to_tone3(input, v_to_u=True, neutral_tone_with_five=True) == 'lün5'

    assert to_finals(input) == 'vn'
    assert to_finals(input, v_to_u=True) == 'ün'

    assert to_finals_tone(input) == 'ün'

    assert to_finals_tone2(input) == 'vn'
    assert to_finals_tone2(input, neutral_tone_with_five=True) == 'v5n'
    assert to_finals_tone2(input, v_to_u=True) == 'ün'
    assert to_finals_tone2(input, v_to_u=True,
                           neutral_tone_with_five=True) == 'ü5n'

    assert to_finals_tone3(input) == 'vn'
    assert to_finals_tone3(input, neutral_tone_with_five=True) == 'vn5'
    assert to_finals_tone3(input, v_to_u=True) == 'ün'
    assert to_finals_tone3(input, v_to_u=True,
                           neutral_tone_with_five=True) == 'ün5'


@mark.parametrize('input', [
    'lǘ',
    'lü2',
    'lv2',
])
def test_issue_290_2(input):
    assert to_normal(input) == 'lv'
    assert to_normal(input, v_to_u=True) == 'lü'

    assert to_tone(input) == 'lǘ'

    assert to_tone2(input) == 'lv2'
    assert to_tone2(input, v_to_u=True) == 'lü2'

    assert to_tone3(input) == 'lv2'
    assert to_tone3(input, v_to_u=True) == 'lü2'

    assert to_finals(input) == 'v'
    assert to_finals(input, v_to_u=True) == 'ü'

    assert to_finals_tone(input) == 'ǘ'

    assert to_finals_tone2(input) == 'v2'
    assert to_finals_tone2(input, v_to_u=True) == 'ü2'

    assert to_finals_tone3(input) == 'v2'
    assert to_finals_tone3(input, v_to_u=True) == 'ü2'


@mark.parametrize('input', [
    'lǘn',
    'lü2n',
    'lün2',
    'lv2n',
    'lvn2',
])
def test_issue_290_3(input):
    assert to_normal(input) == 'lvn'
    assert to_normal(input, v_to_u=True) == 'lün'

    assert to_tone(input) == 'lǘn'

    assert to_tone2(input) == 'lv2n'
    assert to_tone2(input, v_to_u=True) == 'lü2n'

    assert to_tone3(input) == 'lvn2'
    assert to_tone3(input, v_to_u=True) == 'lün2'

    assert to_finals(input) == 'vn'
    assert to_finals(input, v_to_u=True) == 'ün'

    assert to_finals_tone(input) == 'ǘn'

    assert to_finals_tone2(input) == 'v2n'
    assert to_finals_tone2(input, v_to_u=True) == 'ü2n'

    assert to_finals_tone3(input) == 'vn2'
    assert to_finals_tone3(input, v_to_u=True) == 'ün2'


@mark.parametrize('input', [
    'shang',
    'sha5ng',
    'shang5',
])
def test_issue_290_4(input):
    assert to_normal(input) == 'shang'
    assert to_normal(input, v_to_u=True) == 'shang'

    assert to_tone(input) == 'shang'

    assert to_tone2(input) == 'shang'
    assert to_tone2(input, neutral_tone_with_five=True) == 'sha5ng'
    assert to_tone2(input, v_to_u=True) == 'shang'
    assert to_tone2(input, v_to_u=True,
                    neutral_tone_with_five=True) == 'sha5ng'

    assert to_tone3(input) == 'shang'
    assert to_tone3(input, neutral_tone_with_five=True) == 'shang5'
    assert to_tone3(input, v_to_u=True) == 'shang'
    assert to_tone3(input, v_to_u=True,
                    neutral_tone_with_five=True) == 'shang5'

    assert to_finals(input) == 'ang'
    assert to_finals(input, v_to_u=True) == 'ang'

    assert to_finals_tone(input) == 'ang'

    assert to_finals_tone2(input) == 'ang'
    assert to_finals_tone2(input, neutral_tone_with_five=True) == 'a5ng'
    assert to_finals_tone2(input, v_to_u=True) == 'ang'
    assert to_finals_tone2(input, v_to_u=True,
                           neutral_tone_with_five=True) == 'a5ng'

    assert to_finals_tone3(input) == 'ang'
    assert to_finals_tone3(input, neutral_tone_with_five=True) == 'ang5'
    assert to_finals_tone3(input, v_to_u=True) == 'ang'
    assert to_finals_tone3(input, v_to_u=True,
                           neutral_tone_with_five=True) == 'ang5'
