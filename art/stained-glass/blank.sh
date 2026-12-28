cd /home/claude/glass/blank; for f in ../*.py ../*.so ../*.pkl ../*.parts ../*.npz ../*.npy ../*.c; do [ -e "$f" ] && ln -sf "$f" . ; done
export NOINS=1; for i in 0 1 2 3 4 5 6 7 8 9 10 11 12; do python3 wins.py $i >> blank.log 2>&1; done; echo BLANK DONE >> blank.log
