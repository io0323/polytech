/* test.c : PC で動かす採点プログラム
 *   ./test       全部
 *   ./test B     B 担当だけ
 *   ./test B4    B4 だけ
 * PC だけで使う。main の int は C 言語の決まりなので、ここだけ残す */
#ifdef _WIN32
#define _CRT_SECURE_NO_WARNINGS
#endif
#include <stdio.h>
#include <string.h>
#include "functions.h"
#include "reg.h"

#ifdef _WIN32
__declspec(dllimport) int __stdcall SetConsoleOutputCP(unsigned int);
#endif

volatile unsigned char PDR1, PDR3, PDR5, PDR6, PDR7, PCR1, PCR3, PCR5, PCR6, PCR7, PMR5, TCSRWD;

static const char *want_id = "";
static char cur[8], msg[4000];
static short total = 0, ng = 0;

static void begin(const char *id) { strcpy(cur, id); msg[0] = '\0'; }
/* 期待と実際を比べ、違えばメモしておく */
static void eq(const char *what, short want, short got)
{
    char line[300];
    if (want == got) return;
    sprintf(line, "       %s : 期待 %d、実際 %d\n", what, want, got);
    if (strlen(msg) + strlen(line) < sizeof(msg)) strcat(msg, line);
}
static void end(const char *name)
{
    if (strlen(want_id) == 1 && want_id[0] != cur[0]) return;
    if (strlen(want_id) > 1 && strcmp(want_id, cur) != 0) return;
    total++;
    if (msg[0]) ng++;
    printf("%s  %-4s %s\n%s", msg[0] ? "NG" : "OK", cur, name, msg);
}

static short P(short port, short bit) { return ((port == 3 ? PDR3 : PDR6) >> bit) & 1; }
static short lamp(short no) { return ((PDR1 >> (4 + no)) & 1) == 0; }   /* SW の LED。1 = 点灯 */
static short dot(void) { return ((PDR1 >> 1) & 1) == 0; }
static short dash(void) { return (PDR7 & 1) == 0; }
static void lamps_dark(void) { PDR1 = 0xFF; PDR7 = 0xFF; }
static void lamps_lit(void) { PDR1 = 0; PDR7 = 0; }
static short power(void) { return P(6, 1) + P(6, 2); }        /* 0 = 停止、2 = 両輪 */
static short orange(void) { return P(6, 0) == 0; }
static short green(void) { return P(6, 4) == 0; }
#define FWD (FORWARD_M1_A + FORWARD_M1_B * 2 + FORWARD_M2_A * 4 + FORWARD_M2_B * 8)

#define LOOK(o, g, p) (eq("橙（1 = 点灯）", o, orange()), eq("緑（1 = 点灯）", g, green()), \
                       eq("力が入っているモータの数", p, power()))

