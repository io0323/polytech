# 関数カード

[← 前の文書：関数の割り振り表](03_function_assignment.md) ｜ [目次](../README.md) ｜ [次の文書：回路設計書 →](05_circuit_design.md)

1 枚のカードが 1 つの関数。**「目的」と「手順」を読み、手順を上から C 言語に直す。** 橙の LED と緑の LED は、どちらも H8マイコン備え付けのもの。

[A 光と車輪](#a-光と車輪) ｜ [B ボタン](#b-ボタン) ｜ [C 曲](#c-曲) ｜ [D 再生](#d-再生) ｜ [E 進行](#e-進行) ｜ [F ランプ](#f-ランプ)

---

## A 光と車輪

`output.c`：LED と車輪を、点ける・消す・動かす・止める。

### A1　橙の LED（H8マイコン備え付け）を点ける（Lv1）

```c
void led_orange_on(void)
```

| | |
|---|---|
| 目的 | 短点・長点の間、「今鳴っている」ことを光で見せる |
| 例 | 呼ぶと橙が点く |

手順：

1. 端子 PIN_ORANGE に 0 を出す（この LED は 0 で点く）

### A2　橙の LED（H8マイコン備え付け）を消す（Lv1）

```c
void led_orange_off(void)
```

| | |
|---|---|
| 目的 | 点と点の間に光を消して、区切りを見せる |
| 例 | 呼ぶと橙が消える |

手順：

1. 端子 PIN_ORANGE に 1 を出す（1 で消える）

### A3　緑の LED（H8マイコン備え付け）を点ける（Lv1）

```c
void led_green_on(void)
```

| | |
|---|---|
| 目的 | 「ボタンを押していい」ことを知らせる |
| 例 | 呼ぶと緑が点く |

手順：

1. 端子 PIN_GREEN に 0 を出す（0 で点く）

### A4　緑の LED（H8マイコン備え付け）を消す（Lv1）

```c
void led_green_off(void)
```

| | |
|---|---|
| 目的 | 再生中に緑を消して、待機中と見分ける |
| 例 | 呼ぶと緑が消える |

手順：

1. 端子 PIN_GREEN に 1 を出す（1 で消える）

### A5　LED を両方消す（Lv1）

```c
void led_all_off(void)
```

| | |
|---|---|
| 目的 | 2 つを消す仕事を、1 回の呼び出しで済ませる |
| 例 | 呼ぶと橙も緑も消える |

手順：

1. led_orange_off を呼ぶ
2. led_green_off を呼ぶ

### A6　左右のモータに力を入れる（Lv1）

```c
void motor_power_on(void)
```

| | |
|---|---|
| 目的 | 車輪を回す。向きは A8 で決めておく |
| 例 | 呼ぶと P61 と P62 が 1 になる |

手順：

1. 端子 PIN_M1_POWER に 1 を出す
2. 端子 PIN_M2_POWER に 1 を出す

### A7　左右のモータの力を切る（Lv1）

```c
void motor_power_off(void)
```

| | |
|---|---|
| 目的 | 車輪を止める。安全のために一番大事な関数 |
| 例 | 呼ぶと P61 と P62 が 0 になる |

手順：

1. 端子 PIN_M1_POWER に 0 を出す
2. 端子 PIN_M2_POWER に 0 を出す

### A8　車輪の向きを「前」にする（Lv1）

```c
void motor_set_forward(void)
```

| | |
|---|---|
| 目的 | モータは 2 本の線の 0 と 1 の組み合わせで、回る向きが決まる |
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

| | |
|---|---|
| 目的 | 4 本とも 0 にすると、モータに電気が流れない |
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

| | |
|---|---|
| 目的 | 「向きを決める」と「力を入れる」を、正しい順番でまとめる |
| 例 | 呼ぶと車輪が前に回る |

手順：

1. motor_set_forward を呼ぶ（先に向き）
2. motor_power_on を呼ぶ（あとから力）

### A11　車輪を止める（Lv1）

```c
void motor_stop(void)
```

| | |
|---|---|
| 目的 | 「力を切る」と「向きをなしにする」を、正しい順番でまとめる |
| 例 | 呼ぶと車輪が止まる |

手順：

1. motor_power_off を呼ぶ（先に力を切る）
2. motor_set_free を呼ぶ

### A12　「休み」の見た目にする（Lv1）

```c
void show_stop(void)
```

| | |
|---|---|
| 目的 | 点と点の間は、止まって、光も全部消す |
| 例 | 呼ぶと、停止して、橙・緑・短点・長点の LED が消える |

手順：

1. motor_stop を呼ぶ
2. led_all_off を呼ぶ
3. morse_lamps_off を呼ぶ（短点と長点の LED）

### A13　「待機中」の見た目にする（Lv1）

```c
void show_wait(void)
```

| | |
|---|---|
| 目的 | 止まって、緑だけを点ける |
| 例 | 呼ぶと、停止して緑だけ点灯 |

手順：

1. motor_stop を呼ぶ
2. led_orange_off を呼ぶ
3. led_green_on を呼ぶ

### A14　「符号を出している」見た目にする（Lv1）

```c
void show_run(void)
```

| | |
|---|---|
| 目的 | 走ることと、橙を点けることを必ず一緒にする |
| 例 | 呼ぶと、前進して橙だけ点灯 |

手順：

1. led_green_off を呼ぶ
2. led_orange_on を呼ぶ
3. motor_forward を呼ぶ

---

## B ボタン

`button.c`：どのボタンが押されたかを見分ける。

### B1　数えた回数を 0 に戻す（Lv1）

```c
void sw_count_clear(short no)
```

| | |
|---|---|
| 目的 | ボタンは押した瞬間に ON と OFF が細かく揺れる。続いた回数を数え直すために使う |
| 例 | sw_count_clear(2) → sw_count[2] が 0 |

手順：

1. sw_count[no] に 0 を入れる

### B2　数えた回数を 1 増やす（Lv1）

```c
void sw_count_up(short no)
```

| | |
|---|---|
| 目的 | 同じ状態が何回続いたかを数える |
| 例 | sw_count[1] が 2 → 呼ぶと 3 |

手順：

1. sw_count[no] を 1 増やす

### B3　今の状態を覚える（Lv1）

```c
void sw_save(short no, short now)
```

| | |
|---|---|
| 目的 | 次に「変わったか」を比べるために、覚えておく |
| 例 | sw_save(3, 1) → sw_old[3] が 1 |

手順：

1. sw_old[no] に now を入れる

### B4　ボタンが押されているか読む（Lv2）

```c
short sw_read(short no)
```

| | |
|---|---|
| 目的 | このボタンは、押すと 0、離すと 1 になる。まぎらわしいので「押す ＝ 1」に直す |
| 例 | SW2 を押しているとき、sw_read(2) → 1 |

手順：

1. もし pin_read(PIN_SW0 + no) が 0 なら、1 を返す
2. そうでなければ、0 を返す

### B5　前と変わったか調べる（Lv2）

```c
short sw_is_changed(short no, short now)
```

| | |
|---|---|
| 目的 | 「押した瞬間」を見つける第一歩 |
| 例 | 覚えた値が 0、now が 1 → 1（変わった） |

手順：

1. もし now と sw_old[no] が違うなら、1 を返す
2. そうでなければ、0 を返す

### B6　十分に続いたか調べる（Lv2）

```c
short sw_is_steady(short no)
```

| | |
|---|---|
| 目的 | 3 回（0.03 秒）続いたら、揺れではなく本当に押したと決める |
| 例 | sw_count[0] が 3 → 1、2 → 0 |

手順：

1. もし sw_count[no] が STEADY_COUNT 以上なら、1 を返す
2. そうでなければ、0 を返す

### B7　停止ボタンか調べる（Lv2）

```c
short is_stop_button(short no)
```

| | |
|---|---|
| 目的 | 停止ボタンだけは、再生中でも効かせる |
| 例 | 3 → 1、0 → 0 |

手順：

1. もし no が SW_STOP と等しいなら、1 を返す
2. そうでなければ、0 を返す

### B8　ボタンの番号を曲に直す（Lv3）

```c
short sw_to_song(short no)
```

| | |
|---|---|
| 目的 | どのボタンがどの曲かを、ここだけで決める |
| 例 | 0 → SONG_SOS、3 → SONG_NONE |

手順：

1. もし no が SW_SOS なら、SONG_SOS を返す
2. もし no が SW_OK なら、SONG_OK を返す
3. もし no が SW_BOTH なら、SONG_BOTH を返す
4. どれでもなければ、SONG_NONE を返す

### B9　曲のボタンか調べる（Lv2）

```c
short is_play_button(short no)
```

| | |
|---|---|
| 目的 | 待機中に、曲のボタンのときだけ準備へ進む |
| 例 | 0 → 1、3 → 0、SW_NONE → 0 |

手順：

1. もし sw_to_song(no) が SONG_NONE と等しいなら、0 を返す
2. そうでなければ、1 を返す

### B10　4 個のボタンを最初の状態にする（Lv4）

```c
void sw_init(void)
```

| | |
|---|---|
| 目的 | 「押している（1）」から始めると、一度離すまで反応しない。押されたまま電源を入れても安全 |
| 例 | 呼ぶと、4 個とも sw_old が 1、sw_count が 0 |

手順：

1. i を 0 から始めて、SW_COUNT より小さい間くり返す
   - くり返しの中で、sw_save(i, 1) を呼ぶ
   - くり返しの中で、sw_count_clear(i) を呼ぶ

### B11　押されたボタンの番号を探す（Lv4）

```c
short sw_find(void)
```

| | |
|---|---|
| 目的 | 4 個を順番に調べて「何番が押された」を 1 つの答えにする |
| 例 | SW1 を押した瞬間 → 1、何もなし → SW_NONE |

手順：

1. i を 0 から始めて、SW_COUNT より小さい間くり返す
   - くり返しの中で、もし sw_check(i) が 1 なら、result に i を入れる
2. くり返しが終わったら、result を返す（途中で返さない）

---

## C 曲

`song.c`：モールス信号の並びと、点や線の長さを用意する。

### C1　SOS の並びを書く（Lv1）

```c
const short SOS_DATA[]
```

| | |
|---|---|
| 目的 | 信号 1 の中身。短点 3、長点 3、短点 3 |
| 例 | `... --- ...` → 部品は 17 個 |

手順：

1. S を並べる：DOT, GAP, DOT, GAP, DOT,
2. 文字の間を入れる：CHAR_GAP,
3. O を並べる：DASH, GAP, DASH, GAP, DASH,
4. 文字の間を入れる：CHAR_GAP,
5. もう一度 S を並べる（最後はカンマなし）

### C2　OK の並びを書く（Lv1）

```c
const short OK_DATA[]
```

| | |
|---|---|
| 目的 | 信号 2 の中身。O は長・長・長、K は長・短・長 |
| 例 | `--- -.-` → 部品は 11 個 |

手順：

1. O を並べる（C1 と同じ）
2. 文字の間を入れる：CHAR_GAP,
3. K を並べる：DASH, GAP, DOT, GAP, DASH（最後はカンマなし）

### C3　SOS と OK をつなげて書く（Lv1）

```c
const short BOTH_DATA[]
```

| | |
|---|---|
| 目的 | 信号 1 ＋ 2 の中身。1 本につなげるので、特別な処理がいらない |
| 例 | SOS、信号の間、OK → 部品は 29 個 |

手順：

1. SOS の並びを書く（C1 と同じ。最後にカンマを付ける）
2. 信号の間を入れる：SONG_GAP,
3. OK の並びを書く（C2 と同じ）

### C4　曲の部品の数を返す（Lv3）

```c
short song_length(short song)
```

| | |
|---|---|
| 目的 | どこまで進んだら曲が終わりかを知るため |
| 例 | SONG_SOS → 17、SONG_NONE → 0 |

手順：

1. もし song が SONG_SOS なら、SOS_LENGTH を返す
2. もし song が SONG_OK なら、OK_LENGTH を返す
3. もし song が SONG_BOTH なら、BOTH_LENGTH を返す
4. どれでもなければ、0 を返す

### C5　曲の n 番目の部品を返す（Lv3）

```c
short song_part(short song, short n)
```

| | |
|---|---|
| 目的 | 再生する人が「次は何？」と聞けるようにする |
| 例 | song_part(SONG_SOS, 0) → DOT |

手順：

1. もし song が SONG_SOS なら、SOS_DATA[n] を返す
2. もし song が SONG_OK なら、OK_DATA[n] を返す
3. もし song が SONG_BOTH なら、BOTH_DATA[n] を返す
4. どれでもなければ、GAP を返す

### C6　部品の長さを返す（Lv3）

```c
short part_units(short part)
```

| | |
|---|---|
| 目的 | モールス信号の決まり。長点は短点の 3 倍の長さ |
| 例 | DOT → 1、DASH → 3、SONG_GAP → 7 |

手順：

1. もし part が DASH なら、3 を返す
2. もし part が CHAR_GAP なら、3 を返す
3. もし part が SONG_GAP なら、7 を返す
4. どれでもなければ（DOT と GAP）、1 を返す

### C7　部品の長さを時間に直す（Lv1）

```c
short part_ticks(short part)
```

| | |
|---|---|
| 目的 | プログラムは 0.01 秒ごとに動く。「何回分か」に直して使う |
| 例 | DOT → 20 回（0.2 秒）、DASH → 60 回（0.6 秒） |

手順：

1. part_units(part) に UNIT_TICKS を掛けた値を返す

### C8　光る部品か調べる（Lv3）

```c
short part_is_light(short part)
```

| | |
|---|---|
| 目的 | 短点と長点は「走って光る」、ほかは「止まって消える」 |
| 例 | DOT → 1、DASH → 1、GAP → 0 |

手順：

1. もし part が DOT なら、1 を返す
2. もし part が DASH なら、1 を返す
3. どちらでもなければ、0 を返す

### C9　曲全体の長さを足し算する（Lv4）

```c
short song_total_units(short song)
```

| | |
|---|---|
| 目的 | C1〜C3 の並べ間違いを見つける点検用。走行には使わない |
| 例 | SONG_SOS → 27、SONG_OK → 23、SONG_BOTH → 57 |

手順：

1. n を 0 から始めて、song_length(song) より小さい間くり返す
   - くり返しの中で、total に part_units(song_part(song, n)) を足す
2. くり返しが終わったら、total を返す

---

## D 再生

`player.c`：曲を先頭から 1 つずつ進める。

### D1　再生する曲を覚える（Lv1）

```c
void play_set_song(short song)
```

| | |
|---|---|
| 目的 | どの曲を再生中かを、ほかの関数が見られるようにする |
| 例 | play_set_song(SONG_OK) → play_song が SONG_OK |

手順：

1. play_song に song を入れる

### D2　再生の位置を先頭に戻す（Lv1）

```c
void play_reset(void)
```

| | |
|---|---|
| 目的 | 2 回目の再生も、必ず曲の最初から始める |
| 例 | 呼ぶと、play_pos・play_left・play_time が 0 |

手順：

1. play_pos に 0 を入れる（何番目の部品か）
2. play_left に 0 を入れる（今の部品の残り時間）
3. play_time に 0 を入れる（始めてからの時間）

### D3　再生を始める準備をする（Lv1）

```c
void play_start(short song)
```

| | |
|---|---|
| 目的 | 「曲を覚える」と「先頭に戻す」をまとめる |
| 例 | play_start(SONG_SOS) → SOS の先頭になる |

手順：

1. play_set_song(song) を呼ぶ
2. play_reset を呼ぶ

### D4　今の部品を返す（Lv1）

```c
short play_now_part(void)
```

| | |
|---|---|
| 目的 | 「今は点？ 線？ 休み？」を答える |
| 例 | SOS の先頭なら DOT |

手順：

1. song_part(play_song, play_pos) の値を返す

### D5　今の部品の長さを、残り時間に入れる（Lv1）

```c
void play_load(void)
```

| | |
|---|---|
| 目的 | キッチンタイマーをセットするのと同じ |
| 例 | 今が DOT → play_left が 20 |

手順：

1. play_left に part_ticks(play_now_part()) の値を入れる

### D6　時間を 1 つ進める（Lv1）

```c
void play_count(void)
```

| | |
|---|---|
| 目的 | 残り時間を減らし、始めてからの時間を増やす |
| 例 | 残り 20、経過 0 → 残り 19、経過 1 |

手順：

1. play_left を 1 減らす
2. play_time を 1 増やす

### D7　残り時間が 0 のときだけ、セットする（Lv2）

```c
void play_load_if_empty(void)
```

| | |
|---|---|
| 目的 | 新しい部品に入ったときだけ、1 回セットする |
| 例 | 残り 0 → セットする、残り 5 → 何もしない |

手順：

1. もし play_left が 0 なら、play_load を呼ぶ

### D8　残り時間が 0 になったら、次の部品へ（Lv2）

```c
void play_next_if_done(void)
```

| | |
|---|---|
| 目的 | 点が終わったら休み、休みが終わったら次の点、と進める |
| 例 | 残り 0 → play_pos が 1 増える、残り 5 → そのまま |

手順：

1. もし play_left が 0 なら、play_pos を 1 増やす

### D9　曲が終わったか調べる（Lv2）

```c
short play_is_end(void)
```

| | |
|---|---|
| 目的 | 最後の部品の次まで来たら、再生を終える |
| 例 | OK（11 個）で play_pos が 11 → 1、10 → 0 |

手順：

1. もし play_pos が song_length(play_song) 以上なら、1 を返す
2. そうでなければ、0 を返す

### D10　長すぎないか調べる（Lv2）

```c
short play_is_too_long(void)
```

| | |
|---|---|
| 目的 | 曲の並びを間違えても、15 秒で必ず止めるための保険 |
| 例 | play_time が 1500 → 1、1499 → 0 |

手順：

1. もし play_time が MAX_PLAY_TICKS 以上なら、1 を返す
2. そうでなければ、0 を返す

### D11　今の部品に合わせて、光と車輪を動かす（Lv2）

```c
void play_show(void)
```

| | |
|---|---|
| 目的 | 点と線なら走って光る。休みなら止まって消える |
| 例 | 今が DOT → 前進して、橙と短点の LED が点灯 |

手順：

1. もし part_is_light(play_now_part()) が 1 なら、show_run を呼ぶ
2. そうでなければ、show_stop を呼ぶ
3. morse_lamps_show(play_now_part()) を呼ぶ（短点か長点の LED）

### D12　再生を 0.01 秒分だけ進める（Lv1）

```c
void play_tick(void)
```

| | |
|---|---|
| 目的 | D7・D11・D6・D8 を、正しい順番で 1 回ずつ呼ぶ |
| 例 | 20 回呼ぶと、SOS の最初の点が終わる |

手順：

1. play_load_if_empty を呼ぶ（セットする）
2. play_show を呼ぶ（見せる）
3. play_count を呼ぶ（時間を進める）
4. play_next_if_done を呼ぶ（次へ）

---

## E 進行

`app.c`：待つ → 準備する → 再生する、の順番を決める。

### E1　タイマを 1 増やす（Lv1）

```c
void app_timer_up(void)
```

| | |
|---|---|
| 目的 | 準備を始めてからの時間を数える |
| 例 | app_timer が 5 → 6 |

手順：

1. app_timer を 1 増やす

### E2　「待機」に切り替える（Lv1）

```c
void go_wait(void)
```

| | |
|---|---|
| 目的 | 再生が終わったり、止められたりしたら、ここへ戻る |
| 例 | 呼ぶと app_state が STATE_WAIT、app_timer が 0 |

手順：

1. app_state に STATE_WAIT を入れる
2. app_timer に 0 を入れる

### E3　「準備」に切り替える（Lv1）

```c
void go_ready(void)
```

| | |
|---|---|
| 目的 | いきなり走ると危ないので、1 秒待つ状態を作る |
| 例 | 呼ぶと app_state が STATE_READY、app_timer が 0 |

手順：

1. app_state に STATE_READY を入れる
2. app_timer に 0 を入れる

### E4　「再生」に切り替える（Lv1）

```c
void go_play(void)
```

| | |
|---|---|
| 目的 | 選んだ曲を先頭にセットしてから、再生を始める |
| 例 | 呼ぶと app_state が STATE_PLAY、曲は先頭 |

手順：

1. play_start(app_song) を呼ぶ
2. app_state に STATE_PLAY を入れる
3. app_timer に 0 を入れる

### E5　電源を入れた直後の準備をする（Lv1）

```c
void app_init(void)
```

| | |
|---|---|
| 目的 | ボタンを最初の状態にして、待機から始める |
| 例 | 呼ぶと、待機の状態になる |

手順：

1. sw_init を呼ぶ
2. go_wait を呼ぶ

### E6　準備の 1 秒が終わったか調べる（Lv2）

```c
short ready_is_over(void)
```

| | |
|---|---|
| 目的 | 走り出すタイミングを決める |
| 例 | app_timer が 100 → 1、99 → 0 |

手順：

1. もし app_timer が READY_TICKS 以上なら、1 を返す
2. そうでなければ、0 を返す

### E7　点滅の「点く番」か調べる（Lv2）

```c
short blink_is_on(void)
```

| | |
|---|---|
| 目的 | 時間を 10 で割った答えが偶数なら点灯、奇数なら消灯。0.1 秒ごとに入れ替わる |
| 例 | app_timer が 0〜9 → 1、10〜19 → 0、20〜29 → 1 |

手順：

1. もし (app_timer / BLINK_TICKS) % 2 が 0 なら、1 を返す
2. そうでなければ、0 を返す

### E8　準備中の点滅を見せる（Lv2）

```c
void show_ready(void)
```

| | |
|---|---|
| 目的 | 「もうすぐ走ります」と周りに知らせる |
| 例 | 点く番 → 緑が点灯、消える番 → 消灯 |

手順：

1. もし blink_is_on() が 1 なら、show_wait を呼ぶ（緑が点く）
2. そうでなければ、show_stop を呼ぶ（消える）

### E9　再生を止める理由があるか調べる（Lv3）

```c
short play_must_stop(short button)
```

| | |
|---|---|
| 目的 | 止める理由は 3 つ。どれか 1 つでも当てはまれば止める |
| 例 | 停止ボタン → 1、曲の途中で何もなし → 0 |

手順：

1. もし is_stop_button(button) が 1 なら、1 を返す（停止ボタン）
2. もし play_is_end() が 1 なら、1 を返す（曲の終わり）
3. もし play_is_too_long() が 1 なら、1 を返す（長すぎ）
4. どれでもなければ、0 を返す

### E10　待機中の仕事をする（Lv2）

```c
void do_wait(short button)
```

| | |
|---|---|
| 目的 | 緑を点けて待ち、曲のボタンが押されたら準備へ進む |
| 例 | SW1 → 曲を OK にして、準備へ |

手順：

1. show_wait を呼ぶ
2. もし is_play_button(button) が 1 なら、次の 2 つをする
   - app_song に sw_to_song(button) の値を入れる
   - go_ready を呼ぶ

### E11　準備中の仕事をする（Lv3）

```c
void do_ready(short button)
```

| | |
|---|---|
| 目的 | 点滅しながら 1 秒待つ。停止ボタンなら、走らずに戻る |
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

| | |
|---|---|
| 目的 | 止める理由があれば止め、なければ曲を進める |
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

| | |
|---|---|
| 目的 | コンピュータは速すぎるので、何もしない繰り返しで時間をつぶす |
| 例 | 約 0.01 秒後に戻る（実機で時間を測る） |

手順：

1. i を 0 から始めて、WAIT_LOOP より小さい間くり返す（中身は ; だけ）

---

## F ランプ

`lamp.c`：ブレッドボードの LED 6 個を、ボタンと符号に合わせて光らせる。

### F1　短点の LED を点ける（Lv1）

```c
void dot_lamp_on(void)
```

| | |
|---|---|
| 目的 | 「今は短い点」だと、光る場所で見せる |
| 例 | 呼ぶと LED1 が点く |

手順：

1. 端子 PIN_DOT に 0 を出す（0 で点く）

### F2　短点の LED を消す（Lv1）

```c
void dot_lamp_off(void)
```

| | |
|---|---|
| 目的 | 点が終わったら消す |
| 例 | 呼ぶと LED1 が消える |

手順：

1. 端子 PIN_DOT に 1 を出す（1 で消える）

### F3　長点の LED を点ける（Lv1）

```c
void dash_lamp_on(void)
```

| | |
|---|---|
| 目的 | 「今は長い線」だと、光る場所で見せる |
| 例 | 呼ぶと LED3 が点く |

手順：

1. 端子 PIN_DASH に 0 を出す（0 で点く）

### F4　長点の LED を消す（Lv1）

```c
void dash_lamp_off(void)
```

| | |
|---|---|
| 目的 | 線が終わったら消す |
| 例 | 呼ぶと LED3 が消える |

手順：

1. 端子 PIN_DASH に 1 を出す（1 で消える）

### F5　短点と長点の LED を両方消す（Lv1）

```c
void morse_lamps_off(void)
```

| | |
|---|---|
| 目的 | 休みのときや、止まったときに、まとめて消す |
| 例 | 呼ぶと LED1 も LED3 も消える |

手順：

1. dot_lamp_off を呼ぶ
2. dash_lamp_off を呼ぶ

### F6　ボタンの LED を点ける（Lv1）

```c
void sw_lamp_on(short no)
```

| | |
|---|---|
| 目的 | ボタン 1 個に LED 1 個。番号を足すだけで、4 個を 1 つの関数で扱える |
| 例 | sw_lamp_on(0) → LED4、sw_lamp_on(3) → LED7 が点く |

手順：

1. 端子 PIN_LAMP0 + no に 0 を出す（0 で点く）

### F7　ボタンの LED を消す（Lv1）

```c
void sw_lamp_off(short no)
```

| | |
|---|---|
| 目的 | 選ばれていないボタンの LED を消す |
| 例 | sw_lamp_off(1) → LED5 が消える |

手順：

1. 端子 PIN_LAMP0 + no に 1 を出す（1 で消える）

### F8　ボタンが今押されているか調べる（Lv2）

```c
short is_sw_down(short no)
```

| | |
|---|---|
| 目的 | 押している間だけ光らせて、「押せた」という手ごたえを出す |
| 例 | sw_old[2] が 1 → 1、0 → 0 |

手順：

1. もし sw_old[no] が 1 なら、1 を返す
2. そうでなければ、0 を返す

### F9　そのボタンの曲が選ばれているか調べる（Lv3）

```c
short is_song_chosen(short no)
```

| | |
|---|---|
| 目的 | 手を離したあとも、「今どの曲か」を光で見せ続ける |
| 例 | OK を再生中 → SW1 は 1、SW0 は 0。待機中はどれも 0 |

手順：

1. もし app_state が STATE_WAIT なら、0 を返す（待機中は曲がない）
2. もし sw_to_song(no) が app_song と等しいなら、1 を返す
3. どちらでもなければ、0 を返す

### F10　ボタンの LED を点ける理由があるか調べる（Lv3）

```c
short sw_lamp_must_on(short no)
```

| | |
|---|---|
| 目的 | 理由は 2 つ。「押している」か「その曲が選ばれている」。どちらかなら点ける |
| 例 | 押している → 1、選ばれている → 1、どちらでもない → 0 |

手順：

1. もし is_sw_down(no) が 1 なら、1 を返す
2. もし is_song_chosen(no) が 1 なら、1 を返す
3. どちらでもなければ、0 を返す

### F11　ボタン 1 個分の LED を、点けるか消すかする（Lv2）

```c
void sw_lamp_show(short no)
```

| | |
|---|---|
| 目的 | F10 の答えを、実際の光に変える |
| 例 | 理由がある → 点く、ない → 消える |

手順：

1. もし sw_lamp_must_on(no) が 1 なら、sw_lamp_on(no) を呼ぶ
2. そうでなければ、sw_lamp_off(no) を呼ぶ

### F12　4 個のボタンの LED を全部見直す（Lv4）

```c
void sw_lamps_show(void)
```

| | |
|---|---|
| 目的 | 0.01 秒ごとに 4 個とも見直すので、消し忘れが起きない |
| 例 | SOS の再生中 → LED4 だけが点く |

手順：

1. i を 0 から始めて、SW_COUNT より小さい間くり返す
   - くり返しの中で、sw_lamp_show(i) を呼ぶ

### F13　部品に合わせて、短点か長点の LED を点ける（Lv3）

```c
void morse_lamps_show(short part)
```

| | |
|---|---|
| 目的 | 今の部品が点か線かを、違う LED で見せる |
| 例 | DOT → LED1、DASH → LED3、GAP → 両方消える |

手順：

1. morse_lamps_off を呼ぶ（まず両方消す）
2. もし part が DOT なら、dot_lamp_on を呼ぶ
3. もし part が DASH なら、dash_lamp_on を呼ぶ

---

[← 前の文書：関数の割り振り表](03_function_assignment.md) ｜ [目次](../README.md) ｜ [次の文書：回路設計書 →](05_circuit_design.md)
