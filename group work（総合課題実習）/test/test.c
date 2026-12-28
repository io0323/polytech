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
/* LED1〜LED6（左から）。1 = 点灯 */
static short lamp(short no)
{
    static const short bit[7] = { 0, 7, 6, 5, 4, 0, 1 };
    return (((no == 5 ? PDR7 : PDR1) >> bit[no]) & 1) == 0;
}
/* 点いている LED を 1 つの数にまとめる。LED1 から順に 1、2、4、8、16、32 を足す */
static short lamps(void) { short i, r = 0; for (i = 1; i <= LED_COUNT; i++) if (lamp(i)) r += 1 << (i - 1); return r; }
#define ALL_LAMPS 63
#define MORSE_LAMPS 60    /* 長点：LED3〜LED6 */
#define DOT_LAMPS   24    /* 短点：LED4、LED5 */
#define PART_LAMPS(p) ((p) == DASH ? MORSE_LAMPS : (p) == DOT ? DOT_LAMPS : 0)
static void lamps_dark(void) { PDR1 = 0xFF; PDR7 = 0xFF; }
static void lamps_lit(void) { PDR1 = 0; PDR7 = 0; }
#define LAMPS_ARE(want) eq("点いている LED（LED1 から 1、2、4、8、16、32 を足した数）", want, lamps())
static short power(void) { return P(6, 1) + P(6, 2); }        /* 0 = 停止、2 = 両輪 */
static short orange(void) { return P(6, 0) == 0; }
static short green(void) { return P(6, 4) == 0; }
#define FWD (FORWARD_M1_A + FORWARD_M1_B * 2 + FORWARD_M2_A * 4 + FORWARD_M2_B * 8)

#define BACK (FORWARD_M1_B + FORWARD_M1_A * 2 + FORWARD_M2_B * 4 + FORWARD_M2_A * 8)

