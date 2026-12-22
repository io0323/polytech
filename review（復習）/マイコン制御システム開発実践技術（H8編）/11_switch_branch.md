# 第11章　条件分岐でスイッチを判定する

[← 前の章：スイッチ入力と論理演算](10_switch_input.md) ｜ [目次](README.md) ｜ [次の章：外付け LED とシフト命令 →](12_led_shift.md)

〜 マスクした値を CMP で比べ、BEQ・BNE で処理を切り替える 〜

---

> **この章のソースについて**
> asm02_sw02〜04.asm は配布ソースを書き写したものです（[src/](src/) にも同じファイルがあります）。コメントの「PDR54」は、マスク値から読み取れる実際の端子に合わせて「PDR52」に直しています（11-4 のフォロー参照）。PDR6 に書く値は簡易シミュレータで確認済みです。

## 11-1. CMP 命令と Z フラグ

| 命令・フラグ | 意味 |
|---|---|
| **CMP** | 2 つの値を比較し、結果を CCR のフラグに反映する |
| **Z フラグ** | 比較結果が**等しいとき 1**、異なるとき 0 |
| **BEQ** | Z ＝ 1 のとき分岐（**等しい**：Branch if EQual） |
| **BNE** | Z ＝ 0 のとき分岐（**等しくない**：Branch if Not Equal） |

```
        cmp.b    #h'01,R0L
        beq      EQUAL           ; R0L が H'01 なら分岐
```

> **フォロー：CMP は「引き算をして結果を捨てる」命令**
> `cmp.b #h'01,R0L` は内部で **R0L − H'01** を計算し、その結果でフラグだけを変えます。R0L の値は**変わりません**。差が 0（＝等しい）なら Z ＝ 1 になります。第8章の DEC 命令でも Z フラグを使いましたが、DEC はレジスタの値そのものを変える点が違います。

> **フォロー：オペランドの順番**
> H8 では `cmp.b 比べる値,レジスタ` の順に書き、「レジスタ − 比べる値」を計算します。等しいかどうか（Z）だけを見るときは順番を気にしなくてかまいません。

---

## 11-2. 条件分岐：SW0 で 2 灯を制御する

```
loop:
        mov.b    @PDR5,R0L       ; ① PDR5 を読む
        and.b    #h'01,R0L       ; ② AND H'01 で bit0 だけ残す
        cmp.b    #h'01,R0L       ; ③④ H'01 と比べる
        bne      tentou          ;     違えば（SW0 ON）tentou へ
        ; 以下は消灯処理
        ; tentou は点灯処理
```

| SW0 | AND H'01 の結果 | H'01 と比べると | Z | BNE | 行き先 |
|---|---|---|---|---|---|
| **ON**（押している） | H'00 | 異なる | **0** | 分岐する | **tentou（点灯）** |
| **OFF**（離している） | H'01 | 等しい | **1** | 分岐しない | 次の行（**消灯**） |

```mermaid
flowchart TD
    A["loop：PDR5 を読む"] --> B["AND H'01"]
    B --> C{"CMP H'01<br>等しい？"}
    C -->|"等しくない（Z＝0）<br>SW0 ON"| D["tentou：両 LED 点灯"]
    C -->|"等しい（Z＝1）<br>SW0 OFF"| E["両 LED 消灯"]
    D --> A
    E --> A
```

> **フォロー：「ON なら 0」をもう一度**
> SW は負論理なので、押すと bit0 ＝ 0、AND H'01 の結果は H'00 です。H'01 と比べると「等しくない」ので BNE で分岐します。「押したら分岐」なのに BNE（等しくない）を使うのは、比べる相手が「離しているときの値 H'01」だからです。`cmp.b #h'00,R0L` ＋ `beq tentou` と書いても同じ動きになります（asm02_sw04.asm はこちらの書き方です）。

---

## 11-3. プログラム実習：SW による LED 制御（asm02_sw02.asm）

