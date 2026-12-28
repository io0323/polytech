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
 *   処理 : LED の番号を端子の番号に直し、その端子に 0 を出して点灯する
 *   目的 : 左から何番目かを言うだけで、LED を点けられるようにする
 *   例   : lamp_on(1) → LED1 が点く、lamp_on(6) → LED6 が点く
 */
void lamp_on(short no)
{
    /* [F1] ここから */
    pin_write(lamp_pin(no), 0);
    /* [F1] ここまで */
}

/* [F2] Lv1  LED を 1 個消す
 *   処理 : LED の番号を端子の番号に直し、その端子に 1 を出して消灯する
 *   目的 : 左から何番目かを言うだけで、LED を消せるようにする
 *   例   : lamp_off(2) → LED2 が消える
 */
void lamp_off(short no)
{
    /* [F2] ここから */
    pin_write(lamp_pin(no), 1);
    /* [F2] ここまで */
}

/* [F3] Lv1  符号の LED を 4 個とも点ける
 *   処理 : LED3、LED4、LED5、LED6 を順番に点灯する
 *   目的 : 長点の間、LED3〜LED6 をまとめて光らせて、遠くからも見えるようにする
 *   例   : 呼ぶと LED3、LED4、LED5、LED6 が点く
 */
void morse_lamps_on(void)
{
    /* [F3] ここから */
    lamp_on(3);
    lamp_on(4);
    lamp_on(5);
    lamp_on(6);
    /* [F3] ここまで */
}

/* [F4] Lv1  符号の LED を 4 個とも消す
 *   処理 : LED3、LED4、LED5、LED6 を順番に消灯する
 *   目的 : 休みのときや、止まったときに、符号の光を残さない
 *   例   : 呼ぶと LED3、LED4、LED5、LED6 が消える
 */
void morse_lamps_off(void)
{
    /* [F4] ここから */
    lamp_off(3);
    lamp_off(4);
    lamp_off(5);
    lamp_off(6);
    /* [F4] ここまで */
}

/* [F5] Lv1  前進と後退の LED を両方消す
 *   処理 : LED1（前進）と LED2（後退）を消灯する
 *   目的 : 走っていないときに、向きの LED を残さない
 *   例   : 呼ぶと LED1 も LED2 も消える
 */
void run_lamps_off(void)
{
    /* [F5] ここから */
    lamp_off(LED_FORWARD);
    lamp_off(LED_BACK);
    /* [F5] ここまで */
}

/* [F6] Lv1  「前進」の LED だけを点ける
 *   処理 : LED1（前進）を点灯し、LED2（後退）を消灯する
 *   目的 : 前へ走ることを、見ている人に知らせる
 *   例   : 呼ぶと LED1 が点き、LED2 が消える
 */
void forward_lamp_show(void)
{
    /* [F6] ここから */
    lamp_on(LED_FORWARD);
    lamp_off(LED_BACK);
    /* [F6] ここまで */
}

/* [F7] Lv1  「後退」の LED だけを点ける
 *   処理 : LED1（前進）を消灯し、LED2（後退）を点灯する
 *   目的 : 後ろへ走ることを、見ている人に知らせる
 *   例   : 呼ぶと LED1 が消え、LED2 が点く
 */
void back_lamp_show(void)
{
    /* [F7] ここから */
    lamp_off(LED_FORWARD);
    lamp_on(LED_BACK);
    /* [F7] ここまで */
}

/* [F8] Lv2  LED を 1 個、点けるか消すかする
 *   処理 : value が 1 なら no 番の LED を点灯し、それ以外なら消灯する
 *   目的 : 担当者が 1 と 0 で書いた光り方を、そのまま LED に出す
 *   例   : lamp_set(3, 1) → LED3 が点く、lamp_set(3, 0) → 消える
 */
void lamp_set(short no, short value)
{
    /* [F8] ここから */
    if (value == 1) {
        lamp_on(no);
    } else {
        lamp_off(no);
    }
    /* [F8] ここまで */
}

/* [F9] Lv3  部品に合わせて、符号の LED を光らせる
 *   処理 : LED3〜LED6 を消灯してから、長点なら 4 個とも、短点なら LED4 と LED5 を点灯する
 *   目的 : 短点と長点を、長さだけでなく個数でも見分けられるようにする
 *   例   : DASH → 4 個とも点く、DOT → LED4 と LED5 だけ点く、GAP → 4 個とも消える
 */
void morse_lamps_show(short part)
{
    /* [F9] ここから */
    morse_lamps_off();
    if (part == DASH) {
        morse_lamps_on();
    }
    if (part == DOT) {
        lamp_on(4);
        lamp_on(5);
    }
    /* [F9] ここまで */
}

/* [F10] Lv3  モールス信号に合わせて、前進か後退の LED を点ける
 *   処理 : SOS なら LED1 だけ、OK なら LED2 だけを点灯する
 *   目的 : SOS は前進、OK は後退。どちらかを LED で見せる
 *   例   : SONG_SOS → LED1 だけ点く、SONG_OK → LED2 だけ点く
 */
void run_lamps_show(short song)
{
    /* [F10] ここから */
    if (song == SONG_SOS) {
        forward_lamp_show();
    }
    if (song == SONG_OK) {
        back_lamp_show();
    }
    /* [F10] ここまで */
}

/* [F11] Lv3  走る準備中か、再生中か調べる
 *   処理 : 状態が準備か再生なら 1、それ以外なら 0 を返す
 *   目的 : 向きの LED を点けてよい場面か判断する
 *   例   : 準備 → 1、再生 → 1、待機 → 0
 */
short is_running(void)
{
    /* [F11] ここから */
    if (app_state == STATE_READY) {
        return 1;
    }
    if (app_state == STATE_PLAY) {
        return 1;
    }
    return 0;
    /* [F11] ここまで */
}

/* [F12] Lv2  前進と後退の LED を見直す
 *   処理 : 準備中か再生中なら向きの LED を点灯し、それ以外なら LED1 と LED2 を消灯する
 *   目的 : 止まったあとに、向きの LED が残らないようにする
 *   例   : SOS の再生中 → LED1 だけ点く、待機中 → 両方消える
 */
void song_lamps_show(void)
{
    /* [F12] ここから */
    if (is_running() == 1) {
        run_lamps_show(app_song);
    } else {
        run_lamps_off();
    }
    /* [F12] ここまで */
}

/* [F13] Lv4  担当者の番号の LED だけを点ける
 *   処理 : LED1〜LED6 をすべて消灯してから、no 番の LED だけを点灯する
 *   目的 : ステージで選んでいる間、何人目かを 1 個の LED で見せる
 *   例   : member_lamp_show(3) → LED3 だけ点き、ほかの 5 個は消える
 */
void member_lamp_show(short no)
{
    short i;

    /* [F13] ここから */
    for (i = 1; i <= LED_COUNT; i++) {
        lamp_off(i);
    }
    lamp_on(no);
    /* [F13] ここまで */
}
