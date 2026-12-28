# E 担当：進行

[WBS](../05_wbs.md) ｜ [詳細設計書](../03_detailed_design.md) ｜ [目次](../../README.md)

**表：文書情報表**

| 項目 | 内容 |
|---|---|
| 氏名 | |
| 作るファイル | `exercise/app.c`（13 個） |
| 役割 | 待つ → 準備する → 再生する、の順番を決める |
| リクエスト | 0.01 秒ごとの呼び出し |
| レスポンス | 待機・準備・再生の切り替えと、D への再生の指示 |
| WBS | 2.5（3〜5 日目） |

---

## 1. 作業の一覧

上から順に作る。「日」は、合格させる目安の日。

**表：作業一覧表（チェックリスト）**

| 番号 | Lv | 名前 | すること | 日 | 合格 |
|---|---|---|---|---|---|
| E1 | 1 | `app_timer_up` | タイマを 1 増やす | 3〜4 | ☐ |
| E2 | 1 | `go_wait` | 「待機」に切り替える | 3〜4 | ☐ |
| E3 | 1 | `go_ready` | 「準備」に切り替える | 3〜4 | ☐ |
| E4 | 1 | `go_play` | 「再生」に切り替える | 3〜4 | ☐ |
| E5 | 1 | `app_init` | 電源を入れた直後の準備をする | 3〜4 | ☐ |
| E6 | 2 | `ready_is_over` | 準備の 1 秒が終わったか調べる | 4 | ☐ |
| E7 | 2 | `blink_is_on` | 点滅の「点く番」か調べる | 4 | ☐ |
| E8 | 2 | `show_ready` | 準備中の点滅を見せる | 4 | ☐ |
| E9 | 3 | `play_must_stop` | 再生を止める理由があるか調べる | 5 | ☐ |
| E10 | 3 | `do_wait` | 待機中の仕事をする | 5 | ☐ |
| E11 | 3 | `do_ready` | 準備中の仕事をする | 5 | ☐ |
| E12 | 2 | `do_play` | 再生中の仕事をする | 5 | ☐ |
| E13 | 4 | `wait_tick` | 0.01 秒待つ | 5 | ☐ |

E13 は実機で時間を測って確かめる。

### 作る手順

1. `vs2022/exercise.sln` を Visual Studio 2022 で開き、`app.c` を開く。
2. 自分の番号の「手順」のコメントのすぐ下に、C 言語を書く。
3. 「書けたら、この行を消す」とある行を消す。
4. Ctrl ＋ F5 で実行し、番号（例：E1）を入力して採点する。
5. `OK` が出たら、上の表の「合格」に印を付ける。

変数の型は `short` を使い、`int` は使わない。関数の名前と `( )` の中は変えない。

E4、E5、E8〜E12 は、ほかの担当の関数も使う。正しく書いても、全員分がそろうまで `NG` になる。まとめ役に採点してもらう。

---

## 2. 関数の仕様

**表：関数仕様表（各関数とも同じ形）**

「手順」の 1 つが、コード 1 行か、`if` 1 つに当たる。

### E1　タイマを 1 増やす（Lv1）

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

### E2　「待機」に切り替える（Lv1）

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
| 呼び出し元 | E5 `app_init`、E11 `do_ready`、E12 `do_play`、`app_tick`、`stage.c` |
| 例 | 呼ぶと app_state が STATE_WAIT、app_timer が 0 |

手順：

1. app_state に STATE_WAIT を入れる
2. app_timer に 0 を入れる

### E3　「準備」に切り替える（Lv1）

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

### E4　「再生」に切り替える（Lv1）

```c
void go_play(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 選んだモールス信号を先頭にセットしてから、再生を始める |
| 引数 | なし |
| 戻り値 | なし |
| 読む変数 | `app_song` |
| 変える変数 | `app_state`、`app_timer` |
| 呼び出す関数 | D3 `play_start` |
| 呼び出し元 | E11 `do_ready` |
| 例 | 呼ぶと app_state が STATE_PLAY、モールス信号は先頭 |

手順：

1. play_start(app_song) を呼ぶ
2. app_state に STATE_PLAY を入れる
3. app_timer に 0 を入れる

### E5　電源を入れた直後の準備をする（Lv1）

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

### E6　準備の 1 秒が終わったか調べる（Lv2）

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

### E7　点滅の「点く番」か調べる（Lv2）

```c
short blink_is_on(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 時間を 10 で割った商が偶数なら点灯、奇数なら消灯。0.1 秒ごとに入れ替わる |
| 引数 | なし |
| 戻り値 | 1：点く番、0：消える番 |
| 読む変数 | `app_timer` |
| 呼び出す関数 | なし |
| 呼び出し元 | E8 `show_ready` |
| 例 | app_timer が 0〜9 → 1、10〜19 → 0、20〜29 → 1 |

手順：

1. もし (app_timer / BLINK_TICKS) % 2 が 0 なら、1 を返す
2. そうでなければ、0 を返す

### E8　準備中の点滅を見せる（Lv2）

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

### E9　再生を止める理由があるか調べる（Lv3）

```c
short play_must_stop(short button)
```

| 項目 | 内容 |
|---|---|
| 目的 | 止める理由は 3 つ。どれか 1 つでも当てはまれば止める |
| 引数 | `button`：押された SW の番号。なければ `SW_NONE` |
| 戻り値 | 1：止める、0：続ける |
| 呼び出す関数 | B7 `is_stop_button`、C11 `round_is_end`、D10 `play_is_too_long` |
| 呼び出し元 | E12 `do_play` |
| 例 | 停止ボタン → 1、モールス信号の途中で何もなし → 0 |

手順：

1. もし is_stop_button(button) が 1 なら、1 を返す（停止ボタン）
2. もし round_is_end() が 1 なら、1 を返す（10 回の終わり）
3. もし play_is_too_long() が 1 なら、1 を返す（長すぎ）
4. どれでもなければ、0 を返す

### E10　待機中の仕事をする（Lv3）

```c
void do_wait(short button)
```

| 項目 | 内容 |
|---|---|
| 目的 | 緑を点けて待ち、押されたボタンに合わせて次へ進む |
| 引数 | `button`：押された SW の番号。なければ `SW_NONE` |
| 戻り値 | なし |
| 変える変数 | `app_song` |
| 呼び出す関数 | A13 `show_wait`、B9 `is_play_button`、B8 `sw_to_song`、E3 `go_ready`、B12 `is_stage_button`、`stage_next` |
| 呼び出し元 | `app_tick` |
| 例 | SW1 → モールス信号を OK にして、準備へ。SW2 → ステージへ |

手順：

1. show_wait を呼ぶ
2. もし is_play_button(button) が 1 なら、次の 2 つをする
   - app_song に sw_to_song(button) の値を入れる
   - go_ready を呼ぶ
3. もし is_stage_button(button) が 1 なら、stage_next を呼ぶ

### E11　準備中の仕事をする（Lv3）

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

### E12　再生中の仕事をする（Lv2）

```c
void do_play(short button)
```

| 項目 | 内容 |
|---|---|
| 目的 | 止める理由があれば止め、なければモールス信号を進める |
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

### E13　0.01 秒待つ（Lv4）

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
