/* player.c : D 担当「再生」
 * モールス信号を先頭から 1 部品ずつ進める */
#include "functions.h"

short play_song;    /* 再生中のモールス信号 */
short play_pos;     /* 何番目の部品か */
short play_left;    /* 今の部品の残り時間 */
short play_time;    /* 始めてからの時間 */

/* [D1] Lv1  再生するモールス信号を覚える
 *   目的   : どのモールス信号を再生中かを、ほかの関数が見られるようにする
 *   ないと : いつも同じモールス信号になる
 *   例     : play_set_song(SONG_OK) → play_song が SONG_OK
 */
void play_set_song(short song)
{
    /* [D1] ここから */
    play_song = song;
    /* [D1] ここまで */
}

/* [D2] Lv1  再生の位置を先頭に戻す
 *   目的   : 2 回目の再生も、必ずモールス信号の最初から始める
 *   ないと : 2 回目は、モールス信号が始まらずに終わる
 *   例     : 呼ぶと、play_pos・play_left・play_time が 0
 */
void play_reset(void)
{
    /* [D2] ここから */
    play_pos = 0;
    play_left = 0;
    play_time = 0;
    /* [D2] ここまで */
}

/* [D3] Lv1  再生を始める準備をする
 *   目的   : 「モールス信号を覚える」と「先頭に戻す」をまとめる
 *   ないと : 片方を忘れると、違うモールス信号や途中から始まる
 *   例     : play_start(SONG_SOS) → SOS の先頭になる
 */
void play_start(short song)
{
    /* [D3] ここから */
    play_set_song(song);
    play_reset();
    /* [D3] ここまで */
}

/* [D4] Lv1  今の部品を返す
 *   目的   : 「今は点？ 線？ 休み？」を答える
 *   ないと : 今、光るべきか分からない
 *   例     : SOS の先頭なら DOT
 */
short play_now_part(void)
{
    /* [D4] ここから */
    return song_part(play_song, play_pos);
    /* [D4] ここまで */
}

/* [D5] Lv1  今の部品の長さを、残り時間に入れる
 *   目的   : キッチンタイマーをセットするのと同じ
 *   ないと : 点も線も、長さが 0 になる
 *   例     : 今が DOT → play_left が 20
 */
void play_load(void)
{
    /* [D5] ここから */
    play_left = part_ticks(play_now_part());
    /* [D5] ここまで */
}

/* [D6] Lv1  時間を 1 つ進める
 *   目的   : 残り時間を減らし、始めてからの時間を増やす
 *   ないと : いつまでも最初の点のまま
 *   例     : 残り 20、経過 0 → 残り 19、経過 1
 */
void play_count(void)
{
    /* [D6] ここから */
    play_left--;
    play_time++;
    /* [D6] ここまで */
}

/* [D7] Lv2  残り時間が 0 のときだけ、セットする
 *   目的   : 新しい部品に入ったときだけ、1 回セットする
 *   ないと : 毎回セットし直すので、時間が減らない
 *   例     : 残り 0 → セットする、残り 5 → 何もしない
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
 *   目的   : 点が終わったら休み、休みが終わったら次の点、と進める
 *   ないと : 最初の点を、ずっとくり返す
 *   例     : 残り 0 → play_pos が 1 増える、残り 5 → そのまま
 */
void play_next_if_done(void)
{
    /* [D8] ここから */
    if (play_left == 0) {
        play_pos++;
    }
    /* [D8] ここまで */
}

/* [D9] Lv2  モールス信号が終わったか調べる
 *   目的   : 最後の部品の次まで来たら、再生を終える
 *   ないと : モールス信号の外まで読んでしまい、おかしな動きをする
 *   例     : OK（11 個）で play_pos が 11 → 1、10 → 0
 */
short play_is_end(void)
{
    /* [D9] ここから */
    if (play_pos >= song_length(play_song)) {
        return 1;
    }
    return 0;
    /* [D9] ここまで */
}

/* [D10] Lv2  長すぎないか調べる
 *   目的   : モールス信号の並びを間違えても、15 秒で必ず止めるための保険
 *   ないと : 間違いがあると、壁にぶつかるまで走る
 *   例     : play_time が 1500 → 1、1499 → 0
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
 *   目的   : 点と線なら走って光る。休みなら止まって消える
 *   ないと : モールス信号は進むのに、見た目が変わらない
 *   例     : 今が DOT → 前進して、橙と短点の LED が点灯
 */
void play_show(void)
{
    /* [D11] ここから */
    if (part_is_light(play_now_part()) == 1) {
        show_run();
    } else {
        show_stop();
    }
    morse_lamps_show(play_now_part());
    /* [D11] ここまで */
}

/* [D12] Lv1  再生を 0.01 秒分だけ進める
 *   目的   : D7・D11・D6・D8 を、正しい順番で 1 回ずつ呼ぶ
 *   ないと : 部品がそろっていても、モールス信号が進まない
 *   例     : 20 回呼ぶと、SOS の最初の点が終わる
 */
void play_tick(void)
{
    /* [D12] ここから */
    play_load_if_empty();
    play_show();
    play_count();
    play_next_if_done();
    /* [D12] ここまで */
}
