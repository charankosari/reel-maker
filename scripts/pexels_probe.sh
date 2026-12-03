#!/bin/bash
# usage: pexels_probe.sh <pexels video id>  -> prints a direct mp4 URL (older ids only).
# Newer ids: open https://www.pexels.com/video/<slug>-<id>/ with a web fetch tool and read the file URL from the page.
id=$1
for res in hd_1080_1920 hd_1080_2048 uhd_2160_3840 uhd_2160_4096 hd_720_1280 hd_1920_1080 uhd_3840_2160 hd_1280_720 hd_2560_1440 uhd_2560_1440; do for fps in 24 25 30 50 60; do
 u="https://videos.pexels.com/video-files/$id/$id-${res}_${fps}fps.mp4"
 c=$(curl -s -o /dev/null -w '%{http_code}' -r 0-0 "$u"); if [ "$c" = "206" ] || [ "$c" = "200" ]; then echo "$id $u"; exit 0; fi
done; done; echo "$id NONE"
