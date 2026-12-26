# 詳細設計書：モールス信号ジュークボックス走行体

[← 前の文書：関数の割り振り表](03_function_assignment.md) ｜ [目次](../README.md) ｜ [次の文書：回路設計書 →](05_circuit_design.md)

版：v1.0

基本設計書をもとに、関数 1 つずつの入力・出力・処理の手順を決める。橙の LED と緑の LED は、どちらも H8マイコン備え付けのもの。

- [1. 共通の決まり](#1-共通の決まり)
- [2. 変数](#2-変数)
- [3. 状態ごとの動き](#3-状態ごとの動き)
- [4. 処理の順番と時間](#4-処理の順番と時間)
- [5. 関数の仕様](#5-関数の仕様)：[A 光と車輪](#a-光と車輪) ｜ [B ボタン](#b-ボタン) ｜ [C 曲](#c-曲) ｜ [D 再生](#d-再生) ｜ [E 進行](#e-進行) ｜ [F ランプ](#f-ランプ)
- [6. 完成済みの関数](#6-完成済みの関数)
- [7. 異常なときの動き](#7-異常なときの動き)
- [8. テストとの対応](#8-テストとの対応)

---

## 1. 共通の決まり

| 項目 | 決まり |
|---|---|
| 型 | 変数・引数・戻り値は `short`。レジスタは `unsigned char`。`int` は使わない |
| はい・いいえの戻り値 | はい ＝ 1、いいえ ＝ 0 |
| 「ない」を表す値 | SW がない ＝ `SW_NONE`、曲がない ＝ `SONG_NONE`（どちらも −9） |
| 数え方 | SW・曲・部品の番号は、すべて 0 から |
| 時間の単位 | 1 回 ＝ 0.01 秒。`app_tick` が 1 回呼ばれるごとに進む |
| LED の端子 | 0 で点灯、1 で消灯 |
| SW の端子 | 押すと 0。`sw_read` で「押している ＝ 1」に直してから使う |
| 引数の確認 | 範囲外の番号を渡さないのは、呼び出す側の責任とする |
| 待ち方 | 関数の中で時間待ちをしない（`wait_tick` だけが待つ） |

### 番号の一覧（`config.h`）

| 種類 | 名前と値 |
|---|---|
| SW | `SW_SOS` ＝ 0、`SW_OK` ＝ 1、`SW_BOTH` ＝ 2、`SW_STOP` ＝ 3 |
| 曲 | `SONG_SOS` ＝ 0、`SONG_OK` ＝ 1、`SONG_BOTH` ＝ 2 |
| 部品 | `DOT` ＝ 0、`DASH` ＝ 1、`GAP` ＝ 2、`CHAR_GAP` ＝ 3、`SONG_GAP` ＝ 4 |
| 状態 | `STATE_WAIT` ＝ 0、`STATE_READY` ＝ 1、`STATE_PLAY` ＝ 2 |

時間や端子の定数は、基本設計書の 2 章・5 章にまとめている。

---

## 2. 変数

すべてのファイルから見えるが、**値を変えてよいのは「変える関数」だけ**とする。

| 変数 | 意味 | とる値 | 最初の値 | 変える関数 | 読む関数 |
|---|---|---|---|---|---|
| `sw_old[4]` | SW ごとの、確定した状態 | 0・1 | 1（`sw_init`） | B3 `sw_save` | B5 `sw_is_changed`、F8 `is_sw_down` |
| `sw_count[4]` | 違う状態が続いた回数 | 0〜3 | 0（`sw_init`） | B1 `sw_count_clear`、B2 `sw_count_up` | B2 `sw_count_up`、B6 `sw_is_steady` |
| `play_song` | 再生中の曲 | 曲の番号 | 0 | D1 `play_set_song` | D4 `play_now_part`、D9 `play_is_end` |
| `play_pos` | 何番目の部品か | 0〜29 | 0（`play_reset`） | D2 `play_reset`、D8 `play_next_if_done` | D4 `play_now_part`、D8 `play_next_if_done`、D9 `play_is_end` |
| `play_left` | 今の部品の残り時間 | 0〜140 | 0（`play_reset`） | D2 `play_reset`、D5 `play_load`、D6 `play_count` | D6 `play_count`、D7 `play_load_if_empty`、D8 `play_next_if_done` |
| `play_time` | 再生を始めてからの時間 | 0〜1500 | 0（`play_reset`） | D2 `play_reset`、D6 `play_count` | D6 `play_count`、D10 `play_is_too_long` |
| `app_state` | 今の状態 | 状態の番号 | `STATE_WAIT`（`app_init`） | E2 `go_wait`、E3 `go_ready`、E4 `go_play` | F9 `is_song_chosen`、`app_tick` |
| `app_timer` | 準備を始めてからの時間 | 0〜100 | 0（`app_init`） | E1 `app_timer_up`、E2 `go_wait`、E3 `go_ready`、E4 `go_play` | E1 `app_timer_up`、E6 `ready_is_over`、E7 `blink_is_on` |
| `app_song` | 選ばれた曲 | 曲の番号 | 0 | E10 `do_wait` | E4 `go_play`、F9 `is_song_chosen` |

「最初の値」に関数名がないものは、電源を入れたときの 0。使う前に必ず値を入れる。

---

## 3. 状態ごとの動き

`app_tick` が、今の状態に合う関数を 0.01 秒に 1 回だけ呼ぶ。

| 状態 | 呼ぶ関数 | 条件 | すること | 次の状態 |
|---|---|---|---|---|
| 待機 `STATE_WAIT` | `do_wait` | SW0〜SW2 が押された | 曲を `app_song` に覚える | 準備 |
| | | SW3、または何もなし | 緑の LED（H8マイコン備え付け）を点灯 | 待機のまま |
| 準備 `STATE_READY` | `do_ready` | SW3 が押された | 走らずにやめる | 待機 |
| | | 1 秒たった | 曲を先頭に戻す | 再生 |
| | | どちらでもない | 緑の LED（H8マイコン備え付け）を点滅 | 準備のまま |
| 再生 `STATE_PLAY` | `do_play` | SW3、曲の終わり、15 秒経過のどれか | 停止して消灯 | 待機 |
| | | どれでもない | 曲を 0.01 秒分だけ進める | 再生のまま |
| それ以外 | − | 想定外の値 | 停止して消灯 | 待機 |

- 準備中に「1 秒たった」と「SW3」が同時に起きたら、**停止を優先**する。
- 準備中・再生中に押された SW0〜SW2 は無視する。ただし、SW の LED は押している間だけ光る。

---

## 4. 処理の順番と時間

### 4.1 0.01 秒の中の順番

```mermaid
sequenceDiagram
    participant M as main
    participant E as E 進行
    participant B as B ボタン
    participant D as D 再生
    participant C as C 曲
    participant A as A 光と車輪
    participant F as F ランプ
    M->>E: app_tick
    E->>B: sw_find
    B-->>E: 押された SW の番号
    E->>D: play_tick（再生中だけ）
    D->>C: song_part、part_ticks
    C-->>D: 部品と長さ
    D->>A: show_run または show_stop
    D->>F: morse_lamps_show
    E->>F: sw_lamps_show
    M->>M: wait_tick
```

### 4.2 部品 1 つの進み方

短点（20 回分）の例。`play_tick` を呼ぶたびに、D7 → D11 → D6 → D8 の順で進む。

| 呼び出し | `play_left`（D7 のあと） | 見た目（D11） | `play_left`（D6 のあと） | `play_pos`（D8 のあと） |
|---|---|---|---|---|
| 1 回目 | 20（セットする） | 前進・点灯 | 19 | 変わらない |
| 2 回目 | 19 | 前進・点灯 | 18 | 変わらない |
| … | … | … | … | … |
| 20 回目 | 1 | 前進・点灯 | 0 | 1 増える |
| 21 回目 | 次の部品の長さ | 次の部品の見た目 | … | … |

### 4.3 反応するまでの時間

| 動き | 回数 | 時間 |
|---|---|---|
| SW を押してから、押したと決まるまで | 3 回 | 0.03 秒 |
| SW0〜SW2 を押してから、走り出すまで | 104 回 | 約 1.04 秒 |
| 再生中に SW3 を押してから、停止するまで | 3 回 | 0.03 秒 |

停止するまでの時間は、モータへ停止を指示するまで。車輪は惰性で少し動く。

---

## 5. 関数の仕様

「手順」の 1 つが、コード 1 行か、`if` 1 つに当たる。

---

### A 光と車輪

`output.c`：LED と車輪を、点ける・消す・動かす・止める。

#### A1　橙の LED（H8マイコン備え付け）を点ける（Lv1）

```c
void led_orange_on(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 短点・長点の間、「今鳴っている」ことを光で見せる |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write` |
| 呼び出し元 | A14 `show_run` |
| 例 | 呼ぶと橙が点く |

手順：

1. 端子 PIN_ORANGE に 0 を出す（この LED は 0 で点く）

#### A2　橙の LED（H8マイコン備え付け）を消す（Lv1）

```c
void led_orange_off(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 点と点の間に光を消して、区切りを見せる |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write` |
| 呼び出し元 | A5 `led_all_off`、A13 `show_wait` |
| 例 | 呼ぶと橙が消える |

手順：

1. 端子 PIN_ORANGE に 1 を出す（1 で消える）

#### A3　緑の LED（H8マイコン備え付け）を点ける（Lv1）

```c
void led_green_on(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 「ボタンを押していい」ことを知らせる |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write` |
| 呼び出し元 | A13 `show_wait` |
| 例 | 呼ぶと緑が点く |

手順：

1. 端子 PIN_GREEN に 0 を出す（0 で点く）

#### A4　緑の LED（H8マイコン備え付け）を消す（Lv1）

```c
void led_green_off(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 再生中に緑を消して、待機中と見分ける |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write` |
| 呼び出し元 | A5 `led_all_off`、A14 `show_run` |
| 例 | 呼ぶと緑が消える |

手順：

1. 端子 PIN_GREEN に 1 を出す（1 で消える）

#### A5　LED を両方消す（Lv1）

```c
void led_all_off(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 2 つを消す仕事を、1 回の呼び出しで済ませる |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | A2 `led_orange_off`、A4 `led_green_off` |
| 呼び出し元 | A12 `show_stop` |
| 例 | 呼ぶと橙も緑も消える |

手順：

1. led_orange_off を呼ぶ
2. led_green_off を呼ぶ

#### A6　左右のモータに力を入れる（Lv1）

```c
void motor_power_on(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 車輪を回す。向きは A8 で決めておく |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write` |
| 呼び出し元 | A10 `motor_forward` |
| 例 | 呼ぶと P61 と P62 が 1 になる |

手順：

1. 端子 PIN_M1_POWER に 1 を出す
2. 端子 PIN_M2_POWER に 1 を出す

#### A7　左右のモータの力を切る（Lv1）

```c
void motor_power_off(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 車輪を止める。安全のために一番大事な関数 |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write` |
| 呼び出し元 | A11 `motor_stop` |
| 例 | 呼ぶと P61 と P62 が 0 になる |

手順：

1. 端子 PIN_M1_POWER に 0 を出す
2. 端子 PIN_M2_POWER に 0 を出す

#### A8　車輪の向きを「前」にする（Lv1）

```c
void motor_set_forward(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | モータは 2 本の線の 0 と 1 の組み合わせで、回る向きが決まる |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write` |
| 呼び出し元 | A10 `motor_forward` |
| 例 | 呼ぶと 4 本の線が、前進の組み合わせになる |

手順：

1. 端子 PIN_M1_A に FORWARD_M1_A を出す
2. 端子 PIN_M1_B に FORWARD_M1_B を出す
3. 端子 PIN_M2_A に FORWARD_M2_A を出す
4. 端子 PIN_M2_B に FORWARD_M2_B を出す

#### A9　車輪の向きを「なし」にする（Lv1）

```c
void motor_set_free(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 4 本とも 0 にすると、モータに電気が流れない |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write` |
| 呼び出し元 | A11 `motor_stop` |
| 例 | 呼ぶと 4 本の線が、すべて 0 になる |

手順：

1. 端子 PIN_M1_A に 0 を出す
2. 端子 PIN_M1_B に 0 を出す
3. 端子 PIN_M2_A に 0 を出す
4. 端子 PIN_M2_B に 0 を出す

#### A10　前に走る（Lv1）

```c
void motor_forward(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 「向きを決める」と「力を入れる」を、正しい順番でまとめる |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | A8 `motor_set_forward`、A6 `motor_power_on` |
| 呼び出し元 | A14 `show_run` |
| 例 | 呼ぶと車輪が前に回る |

手順：

1. motor_set_forward を呼ぶ（先に向き）
2. motor_power_on を呼ぶ（あとから力）

#### A11　車輪を止める（Lv1）

```c
void motor_stop(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 「力を切る」と「向きをなしにする」を、正しい順番でまとめる |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | A7 `motor_power_off`、A9 `motor_set_free` |
| 呼び出し元 | A12 `show_stop`、A13 `show_wait` |
| 例 | 呼ぶと車輪が止まる |

手順：

1. motor_power_off を呼ぶ（先に力を切る）
2. motor_set_free を呼ぶ

#### A12　「休み」の見た目にする（Lv1）

```c
void show_stop(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 点と点の間は、止まって、光も全部消す |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | A11 `motor_stop`、A5 `led_all_off`、F5 `morse_lamps_off` |
| 呼び出し元 | D11 `play_show`、E8 `show_ready`、E12 `do_play`、`app_tick` |
| 例 | 呼ぶと、停止して、橙・緑・短点・長点の LED が消える |

手順：

1. motor_stop を呼ぶ
2. led_all_off を呼ぶ
3. morse_lamps_off を呼ぶ（短点と長点の LED）

#### A13　「待機中」の見た目にする（Lv1）

```c
void show_wait(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 止まって、緑だけを点ける |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | A11 `motor_stop`、A2 `led_orange_off`、A3 `led_green_on` |
| 呼び出し元 | E8 `show_ready`、E10 `do_wait` |
| 例 | 呼ぶと、停止して緑だけ点灯 |

手順：

1. motor_stop を呼ぶ
2. led_orange_off を呼ぶ
3. led_green_on を呼ぶ

#### A14　「符号を出している」見た目にする（Lv1）

```c
void show_run(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 走ることと、橙を点けることを必ず一緒にする |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | A4 `led_green_off`、A1 `led_orange_on`、A10 `motor_forward` |
| 呼び出し元 | D11 `play_show` |
| 例 | 呼ぶと、前進して橙だけ点灯 |

手順：

1. led_green_off を呼ぶ
2. led_orange_on を呼ぶ
3. motor_forward を呼ぶ

---

### B ボタン

`button.c`：どのボタンが押されたかを見分ける。

#### B1　数えた回数を 0 に戻す（Lv1）

```c
void sw_count_clear(short no)
```

| 項目 | 内容 |
|---|---|
| 目的 | ボタンは押した瞬間に ON と OFF が細かく揺れる。続いた回数を数え直すために使う |
| 引数 | `no`：SW の番号（0〜3） |
| 戻り値 | なし |
| 変える変数 | `sw_count` |
| 呼び出す関数 | なし |
| 呼び出し元 | B10 `sw_init`、`sw_check` |
| 例 | sw_count_clear(2) → sw_count[2] が 0 |

手順：

1. sw_count[no] に 0 を入れる

#### B2　数えた回数を 1 増やす（Lv1）

```c
void sw_count_up(short no)
```

| 項目 | 内容 |
|---|---|
| 目的 | 同じ状態が何回続いたかを数える |
| 引数 | `no`：SW の番号（0〜3） |
| 戻り値 | なし |
| 読む変数 | `sw_count` |
| 変える変数 | `sw_count` |
| 呼び出す関数 | なし |
| 呼び出し元 | `sw_check` |
| 例 | sw_count[1] が 2 → 呼ぶと 3 |

手順：

1. sw_count[no] を 1 増やす

#### B3　今の状態を覚える（Lv1）

```c
void sw_save(short no, short now)
```

| 項目 | 内容 |
|---|---|
| 目的 | 次に「変わったか」を比べるために、覚えておく |
| 引数 | `no`：SW の番号（0〜3）<br>`now`：今の SW の状態（1：押している、0：離している） |
| 戻り値 | なし |
| 変える変数 | `sw_old` |
| 呼び出す関数 | なし |
| 呼び出し元 | B10 `sw_init`、`sw_check` |
| 例 | sw_save(3, 1) → sw_old[3] が 1 |

手順：

1. sw_old[no] に now を入れる

#### B4　ボタンが押されているか読む（Lv2）

```c
short sw_read(short no)
```

| 項目 | 内容 |
|---|---|
| 目的 | このボタンは、押すと 0、離すと 1 になる。まぎらわしいので「押す ＝ 1」に直す |
| 引数 | `no`：SW の番号（0〜3） |
| 戻り値 | 1：押している、0：離している |
| 呼び出す関数 | `pin_read` |
| 呼び出し元 | `sw_check` |
| 例 | SW2 を押しているとき、sw_read(2) → 1 |

手順：

1. もし pin_read(PIN_SW0 + no) が 0 なら、1 を返す
2. そうでなければ、0 を返す

#### B5　前と変わったか調べる（Lv2）

```c
short sw_is_changed(short no, short now)
```

| 項目 | 内容 |
|---|---|
| 目的 | 「押した瞬間」を見つける第一歩 |
| 引数 | `no`：SW の番号（0〜3）<br>`now`：今の SW の状態（1：押している、0：離している） |
| 戻り値 | 1：変わった、0：同じ |
| 読む変数 | `sw_old` |
| 呼び出す関数 | なし |
| 呼び出し元 | `sw_check` |
| 例 | 覚えた値が 0、now が 1 → 1（変わった） |

手順：

1. もし now と sw_old[no] が違うなら、1 を返す
2. そうでなければ、0 を返す

#### B6　十分に続いたか調べる（Lv2）

```c
short sw_is_steady(short no)
```

| 項目 | 内容 |
|---|---|
| 目的 | 3 回（0.03 秒）続いたら、揺れではなく本当に押したと決める |
| 引数 | `no`：SW の番号（0〜3） |
| 戻り値 | 1：3 回以上続いた、0：まだ |
| 読む変数 | `sw_count` |
| 呼び出す関数 | なし |
| 呼び出し元 | `sw_check` |
| 例 | sw_count[0] が 3 → 1、2 → 0 |

手順：

1. もし sw_count[no] が STEADY_COUNT 以上なら、1 を返す
2. そうでなければ、0 を返す

#### B7　停止ボタンか調べる（Lv2）

```c
short is_stop_button(short no)
```

| 項目 | 内容 |
|---|---|
| 目的 | 停止ボタンだけは、再生中でも効かせる |
| 引数 | `no`：SW の番号（0〜3）。なければ `SW_NONE` |
| 戻り値 | 1：停止ボタン、0：それ以外 |
| 呼び出す関数 | なし |
| 呼び出し元 | E9 `play_must_stop`、E11 `do_ready` |
| 例 | 3 → 1、0 → 0 |

手順：

1. もし no が SW_STOP と等しいなら、1 を返す
2. そうでなければ、0 を返す

#### B8　ボタンの番号を曲に直す（Lv3）

```c
short sw_to_song(short no)
```

| 項目 | 内容 |
|---|---|
| 目的 | どのボタンがどの曲かを、ここだけで決める |
| 引数 | `no`：SW の番号（0〜3）。なければ `SW_NONE` |
| 戻り値 | 曲の番号。曲のボタンでなければ `SONG_NONE` |
| 呼び出す関数 | なし |
| 呼び出し元 | B9 `is_play_button`、E10 `do_wait`、F9 `is_song_chosen` |
| 例 | 0 → SONG_SOS、3 → SONG_NONE |

手順：

1. もし no が SW_SOS なら、SONG_SOS を返す
2. もし no が SW_OK なら、SONG_OK を返す
3. もし no が SW_BOTH なら、SONG_BOTH を返す
4. どれでもなければ、SONG_NONE を返す

#### B9　曲のボタンか調べる（Lv2）

```c
short is_play_button(short no)
```

| 項目 | 内容 |
|---|---|
| 目的 | 待機中に、曲のボタンのときだけ準備へ進む |
| 引数 | `no`：SW の番号（0〜3）。なければ `SW_NONE` |
| 戻り値 | 1：曲のボタン、0：それ以外 |
| 呼び出す関数 | B8 `sw_to_song` |
| 呼び出し元 | E10 `do_wait` |
| 例 | 0 → 1、3 → 0、SW_NONE → 0 |

手順：

1. もし sw_to_song(no) が SONG_NONE と等しいなら、0 を返す
2. そうでなければ、1 を返す

#### B10　4 個のボタンを最初の状態にする（Lv4）

```c
void sw_init(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 「押している（1）」から始めると、一度離すまで反応しない。押されたまま電源を入れても安全 |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | B3 `sw_save`、B1 `sw_count_clear` |
| 呼び出し元 | E5 `app_init` |
| 例 | 呼ぶと、4 個とも sw_old が 1、sw_count が 0 |

手順：

1. i を 0 から始めて、SW_COUNT より小さい間くり返す
   - くり返しの中で、sw_save(i, 1) を呼ぶ
   - くり返しの中で、sw_count_clear(i) を呼ぶ

#### B11　押されたボタンの番号を探す（Lv4）

```c
short sw_find(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 4 個を順番に調べて「何番が押された」を 1 つの答えにする |
| 引数 | なし |
| 戻り値 | 押された SW の番号。なければ `SW_NONE`。同時なら番号の大きい方 |
| 呼び出す関数 | `sw_check` |
| 呼び出し元 | `app_tick` |
| 例 | SW1 を押した瞬間 → 1、何もなし → SW_NONE |

手順：

1. i を 0 から始めて、SW_COUNT より小さい間くり返す
   - くり返しの中で、もし sw_check(i) が 1 なら、result に i を入れる
2. くり返しが終わったら、result を返す（途中で返さない）

---

### C 曲

`song.c`：モールス信号の並びと、点や線の長さを用意する。

#### C1　SOS の並びを書く（Lv1）

```c
static const short SOS_DATA[]
```

| 項目 | 内容 |
|---|---|
| 目的 | 信号 1 の中身。短点 3、長点 3、短点 3 |
| 使う側 | C4 `song_length`、C5 `song_part` |
| 例 | `... --- ...` → 部品は 17 個 |

手順：

1. S を並べる：DOT, GAP, DOT, GAP, DOT,
2. 文字の間を入れる：CHAR_GAP,
3. O を並べる：DASH, GAP, DASH, GAP, DASH,
4. 文字の間を入れる：CHAR_GAP,
5. もう一度 S を並べる（最後はカンマなし）

#### C2　OK の並びを書く（Lv1）

```c
static const short OK_DATA[]
```

| 項目 | 内容 |
|---|---|
| 目的 | 信号 2 の中身。O は長・長・長、K は長・短・長 |
| 使う側 | C4 `song_length`、C5 `song_part` |
| 例 | `--- -.-` → 部品は 11 個 |

手順：

1. O を並べる（C1 と同じ）
2. 文字の間を入れる：CHAR_GAP,
3. K を並べる：DASH, GAP, DOT, GAP, DASH（最後はカンマなし）

#### C3　SOS と OK をつなげて書く（Lv1）

```c
static const short BOTH_DATA[]
```

| 項目 | 内容 |
|---|---|
| 目的 | 信号 1 ＋ 2 の中身。1 本につなげるので、特別な処理がいらない |
| 使う側 | C4 `song_length`、C5 `song_part` |
| 例 | SOS、信号の間、OK → 部品は 29 個 |

手順：

1. SOS の並びを書く（C1 と同じ。最後にカンマを付ける）
2. 信号の間を入れる：SONG_GAP,
3. OK の並びを書く（C2 と同じ）

#### C4　曲の部品の数を返す（Lv3）

```c
short song_length(short song)
```

| 項目 | 内容 |
|---|---|
| 目的 | どこまで進んだら曲が終わりかを知るため |
| 引数 | `song`：曲の番号。`SONG_NONE` でもよい |
| 戻り値 | 部品の数（17・11・29）。曲がなければ 0 |
| 呼び出す関数 | C1 `SOS_DATA`、C2 `OK_DATA`、C3 `BOTH_DATA` |
| 呼び出し元 | C9 `song_total_units`、D9 `play_is_end` |
| 例 | SONG_SOS → 17、SONG_NONE → 0 |

手順：

1. もし song が SONG_SOS なら、SOS_LENGTH を返す
2. もし song が SONG_OK なら、OK_LENGTH を返す
3. もし song が SONG_BOTH なら、BOTH_LENGTH を返す
4. どれでもなければ、0 を返す

#### C5　曲の n 番目の部品を返す（Lv3）

```c
short song_part(short song, short n)
```

| 項目 | 内容 |
|---|---|
| 目的 | 再生する人が「次は何？」と聞けるようにする |
| 引数 | `song`：曲の番号（`SONG_SOS`・`SONG_OK`・`SONG_BOTH`）<br>`n`：何番目の部品か（0 から数える。曲の長さより小さいこと） |
| 戻り値 | 部品。曲がなければ `GAP` |
| 呼び出す関数 | C1 `SOS_DATA`、C2 `OK_DATA`、C3 `BOTH_DATA` |
| 呼び出し元 | C9 `song_total_units`、D4 `play_now_part` |
| 例 | song_part(SONG_SOS, 0) → DOT |

手順：

1. もし song が SONG_SOS なら、SOS_DATA[n] を返す
2. もし song が SONG_OK なら、OK_DATA[n] を返す
3. もし song が SONG_BOTH なら、BOTH_DATA[n] を返す
4. どれでもなければ、GAP を返す

#### C6　部品の長さを返す（Lv3）

```c
short part_units(short part)
```

| 項目 | 内容 |
|---|---|
| 目的 | モールス信号の決まり。長点は短点の 3 倍の長さ |
| 引数 | `part`：部品（`DOT`・`DASH`・`GAP`・`CHAR_GAP`・`SONG_GAP`） |
| 戻り値 | 長さ（1・3・7 単位） |
| 呼び出す関数 | なし |
| 呼び出し元 | C7 `part_ticks`、C9 `song_total_units` |
| 例 | DOT → 1、DASH → 3、SONG_GAP → 7 |

手順：

1. もし part が DASH なら、3 を返す
2. もし part が CHAR_GAP なら、3 を返す
3. もし part が SONG_GAP なら、7 を返す
4. どれでもなければ（DOT と GAP）、1 を返す

#### C7　部品の長さを時間に直す（Lv1）

```c
short part_ticks(short part)
```

| 項目 | 内容 |
|---|---|
| 目的 | プログラムは 0.01 秒ごとに動く。「何回分か」に直して使う |
| 引数 | `part`：部品（`DOT`・`DASH`・`GAP`・`CHAR_GAP`・`SONG_GAP`） |
| 戻り値 | 長さ（回数。1 回 0.01 秒） |
| 呼び出す関数 | C6 `part_units` |
| 呼び出し元 | D5 `play_load` |
| 例 | DOT → 20 回（0.2 秒）、DASH → 60 回（0.6 秒） |

手順：

1. part_units(part) に UNIT_TICKS を掛けた値を返す

#### C8　光る部品か調べる（Lv3）

```c
short part_is_light(short part)
```

| 項目 | 内容 |
|---|---|
| 目的 | 短点と長点は「走って光る」、ほかは「止まって消える」 |
| 引数 | `part`：部品（`DOT`・`DASH`・`GAP`・`CHAR_GAP`・`SONG_GAP`） |
| 戻り値 | 1：光る（短点・長点）、0：光らない |
| 呼び出す関数 | なし |
| 呼び出し元 | D11 `play_show` |
| 例 | DOT → 1、DASH → 1、GAP → 0 |

手順：

1. もし part が DOT なら、1 を返す
2. もし part が DASH なら、1 を返す
3. どちらでもなければ、0 を返す

#### C9　曲全体の長さを足し算する（Lv4）

```c
short song_total_units(short song)
```

| 項目 | 内容 |
|---|---|
| 目的 | C1〜C3 の並べ間違いを見つける点検用。走行には使わない |
| 引数 | `song`：曲の番号（`SONG_SOS`・`SONG_OK`・`SONG_BOTH`） |
| 戻り値 | 長さの合計（単位） |
| 呼び出す関数 | C4 `song_length`、C6 `part_units`、C5 `song_part` |
| 呼び出し元 | 点検用（テストからだけ使う） |
| 例 | SONG_SOS → 27、SONG_OK → 23、SONG_BOTH → 57 |

手順：

1. n を 0 から始めて、song_length(song) より小さい間くり返す
   - くり返しの中で、total に part_units(song_part(song, n)) を足す
2. くり返しが終わったら、total を返す

---

### D 再生

`player.c`：曲を先頭から 1 つずつ進める。

#### D1　再生する曲を覚える（Lv1）

```c
void play_set_song(short song)
```

| 項目 | 内容 |
|---|---|
| 目的 | どの曲を再生中かを、ほかの関数が見られるようにする |
| 引数 | `song`：曲の番号（`SONG_SOS`・`SONG_OK`・`SONG_BOTH`） |
| 戻り値 | なし |
| 変える変数 | `play_song` |
| 呼び出す関数 | なし |
| 呼び出し元 | D3 `play_start` |
| 例 | play_set_song(SONG_OK) → play_song が SONG_OK |

手順：

1. play_song に song を入れる

#### D2　再生の位置を先頭に戻す（Lv1）

```c
void play_reset(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 2 回目の再生も、必ず曲の最初から始める |
| 引数 | なし |
| 戻り値 | なし |
| 変える変数 | `play_pos`、`play_left`、`play_time` |
| 呼び出す関数 | なし |
| 呼び出し元 | D3 `play_start` |
| 例 | 呼ぶと、play_pos・play_left・play_time が 0 |

手順：

1. play_pos に 0 を入れる（何番目の部品か）
2. play_left に 0 を入れる（今の部品の残り時間）
3. play_time に 0 を入れる（始めてからの時間）

#### D3　再生を始める準備をする（Lv1）

```c
void play_start(short song)
```

| 項目 | 内容 |
|---|---|
| 目的 | 「曲を覚える」と「先頭に戻す」をまとめる |
| 引数 | `song`：曲の番号（`SONG_SOS`・`SONG_OK`・`SONG_BOTH`） |
| 戻り値 | なし |
| 呼び出す関数 | D1 `play_set_song`、D2 `play_reset` |
| 呼び出し元 | E4 `go_play` |
| 例 | play_start(SONG_SOS) → SOS の先頭になる |

手順：

1. play_set_song(song) を呼ぶ
2. play_reset を呼ぶ

#### D4　今の部品を返す（Lv1）

```c
short play_now_part(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 「今は点？ 線？ 休み？」を答える |
| 引数 | なし |
| 戻り値 | 今の部品 |
| 読む変数 | `play_song`、`play_pos` |
| 呼び出す関数 | C5 `song_part` |
| 呼び出し元 | D5 `play_load`、D11 `play_show` |
| 例 | SOS の先頭なら DOT |

手順：

1. song_part(play_song, play_pos) の値を返す

#### D5　今の部品の長さを、残り時間に入れる（Lv1）

```c
void play_load(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | キッチンタイマーをセットするのと同じ |
| 引数 | なし |
| 戻り値 | なし |
| 変える変数 | `play_left` |
| 呼び出す関数 | C7 `part_ticks`、D4 `play_now_part` |
| 呼び出し元 | D7 `play_load_if_empty` |
| 例 | 今が DOT → play_left が 20 |

手順：

1. play_left に part_ticks(play_now_part()) の値を入れる

#### D6　時間を 1 つ進める（Lv1）

```c
void play_count(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 残り時間を減らし、始めてからの時間を増やす |
| 引数 | なし |
| 戻り値 | なし |
| 読む変数 | `play_left`、`play_time` |
| 変える変数 | `play_left`、`play_time` |
| 呼び出す関数 | なし |
| 呼び出し元 | D12 `play_tick` |
| 例 | 残り 20、経過 0 → 残り 19、経過 1 |

手順：

1. play_left を 1 減らす
2. play_time を 1 増やす

#### D7　残り時間が 0 のときだけ、セットする（Lv2）

```c
void play_load_if_empty(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 新しい部品に入ったときだけ、1 回セットする |
| 引数 | なし |
| 戻り値 | なし |
| 読む変数 | `play_left` |
| 呼び出す関数 | D5 `play_load` |
| 呼び出し元 | D12 `play_tick` |
| 例 | 残り 0 → セットする、残り 5 → 何もしない |

手順：

1. もし play_left が 0 なら、play_load を呼ぶ

#### D8　残り時間が 0 になったら、次の部品へ（Lv2）

```c
void play_next_if_done(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 点が終わったら休み、休みが終わったら次の点、と進める |
| 引数 | なし |
| 戻り値 | なし |
| 読む変数 | `play_pos`、`play_left` |
| 変える変数 | `play_pos` |
| 呼び出す関数 | なし |
| 呼び出し元 | D12 `play_tick` |
| 例 | 残り 0 → play_pos が 1 増える、残り 5 → そのまま |

手順：

1. もし play_left が 0 なら、play_pos を 1 増やす

#### D9　曲が終わったか調べる（Lv2）

```c
short play_is_end(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 最後の部品の次まで来たら、再生を終える |
| 引数 | なし |
| 戻り値 | 1：終わった、0：まだ |
| 読む変数 | `play_song`、`play_pos` |
| 呼び出す関数 | C4 `song_length` |
| 呼び出し元 | E9 `play_must_stop` |
| 例 | OK（11 個）で play_pos が 11 → 1、10 → 0 |

手順：

1. もし play_pos が song_length(play_song) 以上なら、1 を返す
2. そうでなければ、0 を返す

#### D10　長すぎないか調べる（Lv2）

```c
short play_is_too_long(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 曲の並びを間違えても、15 秒で必ず止めるための保険 |
| 引数 | なし |
| 戻り値 | 1：15 秒以上たった、0：まだ |
| 読む変数 | `play_time` |
| 呼び出す関数 | なし |
| 呼び出し元 | E9 `play_must_stop` |
| 例 | play_time が 1500 → 1、1499 → 0 |

手順：

1. もし play_time が MAX_PLAY_TICKS 以上なら、1 を返す
2. そうでなければ、0 を返す

#### D11　今の部品に合わせて、光と車輪を動かす（Lv2）

```c
void play_show(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 点と線なら走って光る。休みなら止まって消える |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | C8 `part_is_light`、D4 `play_now_part`、A14 `show_run`、A12 `show_stop`、F13 `morse_lamps_show` |
| 呼び出し元 | D12 `play_tick` |
| 例 | 今が DOT → 前進して、橙と短点の LED が点灯 |

手順：

1. もし part_is_light(play_now_part()) が 1 なら、show_run を呼ぶ
2. そうでなければ、show_stop を呼ぶ
3. morse_lamps_show(play_now_part()) を呼ぶ（短点か長点の LED）

#### D12　再生を 0.01 秒分だけ進める（Lv1）

```c
void play_tick(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | D7・D11・D6・D8 を、正しい順番で 1 回ずつ呼ぶ |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | D7 `play_load_if_empty`、D11 `play_show`、D6 `play_count`、D8 `play_next_if_done` |
| 呼び出し元 | E12 `do_play` |
| 例 | 20 回呼ぶと、SOS の最初の点が終わる |

手順：

1. play_load_if_empty を呼ぶ（セットする）
2. play_show を呼ぶ（見せる）
3. play_count を呼ぶ（時間を進める）
4. play_next_if_done を呼ぶ（次へ）

---

### E 進行

`app.c`：待つ → 準備する → 再生する、の順番を決める。

#### E1　タイマを 1 増やす（Lv1）

```c
void app_timer_up(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 準備を始めてからの時間を数える |
| 引数 | なし |
| 戻り値 | なし |
| 読む変数 | `app_timer` |
| 変える変数 | `app_timer` |
| 呼び出す関数 | なし |
| 呼び出し元 | E11 `do_ready` |
| 例 | app_timer が 5 → 6 |

手順：

1. app_timer を 1 増やす

#### E2　「待機」に切り替える（Lv1）

```c
void go_wait(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 再生が終わったり、止められたりしたら、ここへ戻る |
| 引数 | なし |
| 戻り値 | なし |
| 変える変数 | `app_state`、`app_timer` |
| 呼び出す関数 | なし |
| 呼び出し元 | E5 `app_init`、E11 `do_ready`、E12 `do_play`、`app_tick` |
| 例 | 呼ぶと app_state が STATE_WAIT、app_timer が 0 |

手順：

1. app_state に STATE_WAIT を入れる
2. app_timer に 0 を入れる

#### E3　「準備」に切り替える（Lv1）

```c
void go_ready(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | いきなり走ると危ないので、1 秒待つ状態を作る |
| 引数 | なし |
| 戻り値 | なし |
| 変える変数 | `app_state`、`app_timer` |
| 呼び出す関数 | なし |
| 呼び出し元 | E10 `do_wait` |
| 例 | 呼ぶと app_state が STATE_READY、app_timer が 0 |

手順：

1. app_state に STATE_READY を入れる
2. app_timer に 0 を入れる

#### E4　「再生」に切り替える（Lv1）

```c
void go_play(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 選んだ曲を先頭にセットしてから、再生を始める |
| 引数 | なし |
| 戻り値 | なし |
| 読む変数 | `app_song` |
| 変える変数 | `app_state`、`app_timer` |
| 呼び出す関数 | D3 `play_start` |
| 呼び出し元 | E11 `do_ready` |
| 例 | 呼ぶと app_state が STATE_PLAY、曲は先頭 |

手順：

1. play_start(app_song) を呼ぶ
2. app_state に STATE_PLAY を入れる
3. app_timer に 0 を入れる

#### E5　電源を入れた直後の準備をする（Lv1）

```c
void app_init(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | ボタンを最初の状態にして、待機から始める |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | B10 `sw_init`、E2 `go_wait` |
| 呼び出し元 | `main` |
| 例 | 呼ぶと、待機の状態になる |

手順：

1. sw_init を呼ぶ
2. go_wait を呼ぶ

#### E6　準備の 1 秒が終わったか調べる（Lv2）

```c
short ready_is_over(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 走り出すタイミングを決める |
| 引数 | なし |
| 戻り値 | 1：1 秒たった、0：まだ |
| 読む変数 | `app_timer` |
| 呼び出す関数 | なし |
| 呼び出し元 | E11 `do_ready` |
| 例 | app_timer が 100 → 1、99 → 0 |

手順：

1. もし app_timer が READY_TICKS 以上なら、1 を返す
2. そうでなければ、0 を返す

#### E7　点滅の「点く番」か調べる（Lv2）

```c
short blink_is_on(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 時間を 10 で割った答えが偶数なら点灯、奇数なら消灯。0.1 秒ごとに入れ替わる |
| 引数 | なし |
| 戻り値 | 1：点く番、0：消える番 |
| 読む変数 | `app_timer` |
| 呼び出す関数 | なし |
| 呼び出し元 | E8 `show_ready` |
| 例 | app_timer が 0〜9 → 1、10〜19 → 0、20〜29 → 1 |

手順：

1. もし (app_timer / BLINK_TICKS) % 2 が 0 なら、1 を返す
2. そうでなければ、0 を返す

#### E8　準備中の点滅を見せる（Lv2）

```c
void show_ready(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 「もうすぐ走ります」と周りに知らせる |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | E7 `blink_is_on`、A13 `show_wait`、A12 `show_stop` |
| 呼び出し元 | E11 `do_ready` |
| 例 | 点く番 → 緑が点灯、消える番 → 消灯 |

手順：

1. もし blink_is_on() が 1 なら、show_wait を呼ぶ（緑が点く）
2. そうでなければ、show_stop を呼ぶ（消える）

#### E9　再生を止める理由があるか調べる（Lv3）

```c
short play_must_stop(short button)
```

| 項目 | 内容 |
|---|---|
| 目的 | 止める理由は 3 つ。どれか 1 つでも当てはまれば止める |
| 引数 | `button`：押された SW の番号。なければ `SW_NONE` |
| 戻り値 | 1：止める、0：続ける |
| 呼び出す関数 | B7 `is_stop_button`、D9 `play_is_end`、D10 `play_is_too_long` |
| 呼び出し元 | E12 `do_play` |
| 例 | 停止ボタン → 1、曲の途中で何もなし → 0 |

手順：

1. もし is_stop_button(button) が 1 なら、1 を返す（停止ボタン）
2. もし play_is_end() が 1 なら、1 を返す（曲の終わり）
3. もし play_is_too_long() が 1 なら、1 を返す（長すぎ）
4. どれでもなければ、0 を返す

#### E10　待機中の仕事をする（Lv2）

```c
void do_wait(short button)
```

| 項目 | 内容 |
|---|---|
| 目的 | 緑を点けて待ち、曲のボタンが押されたら準備へ進む |
| 引数 | `button`：押された SW の番号。なければ `SW_NONE` |
| 戻り値 | なし |
| 変える変数 | `app_song` |
| 呼び出す関数 | A13 `show_wait`、B9 `is_play_button`、B8 `sw_to_song`、E3 `go_ready` |
| 呼び出し元 | `app_tick` |
| 例 | SW1 → 曲を OK にして、準備へ |

手順：

1. show_wait を呼ぶ
2. もし is_play_button(button) が 1 なら、次の 2 つをする
   - app_song に sw_to_song(button) の値を入れる
   - go_ready を呼ぶ

#### E11　準備中の仕事をする（Lv3）

```c
void do_ready(short button)
```

| 項目 | 内容 |
|---|---|
| 目的 | 点滅しながら 1 秒待つ。停止ボタンなら、走らずに戻る |
| 引数 | `button`：押された SW の番号。なければ `SW_NONE` |
| 戻り値 | なし |
| 呼び出す関数 | E8 `show_ready`、E1 `app_timer_up`、E6 `ready_is_over`、E4 `go_play`、B7 `is_stop_button`、E2 `go_wait` |
| 呼び出し元 | `app_tick` |
| 例 | 停止ボタン → 待機へ、1 秒たった → 再生へ |

手順：

1. show_ready を呼ぶ
2. app_timer_up を呼ぶ
3. もし ready_is_over() が 1 なら、go_play を呼ぶ
4. もし is_stop_button(button) が 1 なら、go_wait を呼ぶ（停止を優先するので最後に書く）

#### E12　再生中の仕事をする（Lv2）

```c
void do_play(short button)
```

| 項目 | 内容 |
|---|---|
| 目的 | 止める理由があれば止め、なければ曲を進める |
| 引数 | `button`：押された SW の番号。なければ `SW_NONE` |
| 戻り値 | なし |
| 呼び出す関数 | E9 `play_must_stop`、A12 `show_stop`、E2 `go_wait`、D12 `play_tick` |
| 呼び出し元 | `app_tick` |
| 例 | 停止ボタン → 止まって待機へ |

手順：

1. もし play_must_stop(button) が 1 なら、次の 2 つをする
   - show_stop を呼ぶ
   - go_wait を呼ぶ
2. そうでなければ、play_tick を呼ぶ

#### E13　0.01 秒待つ（Lv4）

```c
void wait_tick(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | コンピュータは速すぎるので、何もしない繰り返しで時間をつぶす |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | なし |
| 呼び出し元 | `main` |
| 例 | 約 0.01 秒後に戻る（実機で時間を測る） |

手順：

1. i を 0 から始めて、WAIT_LOOP より小さい間くり返す（中身は ; だけ）

---

### F ランプ

`lamp.c`：ブレッドボードの LED 6 個を、ボタンと符号に合わせて光らせる。

#### F1　短点の LED を点ける（Lv1）

```c
void dot_lamp_on(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 「今は短い点」だと、光る場所で見せる |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write` |
| 呼び出し元 | F13 `morse_lamps_show` |
| 例 | 呼ぶと LED1 が点く |

手順：

1. 端子 PIN_DOT に 0 を出す（0 で点く）

#### F2　短点の LED を消す（Lv1）

```c
void dot_lamp_off(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 点が終わったら消す |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write` |
| 呼び出し元 | F5 `morse_lamps_off` |
| 例 | 呼ぶと LED1 が消える |

手順：

1. 端子 PIN_DOT に 1 を出す（1 で消える）

#### F3　長点の LED を点ける（Lv1）

```c
void dash_lamp_on(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 「今は長い線」だと、光る場所で見せる |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write` |
| 呼び出し元 | F13 `morse_lamps_show` |
| 例 | 呼ぶと LED3 が点く |

手順：

1. 端子 PIN_DASH に 0 を出す（0 で点く）

#### F4　長点の LED を消す（Lv1）

```c
void dash_lamp_off(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 線が終わったら消す |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write` |
| 呼び出し元 | F5 `morse_lamps_off` |
| 例 | 呼ぶと LED3 が消える |

手順：

1. 端子 PIN_DASH に 1 を出す（1 で消える）

#### F5　短点と長点の LED を両方消す（Lv1）

```c
void morse_lamps_off(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 休みのときや、止まったときに、まとめて消す |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | F2 `dot_lamp_off`、F4 `dash_lamp_off` |
| 呼び出し元 | A12 `show_stop`、F13 `morse_lamps_show` |
| 例 | 呼ぶと LED1 も LED3 も消える |

手順：

1. dot_lamp_off を呼ぶ
2. dash_lamp_off を呼ぶ

#### F6　ボタンの LED を点ける（Lv1）

```c
void sw_lamp_on(short no)
```

| 項目 | 内容 |
|---|---|
| 目的 | ボタン 1 個に LED 1 個。番号を足すだけで、4 個を 1 つの関数で扱える |
| 引数 | `no`：SW の番号（0〜3） |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write` |
| 呼び出し元 | F11 `sw_lamp_show` |
| 例 | sw_lamp_on(0) → LED4、sw_lamp_on(3) → LED7 が点く |

手順：

1. 端子 PIN_LAMP0 + no に 0 を出す（0 で点く）

#### F7　ボタンの LED を消す（Lv1）

```c
void sw_lamp_off(short no)
```

| 項目 | 内容 |
|---|---|
| 目的 | 選ばれていないボタンの LED を消す |
| 引数 | `no`：SW の番号（0〜3） |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write` |
| 呼び出し元 | F11 `sw_lamp_show` |
| 例 | sw_lamp_off(1) → LED5 が消える |

手順：

1. 端子 PIN_LAMP0 + no に 1 を出す（1 で消える）

#### F8　ボタンが今押されているか調べる（Lv2）

```c
short is_sw_down(short no)
```

| 項目 | 内容 |
|---|---|
| 目的 | 押している間だけ光らせて、「押せた」という手ごたえを出す |
| 引数 | `no`：SW の番号（0〜3） |
| 戻り値 | 1：押している、0：離している |
| 読む変数 | `sw_old` |
| 呼び出す関数 | なし |
| 呼び出し元 | F10 `sw_lamp_must_on` |
| 例 | sw_old[2] が 1 → 1、0 → 0 |

手順：

1. もし sw_old[no] が 1 なら、1 を返す
2. そうでなければ、0 を返す

#### F9　そのボタンの曲が選ばれているか調べる（Lv3）

```c
short is_song_chosen(short no)
```

| 項目 | 内容 |
|---|---|
| 目的 | 手を離したあとも、「今どの曲か」を光で見せ続ける |
| 引数 | `no`：SW の番号（0〜3） |
| 戻り値 | 1：選ばれている、0：選ばれていない |
| 読む変数 | `app_state`、`app_song` |
| 呼び出す関数 | B8 `sw_to_song` |
| 呼び出し元 | F10 `sw_lamp_must_on` |
| 例 | OK を再生中 → SW1 は 1、SW0 は 0。待機中はどれも 0 |

手順：

1. もし app_state が STATE_WAIT なら、0 を返す（待機中は曲がない）
2. もし sw_to_song(no) が app_song と等しいなら、1 を返す
3. どちらでもなければ、0 を返す

#### F10　ボタンの LED を点ける理由があるか調べる（Lv3）

```c
short sw_lamp_must_on(short no)
```

| 項目 | 内容 |
|---|---|
| 目的 | 理由は 2 つ。「押している」か「その曲が選ばれている」。どちらかなら点ける |
| 引数 | `no`：SW の番号（0〜3） |
| 戻り値 | 1：点ける、0：消す |
| 呼び出す関数 | F8 `is_sw_down`、F9 `is_song_chosen` |
| 呼び出し元 | F11 `sw_lamp_show` |
| 例 | 押している → 1、選ばれている → 1、どちらでもない → 0 |

手順：

1. もし is_sw_down(no) が 1 なら、1 を返す
2. もし is_song_chosen(no) が 1 なら、1 を返す
3. どちらでもなければ、0 を返す

#### F11　ボタン 1 個分の LED を、点けるか消すかする（Lv2）

```c
void sw_lamp_show(short no)
```

| 項目 | 内容 |
|---|---|
| 目的 | F10 の答えを、実際の光に変える |
| 引数 | `no`：SW の番号（0〜3） |
| 戻り値 | なし |
| 呼び出す関数 | F10 `sw_lamp_must_on`、F6 `sw_lamp_on`、F7 `sw_lamp_off` |
| 呼び出し元 | F12 `sw_lamps_show` |
| 例 | 理由がある → 点く、ない → 消える |

手順：

1. もし sw_lamp_must_on(no) が 1 なら、sw_lamp_on(no) を呼ぶ
2. そうでなければ、sw_lamp_off(no) を呼ぶ

#### F12　4 個のボタンの LED を全部見直す（Lv4）

```c
void sw_lamps_show(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 0.01 秒ごとに 4 個とも見直すので、消し忘れが起きない |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | F11 `sw_lamp_show` |
| 呼び出し元 | `app_tick` |
| 例 | SOS の再生中 → LED4 だけが点く |

手順：

1. i を 0 から始めて、SW_COUNT より小さい間くり返す
   - くり返しの中で、sw_lamp_show(i) を呼ぶ

#### F13　部品に合わせて、短点か長点の LED を点ける（Lv3）

```c
void morse_lamps_show(short part)
```

| 項目 | 内容 |
|---|---|
| 目的 | 今の部品が点か線かを、違う LED で見せる |
| 引数 | `part`：部品（`DOT`・`DASH`・`GAP`・`CHAR_GAP`・`SONG_GAP`） |
| 戻り値 | なし |
| 呼び出す関数 | F5 `morse_lamps_off`、F1 `dot_lamp_on`、F3 `dash_lamp_on` |
| 呼び出し元 | D11 `play_show` |
| 例 | DOT → LED1、DASH → LED3、GAP → 両方消える |

手順：

1. morse_lamps_off を呼ぶ（まず両方消す）
2. もし part が DOT なら、dot_lamp_on を呼ぶ
3. もし part が DASH なら、dash_lamp_on を呼ぶ

---

## 6. 完成済みの関数

担当者は作らない。呼び出すときの決まりだけを示す。

| 関数 | ファイル | 引数 | 戻り値 | すること |
|---|---|---|---|---|
| `void hw_init(void)` | `pin.c` | なし | なし | ウォッチドッグタイマを止め、端子の値と向きを決める |
| `void pin_write(short pin, short value)` | `pin.c` | 端子の番号、0 か 1 | なし | 1 本の端子だけに 0 か 1 を出す。ほかの端子は変えない |
| `short pin_read(short pin)` | `pin.c` | 端子の番号 | 0 か 1 | 端子の値を読む。P50〜P53 以外は 1 を返す |
| `short sw_check(short no)` | `button.c` | SW の番号（0〜3） | 1：押した瞬間、0：それ以外 | SW 1 個のチャタリングを取り除く |
| `void app_tick(void)` | `app.c` | なし | なし | 0.01 秒分の仕事をまとめて行う |
| `void main(void)` | `main.c` | なし | なし | 初期化し、`app_tick` と `wait_tick` をくり返す |

端子の番号は、ポートとビットを並べた 2 けたの数にする（P60 → 60、P11 → 11）。`pin_write` で使えるのは P11、P14〜P17、P30〜P33、P60〜P62、P64、P70。

### `sw_check` の手順

1. `sw_read` で今の状態を読む。
2. 覚えている状態と同じなら、回数を 0 に戻して 0 を返す。
3. 違うなら、回数を 1 増やす。3 回未満なら 0 を返す。
4. 3 回続いたら、今の状態を覚え、回数を 0 に戻し、今の状態を返す（押したなら 1、離したなら 0）。

| 呼び出し | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| 今の状態 | 0 | 1 | 0 | 1 | 1 | 1 | 1 |
| 続いた回数 | 0 | 1 | 0 | 1 | 2 | 3 → 0 | 0 |
| 戻り値 | 0 | 0 | 0 | 0 | 0 | **1** | 0 |

2 回目の「1」はノイズなので無視され、4〜6 回目で押したと決まる。

---

## 7. 異常なときの動き

| 起きること | 動き | 守っている関数 |
|---|---|---|
| 曲の並びが長すぎる | 15 秒で停止し、待機へ戻る | D10、E9、E12 |
| 状態が想定外の値になった | 停止し、待機へ戻る | `app_tick` |
| SW が揺れる（チャタリング） | 3 回続くまで無視する | B6、`sw_check` |
| SW を押したまま電源を入れた | 一度離すまで反応しない | B10 |
| 複数の SW を同時に押した | 番号の大きい方を選ぶ。停止（SW3）が最優先 | B11 |
| 曲の番号がない | 長さを 0 とし、すぐに終わる | C4、D9 |
| 使わない端子に書こうとした | ほかのポート（1・3・6・7 以外）は何もしない | `pin_write` |

**対応できないもの**：プログラム自体が止まった場合と、SW3 の線が抜けた場合は、停止ボタンが効かない。電源スイッチで止める。

---

## 8. テストとの対応

関数ごとのテストは、番号が関数と同じ（A1 のテストは `make one ID=A1`）。E13 は実機で時間を測る。

全員の関数をつないだテストは次の 9 つ。

| 番号 | 確かめること | 合格の条件 |
|---|---|---|
| Z1 | SW0 で SOS | 全体 5.4 秒、走行 3.0 秒。終わったあとは動かない |
| Z2 | SW1 で OK | 全体 4.6 秒、走行 3.2 秒。終わったあとは動かない |
| Z3 | SW2 で SOS ＋ OK | 全体 11.4 秒、走行 6.2 秒。終わったあとは動かない |
| Z4 | 10 分間の放置 | 一度も動かず、緑の LED が点灯 |
| Z5 | 再生中のいろいろな時点で SW3 | 5 回（0.05 秒）以内に停止し、そのまま動かない |
| Z6 | 再生中に SW1 | 無視して、元の曲を続ける |
| Z7 | SW を押したまま電源を入れる | 走り出さない |
| Z8 | SW2 の再生中の LED | 短点・長点・SW の LED が、符号と曲に合う |
| Z9 | SW を押したときの LED | 押した SW の LED が光る。選んだ曲の LED は、離しても光る |

---

[← 前の文書：関数の割り振り表](03_function_assignment.md) ｜ [目次](../README.md) ｜ [次の文書：回路設計書 →](05_circuit_design.md)
