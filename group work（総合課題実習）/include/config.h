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
#define UNIT_TICKS     20      /* 短点の長さ：0.2 秒。テンポはここで変える（26 以下） */
#define READY_TICKS    100     /* 押してから走り出すまで：1 秒 */
#define BLINK_TICKS    10      /* 準備中の点滅：0.1 秒ごと */
#define MAX_PLAY_TICKS 1500    /* 1 回の再生の上限：15 秒 */
#define STEADY_COUNT   3       /* ボタンを「押した」と決める回数：0.03 秒 */
#define WAIT_LOOP      3000    /* 0.01 秒の空ループ回数。実機で測って直す */

/* ---- ボタンの番号 ---- */
#define SW_COUNT  4
#define SW_SOS    0            /* SW0：信号 1 */
#define SW_OK     1            /* SW1：信号 2 */
#define SW_BOTH   2            /* SW2：信号 1 + 2 */
#define SW_STOP   3            /* SW3：停止 */
#define SW_NONE   (-9)         /* 何も押されていない */

/* ---- モールス信号の番号 ---- */
#define SONG_SOS  0
#define SONG_OK   1
#define SONG_BOTH 2
#define SONG_NONE (-9)         /* モールス信号がない */

/* ---- モールス信号の部品 ---- */
#define DOT       0            /* 短点 */
#define DASH      1            /* 長点 */
#define GAP       2            /* 点と点の間 */
#define CHAR_GAP  3            /* 文字と文字の間 */
#define SONG_GAP  4            /* 信号と信号の間 */

/* ---- 状態 ---- */
#define STATE_WAIT  0          /* 待機 */
#define STATE_READY 1          /* 準備 */
#define STATE_PLAY  2          /* 再生 */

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

/* ---- ブレッドボードの LED（CN10。0 で点灯） ---- */
#define PIN_DOT      11        /* LED1：短点 */
#define PIN_DASH     70        /* LED3：長点 */
#define PIN_LAMP0    14        /* LED4（SW0 用）。LED5〜LED7 は 15、16、17 */

/* ---- 前進の組み合わせ。実機の確認で調べて直す ---- */
#define FORWARD_M1_A 1
#define FORWARD_M1_B 0
#define FORWARD_M2_A 1
#define FORWARD_M2_B 0

#endif