#define M1_FRONT (FORWARD_M1_A + FORWARD_M1_B * 2 + FORWARD_M2_B * 4 + FORWARD_M2_A * 8)
#define M2_FRONT (FORWARD_M1_B + FORWARD_M1_A * 2 + FORWARD_M2_A * 4 + FORWARD_M2_B * 8)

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
    begin("A12"); PDR3 = 0x0F; PDR6 = 0x06; lamps_lit(); show_stop(); LOOK(0, 0, 0); LAMPS_ARE(3); end("show_stop");
    begin("A13"); PDR3 = 0x0F; PDR6 = 0x16; show_wait(); LOOK(0, 1, 0); end("show_wait");
    begin("A14"); PDR3 = 0; PDR6 = 0x01; show_run(); LOOK(1, 0, 2); eq("向き P33〜P30", FWD, PDR3 & 15); end("show_run");
    begin("A15"); PDR3 = (unsigned char)(0x0F - BACK); motor_set_back(); eq("向き P33〜P30", BACK, PDR3 & 15); end("motor_set_back");
    begin("A16"); PDR3 = 0; PDR6 = 0; motor_back(); eq("向き P33〜P30", BACK, PDR3 & 15); eq("力が入っているモータの数", 2, power()); end("motor_back");
    begin("A17"); PDR3 = 0; PDR6 = 0x01; show_back(); LOOK(1, 0, 2); eq("向き P33〜P30", BACK, PDR3 & 15); end("show_back");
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
    begin("B8"); eq("SW0", SONG_SOS, sw_to_song(0)); eq("SW1", SONG_OK, sw_to_song(1)); eq("SW2", SONG_NONE, sw_to_song(2)); eq("SW3", SONG_NONE, sw_to_song(3)); eq("SW_NONE", SONG_NONE, sw_to_song(SW_NONE)); end("sw_to_song");
    begin("B9"); eq("SW0", 1, is_play_button(0)); eq("SW1", 1, is_play_button(1)); eq("SW2", 0, is_play_button(2)); eq("SW3", 0, is_play_button(3)); eq("SW_NONE", 0, is_play_button(SW_NONE)); end("is_play_button");
    begin("B10"); for (i = 0; i < 4; i++) { sw_old[i] = 0; sw_count[i] = 7; } sw_init();
    for (i = 0; i < 4; i++) { eq("sw_old", 1, sw_old[i]); eq("sw_count", 0, sw_count[i]); } end("sw_init");
    begin("B11"); PDR5 = 0xFF; for (i = 0; i < 4; i++) sw_old[i] = sw_count[i] = 0;
    eq("何も押さない", SW_NONE, find_loop(10));
    for (i = 0; i < 4; i++) {
        PDR5 = (unsigned char)(0xFF - (1 << i)); eq("押したボタン", i, find_loop(10));
        eq("押しっぱなしでは反応しない", SW_NONE, find_loop(10)); PDR5 = 0xFF; find_loop(10);
    }
    PDR5 = 0xF6; eq("SW0 と SW3 を同時（停止を優先）", 3, find_loop(10)); end("sw_find");
    begin("B12"); eq("SW2", 1, is_stage_button(2)); eq("SW0", 0, is_stage_button(0)); eq("SW3", 0, is_stage_button(3)); eq("SW_NONE", 0, is_stage_button(SW_NONE)); end("is_stage_button");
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
    begin("C1"); data(SONG_SOS, "... --- .../"); end("SOS_DATA");
    begin("C2"); data(SONG_OK, "--- -.-/"); end("OK_DATA");
    begin("C3"); song_round = 5; round_reset(); eq("song_round", 0, song_round); end("round_reset");
    begin("C4"); eq("SONG_SOS", 18, song_length(SONG_SOS)); eq("SONG_OK", 12, song_length(SONG_OK)); eq("SONG_NONE", 0, song_length(SONG_NONE)); end("song_length");
    begin("C5"); eq("SOS の 0 番目", DOT, song_part(SONG_SOS, 0)); eq("OK の 0 番目", DASH, song_part(SONG_OK, 0)); eq("OK の 1 番目", GAP, song_part(SONG_OK, 1));
    
    if (song_length(SONG_SOS) == 18) eq("SOS の 17 番目", SONG_GAP, song_part(SONG_SOS, 17));
    eq("SONG_NONE", GAP, song_part(SONG_NONE, 0)); end("song_part");
    begin("C6"); eq("DOT", 1, part_units(DOT)); eq("DASH", 3, part_units(DASH)); eq("GAP", 1, part_units(GAP)); eq("CHAR_GAP", 3, part_units(CHAR_GAP)); eq("SONG_GAP", 7, part_units(SONG_GAP)); end("part_units");
    begin("C7"); eq("DOT", UNIT_TICKS, part_ticks(DOT)); eq("DASH", 3 * UNIT_TICKS, part_ticks(DASH)); end("part_ticks");
    begin("C8"); eq("DOT", 1, part_is_light(DOT)); eq("DASH", 1, part_is_light(DASH)); eq("GAP", 0, part_is_light(GAP)); eq("CHAR_GAP", 0, part_is_light(CHAR_GAP)); eq("SONG_GAP", 0, part_is_light(SONG_GAP)); end("part_is_light");
    begin("C9"); eq("SOS", 34, song_total_units(SONG_SOS)); eq("OK", 30, song_total_units(SONG_OK)); end("song_total_units");
    begin("C10"); song_round = 0; round_up(); eq("song_round", 1, song_round); end("round_up");
    begin("C11"); song_round = REPEAT_COUNT - 1; eq("9", 0, round_is_end()); song_round = REPEAT_COUNT; eq("10", 1, round_is_end()); end("round_is_end");
    begin("C12"); eq("OK", 1, song_is_back(SONG_OK)); eq("SOS", 0, song_is_back(SONG_SOS)); eq("SONG_NONE", 0, song_is_back(SONG_NONE)); end("song_is_back");
}

static void set_play(short song, short pos, short left, short time)
{ play_song = song; play_pos = pos; play_left = left; play_time = time; song_round = 0; }

