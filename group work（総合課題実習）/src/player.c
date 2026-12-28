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
 *   例   : play_set_song(SONG_OK) → play_song が SONG_OK
 */
void play_set_song(short song)
{
    /* [D1] ここから */
    play_song = song;
    /* [D1] ここまで */
}

/* [D2] Lv1  再生の位置を先頭に戻す
 *   処理 : 再生の位置、残り時間、経過時間、くり返した回数を、すべて 0 にする
 *   目的 : 2 回目の再生も、必ずモールス信号の最初から始める
 *   例   : 呼ぶと、play_pos・play_left・play_time と、くり返しの回数が 0
 */
void play_reset(void)
{
    /* [D2] ここから */
    play_pos = 0;
    play_left = 0;
    play_time = 0;
    round_reset();
    /* [D2] ここまで */
}

/* [D3] Lv1  再生を始める準備をする
 *   処理 : 再生するモールス信号を設定してから、再生の位置を先頭に戻す
 *   目的 : 前の再生の続きや、違うモールス信号にならないようにする
 *   例   : play_start(SONG_SOS) → SOS の先頭になる
 */
void play_start(short song)
{
    /* [D3] ここから */
    play_set_song(song);
    play_reset();
    /* [D3] ここまで */
}

/* [D4] Lv1  今の部品を返す
 *   処理 : 再生中のモールス信号から、今の位置の部品を取り出して返す
 *   目的 : 今、光って走る部品かどうかを判断できるようにする
 *   例   : SOS の先頭なら DOT
 */
short play_now_part(void)
{
    /* [D4] ここから */
    return song_part(play_song, play_pos);
    /* [D4] ここまで */
}

/* [D5] Lv1  今の部品の長さを、残り時間に入れる
 *   処理 : 今の部品の長さ（0.01 秒が何回分か）を、残り時間 play_left に入れる
 *   目的 : 部品の長さだけ、光と車輪の動きを続けられるようにする
 *   例   : 今が DOT → play_left が 20
 */
void play_load(void)
{
    /* [D5] ここから */
    play_left = part_ticks(play_now_part());
    /* [D5] ここまで */
}

/* [D6] Lv1  時間を 1 つ進める
 *   処理 : 残り時間を 1 減らし、経過時間を 1 増やす
 *   目的 : 部品の終わりと、長すぎる再生を見つけられるようにする
 *   例   : 残り 20、経過 0 → 残り 19、経過 1
 */
void play_count(void)
{
    /* [D6] ここから */
    play_left--;
    play_time++;
    /* [D6] ここまで */
}

/* [D7] Lv2  残り時間が 0 のときだけ、セットする
 *   処理 : 残り時間が 0 のときだけ、今の部品の長さを残り時間に入れる
 *   目的 : 部品の途中で、残り時間が元に戻らないようにする
 *   例   : 残り 0 → セットする、残り 5 → 何もしない
 */
void play_load_if_empty(void)
{
    /* [D7] ここから */
    if (play_left == 0) {
        play_load();
    }
    /* [D7] ここまで */
}

/* [D8] Lv2  残り時間が 0 になったら、次の部品へ
 *   処理 : 残り時間が 0 のときだけ、再生の位置を 1 つ進める
 *   目的 : 点、休み、次の点、と順番に進める
 *   例   : 残り 0 → play_pos が 1 増える、残り 5 → そのまま
 */
void play_next_if_done(void)
{
    /* [D8] ここから */
    if (play_left == 0) {
        play_pos++;
    }
    /* [D8] ここまで */
}

/* [D9] Lv2  1 回分が終わったか調べる
 *   処理 : 再生の位置が部品の数以上なら 1、途中なら 0 を返す
 *   目的 : 次の回へ進む時点を見つける
 *   例   : OK（12 個）で play_pos が 12 → 1、11 → 0
 */
short play_is_song_end(void)
{
    /* [D9] ここから */
    if (play_pos >= song_length(play_song)) {
        return 1;
    }
    return 0;
    /* [D9] ここまで */
}

/* [D10] Lv2  長すぎないか調べる
 *   処理 : 経過時間が MAX_PLAY_TICKS（75 秒）以上なら 1、短ければ 0 を返す
 *   目的 : モールス信号の並びを間違えても、75 秒で必ず止めるための保険
 *   例   : play_time が 7500 → 1、7499 → 0
 */
short play_is_too_long(void)
{
    /* [D10] ここから */
    if (play_time >= MAX_PLAY_TICKS) {
        return 1;
    }
    return 0;
    /* [D10] ここまで */
}

/* [D11] Lv2  今の部品に合わせて、光と車輪を動かす
 *   処理 : 今の部品が短点か長点なら走行し、休みなら停止する。続けて LED3〜LED6 を部品に合わせる
 *   目的 : モールス信号の進み方を、光と車輪で見せる
 *   例   : SOS の DOT → 前進して、橙と LED4・LED5 が点灯
 */
void play_show(void)
{
    /* [D11] ここから */
    if (part_is_light(play_now_part()) == 1) {
        play_run();
    } else {
        show_stop();
    }
    morse_lamps_show(play_now_part());
    /* [D11] ここまで */
}

/* [D12] Lv1  再生を 0.01 秒分だけ進める
 *   処理 : 長さの設定、走行と光、時間の更新、次の部品への移動、次の回への移動を、この順に行う
 *   目的 : 再生に必要な処理を、正しい順番で 1 回ずつ行う
 *   例   : 20 回呼ぶと、SOS の最初の点が終わる
 */
void play_tick(void)
{
    /* [D12] ここから */
    play_load_if_empty();
    play_show();
    play_count();
    play_next_if_done();
    play_next_round_if_end();
    /* [D12] ここまで */
}

/* [D13] Lv1  次の回の先頭に戻る
 *   処理 : 再生の位置を 0 に戻し、くり返した回数を 1 増やす
 *   目的 : 同じモールス信号を、もう一度最初から出す
 *   例   : play_pos が 12 → 0、くり返しの回数が 1 増える
 */
void play_next_round(void)
{
    /* [D13] ここから */
    play_pos = 0;
    round_up();
    /* [D13] ここまで */
}

/* [D14] Lv2  1 回分が終わったら、次の回へ
 *   処理 : 1 回分が終わっていたら、次の回の先頭に戻す
 *   目的 : モールス信号の外の部品を読まないようにする
 *   例   : 1 回分の終わり → 先頭へ、途中 → 何もしない
 */
void play_next_round_if_end(void)
{
    /* [D14] ここから */
    if (play_is_song_end() == 1) {
        play_next_round();
    }
    /* [D14] ここまで */
}

/* [D15] Lv2  モールス信号に合わせて、前か後ろへ走る
 *   処理 : 後ろへ走るモールス信号なら後退、それ以外なら前進する
 *   目的 : モールス信号に合わせて、走る向きを変える
 *   例   : SOS → 前進、OK → 後退
 */
void play_run(void)
{
    /* [D15] ここから */
    if (song_is_back(play_song) == 1) {
        show_back();
    } else {
        show_run();
    }
    /* [D15] ここまで */
}
