# 第9章　LED 点滅プログラム（asm02_led02〜04 の想定ソース）

[← 前の章：時間待ちとサブルーチン](08_timer_subroutine.md) ｜ [目次](README.md) ｜ [次の章：スイッチ入力と論理演算 →](10_switch_input.md)

〜 asm02_led01.asm を土台に、待ちなし → 待ちループ → サブルーチンと段階的に作る 〜

---

> **この章のソースについて**
> 配布資料には asm02_led02〜04.asm の中身が載っていないため、**asm02_led01.asm の書き方（ベクタ・初期設定・WDT 停止・`jmp @_main`・PCR6 の設定）をそのまま踏襲して**、資料の説明（高速点滅／一定間隔の点滅／待ち時間サブルーチン timer）に合うように書いた**想定ソース**です。配布ソースとはラベル名や細部が違う可能性があります。
> - どのソースも、HEW に貼り付けてそのままビルドできる完全な形です。同じファイルが [src/](src/) フォルダにもあります。
> - 出力の順番と値（PDR6 に書く値）は簡易シミュレータで確認済みです。HEW のアセンブラでのビルドはまだ確認していません。
> - 1 プロジェクトに 1 本だけ登録してビルドします（前の .asm はプロジェクトから外す）。

## 9-1. 3 本の違い（全体像）

| ファイル | 待ち処理 | LED の見え方 | 主な新しい命令 |
|---|---|---|---|
| asm02_led01.asm | — | 点きっぱなし | MOV・JMP・BRA |
| **asm02_led02.asm** | **なし** | 高速点滅（目には点きっぱなしで少し暗い） | （led01 と同じ） |
| **asm02_led03.asm** | **その場に書いた待ちループ 2 つ**（T1・T2） | 約 0.1 秒ごとの点滅 | DEC・NOP・BNE |
| **asm02_led04.asm** | **サブルーチン timer** を 2 回呼ぶ | 約 0.1 秒ごとの点滅（led03 と同じ） | BSR・PUSH・POP・RTS |

![asm02_led02〜04 の点滅の違い](images/h31_blink_compare.svg)

3 本とも、`_main` に入るまでの部分（ベクタ・SP・CCR・WDT 停止・`jmp @_main`・PCR6 ＝ H'11）は asm02_led01.asm と**まったく同じ**です。違うのは `loop` から下だけです。

```mermaid
flowchart LR
    A["led01<br>点灯を書き続ける"] -->|"消灯を追加"| B["led02<br>点灯・消灯をくり返す<br>（速すぎて見えない）"]
    B -->|"待ちループを追加"| C["led03<br>点灯 → 待つ → 消灯 → 待つ"]
    C -->|"待ちをサブルーチンに"| D["led04<br>点灯 → timer → 消灯 → timer"]
```

---

## 9-2. asm02_led02.asm：高速点滅（待ちなし）

```asm
; asm02_led02.asm（想定ソース：高速点滅・待ちなし）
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
        mov.b    #b'11101110,R0L ; PDR60, PDR64 に接続された LED を点灯させる。
        mov.b    R0L,@PDR6       ; LED は負論理接続されている。
        mov.b    #b'11111111,R0L ; PDR60, PDR64 に接続された LED を消灯させる。
        mov.b    R0L,@PDR6

        bra      loop            ; 待ちがないので、点灯と消灯が数マイクロ秒ごとに切り替わる
        .end
```

### 動き

| 順 | 命令 | していること |
|---|---|---|
| ① | `mov.b #b'11101110,R0L` → `mov.b R0L,@PDR6` | bit4・bit0 ＝ 0 → **両方点灯** |
| ② | `mov.b #b'11111111,R0L` → `mov.b R0L,@PDR6` | bit4・bit0 ＝ 1 → **両方消灯** |
| ③ | `bra loop` | ① に戻る |

> **フォロー：なぜ「点きっぱなし」に見えるのか**
> ①〜③ は全部で 5 命令しかなく、1 周が数マイクロ秒で終わります。LED は 1 秒間に数十万回も点灯・消灯をくり返しますが、人の目は 1 秒に十数回より速い変化を見分けられないので、**平均した明るさ**で光っているように見えます。点灯している時間はおよそ半分なので、asm02_led01.asm（点きっぱなし）より**少し暗く**見えます。

