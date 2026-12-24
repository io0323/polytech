/* 問題 5-2：問題 5-1 と同じことを string.h を使わずにポインタで行う */
#include <stdio.h>

int main(void) {
    char s1[256], s2[256], joined[512];
    char *src, *dst;                         /* src：読む位置、dst：書く位置 */

    printf("1つ目の文字列:");
    scanf("%255s", s1);
    printf("2つ目の文字列:");
    scanf("%255s", s2);

    dst = joined;

    /* s1 を 1 文字ずつ写す（'\0' の手前まで） */
    for (src = s1; *src != '\0'; src++) {
        *dst = *src;
        dst++;
    }
    /* dst はそのままで、続けて s2 を写す */
    for (src = s2; *src != '\0'; src++) {
        *dst = *src;
        dst++;
    }
    *dst = '\0';                             /* 終わりの印を自分で付ける */

    printf("結合した文字列:%s\n", joined);
    return 0;
}