static void test_a(void)
{
    begin("A1"); PDR6 = 0xFF; led_orange_on(); eq("P60", 0, P(6, 0)); eq("P64 は変えない", 1, P(6, 4)); end("led_orange_on");
    begin("A2"); PDR6 = 0x00; led_orange_off(); eq("P60", 1, P(6, 0)); eq("P64 は変えない", 0, P(6, 4)); end("led_orange_off");
    begin("A3"); PDR6 = 0xFF; led_green_on(); eq("P64", 0, P(6, 4)); eq("P60 は変えない", 1, P(6, 0)); end("led_green_on");
    begin("A4"); PDR6 = 0x00; led_green_off(); eq("P64", 1, P(6, 4)); eq("P60 は変えない", 0, P(6, 0)); end("led_green_off");
    begin("A5"); PDR6 = 0x00; led_all_off(); eq("P60", 1, P(6, 0)); eq("P64", 1, P(6, 4)); end("led_all_off");
    begin("A6"); PDR6 = 0x00; motor_power_on(); eq("P61", 1, P(6, 1)); eq("P62", 1, P(6, 2)); end("motor_power_on");
    begin("A7"); PDR6 = 0xFF; motor_power_off(); eq("P61", 0, P(6, 1)); eq("P62", 0, P(6, 2)); end("motor_power_off");
    begin("A8"); PDR3 = (unsigned char)(0x0F - FWD); motor_set_forward();
    eq("P30", FORWARD_M1_A, P(3, 0)); eq("P31", FORWARD_M1_B, P(3, 1));
    eq("P32", FORWARD_M2_A, P(3, 2)); eq("P33", FORWARD_M2_B, P(3, 3)); end("motor_set_forward");
    begin("A9"); PDR3 = 0xFF; motor_set_free();
    eq("P30", 0, P(3, 0)); eq("P31", 0, P(3, 1)); eq("P32", 0, P(3, 2)); eq("P33", 0, P(3, 3)); end("motor_set_free");
    begin("A10"); PDR3 = 0; PDR6 = 0; motor_forward(); eq("向き P33〜P30", FWD, PDR3 & 15); eq("力が入っているモータの数", 2, power()); end("motor_forward");
    begin("A11"); PDR3 = 0xFF; PDR6 = 0xFF; motor_stop(); eq("向き P33〜P30", 0, PDR3 & 15); eq("力が入っているモータの数", 0, power()); end("motor_stop");
    begin("A12"); PDR3 = 0x0F; PDR6 = 0x06; lamps_lit(); show_stop(); LOOK(0, 0, 0); eq("短点の LED", 0, dot()); eq("長点の LED", 0, dash()); end("show_stop");
    begin("A13"); PDR3 = 0x0F; PDR6 = 0x16; show_wait(); LOOK(0, 1, 0); end("show_wait");
    begin("A14"); PDR3 = 0; PDR6 = 0x01; show_run(); LOOK(1, 0, 2); eq("向き P33〜P30", FWD, PDR3 & 15); end("show_run");
}

/* n 回 sw_find を呼び、最後に見つかったボタンを返す */
static short find_loop(short n)
{
    short r = SW_NONE;
    while (n-- > 0) { short x = sw_find(); if (x != SW_NONE) r = x; }
    return r;
}

static void test_b(void)
{
    short i;
    begin("B1"); sw_count[2] = 9; sw_count[1] = 5; sw_count_clear(2); eq("sw_count[2]", 0, sw_count[2]); eq("sw_count[1] は変えない", 5, sw_count[1]); end("sw_count_clear");
    begin("B2"); sw_count[1] = 2; sw_count_up(1); eq("sw_count[1]", 3, sw_count[1]); end("sw_count_up");
    begin("B3"); sw_old[3] = 0; sw_save(3, 1); eq("sw_old[3]", 1, sw_old[3]); sw_save(3, 0); eq("sw_old[3]", 0, sw_old[3]); end("sw_save");
    begin("B4"); PDR5 = 0xFB; eq("SW2 を押して sw_read(2)", 1, sw_read(2)); eq("SW2 を押して sw_read(0)", 0, sw_read(0)); end("sw_read");
    begin("B5"); sw_old[0] = 0; eq("前 0、今 1", 1, sw_is_changed(0, 1)); eq("前 0、今 0", 0, sw_is_changed(0, 0));
    sw_old[0] = 1; eq("前 1、今 0", 1, sw_is_changed(0, 0)); eq("前 1、今 1", 0, sw_is_changed(0, 1)); end("sw_is_changed");
    begin("B6"); sw_count[0] = 2; eq("2 回", 0, sw_is_steady(0)); sw_count[0] = 3; eq("3 回", 1, sw_is_steady(0)); sw_count[0] = 4; eq("4 回", 1, sw_is_steady(0)); end("sw_is_steady");
    begin("B7"); eq("SW3", 1, is_stop_button(3)); eq("SW0", 0, is_stop_button(0)); eq("SW_NONE", 0, is_stop_button(SW_NONE)); end("is_stop_button");
    begin("B8"); eq("SW0", SONG_SOS, sw_to_song(0)); eq("SW1", SONG_OK, sw_to_song(1)); eq("SW2", SONG_BOTH, sw_to_song(2)); eq("SW3", SONG_NONE, sw_to_song(3)); eq("SW_NONE", SONG_NONE, sw_to_song(SW_NONE)); end("sw_to_song");
    begin("B9"); eq("SW0", 1, is_play_button(0)); eq("SW2", 1, is_play_button(2)); eq("SW3", 0, is_play_button(3)); eq("SW_NONE", 0, is_play_button(SW_NONE)); end("is_play_button");
    begin("B10"); for (i = 0; i < 4; i++) { sw_old[i] = 0; sw_count[i] = 7; } sw_init();
    for (i = 0; i < 4; i++) { eq("sw_old", 1, sw_old[i]); eq("sw_count", 0, sw_count[i]); } end("sw_init");
    begin("B11"); PDR5 = 0xFF; for (i = 0; i < 4; i++) sw_old[i] = sw_count[i] = 0;
    eq("何も押さない", SW_NONE, find_loop(10));
    for (i = 0; i < 4; i++) {
        PDR5 = (unsigned char)(0xFF - (1 << i)); eq("押したボタン", i, find_loop(10));
        eq("押しっぱなしでは反応しない", SW_NONE, find_loop(10)); PDR5 = 0xFF; find_loop(10);
    }
    PDR5 = 0xF6; eq("SW0 と SW3 を同時（停止を優先）", 3, find_loop(10)); end("sw_find");
}

