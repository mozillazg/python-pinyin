# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from pypinyin.constants import Style
from pypinyin.converter import DefaultConverter, UltimateConverter


def test_pre_convert_style_return_value():
    class A(DefaultConverter):
        def pre_convert_style(self, han, orig_pinyin, style, strict, **kwargs):
            return 'test'

    han = '测试'
    assert DefaultConverter().convert(
        han, Style.TONE2, False, 'ignore', True) == [['ce4'], ['shi4']]
    assert A().convert(
        han, Style.TONE2, False, 'ignore', True) == [['test'], ['test']]


def test_post_convert_style_return_value():
    class A(DefaultConverter):
        def post_convert_style(self, han, orig_pinyin, converted_pinyin,
                               style, strict, **kwargs):
            return 'test'

    han = '测试'
    assert DefaultConverter().convert(
        han, Style.TONE2, False, 'ignore', True) == [['ce4'], ['shi4']]
    assert A().convert(
        han, Style.TONE2, False, 'ignore', True) == [['test'], ['test']]


def test_pre_handle_nopinyin_return_value():
    class A(DefaultConverter):
        def pre_handle_nopinyin(self, chars, style, heteronym, errors,
                                strict, **kwargs):
            return 'abc'

    han = 'test'
    assert DefaultConverter().convert(
        han, Style.TONE2, False, 'default', True) == [['test']]
    assert A().convert(
        han, Style.TONE2, False, 'default', True) == [['abc']]


def test_post_handle_nopinyin_return_value():
    class A(DefaultConverter):
        def post_handle_nopinyin(self, chars, style, heteronym, errors,
                                 strict, pinyin, **kwargs):
            return 'abc'

    han = 'test'
    assert DefaultConverter().convert(
        han, Style.TONE2, False, 'default', True) == [['test']]
    assert A().convert(
        han, Style.TONE2, False, 'default', True) == [['abc']]


def test_post_pinyin_return_value_single_pinyin():
    class A(DefaultConverter):
        def post_pinyin(self, han, heteronym, pinyin, **kwargs):
            return {
                '测': [['zhāo']],
                '试': [['yáng']],
                '测试': [['zhāo'], ['yáng']],
            }[han]

    han = '测试'
    assert DefaultConverter().convert(
        han, Style.TONE3, False, 'ignore', True) == [['ce4'], ['shi4']]
    assert A().convert(
        han, Style.TONE3, False, 'ignore', True) == [['zhao1'], ['yang2']]


def test_post_pinyin_return_value_phrase_pinyin():
    class A(DefaultConverter):
        def post_pinyin(self, han, heteronym, pinyin, **kwargs):
            return {
                '北': [['zhāo']],
                '京': [['yáng']],
                '北京': [['zhāo'], ['yáng']],
            }[han]

    han = '北京'
    assert DefaultConverter().convert(
        han, Style.TONE3, False, 'ignore', True) == [['bei3'], ['jing1']]
    assert A().convert(
        han, Style.TONE3, False, 'ignore', True) == [['zhao1'], ['yang2']]


def test_unknown_han_not_passed_to_post_pinyin_or_convert_style():
    post_pinyin_calls = []
    convert_style_calls = []

    class A(DefaultConverter):
        def post_pinyin(self, han, heteronym, pinyin, **kwargs):
            post_pinyin_calls.append((han, [list(x) for x in pinyin]))
            # Every entry must be a non-empty list aligned with han
            assert len(han) == len(pinyin)
            assert all(x and x[0] for x in pinyin)
            return None

        def pre_convert_style(self, han, orig_pinyin, style, strict, **kwargs):
            convert_style_calls.append((han, orig_pinyin))
            return None

    converter = A()
    assert converter.convert(
        '鿅不对', Style.TONE3, False, 'ignore', True) == [['bu2'], ['dui4']]
    assert post_pinyin_calls == [('不对', [['bú'], ['duì']])]
    assert convert_style_calls == [('不', 'bú'), ('对', 'duì')]


def test_unknown_han_with_initials_and_errors():
    converter = DefaultConverter()
    assert converter.convert(
        '鿅啊', Style.INITIALS, False, 'ignore', True) == [['']]
    assert converter.convert(
        '鿅啊', Style.INITIALS, False, 'default', True) == [['鿅'], ['']]
    assert converter.convert(
        '不鿅', Style.TONE3, False, 'replace', True) == [['bu4'], ['9fc5']]
    assert converter.convert(
        '鿅不对', Style.TONE3, False, lambda _: ['a', 'b'], True) == [
            ['a'], ['b'], ['bu2'], ['dui4']]


def test_unknown_han_with_neutral_tone_with_five():
    converter = UltimateConverter(neutral_tone_with_five=True)
    assert converter.convert(
        '鿅不对', Style.TONE3, False, 'default', True) == [
            ['鿅'], ['bu2'], ['dui4']]
