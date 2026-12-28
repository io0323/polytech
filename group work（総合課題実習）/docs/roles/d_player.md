# D 担当：再生

[WBS](../05_wbs.md) ｜ [詳細設計書](../03_detailed_design.md) ｜ [目次](../../README.md)

**表：文書情報表**

| 項目 | 内容 |
|---|---|
| 氏名 | |
| 作るファイル | `exercise/player.c`（15 個） |
| 役割 | モールス信号を 1 部品ずつ進め、10 回くり返す |
| リクエスト | 「このモールス信号を 0.01 秒分進めて」 |
| レスポンス | A と F へ「走って」「光って」の指示 |
| WBS | 2.4（3〜4 日目） |

---

## 1. 作業の一覧

上から順に作る。「日」は、合格させる目安の日。

**表：作業一覧表（チェックリスト）**

| 番号 | Lv | 名前 | すること | 日 | 合格 |
|---|---|---|---|---|---|
| D1 | 1 | `play_set_song` | 再生するモールス信号を覚える | 3〜4 | ☐ |
| D2 | 1 | `play_reset` | 再生の位置を先頭に戻す | 3〜4 | ☐ |
| D3 | 1 | `play_start` | 再生を始める準備をする | 3〜4 | ☐ |
| D4 | 1 | `play_now_part` | 今の部品を返す | 3〜4 | ☐ |
| D5 | 1 | `play_load` | 今の部品の長さを、残り時間に入れる | 3〜4 | ☐ |
| D6 | 1 | `play_count` | 時間を 1 つ進める | 3〜4 | ☐ |
| D7 | 2 | `play_load_if_empty` | 残り時間が 0 のときだけ、セットする | 4 | ☐ |
| D8 | 2 | `play_next_if_done` | 残り時間が 0 になったら、次の部品へ | 4 | ☐ |
| D9 | 2 | `play_is_song_end` | 1 回分が終わったか調べる | 4 | ☐ |
| D10 | 2 | `play_is_too_long` | 長すぎないか調べる | 4 | ☐ |
| D11 | 2 | `play_show` | 今の部品に合わせて、光と車輪を動かす | 4 | ☐ |
| D12 | 1 | `play_tick` | 再生を 0.01 秒分だけ進める | 4 | ☐ |
| D13 | 1 | `play_next_round` | 次の回の先頭に戻る | 4 | ☐ |
| D14 | 2 | `play_next_round_if_end` | 1 回分が終わったら、次の回へ | 4 | ☐ |
| D15 | 2 | `play_run` | モールス信号に合わせて、前か後ろへ走る | 4 | ☐ |

### 作る手順

1. `vs2022/exercise.sln` を Visual Studio 2022 で開き、`player.c` を開く。
2. 自分の番号の「手順」のコメントのすぐ下に、C 言語を書く。
3. 「書けたら、この行を消す」とある行を消す。
4. Ctrl ＋ F5 で実行し、番号（例：D1）を入力して採点する。
5. `OK` が出たら、上の表の「合格」に印を付ける。

変数の型は `short` を使い、`int` は使わない。関数の名前と `( )` の中は変えない。

D2〜D5、D7、D9、D11〜D15 は、ほかの担当の関数も使う。正しく書いても、全員分がそろうまで `NG` になる。リーダー（L）に採点してもらう。

---

## 2. 関数の仕様

**表：関数仕様表（各関数とも同じ形）**

「手順」の 1 つが、コード 1 行か、`if` 1 つに当たる。

### D1　再生するモールス信号を覚える（Lv1）

```c
void play_set_song(short song)
```

| 項目 | 内容 |
|---|---|
| 目的 | どのモールス信号を再生中かを、ほかの関数が見られるようにする |
| 引数 | `song`：モールス信号の番号（`SONG_SOS`・`SONG_OK`） |
| 戻り値 | なし |
| 変える変数 | `play_song` |
| 呼び出す関数 | なし |
| 呼び出し元 | D3 `play_start` |
| 例 | play_set_song(SONG_OK) → play_song が SONG_OK |