/* 並びを文字列と比べる。. - は点と線、空白は文字の間、/ は信号の間 */
static void data(short song, const char *s)
{
    short n = 0, mark = 0;
    char w[40];
    for (; *s; s++) {
        short v = *s == '.' ? DOT : *s == '-' ? DASH : *s == ' ' ? CHAR_GAP : SONG_GAP;
        if (v == DOT || v == DASH) {
            if (mark) { if (n < song_length(song)) { sprintf(w, "%d 番目", n); eq(w, GAP, song_part(song, n)); } n++; }
            mark = 1;
        } else mark = 0;
        if (n < song_length(song)) { sprintf(w, "%d 番目", n); eq(w, v, song_part(song, n)); }
        n++;
    }
    eq("部品の数", n, song_length(song));
}

static void test_c(void)
{
    begin("C1"); data(SONG_SOS, "... --- ..."); end("SOS_DATA");
    begin("C2"); data(SONG_OK, "--- -.-"); end("OK_DATA");
    begin("C3"); data(SONG_BOTH, "... --- .../--- -.-"); end("BOTH_DATA");
    begin("C4"); eq("SONG_SOS", 17, song_length(SONG_SOS)); eq("SONG_OK", 11, song_length(SONG_OK)); eq("SONG_BOTH", 29, song_length(SONG_BOTH)); eq("SONG_NONE", 0, song_length(SONG_NONE)); end("song_length");
    begin("C5"); eq("SOS の 0 番目", DOT, song_part(SONG_SOS, 0)); eq("OK の 0 番目", DASH, song_part(SONG_OK, 0)); eq("OK の 1 番目", GAP, song_part(SONG_OK, 1));
    eq("BOTH の 0 番目", DOT, song_part(SONG_BOTH, 0)); if (song_length(SONG_BOTH) == 29) eq("BOTH の 17 番目", SONG_GAP, song_part(SONG_BOTH, 17)); eq("SONG_NONE", GAP, song_part(SONG_NONE, 0)); end("song_part");
    begin("C6"); eq("DOT", 1, part_units(DOT)); eq("DASH", 3, part_units(DASH)); eq("GAP", 1, part_units(GAP)); eq("CHAR_GAP", 3, part_units(CHAR_GAP)); eq("SONG_GAP", 7, part_units(SONG_GAP)); end("part_units");
    begin("C7"); eq("DOT", UNIT_TICKS, part_ticks(DOT)); eq("DASH", 3 * UNIT_TICKS, part_ticks(DASH)); end("part_ticks");
    begin("C8"); eq("DOT", 1, part_is_light(DOT)); eq("DASH", 1, part_is_light(DASH)); eq("GAP", 0, part_is_light(GAP)); eq("CHAR_GAP", 0, part_is_light(CHAR_GAP)); eq("SONG_GAP", 0, part_is_light(SONG_GAP)); end("part_is_light");
    begin("C9"); eq("SOS", 27, song_total_units(SONG_SOS)); eq("OK", 23, song_total_units(SONG_OK)); eq("SOS + OK", 57, song_total_units(SONG_BOTH)); end("song_total_units");
}

