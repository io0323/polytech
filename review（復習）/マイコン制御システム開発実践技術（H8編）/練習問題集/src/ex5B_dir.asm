; ex5B_dir.asm
; 問題 5-B：右へ移動中に SW4 だけ ON → 左へ、左へ移動中に SW0 だけ ON → 右へ
;
        .cpu     300hn

; ---- I/O レジスタの番地 ----
TCSRWD   .equ    h'ffc0         ; WDT コントロール／ステータスレジスタ
PCR1     .equ    h'ffe4         ; ポート 1 の向き（1＝出力）
PCR5     .equ    h'ffe8         ; ポート 5 の向き
PCR7     .equ    h'ffea         ; ポート 7 の向き
PDR1     .equ    h'ffd4         ; ポート 1 のデータ（外付け LED0〜2・4〜7）
PDR5     .equ    h'ffd8         ; ポート 5 のデータ（外付け SW0〜5）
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
        mov.b   #h'f7,r0l       ; P17〜P14・P12〜P10 を出力に（P13 はない）
        mov.b   r0l,@PCR1
        mov.b   #h'01,r0l       ; P70（LED3）を出力に
        mov.b   r0l,@PCR7
        mov.b   #h'00,r0l       ; 最初は全消灯
        mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON
        mov.b   #h'00,r0l       ; ポート 5 はすべて入力（外付け SW）
        mov.b   r0l,@PCR5
        mov.b   #h'80,r0l       ; LED7 から右（LED0 の方向）へ
        mov.b   r0l,@PAT
r_loop: mov.b   @PAT,r0l
        mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON
        jsr     @timer
        mov.b   @PDR5,r1l
        and.b   #h'11,r1l
        cmp.b   #h'01,r1l       ; SW4 だけ ON か？
        beq     l_loop          ; → 左移動へ
        mov.b   @PAT,r0l
        shlr.b  r0l             ; 右へ 1 つ
        bne     r_save
        mov.b   #h'80,r0l       ; 右端を越えたら LED7 へ
r_save: mov.b   r0l,@PAT
        bra     r_loop
l_loop: mov.b   @PAT,r0l
        mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON
        jsr     @timer
        mov.b   @PDR5,r1l
        and.b   #h'11,r1l
        cmp.b   #h'10,r1l       ; SW0 だけ ON か？（SW4 を押し続けても反応しない）
        beq     r_loop          ; → 右移動へ
        mov.b   @PAT,r0l
        shll.b  r0l             ; 左へ 1 つ
        bne     l_save
        mov.b   #h'01,r0l       ; 左端を越えたら LED0 へ
l_save: mov.b   r0l,@PAT
        bra     l_loop

; ---- LED8_ON：LED8_DATA（点灯＝1）を外付け LED0〜7 に表示 ----
LED8_ON:
        push.l  er0
        mov.b   @LED8_DATA,r0l
        not.b   r0l             ; 負論理にする（点灯＝0）
        mov.b   r0l,@PDR1       ; LED0〜2・4〜7（bit3 は端子なし）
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

; ---- RAM の変数（ユーザ RAM の先頭） ----
        .section B,data,locate=h'fb80
LED8_DATA:
        .res.b  1               ; LED の論理マスク（点灯＝1）
PAT:
        .res.b  1               ; 表示中のパターン

        .end
