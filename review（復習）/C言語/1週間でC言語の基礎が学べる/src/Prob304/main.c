/* 問題 3-4：配列の要素を表示し、合計・平均・最大・最小を求める */
#include <stdio.h>

int main(void) {
    int a[] = { 3, 2, 9, 8, 5, 6, 5, 4, 1 };
    int n = sizeof(a) / sizeof(a[0]);        /* 要素数（9）を計算で求める */
    int i;
    int sum = 0;                             /* 合計は 0 から足していく */
    int max = a[0];                          /* 最大・最小は先頭の値を */
    int min = a[0];                          /* 「仮の答え」にしておく   */

    for (i = 0; i < n; i++) {
        printf("%d ", a[i]);
        sum += a[i];
        if (a[i] > max) {                    /* もっと大きい値が出たら更新 */
            max = a[i];
        }
        if (a[i] < min) {                    /* もっと小さい値が出たら更新 */
            min = a[i];
        }
    }
    printf("\n");

    /* int ÷ int だと小数が切り捨てられるので、double にしてから割る */
    double avg = (double)sum / n;
    printf("合計値:%d 平均値:%lf 最大値:%d 最小値:%d\n", sum, avg, max, min);
    return 0;
}