static void set_play(short song, short pos, short left, short time)
{ play_song = song; play_pos = pos; play_left = left; play_time = time; }

static void test_d(void)
{
    short i;
    begin("D1"); play_song = 0; play_set_song(SONG_OK); eq("play_song", SONG_OK, play_song); end("play_set_song");
    begin("D2"); set_play(1, 7, 7, 7); play_reset(); eq("play_pos", 0, play_pos); eq("play_left", 0, play_left); eq("play_time", 0, play_time); end("play_reset");
    begin("D3"); set_play(1, 7, 7, 7); play_start(SONG_BOTH); eq("play_song", SONG_BOTH, play_song); eq("play_pos", 0, play_pos); eq("play_left", 0, play_left); end("play_start");
    begin("D4"); set_play(SONG_SOS, 0, 0, 0); eq("SOS の先頭", DOT, play_now_part()); set_play(SONG_OK, 1, 0, 0); eq("OK の 1 番目", GAP, play_now_part()); end("play_now_part");
    begin("D5"); set_play(SONG_SOS, 0, 0, 0); play_load(); eq("DOT の play_left", UNIT_TICKS, play_left); set_play(SONG_OK, 0, 0, 0); play_load(); eq("DASH の play_left", 3 * UNIT_TICKS, play_left); end("play_load");
    begin("D6"); set_play(0, 0, 20, 0); play_count(); eq("play_left", 19, play_left); eq("play_time", 1, play_time); end("play_count");
    begin("D7"); set_play(SONG_SOS, 0, 0, 0); play_load_if_empty(); eq("残り 0 のとき", UNIT_TICKS, play_left); play_left = 5; play_load_if_empty(); eq("残り 5 のとき", 5, play_left); end("play_load_if_empty");
    begin("D8"); set_play(0, 3, 5, 0); play_next_if_done(); eq("残り 5 のときの play_pos", 3, play_pos); play_left = 0; play_next_if_done(); eq("残り 0 のときの play_pos", 4, play_pos); end("play_next_if_done");
    begin("D9"); set_play(SONG_OK, 10, 0, 0); eq("10 番目", 0, play_is_end()); play_pos = 11; eq("11 番目", 1, play_is_end()); end("play_is_end");
    begin("D10"); play_time = MAX_PLAY_TICKS - 1; eq("1499", 0, play_is_too_long()); play_time = MAX_PLAY_TICKS; eq("1500", 1, play_is_too_long()); end("play_is_too_long");
    begin("D11"); hw_init(); set_play(SONG_SOS, 0, 0, 0); play_show(); LOOK(1, 0, 2); eq("短点の LED", 1, dot()); play_pos = 1; play_show(); LOOK(0, 0, 0); eq("短点の LED", 0, dot()); end("play_show");
    begin("D12"); hw_init(); set_play(SONG_SOS, 0, 0, 0); play_tick(); LOOK(1, 0, 2); eq("play_left", UNIT_TICKS - 1, play_left);
    for (i = 1; i < UNIT_TICKS; i++) play_tick();
    eq("20 回後の play_pos", 1, play_pos); eq("play_time", UNIT_TICKS, play_time);
    play_tick(); LOOK(0, 0, 0); end("play_tick");
}

static void set_app(short s, short t, short song) { app_state = s; app_timer = t; app_song = song; }

