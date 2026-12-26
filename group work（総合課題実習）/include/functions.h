/* functions.h : 関数の一覧。番号は割り振り表の番号 */
#ifndef FUNCTIONS_H
#define FUNCTIONS_H
#include "config.h"

/* pin.c（完成済み） */
void hw_init(void);                  /* 端子の初期設定 */
void pin_write(int pin, int value);  /* 端子に 0 か 1 を出す */
int  pin_read(int pin);              /* 端子の 0 か 1 を読む */

/* output.c : 光と車輪 */
void led_orange_on(void);             /* A1 */
void led_orange_off(void);            /* A2 */
void led_green_on(void);              /* A3 */
void led_green_off(void);             /* A4 */
void led_all_off(void);               /* A5 */
void motor_power_on(void);            /* A6 */
void motor_power_off(void);           /* A7 */
void motor_set_forward(void);         /* A8 */
void motor_set_free(void);            /* A9 */
void motor_forward(void);             /* A10 */
void motor_stop(void);                /* A11 */
void show_stop(void);                 /* A12 */
void show_wait(void);                 /* A13 */
void show_run(void);                  /* A14 */

/* button.c : ボタン */
extern int sw_old[SW_COUNT], sw_count[SW_COUNT];
int  sw_check(int no);    /* 完成済み */
void sw_count_clear(int no);          /* B1 */
void sw_count_up(int no);             /* B2 */
void sw_save(int no, int now);        /* B3 */
int  sw_read(int no);                 /* B4 */
int  sw_is_changed(int no, int now);  /* B5 */
int  sw_is_steady(int no);            /* B6 */
int  is_stop_button(int no);          /* B7 */
int  sw_to_song(int no);              /* B8 */
int  is_play_button(int no);          /* B9 */
void sw_init(void);                   /* B10 */
int  sw_find(void);                   /* B11 */

/* song.c : 曲 */
int  song_length(int song);           /* C4 */
int  song_part(int song, int n);      /* C5 */
int  part_units(int part);            /* C6 */
int  part_ticks(int part);            /* C7 */
int  part_is_light(int part);         /* C8 */
int  song_total_units(int song);      /* C9 */

/* player.c : 再生 */
extern int play_song, play_pos, play_left, play_time;
void play_set_song(int song);         /* D1 */
void play_reset(void);                /* D2 */
void play_start(int song);            /* D3 */
int  play_now_part(void);             /* D4 */
void play_load(void);                 /* D5 */
void play_count(void);                /* D6 */
void play_load_if_empty(void);        /* D7 */
void play_next_if_done(void);         /* D8 */
int  play_is_end(void);               /* D9 */
int  play_is_too_long(void);          /* D10 */
void play_show(void);                 /* D11 */
void play_tick(void);                 /* D12 */

/* app.c : 進行 */
extern int app_state, app_timer, app_song;
void app_tick(void);      /* 完成済み */
void app_timer_up(void);              /* E1 */
void go_wait(void);                   /* E2 */
void go_ready(void);                  /* E3 */
void go_play(void);                   /* E4 */
void app_init(void);                  /* E5 */
int  ready_is_over(void);             /* E6 */
int  blink_is_on(void);               /* E7 */
void show_ready(void);                /* E8 */
int  play_must_stop(int button);      /* E9 */
void do_wait(int button);             /* E10 */
void do_ready(int button);            /* E11 */
void do_play(int button);             /* E12 */
void wait_tick(void);                 /* E13 */

/* lamp.c : ランプ */
void dot_lamp_on(void);               /* F1 */
void dot_lamp_off(void);              /* F2 */
void dash_lamp_on(void);              /* F3 */
void dash_lamp_off(void);             /* F4 */
void morse_lamps_off(void);           /* F5 */
void sw_lamp_on(int no);              /* F6 */
void sw_lamp_off(int no);             /* F7 */
int  is_sw_down(int no);              /* F8 */
int  is_song_chosen(int no);          /* F9 */
int  sw_lamp_must_on(int no);         /* F10 */
void sw_lamp_show(int no);            /* F11 */
void sw_lamps_show(void);             /* F12 */
void morse_lamps_show(int part);      /* F13 */

#endif
