# -*- coding: utf-8 -*-
from __future__ import unicode_literals

import os
import subprocess
try:
    from shutil import which
except ImportError:  # Python 2
    from distutils.spawn import find_executable as which

from pytest import mark

from pypinyin.runner import get_parser
from pypinyin.tools.completion import completion_script


def test_cli_options_and_choices_are_available():
    parser = get_parser()
    for shell in ('bash', 'powershell'):
        script = completion_script(shell)
        for action in parser._actions:
            for option in action.option_strings:
                assert option in script
            for choice in action.choices or ():
                assert choice in script


@mark.skipif(not which('bash'), reason='requires Bash')
def test_bash_completes_options_and_values():
    probe = r"""
    check() {
        local expected="$1"
        shift
        COMP_WORDS=(pypinyin "$@")
        COMP_CWORD=$((${#COMP_WORDS[@]} - 1))
        _pypinyin_complete
        [[ "${COMPREPLY[*]}" == "$expected" ]] || exit 1
    }
    check '--style' --st
    check 'TONE TONE2 TONE3' -s TONE
    check 'ignore' --errors = ig
    check 'slug' --func s
    check '' -- --st
    check '' -p -
    """
    env = dict(os.environ, BASH_ENV='')
    subprocess.check_call(['bash', '-c', completion_script('bash') + probe],
                          env=env)


@mark.skipif(not which('pwsh'), reason='requires PowerShell')
def test_powershell_completes_native_arguments():
    # Use an installed native command so TabExpansion2 can resolve it without
    # installing the pypinyin console entry point in the test environment.
    script = completion_script('powershell').replace(
        '-CommandName pypinyin ', '-CommandName whoami ')
    probe = """
    function Check($line, $expected) {
        $items = (TabExpansion2 $line $line.Length).CompletionMatches.CompletionText
        if (($items -join ' ') -cne $expected) { exit 1 }
    }
    Check 'whoami --st' '--style'
    Check 'whoami -f s' 'slug'
    Check 'whoami --errors=ig' '--errors=ignore'
    Check 'whoami --style TONE' 'TONE TONE2 TONE3'
    """
    subprocess.check_call(['pwsh', '-NoProfile', '-NonInteractive', '-Command',
                           script + probe])
