/* config.h : 番号と、調整する数字は、すべてここに置く */
#ifndef CONFIG_H
#define CONFIG_H

/* ---- 変数の型 ----
 * int は H8 で 16 ビット、PC で 32 ビットと大きさが変わるので使わない。
 * 変数と戻り値は short（どちらも 16 ビット、-32768 〜 32767）にする。
 * レジスタは unsigned char（8 ビット）。
 * short が 16 ビットでない環境では、次の行がエラーになってビルドが止まる */
typedef char check_short_is_16bit[(sizeof(short) == 2) ? 1 : -1];

/* ---- 時間（1 回 = 0.01 秒） ---- */
#define UNIT_TICKS     20      /* 短点の長さ：0.2 秒。テンポはここで変える（22 以下） */
#define READY_TICKS    100     /* 押してから走り出すまで：1 秒 */
#define BLINK_TICKS    10      /* 準備中の点滅：0.1 秒ごと */
#define REPEAT_COUNT   10      /* くり返す回数 */
#define MAX_PLAY_TICKS 7500    /* 再生の上限：75 秒（10 回分を合わせて） */
#define SELECT_TICKS   200     /* SW2 を押さずに待つと、担当者が決まるまで：2 秒 */
#define STAGE_TICKS    6000    /* 踊る時間の上限：1 人 60 秒 */
#define LIGHT_TICKS    100     /* 光り方が次の行に進むまで：1 秒 */
#define STEADY_COUNT   3       /* ボタンを「押した」と決める回数：0.03 秒 */
#define WAIT_LOOP      3000    /* 0.01 秒の空ループ回数。実機で測って直す */

/* ---- ボタンの番号 ---- */
#define SW_COUNT  4
#define SW_SOS    0            /* SW0：信号 1 */
#define SW_OK     1            /* SW1：信号 2 */
#define SW_STAGE  2            /* SW2：ステージ（担当者を選ぶ） */
#define SW_STOP   3            /* SW3：停止 */
#define SW_NONE   (-9)         /* 何も押されていない */

/* ---- モールス信号の番号 ---- */
#define SONG_SOS  0
#define SONG_OK   1
#define SONG_NONE (-9)         /* モールス信号がない */

/* ---- モールス信号の部品 ---- */
#define DOT       0            /* 短点 */
#define DASH      1            /* 長点 */
#define GAP       2            /* 点と点の間 */
#define CHAR_GAP  3            /* 文字と文字の間 */
#define SONG_GAP  4            /* 次の回までの間 */

/* ---- 状態 ---- */
#define STATE_WAIT  0          /* 待機 */
#define STATE_READY 1          /* 準備 */
#define STATE_PLAY  2          /* 再生 */
#define STATE_STAGE 3          /* ステージ */

/* ---- ステージ ---- */
#define MEMBER_COUNT   6       /* メンバーの人数 */

/* ---- ステージの動き ---- */
#define MOVE_STOP    0         /* 止まる */
#define MOVE_FORWARD 1         /* 前進 */
#define MOVE_BACK    2         /* 後退 */
#define MOVE_RIGHT   3         /* 右回り（その場で回る） */
#define MOVE_LEFT    4         /* 左回り（その場で回る） */

/* ---- 端子の番号（60 = P60） ---- */
#define PIN_SW0      50        /* SW1〜SW3 は 51、52、53 */
#define PIN_ORANGE   60        /* 橙の LED（H8マイコン備え付け）。0 で点灯 */
#define PIN_GREEN    64        /* 緑の LED（H8マイコン備え付け）。0 で点灯 */
#define PIN_M1_A     30        /* モータ M1 の向き */
#define PIN_M1_B     31
#define PIN_M2_A     32        /* モータ M2 の向き */
#define PIN_M2_B     33
#define PIN_M1_POWER 61        /* モータ M1 の力（1 で回る） */
#define PIN_M2_POWER 62        /* モータ M2 の力（1 で回る） */

/* ---- ブレッドボードの LED（CN10。0 で点灯）。左から LED1、LED2、…、LED6 ---- */
#define LED_COUNT    6
#define LED_FORWARD  1         /* LED1：前進（SOS）の印 */
#define LED_BACK     2         /* LED2：後退（OK）の印 */
#define PIN_LED1     17
#define PIN_LED2     16
#define PIN_LED3     15
#define PIN_LED4     14
#define PIN_LED5     70
#define PIN_LED6     11

/* ---- 前進の組み合わせ。実機の確認で調べて直す ---- */
#define FORWARD_M1_A 1
#define FORWARD_M1_B 0
#define FORWARD_M2_A 1
#define FORWARD_M2_B 0
#define RIGHT_IS_M1  1         /* M1 を前、M2 を後ろに回すと右回りなら 1、左回りなら 0 */

#endif
