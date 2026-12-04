# -*- coding: utf-8 -*-
"""Print shell completion definitions for the pypinyin command."""
from __future__ import unicode_literals

from argparse import ArgumentParser
import sys

from pypinyin.runner import get_parser


_BASH = """\
_pypinyin_complete() {
    local cur=${COMP_WORDS[COMP_CWORD]} prev=${COMP_WORDS[COMP_CWORD-1]}
    local word choices prefix='' i
    COMPREPLY=()
    for ((i=1; i<COMP_CWORD; i++)); do
        [[ ${COMP_WORDS[i]} == -- ]] && return
    done
    if [[ $prev == = && $COMP_CWORD -ge 2 ]]; then
        prev=${COMP_WORDS[COMP_CWORD-2]}
    elif [[ $cur == = ]]; then
        cur=''
    elif [[ $cur == --*=* ]]; then
        prev=${cur%%=*}
        prefix="$prev="
        cur=${cur#*=}
    fi
    case "$prev" in
@CASES@
        *) [[ $cur == -* && -z $prefix ]] || return
           choices='@OPTIONS@' ;;
    esac
    for word in $choices; do
        [[ $word == "$cur"* ]] && COMPREPLY+=("$prefix$word")
    done
    return 0
}
complete -F _pypinyin_complete pypinyin"""

_POWERSHELL = """\
Register-ArgumentCompleter -Native -CommandName pypinyin -ScriptBlock {
    param($wordToComplete, $commandAst, $cursorPosition)
    $previous = @($commandAst.CommandElements | Where-Object {
        $_.Extent.EndOffset -le ($cursorPosition - $wordToComplete.Length)
    } | ForEach-Object { $_.Extent.Text })
    if ($previous -contains '--') { return }
    $option = $previous[-1]
    $prefix = ''
    if ($wordToComplete -match '^(--[^=]+)=(.*)$') {
        $option = $matches[1]
        $prefix = $option + '='
        $wordToComplete = $matches[2]
    }
    $choices = @{
%s
    }
    if ($choices.ContainsKey($option)) {
        $values = $choices[$option]
    } elseif (!$prefix -and $wordToComplete.StartsWith('-')) {
        $values = @(%s)
    } else { return }
    foreach ($value in $values) {
        if ($value.StartsWith($wordToComplete, [StringComparison]::OrdinalIgnoreCase)) {
            [System.Management.Automation.CompletionResult]::new(
                $prefix + $value, $value, 'ParameterValue', $value)
        }
    }
}"""


def completion_script(shell):
    # Use argparse's option strings and choices so style names and aliases
    # stay in sync with the installed version of the command.
    actions = [a for a in get_parser()._actions if a.option_strings]
    options = [option for a in actions for option in a.option_strings]
    arguments = [a for a in actions if a.nargs != 0]
    if shell == 'bash':
        cases = ["        %s) choices='%s' ;;" % (
            '|'.join(a.option_strings), ' '.join(sorted(a.choices or ())))
            for a in arguments]
        return _BASH.replace('@CASES@', '\n'.join(cases)).replace(
            '@OPTIONS@', ' '.join(options))

    def ps_list(values):
        return ', '.join("'%s'" % value.replace("'", "''") for value in values)

    entries = ["        '%s' = @(%s)" % (option, ps_list(sorted(a.choices or ())))
               for a in arguments for option in a.option_strings]
    return _POWERSHELL % ('\n'.join(entries), ps_list(options))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('shell', choices=['bash', 'powershell'])
    script = completion_script(parser.parse_args().shell) + '\n'
    # Bash also needs LF when the generator is run by Python on Windows.
    getattr(sys.stdout, 'buffer', sys.stdout).write(script.encode('ascii'))


if __name__ == '__main__':
    main()
