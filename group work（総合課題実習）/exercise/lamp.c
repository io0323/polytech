/* lamp.c : F 担当「ランプ」
 * ブレッドボードの LED 6 個を、走る向きと符号に合わせて光らせる */
#include "functions.h"

/* 完成済み（変更しない）
 * LED の番号（左から 1〜6）を、端子の番号に直す */
short lamp_pin(short no)
{
    static const short PIN[LED_COUNT] = { PIN_LED1, PIN_LED2, PIN_LED3, PIN_LED4, PIN_LED5, PIN_LED6 };

    return PIN[no - 1];
}

/* [F1] Lv1  LED を 1 個点ける
 *   目的   : 左から何番目かを言うだけで、LED を点けられるようにする
 *   ないと : ほかの関数が、端子の番号を覚えることになる
 *   例     : lamp_on(1) → LED1 が点く、lamp_on(6) → LED6 が点く
 */
void lamp_on(short no)
{
    /* [F1] ここから */
    /* 手順 1 : 端子 lamp_pin(no) に 0 を出す（0 で点く） */

    /* [F1] ここまで */
}

/* [F2] Lv1  LED を 1 個消す
 *   目的   : 左から何番目かを言うだけで、LED を消せるようにする
 *   ないと : 点いた LED が消えない
 *   例     : lamp_off(2) → LED2 が消える
 */
void lamp_off(short no)
{
    /* [F2] ここから */
    /* 手順 1 : 端子 lamp_pin(no) に 1 を出す（1 で消える） */

    /* [F2] ここまで */
}

/* [F3] Lv1  符号の LED を 4 個とも点ける
 *   目的   : 長点の間、LED3〜LED6 をまとめて光らせて、遠くからも見えるようにする
 *   ないと : ブレッドボードの LED で、符号が読めない
 *   例     : 呼ぶと LED3、LED4、LED5、LED6 が点く
 */
void morse_lamps_on(void)
{
    /* [F3] ここから */
    /* 手順 1 : lamp_on(3) を呼ぶ */
    /* 手順 2 : lamp_on(4) を呼ぶ */
    /* 手順 3 : lamp_on(5) を呼ぶ */
    /* 手順 4 : lamp_on(6) を呼ぶ */

    /* [F3] ここまで */
}

/* [F4] Lv1  符号の LED を 4 個とも消す
 *   目的   : 休みのときや、止まったときに、まとめて消す
 *   ないと : 止まったあとも、光り続ける
 *   例     : 呼ぶと LED3、LED4、LED5、LED6 が消える
 */
void morse_lamps_off(void)
{
    /* [F4] ここから */
    /* 手順 1 : lamp_off(3) を呼ぶ */
    /* 手順 2 : lamp_off(4) を呼ぶ */
    /* 手順 3 : lamp_off(5) を呼ぶ */
    /* 手順 4 : lamp_off(6) を呼ぶ */

    /* [F4] ここまで */
}

/* [F5] Lv1  前進と後退の LED を両方消す
 *   目的   : 走っていないときは、LED1 も LED2 も消す
 *   ないと : 止まったあとも、前進か後退の LED が残る
 *   例     : 呼ぶと LED1 も LED2 も消える
 */
void run_lamps_off(void)
{
    /* [F5] ここから */
    /* 手順 1 : lamp_off(LED_FORWARD) を呼ぶ */
    /* 手順 2 : lamp_off(LED_BACK) を呼ぶ */

    /* [F5] ここまで */
}

/* [F6] Lv1  「前進」の LED だけを点ける
 *   目的   : LED1 を点け、LED2 を消して、前へ走ることを知らせる
 *   ないと : どちらへ走るか、見ている人に分からない
 *   例     : 呼ぶと LED1 が点き、LED2 が消える
 */
void forward_lamp_show(void)
{
    /* [F6] ここから */
    /* 手順 1 : lamp_on(LED_FORWARD) を呼ぶ */
    /* 手順 2 : lamp_off(LED_BACK) を呼ぶ */

    /* [F6] ここまで */
}

/* [F7] Lv1  「後退」の LED だけを点ける
 *   目的   : LED1 を消し、LED2 を点けて、後ろへ走ることを知らせる
 *   ないと : どちらへ走るか、見ている人に分からない
 *   例     : 呼ぶと LED1 が消え、LED2 が点く
 */
