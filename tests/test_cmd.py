#!/usr/bin/env python
# -*- coding: utf-8 -*-

from __future__ import unicode_literals

import io
import logging
import sys
from pypinyin.compat import SUPPORT_UCS4
from pypinyin import runner
from pypinyin.tools import toneconvert
from pytest import fixture, mark, raises


class Buffer(object):
    def __init__(self):
        self._data = []

    def write(self, data):
        self._data.append(data)


def test_runner_default():
    options = runner.get_parser().parse_args(['你好'])
    assert options.func == 'pinyin'
    assert options.style == 'zh4ao'
    assert options.separator == '-'
    assert not options.heteronym
    assert options.hans == ['你好']
    assert options.errors == 'default'


def test_runner_custom():
    options = runner.get_parser().parse_args([
        '--func', 'slug', '--style', 'zhao', '--separator', ' ',
        '--errors', 'ignore', '--heteronym', '你好啊'])
    assert options.func == 'slug'
    assert options.style == 'zhao'
    assert options.separator == ' '
    assert options.errors == 'ignore'
    assert options.heteronym
    assert options.hans == ['你好啊']


@mark.parametrize('option', ['-h', '--help', '-V', '--version'])
def test_runner_information_does_not_read_stdin(redirected, monkeypatch, option):
    class UnreadableInput(io.StringIO):
        def read(self, *args):
            raise AssertionError('informational options must not read stdin')

    monkeypatch.setattr(sys, 'stdin', UnreadableInput())
    monkeypatch.setattr(sys, 'argv', ['pypinyin', option])

    with raises(SystemExit) as caught:
        runner.main()

    assert caught.value.code == 0
    assert redirected[0].getvalue()


@mark.parametrize('text', ['--help', '--version'])
def test_runner_information_after_end_of_options_is_text(
        redirected, monkeypatch, text):
    monkeypatch.setattr(sys, 'argv', ['pypinyin', '--', text])

    runner.main()

    assert redirected[0].getvalue() == text + '\n'


@fixture
def redirected(monkeypatch):
    """把标准输入输出重定向到调用者自己的流。"""
    stdout, stderr = io.StringIO(), io.StringIO()
    monkeypatch.setattr(sys, 'stdin', io.StringIO(''))
    monkeypatch.setattr(sys, 'stdout', stdout)
    monkeypatch.setattr(sys, 'stderr', stderr)
    monkeypatch.setattr(sys, 'argv', ['pypinyin', '你好'])
    previous_disable = logging.root.manager.disable
    try:
        yield stdout, stderr
    finally:
        logging.disable(previous_disable)


@mark.parametrize('func_name,expected', [
    ('pinyin', 'nǐ hǎo\n'),
    ('slug', 'nǐ-hǎo\n'),
])
def test_runner_restores_redirected_streams(redirected, monkeypatch,
                                            func_name, expected):
    stdout, stderr = redirected
    previous_disable = logging.root.manager.disable
    monkeypatch.setattr(sys, 'argv', ['pypinyin', '-f', func_name, '你好'])

    runner.main()

    assert sys.stdout is stdout
    assert sys.stderr is stderr
    assert stdout.getvalue() == expected
    assert stderr.getvalue() == ''
    assert logging.root.manager.disable == previous_disable


@mark.parametrize('error_type', [ValueError, KeyboardInterrupt])
def test_runner_restores_streams_on_error(redirected, monkeypatch,
                                          error_type):
    stdout, stderr = redirected
    previous_disable = logging.root.manager.disable
    error = error_type('conversion failed')

    def pinyin(*args, **kwargs):
        print('converter noise')
        sys.stderr.write('converter diagnostic')
        raise error

    monkeypatch.setattr(runner.pypinyin, 'pinyin', pinyin)

    with raises(error_type) as caught:
        runner.main()

    assert caught.value is error
    assert sys.stdout is stdout
    assert sys.stderr is stderr
    assert stdout.getvalue() == ''
    assert stderr.getvalue() == ''
    assert logging.root.manager.disable == previous_disable


@mark.parametrize('args,output', [
    [['to-normal', 'yí,yì'], ['yi,yi', '\n']],
    [['to-tone', 'yi2,yi4'], ['yí,yì', '\n']],
    [['to-tone', 'hao3'], ['hǎo', '\n']],
    [['to-tone', 'zhong4 xin1'], ['zhòng xīn', '\n']],
    [['to-tone2', 'hǎo'], ['ha3o', '\n']],
    [['to-tone3', 'hǎo'], ['hao3', '\n']],
])
def test_toneconvert_default(args, output):
    buf = Buffer()
    sys.stdout = sys.stderr = buf
    toneconvert.main(args)
    sys.stdout = sys.__stdout__
    sys.stderr = sys.__stderr__

    assert buf._data == output


@mark.skipif(not SUPPORT_UCS4, reason='dont support ucs4')
@mark.parametrize('args,output', [
    [['to-normal', 'm̄, ḿ, m̀, ê̄, ế, ê̌'], ['m, m, m, ê, ê, ê', '\n']],
    [['to-tone', 'm1, m2, m4, ê1, ê2, ê3'], ['m̄, ḿ, m̀, ê̄, ế, ê̌', '\n']],
    [['to-tone2', 'm̄, ḿ, m̀, ê̄, ế, ê̌'], ['m1, m2, m4, ê1, ê2, ê3', '\n']],
    [['to-tone3', 'm̄, ḿ, m̀, ê̄, ế, ê̌'], ['m1, m2, m4, ê1, ê2, ê3', '\n']],
])
def test_toneconvert_nme(args, output):
    buf = Buffer()
    sys.stdout = sys.stderr = buf
    toneconvert.main(args)
    sys.stdout = sys.__stdout__
    sys.stderr = sys.__stderr__

    assert buf._data == output


if __name__ == '__main__':
    import pytest
    pytest.cmdline.main()
