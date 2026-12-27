# 第Ⅰ部 環境（1〜5章）

[目次](README.md) ｜ [次：第Ⅱ部 言語 →](part2_language.md)

C の標準ライブラリだけでは本格的な仕事はできません。この部は、**ライブラリを入れてつなぎ、デバッグし、テストし、文書にし、記録し、配布する**ための道具の使い方をまとめています。

---

## 第1章 コンパイルしやすいようにセットアップする

### 要約

- **パッケージマネージャ**（apt・dnf・Homebrew、Windows なら Cygwin や MSYS2）で、コンパイラ・make・デバッガ・ライブラリをまとめて入れる。ライブラリは「開発用（-dev・-devel）」のパッケージも必要。
- コンパイルの最低限は「**どのライブラリを使うか**」と「**ヘッダとライブラリの場所**」をコンパイラに伝えること。`cc hello.c` だけでは足りない。
- 設定は**変数**にまとめる：`CFLAGS`（コンパイルのオプション）、`LDLIBS`（つなぐライブラリ）、`LDFLAGS`（ライブラリの場所）。make はこの変数を使って自動でコンパイルする。
- ライブラリごとのオプションは **pkg-config** に聞けば分かる（`pkg-config --cflags --libs glib-2.0`）。
- ライブラリが見つからないときは、**ヘッダの場所（-I）、リンク時の場所（-L）、実行時の場所（LD_LIBRARY_PATH や rpath）** の 3 つを順に疑う。
- **ライブラリの順番**：リンカは左から右へ読むので、`-l` は**それを使うファイルより後ろ**に書く（`gcc prog.o -lm`）。

### おすすめの CFLAGS

| オプション | 意味 |
|---|---|
| `-g` | デバッグ情報を入れる（GDB で変数名が見える）。遅くならない |
| `-Wall` | 主な警告をすべて出す |
| `-O3`（または `-O0`） | 最適化。デバッグ中は `-O0` にすると変数が消えない |
| `-std=gnu11`（または `c11`・`c17`） | 新しい規格を使う |
| `-I.` | 自分のフォルダのヘッダを探す |

### 最小の makefile

```make
P = program_name
OBJECTS =
CFLAGS = -g -Wall -O3 -std=gnu11
LDLIBS =

$(P): $(OBJECTS)
```

`make program_name` と打つだけで、make は `program_name.c` から作る方法（組み込みのルール）を知っているので、`$(CC) $(CFLAGS) program_name.c $(LDLIBS) -o program_name` を実行します。ライブラリを足すときは `CFLAGS` と `LDLIBS` を増やすだけです。

```make
CFLAGS = -g -Wall -O3 -std=gnu11 `pkg-config --cflags glib-2.0`
LDLIBS = `pkg-config --libs glib-2.0`
```

> **フォロー：「ここに書いて貼り付けるだけ」のコンパイル**
> 本では、ヘッダを全部取り込んだ「ひな形ヘッダ」とシェルの別名を用意し、ちょっとしたコードをすぐ試せる環境を紹介しています。`gcc -x c - ` のように、標準入力からソースを読ませてコンパイルすることもできます（`-x c` で「C のソースとして読む」）。

---

## 第2章 デバッグ、テスト、文書化

### 要約

- **いつもデバッガの下で動かす**。デバッガは壊れたときだけの道具ではなく、変数を見たり書き換えたり（`print i=100`）して、コードと対話するための道具。そのため常に `-g` を付けてコンパイルする。
- **Valgrind** で、未初期化の値の使用、範囲外アクセス、解放したメモリの使用、**メモリリーク**を見つける。
- **単体テスト**：GLib のテストハーネス（`g_test_add_func` など）で、関数ごとに小さなテストを書く。デバッガで見つけた原因は、テストにして残す。
- **Doxygen**：関数の前に `/** … */` で説明を書き、HTML の文書を作る。CWEB（文芸的プログラミング）も紹介。
- **エラーの報告**：利用者が誰か（人か、ほかのプログラムか）で報告の方法を決める。戻り値・errno・標準エラー出力・終了するかどうか。

### GDB の基本コマンド

| コマンド | 働き |
|---|---|
| `gdb ./prog` → `run 引数` | プログラムを起動 |
| `break 関数名`・`break file.c:42` | ブレークポイント |
| `next`（n）・`step`（s）・`continue`（c） | 1 行進む・関数の中へ・次まで |
| `print 式`（p）・`print *arr@10` | 値を表示（配列は @ で個数） |
| `backtrace`（bt）・`frame N`・`up`・`down` | 呼び出しの履歴をたどる |
| `display 式`・`watch 変数` | 毎回表示・変わったら止まる |
| `info locals`・`info args` | 局所変数・引数を一覧 |

### Valgrind

```
valgrind --leak-check=full ./prog
valgrind --db-attach=yes ./prog      # 古い版。新しい版は --vgdb=yes と GDB を組み合わせる
```