static void test_d(void)
{
    short i;
    begin("D1"); play_song = 0; play_set_song(SONG_OK); eq("play_song", SONG_OK, play_song); end("play_set_song");
    begin("D2"); set_play(1, 7, 7, 7); song_round = 7; play_reset(); eq("play_pos", 0, play_pos); eq("play_left", 0, play_left); eq("play_time", 0, play_time); eq("song_round", 0, song_round); end("play_reset");
    begin("D3"); set_play(1, 7, 7, 7); play_start(SONG_SOS); eq("play_song", SONG_SOS, play_song); eq("play_pos", 0, play_pos); eq("play_left", 0, play_left); end("play_start");
    begin("D4"); set_play(SONG_SOS, 0, 0, 0); eq("SOS の先頭", DOT, play_now_part()); set_play(SONG_OK, 1, 0, 0); eq("OK の 1 番目", GAP, play_now_part()); end("play_now_part");
    begin("D5"); set_play(SONG_SOS, 0, 0, 0); play_load(); eq("DOT の play_left", UNIT_TICKS, play_left); set_play(SONG_OK, 0, 0, 0); play_load(); eq("DASH の play_left", 3 * UNIT_TICKS, play_left); end("play_load");
    begin("D6"); set_play(0, 0, 20, 0); play_count(); eq("play_left", 19, play_left); eq("play_time", 1, play_time); end("play_count");
    begin("D7"); set_play(SONG_SOS, 0, 0, 0); play_load_if_empty(); eq("残り 0 のとき", UNIT_TICKS, play_left); play_left = 5; play_load_if_empty(); eq("残り 5 のとき", 5, play_left); end("play_load_if_empty");
    begin("D8"); set_play(0, 3, 5, 0); play_next_if_done(); eq("残り 5 のときの play_pos", 3, play_pos); play_left = 0; play_next_if_done(); eq("残り 0 のときの play_pos", 4, play_pos); end("play_next_if_done");
    begin("D9"); set_play(SONG_OK, 11, 0, 0); eq("11 番目", 0, play_is_song_end()); play_pos = 12; eq("12 番目", 1, play_is_song_end()); end("play_is_song_end");
    begin("D10"); play_time = MAX_PLAY_TICKS - 1; eq("7499", 0, play_is_too_long()); play_time = MAX_PLAY_TICKS; eq("7500", 1, play_is_too_long()); end("play_is_too_long");
    begin("D11"); hw_init(); set_play(SONG_SOS, 0, 0, 0); play_show(); LOOK(1, 0, 2); eq("LED3〜LED6（短点は 24）", DOT_LAMPS, lamps() & MORSE_LAMPS); play_pos = 1; play_show(); LOOK(0, 0, 0); eq("LED3〜LED6（休みは 0）", 0, lamps() & MORSE_LAMPS); end("play_show");
    begin("D12"); hw_init(); set_play(SONG_SOS, 0, 0, 0); play_tick(); LOOK(1, 0, 2); eq("play_left", UNIT_TICKS - 1, play_left);
    for (i = 1; i < UNIT_TICKS; i++) play_tick();
    eq("20 回後の play_pos", 1, play_pos); eq("play_time", UNIT_TICKS, play_time);
    play_tick(); LOOK(0, 0, 0); end("play_tick");
    begin("D13"); set_play(SONG_OK, 12, 0, 0); play_next_round(); eq("play_pos", 0, play_pos); eq("song_round", 1, song_round); end("play_next_round");
    begin("D14"); set_play(SONG_OK, 11, 0, 0); play_next_round_if_end(); eq("途中のときの play_pos", 11, play_pos); eq("途中のときの song_round", 0, song_round);
    play_pos = 12; play_next_round_if_end(); eq("終わりのときの play_pos", 0, play_pos); eq("終わりのときの song_round", 1, song_round); end("play_next_round_if_end");
    begin("D15"); hw_init(); play_song = SONG_SOS; play_run(); eq("SOS の向き（前）", FWD, PDR3 & 15); eq("力が入っているモータの数", 2, power());
    play_song = SONG_OK; play_run(); eq("OK の向き（後ろ）", BACK, PDR3 & 15); end("play_run");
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
    song_round = REPEAT_COUNT; eq("10 回の終わり", 1, play_must_stop(SW_NONE)); set_play(SONG_SOS, 3, 5, MAX_PLAY_TICKS); eq("75 秒", 1, play_must_stop(SW_NONE)); end("play_must_stop");
    begin("E10"); hw_init(); set_app(STATE_WAIT, 0, SONG_NONE); do_wait(SW_NONE); LOOK(0, 1, 0); eq("何も押さない", STATE_WAIT, app_state); do_wait(SW_STOP); eq("停止ボタン", STATE_WAIT, app_state);
    do_wait(SW_OK); eq("SW1 を押した", STATE_READY, app_state); eq("app_song", SONG_OK, app_song);
    set_app(STATE_WAIT, 0, SONG_NONE); do_wait(SW_STAGE); eq("SW2 を押した", STATE_STAGE, app_state); end("do_wait");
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
    begin("F1"); for (i = 1; i <= LED_COUNT; i++) { lamps_dark(); lamp_on(i); LAMPS_ARE(1 << (i - 1)); } end("lamp_on");
    begin("F2"); for (i = 1; i <= LED_COUNT; i++) { lamps_lit(); lamp_off(i); LAMPS_ARE(ALL_LAMPS - (1 << (i - 1))); } end("lamp_off");
    begin("F3"); lamps_dark(); morse_lamps_on(); LAMPS_ARE(MORSE_LAMPS); end("morse_lamps_on");
    begin("F4"); lamps_lit(); morse_lamps_off(); LAMPS_ARE(3); end("morse_lamps_off");
    begin("F5"); lamps_lit(); run_lamps_off(); LAMPS_ARE(MORSE_LAMPS); end("run_lamps_off");
    begin("F6"); lamps_dark(); forward_lamp_show(); LAMPS_ARE(1); lamps_lit(); forward_lamp_show(); LAMPS_ARE(ALL_LAMPS - 2); end("forward_lamp_show");
    begin("F7"); lamps_dark(); back_lamp_show(); LAMPS_ARE(2); lamps_lit(); back_lamp_show(); LAMPS_ARE(ALL_LAMPS - 1); end("back_lamp_show");
    begin("F8"); lamps_dark(); lamp_set(3, 1); LAMPS_ARE(4); lamps_lit(); lamp_set(3, 0); LAMPS_ARE(ALL_LAMPS - 4); end("lamp_set");
    begin("F9"); for (i = DOT; i <= SONG_GAP; i++) { lamps_dark(); morse_lamps_show(i); LAMPS_ARE(PART_LAMPS(i)); lamps_lit(); morse_lamps_show(i); LAMPS_ARE(3 + PART_LAMPS(i)); } end("morse_lamps_show");
    begin("F10"); lamps_dark(); run_lamps_show(SONG_SOS); LAMPS_ARE(1); run_lamps_show(SONG_OK); LAMPS_ARE(2); end("run_lamps_show");
    begin("F11"); app_state = STATE_READY; eq("準備", 1, is_running()); app_state = STATE_PLAY; eq("再生", 1, is_running()); app_state = STATE_WAIT; eq("待機", 0, is_running()); app_state = STATE_STAGE; eq("ステージ", 0, is_running()); end("is_running");
    begin("F12"); lamps_dark(); set_app(STATE_PLAY, 0, SONG_SOS); song_lamps_show(); LAMPS_ARE(1); set_app(STATE_READY, 0, SONG_OK); song_lamps_show(); LAMPS_ARE(2); app_state = STATE_WAIT; song_lamps_show(); LAMPS_ARE(0); end("song_lamps_show");
    begin("F13"); for (i = 1; i <= LED_COUNT; i++) { lamps_lit(); member_lamp_show(i); LAMPS_ARE(1 << (i - 1)); } end("member_lamp_show");
}

