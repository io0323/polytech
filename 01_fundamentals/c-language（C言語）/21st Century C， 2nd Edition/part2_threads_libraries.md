# 第Ⅱ部 並列処理とライブラリ（12〜13章）

[← 第Ⅱ部 言語](part2_language.md) ｜ [目次](README.md) ｜ [次：付録A C 101 →](appendix_c101.md)

---

## 第12章 並列スレッド

### 要約

- 今のコンピュータはほぼ**マルチコア**。シングルスレッドでは性能を使い切れない。
  - コア数の確認：Linux `grep cores /proc/cpuinfo`（または `nproc`）、Mac `sysctl hw.logicalcpu`
- 方法は 3 つ：**OpenMP**（プラグマで指示）、**POSIX スレッド（pthreads）**、**C11 の `<threads.h>`**。
- まずは **OpenMP の 1 行** `#pragma omp parallel for` で for ループを分ける。
- **安全に並列化できる条件**：各回の処理が独立していること。共有する変数への書き込みがあると**競合（データ競合）**が起こる。
- 対策：
  - 集計は `reduction` 節（map-reduce）
  - 守る区間は **クリティカル領域**・**ミューテックス**
  - 1 つの変数だけなら **アトミック**
  - スレッドごとのコピーは **`_Thread_local`**
- **逐次一貫性**：コンパイラや CPU は命令の順番を入れ替えることがあるので、スレッド間の順番はアトミックやロックで保証する。

### OpenMP の書き方

| 書き方 | 働き |
|---|---|
| `#pragma omp parallel for` | 次の for ループを各スレッドに分ける |
| `#pragma omp parallel for reduction(+:sum)` | 各スレッドの `sum` を最後に足し合わせる |
| `#pragma omp parallel sections` ＋ `#pragma omp section` | 別々の処理を並列に（UI と計算など） |
| `#pragma omp critical` | 同時に 1 スレッドだけが入れる区間 |
| `#pragma omp atomic` | 次の 1 つの更新をアトミックに |
| `omp_get_thread_num()`・`omp_get_num_threads()` | 自分の番号・スレッド数 |
| 環境変数 `OMP_NUM_THREADS=4` | スレッド数を指定 |
| コンパイル `gcc -fopenmp` | OpenMP を有効にする（clang も同じ） |

```c
#include <stdio.h>

int main(void) {
    long long sum = 0;
    #pragma omp parallel for reduction(+:sum)
    for (int i = 1; i <= 1000000; i++)
        sum += i;
    printf("%lld\n", sum);    /* 500000500000 */
}
/* gcc -O2 -fopenmp sum.c */
```

> **フォロー：reduction を忘れると**
> `sum += i` を複数のスレッドが同時に行うと、読み出してから書き戻すまでの間に別のスレッドの書き込みが消え、毎回違う（小さい）答えになります。これがデータ競合です。

### pthreads・C11 threads の対応表

| 働き | pthreads | C11 `<threads.h>` |
|---|---|---|
| スレッドを作る | `pthread_create(&t, NULL, fn, arg)` | `thrd_create(&t, fn, arg)` |
| 終わるのを待つ | `pthread_join(t, &ret)` | `thrd_join(t, &ret)` |
| 関数の形 | `void *fn(void *arg)` | `int fn(void *arg)` |
| ミューテックス | `pthread_mutex_lock` / `unlock` | `mtx_lock` / `mtx_unlock` |
| 条件変数 | `pthread_cond_wait` / `signal` | `cnd_wait` / `cnd_signal` |
| スレッドローカル | `pthread_key_create` など | `_Thread_local`（`thread_local`） |
| リンク | `-pthread` | `-pthread`（glibc 2.28 以降） |

```c
#include <pthread.h>
#include <stdio.h>

typedef struct { int id; long result; } job;   /* 引数と結果は構造体にまとめる */

void *work(void *arg) {
    job *j = arg;
    j->result = (long)j->id * j->id;
    return NULL;
}

int main(void) {
    pthread_t t[4];
    job jobs[4];
    for (int i = 0; i < 4; i++) {
        jobs[i] = (job){.id = i};
        pthread_create(&t[i], NULL, work, &jobs[i]);
    }
    for (int i = 0; i < 4; i++) {
        pthread_join(t[i], NULL);
        printf("%d -> %ld\n", jobs[i].id, jobs[i].result);
    }
}
/* gcc -pthread th.c */
```

