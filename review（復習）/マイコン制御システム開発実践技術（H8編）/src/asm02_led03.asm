; asm02_led03.asm（想定ソース：一定間隔の点滅・待ちループをその場に書く）
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'ffc0
PCR6     .equ    h'ffe9          ; PCR6 は PDR6 を設定するためのレジスタ
PDR6     .equ    h'ffd9          ; IO ポート 6

_PowerON_Reset:
        mov.l    #h'ff80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：コンディションコードレジスタの設定
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:
        mov.b    #h'11,R0L       ; h'11 = b'00010001
        mov.b    R0L,@PCR6       ; PDR6 の 0, 4bit を出力に設定

loop:
        mov.b    #b'11111111,R0L ; LED を消灯させる。
        mov.b    R0L,@PDR6

        mov.l    #d'150000,ER0   ; 消灯待ち（約 0.1 秒）
T1:
        dec.l    #1,ER0
        nop
        bne      T1

        mov.b    #b'11101110,R0L ; LED を点灯させる。
        mov.b    R0L,@PDR6

        mov.l    #d'150000,ER0   ; 点灯待ち（約 0.1 秒）
T2:
        dec.l    #1,ER0
        nop
        bne      T2

        bra      loop
        .end
