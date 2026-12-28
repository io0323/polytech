# A 担当：光と車輪

[WBS](../05_wbs.md) ｜ [詳細設計書](../03_detailed_design.md) ｜ [目次](../../README.md)

**表：文書情報表**

| 項目 | 内容 |
|---|---|
| 氏名 | |
| 作るファイル | `exercise/output.c`（17 個） |
| 役割 | LED と車輪を、点ける・消す・動かす・止める |
| リクエスト | 「走って」「止まって」 |
| レスポンス | LED の光と車輪の動き |
| WBS | 2.1（3〜4 日目） |

---

## 1. 作業の一覧

上から順に作る。「日」は、合格させる目安の日。

**表：作業一覧表（チェックリスト）**

| 番号 | Lv | 名前 | すること | 日 | 合格 |
|---|---|---|---|---|---|
| A1 | 1 | `led_orange_on` | 橙の LED（H8マイコン備え付け）を点ける | 3〜4 | ☐ |
| A2 | 1 | `led_orange_off` | 橙の LED（H8マイコン備え付け）を消す | 3〜4 | ☐ |
| A3 | 1 | `led_green_on` | 緑の LED（H8マイコン備え付け）を点ける | 3〜4 | ☐ |
| A4 | 1 | `led_green_off` | 緑の LED（H8マイコン備え付け）を消す | 3〜4 | ☐ |
| A5 | 1 | `led_all_off` | LED を両方消す | 3〜4 | ☐ |
| A6 | 1 | `motor_power_on` | 左右のモータに力を入れる | 3〜4 | ☐ |
| A7 | 1 | `motor_power_off` | 左右のモータの力を切る | 3〜4 | ☐ |
| A8 | 1 | `motor_set_forward` | 車輪の向きを「前」にする | 3〜4 | ☐ |
| A9 | 1 | `motor_set_free` | 車輪の向きを「なし」にする | 3〜4 | ☐ |
| A10 | 1 | `motor_forward` | 前に走る | 3〜4 | ☐ |
| A11 | 1 | `motor_stop` | 車輪を止める | 3〜4 | ☐ |
| A12 | 1 | `show_stop` | 「休み」の見た目にする | 3〜4 | ☐ |
| A13 | 1 | `show_wait` | 「待機中」の見た目にする | 3〜4 | ☐ |
| A14 | 1 | `show_run` | 「符号を出している」見た目にする | 3〜4 | ☐ |
| A15 | 1 | `motor_set_back` | 車輪の向きを「後ろ」にする | 3〜4 | ☐ |
| A16 | 1 | `motor_back` | 後ろに走る | 3〜4 | ☐ |
| A17 | 1 | `show_back` | 「符号を出しながら後ろへ走る」見た目にする | 3〜4 | ☐ |

### 作る手順

1. `vs2022/exercise.sln` を Visual Studio 2022 で開き、`output.c` を開く。
2. 自分の番号の「手順」のコメントのすぐ下に、C 言語を書く。
3. 「書けたら、この行を消す」とある行を消す。
4. Ctrl ＋ F5 で実行し、番号（例：A1）を入力して採点する。
5. `OK` が出たら、上の表の「合格」に印を付ける。

変数の型は `short` を使い、`int` は使わない。関数の名前と `( )` の中は変えない。

A12 は、ほかの担当の関数も使う。正しく書いても、全員分がそろうまで `NG` になる。まとめ役に採点してもらう。

---

## 2. 関数の仕様

**表：関数仕様表（各関数とも同じ形）**

「手順」の 1 つが、コード 1 行か、`if` 1 つに当たる。

### A1　橙の LED（H8マイコン備え付け）を点ける（Lv1）

```c
void led_orange_on(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 短点・長点の間、「今鳴っている」ことを光で見せる |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write` |
| 呼び出し元 | A14 `show_run`、A17 `show_back`、`stage.c` |
| 例 | 呼ぶと橙が点く |

手順：

1. 端子 PIN_ORANGE に 0 を出す（この LED は 0 で点く）

### A2　橙の LED（H8マイコン備え付け）を消す（Lv1）

```c
void led_orange_off(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 点と点の間に光を消して、区切りを見せる |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write` |
| 呼び出し元 | A5 `led_all_off`、A13 `show_wait`、`stage.c` |
| 例 | 呼ぶと橙が消える |

手順：

1. 端子 PIN_ORANGE に 1 を出す（1 で消える）

### A3　緑の LED（H8マイコン備え付け）を点ける（Lv1）

```c
void led_green_on(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 「ボタンを押していい」ことを知らせる |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write` |
| 呼び出し元 | A13 `show_wait`、`stage.c` |
| 例 | 呼ぶと緑が点く |

手順：

1. 端子 PIN_GREEN に 0 を出す（0 で点く）

### A4　緑の LED（H8マイコン備え付け）を消す（Lv1）

