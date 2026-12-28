/* member1.c : 1 人目のステージ（H1）
 * 担当者：
 * 仮実装：HELLO WORLD … プログラミングで最初に表示する定番の言葉。「こんにちは、世界」
 *         自分のモールス信号・踊り方・光り方に書きかえる
 * SW2 で選んで 2 秒待つと、このモールス信号に合わせて踊り、光る */
#include "functions.h"

/* [H1-1] 自作のモールス信号を書く
 *   使える部品 : DOT（短点）、DASH（長点）、GAP（点と点の間）、CHAR_GAP（文字の間）、SONG_GAP（言葉の間と、最後）
 *   例         : HI → DOT, GAP, DOT, GAP, DOT, GAP, DOT, CHAR_GAP, DOT, GAP, DOT, SONG_GAP
 */
const short MEMBER1_SONG[] = {
    /* [H1-1] ここから */
    DOT, GAP, DOT, GAP, DOT, GAP, DOT,    /* H */
    CHAR_GAP,
    DOT,    /* E */
    CHAR_GAP,
    DOT, GAP, DASH, GAP, DOT, GAP, DOT,    /* L */
    CHAR_GAP,
    DOT, GAP, DASH, GAP, DOT, GAP, DOT,    /* L */
    CHAR_GAP,
    DASH, GAP, DASH, GAP, DASH,    /* O */
    SONG_GAP,
    DOT, GAP, DASH, GAP, DASH,    /* W */
    CHAR_GAP,
    DASH, GAP, DASH, GAP, DASH,    /* O */
    CHAR_GAP,
    DOT, GAP, DASH, GAP, DOT,    /* R */
    CHAR_GAP,
    DOT, GAP, DASH, GAP, DOT, GAP, DOT,    /* L */
    CHAR_GAP,
    DASH, GAP, DOT, GAP, DOT,    /* D */
    SONG_GAP
    /* [H1-1] ここまで */
};

/* [H1-2] 踊り方を選ぶ。1 つ目が短点、2 つ目が長点の動き
 *   使える動き : MOVE_FORWARD（前進）、MOVE_BACK（後退）、MOVE_RIGHT（右回り）、MOVE_LEFT（左回り）、MOVE_STOP（止まる）
 *   例         : MOVE_RIGHT, MOVE_BACK → 短点で右回り、長点で後退
 */
const short MEMBER1_MOVE[2] = {
    /* [H1-2] ここから */
    MOVE_RIGHT, MOVE_LEFT
    /* [H1-2] ここまで */
};

/* [H1-3] LED の光り方を書く
 *   1 行が 1 秒分。左から LED1、LED2、…、LED6。1 で点灯、0 で消灯
 *   最後の行まで進んだら、最初の行に戻る
 */
const short MEMBER1_LIGHT[][LED_COUNT] = {
    /* [H1-3] ここから */
    { 1, 0, 0, 0, 0, 0 },
    { 0, 1, 0, 0, 0, 0 },
    { 0, 0, 1, 0, 0, 0 },
    { 0, 0, 0, 1, 0, 0 },
    { 0, 0, 0, 0, 1, 0 },
    { 0, 0, 0, 0, 0, 1 }
    /* [H1-3] ここまで */
};

/* 完成済み（変更しない）：並べた数を自動で数える */
const short MEMBER1_SONG_LENGTH = (short)(sizeof(MEMBER1_SONG) / sizeof(MEMBER1_SONG[0]));
const short MEMBER1_LIGHT_LENGTH = (short)(sizeof(MEMBER1_LIGHT) / sizeof(MEMBER1_LIGHT[0]));
