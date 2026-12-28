# F 担当：ランプ

[WBS](../05_wbs.md) ｜ [詳細設計書](../03_detailed_design.md) ｜ [目次](../../README.md)

**表：文書情報表**

| 項目 | 内容 |
|---|---|
| 氏名 | |
| 作るファイル | `exercise/lamp.c`（13 個） |
| 役割 | ブレッドボードの LED 6 個を、走る向きと符号に合わせて光らせる |
| リクエスト | 「SW の状態を見せて」「この部品を見せて」 |
| レスポンス | ブレッドボードの LED の光 |
| WBS | 2.6（3〜5 日目） |

---

## 1. 作業の一覧

上から順に作る。「日」は、合格させる目安の日。

**表：作業一覧表（チェックリスト）**

| 番号 | Lv | 名前 | すること | 日 | 合格 |
|---|---|---|---|---|---|
| F1 | 1 | `lamp_on` | LED を 1 個点ける | 3〜4 | ☐ |
| F2 | 1 | `lamp_off` | LED を 1 個消す | 3〜4 | ☐ |
| F3 | 1 | `morse_lamps_on` | 符号の LED を 4 個とも点ける | 3〜4 | ☐ |
| F4 | 1 | `morse_lamps_off` | 符号の LED を 4 個とも消す | 3〜4 | ☐ |
| F5 | 1 | `run_lamps_off` | 前進と後退の LED を両方消す | 3〜4 | ☐ |
| F6 | 1 | `forward_lamp_show` | 「前進」の LED だけを点ける | 3〜4 | ☐ |
| F7 | 1 | `back_lamp_show` | 「後退」の LED だけを点ける | 3〜4 | ☐ |
| F8 | 2 | `lamp_set` | LED を 1 個、点けるか消すかする | 4 | ☐ |
| F9 | 3 | `morse_lamps_show` | 部品に合わせて、符号の LED を光らせる | 5 | ☐ |
| F10 | 3 | `run_lamps_show` | モールス信号に合わせて、前進か後退の LED を点ける | 5 | ☐ |
| F11 | 3 | `is_running` | 走る準備中か、再生中か調べる | 5 | ☐ |
| F12 | 2 | `song_lamps_show` | 前進と後退の LED を見直す | 5 | ☐ |
| F13 | 4 | `member_lamp_show` | 担当者の番号の LED だけを点ける | 5 | ☐ |

### 作る手順

1. `vs2022/exercise.sln` を Visual Studio 2022 で開き、`lamp.c` を開く。
2. 自分の番号の「手順」のコメントのすぐ下に、C 言語を書く。
3. 「書けたら、この行を消す」とある行を消す。
4. Ctrl ＋ F5 で実行し、番号（例：F1）を入力して採点する。
5. `OK` が出たら、上の表の「合格」に印を付ける。

変数の型は `short` を使い、`int` は使わない。関数の名前と `( )` の中は変えない。

---

## 2. 関数の仕様

**表：関数仕様表（各関数とも同じ形）**

「手順」の 1 つが、コード 1 行か、`if` 1 つに当たる。

### F1　LED を 1 個点ける（Lv1）

```c
void lamp_on(short no)
```

| 項目 | 内容 |
|---|---|
| 目的 | 左から何番目かを言うだけで、LED を点けられるようにする |
| 引数 | `no`：LED の番号（1〜6） |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write`、`lamp_pin` |
| 呼び出し元 | F3 `morse_lamps_on`、F6 `forward_lamp_show`、F7 `back_lamp_show`、F8 `lamp_set`、F9 `morse_lamps_show`、F13 `member_lamp_show` |
| 例 | lamp_on(1) → LED1 が点く、lamp_on(6) → LED6 が点く |

手順：

1. 端子 lamp_pin(no) に 0 を出す（0 で点く）

### F2　LED を 1 個消す（Lv1）

```c
void lamp_off(short no)
```

| 項目 | 内容 |
|---|---|
| 目的 | 左から何番目かを言うだけで、LED を消せるようにする |
| 引数 | `no`：LED の番号（1〜6） |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write`、`lamp_pin` |
| 呼び出し元 | F4 `morse_lamps_off`、F5 `run_lamps_off`、F6 `forward_lamp_show`、F7 `back_lamp_show`、F8 `lamp_set`、F13 `member_lamp_show` |
| 例 | lamp_off(2) → LED2 が消える |

