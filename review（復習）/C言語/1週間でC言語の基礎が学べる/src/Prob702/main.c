/* 問題 7-2：文字列の配列を辞書順（昇順）に並べ替える（隣どうしを比べるバブルソート） */
#include <stdio.h>
#include <string.h>                          /* strcmp（忘れるとコンパイルで警告・エラー） */

#define SIZE 5

void show(char *array[]);

int main(void) {
    char *a[SIZE] = { "banana", "apple", "orange", "lemon", "pineapple" };
    int i, j;

    show(a);
    for (i = 0; i < SIZE - 1; i++) {
        /* 1 周ごとに、いちばん後ろの文字列が右端に決まる */
        for (j = 0; j < SIZE - 1 - i; j++) {
            if (strcmp(a[j], a[j + 1]) > 0) {     /* 前のほうが辞書で後ろなら */
                char *tmp = a[j];                 /* 番地（ポインタ）を入れ替える */
                a[j] = a[j + 1];
                a[j + 1] = tmp;
            }
        }
    }
    show(a);
    return 0;
}

void show(char *array[]) {
    int i;
    for (i = 0; i < SIZE; i++) {
        printf("%s ", array[i]);
    }
    printf("\n");
}
