#!/usr/bin/env python
# -*- coding: utf-8 -*-
from __future__ import unicode_literals

import copy
try:
    from importlib import reload
except ImportError:
    pass
import os
import sys

import pytest


@pytest.fixture(scope='function')
def cleanup():
    _clean()
    try:
        yield
    finally:
        _clean()


def _clean():
    for module in copy.copy(sys.modules):
        if module.startswith('pypinyin'):
            sys.modules.pop(module, None)


def test_env(cleanup):
    os.environ['PYPINYIN_NO_PHRASES'] = 'true'
    import pypinyin.core  # noqa

    assert pypinyin.core.PHRASES_DICT == {}
    assert pypinyin.core.seg('北京') == ['北京']


def test_incremental_dict_loading(cleanup, monkeypatch):
    from pypinyin import (
        lazy_pinyin, load_phrases_dict, load_single_dict, Style
    )
    from pypinyin.seg import mmseg

    trained = []
    train = mmseg.seg.train

    def record_training(words):
        words = list(words)
        trained.extend(words)
        train(words)

    monkeypatch.setattr(mmseg.seg, 'train', record_training)
    load_single_dict({ord('单'): 'shàn'})
    assert lazy_pinyin('单') == ['shan']
    assert not trained

    load_phrases_dict({'小行': [['xiǎo'], ['háng']]})
    load_phrases_dict({'小行家': [['xia3o'], ['ha2ng'], ['jia1']]},
                      style='tone2')
    assert trained == ['小行', '小行家']
    text = '小行家小行重庆'
    assert list(mmseg.seg.cut(text)) == ['小行家', '小行', '重庆']
    assert lazy_pinyin(text, style=Style.TONE) == [
        'xiǎo', 'háng', 'jiā', 'xiǎo', 'háng', 'chóng', 'qìng']


def test_load_phrase_pairs(cleanup):
    from pypinyin import lazy_pinyin, load_phrases_dict

    pairs = iter([('小行', [['xiǎo'], ['háng']])])
    load_phrases_dict(pairs)
    assert lazy_pinyin('小行') == ['xiao', 'hang']


def test_no_copy(cleanup):
    """ 禁用copy操作的测试 """
    import pypinyin.core  # noqa

    assert pypinyin.core.PINYIN_DICT is not pypinyin.pinyin_dict.pinyin_dict

    os.environ['PYPINYIN_NO_DICT_COPY'] = 'true'
    reload(pypinyin.constants)
    assert pypinyin.constants.PINYIN_DICT is pypinyin.pinyin_dict.pinyin_dict
