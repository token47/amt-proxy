#!/bin/bash

_user="admin"
_pass="Password1+"
_proxyhost="https://192.168.47.146:8880"

curl --basic -sS -u "$_user:$_pass" -d "cmd=state" -d "host=172.27.76.21" -d "port=16993" "$_proxyhost"/amtproxy

