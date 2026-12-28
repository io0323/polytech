/* app.c : E 担当「進行」
 * 待つ → 準備する → 再生する、の順番を決める */
#include "functions.h"

short app_state;    /* 今の状態（待機・準備・再生・ステージ） */
short app_timer;    /* 準備を始めてからの時間 */
short app_song;     /* 選ばれたモールス信号 */

/* [E1] Lv1  タイマを 1 増やす
 *   処理 : 準備を始めてからの時間 app_timer を 1 増やす
 *   目的 : 準備の 1 秒と、点滅の間隔を計る
 *   例   : app_timer が 5 → 6
 */
void app_timer_up(void)
{
    /* [E1] ここから */
    /* 手順 1 : app_timer を 1 増やす */

    /* [E1] ここまで */
}

/* [E2] Lv1  「待機」に切り替える
 *   処理 : 状態を STATE_WAIT（待機）にし、app_timer を 0 にする
 *   目的 : 再生やステージが終わったあと、次のボタンを待てるようにする
 *   例   : 呼ぶと app_state が STATE_WAIT、app_timer が 0
 */
void go_wait(void)
{
    /* [E2] ここから */
    /* 手順 1 : app_state に STATE_WAIT を入れる */
    /* 手順 2 : app_timer に 0 を入れる */

    /* [E2] ここまで */
}

/* [E3] Lv1  「準備」に切り替える
 *   処理 : 状態を STATE_READY（準備）にし、app_timer を 0 にする
 *   目的 : いきなり走ると危ないので、1 秒待つ状態を作る
 *   例   : 呼ぶと app_state が STATE_READY、app_timer が 0
 */
void go_ready(void)
{
    /* [E3] ここから */
    /* 手順 1 : app_state に STATE_READY を入れる */
    /* 手順 2 : app_timer に 0 を入れる */

    /* [E3] ここまで */
}

/* [E4] Lv1  「再生」に切り替える
 *   処理 : 選ばれたモールス信号を先頭に設定し、状態を STATE_PLAY（再生）にする
 *   目的 : 前の再生の続きからではなく、最初から再生する
 *   例   : 呼ぶと app_state が STATE_PLAY、モールス信号は先頭
 */
void go_play(void)
{
    /* [E4] ここから */
    /* 手順 1 : play_start(app_song) を呼ぶ */
    /* 手順 2 : app_state に STATE_PLAY を入れる */
    /* 手順 3 : app_timer に 0 を入れる */

    /* [E4] ここまで */
}

/* [E5] Lv1  電源を入れた直後の準備をする
 *   処理 : ボタンの状態を初期化してから、待機の状態にする
 *   目的 : 電源を入れた直後の動きを、毎回同じにする
 *   例   : 呼ぶと、待機の状態になる
 */
void app_init(void)
{
    /* [E5] ここから */
    /* 手順 1 : sw_init を呼ぶ */
    /* 手順 2 : go_wait を呼ぶ */

    /* [E5] ここまで */
}

/* [E6] Lv2  準備の 1 秒が終わったか調べる
 *   処理 : app_timer が READY_TICKS（1 秒）以上なら 1、短ければ 0 を返す
 *   目的 : 走り出すタイミングを決める
 *   例   : app_timer が 100 → 1、99 → 0
 */
short ready_is_over(void)
{
    /* [E6] ここから */
    /* 手順 1 : もし app_timer が READY_TICKS 以上なら、1 を返す */
    /* 手順 2 : そうでなければ、0 を返す */

    return -1;    /* 書けたら、この行を消す */
    /* [E6] ここまで */
}

/* [E7] Lv2  点滅の「点く番」か調べる
 *   処理 : app_timer を BLINK_TICKS で割った商が偶数なら 1、奇数なら 0 を返す
 *   目的 : 0.1 秒ごとの点滅を作る
 *   例   : app_timer が 0〜9 → 1、10〜19 → 0、20〜29 → 1
 */
short blink_is_on(void)
{
    /* [E7] ここから */
    /* 手順 1 : もし (app_timer / BLINK_TICKS) % 2 が 0 なら、1 を返す */
    /* 手順 2 : そうでなければ、0 を返す */

    return -1;    /* 書けたら、この行を消す */
    /* [E7] ここまで */
}

