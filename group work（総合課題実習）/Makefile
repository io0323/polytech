# make one ID=B4  1 つの関数だけ採点（ほかの関数は完成版を使う）
# make ex         練習用（exercise）を全部採点
# make ex ID=B    練習用の B 担当だけ採点
# make            完成版（src）を確認
# make hew        HEW に入れる一式を hew/ に作る（Shift_JIS）
CC     = gcc
CFLAGS = -std=c90 -pedantic -Wall -Wextra -DPC_TEST -Iinclude
MODS   = output button song player app lamp
ID     =

all: test_src
	./test_src $(ID)
ex: test_ex
	./test_ex $(ID)
one:
	@sh tools/one.sh $(ID)

test_src: test/test.c src/pin.c $(MODS:%=src/%.c) $(wildcard include/*.h)
	$(CC) $(CFLAGS) -Werror -o $@ test/test.c src/pin.c $(MODS:%=src/%.c)
test_ex: test/test.c src/pin.c $(MODS:%=exercise/%.c) $(wildcard include/*.h)
	$(CC) $(CFLAGS) -Wno-unused -Wno-unused-parameter -o $@ test/test.c src/pin.c $(MODS:%=exercise/%.c)

hew:
	mkdir -p hew
	for f in src/*.c include/*.h; do iconv -f UTF-8 -t SHIFT_JIS $$f | awk '{printf "%s\r\n", $$0}' > hew/$$(basename $$f) || exit 1; done

clean:
	rm -rf test_src test_ex build_one hew *.exe
.PHONY: all ex one hew clean
