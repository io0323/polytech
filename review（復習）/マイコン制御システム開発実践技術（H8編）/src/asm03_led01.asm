; asm03_led01.asm（想定ソース：P14〜P17 の 4 灯を左へ順次点灯）
; 外付け LED4〜7（P14〜P17、CN10 の 5・4・3・2 番）を負論理で使う
; 点灯データ：EF → DF → BF → 7F → EF …（SHLL のあと OR 0FH で下位 4bit を 1 にする）
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'ffc0
PCR1     .equ    h'ffe4          ; ポート 1 の入出力設定
PDR1     .equ    h'ffd4          ; ポート 1 のデータ（LED0〜2・LED4〜7）

_PowerON_Reset:
        mov.l    #h'ff80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：割込みを禁止（I ビット ＝ 1）
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:
        mov.b    #h'f0,R0L       ; h'f0 = b'11110000
        mov.b    R0L,@PCR1       ; P14〜P17（LED4〜7）を出力

        mov.b    #h'ef,R0L       ; 初期パターン：b'11101111（LED4 点灯）
loop:   mov.b    R0L,@PDR1       ; LED へ出力
        jsr      @timer          ; 約 0.1 秒待つ（ER0 は timer の中で保護される）
        shll.b   R0L             ; 左へ 1 ビット移動（空いた bit0 には 0 が入る）
        or.b     #h'0f,R0L       ; 下位 4bit を 1 にする（LED0〜2 は消灯のまま）
        cmp.b    #h'ff,R0L       ; 全部消灯（端を越えた）？
        bne      loop            ; まだなら続ける
        mov.b    #h'ef,R0L       ; 端を越えたら初期パターンへ戻る
        bra      loop

; ---- timer：約 0.1 秒待つサブルーチン（ER0 は保存・復帰する） ----
timer:  push.l   ER0             ; 10 ステート：ER0 を退避
        mov.l    #d'150000,ER0   ;  6 ステート：繰返し回数
T1:     dec.l    #1,ER0          ;  2 ステート
        nop                      ;  2 ステート
        bne      T1              ;  4 ステート（8 × 150000 ＝ 1,200,000 ステート ≒ 0.1 秒）
        pop.l    ER0             ; 10 ステート：ER0 を復帰
        rts

        .end
