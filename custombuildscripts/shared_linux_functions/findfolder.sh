#!/bin/bash

#!/bin/bash

# Prints a message through the ECHO_* helpers if they are loaded (INITSHARED set), plain echo otherwise
# $1 = type (INFO | OK | ERROR), $2 = text, $3 = "NOLF" to suppress the line feed (INFO only)
function FINDFOLDER_MSG
{
    local type=$1 text=$2 nolf=$3

    if [ -n "${INITSHARED+x}" ]; then
      case "${type}" in
        OK)    ECHO_OK "${text}" ;;
        ERROR) ECHO_ERROR "${text}" ;;
        *)     ECHO "${text}" "${nolf}" ;;
      esac
    else
      case "${type}" in
        ERROR) echo "[Error] ${text}" ;;
        *)     echo "[ Info ] ${text}" ;;
      esac
    fi
}

function FINDFOLDER
{
    # $1 = file to search for
    # $2 = name of the variable to set with the found folder
    # $3 = screen text
    # $4 = folders to search (optional, space separated, replaces the default folders)
    # $5 = extra folders (optional, space separated, searched first, in addition to $4 / the defaults)
    #
    # Lookup order: environment variable $2 -> cache file -> folder search

    local PAR_SEARCHFILE=$1
    local PAR_VARNAME=$2
    local PAR_MSGTEXT=$3
    local PAR_SEARCHFOLDERS=$4
    local PAR_EXTRAFOLDERS=$5
    local -a SEARCHFOLDERS=() EXTRAFOLDERS=()
    local f foundfile path cachefile

    if ! [[ "${PAR_VARNAME}" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]]; then
      FINDFOLDER_MSG ERROR "Invalid variable name '${PAR_VARNAME}', aborting!"
      exit 1
    fi

    # 1. Variable already set (e.g. by the caller) and the file is really in there
    path=${!PAR_VARNAME:-}
    if [ -n "${path}" ] && [ -f "${path}/${PAR_SEARCHFILE}" ]; then
      export "${PAR_VARNAME}"
      FINDFOLDER_MSG OK "Found ${PAR_MSGTEXT} at ${path} (from environment variable ${PAR_VARNAME})"
      return 0
    fi

    # 2. Cache file (ignored and removed if it points to a folder without the file)
    cachefile="${HOME}/cached_${PAR_VARNAME}_${PAR_SEARCHFILE}"
    if [ -f "${cachefile}" ]; then
      read -r path < "${cachefile}"
      if [ -n "${path}" ] && [ -f "${path}/${PAR_SEARCHFILE}" ]; then
        printf -v "${PAR_VARNAME}" '%s' "${path}"
        export "${PAR_VARNAME}"
        FINDFOLDER_MSG OK "Found ${PAR_MSGTEXT} at ${path} (cached)"
        return 0
      fi
      FINDFOLDER_MSG INFO "Cached folder for ${PAR_MSGTEXT} is outdated, searching again"
      rm -f "${cachefile}"
    fi

    # 3. Build the search list: extra folders first, then the given folders or the defaults
    if [ -n "${PAR_EXTRAFOLDERS}" ]; then
      read -ra EXTRAFOLDERS <<< "${PAR_EXTRAFOLDERS}"
      SEARCHFOLDERS+=("${EXTRAFOLDERS[@]}")
    fi

    if [ -n "${PAR_SEARCHFOLDERS}" ]; then
      read -ra EXTRAFOLDERS <<< "${PAR_SEARCHFOLDERS}"
      SEARCHFOLDERS+=("${EXTRAFOLDERS[@]}")
    else
      for f in "/mnt/c/Development/Orca/Development" "/media/c/Development/Orca/Development"; do
        [ -d "${f}" ] && SEARCHFOLDERS+=("${f}")
      done
      SEARCHFOLDERS+=("${HOME}" "/media" "/mnt")
    fi

    FINDFOLDER_MSG INFO "Searching ${PAR_MSGTEXT} at ${SEARCHFOLDERS[*]}"

    for f in "${SEARCHFOLDERS[@]}"; do
      FINDFOLDER_MSG INFO "Searching ${PAR_SEARCHFILE} at ${f}" "NOLF"

      foundfile=$(find -L "${f}" -readable -name "${PAR_SEARCHFILE}" -type f -print -quit 2>/dev/null)
      if [ -n "${foundfile}" ]; then
        path=$(dirname "${foundfile}")
        printf -v "${PAR_VARNAME}" '%s' "${path}"
        export "${PAR_VARNAME}"
        printf '%s\n' "${path}" > "${cachefile}"
        FINDFOLDER_MSG OK "Found ${PAR_MSGTEXT} at ${path}"
        return 0
      fi
    done

    FINDFOLDER_MSG ERROR "No folder found for ${PAR_MSGTEXT} in ${SEARCHFOLDERS[*]}, aborting!"
    exit 1
}



