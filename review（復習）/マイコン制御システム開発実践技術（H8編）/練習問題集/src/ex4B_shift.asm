; ex4B_shift.asm
; 問題 4-B：LED5・LED4 から始めて 0 のビットを左へ移動（CF → 9F → 3F → 7F）
;
        .cpu     300hn

; ---- I/O レジスタの番地 ----
TCSRWD   .equ    h'ffc0         ; WDT コントロール／ステータスレジスタ
PCR1     .equ    h'ffe4         ; ポート 1 の向き（1＝出力）
PCR7     .equ    h'ffea         ; ポート 7 の向き
PDR1     .equ    h'ffd4         ; ポート 1 のデータ（外付け LED0〜2・4〜7）
PDR7     .equ    h'ffda         ; ポート 7 のデータ（外付け LED3 ＝ P70）

TIME_CNT .equ    d'750000       ; 待ちループの回数（約 0.5 秒の目安）

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset    ; リセットベクタ

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
_PowerON_Reset:
        mov.l    #h'ff80,sp
        ldc.b    #CCR_Init,ccr
        jsr      @_main

_loop:
        bra      _loop    ; BRAnch

        .section P,code,locate=h'0800
_main:
        mov.b   #h'92,r0l       ; WDT を止める（同じ値を 2 回書く）
        mov.b   r0l,@TCSRWD     ; 1 回目：TCSRWE＝1（書込み許可）
        mov.b   r0l,@TCSRWD     ; 2 回目：WDON＝0（停止）
        mov.b   #h'f7,r0l       ; P17〜P14・P12〜P10 を出力に
        mov.b   r0l,@PCR1
        mov.b   #h'01,r0l       ; P70 を出力に
        mov.b   r0l,@PCR7
        mov.b   #h'cf,r0l       ; 初期値：bit5・bit4 を 0（LED5・LED4 点灯）
shift:  jsr     @LED_OUTN       ; 書込み：CF → 9F → 3F → 7F
        jsr     @timer
        shll.b  r0l             ; 左へシフト（bit0 に 0 が入る）
        or.b    #h'01,r0l       ; bit0 を 1 に戻す
        cmp.b   #h'ff,r0l       ; 全部 1（全消灯）になったら終了
        bne     shift
        rts                     ; FF は書かずに終了（最後の 7F の表示が残る）

; ---- LED_OUTN：R0L の負論理の値をそのまま LED0〜7 に出す ----
LED_OUTN:
        push.l  er0
        mov.b   r0l,@PDR1       ; LED0〜2・4〜7
        shlr.b  r0l
        shlr.b  r0l
        shlr.b  r0l             ; bit3 を bit0 へ
        mov.b   r0l,@PDR7       ; LED3（P70）
        pop.l   er0
        rts

; ---- timer：約 0.5 秒待つ（ER0 は保存・復帰する） ----
timer:  push.l  er0
        mov.l   #TIME_CNT,er0
T1:     dec.l   #1,er0
        nop
        bne     T1
        pop.l   er0
        rts

        .end
