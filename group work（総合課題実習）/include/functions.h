/* functions.h : 関数の一覧。番号は WBS と詳細設計書の番号 */
#ifndef FUNCTIONS_H
#define FUNCTIONS_H
#include "config.h"

/* pin.c（完成済み） */
void  hw_init(void);                     /* 端子の初期設定 */
void  pin_write(short pin, short value); /* 端子に 0 か 1 を出す */
short pin_read(short pin);               /* 端子の 0 か 1 を読む */

/* output.c : 光と車輪 */
void  led_orange_on(void);               /* A1 */
void  led_orange_off(void);              /* A2 */
void  led_green_on(void);                /* A3 */
void  led_green_off(void);               /* A4 */
void  led_all_off(void);                 /* A5 */
void  motor_power_on(void);              /* A6 */
void  motor_power_off(void);             /* A7 */
void  motor_set_forward(void);           /* A8 */
void  motor_set_free(void);              /* A9 */
void  motor_forward(void);               /* A10 */
void  motor_stop(void);                  /* A11 */
void  show_stop(void);                   /* A12 */
void  show_wait(void);                   /* A13 */
void  show_run(void);                    /* A14 */

/* button.c : ボタン */
extern short sw_old[SW_COUNT], sw_count[SW_COUNT];
short sw_check(short no);                /* 完成済み */
void  sw_count_clear(short no);          /* B1 */
void  sw_count_up(short no);             /* B2 */
void  sw_save(short no, short now);      /* B3 */
short sw_read(short no);                 /* B4 */
short sw_is_changed(short no, short now);/* B5 */
short sw_is_steady(short no);            /* B6 */
short is_stop_button(short no);          /* B7 */
short sw_to_song(short no);              /* B8 */
short is_play_button(short no);          /* B9 */
void  sw_init(void);                     /* B10 */
short sw_find(void);                     /* B11 */

/* song.c : モールス信号 */
short song_length(short song);           /* C4 */
short song_part(short song, short n);    /* C5 */
short part_units(short part);            /* C6 */
short part_ticks(short part);            /* C7 */
short part_is_light(short part);         /* C8 */
short song_total_units(short song);      /* C9 */

/* player.c : 再生 */
extern short play_song, play_pos, play_left, play_time;
void  play_set_song(short song);         /* D1 */
void  play_reset(void);                  /* D2 */
void  play_start(short song);            /* D3 */
short play_now_part(void);               /* D4 */
void  play_load(void);                   /* D5 */
void  play_count(void);                  /* D6 */
void  play_load_if_empty(void);          /* D7 */
void  play_next_if_done(void);           /* D8 */
short play_is_end(void);                 /* D9 */
short play_is_too_long(void);            /* D10 */
void  play_show(void);                   /* D11 */
void  play_tick(void);                   /* D12 */

/* app.c : 進行 */
extern short app_state, app_timer, app_song;
void app_tick(void);      /* 完成済み */
void  app_timer_up(void);                /* E1 */
void  go_wait(void);                     /* E2 */
void  go_ready(void);                    /* E3 */
void  go_play(void);                     /* E4 */
void  app_init(void);                    /* E5 */
short ready_is_over(void);               /* E6 */
short blink_is_on(void);                 /* E7 */
void  show_ready(void);                  /* E8 */
short play_must_stop(short button);      /* E9 */
void  do_wait(short button);             /* E10 */
void  do_ready(short button);            /* E11 */
void  do_play(short button);             /* E12 */
void  wait_tick(void);                   /* E13 */

/* lamp.c : ランプ */
void  dot_lamp_on(void);                 /* F1 */
void  dot_lamp_off(void);                /* F2 */
void  dash_lamp_on(void);                /* F3 */
void  dash_lamp_off(void);               /* F4 */
void  morse_lamps_off(void);             /* F5 */
void  sw_lamp_on(short no);              /* F6 */
void  sw_lamp_off(short no);             /* F7 */
short is_sw_down(short no);              /* F8 */
short is_song_chosen(short no);          /* F9 */
short sw_lamp_must_on(short no);         /* F10 */
void  sw_lamp_show(short no);            /* F11 */
void  sw_lamps_show(void);               /* F12 */
void  morse_lamps_show(short part);      /* F13 */

#endif
