/* output.c : A 担当「光と車輪」
 * LED と車輪を、点ける・消す・動かす・止める */
#include "functions.h"

/* [A1] Lv1  橙の LED（H8マイコン備え付け）を点ける
 *   処理 : 端子 P60 に 0 を出して、橙の LED を点灯する
 *   目的 : 短点・長点の間、「今鳴っている」ことを光で見せる
 *   例   : 呼ぶと橙が点く
 */
void led_orange_on(void)
{
    /* [A1] ここから */
    pin_write(PIN_ORANGE, 0);
    /* [A1] ここまで */
}

/* [A2] Lv1  橙の LED（H8マイコン備え付け）を消す
 *   処理 : 端子 P60 に 1 を出して、橙の LED を消灯する
 *   目的 : 点と点の間に光を消して、区切りを見せる
 *   例   : 呼ぶと橙が消える
 */
void led_orange_off(void)
{
    /* [A2] ここから */
    pin_write(PIN_ORANGE, 1);
    /* [A2] ここまで */
}

/* [A3] Lv1  緑の LED（H8マイコン備え付け）を点ける
 *   処理 : 端子 P64 に 0 を出して、緑の LED を点灯する
 *   目的 : 「ボタンを押していい」ことを知らせる
 *   例   : 呼ぶと緑が点く
 */
void led_green_on(void)
{
    /* [A3] ここから */
    pin_write(PIN_GREEN, 0);
    /* [A3] ここまで */
}

/* [A4] Lv1  緑の LED（H8マイコン備え付け）を消す
 *   処理 : 端子 P64 に 1 を出して、緑の LED を消灯する
 *   目的 : 再生中に緑を消して、待機中と見分ける
 *   例   : 呼ぶと緑が消える
 */
void led_green_off(void)
{
    /* [A4] ここから */
    pin_write(PIN_GREEN, 1);
    /* [A4] ここまで */
}

/* [A5] Lv1  LED を両方消す
 *   処理 : 橙の LED と緑の LED を、続けて消灯する
 *   目的 : 2 つを消す仕事を、1 回の呼び出しで済ませる
 *   例   : 呼ぶと橙も緑も消える
 */
void led_all_off(void)
{
    /* [A5] ここから */
    led_orange_off();
    led_green_off();
    /* [A5] ここまで */
}

/* [A6] Lv1  左右のモータに力を入れる
 *   処理 : 端子 P61 と P62 に 1 を出して、左右のモータの駆動を入れる
 *   目的 : 車輪を回す。向きは A8 で決めておく
 *   例   : 呼ぶと P61 と P62 が 1 になる
 */
void motor_power_on(void)
{
    /* [A6] ここから */
    pin_write(PIN_M1_POWER, 1);
    pin_write(PIN_M2_POWER, 1);
    /* [A6] ここまで */
}

/* [A7] Lv1  左右のモータの力を切る
 *   処理 : 端子 P61 と P62 に 0 を出して、左右のモータの駆動を切る
 *   目的 : 車輪を止める。安全のために一番大事な関数
 *   例   : 呼ぶと P61 と P62 が 0 になる
 */
void motor_power_off(void)
{
    /* [A7] ここから */
    pin_write(PIN_M1_POWER, 0);
    pin_write(PIN_M2_POWER, 0);
    /* [A7] ここまで */
}

/* [A8] Lv1  車輪の向きを「前」にする
 *   処理 : 端子 P30〜P33 に、config.h で決めた前進の組み合わせを出す
 *   目的 : 駆動を入れる前に、回る向きを前に決めておく
 *   例   : 呼ぶと 4 本の線が、前進の組み合わせになる
 */
void motor_set_forward(void)
{
    /* [A8] ここから */
    pin_write(PIN_M1_A, FORWARD_M1_A);
    pin_write(PIN_M1_B, FORWARD_M1_B);
    pin_write(PIN_M2_A, FORWARD_M2_A);
    pin_write(PIN_M2_B, FORWARD_M2_B);
    /* [A8] ここまで */
}

/* [A9] Lv1  車輪の向きを「なし」にする
 *   処理 : 端子 P30〜P33 に、すべて 0 を出す
 *   目的 : 止めたあとに、向きの設定を残さない
 *   例   : 呼ぶと 4 本の線が、すべて 0 になる
 */
