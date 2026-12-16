; ex4G_skip.asm
; 問題 4-G：LED0 → 2 → 4 → 6 → LED0 をくり返す（SHLL.B を 2 回）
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
        mov.b   #h'f7,r0l       ; P17〜P14・P12〜P10 を出力に（P13 はない）
        mov.b   r0l,@PCR1
        mov.b   #h'01,r0l       ; P70（LED3）を出力に
        mov.b   r0l,@PCR7
        mov.b   #h'00,r0l       ; 最初は全消灯
        mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON
        mov.b   #h'01,r0l       ; 最初は LED0
        mov.b   r0l,@PAT
main1:  mov.b   @PAT,r0l        ; RAM の論理マスク
        mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON        ; 表示
        jsr     @timer
        mov.b   @PAT,r0l
        shll.b  r0l
        shll.b  r0l             ; 追加：もう 1 回シフト（2 つ飛ばし）
        cmp.b   #h'00,r0l       ; 端を越えて 0 になったか（RAM の値 00 は表示しない）
        bne     save
        mov.b   #h'01,r0l       ; LED0 に戻す
save:   mov.b   r0l,@PAT
        bra     main1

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
