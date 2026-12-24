/* 問題 3-3：for の 2 重ループで □ と ■ の市松模様（5 行 × 8 列）を描く */
#include <stdio.h>

int main(void) {
    int row, col;

    for (row = 0; row < 5; row++) {          /* 外側：行（5 回） */
        for (col = 0; col < 8; col++) {      /* 内側：列（8 回） */
            /* 行番号＋列番号が偶数なら □、奇数なら ■ */
            if ((row + col) % 2 == 0) {
                printf("□");
            } else {
                printf("■");
            }
        }
        printf("\n");                        /* 1 行描き終えたら改行 */
    }
    return 0;
}
