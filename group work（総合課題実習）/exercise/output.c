/* output.c : A 担当「光と車輪」
 * LED と車輪を、点ける・消す・動かす・止める */
#include "functions.h"

/* [A1] Lv1  橙の LED（H8マイコン備え付け）を点ける
 *   処理 : 端子 P60 に 0 を出して、橙の LED を点灯する
 *   目的 : 短点・長点の間、「今鳴っている」ことを光で見せる
 */
void led_orange_on(void)
{
    /* 手順 1 : 端子 PIN_ORANGE に 0 を出す（この LED は 0 で点く） */

}

/* [A2] Lv1  橙の LED（H8マイコン備え付け）を消す
 *   処理 : 端子 P60 に 1 を出して、橙の LED を消灯する
 *   目的 : 点と点の間に光を消して、区切りを見せる
 */
void led_orange_off(void)
{
    /* 手順 1 : 端子 PIN_ORANGE に 1 を出す（1 で消える） */

}

/* [A3] Lv1  緑の LED（H8マイコン備え付け）を点ける
 *   処理 : 端子 P64 に 0 を出して、緑の LED を点灯する
 *   目的 : 「ボタンを押していい」ことを知らせる
 */
void led_green_on(void)
{
    /* 手順 1 : 端子 PIN_GREEN に 0 を出す（0 で点く） */

}

/* [A4] Lv1  緑の LED（H8マイコン備え付け）を消す
 *   処理 : 端子 P64 に 1 を出して、緑の LED を消灯する
 *   目的 : 再生中に緑を消して、待機中と見分ける
 */
void led_green_off(void)
{
    /* 手順 1 : 端子 PIN_GREEN に 1 を出す（1 で消える） */

}

/* [A5] Lv1  LED を両方消す
 *   処理 : 橙の LED と緑の LED を、続けて消灯する
 *   目的 : 2 つを消す仕事を、1 回の呼び出しで済ませる
 */
void led_all_off(void)
{
    /* 手順 1 : led_orange_off を呼ぶ */
    /* 手順 2 : led_green_off を呼ぶ */

}

/* [A6] Lv1  左右のモータに力を入れる
 *   処理 : 端子 P61 と P62 に 1 を出して、左右のモータの駆動を入れる
 *   目的 : 車輪を回す。向きは A8 で決めておく
 */
void motor_power_on(void)
{
    /* 手順 1 : 端子 PIN_M1_POWER に 1 を出す */
    /* 手順 2 : 端子 PIN_M2_POWER に 1 を出す */

}

/* [A7] Lv1  左右のモータの力を切る
 *   処理 : 端子 P61 と P62 に 0 を出して、左右のモータの駆動を切る
 *   目的 : 車輪を止める。安全のために一番大事な関数
 */
void motor_power_off(void)
{
    /* 手順 1 : 端子 PIN_M1_POWER に 0 を出す */
    /* 手順 2 : 端子 PIN_M2_POWER に 0 を出す */

}

/* [A8] Lv1  車輪の向きを「前」にする
 *   処理 : 端子 P30〜P33 に、config.h で決めた前進の組み合わせを出す
 *   目的 : 駆動を入れる前に、回る向きを前に決めておく
 */
void motor_set_forward(void)
{
    /* 手順 1 : 端子 PIN_M1_A に FORWARD_M1_A を出す */
    /* 手順 2 : 端子 PIN_M1_B に FORWARD_M1_B を出す */
    /* 手順 3 : 端子 PIN_M2_A に FORWARD_M2_A を出す */
    /* 手順 4 : 端子 PIN_M2_B に FORWARD_M2_B を出す */

}

/* [A9] Lv1  車輪の向きを「なし」にする
 *   処理 : 端子 P30〜P33 に、すべて 0 を出す
 *   目的 : 止めたあとに、向きの設定を残さない
 */
