/* app.c : E 担当「進行」
 * 待つ → 準備する → 再生する、の順番を決める */
#include "functions.h"

short app_state;    /* 今の状態（待機・準備・再生・ステージ） */
short app_timer;    /* 準備を始めてからの時間 */
short app_song;     /* 選ばれたモールス信号 */

/* [E1] Lv1  タイマを 1 増やす
 *   目的   : 準備を始めてからの時間を数える
 *   ないと : 準備がいつまでも終わらない
 *   例     : app_timer が 5 → 6
 */
void app_timer_up(void)
{
    /* [E1] ここから */
    app_timer++;
    /* [E1] ここまで */
}

/* [E2] Lv1  「待機」に切り替える
 *   目的   : 再生が終わったり、止められたりしたら、ここへ戻る
 *   ないと : 2 つ目のモールス信号を選べない
 *   例     : 呼ぶと app_state が STATE_WAIT、app_timer が 0
 */
void go_wait(void)
{
    /* [E2] ここから */
    app_state = STATE_WAIT;
    app_timer = 0;
    /* [E2] ここまで */
}

/* [E3] Lv1  「準備」に切り替える
 *   目的   : いきなり走ると危ないので、1 秒待つ状態を作る
 *   ないと : ボタンから手を離す前に走り出す
 *   例     : 呼ぶと app_state が STATE_READY、app_timer が 0
 */
void go_ready(void)
{
    /* [E3] ここから */
    app_state = STATE_READY;
    app_timer = 0;
    /* [E3] ここまで */
}

/* [E4] Lv1  「再生」に切り替える
 *   目的   : 選んだモールス信号を先頭にセットしてから、再生を始める
 *   ないと : 前のモールス信号の続きから始まる
 *   例     : 呼ぶと app_state が STATE_PLAY、モールス信号は先頭
 */
void go_play(void)
{
    /* [E4] ここから */
    play_start(app_song);
    app_state = STATE_PLAY;
    app_timer = 0;
    /* [E4] ここまで */
}

/* [E5] Lv1  電源を入れた直後の準備をする
 *   目的   : ボタンを最初の状態にして、待機から始める
 *   ないと : 最初の動きが毎回変わる
 *   例     : 呼ぶと、待機の状態になる
 */
void app_init(void)
{
    /* [E5] ここから */
    sw_init();
    go_wait();
    /* [E5] ここまで */
}

/* [E6] Lv2  準備の 1 秒が終わったか調べる
 *   目的   : 走り出すタイミングを決める
 *   ないと : 準備のまま、走り出さない
 *   例     : app_timer が 100 → 1、99 → 0
 */
short ready_is_over(void)
{
    /* [E6] ここから */
    if (app_timer >= READY_TICKS) {
        return 1;
    }
    return 0;
    /* [E6] ここまで */
}

/* [E7] Lv2  点滅の「点く番」か調べる
 *   目的   : 時間を 10 で割った商が偶数なら点灯、奇数なら消灯。0.1 秒ごとに入れ替わる
 *   ないと : 点滅せず、走り出す合図が分からない
 *   例     : app_timer が 0〜9 → 1、10〜19 → 0、20〜29 → 1
 */
short blink_is_on(void)
{
    /* [E7] ここから */
    if ((app_timer / BLINK_TICKS) % 2 == 0) {
        return 1;
    }
    return 0;
    /* [E7] ここまで */
}

/* [E8] Lv2  準備中の点滅を見せる
 *   目的   : 「もうすぐ走ります」と周りに知らせる
 *   ないと : 急に走り出したように見える
 *   例     : 点く番 → 緑が点灯、消える番 → 消灯
 */
void show_ready(void)
{
    /* [E8] ここから */
    if (blink_is_on() == 1) {
        show_wait();
    } else {
        show_stop();
    }
    /* [E8] ここまで */
}

/* [E9] Lv3  再生を止める理由があるか調べる
 *   目的   : 止める理由は 3 つ。どれか 1 つでも当てはまれば止める
 *   ないと : 停止ボタンを押しても止まらない
 *   例     : 停止ボタン → 1、モールス信号の途中で何もなし → 0
 */
short play_must_stop(short button)
{
    /* [E9] ここから */
    if (is_stop_button(button) == 1) {
        return 1;
    }
    if (round_is_end() == 1) {
        return 1;
    }
    if (play_is_too_long() == 1) {
        return 1;
    }
    return 0;
    /* [E9] ここまで */
}

/* [E10] Lv3  待機中の仕事をする
 *   目的   : 緑を点けて待ち、押されたボタンに合わせて次へ進む
 *   ないと : ボタンを押しても、何も起きない
 *   例     : SW1 → モールス信号を OK にして、準備へ。SW2 → ステージへ
 */
void do_wait(short button)
{
    /* [E10] ここから */
    show_wait();
    if (is_play_button(button) == 1) {
        app_song = sw_to_song(button);
        go_ready();
    }
    if (is_stage_button(button) == 1) {
        stage_next();
    }
    /* [E10] ここまで */
}

/* [E11] Lv3  準備中の仕事をする
 *   目的   : 点滅しながら 1 秒待つ。停止ボタンなら、走らずに戻る
 *   ないと : 準備中にやめられない
 *   例     : 停止ボタン → 待機へ、1 秒たった → 再生へ
 */
void do_ready(short button)
{
    /* [E11] ここから */
    show_ready();
    app_timer_up();
    if (ready_is_over() == 1) {
        go_play();
    }
    if (is_stop_button(button) == 1) {
        go_wait();
    }
    /* [E11] ここまで */
}

/* [E12] Lv2  再生中の仕事をする
 *   目的   : 止める理由があれば止め、なければモールス信号を進める
 *   ないと : モールス信号が始まらない、または終わらない
 *   例     : 停止ボタン → 止まって待機へ
 */
void do_play(short button)
{
    /* [E12] ここから */
    if (play_must_stop(button) == 1) {
        show_stop();
        go_wait();
    } else {
        play_tick();
    }
    /* [E12] ここまで */
}

/* [E13] Lv4  0.01 秒待つ
 *   目的   : コンピュータは速すぎるので、何もしない繰り返しで時間をつぶす
 *   ないと : モールス信号が一瞬で終わる
 *   例     : 約 0.01 秒後に戻る（実機で時間を測る）
 */
void wait_tick(void)
{
    volatile short i;

    /* [E13] ここから */
    for (i = 0; i < WAIT_LOOP; i++) {
        ;
    }
    /* [E13] ここまで */
}

/* 完成済み（変更しない）
 * 0.01 秒に 1 回呼ばれる。ボタンを調べて、今の状態の仕事をする */
void app_tick(void)
{
    short button = sw_find();

    if (app_state == STATE_WAIT) {
        do_wait(button);
    } else if (app_state == STATE_READY) {
        do_ready(button);
    } else if (app_state == STATE_PLAY) {
        do_play(button);
    } else if (app_state == STATE_STAGE) {
        do_stage(button);
    } else {
        show_stop();
        go_wait();
    }
    if (app_state != STATE_STAGE) {
        song_lamps_show();    /* ステージ中の LED は、stage.c が光らせる */
    }
}