手順：

1. play_song に song を入れる

### D2　再生の位置を先頭に戻す（Lv1）

```c
void play_reset(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 2 回目の再生も、必ずモールス信号の最初から始める |
| 引数 | なし |
| 戻り値 | なし |
| 変える変数 | `play_pos`、`play_left`、`play_time` |
| 呼び出す関数 | C3 `round_reset` |
| 呼び出し元 | D3 `play_start` |
| 例 | 呼ぶと、play_pos・play_left・play_time と、くり返しの回数が 0 |

手順：

1. play_pos に 0 を入れる（何番目の部品か）
2. play_left に 0 を入れる（今の部品の残り時間）
3. play_time に 0 を入れる（始めてからの時間）
4. round_reset を呼ぶ（くり返しの回数）

### D3　再生を始める準備をする（Lv1）

```c
void play_start(short song)
```

| 項目 | 内容 |
|---|---|
| 目的 | 前の再生の続きや、違うモールス信号にならないようにする |
| 引数 | `song`：モールス信号の番号（`SONG_SOS`・`SONG_OK`） |
| 戻り値 | なし |
| 呼び出す関数 | D1 `play_set_song`、D2 `play_reset` |
| 呼び出し元 | E4 `go_play` |
| 例 | play_start(SONG_SOS) → SOS の先頭になる |

手順：

1. play_set_song(song) を呼ぶ
2. play_reset を呼ぶ

### D4　今の部品を返す（Lv1）

```c
short play_now_part(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 今、光って走る部品かどうかを判断できるようにする |
| 引数 | なし |
| 戻り値 | 今の部品 |
| 読む変数 | `play_song`、`play_pos` |
| 呼び出す関数 | C5 `song_part` |
| 呼び出し元 | D5 `play_load`、D11 `play_show` |
| 例 | SOS の先頭なら DOT |

手順：

1. song_part(play_song, play_pos) の値を返す

### D5　今の部品の長さを、残り時間に入れる（Lv1）

```c
void play_load(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 部品の長さだけ、光と車輪の動きを続けられるようにする |
| 引数 | なし |
| 戻り値 | なし |
| 変える変数 | `play_left` |
| 呼び出す関数 | C7 `part_ticks`、D4 `play_now_part` |
| 呼び出し元 | D7 `play_load_if_empty` |
| 例 | 今が DOT → play_left が 20 |

手順：

1. play_left に part_ticks(play_now_part()) の値を入れる

### D6　時間を 1 つ進める（Lv1）

```c
void play_count(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 部品の終わりと、長すぎる再生を見つけられるようにする |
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

### D7　残り時間が 0 のときだけ、セットする（Lv2）

```c
void play_load_if_empty(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 部品の途中で、残り時間が元に戻らないようにする |
| 引数 | なし |
| 戻り値 | なし |
| 読む変数 | `play_left` |
| 呼び出す関数 | D5 `play_load` |
| 呼び出し元 | D12 `play_tick` |
| 例 | 残り 0 → セットする、残り 5 → 何もしない |

手順：

1. もし play_left が 0 なら、play_load を呼ぶ

### D8　残り時間が 0 になったら、次の部品へ（Lv2）

```c
void play_next_if_done(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 点、休み、次の点、と順番に進める |
| 引数 | なし |
| 戻り値 | なし |
| 読む変数 | `play_pos`、`play_left` |
| 変える変数 | `play_pos` |
| 呼び出す関数 | なし |
| 呼び出し元 | D12 `play_tick` |
| 例 | 残り 0 → play_pos が 1 増える、残り 5 → そのまま |

手順：

1. もし play_left が 0 なら、play_pos を 1 増やす

### D9　1 回分が終わったか調べる（Lv2）

```c
short play_is_song_end(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 次の回へ進む時点を見つける |
| 引数 | なし |
| 戻り値 | 1：1 回分が終わった、0：まだ |
| 読む変数 | `play_song`、`play_pos` |
| 呼び出す関数 | C4 `song_length` |
| 呼び出し元 | D14 `play_next_round_if_end` |
| 例 | OK（12 個）で play_pos が 12 → 1、11 → 0 |

手順：

1. もし play_pos が song_length(play_song) 以上なら、1 を返す
2. そうでなければ、0 を返す

### D10　長すぎないか調べる（Lv2）

```c
short play_is_too_long(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | モールス信号の並びを間違えても、75 秒で必ず止めるための保険 |
| 引数 | なし |
| 戻り値 | 1：75 秒以上たった、0：まだ |
| 読む変数 | `play_time` |
| 呼び出す関数 | なし |
| 呼び出し元 | E9 `play_must_stop` |
| 例 | play_time が 7500 → 1、7499 → 0 |

手順：

1. もし play_time が MAX_PLAY_TICKS 以上なら、1 を返す
2. そうでなければ、0 を返す

### D11　今の部品に合わせて、光と車輪を動かす（Lv2）

```c
void play_show(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | モールス信号の進み方を、光と車輪で見せる |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | C8 `part_is_light`、D4 `play_now_part`、D15 `play_run`、A12 `show_stop`、F9 `morse_lamps_show` |
| 呼び出し元 | D12 `play_tick` |
| 例 | SOS の DOT → 前進して、橙と LED4・LED5 が点灯 |

手順：

1. もし part_is_light(play_now_part()) が 1 なら、play_run を呼ぶ
2. そうでなければ、show_stop を呼ぶ
3. morse_lamps_show(play_now_part()) を呼ぶ（LED3〜LED6）

### D12　再生を 0.01 秒分だけ進める（Lv1）

```c
void play_tick(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 再生に必要な処理を、正しい順番で 1 回ずつ行う |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | D7 `play_load_if_empty`、D11 `play_show`、D6 `play_count`、D8 `play_next_if_done`、D14 `play_next_round_if_end` |
| 呼び出し元 | E12 `do_play` |
| 例 | 20 回呼ぶと、SOS の最初の点が終わる |

手順：

1. play_load_if_empty を呼ぶ（セットする）
2. play_show を呼ぶ（見せる）
3. play_count を呼ぶ（時間を進める）
4. play_next_if_done を呼ぶ（次へ）
5. play_next_round_if_end を呼ぶ（次の回へ）

### D13　次の回の先頭に戻る（Lv1）

```c
void play_next_round(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 同じモールス信号を、もう一度最初から出す |
| 引数 | なし |
| 戻り値 | なし |
| 変える変数 | `play_pos` |
| 呼び出す関数 | C10 `round_up` |
| 呼び出し元 | D14 `play_next_round_if_end` |
| 例 | play_pos が 12 → 0、くり返しの回数が 1 増える |

手順：

1. play_pos に 0 を入れる
2. round_up を呼ぶ

### D14　1 回分が終わったら、次の回へ（Lv2）

```c
void play_next_round_if_end(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | モールス信号の外の部品を読まないようにする |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | D9 `play_is_song_end`、D13 `play_next_round` |
| 呼び出し元 | D12 `play_tick` |
| 例 | 1 回分の終わり → 先頭へ、途中 → 何もしない |

手順：

1. もし play_is_song_end() が 1 なら、play_next_round を呼ぶ

### D15　モールス信号に合わせて、前か後ろへ走る（Lv2）

```c
void play_run(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | モールス信号に合わせて、走る向きを変える |
| 引数 | なし |
| 戻り値 | なし |
| 読む変数 | `play_song` |
| 呼び出す関数 | C12 `song_is_back`、A17 `show_back`、A14 `show_run` |
| 呼び出し元 | D11 `play_show` |
| 例 | SOS → 前進、OK → 後退 |

手順：

1. もし song_is_back(play_song) が 1 なら、show_back を呼ぶ
2. そうでなければ、show_run を呼ぶ
