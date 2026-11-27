#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <time.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/stat.h>

#define FIFO_NAME "mydata"
#define COUNT     10

int main(void) {
    if (mkfifo(FIFO_NAME, 0666) == -1 && errno != EEXIST) {
        perror("mkfifo");
        exit(1);
    }

    printf("sender: waiting for receiver...\n");
    int fd = open(FIFO_NAME, O_WRONLY);
    if (fd == -1) {
        perror("open");
        exit(1);
    }

    for (int i = 1; i <= COUNT; i++) {
        char msg[128];
        time_t now = time(NULL);
        snprintf(msg, sizeof(msg), "message %d: %s", i, ctime(&now));

        if (write(fd, msg, strlen(msg)) == -1) {
            perror("write");
            break;
        }
        printf("sender: sent message %d\n", i);

        if (i < COUNT)
            sleep(2);
    }

    close(fd);
    return 0;
}
