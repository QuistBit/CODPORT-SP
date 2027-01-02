#ifndef SV_COD1_LOCAL_CLOCK_API_H
#define SV_COD1_LOCAL_CLOCK_API_H
#include <stdint.h>

/* Private loopback receipt. Numerical time alone cannot identify a loaded save. */
typedef struct {
    uint64_t epoch;
    int message, time, serverCount, commandTime;
} cod1ClockSnap_t;

void SV_LocalClockReset(void);
void SV_LocalClockInit(void);
void SV_LocalClockSettle(void);
void SV_LocalClockConnect(int localPlayer, int bot);
int SV_LocalClockEnterTime(void);
int SV_LocalClockAcceptInput(int incomingSequence);
void SV_LocalClockBindInput(const cod1ClockSnap_t *parsed, int nextPacket);
void SV_LocalClockSigned(int message, int commandTime);
uint64_t SV_LocalClockStamp(const cod1ClockSnap_t *parsed);
int SV_LocalClockRead(const cod1ClockSnap_t *parsed, int *time);
int CL_LocalClockHost(void);
int CL_LocalClockCinematic(void);
void CL_LocalClockParsed(void);
void CL_LocalClockClear(void);

#endif
