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
    PDR1 = 0xF2;      /* ブレッドボードの LED を消灯 */
    PDR7 = 0x01;
    PCR5 = 0x00;      /* ポート 5 は入力（SW） */
    PCR3 = 0x0F;      /* P30〜P33 は出力 */
    PCR6 = 0x17;      /* P60、P61、P62、P64 は出力 */
    PCR1 = 0xF2;      /* P11、P14〜P17 は出力。P10、P12 は触らない */
    PCR7 = 0x01;      /* P70 だけ出力（P74、P76 は NMI につながるので出力にしない） */
}

/* 今の値 old のうち、1 ビットだけを value に変えた値を作る */
static unsigned char put_bit(unsigned char old, short bit, short value)
{
    unsigned char mask = (unsigned char)(1 << bit);

    if (value != 0) {
        return (unsigned char)(old | mask);
    }
    return (unsigned char)(old & (0xFF - mask));
}

/* 端子に 0 か 1 を出す。
 * 使えるのは P11、P14〜P17、P30〜P33、P60〜P62、P64、P70 */
void pin_write(short pin, short value)
{
    short bit = pin % 10;

    switch (pin / 10) {
    case 1:
        PDR1 = put_bit(PDR1, bit, value);
        break;
    case 3:
        PDR3 = put_bit(PDR3, bit, value);
        break;
    case 6:
        PDR6 = put_bit(PDR6, bit, value);
        break;
    case 7:
        PDR7 = put_bit(PDR7, bit, value);
        break;
    default:
        break;
    }
}

/* 端子の 0 か 1 を読む。使えるのは P50〜P53。それ以外は 1（押していない） */
short pin_read(short pin)
{
    if (pin / 10 == 5) {
        return (PDR5 >> (pin % 10)) & 1;
    }
    return 1;
}