void motor_set_free(void)
{
    /* 手順 1 : 端子 PIN_M1_A に 0 を出す */
    /* 手順 2 : 端子 PIN_M1_B に 0 を出す */
    /* 手順 3 : 端子 PIN_M2_A に 0 を出す */
    /* 手順 4 : 端子 PIN_M2_B に 0 を出す */

}

/* [A10] Lv1  前に走る
 *   処理 : 向きを前進にしてから、モータの駆動を入れる
 *   目的 : 「向きを決める」と「力を入れる」を、正しい順番でまとめる
 */
void motor_forward(void)
{
    /* 手順 1 : motor_set_forward を呼ぶ（先に向き） */
    /* 手順 2 : motor_power_on を呼ぶ（あとから力） */

}

/* [A11] Lv1  車輪を止める
 *   処理 : モータの駆動を切ってから、向きの端子をすべて 0 にする
 *   目的 : 「力を切る」と「向きをなしにする」を、正しい順番でまとめる
 */
void motor_stop(void)
{
    /* 手順 1 : motor_power_off を呼ぶ（先に力を切る） */
    /* 手順 2 : motor_set_free を呼ぶ */

}

/* [A12] Lv1  「休み」の見た目にする
 *   処理 : モータを停止し、橙・緑の LED と LED3〜LED6 を消灯する
 *   目的 : 点と点の間や停止のときに、動きと光をまとめて止める
 */
void show_stop(void)
{
    /* 手順 1 : motor_stop を呼ぶ */
    /* 手順 2 : led_all_off を呼ぶ */
    /* 手順 3 : morse_lamps_off を呼ぶ（LED3〜LED6） */

}

/* [A13] Lv1  「待機中」の見た目にする
 *   処理 : モータを停止し、橙の LED を消灯して、緑の LED を点灯する
 *   目的 : ボタンを押してよい状態だと知らせる
 */
void show_wait(void)
{
    /* 手順 1 : motor_stop を呼ぶ */
    /* 手順 2 : led_orange_off を呼ぶ */
    /* 手順 3 : led_green_on を呼ぶ */

}

/* [A14] Lv1  「符号を出している」見た目にする
 *   処理 : 緑の LED を消灯し、橙の LED を点灯して、前進する
 *   目的 : 前進と橙の LED の点灯を、必ず同時に行う
 */
void show_run(void)
{
    /* 手順 1 : led_green_off を呼ぶ */
    /* 手順 2 : led_orange_on を呼ぶ */
    /* 手順 3 : motor_forward を呼ぶ */

}

/* [A15] Lv1  車輪の向きを「後ろ」にする
 *   処理 : 端子 P30〜P33 に、前進の A と B を入れ替えた値を出す
 *   目的 : 駆動を入れる前に、回る向きを後ろに決めておく
 */
void motor_set_back(void)
{
    /* 手順 1 : 端子 PIN_M1_A に FORWARD_M1_B を出す（A と B を入れ替える） */
    /* 手順 2 : 端子 PIN_M1_B に FORWARD_M1_A を出す */
    /* 手順 3 : 端子 PIN_M2_A に FORWARD_M2_B を出す */
    /* 手順 4 : 端子 PIN_M2_B に FORWARD_M2_A を出す */

}

/* [A16] Lv1  後ろに走る
 *   処理 : 向きを後退にしてから、モータの駆動を入れる
 *   目的 : 「向きを決める」と「力を入れる」を、正しい順番でまとめる
 */
void motor_back(void)
{
    /* 手順 1 : motor_set_back を呼ぶ（先に向き） */
    /* 手順 2 : motor_power_on を呼ぶ（あとから力） */

}

/* [A17] Lv1  「符号を出しながら後ろへ走る」見た目にする
 *   処理 : 緑の LED を消灯し、橙の LED を点灯して、後退する
 *   目的 : 後退と橙の LED の点灯を、必ず同時に行う
 */
void show_back(void)
{
    /* 手順 1 : led_green_off を呼ぶ */
    /* 手順 2 : led_orange_on を呼ぶ */
    /* 手順 3 : motor_back を呼ぶ */

}
