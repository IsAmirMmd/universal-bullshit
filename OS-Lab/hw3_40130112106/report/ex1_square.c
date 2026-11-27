#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/wait.h>

int main(void) {
    int p2c[2];  /* Parent -> Child */
    int c2p[2];  /* Child -> Parent */

    if (pipe(p2c) == -1 || pipe(c2p) == -1) {
        perror("pipe");
        exit(1);
    }

    pid_t pid = fork();
    if (pid < 0) {
        perror("fork");
        exit(1);
    }

    if (pid == 0) {
        close(p2c[1]);
        close(c2p[0]);

        int n;
        if (read(p2c[0], &n, sizeof(n)) != sizeof(n)) {
            close(p2c[0]);
            close(c2p[1]);
            _exit(1);
        }
        long long sq = (long long)n * n;
        printf("Child: received %d, sending %lld\n", n, sq);
        if (write(c2p[1], &sq, sizeof(sq)) == -1)
            perror("write");

        close(p2c[0]);
        close(c2p[1]);
        _exit(0);
    }

    close(p2c[0]);
    close(c2p[1]);

    int n;
    printf("Enter an integer: ");
    fflush(stdout);
    if (scanf("%d", &n) == 1) {
        if (write(p2c[1], &n, sizeof(n)) == -1)
            perror("write");

        long long sq;
        if (read(c2p[0], &sq, sizeof(sq)) == sizeof(sq))
            printf("Parent: %d^2 = %lld\n", n, sq);
    } else {
        fprintf(stderr, "Invalid input.\n");
    }

    close(p2c[1]);
    close(c2p[0]);
    wait(NULL);
    return 0;
}
