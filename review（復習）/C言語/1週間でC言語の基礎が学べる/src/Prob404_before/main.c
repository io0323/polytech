/* 問題 4-4（分割前）：★で直角三角形を描く。関数も main と同じファイルにある */
#include <stdio.h>

void showStars(int n);
void showTriangle(int n);

int main(void) {
    int num;

    printf("正の整数を入力:");
    scanf("%d", &num);
    if (num > 0) {
        showTriangle(num);
    } else {
        printf("正の数を入力してください。\n");
    }
    return 0;
}

/* ★を n 個並べて改行する */
void showStars(int n) {
    int i;
    for (i = 0; i < n; i++) {
        printf("★");
    }
    printf("\n");
}

/* 1 行目は 1 個、2 行目は 2 個 … n 行目は n 個 */
void showTriangle(int n) {
    int i;
    for (i = 1; i <= n; i++) {
        showStars(i);
    }
}
