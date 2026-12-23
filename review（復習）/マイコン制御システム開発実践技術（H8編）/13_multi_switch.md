# 第13章　複数のスイッチで LED を制御する

[← 前の章：外付け LED とシフト命令](12_led_shift.md) ｜ [目次](README.md) ｜ [次の章：割込み処理 →](14_interrupt.md)

〜 2 個・3 個・8 個の SW を読み、LED の移動方向や点灯パターンを切り替える 〜

---

> **この章のソースについて**
> asm04_sw01・asm04_sw01ex・asm04_sw02・asm04_sw03・ask_asm04_sw03・asm04_sw04 は、配布されたソースの全文に合わせています。ただし **asm04_sw02・asm04_sw03 は、PAT の最後の `bra loop` を `jmp @loop` に直しています**（配布ソースのままだと分岐が loop まで届かず、アセンブルでエラーになるため。13-8 のフォロー参照）。動作は簡易シミュレータで確認しました（HEW でのビルドは未確認）。各節の「実習の解答」は、ワークシートの空欄を順に埋めたものです。

| ソース | SW | 内容 |
|---|---|---|
| asm04_sw01 | SW0・SW2 | SW0 で右方向、SW2 で左方向へ 1 秒ごとに順次点灯 |
| asm04_sw01ex | SW0・SW1・SW2 | asm04_sw01 に **SW1 で全消灯**を追加 |
| asm04_sw02 | SW0〜SW7 | PDR5・PDR6 を**別々に**判定し、隣り合う 2 灯を点灯（SW7 は消灯） |
| asm04_sw03 | SW0〜SW7 | **SW_SCAN** で 8 bit にまとめてから判定（点灯は asm04_sw02 と同じ） |
| ask_asm04_sw03 | SW0〜SW7 | SW_SCAN の中身が空欄の穴埋め用（解答例 ask_asm04_sw03_answer もあり） |
| asm04_sw04 | SW0〜SW7 | 同じ回路で **8 種類の点灯パターン**を切り替える |
| test_sw8_monitor | SW0〜SW7 | 確認用：SWn を押すと LEDn が点く（入力の切り分け用） |
| asm04_sw02〜04_fix2 | SW0〜SW3 | SW4〜SW7 の端子がモータ制御と競合して使えない環境向けの修正版（13-12） |

## 13-1. 複数 SW の信号割当て

| 演習用名称 | CPU 側信号 | CPU 基板 CN5 | ビット |
|---|---|---|---|
| SW0 | P50 | 16 ピン | PDR5 の bit0 |
| SW1 | P51 | 15 ピン | PDR5 の bit1 |
| SW2 | P52 | 14 ピン | PDR5 の bit2 |
| SW3 | P53 | 13 ピン | PDR5 の bit3 |
| SW4 | P54 | 12 ピン | PDR5 の bit4 |
| SW5 | P55 | 11 ピン | PDR5 の bit5 |
| SW6 | **P66** | **8 ピン** | **PDR6 の bit6** |
| SW7 | **P67** | **7 ピン** | **PDR6 の bit7** |

- SW はすべて負論理入力（押すと 0）です。
- **使う SW の数による割当て**：SW を **2 個**使う場合は **SW0・SW2**、**3 個**使う場合は **SW0・SW1・SW2** を使います。

| 使う SW の数 | 使う SW | 信号 | CN5 のピン | 使う実習 |
|---|---|---|---|---|
| 2 個 | SW0・SW2 | P50・P52 | 16・14 | asm04_sw01（方向切替え）、第10・11章の asm02_sw01〜04 |
| 3 個 | SW0・SW1・SW2 | P50・P51・P52 | 16・15・14 | asm04_sw01ex（SW0 で右方向、SW2 で左方向、SW1 で全消灯） |
| 8 個 | SW0〜SW7 | P50〜P55・P66・P67 | 16〜11・8・7 | asm04_sw02〜04 |

> **フォロー：2 個・3 個のときに SW0〜SW2 を使う理由**
> SW0〜SW2（P50〜P52）は CN5 の 16・15・14 番で隣り合っていて、第10章で配線した SW0・SW2 に SW1（15 番）を足すだけで 3 個になります。また、P54・P55 は拡張基板のモータ制御にも使われるので、少ない数で足りる実習では避けておくと安全です。
- **P54・P55・P66・P67 は拡張基板のモータ制御にも使われます**。接続点、競合、プルアップを事前に確認します。

![8 個の SW の配線（CN5）](images/h53_sw8_wiring.svg)

> **フォロー：SW6・SW7 がポート 6 にある理由**
> どのソースも PCR5 を **C0H（1100 0000）** にして、P56・P57 を**出力**、P50〜P55 を入力にしています。P56・P57 は H の出力電圧が低く（3.3 V 時 1.3 V 以上しか保証されない）、内蔵プルアップもない特殊な端子です（第10章の DC 特性）。そのため SW6・SW7 はポート 6 の P66・P67 に割り当てられています。この結果、8 個の SW は **PDR5 と PDR6 の 2 つのポート**に分かれるので、判定も 2 回に分けるか（asm04_sw02）、1 バイトにまとめる（asm04_sw03 の SW_SCAN）必要があります。

> **フォロー：プルアップと PCR6**
> 8 個とも第10章と同じく **4.7 kΩ** で上の＋レールへプルアップし、SW の反対側を下の −レール（GND）へつなぎます。ポート 6 にはプルアップ MOS がないので、SW6・SW7 の外付け抵抗は必須です。asm04_sw02〜04 は PCR6 を **0001 0001（11H）** にして、P60・P64（内蔵 LED）を出力、P66・P67（SW6・SW7）を入力にしています。

> **フォロー：LED と SW を同じボードに組むとき**
> この章の実習は、第12章の外付け LED 8 灯（CN10）と、この章の SW（CN5）を同時に使います。EIC-102B は 63 列あるので、例えば左半分に SW（4 列 × 8 個）、右半分に LED（3 列 × 8 個）を並べると収まります。電源は上の＋レール（25 番）、GND は下の −レール（26 番）で共通です。

---

## 13-2. asm04_sw01 ①：SW の入力端子と負論理