### Doxygen の書き方

```c
/** 2 つのベクトルの内積を計算する。
 *
 * \param a 1 つ目のベクトル
 * \param b 2 つ目のベクトル（a と同じ長さ）
 * \return 内積
 */
double dot(gsl_vector const *a, gsl_vector const *b);
```

`doxygen -g` で設定ファイル Doxyfile を作り、`doxygen` で文書を作ります。

---

## 第3章 プロジェクトをパッケージ化する

### 要約

- 共同作業や配布のための、**シェル → makefile → Autotools** の 3 段階。
- シェル（POSIX）の便利な機能：`$(コマンド)`（またはバッククォート）で結果を差し込む、`for f in *.c; do …; done`、`test`・`[ ]` で条件、`&&`・`||` でつなぐ、`fc` で直前のコマンドを編集して再実行。
- **makefile とシェルスクリプトの違い**：make は「**ターゲット・依存・手順**」の組で、必要なものだけを作り直す。手順の行はタブで始める。
- 自動変数：`$@`（ターゲット）、`$<`（最初の依存）、`$^`（すべての依存）、`$*`（拡張子を除いた名前）。
- **Autotools**：`configure.ac` と `Makefile.am` を書くと、`autoreconf -iv` → `./configure` → `make` → `make install` の流れで、相手のシステムに合った makefile を作れる。`make distcheck` で配布用の tar.gz を作り、展開してビルドできるか確かめる。

### Autotools の最小構成

`Makefile.am`

```make
bin_PROGRAMS = hello
hello_SOURCES = hello.c
```

`configure.ac`（`autoscan` で下書きを作れる）

```
AC_INIT([hello], [1.0], [you@example.com])
AM_INIT_AUTOMAKE([foreign])
AC_PROG_CC
AC_CONFIG_FILES([Makefile])
AC_OUTPUT
```

```
autoreconf -iv && ./configure && make && make distcheck
```

---

## 第4章 バージョン管理

### 要約

- **リビジョン管理（Git）**は、作業を「小さな一歩ずつ、安全な地点を記録しながら進める」ことに変える。岩登りで、少し登るたびに確保（カラビナ）を取るのと同じ。
- ファイルに**時間の次元**が加わり、先週の状態との差を見たり、戻したりできる。
- **ブランチ**で実験的な機能を分け、**マージ**や**リベース**で合流させる。**リモート**（GitHub など）と push・pull で共有する。
- Git は「分散型」で、どのコピーも履歴を全部持った独立したリポジトリ。

### Git の流れ

```mermaid
flowchart LR
    W["作業ツリー"] -->|"git add"| I["インデックス<br>（ステージ）"]
    I -->|"git commit"| R["ローカルリポジトリ"]
    R -->|"git push"| Rm["リモート"]
    Rm -->|"git pull / fetch"| R
    R -->|"git checkout / switch"| W
```

| コマンド | 働き |
|---|---|
| `git init`・`git clone URL` | 始める・複製する |
| `git status`・`git diff`・`git log --graph` | 状態・差分・履歴 |
| `git add -p`・`git commit -a -m "…"` | 一部だけ追加・まとめてコミット |
| `git commit --amend` | 直前のコミットを直す |
| `git stash`・`git stash pop` | 作業中の変更を一時退避 |
| `git branch 名前`・`git switch 名前` | ブランチを作る・切り替える |
| `git merge 名前`・`git rebase main` | 合流・付け替え |
| `git remote add origin URL`・`git push -u origin main` | リモートと共有 |

---

## 第5章 他人とうまくやる

### 要約

- ほとんどの言語は C の関数を呼び出せる。その土台は**動的ローディング**：`dlopen`（共有ライブラリを開く）と `dlsym`（名前で関数や変数の番地を取り出す）。Windows では `LoadLibrary`・`GetProcAddress`。
- 例として、利用者が打った C の関数を**その場でコンパイルして共有ライブラリにし、dlopen で読み込んで実行する**小さな C インタプリタを作る。
- ほかの言語から使ってもらうために：**単純な型（数・文字列・配列）でやりとりする**関数、構造体はポインタで渡して中身は C 側で扱う、メモリの確保と解放は同じ側で行う、など。
- **Python** との連携（拡張モジュール）を例に、Autotools で C のライブラリと Python のパッケージをまとめてビルド・インストールする方法を説明する。

```c
#include <dlfcn.h>
void *h = dlopen("./libfn.so", RTLD_LAZY);
double (*fn)(double) = (double (*)(double))dlsym(h, "fn");
printf("%g\n", fn(2.0));
dlclose(h);
/* gcc main.c -ldl（glibc 2.34 以降は -ldl なしでも可） */
```

---

[目次](README.md) ｜ [次：第Ⅱ部 言語 →](part2_language.md)
