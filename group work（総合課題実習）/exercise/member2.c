/* member2.c : 2 人目のステージ（H2）
 * 担当者：
 * 仮実装：CQ … 無線の呼びかけ。「どなたか応答してください」
 *         自分のモールス信号・踊り方・光り方に書きかえる
 * SW2 で選んで 2 秒待つと、このモールス信号に合わせて踊り、光る */
#include "functions.h"

/* [H2-1] 自作のモールス信号を書く
 *   使える部品 : DOT（短点）、DASH（長点）、GAP（点と点の間）、CHAR_GAP（文字の間）、SONG_GAP（言葉の間と、最後）
 *   例         : HI → DOT, GAP, DOT, GAP, DOT, GAP, DOT, CHAR_GAP, DOT, GAP, DOT, SONG_GAP
 */
const short MEMBER2_SONG[] = {
    /* [H2-1] ここから */
    DASH, GAP, DOT, GAP, DASH, GAP, DOT,    /* C */
    CHAR_GAP,
    DASH, GAP, DASH, GAP, DOT, GAP, DASH,    /* Q */
    SONG_GAP
    /* [H2-1] ここまで */
};

/* [H2-2] 踊り方を選ぶ。1 つ目が短点、2 つ目が長点の動き
 *   使える動き : MOVE_FORWARD（前進）、MOVE_BACK（後退）、MOVE_RIGHT（右回り）、MOVE_LEFT（左回り）、MOVE_STOP（止まる）
 *   例         : MOVE_RIGHT, MOVE_BACK → 短点で右回り、長点で後退
 */
const short MEMBER2_MOVE[2] = {
    /* [H2-2] ここから */
    MOVE_FORWARD, MOVE_RIGHT
    /* [H2-2] ここまで */
};

/* [H2-3] LED の光り方を書く
 *   1 行が 1 秒分。左から LED1、LED2、…、LED6。1 で点灯、0 で消灯
 *   最後の行まで進んだら、最初の行に戻る
 */
const short MEMBER2_LIGHT[][LED_COUNT] = {
    /* [H2-3] ここから */
    { 1, 0, 0, 0, 0, 1 },
    { 0, 1, 0, 0, 1, 0 },
    { 0, 0, 1, 1, 0, 0 }
    /* [H2-3] ここまで */
};

/* 完成済み（変更しない）：並べた数を自動で数える */
const short MEMBER2_SONG_LENGTH = (short)(sizeof(MEMBER2_SONG) / sizeof(MEMBER2_SONG[0]));
const short MEMBER2_LIGHT_LENGTH = (short)(sizeof(MEMBER2_LIGHT) / sizeof(MEMBER2_LIGHT[0]));
