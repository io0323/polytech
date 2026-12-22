; asm03_led012.asm（想定ソース：4 灯を逆方向へ順次点灯 ── NOT を使う方式）
; 点灯させたい bit を 1 にした正論理データ（80 → 40 → 20 → 10）を右へシフトし、
; 出力の直前に NOT で負論理にする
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

        mov.b    #h'80,R0L       ; 初期パターン：b'10000000（LED7 を点灯させたい）
loop:   mov.b    R0L,R0H         ; 正論理データを R0H にコピー
        not.b    R0H             ; 負論理に反転（80 → 7F）
        mov.b    R0H,@PDR1       ; LED へ出力
        jsr      @timer          ; 約 0.1 秒待つ
        shlr.b   R0L             ; 右へ 1 ビット移動（80 → 40 → 20 → 10 → 08）
        cmp.b    #h'08,R0L       ; LED4 を越えた（bit3 に来た）？
        bne      loop
        mov.b    #h'80,R0L       ; 初期パターンへ戻る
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
