# bash completion for ultraf
_ultraf_complete() {
    local commands="run dev create test routes benchmark doctor security database deploy logs"
    COMPREPLY=( $(compgen -W "$commands" -- "${COMP_WORDS[COMP_CWORD]}") )
}
complete -F _ultraf_complete ultraf