static void test_e(void)
{
    begin("E1"); app_timer = 5; app_timer_up(); eq("app_timer", 6, app_timer); end("app_timer_up");
    begin("E2"); set_app(STATE_PLAY, 9, 0); go_wait(); eq("app_state", STATE_WAIT, app_state); eq("app_timer", 0, app_timer); end("go_wait");
    begin("E3"); set_app(STATE_WAIT, 9, 0); go_ready(); eq("app_state", STATE_READY, app_state); eq("app_timer", 0, app_timer); end("go_ready");
    begin("E4"); set_app(STATE_READY, 9, SONG_OK); set_play(0, 5, 5, 5); go_play(); eq("app_state", STATE_PLAY, app_state); eq("app_timer", 0, app_timer); eq("play_song", SONG_OK, play_song); eq("play_pos", 0, play_pos); end("go_play");
    begin("E5"); set_app(STATE_PLAY, 9, 0); sw_old[0] = 0; app_init(); eq("app_state", STATE_WAIT, app_state); eq("sw_old[0]", 1, sw_old[0]); end("app_init");
    begin("E6"); app_timer = READY_TICKS - 1; eq("99", 0, ready_is_over()); app_timer = READY_TICKS; eq("100", 1, ready_is_over()); end("ready_is_over");
    begin("E7"); app_timer = 0; eq("0", 1, blink_is_on()); app_timer = 9; eq("9", 1, blink_is_on()); app_timer = 10; eq("10", 0, blink_is_on()); app_timer = 19; eq("19", 0, blink_is_on()); app_timer = 20; eq("20", 1, blink_is_on()); end("blink_is_on");
    begin("E8"); hw_init(); app_timer = 0; show_ready(); LOOK(0, 1, 0); app_timer = 10; show_ready(); LOOK(0, 0, 0); end("show_ready");
    begin("E9"); set_play(SONG_SOS, 3, 5, 10); eq("モールス信号の途中", 0, play_must_stop(SW_NONE)); eq("SW0 は無視", 0, play_must_stop(0)); eq("停止ボタン", 1, play_must_stop(SW_STOP));
    play_pos = 17; eq("モールス信号の終わり", 1, play_must_stop(SW_NONE)); set_play(SONG_SOS, 3, 5, MAX_PLAY_TICKS); eq("15 秒", 1, play_must_stop(SW_NONE)); end("play_must_stop");
    begin("E10"); hw_init(); set_app(STATE_WAIT, 0, SONG_NONE); do_wait(SW_NONE); LOOK(0, 1, 0); eq("何も押さない", STATE_WAIT, app_state); do_wait(SW_STOP); eq("停止ボタン", STATE_WAIT, app_state);
    do_wait(SW_OK); eq("SW1 を押した", STATE_READY, app_state); eq("app_song", SONG_OK, app_song); end("do_wait");
    begin("E11"); hw_init(); set_app(STATE_READY, 0, SONG_SOS); do_ready(SW_NONE); LOOK(0, 1, 0); eq("app_timer", 1, app_timer); eq("まだ準備", STATE_READY, app_state);
    app_timer = READY_TICKS - 1; do_ready(SW_NONE); eq("1 秒たった", STATE_PLAY, app_state);
    set_app(STATE_READY, READY_TICKS - 1, SONG_SOS); do_ready(SW_STOP); eq("1 秒と停止が同時なら停止", STATE_WAIT, app_state); end("do_ready");
    begin("E12"); hw_init(); set_app(STATE_PLAY, 0, SONG_SOS); set_play(SONG_SOS, 0, 0, 0); do_play(SW_NONE); LOOK(1, 0, 2); eq("再生を続ける", STATE_PLAY, app_state);
    do_play(SW_STOP); LOOK(0, 0, 0); eq("停止ボタン", STATE_WAIT, app_state); end("do_play");
    begin("E13"); wait_tick(); if (want_id[0] == '\0' || want_id[0] == 'E') printf("--  E13  wait_tick（実機で時間を測る）\n");
}