/* ---- H：メンバーのステージ。内容は自由なので、書き方だけを確かめて、光り方を画面に出す ---- */
static short shown(void) { return want_id[0] == '\0' || (want_id[0] == 'H' && (want_id[1] == '\0' || strcmp(want_id, cur) == 0)); }

static void preview(short m)
{
    short i, r;
    static const char *const move[5] = { "止まる", "前進", "後退", "右回り", "左回り" };
    short a = stage_move(m, DOT), b = stage_move(m, DASH);
    printf("--  %s  モールス信号 : ", cur);
    for (i = 0; i < stage_song_length(m); i++) {
        short v = stage_song(m)[i];
        printf("%s", v == DOT ? "・" : v == DASH ? "－" : v == CHAR_GAP ? "  " : v == SONG_GAP && i + 1 < stage_song_length(m) ? "  ／  " : "");
    }
    printf("\n        短点で%s、長点で%s\n", a >= 0 && a <= 4 ? move[a] : "？", b >= 0 && b <= 4 ? move[b] : "？");
    for (r = 0; r < stage_light_length(m) && r < 60; r++) {
        printf("        %2d 秒目  ", r + 1);
        for (i = 0; i < LED_COUNT; i++) printf("%s", stage_light(m, r, i) == 1 ? "●" : "○");
        printf("\n");
    }
}

