; laba5.asm（asm02_led04.asm を複製：約 0.5 秒点灯・約 0.5 秒消灯）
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
        mov.b    #b'11101110,R0L ; LED を点灯させる。
        mov.b    R0L,@PDR6
        bsr      timer           ; 点灯したまま約 0.5 秒待つ

        mov.b    #b'11111111,R0L ; LED を消灯させる。
        mov.b    R0L,@PDR6
        bsr      timer           ; 消灯したまま約 0.5 秒待つ

        bra      loop

; ---- timer：約 0.5 秒待つサブルーチン（ER0 は保存・復帰する） ----
timer:
        push.l   ER0             ; 呼出し元の ER0 を退避
        mov.l    #d'750000,ER0   ; ← 150000 から変更（約 0.5 秒）
T1:
        dec.l    #1,ER0          ; ER0 を 1 減らす
        nop                      ; 何もしない（時間かせぎ）
        bne      T1              ; 0 でなければ T1 へ戻る
        pop.l    ER0             ; ER0 を復帰
        rts                      ; 呼出しの次の命令へ戻る
        .end
