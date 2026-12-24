/* 問題 7-1：1～10 の乱数を 4 個作り、qsort で降順（大きい順）に並べ替える */
#include <stdio.h>
#include <stdlib.h>                          /* rand, srand, qsort */
#include <time.h>

#define SIZE 4

void show(const int *array);
int desc(const void *a, const void *b);

int main(void) {
    int a[SIZE], i;

    srand((unsigned)time(NULL));
    for (i = 0; i < SIZE; i++) {
        a[i] = rand() % 10 + 1;
    }
    show(a);                                 /* 並べ替え前 */
    qsort(a, SIZE, sizeof(int), desc);       /* 比べ方は desc 関数に任せる */
    show(a);                                 /* 並べ替え後 */
    return 0;
}

/* 降順の比較関数：a を b より前にしたいとき負の値を返す
   昇順なら *a - *b、降順は引き算の順番を逆にして *b - *a */
int desc(const void *a, const void *b) {
    int x = *(const int *)a;                 /* void* を int* に直してから読む */
    int y = *(const int *)b;
    return y - x;
}

void show(const int *array) {
    int i;
    for (i = 0; i < SIZE; i++) {
        printf("%d ", array[i]);
    }
    printf("\n");
}
