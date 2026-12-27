# 第Ⅲ部 基本ツール（19〜22章）

[← 第Ⅱ部 標準ライブラリ](part2_stdlib.md) ｜ [目次](README.md) ｜ [次：早見表 →](reference.md)

---

## 19章 GCC でコンパイル

### 要約

- GCC（GNU Compiler Collection）は、**プリプロセス → コンパイル → アセンブル → リンク**の 4 段階をまとめて実行する。途中で止めるオプションがある。
- 警告は多めに出し（`-Wall -Wextra`）、規格を指定する（`-std=c11`）。`-pedantic` で規格外の拡張を警告。
- 最適化は `-O0`〜`-O3`・`-Os`。デバッグ時は `-g -O0`（または `-Og`）。
- プロファイリングは `-pg` ＋ `gprof`、カバレッジは `--coverage` ＋ `gcov`。

### 段階とオプション

```mermaid
flowchart LR
    A["hello.c"] -->|"gcc -E"| B["hello.i<br>プリプロセス済み"]
    B -->|"gcc -S"| C["hello.s<br>アセンブリ"]
    C -->|"gcc -c"| D["hello.o<br>オブジェクト"]
    D -->|"gcc（リンク）"| E["a.out / -o 名前"]
```

| オプション | 働き |
|---|---|
| `-E` | プリプロセスだけ（結果は標準出力） |
| `-S` | アセンブリ（.s）まで |
| `-c` | オブジェクト（.o）まで。リンクしない |
| `-o file` | 出力ファイル名 |
| `-save-temps` | 途中のファイル（.i・.s・.o）を残す |
| `-v` | 実行している各段階のコマンドを表示 |

### よく使うオプション

| 分類 | オプション | 意味 |
|---|---|---|
| 規格 | `-std=c99`・`-std=c11`・`-std=c17`・`-std=gnu11` | 規格（gnu は GNU 拡張付き） |
| | `-pedantic`（`-pedantic-errors`） | 規格に厳密に従わないものを警告（エラー） |
| 警告 | `-Wall` | 主な警告 |
| | `-Wextra` | 追加の警告 |
| | `-Werror` | 警告をエラーにする |
| | `-Wconversion`・`-Wshadow`・`-Wformat=2` | 型変換・名前の隠蔽・書式 |
| | `-w` | 警告をすべて消す |
| 最適化 | `-O0`（既定）・`-O1`・`-O2`・`-O3` | 最適化の強さ |
| | `-Os` | 大きさ優先 |
| | `-Og` | デバッグしやすい最適化 |
| | `-march=native` | このマシンの CPU 命令を使う |
| デバッグ | `-g`（`-ggdb`・`-g3`） | デバッグ情報（g3 はマクロも） |
| | `-fsanitize=address,undefined` | 実行時にメモリ違反・未定義動作を検出 |
| プリプロセッサ | `-DNAME`・`-DNAME=値` | マクロ定義 |
| | `-UNAME` | 定義を消す |
| | `-I dir` | ヘッダを探すフォルダ |
| | `-M`・`-MM`・`-MMD` | 依存関係を出力（makefile 用） |
| リンク | `-l名前` | `lib名前.so`・`.a` をリンク（**後ろに書く**） |
| | `-L dir` | ライブラリを探すフォルダ |
| | `-static` | 静的リンク |
| | `-shared -fPIC` | 共有ライブラリを作る |
| | `-Wl,オプション` | リンカへ渡す（`-Wl,-rpath,/opt/lib`） |
| 解析 | `-pg` → `gprof ./a.out gmon.out` | 関数ごとの実行時間 |
| | `--coverage` → `gcov file.c` | 各行の実行回数 |

### 環境変数

| 変数 | 働き |
|---|---|
| `CPATH`・`C_INCLUDE_PATH` | ヘッダを探す追加のフォルダ |
| `LIBRARY_PATH` | リンク時にライブラリを探すフォルダ |
| `LD_LIBRARY_PATH` | **実行時**に共有ライブラリを探すフォルダ |
| `TMPDIR` | 一時ファイルの置き場 |

---

## 20章 make で C プログラムをビルドする

