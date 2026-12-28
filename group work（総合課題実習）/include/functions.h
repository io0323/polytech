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
void  motor_set_back(void);              /* A15 */
void  motor_back(void);                  /* A16 */
void  show_back(void);                   /* A17 */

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
short is_stage_button(short no);         /* B12 */

/* song.c : モールス信号 */
extern short song_round;
void  round_reset(void);                 /* C3 */
short song_length(short song);           /* C4 */
short song_part(short song, short n);    /* C5 */
short part_units(short part);            /* C6 */
short part_ticks(short part);            /* C7 */
short part_is_light(short part);         /* C8 */
short song_total_units(short song);      /* C9 */
void  round_up(void);                    /* C10 */
short round_is_end(void);                /* C11 */
short song_is_back(short song);          /* C12 */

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
short play_is_song_end(void);            /* D9 */
short play_is_too_long(void);            /* D10 */
void  play_show(void);                   /* D11 */
void  play_tick(void);                   /* D12 */
void  play_next_round(void);             /* D13 */
void  play_next_round_if_end(void);      /* D14 */
void  play_run(void);                    /* D15 */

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
short lamp_pin(short no);                /* 完成済み */
void  lamp_on(short no);                 /* F1 */
void  lamp_off(short no);                /* F2 */
void  morse_lamps_on(void);              /* F3 */
void  morse_lamps_off(void);             /* F4 */
void  run_lamps_off(void);               /* F5 */
void  forward_lamp_show(void);           /* F6 */
void  back_lamp_show(void);              /* F7 */
void  lamp_set(short no, short value);   /* F8 */
void  morse_lamps_show(short part);      /* F9 */
void  run_lamps_show(short song);        /* F10 */
short is_running(void);                  /* F11 */
void  song_lamps_show(void);             /* F12 */
void  member_lamp_show(short no);        /* F13 */

/* stage.c（完成済み） : ステージ */
extern short stage_member, stage_pos, stage_left, stage_time;
void  stage_init(void);                  /* 1 人目から始まるようにする */
void  stage_next(void);                  /* 次の担当者を選ぶ */
void  do_stage(short button);            /* ステージ中の仕事をする */
const short *stage_song(short member);   /* メンバーのモールス信号 */
short stage_song_length(short member);
short stage_light(short member, short row, short no);
short stage_light_length(short member);
short stage_move(short member, short part);

/* member1.c : 1 人目のステージ（H1） */
extern const short MEMBER1_SONG[], MEMBER1_SONG_LENGTH;
extern const short MEMBER1_MOVE[2];
extern const short MEMBER1_LIGHT[][LED_COUNT], MEMBER1_LIGHT_LENGTH;

/* member2.c : 2 人目のステージ（H2） */
extern const short MEMBER2_SONG[], MEMBER2_SONG_LENGTH;
extern const short MEMBER2_MOVE[2];
extern const short MEMBER2_LIGHT[][LED_COUNT], MEMBER2_LIGHT_LENGTH;

/* member3.c : 3 人目のステージ（H3） */
extern const short MEMBER3_SONG[], MEMBER3_SONG_LENGTH;
extern const short MEMBER3_MOVE[2];
extern const short MEMBER3_LIGHT[][LED_COUNT], MEMBER3_LIGHT_LENGTH;

/* member4.c : 4 人目のステージ（H4） */
extern const short MEMBER4_SONG[], MEMBER4_SONG_LENGTH;
extern const short MEMBER4_MOVE[2];
extern const short MEMBER4_LIGHT[][LED_COUNT], MEMBER4_LIGHT_LENGTH;

/* member5.c : 5 人目のステージ（H5） */
extern const short MEMBER5_SONG[], MEMBER5_SONG_LENGTH;
extern const short MEMBER5_MOVE[2];
extern const short MEMBER5_LIGHT[][LED_COUNT], MEMBER5_LIGHT_LENGTH;

/* member6.c : 6 人目のステージ（H6） */
extern const short MEMBER6_SONG[], MEMBER6_SONG_LENGTH;
extern const short MEMBER6_MOVE[2];
extern const short MEMBER6_LIGHT[][LED_COUNT], MEMBER6_LIGHT_LENGTH;

#endif
