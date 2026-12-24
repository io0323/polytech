/* 問題 5-3：英単語に含まれるアルファベットを文字ごとに数える（大文字と小文字は区別） */
#include <stdio.h>

void count(char *s, char c);

int main(void) {
    char word[256];
    char c;

    printf("英単語を入力:");
    scanf("%255s", word);

    for (c = 'a'; c <= 'z'; c++) {           /* 文字コードは連続しているので */
        count(word, c);                      /* char でも ++ で次の文字へ進める */
    }
    for (c = 'A'; c <= 'Z'; c++) {
        count(word, c);
    }
    return 0;
}

/* 文字列 s の中に文字 c が何個あるか数え、1 個以上なら表示する */
void count(char *s, char c) {
    int n = 0;
    char *p;

    for (p = s; *p != '\0'; p++) {           /* '\0' まで 1 文字ずつ調べる */
        if (*p == c) {
            n++;
        }
    }
    if (n > 0) {
        printf("%c:%d文字\n", c, n);
    }
}
