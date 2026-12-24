/* 問題 6-1：コマンドライン引数の整数をすべて足して表示する */
#include <stdio.h>
#include <stdlib.h>                          /* atoi */

int main(int argc, char *argv[]) {
    int i, sum = 0;

    /* argv[0] はプログラム名なので、1 番目から使う */
    for (i = 1; i < argc; i++) {
        int n = atoi(argv[i]);               /* "12" のような文字列を整数 12 に */
        printf("%d ", n);
        sum += n;
    }
    printf("\n合計:%d\n", sum);
    return 0;
}
