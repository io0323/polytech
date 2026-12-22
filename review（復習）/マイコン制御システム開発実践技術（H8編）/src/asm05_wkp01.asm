; asm05_wkp01.asm（想定ソース：ウェイクアップ割込み。ファイル名は想定）
; 通常処理：内蔵 LED 2 個の点灯・消灯を繰り返す（各約 1 秒）
; 割込み  ：外付け SW0（P50 ＝ WKP0）の立下り（H → L、押した瞬間）で wkp へ移り、
;           PDR6 ＝ 01H で緑のみ点灯して約 2 秒待ち、RTE で戻る
; ※ wkp では ER0 を退避・復帰していない（RTE が戻すのは PC と CCR だけ）
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section $vect18,data,locate=h'0024
        .data.w  wkp             ; ベクタ 0024H：WKP 割込みの処理 wkp（0900H）の開始番地

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'ffc0
PCR5     .equ    h'ffe8          ; ポート 5 の入出力設定
PDR5     .equ    h'ffd8          ; ポート 5 のデータ（SW0〜SW5）
PCR6     .equ    h'ffe9          ; ポート 6 の入出力設定
PDR6     .equ    h'ffd9          ; ポート 6 のデータ（内蔵 LED・SW6・SW7）
PMR5     .equ    h'ffe1          ; ポート 5 の端子機能（WKP0〜5 の切替え）
IEGR2    .equ    h'fff3          ; WKP のエッジ選択（0 ＝ 立下り）
IENR1    .equ    h'fff4          ; 割込み許可レジスタ 1（bit5 ＝ IENWP）
IWPR     .equ    h'fff8          ; WKP 割込み要因フラグ（0 を書いてクリア）

_PowerON_Reset:
        mov.l    #h'ff80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：割込みを禁止（I ビット ＝ 1）
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:
        mov.b    #h'11,R0L
        mov.b    R0L,@PCR6       ; P60（橙）・P64（緑）を出力
        mov.b    #h'00,R0L
        mov.b    R0L,@PCR5       ; ポート 5 を入力
        mov.b    #h'01,R0L
        mov.b    R0L,@PMR5       ; PMR5 ＝ 01H：P50 を WKP0 に設定
        mov.b    #h'00,R0L
        mov.b    R0L,@IEGR2      ; IEGR2 ＝ 00H：立下り（H → L）を検出
        mov.b    R0L,@IWPR       ; IWPR ＝ 00H：割込み要因のフラグをクリア
        mov.b    #h'20,R0L
        mov.b    R0L,@IENR1      ; IENR1 ＝ 20H：ウェイクアップ割込みを許可（IENWP）
        ldc.b    #h'00,ccr       ; CCR ＝ 00H：I ビットを 0 にして割込みを受け付ける

loop:   mov.b    #h'00,R0L       ; 通常処理：両方点灯
        mov.b    R0L,@PDR6
        mov.l    #d'1500000,ER0  ; 約 1 秒（8 × 1,500,000 ステート）
L1:     dec.l    #1,ER0
        nop
        bne      L1
        mov.b    #h'11,R0L       ; 両方消灯
        mov.b    R0L,@PDR6
        mov.l    #d'1500000,ER0  ; 約 1 秒
L2:     dec.l    #1,ER0
        nop
        bne      L2
        bra      loop

        .section PINT,code,locate=h'0900
wkp:    mov.b    #h'01,R0L       ; 割込み処理：PDR6 ＝ 01H → 緑のみ点灯
        mov.b    R0L,@PDR6
        mov.l    #d'3000000,ER0  ; 約 2 秒待つ（ER0 を退避していない！）
W1:     dec.l    #1,ER0
        nop
        bne      W1
        bclr     #0,@IWPR:8      ; WKP0 の要因フラグをクリア
        rte                      ; 保存した PC・CCR を復元して通常処理へ戻る

        .end
