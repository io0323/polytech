/* song.c : C 担当「モールス信号」
 * モールス信号の並びと、点や線の長さを用意し、くり返しの回数を数える */
#include "functions.h"

short song_round;    /* 何回終わったか（0〜10） */

/* [C1] Lv1  SOS の並びを書く
 *   目的   : 信号 1 の中身。短点 3、長点 3、短点 3
 *   ないと : SW0 を押しても走らない
 *   例     : ... --- ... と、信号の間 → 部品は 18 個
 */
static const short SOS_DATA[] = {
    /* [C1] ここから */
    /* 手順 1 : S を並べる：DOT, GAP, DOT, GAP, DOT, */
    /* 手順 2 : 文字の間を入れる：CHAR_GAP, */
    /* 手順 3 : O を並べる：DASH, GAP, DASH, GAP, DASH, */
    /* 手順 4 : 文字の間を入れる：CHAR_GAP, */
    /* 手順 5 : もう一度 S を並べる */
    /* 手順 6 : 最後に、次の回までの間を入れる：SONG_GAP（カンマなし） */

    GAP    /* 書けたら、この行を消す */
    /* [C1] ここまで */
};

/* [C2] Lv1  OK の並びを書く
 *   目的   : 信号 2 の中身。O は長・長・長、K は長・短・長
 *   ないと : SW1 を押しても走らない
 *   例     : --- -.- と、信号の間 → 部品は 12 個
 */
static const short OK_DATA[] = {
    /* [C2] ここから */
    /* 手順 1 : O を並べる（C1 と同じ） */
    /* 手順 2 : 文字の間を入れる：CHAR_GAP, */
    /* 手順 3 : K を並べる：DASH, GAP, DOT, GAP, DASH, */
    /* 手順 4 : 最後に、次の回までの間を入れる：SONG_GAP（カンマなし） */

    GAP    /* 書けたら、この行を消す */
    /* [C2] ここまで */
};

/* [C3] Lv1  くり返しの回数を 0 に戻す
 *   目的   : 再生のたびに、1 回目から数え直す
 *   ないと : 2 回目に選んだとき、すぐに終わる
 *   例     : 呼ぶと song_round が 0
 */
void round_reset(void)
{
    /* [C3] ここから */
    /* 手順 1 : song_round に 0 を入れる */

    /* [C3] ここまで */
}

/* 完成済み（変更しない）：並べた部品の数を自動で数える */
#define SOS_LENGTH  ((short)(sizeof(SOS_DATA) / sizeof(SOS_DATA[0])))
#define OK_LENGTH   ((short)(sizeof(OK_DATA) / sizeof(OK_DATA[0])))

/* [C4] Lv3  モールス信号の部品の数を返す
 *   目的   : どこまで進んだらモールス信号が終わりかを知るため
 *   ないと : モールス信号が終わらない
 *   例     : SONG_SOS → 18、SONG_NONE → 0
 */
short song_length(short song)
{
    /* [C4] ここから */
    /* 手順 1 : もし song が SONG_SOS なら、SOS_LENGTH を返す */
    /* 手順 2 : もし song が SONG_OK なら、OK_LENGTH を返す */
    /* 手順 3 : どちらでもなければ、0 を返す */

    return -1;    /* 書けたら、この行を消す */
    /* [C4] ここまで */
}

/* [C5] Lv3  モールス信号の n 番目の部品を返す
 *   目的   : 再生する人が「次は何？」と聞けるようにする
 *   ないと : 次に何を出すか分からない
 *   例     : song_part(SONG_SOS, 0) → DOT
 */
short song_part(short song, short n)
{
    /* [C5] ここから */
    /* 手順 1 : もし song が SONG_SOS なら、SOS_DATA[n] を返す */
    /* 手順 2 : もし song が SONG_OK なら、OK_DATA[n] を返す */
    /* 手順 3 : どちらでもなければ、GAP を返す */

    return -1;    /* 書けたら、この行を消す */
    /* [C5] ここまで */
}