```c
void led_green_off(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 再生中に緑を消して、待機中と見分ける |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write` |
| 呼び出し元 | A5 `led_all_off`、A14 `show_run`、A17 `show_back`、`stage.c` |
| 例 | 呼ぶと緑が消える |

手順：

1. 端子 PIN_GREEN に 1 を出す（1 で消える）

### A5　LED を両方消す（Lv1）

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

### A6　左右のモータに力を入れる（Lv1）

```c
void motor_power_on(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 車輪を回す。向きは A8 で決めておく |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write` |
| 呼び出し元 | A10 `motor_forward`、A16 `motor_back`、`stage.c` |
| 例 | 呼ぶと P61 と P62 が 1 になる |

手順：

1. 端子 PIN_M1_POWER に 1 を出す
2. 端子 PIN_M2_POWER に 1 を出す

### A7　左右のモータの力を切る（Lv1）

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

### A8　車輪の向きを「前」にする（Lv1）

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

### A9　車輪の向きを「なし」にする（Lv1）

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

### A10　前に走る（Lv1）

```c
void motor_forward(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 「向きを決める」と「力を入れる」を、正しい順番でまとめる |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | A8 `motor_set_forward`、A6 `motor_power_on` |
| 呼び出し元 | A14 `show_run`、`stage.c` |
| 例 | 呼ぶと車輪が前に回る |

手順：

1. motor_set_forward を呼ぶ（先に向き）
2. motor_power_on を呼ぶ（あとから力）

### A11　車輪を止める（Lv1）

```c
void motor_stop(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 「力を切る」と「向きをなしにする」を、正しい順番でまとめる |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | A7 `motor_power_off`、A9 `motor_set_free` |
| 呼び出し元 | A12 `show_stop`、A13 `show_wait`、`stage.c` |
| 例 | 呼ぶと車輪が止まる |

手順：

1. motor_power_off を呼ぶ（先に力を切る）
2. motor_set_free を呼ぶ

### A12　「休み」の見た目にする（Lv1）

```c
void show_stop(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 点と点の間は、止まって、光も全部消す |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | A11 `motor_stop`、A5 `led_all_off`、F5 `morse_lamps_off` |
| 呼び出し元 | D11 `play_show`、E8 `show_ready`、E12 `do_play`、`app_tick`、`stage.c` |
| 例 | 呼ぶと、停止して、橙・緑・短点・長点の LED が消える |

手順：

1. motor_stop を呼ぶ
2. led_all_off を呼ぶ
3. morse_lamps_off を呼ぶ（短点と長点の LED）

### A13　「待機中」の見た目にする（Lv1）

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

### A14　「符号を出している」見た目にする（Lv1）

```c
void show_run(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 走ることと、橙を点けることを必ず一緒にする |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | A4 `led_green_off`、A1 `led_orange_on`、A10 `motor_forward` |
| 呼び出し元 | D15 `play_run` |
| 例 | 呼ぶと、前進して橙だけ点灯 |

手順：

1. led_green_off を呼ぶ
2. led_orange_on を呼ぶ
3. motor_forward を呼ぶ

### A15　車輪の向きを「後ろ」にする（Lv1）

```c
void motor_set_back(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 前進のときと、2 本の線の値を入れ替えると、逆に回る |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | `pin_write` |
| 呼び出し元 | A16 `motor_back` |
| 例 | 呼ぶと 4 本の線が、後退の組み合わせになる |

手順：

1. 端子 PIN_M1_A に FORWARD_M1_B を出す（A と B を入れ替える）
2. 端子 PIN_M1_B に FORWARD_M1_A を出す
3. 端子 PIN_M2_A に FORWARD_M2_B を出す
4. 端子 PIN_M2_B に FORWARD_M2_A を出す

### A16　後ろに走る（Lv1）

```c
void motor_back(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | 「向きを決める」と「力を入れる」を、正しい順番でまとめる |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | A15 `motor_set_back`、A6 `motor_power_on` |
| 呼び出し元 | A17 `show_back`、`stage.c` |
| 例 | 呼ぶと車輪が後ろに回る |

手順：

1. motor_set_back を呼ぶ（先に向き）
2. motor_power_on を呼ぶ（あとから力）

### A17　「符号を出しながら後ろへ走る」見た目にする（Lv1）

```c
void show_back(void)
```

| 項目 | 内容 |
|---|---|
| 目的 | show_run と同じ光で、向きだけを後ろにする |
| 引数 | なし |
| 戻り値 | なし |
| 呼び出す関数 | A4 `led_green_off`、A1 `led_orange_on`、A16 `motor_back` |
| 呼び出し元 | D15 `play_run` |
| 例 | 呼ぶと、後退して橙だけ点灯 |

手順：

1. led_green_off を呼ぶ
2. led_orange_on を呼ぶ
3. motor_back を呼ぶ
