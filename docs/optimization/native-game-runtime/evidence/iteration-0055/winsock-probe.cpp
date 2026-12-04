#define WIN32_LEAN_AND_MEAN
#include <winsock2.h>
#include <ws2tcpip.h>
#include <stdio.h>
#pragma comment(lib, "ws2_32.lib")

static int numeric_resolve(int* family)
{
    ADDRINFOA hints = {};
    hints.ai_family = AF_INET;
    hints.ai_socktype = SOCK_STREAM;
    hints.ai_flags = AI_NUMERICHOST | AI_NUMERICSERV;
    ADDRINFOA* result = nullptr;
    const int rc = getaddrinfo("127.0.0.1", "3389", &hints, &result);
    if (rc == 0 && result)
    {
        *family = result->ai_family;
        freeaddrinfo(result);
    }
    return rc;
}

int main()
{
    // Numeric address parsing only. No socket/connect/send/DNS lookup/authentication.
    int family = 0;
    const int before = numeric_resolve(&family);
    WSADATA data = {};
    const int startup = WSAStartup(MAKEWORD(2, 2), &data);
    const int after = startup == 0 ? numeric_resolve(&family) : -1;
    const int cleanup = startup == 0 ? WSACleanup() : -1;
    int finalFamily = 0;
    const int post = numeric_resolve(&finalFamily);
    printf("{\"before\":%d,\"startup\":%d,\"version_major\":%u,\"version_minor\":%u,"
           "\"after\":%d,\"family\":%d,\"cleanup\":%d,\"post_cleanup\":%d,\"network_connection_attempted\":false}\n",
           before, startup, (unsigned)LOBYTE(data.wVersion), (unsigned)HIBYTE(data.wVersion),
           after, family, cleanup, post);
    return before == WSANOTINITIALISED && startup == 0 && data.wVersion == MAKEWORD(2, 2) &&
           after == 0 && family == AF_INET && cleanup == 0 && post == WSANOTINITIALISED ? 0 : 1;
}