/* [C6] Lv3  部品の長さを返す
 *   目的   : モールス信号の決まり。長点は短点の 3 倍の長さ
 *   ないと : 点と線の区別がつかない
 *   例     : DOT → 1、DASH → 3、SONG_GAP → 7
 */
short part_units(short part)
{
    /* [C6] ここから */
    /* 手順 1 : もし part が DASH なら、3 を返す */
    /* 手順 2 : もし part が CHAR_GAP なら、3 を返す */
    /* 手順 3 : もし part が SONG_GAP なら、7 を返す */
    /* 手順 4 : どれでもなければ（DOT と GAP）、1 を返す */

    return -1;    /* 書けたら、この行を消す */
    /* [C6] ここまで */
}

/* [C7] Lv1  部品の長さを時間に直す
 *   目的   : プログラムは 0.01 秒ごとに動く。「何回分か」に直して使う
 *   ないと : 一瞬でモールス信号が終わる
 *   例     : DOT → 20 回（0.2 秒）、DASH → 60 回（0.6 秒）
 */
short part_ticks(short part)
{
    /* [C7] ここから */
    /* 手順 1 : part_units(part) に UNIT_TICKS を掛けた値を返す */

    return -1;    /* 書けたら、この行を消す */
    /* [C7] ここまで */
}

/* [C8] Lv3  光る部品か調べる
 *   目的   : 短点と長点は「走って光る」、ほかは「止まって消える」
 *   ないと : 休みの間も走り続ける
 *   例     : DOT → 1、DASH → 1、GAP → 0
 */
short part_is_light(short part)
{
    /* [C8] ここから */
    /* 手順 1 : もし part が DOT なら、1 を返す */
    /* 手順 2 : もし part が DASH なら、1 を返す */
    /* 手順 3 : どちらでもなければ、0 を返す */

    return -1;    /* 書けたら、この行を消す */
    /* [C8] ここまで */
}

/* [C9] Lv4  モールス信号全体の長さを足し算する
 *   目的   : C1 と C2 の並べ間違いを見つける点検用。走行には使わない
 *   ないと : 並べ間違いに、走らせるまで気付かない
 *   例     : SONG_SOS → 34、SONG_OK → 30
 */
short song_total_units(short song)
{
    short n;
    short total = 0;

    /* [C9] ここから */
    /* 手順 1 : n を 0 から始めて、song_length(song) より小さい間くり返す */
    /*        くり返しの中で、total に part_units(song_part(song, n)) を足す */
    /* 手順 2 : くり返しが終わったら、total を返す */

    return -1;    /* 書けたら、この行を消す */
    /* [C9] ここまで */
}

/* [C10] Lv1  くり返しの回数を 1 増やす
 *   目的   : 1 回分が終わるたびに数える
 *   ないと : いつまでも 1 回目のまま、終わらない
 *   例     : song_round が 0 → 呼ぶと 1
 */
void round_up(void)
{
    /* [C10] ここから */
    /* 手順 1 : song_round を 1 増やす */

    /* [C10] ここまで */
}

/* [C11] Lv2  10 回終わったか調べる
 *   目的   : 決めた回数を再生したら、終わりにする
 *   ないと : 10 回を過ぎても、走り続ける
 *   例     : song_round が 10 → 1、9 → 0
 */
short round_is_end(void)
{
    /* [C11] ここから */
    /* 手順 1 : もし song_round が REPEAT_COUNT 以上なら、1 を返す */
    /* 手順 2 : そうでなければ、0 を返す */

    return -1;    /* 書けたら、この行を消す */
    /* [C11] ここまで */
}

/* [C12] Lv2  後ろへ走るモールス信号か調べる
 *   目的   : SOS は前、OK は後ろ、と決める
 *   ないと : OK でも前へ走る
 *   例     : SONG_OK → 1（後ろ）、SONG_SOS → 0（前）
 */
short song_is_back(short song)
{
    /* [C12] ここから */
    /* 手順 1 : もし song が SONG_OK なら、1 を返す */
    /* 手順 2 : そうでなければ、0 を返す */

    return -1;    /* 書けたら、この行を消す */
    /* [C12] ここまで */
}