static void test_f(void)
{
    short i;
    begin("F1"); lamps_dark(); dot_lamp_on(); eq("短点の LED", 1, dot()); eq("長点の LED は変えない", 0, dash()); end("dot_lamp_on");
    begin("F2"); lamps_lit(); dot_lamp_off(); eq("短点の LED", 0, dot()); eq("長点の LED は変えない", 1, dash()); end("dot_lamp_off");
    begin("F3"); lamps_dark(); dash_lamp_on(); eq("長点の LED", 1, dash()); eq("短点の LED は変えない", 0, dot()); end("dash_lamp_on");
    begin("F4"); lamps_lit(); dash_lamp_off(); eq("長点の LED", 0, dash()); eq("短点の LED は変えない", 1, dot()); end("dash_lamp_off");
    begin("F5"); lamps_lit(); morse_lamps_off(); eq("短点の LED", 0, dot()); eq("長点の LED", 0, dash()); end("morse_lamps_off");
    begin("F6"); for (i = 0; i < 4; i++) { lamps_dark(); sw_lamp_on(i); eq("LED4〜7", 0xFF - (16 << i), PDR1); } end("sw_lamp_on");
    begin("F7"); for (i = 0; i < 4; i++) { lamps_lit(); sw_lamp_off(i); eq("LED4〜7", 16 << i, PDR1); } end("sw_lamp_off");
    begin("F8"); sw_old[2] = 1; eq("押している", 1, is_sw_down(2)); sw_old[2] = 0; eq("離している", 0, is_sw_down(2)); end("is_sw_down");
    begin("F9"); set_app(STATE_PLAY, 0, SONG_OK); eq("OK の再生中の SW1", 1, is_song_chosen(1)); eq("OK の再生中の SW0", 0, is_song_chosen(0)); eq("OK の再生中の SW3", 0, is_song_chosen(3));
    app_state = STATE_READY; eq("準備中の SW1", 1, is_song_chosen(1)); app_state = STATE_WAIT; eq("待機中の SW1", 0, is_song_chosen(1)); end("is_song_chosen");
    for (i = 0; i < 4; i++) sw_old[i] = 0;
    begin("F10"); set_app(STATE_PLAY, 0, SONG_SOS); eq("選ばれている", 1, sw_lamp_must_on(0)); eq("どちらでもない", 0, sw_lamp_must_on(3)); sw_old[3] = 1; eq("押している", 1, sw_lamp_must_on(3)); end("sw_lamp_must_on");
    begin("F11"); lamps_dark(); sw_lamp_show(0); eq("選ばれている", 1, lamp(0)); lamps_lit(); sw_lamp_show(2); eq("どちらでもない", 0, lamp(2)); end("sw_lamp_show");
    begin("F12"); lamps_dark(); PDR1 = 0xDF; sw_lamps_show(); eq("SW0", 1, lamp(0)); eq("SW1", 0, lamp(1)); eq("SW2", 0, lamp(2)); eq("SW3", 1, lamp(3)); end("sw_lamps_show");
    begin("F13"); lamps_dark(); morse_lamps_show(DOT); eq("DOT で短点", 1, dot()); eq("DOT で長点", 0, dash()); morse_lamps_show(DASH); eq("DASH で短点", 0, dot()); eq("DASH で長点", 1, dash());
    morse_lamps_show(GAP); eq("GAP で短点", 0, dot()); eq("GAP で長点", 0, dash()); end("morse_lamps_show");
}

/* ---- Z：全員の関数をつないだ全体の動き ---- */
static void ticks(short n) { while (n-- > 0) app_tick(); }
static void boot(void) { PDR5 = 0xFF; app_state = play_song = -1; hw_init(); app_init(); ticks(10); }
static void push(short no) { PDR5 = (unsigned char)(0xFF - (1 << no)); ticks(8); PDR5 = 0xFF; ticks(8); }
static void to_play(void) { short i; for (i = 0; i < 500 && app_state != STATE_PLAY; i++) app_tick(); }

static void song_run(const char *id, short no, short time, short run, const char *name)
{
    short t = 0, r = 0, g = 0, i, again = 0;
    begin(id); boot(); push(no); to_play();
    while (app_state == STATE_PLAY && g++ < 5000) { app_tick(); if (app_state == STATE_PLAY) t++; r += power() == 2; }
    for (i = 0; i < 6000; i++) { app_tick(); again += power(); }
    eq("全体の長さ（0.01 秒）", time, t); eq("走った長さ（0.01 秒）", run, r); eq("終わったあとに動いた回数", 0, again);
    end(name);
}

