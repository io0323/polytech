#!/bin/sh
# 1 つの関数だけを採点する。使い方：sh tools/one.sh B4
# プロトタイプ（src）の中の 1 関数を、練習用（exercise）の中身に入れ替えてテストする
ID="$1"
case "$ID" in
E13) echo "E13 は実機で時間を測る関数です"; exit 2 ;;
[A-F][1-9]|[A-F]1[0-9]) ;;
*) echo "使い方: make one ID=B4"; exit 2 ;;
esac
grep -q "\[$ID\] ここから" exercise/*.c || { echo "$ID という番号はありません"; exit 2; }
if [ ! -f src/song.c ]; then
    echo "make one は、プロトタイプ（src）がある、まとめ役の PC で使います"
    echo "自分の担当だけなら、make ex ID=${ID%%[0-9]*} で調べられます"
    exit 2
fi
OUT=build_one
mkdir -p "$OUT"
FILES=""
for m in output button song player app lamp; do
    awk -v id="$ID" '
        BEGIN { s = "/* [" id "] ここから */"; e = "/* [" id "] ここまで */" }
        NR == FNR { if (index($0, e)) on = 0
                    if (on) body = body $0 "\n"
                    if (index($0, s)) on = 1
                    next }
        index($0, e) { skip = 0 }
        !skip { print }
        index($0, s) { printf "%s", body; skip = 1 }
    ' "exercise/$m.c" "src/$m.c" > "$OUT/$m.c"
    FILES="$FILES $OUT/$m.c"
done
gcc -std=c90 -pedantic -Wall -Wextra -Wno-unused -Wno-unused-parameter -DPC_TEST -Iinclude \
    -o "$OUT/test" test/test.c src/pin.c $FILES || exit 1
"$OUT/test" "$ID" | grep -v "^----"
"$OUT/test" "$ID" > /dev/null
