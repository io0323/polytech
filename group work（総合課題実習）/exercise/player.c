/* player.c : D 担当「再生」
 * モールス信号を 1 部品ずつ進め、10 回くり返す */
#include "functions.h"

short play_song;    /* 再生中のモールス信号 */
short play_pos;     /* 何番目の部品か */
short play_left;    /* 今の部品の残り時間 */
short play_time;    /* 始めてからの時間 */

/* [D1] Lv1  再生するモールス信号を覚える
 *   処理 : 再生するモールス信号の番号を、play_song に入れる
 *   目的 : どのモールス信号を再生中かを、ほかの関数が見られるようにする
 */
void play_set_song(short song)
{
    /* 手順 1 : play_song に song を入れる */

}

/* [D2] Lv1  再生の位置を先頭に戻す
 *   処理 : 再生の位置、残り時間、経過時間、くり返した回数を、すべて 0 にする
 *   目的 : 2 回目の再生も、必ずモールス信号の最初から始める
 */
void play_reset(void)
{
    /* 手順 1 : play_pos に 0 を入れる（何番目の部品か） */
    /* 手順 2 : play_left に 0 を入れる（今の部品の残り時間） */
    /* 手順 3 : play_time に 0 を入れる（始めてからの時間） */
    /* 手順 4 : round_reset を呼ぶ（くり返しの回数） */

}

/* [D3] Lv1  再生を始める準備をする
 *   処理 : 再生するモールス信号を設定してから、再生の位置を先頭に戻す
 *   目的 : 前の再生の続きや、違うモールス信号にならないようにする
 */
void play_start(short song)
{
    /* 手順 1 : play_set_song(song) を呼ぶ */
    /* 手順 2 : play_reset を呼ぶ */

}

/* [D4] Lv1  今の部品を返す
 *   処理 : 再生中のモールス信号から、今の位置の部品を取り出して返す
 *   目的 : 今、光って走る部品かどうかを判断できるようにする
 */
short play_now_part(void)
{
    /* 手順 1 : song_part(play_song, play_pos) の値を返す */

    return -1;    /* 書けたら、この行を消す */
}

/* [D5] Lv1  今の部品の長さを、残り時間に入れる
 *   処理 : 今の部品の長さ（0.01 秒が何回分か）を、残り時間 play_left に入れる
 *   目的 : 部品の長さだけ、光と車輪の動きを続けられるようにする
 */
void play_load(void)
{
    /* 手順 1 : play_left に part_ticks(play_now_part()) の値を入れる */

}

/* [D6] Lv1  時間を 1 つ進める
 *   処理 : 残り時間を 1 減らし、経過時間を 1 増やす
 *   目的 : 部品の終わりと、長すぎる再生を見つけられるようにする
 */
void play_count(void)
{
    /* 手順 1 : play_left を 1 減らす */
    /* 手順 2 : play_time を 1 増やす */

}

/* [D7] Lv2  残り時間が 0 のときだけ、セットする
 *   処理 : 残り時間が 0 のときだけ、今の部品の長さを残り時間に入れる
 *   目的 : 部品の途中で、残り時間が元に戻らないようにする
 */
void play_load_if_empty(void)
{
    /* 手順 1 : もし play_left が 0 なら、play_load を呼ぶ */

}

/* [D8] Lv2  残り時間が 0 になったら、次の部品へ
 *   処理 : 残り時間が 0 のときだけ、再生の位置を 1 つ進める
 *   目的 : 点、休み、次の点、と順番に進める
 */
void play_next_if_done(void)
{
    /* 手順 1 : もし play_left が 0 なら、play_pos を 1 増やす */

}

/* [D9] Lv2  1 回分が終わったか調べる
 *   処理 : 再生の位置が部品の数以上なら 1、途中なら 0 を返す
 *   目的 : 次の回へ進む時点を見つける
 */
short play_is_song_end(void)
{
    /* 手順 1 : もし play_pos が song_length(play_song) 以上なら、1 を返す */
    /* 手順 2 : そうでなければ、0 を返す */

    return -1;    /* 書けたら、この行を消す */
}

/* [D10] Lv2  長すぎないか調べる
 *   処理 : 経過時間が MAX_PLAY_TICKS（75 秒）以上なら 1、短ければ 0 を返す
 *   目的 : モールス信号の並びを間違えても、75 秒で必ず止めるための保険
 */
short play_is_too_long(void)
{
    /* 手順 1 : もし play_time が MAX_PLAY_TICKS 以上なら、1 を返す */
    /* 手順 2 : そうでなければ、0 を返す */

    return -1;    /* 書けたら、この行を消す */
}

/* [D11] Lv2  今の部品に合わせて、光と車輪を動かす
 *   処理 : 今の部品が短点か長点なら走行し、休みなら停止する。続けて LED3〜LED6 を部品に合わせる
 *   目的 : モールス信号の進み方を、光と車輪で見せる
 */
void play_show(void)
{
    /* 手順 1 : もし part_is_light(play_now_part()) が 1 なら、play_run を呼ぶ */
    /* 手順 2 : そうでなければ、show_stop を呼ぶ */
    /* 手順 3 : morse_lamps_show(play_now_part()) を呼ぶ（LED3〜LED6） */

}

/* [D12] Lv1  再生を 0.01 秒分だけ進める
 *   処理 : 長さの設定、走行と光、時間の更新、次の部品への移動、次の回への移動を、この順に行う
 *   目的 : 再生に必要な処理を、正しい順番で 1 回ずつ行う
 */
void play_tick(void)
{
    /* 手順 1 : play_load_if_empty を呼ぶ（セットする） */
    /* 手順 2 : play_show を呼ぶ（見せる） */
    /* 手順 3 : play_count を呼ぶ（時間を進める） */
    /* 手順 4 : play_next_if_done を呼ぶ（次へ） */
    /* 手順 5 : play_next_round_if_end を呼ぶ（次の回へ） */

}

/* [D13] Lv1  次の回の先頭に戻る
 *   処理 : 再生の位置を 0 に戻し、くり返した回数を 1 増やす
 *   目的 : 同じモールス信号を、もう一度最初から出す
 */
void play_next_round(void)
{
    /* 手順 1 : play_pos に 0 を入れる */
    /* 手順 2 : round_up を呼ぶ */

}

/* [D14] Lv2  1 回分が終わったら、次の回へ
 *   処理 : 1 回分が終わっていたら、次の回の先頭に戻す
 *   目的 : モールス信号の外の部品を読まないようにする
 */
void play_next_round_if_end(void)
{
    /* 手順 1 : もし play_is_song_end() が 1 なら、play_next_round を呼ぶ */

}

/* [D15] Lv2  モールス信号に合わせて、前か後ろへ走る
 *   処理 : 後ろへ走るモールス信号なら後退、それ以外なら前進する
 *   目的 : モールス信号に合わせて、走る向きを変える
 */
void play_run(void)
{
    /* 手順 1 : もし song_is_back(play_song) が 1 なら、show_back を呼ぶ */
    /* 手順 2 : そうでなければ、show_run を呼ぶ */

}
