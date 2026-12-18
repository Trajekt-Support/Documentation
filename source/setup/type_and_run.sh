#!/bin/bash
# Play a .cmds file in the terminal the way a person would: type each command, then run it for real.
#
# In the .cmds file: a line that starts with "# " is shown as a grey note. A blank line is a pause.
# Every other line is a command.
#
# Run: bash type_and_run.sh retool.cmds        (record.sh calls this inside the recording)

# about the speed of a fast typist, so a viewer can read the command while it appears
KEY_DELAY_S=0.025
AFTER_COMMAND_S=1.4

# fd 3 carries the file, so a command that reads the keyboard still gets the real terminal
while IFS= read -r line <&3; do
    if [[ -z "$line" ]]; then
        sleep 0.8
    elif [[ "$line" == "# "* ]]; then
        printf '\n\033[38;5;245m%s\033[0m\n' "$line"
        sleep 1
    else
        printf '\033[1;32m$\033[0m '
        for ((i = 0; i < ${#line}; i++)); do
            printf '%s' "${line:$i:1}"
            sleep "$KEY_DELAY_S"
        done
        sleep 0.5
        printf '\n'
        # * eval in this shell, not a subshell: a "cd" must still hold for the next command
        eval "$line"
        sleep "$AFTER_COMMAND_S"
    fi
done 3< "$1"
sleep 2