static void test_h(void)
{
    short m, i, r, n, bad, on;
    for (m = 0; m < MEMBER_COUNT; m++) {
        char id[4], name[24];
        const short *d = stage_song(m);
        id[0] = 'H'; id[1] = (char)('1' + m); id[2] = '\0';
        begin(id); sprintf(name, "member%d.c", m + 1); n = stage_song_length(m); bad = on = 0;
        for (i = 0; i < n; i++) { if (d[i] < DOT || d[i] > SONG_GAP) bad++; if (d[i] == DOT || d[i] == DASH) on++; }
        eq("モールス信号に、使えない部品がある数", 0, bad);
        eq("短点か長点がある（1 = ある）", 1, on > 0);
        eq("最後が SONG_GAP（1 = はい）", 1, d[n - 1] == SONG_GAP);
        bad = 0; for (i = 1; i < n; i++) if ((d[i] == DOT || d[i] == DASH) == (d[i - 1] == DOT || d[i - 1] == DASH)) bad++;
        eq("点や線と、間が、交互になっていない所", 0, bad);
        bad = on = 0;
        for (i = DOT; i <= DASH; i++) { short v = stage_move(m, i); if (v < MOVE_STOP || v > MOVE_LEFT) bad++; if (v != MOVE_STOP) on++; }
        eq("使えない動きの数", 0, bad); eq("止まる以外の動きがある（1 = ある）", 1, on > 0);
        bad = on = 0;
        for (r = 0; r < stage_light_length(m); r++) for (i = 0; i < LED_COUNT; i++) { short v = stage_light(m, r, i); if (v != 0 && v != 1) bad++; if (v == 1) on++; }
        eq("光り方に、0 と 1 以外がある数", 0, bad);
        eq("1 が 1 つ以上ある（1 = ある）", 1, on > 0);
        eq("60 行以内（1 = はい）", 1, stage_light_length(m) <= 60);
        end(name);
        if (shown()) preview(m);
    }
}

/* ---- Z：全員の関数をつないだ全体の動き ---- */
static void ticks(short n) { while (n-- > 0) app_tick(); }
static void boot(void) { PDR5 = 0xFF; app_state = play_song = -1; hw_init(); stage_init(); app_init(); ticks(10); }
static void push(short no) { PDR5 = (unsigned char)(0xFF - (1 << no)); ticks(8); PDR5 = 0xFF; ticks(8); }
static void to_play(void) { short i; for (i = 0; i < 500 && app_state != STATE_PLAY; i++) app_tick(); }

static void song_run(const char *id, short no, short time, short run, const char *name)
{
    short t = 0, r = 0, g = 0, i, again = 0;
    begin(id); boot(); push(no); to_play();
    while (app_state == STATE_PLAY && g++ < 9000) { app_tick(); if (app_state == STATE_PLAY) t++; r += power() == 2; }
    for (i = 0; i < 6000; i++) { app_tick(); again += power(); }
    eq("全体の長さ（0.01 秒）", time, t); eq("走った長さ（0.01 秒）", run, r); eq("終わったあとに動いた回数", 0, again);
    end(name);
}

