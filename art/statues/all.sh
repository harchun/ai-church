cd /home/claude/statue
for q in "moses -34" "peter -14" "paul -18" "david -30" "isaiah -10" "elijah -18" "john 14" "andrew -8"; do set -- $q; [ -s /home/claude/cg/st_$1.png ] || python3 cst.py $1 W=1300 H=1700 S=40 yaw=$2 L=d h=1.9 cz=1.32 out=/home/claude/cg/st_$1.png 2>&1 | grep "png "; done; echo STATUES DONE
