# F 担当：ランプ

[WBS](../05_wbs.md) ｜ [詳細設計書](../03_detailed_design.md) ｜ [目次](../../README.md)

**表：文書情報表**

| 項目 | 内容 |
|---|---|
| 氏名 | |
| 作るファイル | `exercise/lamp.c`（13 個） |
| 役割 | ブレッドボードの LED 6 個を、ボタンと符号に合わせて光らせる |
| リクエスト | 「SW の状態を見せて」「この部品を見せて」 |
| レスポンス | ブレッドボードの LED の光 |
| WBS | 2.6（3〜5 日目） |

---

## 1. 作業の一覧

上から順に作る。「日」は、合格させる目安の日。

**表：作業一覧表（チェックリスト）**

| 番号 | Lv | 名前 | すること | 日 | 合格 |
|---|---|---|---|---|---|
| F1 | 1 | `dot_lamp_on` | 短点の LED を点ける | 3〜4 | ☐ |
| F2 | 1 | `dot_lamp_off` | 短点の LED を消す | 3〜4 | ☐ |
| F3 | 1 | `dash_lamp_on` | 長点の LED を点ける | 3〜4 | ☐ |
| F4 | 1 | `dash_lamp_off` | 長点の LED を消す | 3〜4 | ☐ |
| F5 | 1 | `morse_lamps_off` | 短点と長点の LED を両方消す | 3〜4 | ☐ |
| F6 | 1 | `sw_lamp_on` | ボタンの LED を点ける | 3〜4 | ☐ |
| F7 | 1 | `sw_lamp_off` | ボタンの LED を消す | 3〜4 | ☐ |
| F8 | 2 | `is_sw_down` | ボタンが今押されているか調べる | 4 | ☐ |
| F9 | 3 | `is_song_chosen` | そのボタンのモールス信号が選ばれているか調べる | 5 | ☐ |
| F10 | 3 | `sw_lamp_must_on` | ボタンの LED を点ける理由があるか調べる | 5 | ☐ |
| F11 | 2 | `sw_lamp_show` | ボタン 1 個分の LED を、点けるか消すかする | 5 | ☐ |
| F12 | 4 | `sw_lamps_show` | 4 個のボタンの LED を全部見直す | 5 | ☐ |
| F13 | 3 | `morse_lamps_show` | 部品に合わせて、短点か長点の LED を点ける | 5 | ☐ |

### 作る手順

1. `vs2022/exercise.sln` を Visual Studio 2022 で開き、`lamp.c` を開く。
2. 自分の番号の「手順」のコメントのすぐ下に、C 言語を書く。
3. 「書けたら、この行を消す」とある行を消す。
4. Ctrl ＋ F5 で実行し、番号（例：F1）を入力して採点する。
5. `OK` が出たら、上の表の「合格」に印を付ける。

変数の型は `short` を使い、`int` は使わない。関数の名前と `( )` の中は変えない。

F9〜F12 は、ほかの担当の関数も使う。正しく書いても、全員分がそろうまで `NG` になる。まとめ役に採点してもらう。

---

## 2. 関数の仕様

**表：関数仕様表（各関数とも同じ形）**

「手順」の 1 つが、コード 1 行か、`if` 1 つに当たる。

### F1　短点の LED を点ける（Lv1）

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

### F2　短点の LED を消す（Lv1）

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

### F3　長点の LED を点ける（Lv1）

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

### F4　長点の LED を消す（Lv1）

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

### F5　短点と長点の LED を両方消す（Lv1）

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

### F6　ボタンの LED を点ける（Lv1）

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

### F7　ボタンの LED を消す（Lv1）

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

### F8　ボタンが今押されているか調べる（Lv2）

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

### F9　そのボタンのモールス信号が選ばれているか調べる（Lv3）

```c
short is_song_chosen(short no)
```

| 項目 | 内容 |
|---|---|
| 目的 | 手を離したあとも、「今どのモールス信号か」を光で見せ続ける |
| 引数 | `no`：SW の番号（0〜3） |
| 戻り値 | 1：選ばれている、0：選ばれていない |
| 読む変数 | `app_state`、`app_song` |
| 呼び出す関数 | B8 `sw_to_song` |
| 呼び出し元 | F10 `sw_lamp_must_on` |
| 例 | OK を再生中 → SW1 は 1、SW0 は 0。待機中はどれも 0 |

手順：

1. もし app_state が STATE_WAIT なら、0 を返す（待機中はモールス信号がない）
2. もし sw_to_song(no) が app_song と等しいなら、1 を返す
3. どちらでもなければ、0 を返す

### F10　ボタンの LED を点ける理由があるか調べる（Lv3）

```c
short sw_lamp_must_on(short no)
```

| 項目 | 内容 |
|---|---|
| 目的 | 理由は 2 つ。「押している」か「そのモールス信号が選ばれている」。どちらかなら点ける |
| 引数 | `no`：SW の番号（0〜3） |
| 戻り値 | 1：点ける、0：消す |
| 呼び出す関数 | F8 `is_sw_down`、F9 `is_song_chosen` |
| 呼び出し元 | F11 `sw_lamp_show` |
| 例 | 押している → 1、選ばれている → 1、どちらでもない → 0 |

手順：

1. もし is_sw_down(no) が 1 なら、1 を返す
2. もし is_song_chosen(no) が 1 なら、1 を返す
3. どちらでもなければ、0 を返す

### F11　ボタン 1 個分の LED を、点けるか消すかする（Lv2）

```c
void sw_lamp_show(short no)
```

| 項目 | 内容 |
|---|---|
| 目的 | F10 の結果を、実際の光に変える |
| 引数 | `no`：SW の番号（0〜3） |
| 戻り値 | なし |
| 呼び出す関数 | F10 `sw_lamp_must_on`、F6 `sw_lamp_on`、F7 `sw_lamp_off` |
| 呼び出し元 | F12 `sw_lamps_show` |
| 例 | 理由がある → 点く、ない → 消える |

手順：

1. もし sw_lamp_must_on(no) が 1 なら、sw_lamp_on(no) を呼ぶ
2. そうでなければ、sw_lamp_off(no) を呼ぶ

### F12　4 個のボタンの LED を全部見直す（Lv4）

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

### F13　部品に合わせて、短点か長点の LED を点ける（Lv3）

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
