# make ex         メンバーのソース（exercise）を全部採点
# make ex ID=B    メンバーのソースの B 担当だけ採点
# make one ID=B4  1 つの関数だけ採点（ほかの関数はプロトタイプを使う）
# make            プロトタイプ（src）を確認
# make kit        中身を抜いた配布用 member_kit.zip を作る
CC     = gcc
CFLAGS = -std=c90 -pedantic -Wall -Wextra -DPC_TEST -Iinclude
MODS   = pin output button song player app lamp
ID     =

ifneq ($(wildcard src/song.c),)
all: test_src
	./test_src $(ID)
else
all: ex
endif

ex: test_ex
	./test_ex $(ID)
one:
	@sh tools/one.sh $(ID)

test_src: test/test.c $(MODS:%=src/%.c) $(wildcard include/*.h)
	$(CC) $(CFLAGS) -Werror -o $@ test/test.c $(MODS:%=src/%.c)
test_ex: test/test.c $(MODS:%=exercise/%.c) $(wildcard include/*.h)
	$(CC) $(CFLAGS) -Wno-unused -Wno-unused-parameter -o $@ test/test.c $(MODS:%=exercise/%.c)

kit:
	sh tools/kit.sh

clean:
	rm -rf test_src test_ex build_one member_kit member_kit.zip *.exe
.PHONY: all ex one kit clean
