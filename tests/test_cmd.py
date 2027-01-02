#!/usr/bin/env python
# -*- coding: utf-8 -*-

from __future__ import unicode_literals

import io
import logging
import sys
import warnings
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
    assert options.separator is None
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


@mark.parametrize('argv, text, expected', [
    ([], '--help', '--help'),
    ([], '--', '--'),
    (['-s', 'NORMAL'], '-hello', '-hello'),
    (['--', 'first'], '--help', 'first\n--help'),
    (['-s', 'NORMAL', '中文'], '--help', 'zhong wen\n--help'),
    (['中文', '-s', 'NORMAL'], '世界', 'zhong wen\nshi jie'),
    (['中文', '-m'], '--help', 'zhōng,zhòng wén\n--help'),
])
def test_pipe_treats_dashes_as_text(redirected, monkeypatch, argv,
                                   text, expected):
    stdout, stderr = redirected
    args = ['pypinyin'] + argv
    if runner.PY2:
        args = [arg.encode('utf-8') for arg in args]
    monkeypatch.setattr(sys, 'argv', args)
    monkeypatch.setattr(sys, 'stdin', io.StringIO(text))
    with warnings.catch_warnings():
        warnings.simplefilter('error', UnicodeWarning)
        runner.main()
    assert stdout.getvalue() == expected + '\n'
    assert stderr.getvalue() == ''


def test_runner_requires_hans_when_stdin_empty(redirected, monkeypatch):
    stdout, stderr = redirected
    monkeypatch.setattr(sys, 'argv', ['pypinyin'])
    monkeypatch.setattr(sys, 'stdin', io.StringIO(''))

    with raises(SystemExit) as caught:
        runner.main()

    assert caught.value.code == 2
    assert stdout.getvalue() == ''
    assert 'hans' in stderr.getvalue()


@mark.parametrize('flag', [
    '-h', '--help', '-V', '--version', '-mh', '-mV', '--hel', '--ver',
])
def test_runner_info_flags_do_not_read_stdin(redirected, monkeypatch, flag):
    stdout, stderr = redirected

    class UnreadableStdin(object):
        def isatty(self):
            return False

        def read(self):
            raise AssertionError('stdin should not be read')

    monkeypatch.setattr(sys, 'argv', ['pypinyin', flag])
    monkeypatch.setattr(sys, 'stdin', UnreadableStdin())

    with raises(SystemExit) as caught:
        runner.main()

    assert caught.value.code == 0
    assert stdout.getvalue() or stderr.getvalue()


@mark.parametrize('text', ['--help', '--version'])
def test_runner_info_text_after_end_of_options(redirected, monkeypatch, text):
    stdout, stderr = redirected
    monkeypatch.setattr(sys, 'argv', ['pypinyin', '--', text])

    runner.main()

    assert stdout.getvalue() == text + '\n'
    assert stderr.getvalue() == ''


@mark.parametrize('argv, text, expected', [
    (['to-tone'], '--help', '--help\n'),
    (['to-tone'], 'hao3', 'hǎo\n'),
    (['to-tone', 'hao3'], '--help', 'hǎo\n--help\n'),
])
def test_toneconvert_pipe_treats_dashes_as_text(redirected, monkeypatch,
                                                argv, text, expected):
    stdout, stderr = redirected
    monkeypatch.setattr(sys, 'stdin', io.StringIO(text))

    toneconvert.main(argv)

    assert stdout.getvalue() == expected
    assert stderr.getvalue() == ''


def test_toneconvert_requires_inputs_when_stdin_empty(redirected, monkeypatch):
    stdout, stderr = redirected
    monkeypatch.setattr(sys, 'stdin', io.StringIO(''))

    with raises(SystemExit) as caught:
        toneconvert.main(['to-tone'])

    assert caught.value.code == 2
    assert stdout.getvalue() == ''
    assert 'inputs' in stderr.getvalue()


@mark.parametrize('argv', [['--help'], ['to-tone', '--help']])
def test_toneconvert_help_does_not_read_stdin(redirected, monkeypatch, argv):
    stdout, stderr = redirected

    class UnreadableStdin(object):
        def isatty(self):
            return False

        def read(self):
            raise AssertionError('stdin should not be read')

    monkeypatch.setattr(sys, 'stdin', UnreadableStdin())

    with raises(SystemExit) as caught:
        toneconvert.main(argv)

    assert caught.value.code == 0
    assert stdout.getvalue() or stderr.getvalue()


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


@mark.parametrize('args,expected', [
    (['-p', '', '音乐  重庆。'], 'yīnyuè  chóngqìng。\n'),
    (['-p', '-', '你好'], 'nǐ-hǎo\n'),
    (['--separator', '/', '你好'], 'nǐ/hǎo\n'),
    (['-m', '-p', '/', '重山'], 'zhòng,chóng,tóng/shān\n'),
    (['-f', 'slug', '-p', '', '你好'], 'nǐhǎo\n'),
])
def test_runner_separator(redirected, monkeypatch, args, expected):
    stdout, stderr = redirected
    monkeypatch.setattr(sys, 'argv', ['pypinyin'] + args)

    runner.main()

    assert stdout.getvalue() == expected
    assert stderr.getvalue() == ''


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


@mark.parametrize('text,expected', [
    ('重庆 银行', 'chóngqìng yínháng'),
    ('重庆  银行！', 'chóngqìng  yínháng！'),
    (' 重庆 A1 银行！ ', ' chóngqìng A1 yínháng！ '),
    ('重庆\t银行', 'chóngqìng\tyínháng'),
])
def test_slug_preserves_whitespace(redirected, monkeypatch, text, expected):
    stdout, stderr = redirected
    monkeypatch.setattr(sys, 'argv', [
        'pypinyin', '-f', 'slug', '--separator=', text,
    ])
    runner.main()
    assert stdout.getvalue() == expected + '\n'
    assert stderr.getvalue() == ''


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