static void test_z(void)
{
    short i, k, n, bad = 0;
    song_run("Z1", 0, 540, 300, "SW0 で SOS を 1 回（5.4 秒）");
    song_run("Z2", 1, 460, 320, "SW1 で OK を 1 回（4.6 秒）");
    song_run("Z3", 2, 1140, 620, "SW2 で SOS + OK を 1 回（11.4 秒）");
    begin("Z4"); boot(); n = 0; for (i = 0; i < 60; i++) for (k = 0; k < 1000; k++) { app_tick(); if (power()) n = 1; } eq("動いたら 1", 0, n); eq("緑が点灯", 1, green()); end("10 分放置しても走らない");
    begin("Z5"); for (i = 0; i < 1140; i += 7) {
        boot(); push(2); to_play(); ticks(i); if (app_state != STATE_PLAY) bad++;
        PDR5 = 0xF7; ticks(5); if (power()) bad++;
        for (k = 0; k < 300; k++) { app_tick(); if (power()) bad++; }
    } eq("止まらなかった回数", 0, bad); end("SW3 で 0.05 秒以内に停止");
    begin("Z6"); boot(); push(0); to_play(); push(1); eq("状態", STATE_PLAY, app_state); eq("モールス信号", SONG_SOS, play_song); end("再生中の SW0〜SW2 は無視");
    begin("Z7"); PDR5 = 0xF0; hw_init(); app_init(); n = 0; for (i = 0; i < 1000; i++) { app_tick(); n += power(); } eq("動いた回数", 0, n); eq("状態", STATE_WAIT, app_state); end("押したまま電源を入れても走らない");
    begin("Z8"); boot(); push(2); to_play(); n = k = bad = 0;
    for (i = 0; i < 2000 && app_state == STATE_PLAY; i++) {
        app_tick(); n += dot(); k += dash(); if (dot() + dash() != orange()) bad++;
        if (app_state == STATE_PLAY && lamp(0) * 1 + lamp(1) * 2 + lamp(2) * 4 + lamp(3) * 8 != 4) bad++;
    }
    eq("短点が光った長さ", 7 * UNIT_TICKS, n); eq("長点が光った長さ", 8 * 3 * UNIT_TICKS, k); eq("橙や SW の LED と合わなかった回数", 0, bad);
    ticks(1); eq("終わったら SW2 の LED は消える", 0, lamp(2)); end("SW2 の再生中、LED が符号とモールス信号に合う");
    begin("Z9"); boot(); for (i = 0; i < 4; i++) eq("待機中は消灯", 0, lamp(i));
    PDR5 = 0xF7; ticks(5); eq("SW3 を押している間", 1, lamp(3)); PDR5 = 0xFF; ticks(5); eq("SW3 を離したあと", 0, lamp(3));
    PDR5 = 0xFD; ticks(5); eq("SW1 を押している間", 1, lamp(1)); PDR5 = 0xFF; ticks(5); eq("SW1 を離しても、選ばれているので点灯", 1, lamp(1)); end("SW を押すと LED が光る");
}

int main(int argc, char **argv)
{
    if (argc > 1) want_id = argv[1];
#ifdef _WIN32
    /* Visual Studio から実行したときは、採点する番号を入力してもらう */
    SetConsoleOutputCP(65001U);
    if (argc <= 1) {
        static char line[16];
        printf("採点する番号（例：D8、D 担当の全部なら D、全員分なら何も入れずに Enter）: ");
        fflush(stdout);
        if (fgets(line, sizeof(line), stdin) != NULL) {
            line[strcspn(line, "\r\n")] = '\0';
            if (line[0] >= 'a' && line[0] <= 'z') line[0] = (char)(line[0] - 'a' + 'A');
            want_id = line;
        }
    }
#endif
    test_a(); test_b(); test_c(); test_d(); test_e(); test_f();
    if (want_id[0] == '\0' || want_id[0] == 'Z') test_z();
    printf("---- %d 個中 %d 個 OK\n", total, total - ng);
    return ng != 0;
}
