/* startup.S : 電源を入れてから main を呼ぶまでの準備（変更しない）
 *   ベクタ表        H'0000〜H'0041（リセットは H'0000）
 *   スタックの先頭  H'FF80 */
        .h8300hn

        .section .vectors,"a"
        .global _vectors
_vectors:
        .word   _start                  /* リセット */
        .rept   32
        .word   _ignore                 /* 使わない割込みは、何もせず戻る */
        .endr

        .section .text
        .global _start
_start:
        mov.l   #0x0000ff80,er7         /* スタックポインタ */
        ldc     #0x80,ccr               /* 割込みを禁止 */
        mov.b   #0x92,r0l               /* ウォッチドッグタイマを止める */
        mov.b   r0l,@0xffc0:16
        mov.b   r0l,@0xffc0:16

        mov.l   #__data_load,er0        /* 最初の値がある変数を ROM から RAM へ写す */
        mov.l   #__data_start,er1
        mov.w   #__data_end,r2
1:      cmp.w   r2,r1
        bhs     2f
        mov.b   @er0+,r3l
        mov.b   r3l,@er1
        adds    #1,er1
        bra     1b
2:
        mov.l   #__bss_start,er1        /* 残りの変数を 0 にする */
        mov.w   #__bss_end,r2
        sub.b   r3l,r3l
3:      cmp.w   r2,r1
        bhs     4f
        mov.b   r3l,@er1
        adds    #1,er1
        bra     3b
4:
        jsr     @_main
5:      bra     5b

_ignore:
        rte
