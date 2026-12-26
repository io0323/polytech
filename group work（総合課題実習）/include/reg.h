/* reg.h : H8/36064 のレジスタ。PC でテストするときは、ただの変数になる */
#ifndef REG_H
#define REG_H

#ifdef PC_TEST
extern volatile unsigned char PDR1, PDR3, PDR5, PDR6, PDR7;
extern volatile unsigned char PCR1, PCR3, PCR5, PCR6, PCR7;
extern volatile unsigned char PMR5, TCSRWD;
#else
#define REG8(addr) (*(volatile unsigned char *)(addr))
#define TCSRWD REG8(0xFFC0)    /* ウォッチドッグタイマ */
#define PDR1   REG8(0xFFD4)    /* ポート 1 データ：ブレッドボードの LED */
#define PDR3   REG8(0xFFD6)    /* ポート 3 データ：モータの方向 */
#define PDR5   REG8(0xFFD8)    /* ポート 5 データ：SW0〜SW3 */
#define PDR6   REG8(0xFFD9)    /* ポート 6 データ：LED とモータの駆動 */
#define PDR7   REG8(0xFFDA)    /* ポート 7 データ：LED3（P70） */
#define PMR5   REG8(0xFFE1)    /* ポート 5 の用途 */
#define PCR1   REG8(0xFFE4)    /* ポート 1 の向き（1 = 出力） */
#define PCR3   REG8(0xFFE6)    /* ポート 3 の向き（1 = 出力） */
#define PCR5   REG8(0xFFE8)    /* ポート 5 の向き */
#define PCR6   REG8(0xFFE9)    /* ポート 6 の向き */
#define PCR7   REG8(0xFFEA)    /* ポート 7 の向き */
#endif

#endif