static void test_z(void)
{
    short i, k, m, n, bad = 0;
    song_run("Z1", 0, 6800, 3000, "SW0 で SOS を 10 回（68 秒）");
    song_run("Z2", 1, 6000, 3200, "SW1 で OK を 10 回（60 秒）");
    begin("Z3"); bad = 0;
    for (k = 0; k < 2; k++) {
        boot(); push(k); to_play(); n = 0;
        for (i = 0; i < 9000 && app_state == STATE_PLAY; i++) { app_tick(); if (power() == 2) { n++; if ((PDR3 & 15) != (k == 0 ? FWD : BACK)) bad++; } }
        eq("走った長さ", k == 0 ? 3000 : 3200, n);
    }
    eq("向きが違った回数", 0, bad); end("SOS は 10 回とも前、OK は 10 回とも後ろへ走る"); bad = 0;
    begin("Z4"); boot(); n = 0; for (i = 0; i < 60; i++) for (k = 0; k < 1000; k++) { app_tick(); if (power()) n = 1; } eq("動いたら 1", 0, n); eq("緑が点灯", 1, green()); end("10 分放置しても走らない");
    begin("Z5"); for (i = 0; i < 6700; i += 37) {
        boot(); push(0); to_play(); ticks(i); if (app_state != STATE_PLAY) bad++;
        PDR5 = 0xF7; ticks(5); if (power()) bad++;
        for (k = 0; k < 300; k++) { app_tick(); if (power()) bad++; }
    } eq("止まらなかった回数", 0, bad); end("SW3 で 0.05 秒以内に停止");
    begin("Z6"); boot(); push(0); to_play(); push(1); eq("SW1 のあとの状態", STATE_PLAY, app_state); push(2); eq("SW2 のあとの状態", STATE_PLAY, app_state); eq("モールス信号", SONG_SOS, play_song); end("再生中の SW0〜SW2 は無視");
    begin("Z7"); PDR5 = 0xF0; hw_init(); app_init(); n = 0; for (i = 0; i < 1000; i++) { app_tick(); n += power(); } eq("動いた回数", 0, n); eq("状態", STATE_WAIT, app_state); end("押したまま電源を入れても走らない");
    begin("Z8"); bad = 0;
    for (k = 0; k < 2; k++) {
        boot(); LAMPS_ARE(0); push(k); eq("準備中の状態", STATE_READY, app_state); LAMPS_ARE(k == 0 ? 1 : 2); to_play(); n = 0; m = 0;
        for (i = 0; i < 9000 && app_state == STATE_PLAY; i++) {
            short part = song_part(play_song, play_pos);
            app_tick(); if (app_state != STATE_PLAY) break;
            if (part == DOT) n++;
            if (part == DASH) m++;
            if (lamps() != (k == 0 ? 1 : 2) + PART_LAMPS(part)) bad++;
        }
        eq("短点の長さ", k == 0 ? 1200 : 200, n); eq("長点の長さ", k == 0 ? 1800 : 3000, m); LAMPS_ARE(0);
    } eq("LED が符号と合わなかった回数", 0, bad); end("SOS は LED1、OK は LED2 が点き、短点は 2 個、長点は 4 個が光る");
    begin("Z9"); bad = 0; for (k = 0; k < 2; k++) for (n = 0; n < 400; n += 23) {
        boot(); push(k); ticks(n); PDR5 = 0xF7; ticks(5); if (lamps() != 0 || app_state != STATE_WAIT || green() != 1) bad++;
        PDR5 = 0xFF; ticks(50); if (lamps() != 0) bad++;
    } eq("消えなかった回数", 0, bad); end("SW3 で LED1〜LED6 がすべて消える");
    begin("Z10"); boot(); bad = 0;
    for (i = 0; i < 7; i++) {
        push(2); eq("状態", STATE_STAGE, app_state); eq("何人目か（0 から）", i % 6, stage_member); LAMPS_ARE(1 << (i % 6));
        for (k = 0; k < 150; k++) { app_tick(); if (power() || lamps() != 1 << (i % 6)) bad++; }
    }
    eq("選んでいる間に、動いたか、ほかの LED が点いた回数", 0, bad);
    n = 0; for (i = 0; i < 300; i++) { app_tick(); n += power() == 2; } eq("2 秒待つと踊り始める（1 = はい）", 1, n > 0);
    push(2); eq("踊っている途中の SW2 で、次の担当者", 1, stage_member); LAMPS_ARE(2); eq("次の担当者を選ぶ間は停止", 0, power());
    push(3); eq("SW3 のあとの状態", STATE_WAIT, app_state); LAMPS_ARE(0); push(2); eq("止めたあとは、次の人から", 2, stage_member); end("SW2 で担当者を選び、2 秒待つと始まる");
    begin("Z11"); bad = 0; for (k = 0; k < MEMBER_COUNT; k++) {
        boot(); for (i = 0; i <= k; i++) push(2);
        n = 0;
        while (app_state == STATE_STAGE) {
            short t = stage_time - SELECT_TICKS, row, part, mv;
            row = t < 0 ? 0 : (t / LIGHT_TICKS) % stage_light_length(k);
            part = stage_song(k)[stage_pos]; mv = t < 0 ? MOVE_STOP : stage_move(k, part);
            app_tick(); if (app_state != STATE_STAGE) break;
            for (i = 0; i < LED_COUNT; i++) if (lamp(i + 1) != (t < 0 ? i == k : stage_light(k, row, i))) bad++;
            if (power() != (mv == MOVE_STOP ? 0 : 2)) bad++;
            if (power() == 2) {
                short want = mv == MOVE_FORWARD ? FWD : mv == MOVE_BACK ? BACK : (mv == MOVE_RIGHT) == RIGHT_IS_M1 ? M1_FRONT : M2_FRONT;
                n++; if ((PDR3 & 15) != want) bad++;
            }
            if (orange() != (t >= 0 && (part == DOT || part == DASH))) bad++;
            if (stage_time > 7000) { bad++; break; }
        }
        eq("踊った（1 = はい）", 1, n > 0);
        eq("選んでから終わるまで", SELECT_TICKS + STAGE_TICKS, stage_time); eq("終わったら停止", 0, power()); LAMPS_ARE(0);
    } eq("表と違う動きや光り方の回数", 0, bad); end("ステージは表のとおりに踊って光り、60 秒で終わる");
    begin("Z12"); bad = 0; for (k = 0; k < MEMBER_COUNT; k++) for (n = 0; n < 900; n += 37) {
        boot(); for (i = 0; i <= k; i++) push(2);
        ticks(n); PDR5 = 0xF7; ticks(5); if (power() != 0 || app_state != STATE_WAIT || green() != 1 || lamps() != 0) bad++;
        PDR5 = 0xFF; for (i = 0; i < 200; i++) { app_tick(); if (power() || lamps()) bad++; }
    } eq("止まらない、または消えなかった回数", 0, bad); end("ステージ中も SW3 で 0.05 秒以内に停止し、すべて消える");
}

int main(int argc, char **argv)
{
    if (argc > 1) want_id = argv[1];
#ifdef _WIN32
    /* Visual Studio から実行したときは、採点する番号を入力してもらう */
    SetConsoleOutputCP(65001U);
    if (argc <= 1) {
        static char line[16];
        printf("採点する番号（例：D8、D 担当の全部なら D、ステージなら H1、全員分なら何も入れずに Enter）: ");
        fflush(stdout);
        if (fgets(line, sizeof(line), stdin) != NULL) {
            line[strcspn(line, "\r\n")] = '\0';
            if (line[0] >= 'a' && line[0] <= 'z') line[0] = (char)(line[0] - 'a' + 'A');
            want_id = line;
        }
    }
#endif
    test_a(); test_b(); test_c(); test_d(); test_e(); test_f(); test_h();
    if (want_id[0] == '\0' || want_id[0] == 'Z') test_z();
    printf("---- %d 個中 %d 個 OK\n", total, total - ng);
    return ng != 0;
}
