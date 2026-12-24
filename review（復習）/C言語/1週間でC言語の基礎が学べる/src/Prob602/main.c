/* 問題 6-2：malloc で int 10 個分を確保し、1～10 を入れて表示してから free する */
#include <stdio.h>
#include <stdlib.h>                          /* malloc, free */

#define N 10

int main(void) {
    int i;
    int *a = malloc(sizeof(int) * N);        /* int 10 個分のメモリを借りる */

    if (a == NULL) {                         /* 確保に失敗したら NULL が返る */
        printf("メモリを確保できませんでした\n");
        return 1;
    }

    for (i = 0; i < N; i++) {                /* 配列と同じように a[i] で使える */
        a[i] = i + 1;
    }
    for (i = 0; i < N; i++) {
        printf("%d ", a[i]);
    }
    printf("\n");

    free(a);                                 /* 使い終わったら必ず返す */
    return 0;
}
