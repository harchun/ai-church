# 全品質建置並打包：bash all.sh a b c
cd /home/claude/zoo
for n in "$@"; do python3 build.py $n > log_$n.txt 2>&1; tail -1 log_$n.txt; python3 pack.py $n; done
