/* button.c : B 担当「ボタン」
 * どのボタンが押されたかを見分ける */
#include "functions.h"

short sw_old[SW_COUNT];      /* 覚えている状態（1 = 押している） */
short sw_count[SW_COUNT];    /* 違う状態が続いた回数 */

/* [B1] Lv1  数えた回数を 0 に戻す
 *   処理 : no 番のボタンの、続いた回数 sw_count を 0 にする
 *   目的 : 押した瞬間の細かい揺れを除くため、続いた回数を数え直す
 *   例   : sw_count_clear(2) → sw_count[2] が 0
 */
void sw_count_clear(short no)
{
    /* [B1] ここから */
    /* 手順 1 : sw_count[no] に 0 を入れる */

    /* [B1] ここまで */
}

/* [B2] Lv1  数えた回数を 1 増やす
 *   処理 : no 番のボタンの、続いた回数 sw_count を 1 増やす
 *   目的 : 同じ状態が何回続いたかを数える
 *   例   : sw_count[1] が 2 → 呼ぶと 3
 */
void sw_count_up(short no)
{
    /* [B2] ここから */
    /* 手順 1 : sw_count[no] を 1 増やす */

    /* [B2] ここまで */
}

/* [B3] Lv1  今の状態を覚える
 *   処理 : no 番のボタンの、覚えている状態 sw_old を now に書きかえる
 *   目的 : 次に「変わったか」を比べるために、覚えておく
 *   例   : sw_save(3, 1) → sw_old[3] が 1
 */
void sw_save(short no, short now)
{
    /* [B3] ここから */
    /* 手順 1 : sw_old[no] に now を入れる */

    /* [B3] ここまで */
}

/* [B4] Lv2  ボタンが押されているか読む
 *   処理 : no 番のボタンの端子を読み、0 なら 1 を、1 なら 0 を返す
 *   目的 : このボタンは、押すと 0、離すと 1 になる。まぎらわしいので「押す ＝ 1」に直す
 *   例   : SW2 を押しているとき、sw_read(2) → 1
 */
short sw_read(short no)
{
    /* [B4] ここから */
    /* 手順 1 : もし pin_read(PIN_SW0 + no) が 0 なら、1 を返す */
    /* 手順 2 : そうでなければ、0 を返す */

    return -1;    /* 書けたら、この行を消す */
    /* [B4] ここまで */
}

/* [B5] Lv2  前と変わったか調べる
 *   処理 : now と、覚えている状態 sw_old を比べ、違えば 1、同じなら 0 を返す
 *   目的 : 押した瞬間と、離した瞬間を見つける
 *   例   : 覚えた値が 0、now が 1 → 1（変わった）
 */
short sw_is_changed(short no, short now)
{
    /* [B5] ここから */
    /* 手順 1 : もし now と sw_old[no] が違うなら、1 を返す */
    /* 手順 2 : そうでなければ、0 を返す */

    return -1;    /* 書けたら、この行を消す */
    /* [B5] ここまで */
}

/* [B6] Lv2  十分に続いたか調べる
 *   処理 : 続いた回数が STEADY_COUNT（3 回）以上なら 1、少なければ 0 を返す
 *   目的 : 3 回（0.03 秒）続いたら、揺れではなく本当に押したと決める
 *   例   : sw_count[0] が 3 → 1、2 → 0
 */
short sw_is_steady(short no)
{
    /* [B6] ここから */
    /* 手順 1 : もし sw_count[no] が STEADY_COUNT 以上なら、1 を返す */
    /* 手順 2 : そうでなければ、0 を返す */

    return -1;    /* 書けたら、この行を消す */
    /* [B6] ここまで */
}

/* [B7] Lv2  停止ボタンか調べる
 *   処理 : 番号が SW_STOP（SW3）なら 1、それ以外なら 0 を返す
 *   目的 : 停止ボタンだけは、再生中でも効かせる
 *   例   : 3 → 1、0 → 0
 */
short is_stop_button(short no)
{
    /* [B7] ここから */
    /* 手順 1 : もし no が SW_STOP と等しいなら、1 を返す */
    /* 手順 2 : そうでなければ、0 を返す */

    return -1;    /* 書けたら、この行を消す */
    /* [B7] ここまで */
}

