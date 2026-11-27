#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/stat.h>

#define FIFO_NAME "mydata"

int main(void) {
    if (mkfifo(FIFO_NAME, 0666) == -1 && errno != EEXIST) {
        perror("mkfifo");
        exit(1);
    }

    printf("receiver: waiting for sender...\n");
    int fd = open(FIFO_NAME, O_RDONLY);
    if (fd == -1) {
        perror("open");
        exit(1);
    }

    char buf[256];
    ssize_t n;
    while ((n = read(fd, buf, sizeof(buf) - 1)) > 0) {
        buf[n] = '\0';
        printf("receiver: %s", buf);
        fflush(stdout);
    }

    if (n == 0)
        printf("receiver: EOF, sender closed the FIFO.\n");
    else
        perror("read");

    close(fd);
    unlink(FIFO_NAME);
    return 0;
}