### 要約

- make は **makefile** のルールに従い、**更新日時が新しくなったファイルに依存するものだけ**を作り直す。
- ルールは「**ターゲット: 依存ファイル**」と、**タブで始まる**コマンド行。
- **組み込みのパターンルール**があるので、`.c` → `.o` → 実行ファイルは書かなくても作れる。
- **変数**（`CC`・`CFLAGS`・`LDLIBS`）、**自動変数**（`$@`・`$<`・`$^`）、**関数**（`$(wildcard)`・`$(patsubst)`）、**phony ターゲット**（`clean` など）を使う。

### makefile の例

```make
CC      = gcc
CFLAGS  = -std=c11 -Wall -Wextra -g
LDLIBS  = -lm

SRCS = $(wildcard *.c)            # フォルダ内の .c 全部
OBJS = $(SRCS:.c=.o)              # .c → .o に置き換え（patsubst と同じ）

circle: $(OBJS)
	$(CC) $(CFLAGS) $^ $(LDLIBS) -o $@

%.o: %.c circle.h                 # パターンルール
	$(CC) $(CFLAGS) -c $< -o $@

.PHONY: clean
clean:
	$(RM) circle $(OBJS)
```

### 自動変数

| 変数 | 意味 |
|---|---|
| `$@` | ターゲットのファイル名 |
| `$<` | 最初の依存ファイル |
| `$^` | すべての依存ファイル（重複なし） |
| `$+` | すべての依存ファイル（重複あり、ライブラリの順序用） |
| `$?` | ターゲットより新しい依存ファイル |
| `$*` | パターンの `%` に一致した部分（語幹） |

### 変数の代入

| 書き方 | 意味 |
|---|---|
| `X = 値` | 使うときに展開（再帰展開） |
| `X := 値` | その場で展開（単純展開） |
| `X ?= 値` | 未定義のときだけ代入 |
| `X += 値` | 追加 |
| `make CFLAGS=-O2` | コマンドラインから上書き |

### よく使う関数

| 関数 | 例 |
|---|---|
| `$(wildcard パターン)` | `$(wildcard src/*.c)` |
| `$(patsubst 元,先,文字列)` | `$(patsubst %.c,%.o,$(SRCS))` |
| `$(subst 元,先,文字列)` | 単純な置換 |
| `$(addprefix 前,名前)`・`$(addsuffix 後,名前)` | `$(addprefix build/,$(OBJS))` |
| `$(notdir …)`・`$(dir …)`・`$(basename …)` | パスの分解 |
| `$(filter パターン,…)`・`$(filter-out …)` | 絞り込み |
| `$(shell コマンド)` | シェルの結果 |
| `$(foreach v,リスト,式)`・`$(call 変数,引数)` | 繰り返し・ユーザ定義関数 |

### 特殊ターゲットと実行オプション

| 項目 | 意味 |
|---|---|
| `.PHONY: clean all` | ファイルではないターゲット |
| `.DEFAULT_GOAL := all` | 既定のターゲット |
| `.SUFFIXES:` | 古い拡張子ルールを消す |
| `.DELETE_ON_ERROR:` | 失敗したらターゲットを消す |
| `make -n`（`--dry-run`） | 実行せずにコマンドを表示 |
| `make -j4` | 4 つ並列に実行 |
| `make -B` | 全部作り直す |
| `make -C dir` | フォルダを移ってから実行 |
| `make -f file` | 別の makefile を使う |
| `make -p` | 組み込みルールと変数を表示 |
| コマンド行の `@` | コマンドを表示しない |
| コマンド行の `-` | エラーでも続ける |

---

## 21章 GDB でデバッグする

### 要約

- `-g` を付けてコンパイルし、`gdb ./prog` で起動する。
- **ブレークポイント**で止め、**1 行ずつ実行**し、**変数を表示・変更**し、**呼び出し履歴**をたどる。
- **ウォッチポイント**で、変数が変わった瞬間に止める。
- 異常終了したプログラムの**コアファイル**を読めば、落ちた場所と変数の値が分かる。

### 起動