void motor_set_free(void)
{
    /* [A9] ここから */
    pin_write(PIN_M1_A, 0);
    pin_write(PIN_M1_B, 0);
    pin_write(PIN_M2_A, 0);
    pin_write(PIN_M2_B, 0);
    /* [A9] ここまで */
}

/* [A10] Lv1  前に走る
 *   処理 : 向きを前進にしてから、モータの駆動を入れる
 *   目的 : 「向きを決める」と「力を入れる」を、正しい順番でまとめる
 *   例   : 呼ぶと車輪が前に回る
 */
void motor_forward(void)
{
    /* [A10] ここから */
    motor_set_forward();
    motor_power_on();
    /* [A10] ここまで */
}

/* [A11] Lv1  車輪を止める
 *   処理 : モータの駆動を切ってから、向きの端子をすべて 0 にする
 *   目的 : 「力を切る」と「向きをなしにする」を、正しい順番でまとめる
 *   例   : 呼ぶと車輪が止まる
 */
void motor_stop(void)
{
    /* [A11] ここから */
    motor_power_off();
    motor_set_free();
    /* [A11] ここまで */
}

/* [A12] Lv1  「休み」の見た目にする
 *   処理 : モータを停止し、橙・緑の LED と LED3〜LED6 を消灯する
 *   目的 : 点と点の間や停止のときに、動きと光をまとめて止める
 *   例   : 呼ぶと、停止して、橙・緑・LED3〜LED6 が消える
 */
void show_stop(void)
{
    /* [A12] ここから */
    motor_stop();
    led_all_off();
    morse_lamps_off();
    /* [A12] ここまで */
}

/* [A13] Lv1  「待機中」の見た目にする
 *   処理 : モータを停止し、橙の LED を消灯して、緑の LED を点灯する
 *   目的 : ボタンを押してよい状態だと知らせる
 *   例   : 呼ぶと、停止して緑だけ点灯
 */
void show_wait(void)
{
    /* [A13] ここから */
    motor_stop();
    led_orange_off();
    led_green_on();
    /* [A13] ここまで */
}

/* [A14] Lv1  「符号を出している」見た目にする
 *   処理 : 緑の LED を消灯し、橙の LED を点灯して、前進する
 *   目的 : 前進と橙の LED の点灯を、必ず同時に行う
 *   例   : 呼ぶと、前進して橙だけ点灯
 */
void show_run(void)
{
    /* [A14] ここから */
    led_green_off();
    led_orange_on();
    motor_forward();
    /* [A14] ここまで */
}

/* [A15] Lv1  車輪の向きを「後ろ」にする
 *   処理 : 端子 P30〜P33 に、前進の A と B を入れ替えた値を出す
 *   目的 : 駆動を入れる前に、回る向きを後ろに決めておく
 *   例   : 呼ぶと 4 本の線が、後退の組み合わせになる
 */
void motor_set_back(void)
{
    /* [A15] ここから */
    pin_write(PIN_M1_A, FORWARD_M1_B);
    pin_write(PIN_M1_B, FORWARD_M1_A);
    pin_write(PIN_M2_A, FORWARD_M2_B);
    pin_write(PIN_M2_B, FORWARD_M2_A);
    /* [A15] ここまで */
}

/* [A16] Lv1  後ろに走る
 *   処理 : 向きを後退にしてから、モータの駆動を入れる
 *   目的 : 「向きを決める」と「力を入れる」を、正しい順番でまとめる
 *   例   : 呼ぶと車輪が後ろに回る
 */
void motor_back(void)
{
    /* [A16] ここから */
    motor_set_back();
    motor_power_on();
    /* [A16] ここまで */
}

/* [A17] Lv1  「符号を出しながら後ろへ走る」見た目にする
 *   処理 : 緑の LED を消灯し、橙の LED を点灯して、後退する
 *   目的 : 後退と橙の LED の点灯を、必ず同時に行う
 *   例   : 呼ぶと、後退して橙だけ点灯
 */
void show_back(void)
{
    /* [A17] ここから */
    led_green_off();
    led_orange_on();
    motor_back();
    /* [A17] ここまで */
}