/* [B8] Lv3  ボタンの番号をモールス信号に直す
 *   処理 : SW0 なら SONG_SOS、SW1 なら SONG_OK、それ以外なら SONG_NONE を返す
 *   目的 : どのボタンがどのモールス信号かを、ここだけで決める
 *   例   : 0 → SONG_SOS、3 → SONG_NONE
 */
short sw_to_song(short no)
{
    /* [B8] ここから */
    /* 手順 1 : もし no が SW_SOS なら、SONG_SOS を返す */
    /* 手順 2 : もし no が SW_OK なら、SONG_OK を返す */
    /* 手順 3 : どちらでもなければ、SONG_NONE を返す */

    return -1;    /* 書けたら、この行を消す */
    /* [B8] ここまで */
}

/* [B9] Lv2  モールス信号のボタンか調べる
 *   処理 : 番号をモールス信号に直し、SONG_NONE なら 0、それ以外なら 1 を返す
 *   目的 : 待機中に、モールス信号のボタンのときだけ準備へ進む
 *   例   : 0 → 1、2 → 0、SW_NONE → 0
 */
short is_play_button(short no)
{
    /* [B9] ここから */
    /* 手順 1 : もし sw_to_song(no) が SONG_NONE と等しいなら、0 を返す */
    /* 手順 2 : そうでなければ、1 を返す */

    return -1;    /* 書けたら、この行を消す */
    /* [B9] ここまで */
}

/* [B10] Lv4  4 個のボタンを最初の状態にする
 *   処理 : 4 個のボタンの状態を「押している」、続いた回数を 0 にする
 *   目的 : 押されたまま電源を入れても、一度離すまで反応しないようにする
 *   例   : 呼ぶと、4 個とも sw_old が 1、sw_count が 0
 */
void sw_init(void)
{
    short i;

    /* [B10] ここから */
    /* 手順 1 : i を 0 から始めて、SW_COUNT より小さい間くり返す */
    /*        くり返しの中で、sw_save(i, 1) を呼ぶ */
    /*        くり返しの中で、sw_count_clear(i) を呼ぶ */

    /* [B10] ここまで */
}

/* 完成済み（変更しない）
 * ボタン 1 個を調べて、「押した瞬間」だけ 1 を返す */
short sw_check(short no)
{
    short now = sw_read(no);

    if (sw_is_changed(no, now) == 0) {
        sw_count_clear(no);
        return 0;
    }
    sw_count_up(no);
    if (sw_is_steady(no) == 0) {
        return 0;
    }
    sw_save(no, now);
    sw_count_clear(no);
    return now;
}

/* [B11] Lv4  押されたボタンの番号を探す
 *   処理 : SW0 から SW3 まで順番に調べ、押された瞬間のボタンの番号を返す。なければ SW_NONE を返す
 *   目的 : 押されたボタンを、ほかの関数が 1 つの番号で受け取れるようにする
 *   例   : SW1 を押した瞬間 → 1、何もなし → SW_NONE
 */
short sw_find(void)
{
    short i;
    short result = SW_NONE;

    /* [B11] ここから */
    /* 手順 1 : i を 0 から始めて、SW_COUNT より小さい間くり返す */
    /*        くり返しの中で、もし sw_check(i) が 1 なら、result に i を入れる */
    /* 手順 2 : くり返しが終わったら、result を返す（途中で返さない） */

    return -1;    /* 書けたら、この行を消す */
    /* [B11] ここまで */
}

/* [B12] Lv2  ステージのボタンか調べる
 *   処理 : 番号が SW_STAGE（SW2）なら 1、それ以外なら 0 を返す
 *   目的 : SW2 が押されたとき、ステージへ移れるようにする
 *   例   : 2 → 1、0 → 0
 */
short is_stage_button(short no)
{
    /* [B12] ここから */
    /* 手順 1 : もし no が SW_STAGE と等しいなら、1 を返す */
    /* 手順 2 : そうでなければ、0 を返す */

    return -1;    /* 書けたら、この行を消す */
    /* [B12] ここまで */
}
