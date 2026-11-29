#!/usr/bin/env bash
# site/preview.html = site/index.html inside the same skeleton the Artifact publish adds. Run after every edit of index.html.
cd "$(dirname "$0")/../site"
{ printf '%s' '<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><style>:root{color-scheme:light;padding:env(safe-area-inset-top,0px) 0 env(safe-area-inset-bottom,0px)}body{margin:0;font:14px system-ui}img{max-width:100%}[hidden]{display:none!important}</style></head><body>'; cat index.html; printf '%s' '</body></html>'; } > preview.html
