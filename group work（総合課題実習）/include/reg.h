/* reg.h : H8/36064 のレジスタ。PC でテストするときは、ただの変数になる */
#ifndef REG_H
#define REG_H

#ifdef PC_TEST
extern volatile unsigned char PDR3, PDR5, PDR6;
extern volatile unsigned char PCR3, PCR5, PCR6;
extern volatile unsigned char PMR5, TCSRWD;
#else
#define REG8(addr) (*(volatile unsigned char *)(addr))
#define TCSRWD REG8(0xFFC0)    /* ウォッチドッグタイマ */
#define PDR3   REG8(0xFFD6)    /* ポート 3 データ：モータの方向 */
#define PDR5   REG8(0xFFD8)    /* ポート 5 データ：SW0〜SW3 */
#define PDR6   REG8(0xFFD9)    /* ポート 6 データ：LED とモータの駆動 */
#define PMR5   REG8(0xFFE1)    /* ポート 5 の用途 */
#define PCR3   REG8(0xFFE6)    /* ポート 3 の向き（1 = 出力） */
#define PCR5   REG8(0xFFE8)    /* ポート 5 の向き */
#define PCR6   REG8(0xFFE9)    /* ポート 6 の向き */
#endif

#endif