### C11 アトミック

```c
#include <stdatomic.h>

atomic_int counter = 0;
/* どのスレッドからでも安全に */
atomic_fetch_add(&counter, 1);    /* または counter++ でもアトミックになる */
int now = atomic_load(&counter);
```

---

## 第13章 ライブラリ

### 要約

- 最近の C ライブラリは「**簡単なインターフェース**」を用意していて、面倒なメモリの準備まで引き受けてくれる。自作する前に探す。
- 紹介されている主なライブラリ：

| ライブラリ | 用途 | pkg-config 名・リンク |
|---|---|---|
| **GLib** | リンクリスト、ハッシュ表、文字列、Unicode、テスト、ファイル、イベントループ | `glib-2.0` |
| **POSIX**（標準） | 正規表現 `<regex.h>`、ファイルのメモリマップ `mmap` | — |
| **GSL**（GNU Scientific Library） | ベクトル・行列、統計、最適化、乱数、数値積分 | `gsl`（`-lgsl -lgslcblas -lm`） |
| **SQLite** | ファイル 1 つのデータベース | `sqlite3` |
| **libxml2** | XML の読み書き、XPath | `libxml-2.0` |
| **libcurl** | HTTP などでのデータ取得 | `libcurl` |

### POSIX 正規表現

```c
#include <regex.h>
#include <stdio.h>

int main(void) {
    regex_t re;
    regcomp(&re, "^[0-9]+[a-z]+$", REG_EXTENDED | REG_NOSUB);  /* コンパイル */
    printf("%d\n", regexec(&re, "12abc", 0, NULL, 0) == 0);    /* 1（一致） */
    printf("%d\n", regexec(&re, "abc12", 0, NULL, 0) == 0);    /* 0 */
    regfree(&re);                                              /* 後片付け */
}
```

| 関数 | 働き |
|---|---|
| `regcomp(&re, パターン, フラグ)` | パターンを準備（`REG_EXTENDED` で拡張正規表現、`REG_ICASE` で大小無視） |
| `regexec(&re, 文字列, n, 一致位置, 0)` | 照合。一致で 0。`regmatch_t` の配列で部分一致の位置が分かる |
| `regerror`・`regfree` | エラー文字列・解放 |

### mmap で巨大なファイルを配列として扱う

```c
#include <fcntl.h>
#include <sys/mman.h>
#include <unistd.h>

int fd = open("data.bin", O_RDWR);
size_t size = 1000000 * sizeof(double);
double *d = mmap(NULL, size, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
d[42] = 3.14;           /* 書くとファイルに反映される */
msync(d, size, MS_SYNC);
munmap(d, size);
close(fd);
```

> **フォロー：mmap の利点**
> ファイルの中身をメモリと同じように添字で読み書きでき、必要な部分だけが OS によって読み込まれます。メモリより大きいデータも扱えます。

### SQLite の基本

```c
#include <sqlite3.h>

sqlite3 *db;
sqlite3_open("test.db", &db);
sqlite3_exec(db, "CREATE TABLE IF NOT EXISTS t(x INTEGER);"
                 "INSERT INTO t VALUES (1), (2);", NULL, NULL, NULL);
sqlite3_close(db);
/* gcc db.c -lsqlite3 */
```

### libcurl の「簡単インターフェース」

```c
#include <curl/curl.h>

CURL *c = curl_easy_init();
curl_easy_setopt(c, CURLOPT_URL, "https://example.com/");
CURLcode res = curl_easy_perform(c);    /* 本文は標準出力へ（書き込み関数で変更可） */
curl_easy_cleanup(c);
```

---

## エピローグ

ここまでで、ライブラリを土台にしたモダンなコード、使いやすいインターフェース、文書、テスト、Git、Autotools による配布まで、ひと通りの道具がそろいました。**探しても合うライブラリがなければ、自分で書いて世に出せばよい** ―― それが本書の「パンク」な結論です。

---

[← 第Ⅱ部 言語](part2_language.md) ｜ [目次](README.md) ｜ [次：付録A C 101 →](appendix_c101.md)
