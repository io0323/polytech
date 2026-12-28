/* stage.c : 完成済み（変更しない）
 * ステージ。SW2 を押すたびに、メンバー 1 人目 → 2 人目 → … → 6 人目 → 1 人目と進む。
 * member1.c〜member6.c の表のとおりに、モールス信号に合わせて踊り、光る */
#include "functions.h"

short stage_member;    /* 何人目か（0〜5） */
short stage_pos;       /* モールス信号の何番目の部品か */
short stage_left;      /* 今の部品の残り時間 */
short stage_time;      /* このメンバーが始まってからの時間 */

/* 担当者の印：LED4、LED5、LED6 のどれを点けるか（1 で点灯） */
static const short MEMBER_LAMP[MEMBER_COUNT][3] = {
    { 1, 0, 0 },
    { 0, 1, 0 },
    { 0, 0, 1 },
    { 1, 1, 0 },
    { 0, 1, 1 },
    { 1, 1, 1 }
};

/* オーディエンス LED（LED7、LED3、LED1）の端子。ブレッドボードの左から順 */
static const short AUDIENCE_PIN[AUDIENCE_COUNT] = { PIN_LAMP0 + SW_STOP, PIN_DASH, PIN_DOT };

/* メンバーのモールス信号 */
const short *stage_song(short member)
{
    switch (member) {
    case 0:  return MEMBER1_SONG;
    case 1:  return MEMBER2_SONG;
    case 2:  return MEMBER3_SONG;
    case 3:  return MEMBER4_SONG;
    case 4:  return MEMBER5_SONG;
    default: return MEMBER6_SONG;
    }
}

/* メンバーのモールス信号の、部品の数 */
short stage_song_length(short member)
{
    switch (member) {
    case 0:  return MEMBER1_SONG_LENGTH;
    case 1:  return MEMBER2_SONG_LENGTH;
    case 2:  return MEMBER3_SONG_LENGTH;
    case 3:  return MEMBER4_SONG_LENGTH;
    case 4:  return MEMBER5_SONG_LENGTH;
    default: return MEMBER6_SONG_LENGTH;
    }
}

/* row 行目の、no 番目のオーディエンス LED の値（1 で点灯） */
short stage_light(short member, short row, short no)
{
    switch (member) {
    case 0:  return MEMBER1_LIGHT[row][no];
    case 1:  return MEMBER2_LIGHT[row][no];
    case 2:  return MEMBER3_LIGHT[row][no];
    case 3:  return MEMBER4_LIGHT[row][no];
    case 4:  return MEMBER5_LIGHT[row][no];
    default: return MEMBER6_LIGHT[row][no];
    }
}

/* 光り方の行の数 */
short stage_light_length(short member)
{
    switch (member) {
    case 0:  return MEMBER1_LIGHT_LENGTH;
    case 1:  return MEMBER2_LIGHT_LENGTH;
    case 2:  return MEMBER3_LIGHT_LENGTH;
    case 3:  return MEMBER4_LIGHT_LENGTH;
    case 4:  return MEMBER5_LIGHT_LENGTH;
    default: return MEMBER6_LIGHT_LENGTH;
    }
}

/* 部品のときの動き。短点と長点は選んだ動き、ほかは止まる */
short stage_move(short member, short part)
{
    const short *move;

    switch (member) {
    case 0:  move = MEMBER1_MOVE; break;
    case 1:  move = MEMBER2_MOVE; break;
    case 2:  move = MEMBER3_MOVE; break;
    case 3:  move = MEMBER4_MOVE; break;
    case 4:  move = MEMBER5_MOVE; break;
    default: move = MEMBER6_MOVE; break;
    }
    if (part == DOT) {
        return move[0];
    }
    if (part == DASH) {
        return move[1];
    }
    return MOVE_STOP;
}

/* その場で回る。m1_front が 1 なら、M1 を前、M2 を後ろに回す */
static void stage_turn(short m1_front)
{
    if (m1_front == 1) {
        pin_write(PIN_M1_A, FORWARD_M1_A);
        pin_write(PIN_M1_B, FORWARD_M1_B);
        pin_write(PIN_M2_A, FORWARD_M2_B);
        pin_write(PIN_M2_B, FORWARD_M2_A);
    } else {
        pin_write(PIN_M1_A, FORWARD_M1_B);
        pin_write(PIN_M1_B, FORWARD_M1_A);
        pin_write(PIN_M2_A, FORWARD_M2_A);
        pin_write(PIN_M2_B, FORWARD_M2_B);
    }
    motor_power_on();
}

/* 選んだ動きをする */
static void stage_dance(short move)
{
    switch (move) {
    case MOVE_FORWARD: motor_forward(); break;
    case MOVE_BACK:    motor_back(); break;
    case MOVE_RIGHT:   stage_turn(RIGHT_IS_M1); break;
    case MOVE_LEFT:    stage_turn(1 - RIGHT_IS_M1); break;
    default:           motor_stop(); break;
    }
}

/* 電源を入れたとき：最初に SW2 を押したら 1 人目になるようにする */
void stage_init(void)
{
    stage_member = MEMBER_COUNT - 1;
}

/* 次のメンバーのステージを始める。最初の 1 秒は、緑の LED を点滅させて動かない */
void stage_next(void)
{
    short i;

    stage_member++;
    if (stage_member >= MEMBER_COUNT) {
        stage_member = 0;
    }
    stage_pos = 0;
    stage_left = 0;
    stage_time = 0;
    show_stop();
    for (i = 0; i < 3; i++) {
        pin_write(PIN_LAMP0 + i, 1 - MEMBER_LAMP[stage_member][i]);
    }
    for (i = 0; i < AUDIENCE_COUNT; i++) {
        pin_write(AUDIENCE_PIN[i], 1);
    }
    app_state = STATE_STAGE;
}

/* モールス信号を 0.01 秒分だけ進めて、踊る。終わったら先頭に戻る */
static void stage_morse(void)
{
    short part = stage_song(stage_member)[stage_pos];

    if (stage_left <= 0) {
        stage_left = part_ticks(part);
    }
    if (part_is_light(part) == 1) {
        led_orange_on();
    } else {
        led_orange_off();
    }
    stage_dance(stage_move(stage_member, part));
    stage_left--;
    if (stage_left <= 0) {
        stage_pos++;
    }
    if (stage_pos >= stage_song_length(stage_member)) {
        stage_pos = 0;
    }
}

/* オーディエンス LED を、1 秒ごとに次の行の光り方にする */
static void stage_audience(void)
{
    short i;
    short second = (stage_time - READY_TICKS) / AUDIENCE_TICKS;
    short row = second % stage_light_length(stage_member);

    for (i = 0; i < AUDIENCE_COUNT; i++) {
        pin_write(AUDIENCE_PIN[i], 1 - stage_light(stage_member, row, i));
    }
}

/* 始まる前の 1 秒：緑の LED を点滅させる */
static void stage_ready(void)
{
    if ((stage_time / BLINK_TICKS) % 2 == 0) {
        led_green_on();
    } else {
        led_green_off();
    }
}

/* ステージ中の仕事をする。SW3 か 60 秒で終わり、SW2 で次のメンバーへ */
void do_stage(short button)
{
    if (is_stop_button(button) == 1 || stage_time >= STAGE_TICKS) {
        show_stop();
        go_wait();
        return;
    }
    if (is_stage_button(button) == 1) {
        stage_next();
    }
    if (stage_time < READY_TICKS) {
        stage_ready();
    } else {
        led_green_off();
        stage_morse();
        stage_audience();
    }
    stage_time++;
}
