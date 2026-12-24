/* 問題 2-3：月から季節を表示する（if・else if・else 版） */
#include <stdio.h>

int main(void) {
    int month;

    printf("月(1～12)の値を入力してください:");
    scanf("%d", &month);

    /* 同じ季節の 3 つの月は || （または）でまとめて 1 つの条件にする */
    if (month == 12 || month == 1 || month == 2) {
        printf("冬です\n");
    } else if (month == 3 || month == 4 || month == 5) {
        printf("春です\n");
    } else if (month == 6 || month == 7 || month == 8) {
        printf("夏です\n");
    } else if (month == 9 || month == 10 || month == 11) {
        printf("秋です\n");
    } else {
        /* どの条件にも当てはまらない（1～12 以外） */
        printf("不適切な値です\n");
    }
    return 0;
}
