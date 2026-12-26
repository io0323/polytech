# C 担当：モールス信号

[WBS](../05_wbs.md) ｜ [詳細設計書](../03_detailed_design.md) ｜ [目次](../../README.md)

**表：文書情報表**

| 項目 | 内容 |
|---|---|
| 氏名 | |
| 作るファイル | `exercise/song.c`（9 個） |
| 役割 | モールス信号の並びと、点や線の長さを用意する |
| リクエスト | 「次の部品と長さは？」 |
| レスポンス | 部品の種類と長さ |
| WBS | 2.3（3〜5 日目） |

---

## 1. 作業の一覧

上から順に作る。「日」は、合格させる目安の日。

**表：作業一覧表（チェックリスト）**

| 番号 | Lv | 名前 | すること | 日 | 合格 |
|---|---|---|---|---|---|
| C1 | 1 | `SOS_DATA` | SOS の並びを書く | 3〜4 | ☐ |
| C2 | 1 | `OK_DATA` | OK の並びを書く | 3〜4 | ☐ |
| C3 | 1 | `BOTH_DATA` | SOS と OK をつなげて書く | 3〜4 | ☐ |
| C4 | 3 | `song_length` | モールス信号の部品の数を返す | 5 | ☐ |
| C5 | 3 | `song_part` | モールス信号の n 番目の部品を返す | 5 | ☐ |
| C6 | 3 | `part_units` | 部品の長さを返す | 5 | ☐ |
| C7 | 1 | `part_ticks` | 部品の長さを時間に直す | 5 | ☐ |
| C8 | 3 | `part_is_light` | 光る部品か調べる | 5 | ☐ |
| C9 | 4 | `song_total_units` | モールス信号全体の長さを足し算する | 5 | ☐ |

C9 は点検用。遅れたときは省ける。

### 作る手順

1. `vs2022/exercise.sln` を Visual Studio 2022 で開き、`song.c` を開く。
2. 自分の番号の「手順」のコメントのすぐ下に、C 言語を書く。
3. 「書けたら、この行を消す」とある行を消す。
4. Ctrl ＋ F5 で実行し、番号（例：C1）を入力して採点する。
5. `OK` が出たら、上の表の「合格」に印を付ける。

変数の型は `short` を使い、`int` は使わない。関数の名前と `( )` の中は変えない。

---

## 2. 関数の仕様

**表：関数仕様表（各関数とも同じ形）**

「手順」の 1 つが、コード 1 行か、`if` 1 つに当たる。

### C1　SOS の並びを書く（Lv1）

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

### C2　OK の並びを書く（Lv1）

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

### C3　SOS と OK をつなげて書く（Lv1）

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

### C4　モールス信号の部品の数を返す（Lv3）

```c
short song_length(short song)
```

| 項目 | 内容 |
|---|---|
| 目的 | どこまで進んだらモールス信号が終わりかを知るため |
| 引数 | `song`：モールス信号の番号。`SONG_NONE` でもよい |
| 戻り値 | 部品の数（17・11・29）。モールス信号がなければ 0 |
| 呼び出す関数 | C1 `SOS_DATA`、C2 `OK_DATA`、C3 `BOTH_DATA` |
| 呼び出し元 | C9 `song_total_units`、D9 `play_is_end` |
| 例 | SONG_SOS → 17、SONG_NONE → 0 |

手順：

1. もし song が SONG_SOS なら、SOS_LENGTH を返す
2. もし song が SONG_OK なら、OK_LENGTH を返す
3. もし song が SONG_BOTH なら、BOTH_LENGTH を返す
4. どれでもなければ、0 を返す

### C5　モールス信号の n 番目の部品を返す（Lv3）

```c
short song_part(short song, short n)
```

| 項目 | 内容 |
|---|---|
| 目的 | 再生する人が「次は何？」と聞けるようにする |
| 引数 | `song`：モールス信号の番号（`SONG_SOS`・`SONG_OK`・`SONG_BOTH`）<br>`n`：何番目の部品か（0 から数える。モールス信号の長さより小さいこと） |
| 戻り値 | 部品。モールス信号がなければ `GAP` |
| 呼び出す関数 | C1 `SOS_DATA`、C2 `OK_DATA`、C3 `BOTH_DATA` |
| 呼び出し元 | C9 `song_total_units`、D4 `play_now_part` |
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

### C7　部品の長さを時間に直す（Lv1）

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

### C8　光る部品か調べる（Lv3）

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

### C9　モールス信号全体の長さを足し算する（Lv4）

```c
short song_total_units(short song)
```

| 項目 | 内容 |
|---|---|
| 目的 | C1〜C3 の並べ間違いを見つける点検用。走行には使わない |
| 引数 | `song`：モールス信号の番号（`SONG_SOS`・`SONG_OK`・`SONG_BOTH`） |
| 戻り値 | 長さの合計（単位） |
| 呼び出す関数 | C4 `song_length`、C6 `part_units`、C5 `song_part` |
| 呼び出し元 | 点検用（テストからだけ使う） |
| 例 | SONG_SOS → 27、SONG_OK → 23、SONG_BOTH → 57 |

手順：

1. n を 0 から始めて、song_length(song) より小さい間くり返す
   - くり返しの中で、total に part_units(song_part(song, n)) を足す
2. くり返しが終わったら、total を返す