void back_lamp_show(void)
{
    /* [F7] ここから */
    /* 手順 1 : lamp_off(LED_FORWARD) を呼ぶ */
    /* 手順 2 : lamp_on(LED_BACK) を呼ぶ */

    /* [F7] ここまで */
}

/* [F8] Lv2  LED を 1 個、点けるか消すかする
 *   目的   : ステージの表は 1 と 0 で書く。その 1 と 0 を、実際の光に変える
 *   ないと : 担当者の書いた光り方が、光にならない
 *   例     : lamp_set(3, 1) → LED3 が点く、lamp_set(3, 0) → 消える
 */
void lamp_set(short no, short value)
{
    /* [F8] ここから */
    /* 手順 1 : もし value が 1 なら、lamp_on(no) を呼ぶ */
    /* 手順 2 : そうでなければ、lamp_off(no) を呼ぶ */

    /* [F8] ここまで */
}

/* [F9] Lv3  部品に合わせて、符号の LED を光らせる
 *   目的   : 長点は 4 個、短点は中の 2 個、休みは 0 個。長さだけでなく、個数でも見分けられるようにする
 *   ないと : LED3〜LED6 が光らない
 *   例     : DASH → 4 個とも点く、DOT → LED4 と LED5 だけ点く、GAP → 4 個とも消える
 */
void morse_lamps_show(short part)
{
    /* [F9] ここから */
    /* 手順 1 : morse_lamps_off を呼ぶ（先に全部消す） */
    /* 手順 2 : もし part が DASH なら、morse_lamps_on を呼ぶ */
    /* 手順 3 : もし part が DOT なら、次の 2 つをする */
    /*        lamp_on(4) を呼ぶ */
    /*        lamp_on(5) を呼ぶ */

    /* [F9] ここまで */
}

/* [F10] Lv3  モールス信号に合わせて、前進か後退の LED を点ける
 *   目的   : SOS は前進、OK は後退。どちらかを LED で見せる
 *   ないと : SOS でも OK でも、同じ見た目になる
 *   例     : SONG_SOS → LED1 だけ点く、SONG_OK → LED2 だけ点く
 */
void run_lamps_show(short song)
{
    /* [F10] ここから */
    /* 手順 1 : もし song が SONG_SOS なら、forward_lamp_show を呼ぶ */
    /* 手順 2 : もし song が SONG_OK なら、back_lamp_show を呼ぶ */

    /* [F10] ここまで */
}

/* [F11] Lv3  走る準備中か、再生中か調べる
 *   目的   : LED1・LED2 を点けていいのは、準備と再生の間だけ
 *   ないと : 待機中も、前進か後退の LED が点いたままになる
 *   例     : 準備 → 1、再生 → 1、待機 → 0
 */
short is_running(void)
{
    /* [F11] ここから */
    /* 手順 1 : もし app_state が STATE_READY なら、1 を返す */
    /* 手順 2 : もし app_state が STATE_PLAY なら、1 を返す */
    /* 手順 3 : どちらでもなければ、0 を返す */

    return -1;    /* 書けたら、この行を消す */
    /* [F11] ここまで */
}

/* [F12] Lv2  前進と後退の LED を見直す
 *   目的   : 0.01 秒ごとに見直すので、消し忘れが起きない
 *   ないと : SW3 で止めても、LED1 か LED2 が残る
 *   例     : SOS の再生中 → LED1 だけ点く、待機中 → 両方消える
 */
void song_lamps_show(void)
{
    /* [F12] ここから */
    /* 手順 1 : もし is_running() が 1 なら、run_lamps_show(app_song) を呼ぶ */
    /* 手順 2 : そうでなければ、run_lamps_off を呼ぶ */

    /* [F12] ここまで */
}

/* [F13] Lv4  担当者の番号の LED だけを点ける
 *   目的   : ステージで選んでいる間、何人目かを 1 個の LED で見せる
 *   ないと : 誰の番か分からない
 *   例     : member_lamp_show(3) → LED3 だけ点き、ほかの 5 個は消える
 */
void member_lamp_show(short no)
{
    short i;

    /* [F13] ここから */
    /* 手順 1 : i を 1 から始めて、LED_COUNT 以下の間くり返す */
    /*        くり返しの中で、lamp_off(i) を呼ぶ */
    /* 手順 2 : くり返しが終わったら、lamp_on(no) を呼ぶ */

    /* [F13] ここまで */
}