| 書き方 | 意味 |
|---|---|
| `gdb ./prog` | 起動して `(gdb)` で待つ |
| `gdb --args ./prog a b` | 引数付き |
| `gdb ./prog core` | コアファイルを調べる |
| `gdb -p PID` | 動いているプロセスにつなぐ |
| `gdb -q`・`-nx`・`-x file` | 挨拶なし・初期化ファイルを読まない・コマンドを実行 |
| `gdb -tui` | ソースを画面に表示する TUI モード |

### コマンド

| 分類 | コマンド（省略形） | 働き |
|---|---|---|
| 実行 | `run`（r）`引数` | 実行開始 |
| | `start` | main の先頭で止める |
| | `continue`（c） | 次の停止まで |
| | `next`（n） | 次の行（関数に入らない） |
| | `step`（s） | 次の行（関数に入る） |
| | `finish` | 今の関数から戻るまで |
| | `until`（u）`行` | その行まで |
| | `kill`・`quit`（q） | 終了 |
| 停止 | `break`（b）`関数`・`file.c:行` | ブレークポイント |
| | `b 行 if 条件` | 条件付き |
| | `tbreak` | 1 回だけ止まる |
| | `info break`・`delete N`・`disable N`・`enable N` | 一覧・削除・無効・有効 |
| | `watch 式`・`rwatch`・`awatch` | 書き込み・読み出し・両方で止まる |
| 表示 | `print`（p）`式` | 値（`p/x` で 16 進、`p *arr@n` で配列） |
| | `display 式`・`undisplay N` | 止まるたびに表示 |
| | `info locals`・`info args` | 局所変数・引数 |
| | `ptype 変数`・`whatis` | 型 |
| | `x/8xb &var` | メモリの中身（8 個、16 進、バイト） |
| | `set var x = 5` | 値を変える |
| ソース | `list`（l）`関数・行` | ソース表示 |
| スタック | `backtrace`（bt） | 呼び出し履歴 |
| | `frame`（f）`N`・`up`・`down` | フレームの移動 |
| その他 | `help コマンド` | ヘルプ |
| | Enter | 前のコマンドを繰り返す |

### コアファイルの解析

```sh
ulimit -c unlimited        # コアファイルを作れるようにする
./prog                     # Segmentation fault (core dumped)
gdb ./prog core            # （systemd 環境では coredumpctl gdb）
(gdb) bt                   # 落ちた場所と呼び出し履歴
(gdb) frame 1
(gdb) info locals
```

---

## 22章 C の IDE を使う

### 要約

- **IDE**（統合開発環境）は、エディタ・ビルド・デバッガを 1 つの GUI にまとめたもの。本では **Eclipse CDT** を例に説明している。
- Eclipse の画面は **パースペクティブ**（C/C++・Debug など作業ごとの画面構成）と **ビュー**（Project Explorer・Outline・Console・Problems など）でできている。
- プロジェクトを作って（Managed Build なら makefile を自動生成、Makefile プロジェクトなら既存の makefile を使う）、ビルドして実行する。
- **Debug パースペクティブ**では、GDB を使ったデバッグを GUI で行える：ブレークポイントは行番号の左をダブルクリック、Step Into（F5）・Step Over（F6）・Step Return（F7）・Resume（F8）、**Variables ビュー**で変数の値、**Expressions ビュー**で式を監視。

| IDE の操作 | GDB のコマンド |
|---|---|
| ブレークポイントを置く | `break` |
| Resume（F8） | `continue` |
| Step Over（F6） | `next` |
| Step Into（F5） | `step` |
| Step Return（F7） | `finish` |
| Variables ビュー | `info locals` |
| Expressions ビュー | `display` |
| Debug ビューのスタック | `backtrace` |

> **フォロー：ほかの IDE でも同じ**
> VS Code（C/C++ 拡張）、CLion などでも、中身は GCC・make（CMake）・GDB の組み合わせです。19〜21 章のコマンドを知っていると、IDE の設定やエラーの意味が分かりやすくなります。

---

[← 第Ⅱ部 標準ライブラリ](part2_stdlib.md) ｜ [目次](README.md) ｜ [次：早見表 →](reference.md)
