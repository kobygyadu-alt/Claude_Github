#!/bin/bash
# prep-fish.sh <tilapia photo 1728x2304> <output>: removes the napkin corner, dims the table round the bowl, warms the light
set -e; T=$(mktemp -d)
convert "$1" -flop \( +clone -crop 260x120+1480+765 +repage -blur 0x22 \) -geometry +1480+765 -composite -evaluate multiply .62 $T/p.png &
convert -size 1728x2304 xc:black -fill white -draw "rectangle 1330,0 1728,930" -blur 0x55 -fill black -draw "ellipse 865,1273 787,692 0,360" -blur 0x3 $T/m.png &
convert -size 1728x2304 xc:'gray(42%)' -fill white -draw "ellipse 865,1273 775,680 0,360" -draw "polygon 520,1840 640,1990 800,1950 900,1700" -blur 0x5 $T/v.png & wait
convert "$1" $T/p.png $T/m.png -composite $T/v.png -compose multiply -composite -channel R -evaluate multiply 1.05 -channel B -evaluate multiply .90 +channel -modulate 104,106 -quality 93 "$2"
rm -r $T