> **配線図**：[付録 図 4](15_wiring_by_program.md#4-asm04_sw01第13章)

asm04_sw01 は、**SW0 で右方向、SW2 で左方向**へ 8 灯を 1 秒ごとに順次点灯させます。まずワークシートに沿って、使う端子と判定の値を確かめます。

### 実習の解答 1：出力と入力（PCR5 ＝ C0H）

PCR1 ＝ FFH・PCR7 ＝ 01H は第12章の 8 灯と同じ設定です。PCR5 の C0H を 2 進数にすると次のとおりです（1 ＝ 出力、0 ＝ 入力）。

| bit | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
|---|---|---|---|---|---|---|---|---|
| 値 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| 方向 | **出力** | **出力** | 入力 | 入力 | 入力 | 入力 | 入力 | 入力 |

loop の先頭の `mov.b @PDR5,R0L` で、入力にした P50〜P55 の状態を読み込みます。

### 実習の解答 2：使う入力端子（AND 05H）

05H ＝ 0000 0101 の 1 は、右端から数えて **bit0** と **bit2** です。ポート 5 ＋ bit 番号なので、使う端子は **P50** と **P52** です。

### 実習の解答 3：負論理と判定

押すと 0、離すと 1 です。AND 05H の後の値を、`cmp.b #h'04` と `cmp.b #h'01` に照らします。

| SW0 | SW2 | bit2 | bit0 | AND 後 | 分岐 |
|---|---|---|---|---|---|
| 離す | 離す | 1 | 1 | **05H** | どちらとも一致しない → `bra loop`（待ち続ける） |
| 押す | 離す | 1 | 0 | **04H** | **right**（右シフト） |
| 離す | 押す | 0 | 1 | **01H** | **left**（左シフト） |
| 押す | 押す | 0 | 0 | **00H** | どちらとも一致しない → `bra loop` |

![AND 05H で SW0・SW2 だけを残す](images/h33_mask05.svg)

### 実習の解答 4：割当て表で端子番号

| SW | 0 | 2 |
|---|---|---|
| 信号 | **P50** | **P52** |
| CN5 | **16** | **14** |

第10章（テキスト③）の SW0・SW2 と同じ 2 端子です。

> **フォロー：AND と CMP・BEQ**
> AND は、マスクが 1 の bit を残し、0 の bit を 0 にします。例えば 1000 1110 AND 0000 0001 ＝ 0000 0000 です。CMP は 2 つの値が一致するかを調べ（引き算の結果で Z フラグを決める）、BEQ は一致したとき（Z ＝ 1）だけ指定先へ進みます。

---

## 13-3. asm04_sw01 ②：DC 特性と 2 個の SW の配線

### 実習の解答 5：入力が High・Low になる条件（表 21.2 の P50〜P57、Vcc ＝ 3.3 V）

3.3 V は「4.0〜5.5 V」の範囲外なので、「**指定なし**」の行を読みます。

| 項目 | 読む行 | 計算 |
|---|---|---|
| High の条件 | 21-4 VIH の Min ＝ Vcc × 0.8 | 3.3 × **0.8** ＝ **2.64** V 以上 |
| Low の条件 | 21-5 VIL の Max ＝ Vcc × 0.2 | 3.3 × **0.2** ＝ **0.66** V 以下 |
| リーク電流 | 21-7 \|IIL\| の Max | **1.0** μA（VIN ＝ 0.5〜（Vcc − 0.5）V で測定） |

| 電圧の範囲 | マイコンの認識 | SW の状態 |
|---|---|---|
| **2.64** V〜3.3 V | High（1） | 離す |
| **0.66** V と **2.64** V の間 | 判定保証なし | この範囲を避ける |
| 0〜**0.66** V | Low（0） | 押す |

![VIH と VIL](images/h48_vih_vil.svg)

### 実習の解答 6：プルアップ抵抗を計算する（4.7 kΩ）

| 状態 | 計算 | 判定 |
|---|---|---|
| 離す（概算） | リーク電流 1.0 μA ＝ 0.000001 A。4,700 × **0.000001** ＝ **0.0047** V。3.3 − **0.0047** ＝ **3.2953** V | 3.2953 V ≧ VIH の Min 2.64 V → 確実に High |
| 押す | 入力はほぼ 0 V（VIL の Max 0.66 V 以下）。3.3 ÷ 4,700 × 1000 ＝ **0.70** mA | 確実に Low。電流は約 0.7 mA と小さい |

> **フォロー：抵抗値は DC 特性だけでは決まらない**
> 上の計算は「この抵抗で条件を満たすか」を確かめる概算です。大きすぎるとリーク電流やノイズで H が下がりやすく、小さすぎると押したときの電流が増えます。実機では電源、既存のプルアップ、ノイズ、接点抵抗も確認し、テスターで実測します（第10章 10-5）。

### 実習の解答 7：回路を作る

CPU 基板の CN5-25（+3.3 V）を上の＋レールへ、CN5-26（GND）を下の −レールへつなぎます。

| 同じ導通列に挿す 3 本 | 別の側の接続先 |
|---|---|
| 抵抗の片脚・SW の片脚・入力線（●） | 抵抗の反対側 → +3.3 V、SW の反対側 → GND |
| 入力線の反対側 | CN5-**16**（SW0）、CN5-**14**（SW2） |

- タクト SW の 4 脚には常時導通する組があります。**押したときだけ導通する 2 端子**を使います（第10章 10-3）。
- 入力線を抵抗より電源側、SW より GND 側へ挿さないこと（● は抵抗と SW の間）。
- SW 1 個ごとに抵抗 1 本と接点 ● を独立させます。2 つの SW で抵抗を共用しません。
- 8 灯の CN10 配線は第12章のまま残します。

![SW の配線（ブレッドボード）](images/h38_bb_sw_wiring.svg)

### 実習の解答 8：動作確認（点灯方向の予想）

| 部分 | 初期値／シフト | 予想 |
|---|---|---|
| right（初期値 1000 0000 → `shlr.b`） | LED7 から 1 の位置が右へ | LED7 → LED6 → … → LED0 の向き（**右方向**） |
| left（初期値 0000 0001 → `shll.b`） | LED0 から 1 の位置が左へ | LED0 → LED1 → … → LED7 の向き（**左方向**） |

SW を押して離した後、もう一方の SW を**長め（1 秒以上）**に押すと方向が切り替わります。理由は次の節で説明します。

---

## 13-4. asm04_sw01 のソースと動作

### asm04_sw01.asm

同じファイルが [src/asm04_sw01.asm](src/asm04_sw01.asm) にあります。

```asm
; asm04_sw01.asm
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init  .equ   b'10000000
TCSRWD    .equ   h'FFC0
PCR1      .equ   H'FFE4          ; PCR1 は PDR1 を設定するためのレジスタ
PDR1      .equ   H'FFD4          ; GPIO_1
PCR5      .equ   h'FFE8          ; PCR5 は PDR5 を設定するためのレジスタ
PDR5      .equ   h'FFD8          ; GPIO_5
PCR7      .equ   H'FFEA          ; PCR7 は PDR7 を設定するためのレジスタ
PDR7      .equ   H'FFDA          ; GPIO_7

LED8_DATA .equ   H'FB80
; FB80〜FF7F 番地の 1kB 分はユーザ用の RAM エリア。
; そこに LED8_DATA という 8bit の領域を確保した。

_PowerON_Reset:
        mov.l    #h'FF80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：コントロールコードレジスタの設定
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:  mov.b    #h'ff,R0L       ; PDR1 を全て出力に設定
        mov.b    R0L,@PCR1       ; PDR1-4567 に LED を負論理接続
        mov.b    #h'01,R0L       ; PDR7 の 0 ビット目のみ出力
        mov.b    R0L,@PCR7       ; PDR70 に LED を負論理接続
        mov.b    #h'C0,R0L       ; h'C0 = b'11000000
        mov.b    R0L,@PCR5       ; PDR5-5,4,3,2,1,0bit を入力に設定

        mov.b    #h'00,R0L       ; LED の初期状態を決める
        mov.b    R0L,@LED8_DATA  ;   全 LED を消灯
        jsr      @LED8_ON        ; LED8_ON への LED 点灯データは正論理

loop:   mov.b    @PDR5,R0L       ; 負論理接続 SW（PDR5）の情報を R0L に格納
        and.b    #h'05,R0L       ; PDR5 の情報を h'05 でマスク処理する
        cmp.b    #h'04,R0L       ; h'04 と PDR5 を比較
        beq      right           ; PDR50 の SW が押されていたら right（右シフト）へジャンプ
        cmp.b    #h'01,R0L       ; h'01 と PDR5 を比較
        beq      left            ; PDR52 の SW が押されていたら left（左シフト）へジャンプ
        bra      loop            ; 再度 SW の状態をチェック

right:  mov.b    #b'10000000,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
r_loop: jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        mov.b    @PDR5,R0L       ; 負論理接続 SW（PDR5）の情報を R0L に格納
        and.b    #h'05,R0L       ; PDR5 の情報を h'05 でマスク処理する
        cmp.b    #h'01,R0L       ; h'01 と PDR5 を比較
        beq      loop            ; PDR52 の SW が押されていたら loop へジャンプ
        mov.b    @LED8_DATA,R0L
        shlr.b   R0L             ; R0L のデータを右へ 1bit シフト
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'00,R0L       ; h'00 と R0L を比較（右端にたどり着いたか？）
        bne      r_loop          ;   等しくなければ r_loop へジャンプ
        bra      right           ; 再度 LED の点灯データをセット

left:   mov.b    #b'00000001,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
l_loop: jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        mov.b    @PDR5,R0L       ; 負論理接続 SW（PDR5）の情報を R0L に格納
        and.b    #h'05,R0L       ; PDR5 の情報を h'05 でマスク処理する
        cmp.b    #h'04,R0L       ; h'04 と R0L を比較
        beq      loop            ; PDR50 の SW が押されていたら loop へジャンプ
        mov.b    @LED8_DATA,R0L
        shll.b   R0L             ; R0L のデータを左へ 1bit シフト
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'00,R0L       ; h'00 と R0L を比較（左端にたどり着いたか？）
        bne      l_loop          ;   等しくなければ l_loop へジャンプ
        bra      left           ; 再度 LED の点灯データをセット

LED8_ON:
        push.l   ER0             ; 本来、定型で全レジスタの値をスタックに退避させる。
        push.l   ER1
        push.l   ER2
        push.l   ER3
        push.l   ER4
        push.l   ER5
        push.l   ER6

        mov.b    @LED8_DATA,R0L  ; 出力したい 8 ビットデータを LED8_DATA（FB80 番地）にセット
        not.b    R0L             ; データを反転して、負論理用の点灯データにする。
        mov.b    R0L,@PDR1       ; まず PDR1 に出力（PDR10,11,12,14,15,16,17）
        shlr.b   R0L             ; PDR13 がないので、3 ビット目のデータを PDR70 に出力する。
        shlr.b   R0L             ; PDR13 に出力したかった R0L のデータを右に 3 回シフト
        shlr.b   R0L             ; 出力したい 3 ビット目のデータが 0 ビット目に移動したので、
        mov.b    R0L,@PDR7       ; R0L のデータを PDR7 へ出力。0 ビット目だけが反映される。

        pop.l    ER6             ; 退避させたデータの復帰。
        pop.l    ER5             ; LIFO なので、処理順序に気を付ける。
        pop.l    ER4             ; ER7 はスタックエリアなので触らない。
        pop.l    ER3
        pop.l    ER2
        pop.l    ER1
        pop.l    ER0
        rts

timer1s:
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

        .end
;
; ボード上で PDR74 が NMI に接続されているので、PDR74 を出力に設定すると、
; その瞬間に PDR74 に出力が得られ、その信号で NMI がかかってしまう。
; よって、PDR74 は入力に設定する必要がある。（設定値 1:出力／0:入力）
;
; PDR1 と PDR7 を使って 8 ビット出力をする
;
; レジスタ  □□□□■□□□
;           PPPPPPPP
;           DDDDDDDD
;           RRRRRRRR
;           11117111
;           76540210
;
; LED       ○○○○○○○○
;           76543210
```

| ラベル・命令 | 説明 |
|---|---|
| `_main` | PCR1 ＝ FFH・PCR7 ＝ 01H で 8 灯を出力、PCR5 ＝ C0H で P50〜P55 を入力。LED8_DATA ＝ 00H で全消灯から始める |
| `loop` | PDR5 を読み AND 05H。04H なら right、01H なら left、それ以外はくり返す |
| `right` ／ `left` | 初期値（80H ／ 01H）を LED8_DATA に入れる |
| `r_loop` ／ `l_loop` | 表示 → **1 秒待ち（timer1s）** → 反対側の SW を確認 → 1 bit シフト。00H になったら初期値からやり直す |
| `beq loop` | 反対側の SW が押されていたら loop へ戻り、loop が改めて方向を選ぶ |
| `LED8_ON` | LED8_DATA を NOT して PDR1 へ、3 回右シフトして PDR7（P70 ＝ LED3）へ出力（第12章と同じ） |
| `timer1s` ／ `timer` | 0.1 秒の timer を 10 回 ＝ 約 1 秒（第12章と同じ） |

```mermaid
flowchart TD
    A["loop：PDR5 AND 05H"] -->|"04H（SW0 のみ）"| R["right：LED8_DATA ← 80H"]
    A -->|"01H（SW2 のみ）"| L["left：LED8_DATA ← 01H"]
    A -->|"05H・00H"| A
    R --> RL["r_loop：表示 → 1 秒待ち"]
    RL --> RC{"AND 05H ＝ 01H？<br>（SW2 のみ ON）"}
    RC -->|"はい"| A
    RC -->|"いいえ"| RS["SHLR → 00H なら right へ"]
    RS --> RL
    L --> LL["l_loop：表示 → 1 秒待ち"]
    LL --> LC{"AND 05H ＝ 04H？<br>（SW0 のみ ON）"}
    LC -->|"はい"| A
    LC -->|"いいえ"| LS["SHLL → 00H なら left へ"]
    LS --> LL
```

> **フォロー：この流れ図の読み方（ソースとの対応）**
> - ひし形（◇）は判定で、ソースの `cmp.b` ＋ `beq` に当たります。
> - r_loop の中で SW2 を見つけても、直接 left へは行かず **loop へ戻ります**（`beq loop`）。loop でもう一度 PDR5 を読み、SW2 がまだ押されていれば left へ進みます。押した SW を loop が改めて判定する作りです。
> - 「00H なら right へ」は、`cmp.b #h'00,R0L` ／ `bne r_loop` ／ `bra right` の部分です。

### 実習の解答：動作（シミュレーションで確認）

| 操作 | LED8_DATA の変化（1 秒ごと） |
|---|---|
| 起動 | 00（全消灯）のまま SW を待つ |
| SW0 を押す | 80 → 40 → 20 → 10 → 08 → 04 → 02 → 01 → 80 …（右方向、離しても続く） |
| 右方向の途中（例：10 の表示中）で SW2 を長めに押す | 10 → 01 → 02 → 04 → … → 80 → 01 …（その場から左方向へ） |
| SW0 と SW2 を同時に押す | AND 05H ＝ 00H で一致せず、loop で待つ |

> **フォロー：右端で 00 が表示されない理由**
> 01 を右へシフトすると 00 になりますが、`cmp.b #h'00,R0L` で 00 を見つけると `bra right` で 80 を入れ直すので、00 は表示されません（LED8_DATA に一瞬 00 が入るだけ）。

> **フォロー：「待ち処理の後に」確認する意味**
> r_loop・l_loop で SW を見るのは、表示と約 1 秒の待ちが終わった後の 1 回だけです。待ちの最中に反対側の SW を押してすぐ離すと見逃します（第11章 asm02_sw04 と同じ）。方向を変えたいときは、1 秒以上押し続けます。

> **フォロー：同じ方向の SW を押し続けたら**
> r_loop で確認するのは「反対側（SW2）」だけなので、SW0 を押し続けても何も変わりません。

---

## 13-5. asm04_sw01ex：消灯用 SW を 1 個追加

> **配線図**：[付録 図 5](15_wiring_by_program.md#5-asm04_sw01ex第13章)

asm04_sw01ex は、**SW0 で右方向、SW2 で左方向、SW1 で全消灯**します。asm04_sw01 との違いは、マスクが **07H** になったことと、消灯処理 `off` が加わったことです。

### 実習の解答 1：使用端子・方向

- PCR5 は asm04_sw01 と同じ **C0H**（P50〜P55 が入力）。PCR1 ＝ FFH・PCR7 ＝ 01H と LED8_ON の出力先（PDR1・PDR7）も同じです。
- マスク 07H ＝ 0000 **0111**。05H（0000 0101）と比べて **bit1** が加わりました。信号は **P51**（SW1）です。

### 実習の解答 2：正負論理（押した bit だけ 0）

| 単独押下 | bit2 | bit1 | bit0 | 値・分岐 |
|---|---|---|---|---|
| SW0 | 1 | 1 | **0** | **06H** → right（`cmp.b #h'06`） |
| SW2 | **0** | 1 | 1 | **03H** → left（`cmp.b #h'03`） |
| SW1 | 1 | **0** | 1 | **05H** → off（`cmp.b #h'05`） |

off では LED8_DATA に **00H** を書いて LED8_ON を呼びます。LED8_ON の NOT で **FFH** になり、PDR1 の全 bit と PDR7 の bit0 が 1（H）になるので、負論理の LED は**全部消灯**します。

### 実習の解答 3：追加端子（P51）の DC 特性と配線

今回使う SW1 は、ブレッドボード上の外付けスイッチです。基板内蔵の SW1（P74）は使いません。

| 項目 | 答え |
|---|---|
| High の条件 | 3.3 × **0.8** ＝ **2.64** V 以上 |
| Low の条件 | 3.3 × **0.2** ＝ **0.66** V 以下 |
| リーク電流 | **1.0** μA |
| 押下電流（4.7 kΩ） | 3.3 ÷ 4700 × 1000 ＝ **0.70** mA |
| 離したときの電圧 | 3.3 − 4700 × 0.000001 ＝ **3.2953** V |
| 追加 SW の CN5 番号 | SW1（P51）＝ CN5-**15** |

P51 も P50〜P57 のまとまりなので、SW0・SW2 と同じ値です。前ページの接点 ● の回路（4.7 kΩ ＋ SW）をもう 1 組作り、● を CN5-15 へつなぎます。

> **フォロー：基板内蔵の SW1 と混同しない**
> CPU 基板にも「SW1」と印刷されたスイッチがあり、P74 につながっています。P74 は NMI（ノンマスカブル割込み）の端子でもあり、この実習では使いません。ここでの SW1 は「演習用名称」の SW1（P51）です。

### asm04_sw01ex.asm

同じファイルが [src/asm04_sw01ex.asm](src/asm04_sw01ex.asm) にあります。

```asm
; asm04_sw01ex.asm
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init  .equ   b'10000000
TCSRWD    .equ   h'FFC0
PCR1      .equ   H'FFE4          ; PCR1 は PDR1 を設定するためのレジスタ
PDR1      .equ   H'FFD4          ; GPIO_1
PCR5      .equ   h'FFE8          ; PCR5 は PDR5 を設定するためのレジスタ
PDR5      .equ   h'FFD8          ; GPIO_5
PCR7      .equ   H'FFEA          ; PCR7 は PDR7 を設定するためのレジスタ
PDR7      .equ   H'FFDA          ; GPIO_7

LED8_DATA .equ   H'FB80
; FB80〜FF7F 番地の 1kB 分はユーザ用の RAM エリア。
; そこに LED8_DATA という 8bit の領域を確保した。

_PowerON_Reset:
        mov.l    #h'FF80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：コントロールコードレジスタの設定
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:  mov.b    #h'ff,R0L       ; PDR1 を全て出力に設定
        mov.b    R0L,@PCR1       ; PDR1-4567 に LED を負論理接続
        mov.b    #h'01,R0L       ; PDR7 の 0 ビット目のみ出力
        mov.b    R0L,@PCR7       ; PDR70 に LED を負論理接続
        mov.b    #h'C0,R0L       ; h'C0 = b'11000000
        mov.b    R0L,@PCR5       ; PDR5-5,4,3,2,1,0bit を入力に設定

        mov.b    #h'00,R0L       ; LED の初期状態を決める
        mov.b    R0L,@LED8_DATA  ;   全 LED を消灯
        jsr      @LED8_ON        ; LED8_ON への LED 点灯データは正論理

loop:   mov.b    @PDR5,R0L       ; 負論理接続 SW（PDR5）の情報を R0L に格納
        and.b    #h'07,R0L       ; PDR5 の情報を h'07 でマスク処理する
        cmp.b    #h'06,R0L       ; h'06 と PDR5 を比較
        beq      right           ; PDR50 の SW が押されていたら right（右シフト）へジャンプ
        cmp.b    #h'03,R0L       ; h'03 と PDR5 を比較
        beq      left            ; PDR52 の SW が押されていたら left（左シフト）へジャンプ
        cmp.b    #h'05,R0L       ; h'05 と PDR5 を比較
        beq      off             ; PDR51 の SW が押されていたら off（消灯）へジャンプ
        bra      loop            ; 再度 SW の状態をチェック

right:  mov.b    #b'10000000,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
r_loop: jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        mov.b    @PDR5,R0L       ; 負論理接続 SW（PDR5）の情報を R0L に格納
        and.b    #h'06,R0L       ; PDR50 以外の SW を評価
        cmp.b    #h'06,R0L       ; 右シフト以外の SW が押されていたら、
        bne      loop            ; loop へジャンプ（bne：等しくなければジャンプ）
        mov.b    @LED8_DATA,R0L
        shlr.b   R0L             ; R0L のデータを右へ 1bit シフト
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'00,R0L       ; h'00 と R0L を比較（右端にたどり着いたか？）
        bne      r_loop          ;   等しくなければ r_loop へジャンプ
        bra      right           ; 再度 LED の点灯データをセット

left:   mov.b    #b'00000001,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
l_loop: jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        mov.b    @PDR5,R0L       ; 負論理接続 SW（PDR5）の情報を R0L に格納
        and.b    #h'03,R0L       ; PDR52 以外の SW を評価
        cmp.b    #h'03,R0L       ; 左シフト以外の SW が押されていたら、
        bne      loop            ; loop へジャンプ（bne：等しくなければジャンプ）
        mov.b    @LED8_DATA,R0L
        shll.b   R0L             ; R0L のデータを左へ 1bit シフト
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'00,R0L       ; h'00 と R0L を比較（左端にたどり着いたか？）
        bne      l_loop          ;   等しくなければ l_loop へジャンプ
        bra      left           ; 再度 LED の点灯データをセット

off:    mov.b    #b'00000000,R0L ; 消灯データ
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON        ; 消灯処理
        bra      loop            ; 消灯処理が済んだら、スイッチ監視ループへ

LED8_ON:
        push.l   ER0             ; 本来、定型で全レジスタの値をスタックに退避させる。
        push.l   ER1
        push.l   ER2
        push.l   ER3
        push.l   ER4
        push.l   ER5
        push.l   ER6

        mov.b    @LED8_DATA,R0L  ; 出力したい 8 ビットデータを LED8_DATA（FB80 番地）にセット
        not.b    R0L             ; データを反転して、負論理用の点灯データにする。
        mov.b    R0L,@PDR1       ; まず PDR1 に出力（PDR10,11,12,14,15,16,17）
        shlr.b   R0L             ; PDR13 がないので、3 ビット目のデータを PDR70 に出力する。
        shlr.b   R0L             ; PDR13 に出力したかった R0L のデータを右に 3 回シフト
        shlr.b   R0L             ; 出力したい 3 ビット目のデータが 0 ビット目に移動したので、
        mov.b    R0L,@PDR7       ; R0L のデータを PDR7 へ出力。0 ビット目だけが反映される。

        pop.l    ER6             ; 退避させたデータの復帰。
        pop.l    ER5             ; LIFO なので、処理順序に気を付ける。
        pop.l    ER4             ; ER7 はスタックエリアなので触らない。
        pop.l    ER3
        pop.l    ER2
        pop.l    ER1
        pop.l    ER0
        rts

timer1s:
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

        .end
;
; ボード上で PDR74 が NMI に接続されているので、PDR74 を出力に設定すると、
; その瞬間に PDR74 に出力が得られ、その信号で NMI がかかってしまう。
; よって、PDR74 は入力に設定する必要がある。（設定値 1:出力／0:入力）
;
; PDR1 と PDR7 を使って 8 ビット出力をする
;
; レジスタ  □□□□■□□□
;           PPPPPPPP
;           DDDDDDDD
;           RRRRRRRR
;           11117111
;           76540210
;
; LED       ○○○○○○○○
;           76543210
```

| 部分 | asm04_sw01 との違い |
|---|---|
| `loop` | マスク 07H で 3 個の SW を見る。06H → right、03H → left、05H → off |
| `r_loop` | `and.b #h'06` で **SW0 以外（SW1・SW2）** を残し、06H でなければ（どちらかが押されていたら）`bne loop` |
| `l_loop` | `and.b #h'03` で **SW2 以外（SW0・SW1）** を残し、03H でなければ `bne loop` |
| `off` | LED8_DATA ＝ 00H → LED8_ON → **`bra loop`**（無条件で監視ループへ戻る） |

### 実習の解答 4：動作の確認（シミュレーションで確認）

| 操作 | LED8_DATA の変化（1 秒ごと） |
|---|---|
| SW0 を押す | 80 → 40 → 20 → … → 01 → 80 …（右方向） |
| 右方向の途中で SW1 を長めに押す | **00（全消灯）**。離しても消灯のまま loop で待つ |
| その後 SW0 または SW2 を押す | 右方向（80 から）または左方向（01 から）の順次点灯が再開 |

> **フォロー：r_loop の中の BNE loop**
> r_loop では「SW0 以外の SW（bit1・bit2）がすべて離れている ＝ 06H」のときだけ点灯を続け、**06H でなければ**（SW1 か SW2 が押されていれば）`bne loop` で loop へ戻ります。loop で改めて 05H（SW1）なら off、03H（SW2）なら left を選びます。asm04_sw01 の `beq loop`（反対側の SW と一致したら戻る）と、条件の向きが逆になっている点に注意します。

> **フォロー：消灯の後は BRA で戻る**
> off の最後は**無条件分岐 `bra loop`** なので、必ず監視ループへ戻ります。条件分岐（BEQ・BNE）で戻るのは、r_loop・l_loop の途中で「条件が成り立ったときだけ」です。「必ず戻る」ところに条件分岐を使うと、直前の命令のフラグしだいで戻らないことがあります。

---

## 13-6. 2 つのポートを 1 バイトの SW データにまとめる（SW_SCAN）

8 個の SW は PDR5（SW0〜SW5）と PDR6（SW6・SW7）に分かれています。asm04_sw03・04 では、サブルーチン **SW_SCAN** で 1 バイトにまとめてから判定します。

```
        mov.b    @PDR5,R0L
        and.b    #b'00111111,R0L
        mov.b    @PDR6,R0H
        and.b    #b'11000000,R0H
        or.b     R0H,R0L
        not.b    R0L
        mov.b    R0L,@SW8_DATA
```

| 行 | 説明 |
|---|---|
| `mov.b @PDR5,R0L` ／ `and.b #b'00111111,R0L` | PDR5 から **bit0〜5** を残す（SW0〜SW5） |
| `mov.b @PDR6,R0H` ／ `and.b #b'11000000,R0H` | PDR6 から **bit6・7** を残す（SW6・SW7） |
| `or.b R0H,R0L` ／ `not.b R0L` | **OR で 1 バイトへ結合**し、**NOT で ON ＝ 1（正論理）に変換** |
| `mov.b R0L,@SW8_DATA` | **SW8_DATA（FB81H）へ保存**し、比較処理で使う |

![SW_SCAN：2 つのポートを 1 バイトにまとめる](images/h54_sw_scan.svg)

> **フォロー：マスクが「3FH」と「C0H」で重ならない理由**
> 3F ＝ 0011 1111、C0 ＝ 1100 0000 は、ちょうど 8 ビットを分け合っています。それぞれ自分の担当以外を 0 にしてから OR するので、PDR5 の bit6・7（出力にした P56・P57）や PDR6 の bit0〜5（内蔵 LED など）の値が混ざりません。

> **フォロー：NOT で正論理にすると何がうれしいか**
> 負論理のままだと「SW3 だけ押した」は F7H、「SW0 だけ」は FEH と、1 の中に 0 が 1 つある形になります。NOT すると 08H・01H のように**押した SW の bit だけが 1** になり、「何も押していない ＝ 00H」も簡単に判定できます。

---

## 13-7. asm04_sw02 ①：SW を 8 個に増やす

> **配線図**：[付録 図 6](15_wiring_by_program.md#6-asm04_sw020304第13章)

asm04_sw02 は、PDR5 と PDR6 を**別々に**読んで判定し、押した SW に応じて隣り合う 2 灯を点灯させます（SW7 は全消灯）。

### 実習の解答 1：入出力の範囲

| レジスタ | 設定値 | 出力に設定された bit | SW 判定に使う bit |
|---|---|---|---|
| PCR5 | 1100 0000 | **bit7・bit6**（P57・P56） | **bit0〜5**（P50〜P55） |
| PCR6 | 0001 0001 | **bit4・bit0**（P64・P60：内蔵 LED） | **bit7・bit6**（P67・P66） |

PCR1 ＝ FFH・PCR7 ＝ 01H は 8 灯の出力です。

### 実習の解答 2：マスクから必要な信号

| 読込み先 | マスク | 1 の位置 | 信号名 |
|---|---|---|---|
| PDR5 | 0011 1111 | bit0〜5 | **P50〜P55**（SW0〜SW5） |
| PDR6 | 1100 0000 | bit6・7 | **P66・P67**（SW6・SW7） |

### 実習の解答 3：負論理と比較

| 押した SW | PDR5 AND 後 | PDR6 AND 後 | 選ばれる処理 |
|---|---|---|---|
| SW0 | **0011 1110**（3EH）：bit0 だけ 0 | （PAT0 へ分岐するので読まない。読めば 1100 0000） | **PAT0** |
| SW6 | **0011 1111**（3FH）：PAT0〜5 のどれとも一致しない | **1000 0000**（80H）：bit6 だけ 0 | **PAT6** |

### 実習の解答 4：LED 出力

PAT0 の 0000 0011 は、LED8_ON の NOT で 1111 1100 になり、PDR1 の **bit0・bit1（P10・P11）** に 0 が出力されます。負論理なので **LED0・LED1** が点灯します。出力先は第12章と同じ PDR1・PDR7 なので、**8 灯の回路変更は不要**です。

| SW | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| 信号 | **P50** | **P51** | **P52** | **P53** | **P54** | **P55** | **P66** | **P67** |
| CN5 | **16** | **15** | **14** | **13** | **12** | **11** | **8** | **7** |

---

## 13-8. asm04_sw02 ②：8 個の SW の DC 特性と配線

### 実習の解答 5：ポート 5 と 6 の 2 種類の信号を表から探す

表 21.2 では P50〜P57 と P60〜P67 が同じ行にまとまっています。3.3 V では「指定なし」の行を読みます。

| 項目 | 答え |
|---|---|
| High の条件 | 3.3 × **0.8** ＝ **2.64** V 以上 |
| Low の条件 | 3.3 × **0.2** ＝ **0.66** V 以下 |
| リーク電流 | **1.0** μA |

### 実習の解答 6：同じ抵抗値を使えるか

押下電流 3.3 ÷ 4700 × 1000 ＝ **0.70** mA、離したとき 3.3 − 4700 × 0.000001 ＝ **3.2953** V。条件は SW0・SW2 のときと同じなので、**8 個とも同じ 4.7 kΩ** を使えます。

### 実習の解答 7：SW を追加する

CN5-25（+3.3 V）と CN5-26（GND）を用意し、接点 ● の回路を SW ごとに作ります。

| SW | SW3 | SW4 | SW5 | SW6 | SW7 |
|---|---|---|---|---|---|
| 信号 | P53 | P54 | P55 | P66 | P67 |
| CN5 | **13** | **12** | **11** | **8** | **7** |

- 8 灯の配線はそのまま残します。
- P54・P55・P66・P67 は拡張基板のモータ制御信号と重なります。拡張基板をつないでいる場合は、競合しないか事前に確認してから配線します。

### 実習の解答 8：出力の DC 特性

21-6 の LED 出力側（P10〜P17・P70 など）の 3.3 V 行では、**IOL ＝ 0.4 mA のとき VOL は Max 0.4 V** です。第12章の 10 kΩ では、1 灯に流れる電流は最大でも 3.3 ÷ 10000 ＝ **0.33 mA**（実際は LED の電圧の分だけさらに少ない）で、0.4 mA 以下です。以前の条件と一致するので、**回路はそのまま維持**します。

### 動作確認：PAT ごとの LED8_DATA

| SW | PAT | LED8_DATA | 点灯する LED |
|---|---|---|---|
| SW0 | PAT0 | 0000 0011（03H） | LED0・LED1 |
| SW1 | PAT1 | 0000 0110（06H） | LED1・LED2 |
| SW2 | PAT2 | 0000 1100（0CH） | LED2・LED3 |
| SW3 | PAT3 | 0001 1000（18H） | LED3・LED4 |
| SW4 | PAT4 | 0011 0000（30H） | LED4・LED5 |
| SW5 | PAT5 | 0110 0000（60H） | LED5・LED6 |
| SW6 | PAT6 | 1100 0000（C0H） | LED6・LED7 |
| SW7 | PAT7 | 0000 0000（00H） | 全消灯 |

SW を離しても点灯は**そのまま保持**されます（次に SW を押すまで LED8_DATA を書き換えないため）。

### asm04_sw02.asm

同じファイルが [src/asm04_sw02.asm](src/asm04_sw02.asm) にあります。PAT0〜PAT7 の最後は、配布ソースの `bra loop` を **`jmp @loop`** に直しています。

```asm
; asm04_sw02.asm
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init  .equ   b'10000000
TCSRWD    .equ   h'FFC0
PCR1      .equ   H'FFE4          ; PCR1 は PDR1 を設定するためのレジスタ
PDR1      .equ   H'FFD4          ; GPIO_1
PCR5      .equ   h'FFE8          ; PCR5 は PDR5 を設定するためのレジスタ
PDR5      .equ   h'FFD8          ; GPIO_5
PCR6      .equ   h'ffe9          ; PCR6 は PDR6 を設定するためのレジスタ
PDR6      .equ   h'ffd9          ; GPIO_6
PCR7      .equ   H'FFEA          ; PCR7 は PDR7 を設定するためのレジスタ
PDR7      .equ   H'FFDA          ; GPIO_7

LED8_DATA .equ   H'FB80
; FB80〜FF7F 番地の 1kB 分はユーザ用の RAM エリア。
; そこに LED8_DATA という 8bit の領域を確保した。

_PowerON_Reset:
        mov.l    #h'FF80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：コントロールコードレジスタの設定
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:  mov.b    #h'ff,R0L       ; PDR1 を全て出力に設定
        mov.b    R0L,@PCR1       ; PDR1-4567 に LED を負論理接続
        mov.b    #h'01,R0L       ; PDR7 の 0 ビット目のみ出力
        mov.b    R0L,@PCR7       ; PDR70 に LED を負論理接続
        mov.b    #h'C0,R0L       ; h'C0 = b'11000000
        mov.b    R0L,@PCR5       ; PDR5-5,4,3,2,1,0bit を入力に設定
        mov.b    #b'00010001,R0L ; PDR60,64 は出力に設定（オンボード LED）
        mov.b    R0L,@PCR6       ; PDR66,67 に SW を負論理接続

        mov.b    #h'00,R0L       ; LED の初期状態を決める
        mov.b    R0L,@LED8_DATA  ;   全 LED を消灯
        jsr      @LED8_ON        ; LED8_ON への LED 点灯データは正論理

loop:   mov.b    @PDR5,R0L       ; 負論理接続 SW（PDR5）の情報を R0L に格納
        and.b    #b'00111111,R0L ; PDR5 の 6,7 ビット目はどうなっているかわからない。
        cmp.b    #b'00111110,R0L ; SW0 を評価
        beq      PAT0            ; SW0 が押されていたら PAT0 へジャンプ
        cmp.b    #b'00111101,R0L ; SW1 を評価
        beq      PAT1            ; SW1 が押されていたら PAT1 へジャンプ
        cmp.b    #b'00111011,R0L ; SW2 を評価
        beq      PAT2            ; SW2 が押されていたら PAT2 へジャンプ
        cmp.b    #b'00110111,R0L ; SW3 を評価
        beq      PAT3            ; SW3 が押されていたら PAT3 へジャンプ
        cmp.b    #b'00101111,R0L ; SW4 を評価
        beq      PAT4            ; SW4 が押されていたら PAT4 へジャンプ
        cmp.b    #b'00011111,R0L ; SW5 を評価
        beq      PAT5            ; SW5 が押されていたら PAT5 へジャンプ

        mov.b    @PDR6,R0L       ; 負論理接続 SW（PDR6）の情報を R0L に格納
        and.b    #b'11000000,R0L ; PDR6 の 6,7 ビット目以外は不要。
        cmp.b    #b'10000000,R0L ; SW6 を評価
        beq      PAT6            ; SW6 が押されていたら PAT6 へジャンプ
        cmp.b    #b'01000000,R0L ; SW7 を評価
        beq      PAT7            ; SW7 が押されていたら PAT7 へジャンプ

        bra      loop            ; SW の状態をチェック

PAT0:   mov.b    #b'00000011,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT1:   mov.b    #b'00000110,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT2:   mov.b    #b'00001100,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT3:   mov.b    #b'00011000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT4:   mov.b    #b'00110000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT5:   mov.b    #b'01100000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT6:   mov.b    #b'11000000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT7:   mov.b    #b'00000000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

LED8_ON:
        push.l   ER0             ; 本来、定型で全レジスタの値をスタックに退避させる。
        push.l   ER1
        push.l   ER2
        push.l   ER3
        push.l   ER4
        push.l   ER5
        push.l   ER6

        mov.b    @LED8_DATA,R0L  ; 出力したい 8 ビットデータを LED8_DATA（FB80 番地）にセット
        not.b    R0L             ; データを反転して、負論理用の点灯データにする。
        mov.b    R0L,@PDR1       ; まず PDR1 に出力（PDR10,11,12,14,15,16,17）
        shlr.b   R0L             ; PDR13 がないので、3 ビット目のデータを PDR70 に出力する。
        shlr.b   R0L             ; PDR13 に出力したかった R0L のデータを右に 3 回シフト
        shlr.b   R0L             ; 出力したい 3 ビット目のデータが 0 ビット目に移動したので、
        mov.b    R0L,@PDR7       ; R0L のデータを PDR7 へ出力。0 ビット目だけが反映される。

        pop.l    ER6             ; 退避させたデータの復帰。
        pop.l    ER5             ; LIFO なので、処理順序に気を付ける。
        pop.l    ER4             ; ER7 はスタックエリアなので触らない。
        pop.l    ER3
        pop.l    ER2
        pop.l    ER1
        pop.l    ER0
        rts
        .end
;
; ポート 5 と 6 を使って 8 ビットデータを入力する
;
; レジスタ  ■■□□□□□□
;           PPPPPPPP
;           DDDDDDDD
;           RRRRRRRR
;           66555555
;           76543210
;
; SW        ○○○○○○○○
;           76543210
;
; ボード上で PDR74 が NMI に接続されているので、PDR74 を出力に設定すると、
; その瞬間に PDR74 に出力が得られ、その信号で NMI がかかってしまう。
; よって、PDR74 は入力に設定する必要がある。（設定値 1:出力／0:入力）
;
; PDR1 と PDR7 を使って 8 ビット出力をする
;
; レジスタ  □□□□■□□□
;           PPPPPPPP
;           DDDDDDDD
;           RRRRRRRR
;           11117111
;           76540210
;
; LED       ○○○○○○○○
;           76543210
```

> **フォロー：PAT の最後を `jmp @loop` にした理由（分岐が届かない）**
> BRA・BEQ・BNE は「今の番地から何バイト先（後ろ）か」で飛び先を表し、ふつうは 8 ビットで **−128〜＋127 バイト**しか届きません。asm04_sw02 は loop の判定（約 46 バイト）の後ろに 12 バイトずつの PAT が 8 個並ぶので、後ろの PAT ほど loop から遠くなります。命令の長さから見積もると、`bra loop` で戻る距離は PAT5 で約 −118、**PAT6 で約 −130、PAT7 で約 −142 バイト**となり、範囲を越えます。このままではアセンブラが「分岐先が範囲外」のエラーを出し、プログラムを書き込めません。JMP は番地をそのまま指定するので距離の制限がなく、`jmp @loop` にすれば必ず戻れます（ask_asm04_sw03 と asm04_sw04 は、はじめから `jmp @loop` です）。
>
> | 命令 | 長さ（目安） |
> |---|---|
> | `mov.b #xx,R0L`・`and.b`・`cmp.b`・`beq`・`bra` | 2 バイト |
> | `mov.b @PDR5,R0L`・`mov.b R0L,@LED8_DATA`・`jsr @LED8_ON`・`jmp @loop` | 4 バイト |

> **フォロー：PDR5 の bit6・7 を AND で消す理由**
> ソースのコメントにあるとおり、PDR5 の bit6・7（P56・P57）は出力に設定しているので、読んだときの値は SW と関係ありません。AND 0011 1111 で 0 にしてから比べないと、比較の値が決まりません。PDR6 も同じで、bit0・4 は内蔵 LED の出力なので AND 1100 0000 で消します。

> **フォロー：同時押しはどうなる？**
> 比較は「ちょうどその値」と一致するかどうかなので、ポート 5 の中で 2 個同時に押すと（例：SW0 と SW1 で 3CH）、どれとも一致せず何も起きません。ただし **SW0〜SW5 の 1 個と SW6・SW7 を同時に押した場合**は、先に PDR5 を判定するので、ポート 5 側の PAT が選ばれます（例：SW0 と SW6 → PAT0）。

---

## 13-9. asm04_sw03：SW_SCAN で 8 bit の入力にまとめる

### 実習の解答 1：使用端子・方向

| 項目 | asm04_sw03 | asm04_sw02 との照合 |
|---|---|---|
| PCR 設定 | PCR1 ＝ FFH、PCR7 ＝ 01H、PCR5 ＝ C0H、PCR6 ＝ 11H | 同じ |
| 入力 | SW_SCAN で PDR5 AND 3FH（P50〜P55）、PDR6 AND C0H（P66・P67） | 読込み元・マスクとも同じ |
| 出力 | LED8_ON で PDR1・PDR7 | 同じ |

端子と方向は asm04_sw02 とまったく同じで、**判定のしかただけ**が違います。

### 実習の解答 2：論理を変える（SW6 のみ押下）

| 手順 | 値 |
|---|---|
| PDR5 AND 0011 1111 | 0011 1111（3FH） |
| PDR6 AND 1100 0000 | 1000 0000（80H） |
| OR | 1011 1111（BFH） |
| NOT → SW8_DATA | **0100 0000（40H）** |
| `cmp.b #h'40` | 一致 → **PAT6** |

PAT6 の C0H は、LED8_ON の中の NOT で 3FH になり、PDR1 の bit6・7 に 0 が出力されて LED6・LED7 が点灯します。**SW 側の NOT** は「押した ＝ 1」の正論理に、**LED 側の NOT** は「点灯 ＝ 1」の正論理データを負論理の出力に変えています。

### 実習の解答 3：DC・配線

21-4・21-5 の P50〜P57 と P60〜P67、21-7 のリーク、21-6 の LED 出力は asm04_sw02 と同じ行・同じ列です。3.3 V の計算結果（2.64 V、0.66 V、1.0 μA、0.70 mA、3.2953 V）も同じなので、**同じ回路をそのまま使います**。

### 実習の解答：動作（asm04_sw02 との比較、シミュレーションで確認）

| 押した SW | asm04_sw02 | asm04_sw03 |
|---|---|---|
| SW0〜SW7 の単独押下 | 03・06・0C・18・30・60・C0・00 | **同じ** |
| SW0 と SW1（どちらもポート 5） | 変化なし | 変化なし（SW8_DATA ＝ 03H はどれとも一致しない） |
| SW0 と SW6（ポートをまたぐ） | **PAT0（03H）** | **変化なし**（SW8_DATA ＝ 41H） |

> **フォロー：asm04_sw02 と asm04_sw03 の違い**
> asm04_sw02 はポートごとに比較の値（3EH・3DH …、80H・40H）が違い、しかも PDR5 を先に調べるので、ポートをまたぐ同時押しではポート 5 が優先されます。asm04_sw03 は SW_SCAN を通すので、8 個を **01H・02H・04H・…・80H** という同じ形で比べられ、同時押しは一律に無視されます。SW を増やしたり判定を変えたりするときも、SW_SCAN の後ろだけを直せば済みます。

### asm04_sw03.asm

同じファイルが [src/asm04_sw03.asm](src/asm04_sw03.asm) にあります。asm04_sw02 と同じく、PAT の最後は `jmp @loop` に直しています（配布ソースの `bra loop` のままだと、PAT7 から loop まで約 −138 バイトで届きません）。

```asm
; asm04_sw03.asm
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init  .equ   b'10000000
TCSRWD    .equ   h'FFC0
PCR1      .equ   H'FFE4          ; PCR1 は PDR1 を設定するためのレジスタ
PDR1      .equ   H'FFD4          ; GPIO_1
PCR5      .equ   h'FFE8          ; PCR5 は PDR5 を設定するためのレジスタ
PDR5      .equ   h'FFD8          ; GPIO_5
PCR6      .equ   h'ffe9          ; PCR6 は PDR6 を設定するためのレジスタ
PDR6      .equ   h'ffd9          ; GPIO_6
PCR7      .equ   H'FFEA          ; PCR7 は PDR7 を設定するためのレジスタ
PDR7      .equ   H'FFDA          ; GPIO_7

LED8_DATA .equ   H'FB80
SW8_DATA  .equ   H'FB81
; FB80〜FF7F 番地の 1kB 分はユーザ用の RAM エリア。
; そこに LED8_DATA と SW8_DATA という、それぞれ 8bit の領域を確保した。

_PowerON_Reset:
        mov.l    #h'FF80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：コントロールコードレジスタの設定
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:  mov.b    #h'ff,R0L       ; PDR1 を全て出力に設定
        mov.b    R0L,@PCR1       ; PDR1-4567 に LED を負論理接続
        mov.b    #h'01,R0L       ; PDR7 の 0 ビット目のみ出力
        mov.b    R0L,@PCR7       ; PDR70 に LED を負論理接続
        mov.b    #h'C0,R0L       ; h'C0 = b'11000000
        mov.b    R0L,@PCR5       ; PDR5-5,4,3,2,1,0bit を入力に設定
        mov.b    #b'00010001,R0L ; PDR60,64 は出力に設定（オンボード LED）
        mov.b    R0L,@PCR6       ; PDR66,67 に SW を負論理接続

        mov.b    #h'00,R0L       ; LED の初期状態を決める
        mov.b    R0L,@LED8_DATA  ;   全 LED を消灯
        jsr      @LED8_ON        ; LED8_ON への LED 点灯データは正論理

loop:   jsr      @SW_SCAN
        mov.b    @SW8_DATA,R0L
        cmp.b    #h'01,R0L       ; SW0 を評価
        beq      PAT0            ; SW0 が押されていたら PAT0 へジャンプ
        cmp.b    #h'02,R0L       ; SW1 を評価
        beq      PAT1            ; SW1 が押されていたら PAT1 へジャンプ
        cmp.b    #h'04,R0L       ; SW2 を評価
        beq      PAT2            ; SW2 が押されていたら PAT2 へジャンプ
        cmp.b    #h'08,R0L       ; SW3 を評価
        beq      PAT3            ; SW3 が押されていたら PAT3 へジャンプ
        cmp.b    #h'10,R0L       ; SW4 を評価
        beq      PAT4            ; SW4 が押されていたら PAT4 へジャンプ
        cmp.b    #h'20,R0L       ; SW5 を評価
        beq      PAT5            ; SW5 が押されていたら PAT5 へジャンプ
        cmp.b    #h'40,R0L       ; SW6 を評価
        beq      PAT6            ; SW6 が押されていたら PAT6 へジャンプ
        cmp.b    #h'80,R0L       ; SW7 を評価
        beq      PAT7            ; SW7 が押されていたら PAT7 へジャンプ

        bra      loop            ; SW の状態をチェック

PAT0:   mov.b    #b'00000011,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT1:   mov.b    #b'00000110,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT2:   mov.b    #b'00001100,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT3:   mov.b    #b'00011000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT4:   mov.b    #b'00110000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT5:   mov.b    #b'01100000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT6:   mov.b    #b'11000000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT7:   mov.b    #b'00000000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

SW_SCAN:                         ; PDR50-55, PDR66-67 に接続された負論理接続 SW からの
                                 ; データを、SW8_DATA に正論理に変換して格納する。
        push.l   ER0             ; 本来、定型で全レジスタの値をスタックに退避させる。
        push.l   ER1
        push.l   ER2
        push.l   ER3
        push.l   ER4
        push.l   ER5
        push.l   ER6

        mov.b    @PDR5,R0L
        and.b    #b'00111111,R0L
        mov.b    @PDR6,R0H
        and.b    #b'11000000,R0H
        or.b     R0H,R0L
        not.b    R0L
        mov.b    R0L,@SW8_DATA

        pop.l    ER6             ; 退避させたデータの復帰。
        pop.l    ER5             ; LIFO なので、処理順序に気を付ける。
        pop.l    ER4             ; ER7 はスタックエリアなので触らない。
        pop.l    ER3
        pop.l    ER2
        pop.l    ER1
        pop.l    ER0
        rts

LED8_ON:
        push.l   ER0             ; 本来、定型で全レジスタの値をスタックに退避させる。
        push.l   ER1
        push.l   ER2
        push.l   ER3
        push.l   ER4
        push.l   ER5
        push.l   ER6

        mov.b    @LED8_DATA,R0L  ; 出力したい 8 ビットデータを LED8_DATA（FB80 番地）にセット
        not.b    R0L             ; データを反転して、負論理用の点灯データにする。
        mov.b    R0L,@PDR1       ; まず PDR1 に出力（PDR10,11,12,14,15,16,17）
        shlr.b   R0L             ; PDR13 がないので、3 ビット目のデータを PDR70 に出力する。
        shlr.b   R0L             ; PDR13 に出力したかった R0L のデータを右に 3 回シフト
        shlr.b   R0L             ; 出力したい 3 ビット目のデータが 0 ビット目に移動したので、
        mov.b    R0L,@PDR7       ; R0L のデータを PDR7 へ出力。0 ビット目だけが反映される。

        pop.l    ER6             ; 退避させたデータの復帰。
        pop.l    ER5             ; LIFO なので、処理順序に気を付ける。
        pop.l    ER4             ; ER7 はスタックエリアなので触らない。
        pop.l    ER3
        pop.l    ER2
        pop.l    ER1
        pop.l    ER0
        rts
        .end
;
; ポート 5 と 6 を使って 8 ビットデータを入力する
;
; レジスタ  ■■□□□□□□
;           PPPPPPPP
;           DDDDDDDD
;           RRRRRRRR
;           66555555
;           76543210
;
; SW        ○○○○○○○○
;           76543210
;
; ボード上で PDR74 が NMI に接続されているので、PDR74 を出力に設定すると、
; その瞬間に PDR74 に出力が得られ、その信号で NMI がかかってしまう。
; よって、PDR74 は入力に設定する必要がある。（設定値 1:出力／0:入力）
;
; PDR1 と PDR7 を使って 8 ビット出力をする
;
; レジスタ  □□□□■□□□
;           PPPPPPPP
;           DDDDDDDD
;           RRRRRRRR
;           11117111
;           76540210
;
; LED       ○○○○○○○○
;           76543210
```

---

## 13-10. ask_asm04_sw03：SW_SCAN を完成させる

ask_asm04_sw03 は、asm04_sw03 の **SW_SCAN の中身を空欄にした穴埋め用**のソースです。SW_SCAN のラベルの後が「★★★★ ここの部分を完成させてください ★★★★」になっていて、ほかは asm04_sw03 と同じです（PAT0〜PAT7 の戻りも、はじめから `jmp @loop` です）。

### 導出：何を書けばよいか

| 調べること | 見る場所 | 答え |
|---|---|---|
| PCR 設定 | ask の `_main`（PCR5 ＝ C0H、PCR6 ＝ 0001 0001） | 入力は P50〜P55 と P66・P67 |
| 入力元 | 完成版 asm04_sw03 の SW_SCAN | **PDR5** と **PDR6** |
| マスク | 同上 | PDR5 は **0011 1111**、PDR6 は **1100 0000** |
| まとめ方 | 同上 | **OR** で 1 バイトにし、**NOT** で正論理（押した ＝ 1）に |
| 保存先 | ask の `.equ` | **SW8_DATA**（FB81H） |
| 出力（LED8_ON） | ask の LED8_ON | `mov.b R0L,@PDR1` と `mov.b R0L,@PDR7`（第12章と同じ） |

### ask_asm04_sw03.asm（穴埋め前）

同じファイルが [src/ask_asm04_sw03.asm](src/ask_asm04_sw03.asm) にあります。

```asm
; ask_asm04_sw03.asm
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init  .equ   b'10000000
TCSRWD    .equ   h'FFC0
PCR1      .equ   H'FFE4          ; PCR1 は PDR1 を設定するためのレジスタ
PDR1      .equ   H'FFD4          ; GPIO_1
PCR5      .equ   h'FFE8          ; PCR5 は PDR5 を設定するためのレジスタ
PDR5      .equ   h'FFD8          ; GPIO_5
PCR6      .equ   h'ffe9          ; PCR6 は PDR6 を設定するためのレジスタ
PDR6      .equ   h'ffd9          ; GPIO_6
PCR7      .equ   H'FFEA          ; PCR7 は PDR7 を設定するためのレジスタ
PDR7      .equ   H'FFDA          ; GPIO_7

LED8_DATA .equ   H'FB80
SW8_DATA  .equ   H'FB81
; FB80〜FF7F 番地の 1kB 分はユーザ用の RAM エリア。
; そこに LED8_DATA と SW8_DATA という、それぞれ 8bit の領域を確保した。

_PowerON_Reset:
        mov.l    #h'FF80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：コントロールコードレジスタの設定
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:  mov.b    #h'ff,R0L       ; PDR1 を全て出力に設定
        mov.b    R0L,@PCR1       ; PDR1-4567 に LED を負論理接続
        mov.b    #h'01,R0L       ; PDR7 の 0 ビット目のみ出力
        mov.b    R0L,@PCR7       ; PDR70 に LED を負論理接続
        mov.b    #h'C0,R0L       ; h'C0 = b'11000000
        mov.b    R0L,@PCR5       ; PDR5-5,4,3,2,1,0bit を入力に設定
        mov.b    #b'00010001,R0L ; PDR60,64 は出力に設定（オンボード LED）
        mov.b    R0L,@PCR6       ; PDR66,67 に SW を負論理接続

        mov.b    #h'00,R0L       ; LED の初期状態を決める
        mov.b    R0L,@LED8_DATA  ;   全 LED を消灯
        jsr      @LED8_ON        ; LED8_ON への LED 点灯データは正論理

loop:   jsr      @SW_SCAN
        mov.b    @SW8_DATA,R0L
        cmp.b    #h'01,R0L       ; SW0 を評価
        beq      PAT0            ; SW0 が押されていたら PAT0 へジャンプ
        cmp.b    #h'02,R0L       ; SW1 を評価
        beq      PAT1            ; SW1 が押されていたら PAT1 へジャンプ
        cmp.b    #h'04,R0L       ; SW2 を評価
        beq      PAT2            ; SW2 が押されていたら PAT2 へジャンプ
        cmp.b    #h'08,R0L       ; SW3 を評価
        beq      PAT3            ; SW3 が押されていたら PAT3 へジャンプ
        cmp.b    #h'10,R0L       ; SW4 を評価
        beq      PAT4            ; SW4 が押されていたら PAT4 へジャンプ
        cmp.b    #h'20,R0L       ; SW5 を評価
        beq      PAT5            ; SW5 が押されていたら PAT5 へジャンプ
        cmp.b    #h'40,R0L       ; SW6 を評価
        beq      PAT6            ; SW6 が押されていたら PAT6 へジャンプ
        cmp.b    #h'80,R0L       ; SW7 を評価
        beq      PAT7            ; SW7 が押されていたら PAT7 へジャンプ

        bra      loop            ; SW の状態をチェック

PAT0:   mov.b    #b'00000011,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT1:   mov.b    #b'00000110,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT2:   mov.b    #b'00001100,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT3:   mov.b    #b'00011000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT4:   mov.b    #b'00110000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT5:   mov.b    #b'01100000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT6:   mov.b    #b'11000000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

PAT7:   mov.b    #b'00000000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jmp      @loop           ; 再度 SW の状態をチェック

SW_SCAN:                         ; PDR50-55, PDR66-67 に接続された負論理接続 SW からの
                                 ; データを、SW8_DATA に正論理に変換して格納する。

; ★★★★　ここの部分を完成させてください　★★★★

LED8_ON:
        push.l   ER0             ; 本来、定型で全レジスタの値をスタックに退避させる。
        push.l   ER1
        push.l   ER2
        push.l   ER3
        push.l   ER4
        push.l   ER5
        push.l   ER6

        mov.b    @LED8_DATA,R0L  ; 出力したい 8 ビットデータを LED8_DATA（FB80 番地）にセット
        not.b    R0L             ; データを反転して、負論理用の点灯データにする。
        mov.b    R0L,@PDR1       ; まず PDR1 に出力（PDR10,11,12,14,15,16,17）
        shlr.b   R0L             ; PDR13 がないので、3 ビット目のデータを PDR70 に出力する。
        shlr.b   R0L             ; PDR13 に出力したかった R0L のデータを右に 3 回シフト
        shlr.b   R0L             ; 出力したい 3 ビット目のデータが 0 ビット目に移動したので、
        mov.b    R0L,@PDR7       ; R0L のデータを PDR7 へ出力。0 ビット目だけが反映される。

        pop.l    ER6             ; 退避させたデータの復帰。
        pop.l    ER5             ; LIFO なので、処理順序に気を付ける。
        pop.l    ER4             ; ER7 はスタックエリアなので触らない。
        pop.l    ER3
        pop.l    ER2
        pop.l    ER1
        pop.l    ER0
        rts
        .end
;
; ポート 5 と 6 を使って 8 ビットデータを入力する
;
; レジスタ  ■■□□□□□□
;           PPPPPPPP
;           DDDDDDDD
;           RRRRRRRR
;           66555555
;           76543210
;
; SW        ○○○○○○○○
;           76543210
;
; ボード上で PDR74 が NMI に接続されているので、PDR74 を出力に設定すると、
; その瞬間に PDR74 に出力が得られ、その信号で NMI がかかってしまう。
; よって、PDR74 は入力に設定する必要がある。（設定値 1:出力／0:入力）
;
; PDR1 と PDR7 を使って 8 ビット出力をする
;
; レジスタ  □□□□■□□□
;           PPPPPPPP
;           DDDDDDDD
;           RRRRRRRR
;           11117111
;           76540210
;
; LED       ○○○○○○○○
;           76543210
```

### 解答

SW_SCAN を完成させたファイルが [src/ask_asm04_sw03_answer.asm](src/ask_asm04_sw03_answer.asm) にあります（SW_SCAN 以外は ask_asm04_sw03 のまま）。シミュレータでは、asm04_sw03 と同じ動き（単独押下で 03・06・0C・18・30・60・C0・00、同時押しは変化なし）になりました。

<details><summary>解答（SW_SCAN の完成形）</summary>

完成版 asm04_sw03 の SW_SCAN と同じです。入力元は PDR5 と PDR6、マスクは 0011 1111 と 1100 0000、OR で結合して NOT で正論理にし、SW8_DATA へ保存します。

```asm
SW_SCAN:                         ; PDR50-55, PDR66-67 に接続された負論理接続 SW からの
                                 ; データを、SW8_DATA に正論理に変換して格納する。
        push.l   ER0
        push.l   ER1
        push.l   ER2
        push.l   ER3
        push.l   ER4
        push.l   ER5
        push.l   ER6

        mov.b    @PDR5,R0L
        and.b    #b'00111111,R0L
        mov.b    @PDR6,R0H
        and.b    #b'11000000,R0H
        or.b     R0H,R0L
        not.b    R0L
        mov.b    R0L,@SW8_DATA

        pop.l    ER6
        pop.l    ER5
        pop.l    ER4
        pop.l    ER3
        pop.l    ER2
        pop.l    ER1
        pop.l    ER0
        rts
```
</details>

| DC と接続 | 答え |
|---|---|
| 21-4 Min（VIH） | 3.3 × 0.8 ＝ **2.64** V |
| 21-5 Max（VIL） | 3.3 × 0.2 ＝ **0.66** V |
| 21-7 リーク Max | **1.0** μA |
| 4.7 kΩ の電流 | 3.3 ÷ 4700 ≒ **0.70** mA |
| 8 灯の抵抗下限（21-6 の IOL ＝ 0.4 mA） | R ≧ 3.3 ÷ 0.0004 ＝ **8250** Ω → **10 kΩ** で条件を満たす |
| 入出力端子 | 完成版と同じ（入力 P50〜P55・P66・P67、出力 P10〜P12・P14〜P17・P70） |

穴埋め版だけをビルドする必要はありません。動作確認は完成版で行います。

> **フォロー：SW_SCAN でもレジスタを退避する**
> SW_SCAN は R0L・R0H（＝ ER0 の一部）を使います。最初に ER0〜ER6 を PUSH し、最後に逆の順番で POP するので、呼び出し元の ER0 は壊れません。呼び出し元は SW_SCAN から戻った後、改めて `mov.b @SW8_DATA,R0L` で結果を読みます。

---

## 13-11. asm04_sw04：同じ回路で点灯パターンを変更

asm04_sw04 は、asm04_sw03 と同じ回路・同じ SW_SCAN のまま、SW0〜SW7 で **8 種類の点灯パターン**を切り替えます。

### 実習の解答 1：端子・方向・論理

| 項目 | 内容 |
|---|---|
| PCR 設定 | PCR1 ＝ FFH、PCR7 ＝ 01H（8 灯を出力）、PCR5 ＝ C0H、PCR6 ＝ 11H（SW は P50〜P55・P66・P67 が入力） |
| 入力の読込み（SW_SCAN） | PDR5 AND 0011 1111、PDR6 AND 1100 0000 → OR → NOT → SW8_DATA |
| 出力（LED8_ON） | LED8_DATA を NOT → PDR1、3 回右シフト → PDR7 |
| SW 側の NOT | 負論理の入力を「押した ＝ 1」の正論理にそろえ、01H〜80H・00H で判定できるようにする |
| LED 側の NOT | 「点灯 ＝ 1」で作ったパターンを、負論理の LED 出力（点灯 ＝ 0）に変える |

### 実習の解答 2：DC・回路

VIH Min ＝ 3.3 × **0.8** ＝ 2.64 V、VIL Max ＝ 3.3 × **0.2** ＝ 0.66 V、21-7 |IIL| Max ＝ **1.0** μA。4.7 kΩ の押下電流は約 **0.70** mA、開放電圧は約 **3.2953** V です（4.0〜5.5 V 指定の行は除外）。

### 実習の解答：LED 出力・配線

21-6 の LED 端子の VOL 行は、IOL ＝ 0.4 mA で Max 0.4 V です。

| 計算 | 答え |
|---|---|
| 抵抗の下限 | R ≧ 3.3 ÷ 0.0004 ＝ **8250** Ω |
| 10 kΩ のときの 1 灯の最大電流 | 3.3 ÷ 10000 ＝ **0.33** mA（0.4 mA 以下） |
| 8 灯の合計（全点灯の PAT07） | 0.33 × 8 ＝ **2.64** mA（最大） |

同じ CN5・CN10 の配線をそのまま使えます。

> **フォロー：「最大」と書く理由**
> 3.3 ÷ 10 kΩ は「LED の電圧を 0 V とみなした」いちばん大きい見積りです。実際は LED の順方向電圧（赤で約 1.8〜2 V）の分だけ抵抗にかかる電圧が下がり、1 灯 0.13〜0.15 mA 程度になります。見積りが大きい側で条件を満たしていれば安全です。

### 実習の解答 3：分岐先と点灯パターン（シミュレーションで確認）

loop で SW8_DATA を 01H〜80H と比べ、PAT0〜PAT7 から `jmp` で PAT00〜PAT07 へ移ります。各 PAT の 1 の位置が点灯です（LED7 が左端、LED0 が右端）。

| SW | PAT | 点灯データ・処理 | 予想・観察（1 秒ごと） |
|---|---|---|---|
| SW0 | PAT00 | 00H | **全消灯**して loop へ（そのまま保持） |
| SW1 | PAT01 | 80H → 右シフト | 80 → 40 → 20 → 10 → 08 → 04 → 02 → 01 → 80 …（右へ流れる） |
| SW2 | PAT02 | 01H → 左シフト | 01 → 02 → 04 → … → 80 → 01 …（左へ流れる） |
| SW3 | PAT03 | 18H → 中央から両端へ | 18 → 24 → 42 → 81 → 18 …（中央の 2 灯が外へ広がる） |
| SW4 | PAT04 | 81H → 両端から中央へ | 81 → 42 → 24 → 18 → 81 …（両端の 2 灯が中へ集まる） |
| SW5 | PAT05 | 80H から右、01H から左 | 80 → 40 → … → 02 → 01 → 02 → … → 40 → 80 …（往復） |
| SW6 | PAT06 | F0H と 0FH | F0 ↔ 0F（左 4 灯と右 4 灯が交互） |
| SW7 | PAT07 | FFH と 00H | FF ↔ 00（全点滅） |

> **フォロー：PAT03・PAT04 の計算（上位と下位を別々にシフト）**
> PAT03 は、LED8_DATA を R0H にコピーし、**上位 4 bit（AND F0H）は左シフト、下位 4 bit（AND 0FH）は右シフト**してから OR で戻します。0001 1000 → 0010 0100 → 0100 0010 → 1000 0001 → 0000 0000 となり、00H で PAT03 に戻るので 00 は表示されません。PAT04 は逆向き（上位を右、下位を左）で、18H になったら `single` で 18H を 1 秒表示して PAT04 に戻ります。

> **フォロー：PAT05 の往復**
> 右へ進む r_lp は、01H になったところで抜けて 01H から左へ進む l_lp に入ります。l_lp は 80H になったら PAT05 に戻ります。そのため 01 と 80 は 1 回ずつ表示され、端で止まらずに往復します。

### 実習の解答：入力を確認するタイミング

| PAT | SW を確認する場所 |
|---|---|
| PAT00 | 確認しない（すぐ loop へ戻り、loop で確認） |
| PAT01〜PAT04 | 1 秒待ちの**後**に毎回（PAT04 の single で 18H を表示する 1 秒は確認しない） |
| PAT05 | 右へ進む r_lp だけ。**左へ戻る l_lp には SW_SCAN がない** |
| PAT06・PAT07 | **2 回の待ち（2 秒）の後**に 1 回 |

- 待ち処理の間は入力を確認しません。切り替えるときは、次の確認まで**長めに押し続けます**。
- SW を見つけると exit01〜07 から `jmp @loop` で戻り、loop で改めて SW_SCAN します。そのときにはもう離していると、どの PAT にも一致せず、**LED は直前の状態のまま止まります**。

### asm04_sw04.asm

同じファイルが [src/asm04_sw04.asm](src/asm04_sw04.asm) にあります。

```asm
; asm04_sw04.asm
;
        .cpu     300hn

        .section $vect0,data,locate=h'0000
        .data.w  _PowerON_Reset

        .section PResetPRG,code,locate=h'0400

CCR_Init  .equ   b'10000000
TCSRWD    .equ   h'FFC0
PCR1      .equ   H'FFE4          ; PCR1 は PDR1 を設定するためのレジスタ
PDR1      .equ   H'FFD4          ; GPIO_1
PCR5      .equ   h'FFE8          ; PCR5 は PDR5 を設定するためのレジスタ
PDR5      .equ   h'FFD8          ; GPIO_5
PCR6      .equ   h'ffe9          ; PCR6 は PDR6 を設定するためのレジスタ
PDR6      .equ   h'ffd9          ; GPIO_6
PCR7      .equ   H'FFEA          ; PCR7 は PDR7 を設定するためのレジスタ
PDR7      .equ   H'FFDA          ; GPIO_7

LED8_DATA .equ   H'FB80
SW8_DATA  .equ   H'FB81
; FB80〜FF7F 番地の 1kB 分はユーザ用の RAM エリア。
; そこに LED8_DATA と SW8_DATA という、それぞれ 8bit の領域を確保した。

_PowerON_Reset:
        mov.l    #h'FF80,sp      ; スタックポインタの設定
        ldc.b    #CCR_Init,ccr   ; CCR：コントロールコードレジスタの設定
        mov.b    #h'92,R0L       ; ウォッチドッグタイマを停止
        mov.b    R0L,@TCSRWD     ;   TCSRWD への書込みは、
        mov.b    R0L,@TCSRWD     ;   仕様により 2 回行うことになっている。

        jmp      @_main

        .section P,code,locate=h'0800
_main:  mov.b    #h'ff,R0L       ; PDR1 を全て出力に設定
        mov.b    R0L,@PCR1       ; PDR1-4567 に LED を負論理接続
        mov.b    #h'01,R0L       ; PDR7 の 0 ビット目のみ出力
        mov.b    R0L,@PCR7       ; PDR70 に LED を負論理接続
        mov.b    #h'C0,R0L       ; h'C0 = b'11000000
        mov.b    R0L,@PCR5       ; PDR5-5,4,3,2,1,0bit を入力に設定
        mov.b    #b'00010001,R0L ; PDR60,64 は出力に設定（オンボード LED）
        mov.b    R0L,@PCR6       ; PDR66,67 に SW を負論理接続

        mov.b    #h'00,R0L       ; LED の初期状態を決める
        mov.b    R0L,@LED8_DATA  ;   全 LED を消灯
        jsr      @LED8_ON        ; LED8_ON への LED 点灯データは正論理

loop:   jsr      @SW_SCAN
        mov.b    @SW8_DATA,R0L
        cmp.b    #h'01,R0L       ; SW0 を評価
        beq      PAT0            ; SW0 が押されていたら PAT0 へジャンプ
        cmp.b    #h'02,R0L       ; SW1 を評価
        beq      PAT1            ; SW1 が押されていたら PAT1 へジャンプ
        cmp.b    #h'04,R0L       ; SW2 を評価
        beq      PAT2            ; SW2 が押されていたら PAT2 へジャンプ
        cmp.b    #h'08,R0L       ; SW3 を評価
        beq      PAT3            ; SW3 が押されていたら PAT3 へジャンプ
        cmp.b    #h'10,R0L       ; SW4 を評価
        beq      PAT4            ; SW4 が押されていたら PAT4 へジャンプ
        cmp.b    #h'20,R0L       ; SW5 を評価
        beq      PAT5            ; SW5 が押されていたら PAT5 へジャンプ
        cmp.b    #h'40,R0L       ; SW6 を評価
        beq      PAT6            ; SW6 が押されていたら PAT6 へジャンプ
        cmp.b    #h'80,R0L       ; SW7 を評価
        beq      PAT7            ; SW7 が押されていたら PAT7 へジャンプ
;       beq      PAT07:16        ; 相対アドレスのサイズを拡張したら、
                                 ; 直接ジャンプも可能。（-32768〜32767 まで）

        bra      loop            ; SW の状態をチェック

PAT0:   jmp      @PAT00
PAT1:   jmp      @PAT01
PAT2:   jmp      @PAT02
PAT3:   jmp      @PAT03
PAT4:   jmp      @PAT04
PAT5:   jmp      @PAT05
PAT6:   jmp      @PAT06
PAT7:   jmp      @PAT07

PAT00:  mov.b    #b'00000000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        bra      loop            ; 再度 SW の状態をチェック

PAT01:  mov.b    #b'10000000,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
r_loop: jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        jsr      @SW_SCAN
        mov.b    @SW8_DATA,R0L
        cmp.b    #h'00,R0L       ; SW を評価
        bne      exit01          ; SW が押されていたら loop へジャンプ
        mov.b    @LED8_DATA,R0L
        shlr.b   R0L             ; R0L のデータを右へ 1bit シフト
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'00,R0L       ; h'00 と R0L を比較（右端にたどり着いたか？）
        bne      r_loop          ;   等しくなければ r_loop へジャンプ
        bra      PAT01           ; 再度 LED の点灯データをセット
exit01: jmp      @loop

PAT02:  mov.b    #b'00000001,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
l_loop: jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        jsr      @SW_SCAN
        mov.b    @SW8_DATA,R0L
        cmp.b    #h'00,R0L       ; SW を評価
        bne      exit02          ; SW が押されていたら loop へジャンプ
        mov.b    @LED8_DATA,R0L
        shll.b   R0L             ; R0L のデータを左へ 1bit シフト
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'00,R0L       ; h'00 と R0L を比較（左端にたどり着いたか？）
        bne      l_loop          ;   等しくなければ l_loop へジャンプ
        bra      PAT02           ; 再度 LED の点灯データをセット
exit02: jmp      @loop

PAT03:  mov.b    #b'00011000,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
o_loop: jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        jsr      @SW_SCAN
        mov.b    @SW8_DATA,R0L
        cmp.b    #h'00,R0L       ; SW を評価
        bne      exit03          ; SW が押されていたら loop へジャンプ
        mov.b    @LED8_DATA,R0L
        mov.b    R0L,R0H
        and.b    #h'f0,R0H
        shll.b   R0H
        and.b    #h'0f,R0L
        shlr.b   R0L
        or.b     R0H,R0L
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'00,R0L       ; h'00 と R0L を比較（左端にたどり着いたか？）
        bne      o_loop          ;   等しくなければ o_loop へジャンプ（open loop）
        bra      PAT03           ; 再度 LED の点灯データをセット
exit03: jmp      @loop

PAT04:  mov.b    #b'10000001,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
c_loop: jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        jsr      @SW_SCAN
        mov.b    @SW8_DATA,R0L
        cmp.b    #h'00,R0L       ; SW を評価
        bne      exit04          ; SW が押されていたら loop へジャンプ
        mov.b    @LED8_DATA,R0L
        mov.b    R0L,R0H
        and.b    #h'f0,R0H
        shlr.b   R0H
        and.b    #h'0f,R0L
        shll.b   R0L
        or.b     R0H,R0L
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'18,R0L       ; 中央に集まったか？
        beq      single
        bra      c_loop
exit04: jmp      @loop
single: mov.b    #h'18,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jsr      @timer1s
        bra      PAT04           ; 再度 LED の点灯データをセット

PAT05:  mov.b    #b'10000000,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
r_lp:   jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        jsr      @SW_SCAN
        mov.b    @SW8_DATA,R0L
        cmp.b    #h'00,R0L       ; SW を評価
        bne      exit05          ; SW が押されていたら loop へジャンプ
        mov.b    @LED8_DATA,R0L
        shlr.b   R0L             ; R0L のデータを右へ 1bit シフト
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'01,R0L       ; h'01 と R0L を比較（右端にたどり着いたか？）
        bne      r_lp            ;   等しくなければ r_lp へジャンプ

        mov.b    #b'00000001,R0L ; LED 点灯パターンの初期値を設定
        mov.b    R0L,@LED8_DATA  ; 点灯データを LED8_DATA に格納して保全。
l_lp:   jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        mov.b    @LED8_DATA,R0L
        shll.b   R0L             ; R0L のデータを左へ 1bit シフト
        mov.b    R0L,@LED8_DATA  ; 加工したデータを再度 LED8_DATA で保全。
        cmp.b    #h'80,R0L       ; h'80 と R0L を比較（左端にたどり着いたか？）
        bne      l_lp            ;   等しくなければ l_lp へジャンプ
        bra      PAT05           ; 再度 LED の点灯データをセット
exit05: jmp      @loop

PAT06:  mov.b    #b'11110000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        mov.b    #b'00001111,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        jsr      @SW_SCAN
        mov.b    @SW8_DATA,R0L
        cmp.b    #h'00,R0L       ; SW を評価
        bne      exit06          ; SW が押されていたら loop へジャンプ
        bra      PAT06
exit06: jmp      @loop

PAT07:  mov.b    #b'11111111,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        mov.b    #b'00000000,R0L
        mov.b    R0L,@LED8_DATA
        jsr      @LED8_ON
        jsr      @timer1s        ; 1s 時間待ち
        jsr      @SW_SCAN
        mov.b    @SW8_DATA,R0L
        cmp.b    #h'00,R0L       ; SW を評価
        bne      exit07          ; SW が押されていたら loop へジャンプ
        bra      PAT07
exit07: jmp      @loop

SW_SCAN:                         ; PDR50-55, PDR66-67 に接続された負論理接続 SW からの
                                 ; データを、SW8_DATA に正論理に変換して格納する。
        push.l   ER0             ; 本来、定型で全レジスタの値をスタックに退避させる。
        push.l   ER1
        push.l   ER2
        push.l   ER3
        push.l   ER4
        push.l   ER5
        push.l   ER6

        mov.b    @PDR5,R0L
        and.b    #b'00111111,R0L
        mov.b    @PDR6,R0H
        and.b    #b'11000000,R0H
        or.b     R0H,R0L
        not.b    R0L
        mov.b    R0L,@SW8_DATA

        pop.l    ER6             ; 退避させたデータの復帰。
        pop.l    ER5             ; LIFO なので、処理順序に気を付ける。
        pop.l    ER4             ; ER7 はスタックエリアなので触らない。
        pop.l    ER3
        pop.l    ER2
        pop.l    ER1
        pop.l    ER0
        rts

LED8_ON:
        push.l   ER0             ; 本来、定型で全レジスタの値をスタックに退避させる。
        push.l   ER1
        push.l   ER2
        push.l   ER3
        push.l   ER4
        push.l   ER5
        push.l   ER6

        mov.b    @LED8_DATA,R0L  ; 出力したい 8 ビットデータを LED8_DATA（FB80 番地）にセット
        not.b    R0L             ; データを反転して、負論理用の点灯データにする。
        mov.b    R0L,@PDR1       ; まず PDR1 に出力（PDR10,11,12,14,15,16,17）
        shlr.b   R0L             ; PDR13 がないので、3 ビット目のデータを PDR70 に出力する。
        shlr.b   R0L             ; PDR13 に出力したかった R0L のデータを右に 3 回シフト
        shlr.b   R0L             ; 出力したい 3 ビット目のデータが 0 ビット目に移動したので、
        mov.b    R0L,@PDR7       ; R0L のデータを PDR7 へ出力。0 ビット目だけが反映される。

        pop.l    ER6             ; 退避させたデータの復帰。
        pop.l    ER5             ; LIFO なので、処理順序に気を付ける。
        pop.l    ER4             ; ER7 はスタックエリアなので触らない。
        pop.l    ER3
        pop.l    ER2
        pop.l    ER1
        pop.l    ER0
        rts

timer1s:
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

        .end
;
; ポート 5 と 6 を使って 8 ビットデータを入力する
;
; レジスタ  ■■□□□□□□
;           PPPPPPPP
;           DDDDDDDD
;           RRRRRRRR
;           66555555
;           76543210
;
; SW        ○○○○○○○○
;           76543210
;
; ボード上で PDR74 が NMI に接続されているので、PDR74 を出力に設定すると、
; その瞬間に PDR74 に出力が得られ、その信号で NMI がかかってしまう。
; よって、PDR74 は入力に設定する必要がある。（設定値 1:出力／0:入力）
;
; PDR1 と PDR7 を使って 8 ビット出力をする
;
; レジスタ  □□□□■□□□
;           PPPPPPPP
;           DDDDDDDD
;           RRRRRRRR
;           11117111
;           76540210
;
; LED       ○○○○○○○○
;           76543210
```

```mermaid
flowchart TD
    A["loop：SW_SCAN → SW8_DATA"] --> B{"01H・02H・…・80H の<br>どれかと一致？"}
    B -->|"いいえ（押していない・同時押し）"| A
    B -->|"はい"| P["PAT0〜7：jmp @PAT00〜07"]
    P --> Q["表示 → 1 秒待ち（パターンの処理）"]
    Q --> C{"SW_SCAN：<br>SW8_DATA ＝ 00H？"}
    C -->|"はい（押していない）"| R["次のパターンを作る"]
    R --> Q
    C -->|"いいえ（押している）"| E["exit01〜07：jmp @loop"]
    E --> A
```

> **フォロー：この流れ図の読み方（ソースとの対応）**
> - 上のひし形は loop の `cmp.b #h'01,R0L` ／ `beq PAT0` … `cmp.b #h'80,R0L` ／ `beq PAT7` の 8 回の比較です。
> - 下のひし形は各 PAT の中の `jsr @SW_SCAN` ／ `cmp.b #h'00,R0L` ／ `bne exit0n` です。何も押していなければ同じ PAT の続き（次のパターン）へ、押していれば loop へ戻って選び直します。
> - PAT00 だけは下のひし形を通らず、表示したらすぐ loop へ戻ります。

> **フォロー：PAT0〜7 から jmp で飛ぶ理由**
> BEQ などの条件分岐は、飛び先までの距離（相対アドレス）が **−128〜＋127 バイト**の範囲しか表せません。asm04_sw04 は PAT00〜PAT07 の処理が長く、loop から遠くの PAT05・06・07 まで BEQ が届きません。そこで、loop のすぐ後ろに `PAT0: jmp @PAT00` … のような中継を並べ、BEQ はそこまで、そこから先は番地を直接指定できる JMP で飛んでいます。ソースのコメントにあるように、`beq PAT07:16` と書いて相対アドレスを 16 ビット（−32768〜32767）に広げれば、中継なしで直接分岐することもできます。exit01〜07 の `jmp @loop` も同じ理由です。

---

## 13-12. SW を押しても点かないときの確認（test_sw8_monitor）

asm04_sw01ex までは動くのに、asm04_sw02 以降で SW を押しても LED が変わらないときは、まず入力を確かめます。asm04_sw02 以降は、8 本の入力（P50〜P55・P66・P67）を **1 つの値として**比べるので、押していない SW の端子が 1 本でも L だと判定が一致しません（asm04_sw01ex は AND 07H で SW0〜SW2 しか見ないので、ほかの端子の影響を受けません）。

確認用のソースが [src/test_sw8_monitor.asm](src/test_sw8_monitor.asm) にあります。asm04_sw03 と同じ初期設定・SW_SCAN・LED8_ON を使い、loop だけを「SW8_DATA をそのまま LED8_DATA に入れて表示する」に変えたものです。**SWn を押すと LEDn が点きます。**

```asm
loop:   jsr      @SW_SCAN        ; SW の状態を SW8_DATA へ（押した SW の bit ＝ 1）
        mov.b    @SW8_DATA,R0L
        mov.b    R0L,@LED8_DATA  ; そのまま LED に表示する
        jsr      @LED8_ON        ; SWn を押すと LEDn が点灯
        bra      loop
```

| 症状 | 意味 |
|---|---|
| 何も押していないとき全部消灯、SWn を押すと LEDn だけ点く | 入力は正常。asm04_sw02〜04 も動くはず |
| **押していないのに点いている LED がある** | その番号の SW の端子が L のまま（プルアップがない、ピン番号が違う、拡張基板が L にしている） |
| 押しても点かない LED がある | その SW が CN5 の端子につながっていない |
| 押した SW と違う番号の LED が点く | 別のピンに挿している |

シミュレータでは、何も押さないと 00（全部消灯）、SW0 で 01、SW3 で 08、SW7 で 80 になり、SW3〜SW7 の端子を浮かせて 0 と読ませると、押さなくても F8（LED3〜LED7 が点灯）になりました。

> **フォロー：HEW で入力を直接見る**
> 実行中に [停止] して、メモリウィンドウで **H'FFD8（PDR5）** と **H'FFD9（PDR6）** を見ても確かめられます。何も押していないとき、PDR5 の下位 6 ビットと PDR6 の上位 2 ビットが全部 1 なら正常です。[停止] したときに loop の中の行で止まるのは、SW を待って回っている正常な状態です。

> **フォロー：内蔵 LED が点きっぱなしになるのは正常**
> asm04_sw02 以降は PCR6 ＝ 11H で P60・P64 を出力にし、PDR6 には何も書かないので、内蔵 LED（橙・緑）は 2 個とも点いたままになります。プログラムが動き出したしるしで、SW の状態とは関係ありません。


### モータ制御と共用の端子が使えないとき（fix2）

test_sw8_monitor で、**SW0〜SW3 は正常、SW4・SW7 は押しても反応なし、SW5・SW6 は押さなくても点灯**、という結果になった例があります。おかしい 4 本（P54・P55・P66・P67）は、どれも基板のモータ制御と共用している端子です。SW 以外の回路が端子を H や L に押さえているため、SW を押しても入力が変わりません。この状態では、8 本全部が H であることを前提にした asm04_sw02〜04 は判定が一致しません。

そこで、SW4〜SW7 を無視して **SW0〜SW3（P50〜P53、CN5 の 16〜13 番）の 4 個だけ**で判定する修正版を用意しました。

| 修正版 | 元のソースからの変更 | 使える処理 |
|---|---|---|
| [src/asm04_sw02_fix2.asm](src/asm04_sw02_fix2.asm) | マスクを **0000 1111** にし、比較の値を **0EH・0DH・0BH・07H** に。PDR6 の判定と PAT4〜PAT7 を削除 | SW0〜SW3 → PAT0〜PAT3（03・06・0C・18） |
| [src/asm04_sw03_fix2.asm](src/asm04_sw03_fix2.asm) | SW_SCAN の `not.b R0L` の直後に **`and.b #b'00001111,R0L`** を 1 行追加 | SW0〜SW3 → PAT0〜PAT3 |
| [src/asm04_sw04_fix2.asm](src/asm04_sw04_fix2.asm) | asm04_sw03_fix2 と同じ 1 行を SW_SCAN に追加 | SW0〜SW3 → PAT00〜PAT03（全消灯・右へ・左へ・中央から両端へ） |

SW_SCAN の修正部分は次のとおりです（asm04_sw03_fix2・asm04_sw04_fix2 共通）。

```asm
        mov.b    @PDR5,R0L
        and.b    #b'00111111,R0L
        mov.b    @PDR6,R0H
        and.b    #b'11000000,R0H
        or.b     R0H,R0L
        not.b    R0L
        and.b    #b'00001111,R0L ; fix2：SW0〜SW3 だけ残す（SW4〜SW7 は無視）
        mov.b    R0L,@SW8_DATA
```

シミュレータで「P54 ＝ H、P55 ＝ L、P66 ＝ L、P67 ＝ H のまま」という状態を作って確かめると、元の asm04_sw03 は SW0〜SW3 を押しても反応せず、fix2 は SW0〜SW3 で正しく PAT0〜PAT3 に進みました。

> **フォロー：NOT の後で AND する理由**
> NOT の前に消すと、消した bit が NOT で 1 になり、「SW4〜SW7 を全部押した」ことになってしまいます。正論理（押した ＝ 1）にそろえた**後**で AND 0000 1111 をすれば、SW4〜SW7 の bit はいつも 0（押していない）になり、SW0〜SW3 だけで 01H・02H・04H・08H と一致させられます。

> **フォロー：8 個とも使いたいときは**
> モータ制御の回路を切り離せるか（拡張基板やケーブルを外す、など）は基板によって違うので、使っている環境で確認します。切り離せれば、元の asm04_sw02〜04 がそのまま使えます。

---


## 確認問題

**問1** SW6・SW7 の CPU 側信号と CN5 のピン番号を答えてください。

<details><summary>解答</summary>

SW6 ＝ **P66・8 番**、SW7 ＝ **P67・7 番**（どちらもポート 6）。
</details>

**問2** asm04_sw01 で、PDR5 を AND 05H した結果が 01H でした。どの SW が押されていて、どう動きますか。

<details><summary>解答</summary>

bit0 ＝ 1（SW0 は OFF）、bit2 ＝ 0（**SW2 が ON**）。**左方向**（LED0 → LED7 の向き）へ 1 秒ごとに順次点灯します。
</details>

**問3** asm04_sw01ex で、SW1 だけを押したとき PDR5 AND 07H はいくつになり、どこへ分岐しますか。

<details><summary>解答</summary>

bit1 だけが 0 なので **0000 0101（05H）**。`cmp.b #h'05` に一致して **off**（全消灯）へ分岐し、`bra loop` で監視ループへ戻ります。
</details>

**問4** 4.7 kΩ のプルアップで、SW を離したときの入力電圧（リーク電流 1.0 μA）と、押したときに流れる電流を求めてください。

<details><summary>解答</summary>

離す：3.3 − 4700 × 0.000001 ＝ **3.2953 V**（2.64 V 以上なので H）。押す：3.3 ÷ 4700 ≒ **0.70 mA**。
</details>

**問5** SW_SCAN で、PDR5 ＝ FBH、PDR6 ＝ 7FH のとき SW8_DATA はいくつになりますか。どの SW が押されていますか。

<details><summary>解答</summary>

FB AND 3F ＝ 3B、7F AND C0 ＝ 40、3B OR 40 ＝ 7B、NOT 7B ＝ **84H**（1000 0100）。**SW2 と SW7** が押されています。
</details>

**問6** 問5 の状態のとき、asm04_sw02 と asm04_sw03 はそれぞれどう動きますか。

<details><summary>解答</summary>

asm04_sw02：PDR5 AND 3FH ＝ 3BH は SW2 の比較値（0011 1011）と一致するので **PAT2（0CH）**。asm04_sw03：84H は 01H〜80H のどれとも一致しないので**何もしない**（点灯は前のまま）。
</details>

**問7** asm04_sw04 で SW5 を押して往復点灯させているとき、左へ戻っている途中で SW を押しても切り替わらないのはなぜですか。

<details><summary>解答</summary>

PAT05 の左へ戻る部分（l_lp）には **SW_SCAN がない**ためです。SW を確認するのは右へ進む部分（r_lp）の 1 秒待ちの後だけです。
</details>

**問8** asm04_sw04 の loop で、BEQ で PAT00〜PAT07 へ直接飛ばずに、PAT0〜PAT7 の `jmp` を中継しているのはなぜですか。

<details><summary>解答</summary>

BEQ の飛び先は −128〜＋127 バイトの範囲に限られ、loop から遠い PAT00〜PAT07 まで届かないためです。JMP は番地を直接指定するので距離の制限がありません（`beq PAT07:16` と書いて 16 ビットの相対アドレスにする方法もある）。
</details>

**問9** ポート 6 の SW6・SW7 に外付けプルアップが必須なのはなぜですか。

<details><summary>解答</summary>

ポート 6 には**プルアップ MOS（内蔵プルアップ）がない**ためです。抵抗がないと、離しているときの入力が浮いて値が決まりません。
</details>

**問10** asm04_sw02 の PAT7 の最後を配布ソースどおり `bra loop` にすると、アセンブルでエラーになります。なぜですか。どう直しますか。

<details><summary>解答</summary>

BRA の飛び先は −128〜＋127 バイトまでですが、PAT7 から loop までは約 142 バイト離れていて**届かない**ためです。番地を直接指定する **`jmp @loop`** に直します。
</details>

**問11** 10 kΩ の LED 抵抗で、8 灯すべてを点灯したときの電流の合計（最大の見積り）を求めてください。

<details><summary>解答</summary>

1 灯 3.3 ÷ 10000 ＝ 0.33 mA、8 灯で 0.33 × 8 ＝ **2.64 mA**。1 灯あたり 0.4 mA（21-6 の IOL）以下なので条件を満たします。
</details>

---

[← 前の章：外付け LED とシフト命令](12_led_shift.md) ｜ [目次](README.md) ｜ [次の章：割込み処理 →](14_interrupt.md)