手順：

1. 端子 lamp_pin(no) に 1 を出す（1 で消える）

### F3　符号の LED を 4 個とも点ける（Lv1）

```c
void morse_lamps_on(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 長点の間、LED3〜LED6 をまとめて光らせて、遠くからも見えるようにする |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | F1 `lamp_on` |
| 呼び出し元 | F9 `morse_lamps_show` |
| 例 | 呼ぶと LED3、LED4、LED5、LED6 が点く |

手順：

1. lamp_on(3) を呼ぶ
2. lamp_on(4) を呼ぶ
3. lamp_on(5) を呼ぶ
4. lamp_on(6) を呼ぶ

### F4　符号の LED を 4 個とも消す（Lv1）

```c
void morse_lamps_off(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 休みのときや、止まったときに、まとめて消す |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | F2 `lamp_off` |
| 呼び出し元 | A12 `show_stop`、F9 `morse_lamps_show` |
| 例 | 呼ぶと LED3、LED4、LED5、LED6 が消える |

手順：

1. lamp_off(3) を呼ぶ
2. lamp_off(4) を呼ぶ
3. lamp_off(5) を呼ぶ
4. lamp_off(6) を呼ぶ

### F5　前進と後退の LED を両方消す（Lv1）

```c
void run_lamps_off(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 走っていないときは、LED1 も LED2 も消す |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | F2 `lamp_off` |
| 呼び出し元 | F12 `song_lamps_show` |
| 例 | 呼ぶと LED1 も LED2 も消える |

手順：

1. lamp_off(LED_FORWARD) を呼ぶ
2. lamp_off(LED_BACK) を呼ぶ

### F6　「前進」の LED だけを点ける（Lv1）

```c
void forward_lamp_show(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | LED1 を点け、LED2 を消して、前へ走ることを知らせる |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | F1 `lamp_on`、F2 `lamp_off` |
| 呼び出し元 | F10 `run_lamps_show` |
| 例 | 呼ぶと LED1 が点き、LED2 が消える |

手順：

1. lamp_on(LED_FORWARD) を呼ぶ
2. lamp_off(LED_BACK) を呼ぶ

### F7　「後退」の LED だけを点ける（Lv1）

```c
void back_lamp_show(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | LED1 を消し、LED2 を点けて、後ろへ走ることを知らせる |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | F2 `lamp_off`、F1 `lamp_on` |
| 呼び出し元 | F10 `run_lamps_show` |
| 例 | 呼ぶと LED1 が消え、LED2 が点く |

手順：

1. lamp_off(LED_FORWARD) を呼ぶ
2. lamp_on(LED_BACK) を呼ぶ

### F8　LED を 1 個、点けるか消すかする（Lv2）

```c
void lamp_set(short no, short value)
```

| 項目 | 内容 |
|---|---|
| 目的 | ステージの表は 1 と 0 で書く。その 1 と 0 を、実際の光に変える |
| 引数 | `no`：LED の番号（1〜6）<br>`value`：1：点ける、0：消す |
| 戻り値 | なし |
| 呼び出す関数 | F1 `lamp_on`、F2 `lamp_off` |
| 呼び出し元 | `stage.c` |
| 例 | lamp_set(3, 1) → LED3 が点く、lamp_set(3, 0) → 消える |

手順：

1. もし value が 1 なら、lamp_on(no) を呼ぶ
2. そうでなければ、lamp_off(no) を呼ぶ

### F9　部品に合わせて、符号の LED を光らせる（Lv3）

```c
void morse_lamps_show(short part)
```

| 項目 | 内容 |
|---|---|
| 目的 | 長点は 4 個、短点は中の 2 個、休みは 0 個。長さだけでなく、個数でも見分けられるようにする |
| 引数 | `part`：部品（`DOT`・`DASH`・`GAP`・`CHAR_GAP`・`SONG_GAP`） |
| 戻り値 | なし |
| 呼び出す関数 | F4 `morse_lamps_off`、F3 `morse_lamps_on`、F1 `lamp_on` |
| 呼び出し元 | D11 `play_show` |
| 例 | DASH → 4 個とも点く、DOT → LED4 と LED5 だけ点く、GAP → 4 個とも消える |

手順：

1. morse_lamps_off を呼ぶ（先に全部消す）
2. もし part が DASH なら、morse_lamps_on を呼ぶ
3. もし part が DOT なら、次の 2 つをする
   - lamp_on(4) を呼ぶ
   - lamp_on(5) を呼ぶ

### F10　モールス信号に合わせて、前進か後退の LED を点ける（Lv3）

```c
void run_lamps_show(short song)
```

| 項目 | 内容 |
|---|---|
| 目的 | SOS は前進、OK は後退。どちらかを LED で見せる |
| 引数 | `song`：モールス信号の番号（`SONG_SOS`・`SONG_OK`） |
| 戻り値 | なし |
| 呼び出す関数 | F6 `forward_lamp_show`、F7 `back_lamp_show` |
| 呼び出し元 | F12 `song_lamps_show` |
| 例 | SONG_SOS → LED1 だけ点く、SONG_OK → LED2 だけ点く |

手順：

1. もし song が SONG_SOS なら、forward_lamp_show を呼ぶ
2. もし song が SONG_OK なら、back_lamp_show を呼ぶ

### F11　走る準備中か、再生中か調べる（Lv3）

```c
short is_running(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | LED1・LED2 を点けていいのは、準備と再生の間だけ |
| 引数 | なし |
| 戻り値 | 1：準備中か再生中、0：それ以外 |
| 読む変数 | `app_state` |
| 呼び出す関数 | なし |
| 呼び出し元 | F12 `song_lamps_show` |
| 例 | 準備 → 1、再生 → 1、待機 → 0 |

手順：

1. もし app_state が STATE_READY なら、1 を返す
2. もし app_state が STATE_PLAY なら、1 を返す
3. どちらでもなければ、0 を返す

### F12　前進と後退の LED を見直す（Lv2）

```c
void song_lamps_show(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 0.01 秒ごとに見直すので、消し忘れが起きない |
| 引数 | なし |
| 戻り値 | なし |
| 読む変数 | `app_song` |
| 呼び出す関数 | F11 `is_running`、F10 `run_lamps_show`、F5 `run_lamps_off` |
| 呼び出し元 | `app_tick` |
| 例 | SOS の再生中 → LED1 だけ点く、待機中 → 両方消える |

手順：

1. もし is_running() が 1 なら、run_lamps_show(app_song) を呼ぶ
2. そうでなければ、run_lamps_off を呼ぶ

### F13　担当者の番号の LED だけを点ける（Lv4）

```c
void member_lamp_show(short no)
```

| 項目 | 内容 |
|---|---|
| 目的 | ステージで選んでいる間、何人目かを 1 個の LED で見せる |
| 引数 | `no`：LED の番号（1〜6）。何人目かと同じ |
| 戻り値 | なし |
| 呼び出す関数 | F2 `lamp_off`、F1 `lamp_on` |
| 呼び出し元 | `stage.c` |
| 例 | member_lamp_show(3) → LED3 だけ点き、ほかの 5 個は消える |

手順：

1. i を 1 から始めて、LED_COUNT 以下の間くり返す
   - くり返しの中で、lamp_off(i) を呼ぶ
2. くり返しが終わったら、lamp_on(no) を呼ぶ
