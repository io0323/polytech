/* main.c : 完成済み（変更しない）。実機の入口 */
#include "functions.h"

int main(void)
{
    hw_init();
    app_init();
    for (;;) {
        app_tick();
        wait_tick();
    }
}
