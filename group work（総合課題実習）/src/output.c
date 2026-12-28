/* output.c : A 担当「光と車輪」
 * LED と車輪を、点ける・消す・動かす・止める */
#include "functions.h"

/* [A1] Lv1  橙の LED（H8マイコン備え付け）を点ける
 *   目的   : 短点・長点の間、「今鳴っている」ことを光で見せる
 *   ないと : 走っているのに光らない
 *   例     : 呼ぶと橙が点く
 */
void led_orange_on(void)
{
    /* [A1] ここから */
    pin_write(PIN_ORANGE, 0);
    /* [A1] ここまで */
}

/* [A2] Lv1  橙の LED（H8マイコン備え付け）を消す
 *   目的   : 点と点の間に光を消して、区切りを見せる
 *   ないと : 光りっぱなしで、符号が読めない
 *   例     : 呼ぶと橙が消える
 */
void led_orange_off(void)
{
    /* [A2] ここから */
    pin_write(PIN_ORANGE, 1);
    /* [A2] ここまで */
}

/* [A3] Lv1  緑の LED（H8マイコン備え付け）を点ける
 *   目的   : 「ボタンを押していい」ことを知らせる
 *   ないと : 電源が入っているか分からない
 *   例     : 呼ぶと緑が点く
 */
void led_green_on(void)
{
    /* [A3] ここから */
    pin_write(PIN_GREEN, 0);
    /* [A3] ここまで */
}

/* [A4] Lv1  緑の LED（H8マイコン備え付け）を消す
 *   目的   : 再生中に緑を消して、待機中と見分ける
 *   ないと : 再生中も緑が点いたままになる
 *   例     : 呼ぶと緑が消える
 */
void led_green_off(void)
{
    /* [A4] ここから */
    pin_write(PIN_GREEN, 1);
    /* [A4] ここまで */
}

/* [A5] Lv1  LED を両方消す
 *   目的   : 2 つを消す仕事を、1 回の呼び出しで済ませる
 *   ないと : 消す場所ごとに 2 行書くことになり、書き忘れる
 *   例     : 呼ぶと橙も緑も消える
 */
void led_all_off(void)
{
    /* [A5] ここから */
    led_orange_off();
    led_green_off();
    /* [A5] ここまで */
}

/* [A6] Lv1  左右のモータに力を入れる
 *   目的   : 車輪を回す。向きは A8 で決めておく
 *   ないと : 向きを決めても、車輪が回らない
 *   例     : 呼ぶと P61 と P62 が 1 になる
 */
void motor_power_on(void)
{
    /* [A6] ここから */
    pin_write(PIN_M1_POWER, 1);
    pin_write(PIN_M2_POWER, 1);
    /* [A6] ここまで */
}

/* [A7] Lv1  左右のモータの力を切る
 *   目的   : 車輪を止める。安全のために一番大事な関数
 *   ないと : 車輪が止まらない
 *   例     : 呼ぶと P61 と P62 が 0 になる
 */
void motor_power_off(void)
{
    /* [A7] ここから */
    pin_write(PIN_M1_POWER, 0);
    pin_write(PIN_M2_POWER, 0);
    /* [A7] ここまで */
}

/* [A8] Lv1  車輪の向きを「前」にする
 *   目的   : モータは 2 本の線の 0 と 1 の組み合わせで、回る向きが決まる
 *   ないと : どちらに回るか決まらない
 *   例     : 呼ぶと 4 本の線が、前進の組み合わせになる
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
 *   目的   : 4 本とも 0 にすると、モータに電気が流れない
 *   ないと : 力を切ったあとに、向きの設定だけが残る
 *   例     : 呼ぶと 4 本の線が、すべて 0 になる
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
 *   目的   : 「向きを決める」と「力を入れる」を、正しい順番でまとめる
 *   ないと : 呼ぶ人が順番を間違えると、違う向きに動く
 *   例     : 呼ぶと車輪が前に回る
 */
void motor_forward(void)
{
    /* [A10] ここから */
    motor_set_forward();
    motor_power_on();
    /* [A10] ここまで */
}

/* [A11] Lv1  車輪を止める
 *   目的   : 「力を切る」と「向きをなしにする」を、正しい順番でまとめる
 *   ないと : 止め忘れる線が出る
 *   例     : 呼ぶと車輪が止まる
 */
void motor_stop(void)
{
    /* [A11] ここから */
    motor_power_off();
    motor_set_free();
    /* [A11] ここまで */
}

/* [A12] Lv1  「休み」の見た目にする
 *   目的   : 点と点の間は、止まって、光も全部消す
 *   ないと : 符号の区切りが見えない
 *   例     : 呼ぶと、停止して、橙・緑・短点・長点の LED が消える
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
 *   目的   : 止まって、緑だけを点ける
 *   ないと : ボタンを押していいか分からない
 *   例     : 呼ぶと、停止して緑だけ点灯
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
 *   目的   : 走ることと、橙を点けることを必ず一緒にする
 *   ないと : 光と走りがずれる
 *   例     : 呼ぶと、前進して橙だけ点灯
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
 *   目的   : 前進のときと、2 本の線の値を入れ替えると、逆に回る
 *   ないと : OK でも前へ走る
 *   例     : 呼ぶと 4 本の線が、後退の組み合わせになる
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
 *   目的   : 「向きを決める」と「力を入れる」を、正しい順番でまとめる
 *   ないと : 呼ぶ人が順番を間違えると、違う向きに動く
 *   例     : 呼ぶと車輪が後ろに回る
 */
void motor_back(void)
{
    /* [A16] ここから */
    motor_set_back();
    motor_power_on();
    /* [A16] ここまで */
}

/* [A17] Lv1  「符号を出しながら後ろへ走る」見た目にする
 *   目的   : show_run と同じ光で、向きだけを後ろにする
 *   ないと : 後退のときだけ光らない
 *   例     : 呼ぶと、後退して橙だけ点灯
 */
void show_back(void)
{
    /* [A17] ここから */
    led_green_off();
    led_orange_on();
    motor_back();
    /* [A17] ここまで */
}
