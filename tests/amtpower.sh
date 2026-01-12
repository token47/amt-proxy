#!/bin/bash

_user="admin"
_pass="Password1+"
_amthost="https://172.27.76.21:16993"

curl --digest --insecure -sS -u "$_user:$_pass" "$_amthost"/remote.htm | \
    sed -e 's/^.*>Power state: \([[:alpha:]]\+\)<.*$/\1/; t; s/^<INPUT TYPE=hidden NAME="t" value="\(.*\)">$/\1/; t; d' | \
    ( read _t; read _status; echo "Current power status: $_status"; echo "got t=$_t"; \
      curl --digest --insecure -u "$_user:$_pass" --data-urlencode "t=$_t" -d "amt_html_rc_radio_group=2" -d "amt_html_rc_boot_special=1" "$_amthost"/remoteform )

