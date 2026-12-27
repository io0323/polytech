# 21st Century C， 2nd Edition（21世紀のC 第2版）

1980〜90 年代の教科書のままではなく、**C99・C11 以降の機能と、今どきの開発ツール**を使って C を書くための本です。「C はパンクロック。キーワードは少なく荒削りだが、何でもできる」という立場で、古い習慣を捨て、ライブラリとツールを使って楽に書くことをすすめています。

このフォルダは、章ごとの要約と、すぐ使えるリファレンスをまとめたものです。コード例は、要点を示すためにこのノート用に書いたものです（gcc 13・`-std=c11` で動作確認）。

## 📚 ノート

| ノート | 内容 |
|---|---|
| [第Ⅰ部 環境（1〜5章）](part1_environment.md) | パッケージマネージャ、コンパイルとリンク、makefile、pkg-config、GDB・Valgrind、単体テスト、Doxygen、シェルと Autotools、Git、Python との連携 |
| [第Ⅱ部 言語（6〜11章）](part2_language.md) | ポインタと 3 種類のメモリ、捨ててよい古い構文、教科書に載らない重要構文（マクロ・static・const）、文字列（asprintf・UTF-8）、複合リテラル・指定初期化子・可変長マクロ、C でのオブジェクト指向 |
| [第Ⅱ部 並列処理とライブラリ（12〜13章）](part2_threads_libraries.md) | OpenMP・pthreads・C11 スレッド、_Thread_local、ミューテックス、アトミック、GLib・POSIX（正規表現・mmap）・GSL・SQLite・libxml2・libcurl |
| [付録A C 101](appendix_c101.md) | スクリプト言語を知っている人向けの C の基本（構造・型・ポインタ・コンパイル） |
| [📌 リファレンス（チートシート）](reference.md) | コンパイラオプション、makefile のひな形、モダン C の構文早見表、GDB・Valgrind・Git のコマンド、OpenMP の書き方 |

## 🗺 この本の考え方（全体の要約）

| 古い習慣 | 21 世紀の C |
|---|---|
| 関数の先頭で変数をまとめて宣言 | **使う場所で宣言**する（C99） |
| `main` の最後に `return 0;` | **省略してよい**（main は 0 を返す） |
| 配列の大きさが実行時に決まるなら malloc | **可変長配列（VLA）**で自動変数として確保 |
| 文字列を作るたびに長さを計算して malloc | **`asprintf`** に任せる |
| 構造体を位置で初期化 `{"Joe", 22, 75}` | **指定初期化子** `{.name="Joe", .age=22}` |
| 何でも自作 | **ライブラリ**（GLib・GSL・SQLite など）を使う。パッケージマネージャで入れて pkg-config でつなぐ |
| printf でデバッグ | **常にデバッガ（GDB）**の下で動かす。メモリは **Valgrind** で調べる |
| 手で gcc を打つ | **make**（さらに Autotools）で自動化。変更は **Git** で記録 |
| スレッドは難しい | **OpenMP の 1 行**（`#pragma omp parallel for`）から始める |

```mermaid
flowchart LR
    A["パッケージマネージャ<br>ツールとライブラリを入れる"] --> B["make ＋ pkg-config<br>コンパイルとリンク"]
    B --> C["GDB・Valgrind・単体テスト<br>デバッグと検査"]
    C --> D["Doxygen<br>文書化"]
    D --> E["Git<br>バージョン管理"]
    E --> F["Autotools<br>配布用パッケージ"]
```

## 📖 章の一覧

| 部 | 章 | ひとことで |
|---|---|---|
| Ⅰ 環境 | 1 コンパイルしやすいようにセットアップする | パッケージマネージャ、`CFLAGS`・`LDLIBS`、pkg-config、最小の makefile |
| | 2 デバッグ、テスト、文書化 | GDB、Valgrind、GLib のテストハーネス、Doxygen、エラーの報告 |
| | 3 プロジェクトをパッケージ化する | シェルの便利な構文、makefile と Autotools（configure.ac・Makefile.am） |
| | 4 バージョン管理 | Git の基本（commit・diff・branch・merge・rebase・remote） |
| | 5 他人とうまくやる | dlopen・dlsym、Python から C を呼ぶ、Autotools でまとめてビルド |
| Ⅱ 言語 | 6 相棒のポインター | 自動・静的・手動の 3 つのメモリ、コピーとエイリアス、ポインタ演算、typedef |
| | 7 教科書が時間を割く本質的でない構文 | return 0 の省略、宣言は使う場所で、VLA、キャストを減らす、enum・goto・switch の注意 |
| | 8 教科書に載っていない重要な構文 | 堅牢なマクロ、プリプロセッサ、static と extern（リンケージ）、const |
| | 9 より簡単なテキスト処理 | asprintf、strtok、Unicode（UTF-8）と GLib |
| | 10 より良い構造 | 複合リテラル、可変長マクロ、指定初期化子、構造体を返す、引数のデフォルト値、void* |
| | 11 C でのオブジェクト指向 | 構造体＋関数、new/copy/free、継承に代わる埋め込み、_Generic、参照カウント |
| | 12 並列スレッド | OpenMP、pthreads、C11 threads、_Thread_local、mutex、atomic |
| | 13 ライブラリ | GLib、POSIX（regex・mmap）、GSL、SQLite、libxml2、libcurl |
| 付録 | A C 101 | C の基本の早回り |

関連：[Cクイックリファレンス 第2版](../Cクイックリファレンス%20第2版/README.md)（言語と標準ライブラリの辞書）
