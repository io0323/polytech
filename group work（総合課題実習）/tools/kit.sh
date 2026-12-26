#!/bin/sh
# 中身を抜いた配布用一式を作る。使い方：make kit
# exercise を配布用の元にするので、誰かの実装が入る前の状態で実行する
KIT=member_kit
rm -rf "$KIT" "$KIT.zip"
mkdir -p "$KIT/docs/images"
cp -r exercise include test "$KIT/"
mkdir -p "$KIT/vs2022"
cp vs2022/exercise.sln vs2022/exercise.vcxproj "$KIT/vs2022/"
cp -r docs/roles docs/print "$KIT/docs/"
for f in docs/0[1-5]_*.md; do    # 06（発表資料）はプロトタイプの一部を含むので入れない
    # 一式の外にあるノートへのリンクは、文字だけにする
    sed 's/\[\([^]]*\)\](\.\.\/\.\.\/.*\.md)/\1/; s/ ｜ \[次の文書：発表資料 →\](06_presentation.md)//' "$f" > "$KIT/$f"
done
cp docs/images/wiring.svg "$KIT/docs/images/"
cp docs/member_readme.md "$KIT/README.md"

# 念のため、中身を抜いた関数の数を数えて、プロトタイプの実装が混ざっていないか確かめる
WANT=$(grep -h "ここから" exercise/*.c | wc -l | tr -d ' ')
BLANK=$(awk '/ここから/ { on = 1; code = 0; next }
             /ここまで/ { if (!code) n++; on = 0; next }
             on && !/^ *\/\*/ && !/この行を消す/ && NF { code = 1 }
             END { print n + 0 }' exercise/*.c)
if [ "$WANT" != "$BLANK" ]; then
    echo "exercise に実装が入っています（空 $BLANK 個 / 全部 $WANT 個）。配布用は作りません"
    rm -rf "$KIT"
    exit 1
fi
zip -qr "$KIT.zip" "$KIT" && rm -rf "$KIT"
echo "$KIT.zip を作りました（中身を抜いた項目 $BLANK 個）"