/* [E8] Lv2  準備中の点滅を見せる
 *   処理 : 点く番なら緑の LED を点灯し、消える番なら消灯する。モータは停止のまま
 *   目的 : 「もうすぐ走ります」と周りに知らせる
 *   例   : 点く番 → 緑が点灯、消える番 → 消灯
 */
void show_ready(void)
{
    /* [E8] ここから */
    /* 手順 1 : もし blink_is_on() が 1 なら、show_wait を呼ぶ（緑が点く） */
    /* 手順 2 : そうでなければ、show_stop を呼ぶ（消える） */

    /* [E8] ここまで */
}

/* [E9] Lv3  再生を止める理由があるか調べる
 *   処理 : 停止ボタン、10 回の終わり、75 秒経過のどれかに当てはまれば 1、なければ 0 を返す
 *   目的 : 止める条件を 1 か所にまとめ、必ず止まるようにする
 *   例   : 停止ボタン → 1、モールス信号の途中で何もなし → 0
 */
short play_must_stop(short button)
{
    /* [E9] ここから */
    /* 手順 1 : もし is_stop_button(button) が 1 なら、1 を返す（停止ボタン） */
    /* 手順 2 : もし round_is_end() が 1 なら、1 を返す（10 回の終わり） */
    /* 手順 3 : もし play_is_too_long() が 1 なら、1 を返す（長すぎ） */
    /* 手順 4 : どれでもなければ、0 を返す */

    return -1;    /* 書けたら、この行を消す */
    /* [E9] ここまで */
}

/* [E10] Lv3  待機中の仕事をする
 *   処理 : 緑の LED を点灯する。SW0・SW1 ならモールス信号を決めて準備へ、SW2 ならステージへ移る
 *   目的 : 押されたボタンに合わせて、次の状態へ進む
 *   例   : SW1 → モールス信号を OK にして、準備へ。SW2 → ステージへ
 */
void do_wait(short button)
{
    /* [E10] ここから */
    /* 手順 1 : show_wait を呼ぶ */
    /* 手順 2 : もし is_play_button(button) が 1 なら、次の 2 つをする */
    /*        app_song に sw_to_song(button) の値を入れる */
    /*        go_ready を呼ぶ */
    /* 手順 3 : もし is_stage_button(button) が 1 なら、stage_next を呼ぶ */

    /* [E10] ここまで */
}

/* [E11] Lv3  準備中の仕事をする
 *   処理 : 緑の LED を点滅させながら時間を数え、1 秒たてば再生へ、停止ボタンなら待機へ移る
 *   目的 : 走り出す前に、手を離す時間を取る
 *   例   : 停止ボタン → 待機へ、1 秒たった → 再生へ
 */
void do_ready(short button)
{
    /* [E11] ここから */
    /* 手順 1 : show_ready を呼ぶ */
    /* 手順 2 : app_timer_up を呼ぶ */
    /* 手順 3 : もし ready_is_over() が 1 なら、go_play を呼ぶ */
    /* 手順 4 : もし is_stop_button(button) が 1 なら、go_wait を呼ぶ（停止を優先するので最後に書く） */

    /* [E11] ここまで */
}

/* [E12] Lv2  再生中の仕事をする
 *   処理 : 止める理由があれば停止して待機へ移り、なければ再生を 0.01 秒分だけ進める
 *   目的 : 再生中でも、いつでも止められるようにする
 *   例   : 停止ボタン → 止まって待機へ
 */
void do_play(short button)
{
    /* [E12] ここから */
    /* 手順 1 : もし play_must_stop(button) が 1 なら、次の 2 つをする */
    /*        show_stop を呼ぶ */
    /*        go_wait を呼ぶ */
    /* 手順 2 : そうでなければ、play_tick を呼ぶ */

    /* [E12] ここまで */
}

/* [E13] Lv4  0.01 秒待つ
 *   処理 : 何もしないくり返しを WAIT_LOOP 回行い、約 0.01 秒たってから戻る
 *   目的 : モールス信号を、人が読める速さに合わせる
 *   例   : 約 0.01 秒後に戻る（実機で時間を測る）
 */
void wait_tick(void)
{
    volatile short i;

    /* [E13] ここから */
    /* 手順 1 : i を 0 から始めて、WAIT_LOOP より小さい間くり返す（中身は ; だけ） */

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
