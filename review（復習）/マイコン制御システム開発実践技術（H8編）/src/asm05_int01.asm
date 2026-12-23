;  asm05_int01.asm
;  割込み処理（ウェイクアップ割込み）確認プログラム
;
;  オンボード LED2 個を 1 秒間隔で点滅させる。
;  PDR50（wkp0）端子への割込み要求（↓）があったら、2 秒間、緑 LED（PDR64）のみ点灯させる。
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section $intvect,data,locate=h'0024 ; h'0024 番地はウェイクアップ割込みのベクタアドレス
        .data.w  wkp             ; wkp 割込みがかかると、h'0024 番地に格納されている
                                 ; アドレス（wkp のアドレス）から実行する
;  すなわち上の 2 行は、「ウェイクアップ割込みのベクタアドレスである h'0024, h'0025 番地に、
;  具体的なウェイクアップ割込み処理を記載した wkp のラベル（アドレス）＝ h'0900 をセットしろ」
;  ということ。

        .section PResetPRG,code,locate=h'0400 ; 具体的なプログラムはここから

CCR_Init  .equ   b'10000000      ; CCR の初期値。割込み要求を禁止（7bit）
TCSRWD    .equ   h'FFC0          ; ウォッチドッグタイマ
PCR5      .equ   h'FFE8          ; PCR5 は PDR5 を設定するためのレジスタ
PDR5      .equ   h'FFD8          ; GPIO_5
PCR6      .equ   h'FFE9          ; PCR6 は PDR6 を設定するためのレジスタ
PDR6      .equ   h'FFD9          ; GPIO_6

PMR5      .equ   h'FFE1          ; PMR5 は、PDR5 の GPIO／ウェイクアップ割込選択レジスタ
IENR1     .equ   h'FFF4          ; 5bit 目がウェイクアップ割込要求イネーブル
IEGR2     .equ   h'FFF3          ; WKP0-5 のエッジセレクト
IWPR      .equ   h'FFF8          ; WKP0-5 のステータスフラグレジスタ

_PowerON_Reset:                  ; ここが h'0400 番地
        mov.l    #h'FF80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：コントロールコードレジスタの設定
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:  ; イニシャライズ（GPIO）
        mov.b    #h'11,R0L       ; h'11 = b'00010001
        mov.b    R0L,@PCR6       ; PDR6-4,0bit を出力に設定
;       mov.b    #h'C0,R0L       ; h'C0 = b'11000000
;       mov.b    R0L,@PCR5       ; PDR5-5,4,3,2,1,0bit を入力に設定
;  割込みとして使用する場合は、入力設定にする必要はない

                                 ; イニシャライズ（WKP0）
        mov.b    #h'00,R0L       ; ウェイクアップ割り込み禁止
        mov.b    R0L,@IENR1
        mov.b    #b'00000001,R0L ; PDR50 を WKP0 として利用
        mov.b    R0L,@PMR5
        mov.b    #b'00000000,R0L ; WKP0 の立下りエッジを検出（0bit 目）
        mov.b    R0L,@IEGR2      ;（負論理ボタンを押した時に割込みがかかる）
        mov.b    #h'00,R0L       ; WKP0 割込みフラグをクリア（0bit をリセット）
        mov.b    R0L,@IWPR
        mov.b    #b'00100000,R0L ; ウェイクアップ割り込み許可（5bit をセット）
        mov.b    R0L,@IENR1
        ldc.b    #h'00,ccr       ; CCR で割込みを許可（7bit 目を 0 にリセット）

;  メインの 1 秒間隔点滅プログラム
loop:   mov.b    #h'00,R0L       ; オンボード LED2 個を 1 秒間隔で点滅させる
        mov.b    R0L,@PDR6
        jsr      @timer1s        ; 1s 時間待ち
        mov.b    #h'11,R0L
        mov.b    R0L,@PDR6
        jsr      @timer1s        ; 1s 時間待ち
        bra      loop

timer1s:                         ; 1 秒タイマ
        push.l   ER0             ; 0.1 秒のタイマーサブルーチンを 10 回繰返す。
        mov.b    #d'10,R0L
T1s:    jsr      @timer
        dec.b    R0L
        bne      T1s
        pop.l    ER0
        rts

timer:  push.l   ER0             ; 10 ステート：1 回
        mov.l    #d'150000,ER0   ;  6 ステート：1 回
T1:     dec.l    #1,ER0          ;  2 ステート：繰返し
        nop                      ;  2 ステート：繰返し
        bne      T1              ;  4 ステート：繰返し
        pop.l    ER0             ; 10 ステート：1 回
        rts

        .section WKPINT,code,locate=h'0900 ; ウェイクアップ割込み処理は h'900 番地から
;       .org     h'0900          ; ウェイクアップ割込み処理は h'900 番地から
;  .org でロケーションカウンタをセットすると、その前のコード（この場合前行の rts）から
;  h'900 番地までの領域も連続して使用されたことになる。（他で使えないので無駄になる）
;  .section でロケーションカウンタをセットすると、h'900 番地から新たなセクションとして確保することに
;  なるので、その前のコード（rts）から h'900 番地までの領域は空き領域となる。

;  ウェイクアップ割込みプログラム
wkp:    mov.b    #h'00,R0L       ; まず割り込みを禁止する
        mov.b    R0L,@IENR1

;  ↓割込みで行いたい処理 ここから↓
        mov.b    #h'01,R0L       ; PDR64 の LED のみ点灯
        mov.b    R0L,@PDR6
        jsr      @timer1s        ; 1s 時間待ち
        jsr      @timer1s        ; 1s 時間待ち
;  ↑割込みで行いたい処理 ここまで↑

;  通常処理への復帰準備
        mov.b    #h'00,R0L       ; WKP0 割込みフラグをクリア
        mov.b    R0L,@IWPR
        mov.b    #b'00100000,R0L ; ウェイクアップ割り込み許可（5bit をセット）
        mov.b    R0L,@IENR1
        rte                      ; 割込みからの復帰（割込み発生時のアドレスを PC に戻す）

        .end