function FINDFOLDERold
{
    # $1 = File to Search for, without .nfo extension
    # $2 = Variable to set with found path
    # $3 = Screen Text
    # $4 Folder to search (optional, space separated list)

    local PAR_SEARCHFILE=$1
    local PAR_VARNMAME=$2
    local PAR_MSGTEXT=$3
    local PAR_SEARCHFOLDERS=$4
    local -a SEARCHFOLDERS=()
    local f foundfile path cachefile

    if [ -n "${PAR_SEARCHFOLDERS}" ]; then
      read -ra SEARCHFOLDERS <<< "${PAR_SEARCHFOLDERS}"
    else
      if [ -d "/mnt/c/Development/Orca/Development" ]; then
        SEARCHFOLDERS+=("/mnt/c/Development/Orca/Development")
      fi
      if [ -d "/media/c/Development/Orca/Development" ]; then
        SEARCHFOLDERS+=("/media/c/Development/Orca/Development")
      fi
      SEARCHFOLDERS+=("${HOME}" "/media" "/mnt")
    fi

    if [ -z "${INITSHARED+x}" ]; then
      echo "[ Info ] Searching ${PAR_MSGTEXT} at ${SEARCHFOLDERS[*]}"
    fi

    cachefile="$HOME/cached_${PAR_VARNMAME}_${PAR_SEARCHFILE}"
    if [[ -f "${cachefile}" ]]; then
        read -r path < "${cachefile}"
        printf -v "${PAR_VARNMAME}" '%s' "${path}"
        export "${PAR_VARNMAME}"
        if [ -z "${INITSHARED+x}" ]; then
          echo "[ Info ] Found ${PAR_MSGTEXT} at ${path} (cached)"
        else
          ECHO_OK "Found ${PAR_MSGTEXT} at ${path} (cached)"
        fi
        return
    fi

    for f in "${SEARCHFOLDERS[@]}"
    do
      if [ -n "${INITSHARED+x}" ]; then
        ECHO "Searching ${PAR_SEARCHFILE} at ${f}" "NOLF"
      else
        echo "[ Info ] Searching ${PAR_SEARCHFILE} at ${f}"
      fi

      foundfile=$(find -L "${f}" -readable -name "${PAR_SEARCHFILE}" -type f -print -quit 2>/dev/null)
      if [ -n "${foundfile}" ] ; then
        path=$(dirname "${foundfile}")
        printf -v "${PAR_VARNMAME}" '%s' "${path}"
        export "${PAR_VARNMAME}"
        if [ -z "${INITSHARED+x}" ]; then
          echo "[ Info ] Found ${PAR_MSGTEXT} at ${path}"
        else
          ECHO_OK "Found ${PAR_MSGTEXT} at ${path}"
        fi
        echo "${path}" > "${cachefile}"
        return
      fi
    done

    if [ -z "${INITSHARED+x}" ]; then
      echo "[Error] No Folder found for ${PAR_MSGTEXT} in ${SEARCHFOLDERS[*]}, aborting!"
    else
      ECHO_ERROR "No Folder found for ${PAR_MSGTEXT} in ${SEARCHFOLDERS[*]}, aborting!"
    fi
    exit 1
}



