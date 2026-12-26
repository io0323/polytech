/* lamp.c : F 担当「ランプ」
 * ブレッドボードの LED 6 個を、ボタンと符号に合わせて光らせる */
#include "functions.h"

/* [F1] Lv1  短点の LED を点ける
 *   目的   : 「今は短い点」だと、光る場所で見せる
 *   ないと : 点と線を、長さだけで見分けることになる
 *   例     : 呼ぶと LED1 が点く
 */
void dot_lamp_on(void)
{
    /* [F1] ここから */
    pin_write(PIN_DOT, 0);
    /* [F1] ここまで */
}

/* [F2] Lv1  短点の LED を消す
 *   目的   : 点が終わったら消す
 *   ないと : 点が終わっても光ったままになる
 *   例     : 呼ぶと LED1 が消える
 */
void dot_lamp_off(void)
{
    /* [F2] ここから */
    pin_write(PIN_DOT, 1);
    /* [F2] ここまで */
}

/* [F3] Lv1  長点の LED を点ける
 *   目的   : 「今は長い線」だと、光る場所で見せる
 *   ないと : 点と線を、長さだけで見分けることになる
 *   例     : 呼ぶと LED3 が点く
 */
void dash_lamp_on(void)
{
    /* [F3] ここから */
    pin_write(PIN_DASH, 0);
    /* [F3] ここまで */
}

/* [F4] Lv1  長点の LED を消す
 *   目的   : 線が終わったら消す
 *   ないと : 線が終わっても光ったままになる
 *   例     : 呼ぶと LED3 が消える
 */
void dash_lamp_off(void)
{
    /* [F4] ここから */
    pin_write(PIN_DASH, 1);
    /* [F4] ここまで */
}

/* [F5] Lv1  短点と長点の LED を両方消す
 *   目的   : 休みのときや、止まったときに、まとめて消す
 *   ないと : 止まったあとも、どちらかが光り続ける
 *   例     : 呼ぶと LED1 も LED3 も消える
 */
void morse_lamps_off(void)
{
    /* [F5] ここから */
    dot_lamp_off();
    dash_lamp_off();
    /* [F5] ここまで */
}

/* [F6] Lv1  ボタンの LED を点ける
 *   目的   : ボタン 1 個に LED 1 個。番号を足すだけで、4 個を 1 つの関数で扱える
 *   ないと : 同じような関数を 4 つ書くことになる
 *   例     : sw_lamp_on(0) → LED4、sw_lamp_on(3) → LED7 が点く
 */
void sw_lamp_on(short no)
{
    /* [F6] ここから */
    pin_write(PIN_LAMP0 + no, 0);
    /* [F6] ここまで */
}

/* [F7] Lv1  ボタンの LED を消す
 *   目的   : 選ばれていないボタンの LED を消す
 *   ないと : 前に選んだモールス信号の LED が残る
 *   例     : sw_lamp_off(1) → LED5 が消える
 */
void sw_lamp_off(short no)
{
    /* [F7] ここから */
    pin_write(PIN_LAMP0 + no, 1);
    /* [F7] ここまで */
}

/* [F8] Lv2  ボタンが今押されているか調べる
 *   目的   : 押している間だけ光らせて、「押せた」という手ごたえを出す
 *   ないと : ボタンが効いたのか分からない
 *   例     : sw_old[2] が 1 → 1、0 → 0
 */
short is_sw_down(short no)
{
    /* [F8] ここから */
    if (sw_old[no] == 1) {
        return 1;
    }
    return 0;
    /* [F8] ここまで */
}

/* [F9] Lv3  そのボタンのモールス信号が選ばれているか調べる
 *   目的   : 手を離したあとも、「今どのモールス信号か」を光で見せ続ける
 *   ないと : 何のモールス信号が流れているか分からない
 *   例     : OK を再生中 → SW1 は 1、SW0 は 0。待機中はどれも 0
 */
short is_song_chosen(short no)
{
    /* [F9] ここから */
    if (app_state == STATE_WAIT) {
        return 0;
    }
    if (sw_to_song(no) == app_song) {
        return 1;
    }
    return 0;
    /* [F9] ここまで */
}

/* [F10] Lv3  ボタンの LED を点ける理由があるか調べる
 *   目的   : 理由は 2 つ。「押している」か「そのモールス信号が選ばれている」。どちらかなら点ける
 *   ないと : 押したときか、再生中か、片方しか光らない
 *   例     : 押している → 1、選ばれている → 1、どちらでもない → 0
 */
short sw_lamp_must_on(short no)
{
    /* [F10] ここから */
    if (is_sw_down(no) == 1) {
        return 1;
    }
    if (is_song_chosen(no) == 1) {
        return 1;
    }
    return 0;
    /* [F10] ここまで */
}

/* [F11] Lv2  ボタン 1 個分の LED を、点けるか消すかする
 *   目的   : F10 の結果を、実際の光に変える
 *   ないと : 調べただけで、光が変わらない
 *   例     : 理由がある → 点く、ない → 消える
 */
void sw_lamp_show(short no)
{
    /* [F11] ここから */
    if (sw_lamp_must_on(no) == 1) {
        sw_lamp_on(no);
    } else {
        sw_lamp_off(no);
    }
    /* [F11] ここまで */
}

/* [F12] Lv4  4 個のボタンの LED を全部見直す
 *   目的   : 0.01 秒ごとに 4 個とも見直すので、消し忘れが起きない
 *   ないと : 1 個しか光らない
 *   例     : SOS の再生中 → LED4 だけが点く
 */
void sw_lamps_show(void)
{
    short i;

    /* [F12] ここから */
    for (i = 0; i < SW_COUNT; i++) {
        sw_lamp_show(i);
    }
    /* [F12] ここまで */
}

/* [F13] Lv3  部品に合わせて、短点か長点の LED を点ける
 *   目的   : 今の部品が点か線かを、違う LED で見せる
 *   ないと : 短点と長点の LED が光らない
 *   例     : DOT → LED1、DASH → LED3、GAP → 両方消える
 */
void morse_lamps_show(short part)
{
    /* [F13] ここから */
    morse_lamps_off();
    if (part == DOT) {
        dot_lamp_on();
    }
    if (part == DASH) {
        dash_lamp_on();
    }
    /* [F13] ここまで */
}
