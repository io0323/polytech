/* pin.c : 完成済み（変更しない）
 * レジスタとビット演算は、このファイルだけに閉じ込める。
 * ほかのファイルは pin_write と pin_read を使えばよい */
#include "functions.h"
#include "reg.h"

/* 端子の初期設定。先に値、あとから向き（逆にすると一瞬モータが動くおそれがある） */
void hw_init(void)
{
    TCSRWD = 0x92;    /* ウォッチドッグタイマを止める（2 回書く） */
    TCSRWD = 0x92;
    PMR5 = 0x00;      /* P50〜P53 を普通の入出力にする */
    PDR3 = 0x00;      /* モータの向き：なし */
    PDR6 = 0x11;      /* LED 消灯、モータの力なし */
    PCR5 = 0x00;      /* ポート 5 は入力（SW） */
    PCR3 = 0x0F;      /* P30〜P33 は出力 */
    PCR6 = 0x17;      /* P60、P61、P62、P64 は出力 */
}

/* 端子に 0 か 1 を出す。使えるのは P30〜P33、P60〜P62、P64 */
void pin_write(int pin, int value)
{
    unsigned char mask = (unsigned char)(1 << (pin % 10));
    unsigned char keep = (unsigned char)(0xFF - mask);

    if (pin / 10 == 3) {
        PDR3 = (unsigned char)(value ? (PDR3 | mask) : (PDR3 & keep));
    } else if (pin / 10 == 6) {
        PDR6 = (unsigned char)(value ? (PDR6 | mask) : (PDR6 & keep));
    }
}

/* 端子の 0 か 1 を読む。使えるのは P50〜P53。それ以外は 1（押していない） */
int pin_read(int pin)
{
    if (pin / 10 == 5) {
        return (PDR5 >> (pin % 10)) & 1;
    }
    return 1;
}