> **配線図**：[付録 図 1](15_wiring_by_program.md#1-asm02_sw0104第1011章)

### ねらい

SW0 を押すと LED が 2 個とも点灯し、離すと消灯することを確認します。ソースの中で**入力・ビットマスク・条件分岐・出力**の箇所を確かめます。回路は asm02_sw01.asm と同じでかまいません（SW2 はつながっていても使いません）。ブレッドボードの配線は [第10章 10-10](10_switch_input.md#10-10-ブレッドボードで-sw-回路を組むeic-102b)、動かないときのテスターでの切り分けは [10-11](10_switch_input.md#10-11-テスターで確かめる) を参照してください。

### ソース（asm02_sw02.asm）

```asm
; asm02_sw02.asm
; 外付け SW1 個を使用する（ただし sw01 と同じ回路でよい）
; 使用端子：P50、P52
; 負論理接続
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'FFC0
PCR5     .equ    h'FFE8          ; PCR5 は PDR5 を設定するためのレジスタ
PDR5     .equ    h'FFD8          ; GPIO_5
PCR6     .equ    h'FFE9          ; PCR6 は PDR6 を設定するためのレジスタ
PDR6     .equ    h'FFD9          ; GPIO_6

_PowerON_Reset:
        mov.l    #h'FF80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：コンディションコードレジスタの設定
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:
        mov.b    #h'11,R0L       ; h'11 = b'00010001
        mov.b    R0L,@PCR6       ; PDR6-4,0bit を出力に設定
        mov.b    #h'C0,R0L       ; h'C0 = b'11000000
        mov.b    R0L,@PCR5       ; PDR5-5,4,3,2,1,0bit を入力に設定

loop:   mov.b    @PDR5,R0L       ; 負論理接続 SW（PDR5）の情報を R0L に格納
        and.b    #h'01,R0L       ; PDR5 の情報を h'01 でマスク処理する
        cmp.b    #h'01,R0L       ; h'01 と PDR5 を比較
        bne      tentou          ; SW が押されていたら tentou へジャンプ

        mov.b    #h'11,R0L       ; そうでなければ、
        mov.b    R0L,@PDR6       ;   両 LED を消灯
        bra      loop            ; 再度 SW の状態をチェック

tentou: mov.b    #h'00,R0L       ; SW が押されていたので、
        mov.b    R0L,@PDR6       ;   両 LED を点灯。
        bra      loop            ; 再度 SW の状態をチェック

        .end
```

### 実習の解答：入力・ビットマスク・条件分岐・出力の箇所

| 役割 | 行 | 説明 |
|---|---|---|
| **入力** | `loop: mov.b @PDR5,R0L` | SW の状態（PDR5）を R0L に読み込む |
| **ビットマスク** | `and.b #h'01,R0L` | bit0（SW0）だけを残し、ほかを 0 にする |
| **条件分岐** | `cmp.b #h'01,R0L` ／ `bne tentou` | H'01（離している）と比べ、違えば tentou へ |
| **出力（消灯）** | `mov.b #h'11,R0L` ／ `mov.b R0L,@PDR6` | 両 LED を消灯 |
| **出力（点灯）** | `tentou: mov.b #h'00,R0L` ／ `mov.b R0L,@PDR6` | 両 LED を点灯 |

### 実習の解答：SW の状態と LED

| 状態 | 通る道 | PDR6 | LED |
|---|---|---|---|
| SW0 OFF | 消灯処理 | H'11 | **両方消灯** |
| SW0 ON | tentou | H'00 | **両方点灯** |
| SW2 だけ ON | 消灯処理（SW2 はマスクで消える） | H'11 | 両方消灯 |
| 両方 ON | tentou | H'00 | 両方点灯 |

押している間は tentou → loop → tentou… とくり返すので点灯し続け、離した次の周回で消灯処理に移ります。

> **フォロー：分岐のあとに `bra loop` が 2 つある理由**
> 消灯処理の最後に `bra loop` がないと、そのまま下の tentou に進んで**必ず点灯してしまいます**。点灯処理と消灯処理がそれぞれ終わったら loop へ戻る、という形にしておくのが分岐の基本です。

---

## 11-4. 実習：2 個の SW で点灯・消灯（asm02_sw03.asm）

### ねらい

| 状態 | AND H'05 の結果 | 動き |
|---|---|---|
| SW0 のみ ON | **H'04** | 両方の内蔵 LED を**点灯** |
| SW2 のみ ON | **H'01** | 両方の内蔵 LED を**消灯** |
| 両方 OFF | H'05 | どちらの比較にも一致しない → **直前の状態を保持** |
| 両方 ON | H'00 | どちらの比較にも一致しない → **直前の状態を保持** |

配線は第10章の SW0・SW2 の配線例（[10-10](10_switch_input.md#10-10-ブレッドボードで-sw-回路を組むeic-102b)）のままで使えます。

### ソース（asm02_sw03.asm）

```asm
; asm02_sw03.asm
; 外付け SW2 個を使用する
; 使用端子：P50、P52
; 負論理接続
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'FFC0
PCR5     .equ    h'FFE8          ; PCR5 は PDR5 を設定するためのレジスタ
PDR5     .equ    h'FFD8          ; GPIO_5
PCR6     .equ    h'FFE9          ; PCR6 は PDR6 を設定するためのレジスタ
PDR6     .equ    h'FFD9          ; GPIO_6

_PowerON_Reset:
        mov.l    #h'FF80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：コンディションコードレジスタの設定
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:
        mov.b    #h'11,R0L       ; h'11 = b'00010001
        mov.b    R0L,@PCR6       ; PDR6-4,0bit を出力に設定
        mov.b    #h'C0,R0L       ; h'C0 = b'11000000
        mov.b    R0L,@PCR5       ; PDR5-5,4,3,2,1,0bit を入力に設定

loop:   mov.b    @PDR5,R0L       ; 負論理接続 SW（PDR5）の情報を R0L に格納
        and.b    #h'05,R0L       ; PDR5 の情報を h'05 でマスク処理する
        cmp.b    #h'04,R0L       ; h'04 と PDR5 を比較
        beq      tentou          ; PDR50 の SW が押されていたら tentou へジャンプ
        cmp.b    #h'01,R0L       ; h'01 と PDR5 を比較
        beq      syoutou         ; PDR52 の SW が押されていたら syoutou へジャンプ
        bra      loop            ; 再度 SW の状態をチェック

tentou: mov.b    #h'00,R0L       ; PDR50 の SW が押されていたので、
        mov.b    R0L,@PDR6       ;   両 LED を点灯。
        bra      loop            ; 再度 SW の状態をチェック

syoutou:
        mov.b    #h'11,R0L       ; PDR52 の SW が押されていたので、
        mov.b    R0L,@PDR6       ;   両 LED を消灯。
        bra      loop            ; 再度 SW の状態をチェック

        .end
```

### 動き

```mermaid
flowchart TD
    A["loop：PDR5 を読む"] --> B["AND H'05"]
    B --> C{"H'04 と等しい？<br>（SW0 のみ ON）"}
    C -->|"はい"| D["tentou：PDR6 ＝ H'00<br>両 LED 点灯"]
    C -->|"いいえ"| E{"H'01 と等しい？<br>（SW2 のみ ON）"}
    E -->|"はい"| F["syoutou：PDR6 ＝ H'11<br>両 LED 消灯"]
    E -->|"いいえ"| A
    D --> A
    F --> A
```

### 実習の解答（シミュレーションで確認）

| 操作 | PDR6 への書込み | LED |
|---|---|---|
| SW0 を押す | H'00 | **両方点灯**（離しても点灯のまま） |
| SW2 を押す | H'11 | **両方消灯**（離しても消灯のまま） |
| 何も押さない | **書き込まない** | 直前の状態のまま |
| 両方押す | **書き込まない** | 直前の状態のまま |

SW0 が「点灯ボタン」、SW2 が「消灯ボタン」として働きます。PDR6 は書き込まない限り値を保持するので、離したあとも状態が残ります。

> **フォロー：初期状態は決めていない**
> このソースは `_main` で LED の初期状態を書き込んでいません。電源投入直後に何も押さなければ、PDR6 の初期値がそのまま端子に出ます。H8 のポートデータレジスタはリセット直後 H'00 のことが多く、その場合は**最初から両方点灯**して見えます。実機で開始状態を観察してみてください（asm02_sw04.asm では `_main` で H'11 を書いて消灯から始めています）。

> **フォロー：CMP は R0L を変えないから 2 回比べられる**
> `cmp.b #h'04,R0L` のあと、R0L はマスク後の値のままです。だから続けて `cmp.b #h'01,R0L` で別の値と比べられます。もし比べる前に AND などで R0L を変えていたら、もう一度 PDR5 を読み直す必要があります。

> **フォロー：コメントの「PDR54」**
> 配布ソースのコメントでは 2 つ目の SW が「PDR54」と書かれていますが、マスク H'05 と比較値 H'01（bit2 ＝ 0）から、実際に判定しているのは **bit2 ＝ P52 ＝ SW2** です。使用端子の欄（P50、P52）とも一致するので、ここでは PDR52 として説明しています。

---

## 11-5. 発展実習：SW で点滅を開始・停止（asm02_sw04.asm）

### ねらい

- SW0 を押すと両 LED が**点滅を開始**する。SW0 を離しても点滅を続ける。
- 点灯・消灯の間に `timer` を呼ぶ（コメントでは各約 0.1 秒の待ち）。
- SW2 は点灯と消灯の待ち処理の**後に**判定する。押下を検出すると消灯して入力監視（loop）へ戻る。

### ソース（asm02_sw04.asm）

```asm
; asm02_sw04.asm
; 外付け SW2 個を使用する
; 使用端子：P50、P52
; 負論理接続
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init .equ    b'10000000
TCSRWD   .equ    h'FFC0
PCR5     .equ    h'FFE8          ; PCR5 は PDR5 を設定するためのレジスタ
PDR5     .equ    h'FFD8          ; GPIO_5
PCR6     .equ    h'FFE9          ; PCR6 は PDR6 を設定するためのレジスタ
PDR6     .equ    h'FFD9          ; GPIO_6

_PowerON_Reset:
        mov.l    #h'FF80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：コンディションコードレジスタの設定
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:
        mov.b    #h'11,R0L       ; h'11 = b'00010001
        mov.b    R0L,@PCR6       ; PDR6-4,0bit を出力に設定
        mov.b    #h'C0,R0L       ; h'C0 = b'11000000
        mov.b    R0L,@PCR5       ; PDR5-5,4,3,2,1,0bit を入力に設定
        mov.b    #h'11,R0L       ;
        mov.b    R0L,@PDR6       ; 両 LED を消灯。

loop:   mov.b    @PDR5,R0L       ; 負論理接続 SW（PDR5）の情報を R0L に格納
        and.b    #h'01,R0L       ; PDR5 の情報を h'01 でマスク処理する
        cmp.b    #h'00,R0L       ; h'00 と PDR5 を比較
        beq      tenmetu         ; PDR50 の SW が押されていたら tenmetu へジャンプ
        bra      loop            ; 再度 SW の状態をチェック

tenmetu:
        mov.b    #h'00,R0L       ; PDR50 の SW が押されていたので、
        mov.b    R0L,@PDR6       ;   両 LED を点灯。
        jsr      @timer          ; 0.1s 時間待ち
        mov.b    #h'11,R0L       ;
        mov.b    R0L,@PDR6       ;   両 LED を消灯。
        jsr      @timer          ; 0.1s 時間待ち

        mov.b    @PDR5,R0L
        and.b    #h'04,R0L       ; PDR5 の情報を h'04 でマスク処理する
        cmp.b    #h'00,R0L       ; h'00 と PDR5 を比較
        beq      syoutou         ; PDR52 の SW が押されていたら syoutou へジャンプ
        bra      tenmetu         ; 押されていなければ、点滅を継続

syoutou:
        mov.b    #h'11,R0L       ; PDR52 の SW が押されたので、
        mov.b    R0L,@PDR6       ;   両 LED を消灯。
        bra      loop            ; 再度 SW の状態をチェック

timer:  push.l   ER0             ; 10 ステート：1 回
        mov.l    #d'150000,ER0   ;  6 ステート：1 回
T1:     dec.l    #1,ER0          ;  2 ステート：繰返し
        nop                      ;  2 ステート：繰返し
        bne      T1              ;  4 ステート：繰返し
        pop.l    ER0             ; 10 ステート：1 回
        rts

        .end
```

![asm02_sw04 の流れ](images/h35_sw04_flow.svg)

### 動き

| 段階 | 処理 |
|---|---|
| 初期化 | PCR6 ＝ H'11、PCR5 ＝ H'C0 のあと、**PDR6 ＝ H'11 で両 LED 消灯**から始める |
| loop | PDR5 を読み、AND H'01。H'00（SW0 ON）なら tenmetu へ。そうでなければ loop をくり返す |
| tenmetu | 点灯 → timer（約 0.1 秒）→ 消灯 → timer（約 0.1 秒） |
| SW2 の判定 | PDR5 を読み、AND H'04。H'00（SW2 ON）なら syoutou へ。そうでなければ tenmetu へ戻って点滅を続ける |
| syoutou | 両 LED 消灯して loop へ（再び SW0 を待つ） |

### 実習の解答（シミュレーションで確認した PDR6 の書込み順）

| 操作 | PDR6 への書込み |
|---|---|
| 起動 | H'11（消灯） |
| SW0 を押す（すぐ離す） | H'00 → H'11 → H'00 → H'11 → …（離しても続く） |
| SW2 を押す | 消灯の待ちが終わったところで判定 → H'11（消灯）→ loop で SW0 待ち |

### timer の待ち時間

| 部分 | ステート数 |
|---|---|
| `push.l ER0` | 10（1 回） |
| `mov.l #d'150000,ER0` | 6（1 回） |
| `dec.l`・`nop`・`bne`（2 ＋ 2 ＋ 4 ＝ 8） | 8 × 150000 ＝ 1,200,000 |
| `pop.l ER0` | 10（1 回） |
| 合計（JSR・RTS を除く） | **1,200,026 ステート** |

12 MHz では 1 ステート ≒ 0.0833 µs なので、1,200,026 × 0.0833 µs ≒ **0.1 秒**。点灯 0.1 秒＋消灯 0.1 秒で、**約 0.2 秒周期**の点滅になります。

### 実習の解答：短い押下を見逃す理由

SW2 を読むのは「点灯 → 待ち → 消灯 → 待ち」のあと、**約 0.2 秒に 1 回だけ**です。読むのはほんの一瞬なので、待ちの最中に SW2 を押して読む前に離してしまうと、**その押下は検出されません**。SW2 は少し長め（0.2 秒以上）押し続けると確実に止まります。

> **フォロー：見逃しを減らすには**
> - 待ち時間を短くして、判定の回数を増やす（例：0.1 秒の待ちを 0.01 秒 × 10 回に分け、その都度 SW2 を見る）。
> - 消灯の後だけでなく、点灯の後にも SW2 を判定する。
> - 本格的には、タイマ割込みや入力の割込みを使ってスイッチの変化を捕まえる方法があります。

> **フォロー：`jsr @timer` と `bsr timer`**
> 第9章の想定ソースでは `bsr timer` を使いましたが、配布ソースは `jsr @timer` です。どちらもサブルーチンを呼んで戻り番地をスタックに積む点は同じです（第9章のフォロー参照）。

> **フォロー：SW0 を押したままにすると**
> syoutou で loop に戻ったとき SW0 がまだ押されていれば、すぐに tenmetu へ入って点滅が再開します。SW0 と SW2 を両方押し続けると「1 周点滅 → 消灯 → また点滅…」をくり返します。

---

## 確認問題

**問1** `cmp.b #h'04,R0L` を実行したあと、R0L の値は変わりますか。また、R0L ＝ H'04 のとき Z フラグはいくつですか。

<details><summary>解答</summary>

R0L は**変わりません**（CMP はフラグだけを変える）。R0L − H'04 ＝ 0 なので **Z ＝ 1** です。
</details>

**問2** asm02_sw02.asm で、SW0 を押しているとき `bne tentou` は分岐しますか。理由も答えてください。

<details><summary>解答</summary>

**分岐します。** 押すと bit0 ＝ 0 なので AND H'01 の結果は H'00。H'01 と比べると等しくないので Z ＝ 0 となり、BNE が分岐します。
</details>

**問3** asm02_sw02.asm の消灯処理の最後にある `bra loop` を消すと、どうなりますか。

<details><summary>解答</summary>

消灯処理のあと tentou に進んで点灯してしまいます。SW0 を離していても、消灯 → すぐ点灯をくり返すので、ほぼ**点灯しているように見えます**（第9章の高速点滅と同じ）。
</details>

**問4** asm02_sw03.asm で、両方の SW を離しているときと両方押しているとき、LED はどうなりますか。

<details><summary>解答</summary>

マスク後の値は H'05（両方 OFF）・H'00（両方 ON）で、H'04 にも H'01 にも一致しません。PDR6 に何も書かないので、**直前の状態を保持**します。
</details>

**問5** asm02_sw03.asm を、「SW2 のみ ON で点灯、SW0 のみ ON で消灯」に入れ替えるには、どこを書き換えますか。

<details><summary>解答</summary>

比較値を入れ替えます。`cmp.b #h'04,R0L` → `cmp.b #h'01,R0L`、`cmp.b #h'01,R0L` → `cmp.b #h'04,R0L`。（または tentou と syoutou の中で書く値 H'00・H'11 を入れ替えても同じ動きになります。）
</details>

**問6** asm02_sw04.asm の timer は約何秒の待ちですか。計算してください（JSR・RTS は除く、12 MHz）。

<details><summary>解答</summary>

10 ＋ 6 ＋ 8 × 150000 ＋ 10 ＝ 1,200,026 ステート。1,200,026 × 0.0833 µs ≒ **0.1 秒**です。
</details>

**問7** asm02_sw04.asm で、SW2 を一瞬だけ押しても点滅が止まらないことがあります。理由を答えてください。

<details><summary>解答</summary>

SW2 は点灯・消灯の待ち（合計約 0.2 秒）が終わったあとに 1 回だけ読むためです。待ちの間に押して離すと、読むタイミングに押されていないので検出されません。
</details>

**問8** asm02_sw04.asm の SW2 の判定で使うマスク値と比較値は何ですか。また、なぜその値になりますか。

<details><summary>解答</summary>

マスク **H'04**（0000 0100、bit2 ＝ P52 だけ残す）、比較値 **H'00**。SW2 を押すと bit2 ＝ 0 なので、マスク後が H'00 なら押されていると判定します。
</details>

**問9** 点滅の速さを約 2 倍遅く（約 0.4 秒周期）するには、asm02_sw04.asm のどこを変えればよいですか。

<details><summary>解答</summary>

timer の `mov.l #d'150000,ER0` を **`#d'300000`** にします（待ち 1 回が約 0.2 秒になる）。ただし SW2 を読む間隔も約 0.4 秒に延びるので、見逃しはさらに起きやすくなります。
</details>

---

[← 前の章：スイッチ入力と論理演算](10_switch_input.md) ｜ [目次](README.md) ｜ [次の章：外付け LED とシフト命令 →](12_led_shift.md)
