# D 担当：再生

[WBS](../05_wbs.md) ｜ [詳細設計書](../03_detailed_design.md) ｜ [目次](../../README.md)

**表：文書情報表**

| 項目 | 内容 |
|---|---|
| 氏名 | |
| 作るファイル | `exercise/player.c`（12 個） |
| 役割 | モールス信号を先頭から 1 部品ずつ進める |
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
| D9 | 2 | `play_is_end` | モールス信号が終わったか調べる | 4 | ☐ |
| D10 | 2 | `play_is_too_long` | 長すぎないか調べる | 4 | ☐ |
| D11 | 2 | `play_show` | 今の部品に合わせて、光と車輪を動かす | 4 | ☐ |
| D12 | 1 | `play_tick` | 再生を 0.01 秒分だけ進める | 4 | ☐ |

### 作る手順

1. `vs2022/exercise.sln` を Visual Studio 2022 で開き、`player.c` を開く。
2. 自分の番号の「手順」のコメントのすぐ下に、C 言語を書く。
3. 「書けたら、この行を消す」とある行を消す。
4. Ctrl ＋ F5 で実行し、番号（例：D1）を入力して採点する。
5. `OK` が出たら、上の表の「合格」に印を付ける。

変数の型は `short` を使い、`int` は使わない。関数の名前と `( )` の中は変えない。

D4、D5、D7、D9、D11、D12 は、ほかの担当の関数も使う。正しく書いても、全員分がそろうまで `NG` になる。まとめ役に採点してもらう。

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
| 引数 | `song`：モールス信号の番号（`SONG_SOS`・`SONG_OK`・`SONG_BOTH`） |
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
| 呼び出す関数 | なし |
| 呼び出し元 | D3 `play_start` |
| 例 | 呼ぶと、play_pos・play_left・play_time が 0 |

手順：

1. play_pos に 0 を入れる（何番目の部品か）
2. play_left に 0 を入れる（今の部品の残り時間）
3. play_time に 0 を入れる（始めてからの時間）

### D3　再生を始める準備をする（Lv1）

```c
void play_start(short song)
```

| 項目 | 内容 |
|---|---|
| 目的 | 「モールス信号を覚える」と「先頭に戻す」をまとめる |
| 引数 | `song`：モールス信号の番号（`SONG_SOS`・`SONG_OK`・`SONG_BOTH`） |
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
| 目的 | 「今は点？ 線？ 休み？」を答える |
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
| 目的 | キッチンタイマーをセットするのと同じ |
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

### D7　残り時間が 0 のときだけ、セットする（Lv2）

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

### D8　残り時間が 0 になったら、次の部品へ（Lv2）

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

### D9　モールス信号が終わったか調べる（Lv2）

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

### D10　長すぎないか調べる（Lv2）

```c
short play_is_too_long(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | モールス信号の並びを間違えても、15 秒で必ず止めるための保険 |
| 引数 | なし |
| 戻り値 | 1：15 秒以上たった、0：まだ |
| 読む変数 | `play_time` |
| 呼び出す関数 | なし |
| 呼び出し元 | E9 `play_must_stop` |
| 例 | play_time が 1500 → 1、1499 → 0 |

手順：

1. もし play_time が MAX_PLAY_TICKS 以上なら、1 を返す
2. そうでなければ、0 を返す

### D11　今の部品に合わせて、光と車輪を動かす（Lv2）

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

### D12　再生を 0.01 秒分だけ進める（Lv1）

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
