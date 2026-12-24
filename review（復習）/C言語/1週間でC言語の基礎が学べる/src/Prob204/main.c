/* 問題 2-4：問題 2-3 と同じ処理を switch 文で書く */
#include <stdio.h>

int main(void) {
    int month;

    printf("月(1～12)の値を入力してください:");
    scanf("%d", &month);

    switch (month) {
    case 12:                           /* break がないので次の case へ落ちる */
    case 1:                            /* （フォールスルー）              */
    case 2:
        printf("冬です\n");
        break;                         /* ここで switch を抜ける */
    case 3:
    case 4:
    case 5:
        printf("春です\n");
        break;
    case 6:
    case 7:
    case 8:
        printf("夏です\n");
        break;
    case 9:
    case 10:
    case 11:
        printf("秋です\n");
        break;
    default:                           /* どの case とも一致しないとき */
        printf("不適切な値です\n");
        break;
    }
    return 0;
}