> **フォロー：シミュレータで確かめる**
> F11 で 1 命令ずつ進めると、I/O ウィンドウの PDR6 が H'EE → H'FF → H'EE … と交互に変わるのが分かります。連続実行で見えない変化も、**ステップ実行なら 1 コマずつ**確かめられます（練習問題集 [問題 2-D](練習問題集/02_text2.md#問題-2-d標準10-分机上承認済み実機)）。

---

## 9-3. asm02_led03.asm：一定間隔の点滅（待ちループをその場に書く）

```asm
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
```

### 動き

| 順 | 命令 | していること |
|---|---|---|
| ① | `mov.b #b'11111111,R0L` → `mov.b R0L,@PDR6` | 両方消灯 |
| ② | `mov.l #d'150000,ER0` ～ `bne T1` | **消灯待ち**：ER0 を 150000 から 0 まで減らす（約 0.1 秒） |
| ③ | `mov.b #b'11101110,R0L` → `mov.b R0L,@PDR6` | 両方点灯 |
| ④ | `mov.l #d'150000,ER0` ～ `bne T2` | **点灯待ち**（約 0.1 秒） |
| ⑤ | `bra loop` | ① に戻る |

1 周は約 0.2 秒なので、**1 秒に約 5 回**点滅します。

> **フォロー：待ちループの中で起きていること**
> `dec.l #1,ER0` で ER0 を 1 減らすと、結果が 0 でなければ Z ＝ 0、0 になれば Z ＝ 1 になります。`bne T1` は Z ＝ 0 のあいだ T1 へ戻るので、ER0 が 0 になるまで 150000 回くり返します。1 周は dec.l（2）＋ nop（2）＋ bne（4）＝ 8 ステートで、150000 × 8 × 0.0833 µs ≒ **0.1 秒**です（[第8章 8-8](08_timer_subroutine.md#8-8-待ち時間サブルーチンの実装)）。

> **フォロー：ラベルを T1・T2 と分ける理由**
> 同じソースの中で、同じ名前のラベルを 2 回定義することはできません（ビルドエラー）。待ちループを 2 か所に書くので、戻り先のラベルも T1・T2 と別の名前にしています。これが「同じ処理を何度も書くのは面倒」という不満につながり、次の asm02_led04.asm でサブルーチンにまとめる動機になります。

> **フォロー：点灯と消灯で時間を変えるには**
> T1 の前の `mov.l` が消灯時間、T2 の前の `mov.l` が点灯時間を決めます。例えば T2 の前だけ `#d'300000` にすると、点灯 0.2 秒・消灯 0.1 秒になります（練習問題集 [問題 2-E](練習問題集/02_text2.md#問題-2-e標準12-分複製承認済み実機)）。

---

## 9-4. asm02_led04.asm：一定間隔の点滅（サブルーチン timer）

```asm
; asm02_led04.asm（想定ソース：一定間隔の点滅・待ちをサブルーチン timer にまとめる）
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
        bsr      timer           ; 点灯したまま約 0.1 秒待つ

        mov.b    #b'11111111,R0L ; LED を消灯させる。
        mov.b    R0L,@PDR6
        bsr      timer           ; 消灯したまま約 0.1 秒待つ

        bra      loop

; ---- timer：約 0.1 秒待つサブルーチン（ER0 は保存・復帰する） ----
timer:
        push.l   ER0             ; 呼出し元の ER0 を退避
        mov.l    #d'150000,ER0   ; 待ちの回数（約 0.1 秒）
T1:
        dec.l    #1,ER0          ; ER0 を 1 減らす
        nop                      ; 何もしない（時間かせぎ）
        bne      T1              ; 0 でなければ T1 へ戻る
        pop.l    ER0             ; ER0 を復帰
        rts                      ; 呼出しの次の命令へ戻る
        .end
```

### 動き

| 順 | 命令 | していること |
|---|---|---|
| ① | `mov.b #b'11101110,R0L` → `mov.b R0L,@PDR6` | 両方点灯 |
| ② | `bsr timer` | 戻り番地を積んで timer へ。約 0.1 秒待って戻る |
| ③ | `mov.b #b'11111111,R0L` → `mov.b R0L,@PDR6` | 両方消灯 |
| ④ | `bsr timer` | もう一度約 0.1 秒待つ |
| ⑤ | `bra loop` | ① に戻る |

timer の中：

| 順 | 命令 | していること |
|---|---|---|
| ⑴ | `push.l ER0` | 呼出し元の ER0 をスタックへ退避（SP − 4） |
| ⑵ | `mov.l #d'150000,ER0` | 回数を ER0 に入れる |
| ⑶ | `dec.l` ・ `nop` ・ `bne T1` | ER0 が 0 になるまでくり返す（約 0.1 秒） |
| ⑷ | `pop.l ER0` | ER0 を呼ぶ前の値に戻す（SP ＋ 4） |
| ⑸ | `rts` | 戻り番地を取り出して、`bsr` の次の命令へ戻る（SP ＋ 2） |

### スタックと SP の変化（1 回目の `bsr timer`）

`jmp @_main` で `_main` に来ているので、メインでは何も積んでいません。`bsr timer` の直前の SP は **H'FF80** です。

| タイミング | SP（ER7） | スタックの中身 | PC |
|---|---|---|---|
| `bsr timer` の直前 | H'FF80 | （空） | `bsr timer` の番地 |
| timer の先頭（`bsr` の直後） | **H'FF7E** | H'FF7E〜FF7F：戻り番地 | timer の番地 |
| `push.l ER0` の直後 | **H'FF7A** | H'FF7A〜FF7D：ER0（上位から）| |
| `pop.l ER0` の直後 | **H'FF7E** | 戻り番地だけが残る | |
| `rts` の直後 | **H'FF80** | （空） | `bsr` の次の命令 |

> **フォロー：led03 との違いは「書き方」だけ**
> led03 と led04 は、LED の見え方も待ち時間もほぼ同じです。違いは、待ちループを**2 回書くか、1 つにまとめて 2 回呼ぶか**です。led04 では待ち時間を変えたいとき、timer の `mov.l` を 1 か所直すだけで、点灯側も消灯側も同時に変わります。

> **フォロー：timer に PUSH・POP が必要な理由**
> timer は ER0 をカウンタに使うので、ループが終わると ER0 は 0 になります。このソースのメインは R0L を毎回 `mov.b #…,R0L` で入れ直しているので、PUSH・POP がなくても**たまたま**動きます。しかし、メインが R0L に入れた値を timer の後でもう一度使う書き方（例：laba6 の XOR 版）だと、timer が R0L を 0 にしてしまい、表示が壊れます。**サブルーチンは借りたレジスタを返す**のが基本です（練習問題集 [問題 2-G](練習問題集/02_text2.md#問題-2-g発展12-分シミュレータ)）。

> **フォロー：`bsr timer` と `jsr @timer`**
> どちらでも動きます。BSR は今の位置からの距離（相対値）で飛ぶ命令で、timer が近くにあるので短い命令で呼べます。JSR は番地（@timer）で指定する命令です。どちらも戻り番地を積み、RTS で戻ります。

> **フォロー：シミュレータでの確かめ方**
> `pop.l ER0` と `rts` にブレークポイントを置いて［実行］すると、15 万回のループを一気に進めて止まります。そこから F11 で 1 命令ずつ進め、上の表のとおりに SP が H'FF7A → H'FF7E → H'FF80 と戻ることを確認します（[第8章 8-9](08_timer_subroutine.md#8-9-実習スタックの確認asm02_led04asm)）。

---

## 9-5. 実習問題の完成ソース（asm02_led04.asm を複製して変更）

### laba5：約 0.5 秒点灯・約 0.5 秒消灯

変更は timer の `mov.l` の 1 行だけです（150000 → **750000**）。

```asm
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
```

### laba6：約 0.1 秒ごとに橙と緑を交互に点灯

変更は PDR6 に書く 2 つの値だけです（両方点灯 H'EE → **橙だけ H'10**、両方消灯 H'FF → **緑だけ H'01**）。timer は約 0.1 秒のまま使います。

```asm
; laba6.asm（asm02_led04.asm を複製：約 0.1 秒ごとに橙と緑を交互に点灯）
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
        mov.b    #b'00010000,R0L ; ← 変更：橙（bit0＝0）だけ点灯、緑（bit4＝1）は消灯
        mov.b    R0L,@PDR6
        bsr      timer           ; 橙のまま約 0.1 秒待つ

        mov.b    #b'00000001,R0L ; ← 変更：緑（bit4＝0）だけ点灯、橙（bit0＝1）は消灯
        mov.b    R0L,@PDR6
        bsr      timer           ; 緑のまま約 0.1 秒待つ

        bra      loop

; ---- timer：約 0.1 秒待つサブルーチン（ER0 は保存・復帰する） ----
timer:
        push.l   ER0             ; 呼出し元の ER0 を退避
        mov.l    #d'150000,ER0   ; 待ちの回数（約 0.1 秒）
T1:
        dec.l    #1,ER0          ; ER0 を 1 減らす
        nop                      ; 何もしない（時間かせぎ）
        bne      T1              ; 0 でなければ T1 へ戻る
        pop.l    ER0             ; ER0 を復帰
        rts                      ; 呼出しの次の命令へ戻る
        .end
```

| PDR6 | bit4（緑） | bit0（橙） | 点灯 |
|---|---|---|---|
| B'00010000（H'10） | 1 | 0 | 橙だけ |
| B'00000001（H'01） | 0 | 1 | 緑だけ |

> **フォロー：書き換えた場所の見つけ方**
> 変更した行には `; ← 変更` とコメントを付けています。実習では、元のファイル（asm02_led04.asm）は残したまま**複製に変更**し、変更前後でどこが違うかを説明できるようにします。

---

## 確認問題

**問1** asm02_led02.asm を実行すると、LED が点きっぱなしで少し暗く見えるのはなぜですか。

<details><summary>解答</summary>

待ち処理がないため、点灯と消灯が**数マイクロ秒ごと**に切り替わります。人の目はそれほど速い変化を見分けられないので、点灯している時間の割合（約半分）に応じた**平均の明るさ**で光っているように見え、点きっぱなしの led01 より少し暗く見えます。
</details>

**問2** asm02_led03.asm で、待ちループのラベルを両方とも T1 にするとどうなりますか。

<details><summary>解答</summary>

同じソースの中で**同じラベルを 2 回定義**することになり、ビルドエラーになります。そのため T1・T2 と別の名前にしています。
</details>

**問3** asm02_led03.asm で点灯時間だけを約 0.3 秒にするには、どこをどう変えますか。

<details><summary>解答</summary>

**T2 の前**（点灯待ち）の `mov.l #d'150000,ER0` を `mov.l #d'450000,ER0` に変えます（150000 回 ≒ 0.1 秒なので 3 倍）。T1 の前（消灯待ち）はそのままです。
</details>

**問4** asm02_led04.asm で、1 回目の `bsr timer` の直前の SP は H'FF80 でした。timer の中の `push.l ER0` を実行した直後の SP はいくつですか。

<details><summary>解答</summary>

**H'FF7A** です。`bsr` で戻り番地 2 バイトを積んで H'FF7E、`push.l` で 4 バイトを積んで H'FF7A になります。
</details>

**問5** asm02_led03.asm と asm02_led04.asm は、LED の見え方がほぼ同じです。led04 の書き方の利点を 2 つ挙げてください。

<details><summary>解答</summary>

- 待ちループを 1 つにまとめたので、**プログラムが短く**、メインの流れ（点灯 → 待つ → 消灯 → 待つ）が読みやすい。
- 待ち時間を変えたいとき、timer の **1 か所を直すだけ**で、点灯側も消灯側も同時に変わる。
</details>

**問6** laba6 で、橙だけを点灯させる値として H'01 と書いてしまいました。どうなりますか。

<details><summary>解答</summary>

H'01 は bit4 ＝ 0（緑が点灯）、bit0 ＝ 1（橙が消灯）なので、**緑だけが点灯**します。内蔵 LED は負論理なので、点けたい LED のビットを 0 にします。橙だけなら H'10 です。
</details>

---

[← 前の章：時間待ちとサブルーチン](08_timer_subroutine.md) ｜ [目次](README.md) ｜ [次の章：スイッチ入力と論理演算 →](10_switch_input.md)
